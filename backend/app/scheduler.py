"""
Background scheduler for automated daily posting
"""
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import logging

from app.database import SessionLocal, Topic, SelectedArticle, Publication, SystemConfig
from app.ai_services import ai_service
from app.publisher import publisher_service

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def daily_content_generation():
    """
    Daily task to generate content for queued topics
    Generates content for the oldest queued topic
    """
    db = SessionLocal()
    try:
        logger.info("🤖 Starting daily content generation...")
        
        # Get default AI providers from config
        config = db.query(SystemConfig).filter(SystemConfig.key == "default_ai_providers").first()
        providers = config.value.split(',') if config else ["claude", "gemini", "gpt4", "grok"]
        
        # Get oldest queued topic
        topic = db.query(Topic).filter(Topic.status == "queued").order_by(Topic.created_at.asc()).first()
        
        if not topic:
            logger.info("No queued topics found")
            return
        
        logger.info(f"Generating content for topic: {topic.title}")
        
        # Update status
        topic.status = "generating"
        db.commit()
        
        # Generate with all providers
        successful_generations = 0
        for provider in providers:
            try:
                result = await ai_service.generate_content(
                    provider=provider.strip(),
                    title=topic.title,
                    description=topic.description,
                    keywords=topic.keywords
                )
                
                # Save response
                from app.database import AIResponse
                ai_response = AIResponse(
                    topic_id=topic.id,
                    ai_provider=provider.strip(),
                    title=result.get("title"),
                    content=result.get("content"),
                    research_summary=result.get("research_summary"),
                    word_count=result.get("word_count")
                )
                db.add(ai_response)
                successful_generations += 1
                
                logger.info(f"✅ Generated with {provider}")
                
            except Exception as e:
                logger.error(f"❌ Failed to generate with {provider}: {str(e)}")
                continue
        
        # Update topic status
        if successful_generations > 0:
            topic.status = "generated"
            logger.info(f"✅ Content generated successfully ({successful_generations} providers)")
        else:
            topic.status = "queued"  # Reset if all failed
            logger.error("❌ All generations failed")
        
        db.commit()
        
    except Exception as e:
        logger.error(f"Error in daily content generation: {str(e)}")
        db.rollback()
    finally:
        db.close()


async def daily_publishing():
    """
    Daily task to publish scheduled articles
    """
    db = SessionLocal()
    try:
        logger.info("📤 Starting daily publishing task...")
        
        # Check if auto-publish is enabled
        config = db.query(SystemConfig).filter(SystemConfig.key == "auto_publish_enabled").first()
        if not config or config.value.lower() != "true":
            logger.info("Auto-publish is disabled")
            return
        
        # Get articles scheduled for today or earlier
        today = datetime.utcnow().replace(hour=23, minute=59, second=59)
        articles = db.query(SelectedArticle).filter(
            SelectedArticle.status == "scheduled",
            SelectedArticle.scheduled_publish_date <= today
        ).all()
        
        if not articles:
            logger.info("No articles scheduled for publishing today")
            return
        
        logger.info(f"Found {len(articles)} articles to publish")
        
        for article in articles:
            # Publish to both platforms
            for platform in ["blogger", "medium"]:
                # Check if already published to this platform
                existing_pub = db.query(Publication).filter(
                    Publication.article_id == article.id,
                    Publication.platform == platform,
                    Publication.status == "published"
                ).first()
                
                if existing_pub:
                    logger.info(f"Article '{article.title}' already published to {platform}")
                    continue
                
                try:
                    logger.info(f"Publishing '{article.title}' to {platform}...")
                    
                    # Create publication record
                    publication = Publication(
                        article_id=article.id,
                        platform=platform,
                        status="pending"
                    )
                    db.add(publication)
                    db.flush()
                    
                    # Publish
                    result = await publisher_service.publish_article(
                        platform=platform,
                        title=article.title,
                        content=article.edited_content,
                        tags=article.tags
                    )
                    
                    # Update publication
                    publication.url = result.get("url")
                    publication.platform_post_id = result.get("post_id")
                    publication.status = "published"
                    publication.published_at = datetime.utcnow()
                    
                    logger.info(f"✅ Published to {platform}: {result.get('url')}")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to publish to {platform}: {str(e)}")
                    publication.status = "failed"
                    publication.error_message = str(e)
            
            # Check if published to both platforms
            blogger_pub = db.query(Publication).filter(
                Publication.article_id == article.id,
                Publication.platform == "blogger",
                Publication.status == "published"
            ).first()
            
            medium_pub = db.query(Publication).filter(
                Publication.article_id == article.id,
                Publication.platform == "medium",
                Publication.status == "published"
            ).first()
            
            if blogger_pub and medium_pub:
                article.status = "published"
                topic = db.query(Topic).filter(Topic.id == article.topic_id).first()
                if topic:
                    topic.status = "published"
                logger.info(f"✅ Article '{article.title}' fully published to both platforms")
            
            db.commit()
        
    except Exception as e:
        logger.error(f"Error in daily publishing: {str(e)}")
        db.rollback()
    finally:
        db.close()


def start_scheduler():
    """Start the background scheduler"""
    db = SessionLocal()
    
    try:
        # Get daily post time from config
        config = db.query(SystemConfig).filter(SystemConfig.key == "daily_post_time").first()
        post_time = config.value if config else "09:00"
        hour, minute = map(int, post_time.split(':'))
        
        # Schedule daily content generation (30 minutes before post time)
        gen_hour = hour if minute >= 30 else (hour - 1) % 24
        gen_minute = (minute - 30) % 60
        
        scheduler.add_job(
            daily_content_generation,
            CronTrigger(hour=gen_hour, minute=gen_minute),
            id='daily_generation',
            replace_existing=True
        )
        
        # Schedule daily publishing
        scheduler.add_job(
            daily_publishing,
            CronTrigger(hour=hour, minute=minute),
            id='daily_publishing',
            replace_existing=True
        )
        
        logger.info(f"📅 Scheduler configured:")
        logger.info(f"  - Content generation: {gen_hour:02d}:{gen_minute:02d}")
        logger.info(f"  - Publishing: {hour:02d}:{minute:02d}")
        
        scheduler.start()
        logger.info("✅ Scheduler started successfully")
        
    except Exception as e:
        logger.error(f"Error starting scheduler: {str(e)}")
    finally:
        db.close()


def stop_scheduler():
    """Stop the scheduler"""
    scheduler.shutdown()
    logger.info("Scheduler stopped")


# For manual testing
if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    
    print("Testing daily content generation...")
    asyncio.run(daily_content_generation())
    
    print("\nTesting daily publishing...")
    asyncio.run(daily_publishing())
