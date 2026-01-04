"""
FastAPI main application
AI Blog Automation System API
"""
from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Optional
import asyncio
from datetime import datetime

from app.database import get_db, init_db, Topic, AIResponse, SelectedArticle, Publication, SystemConfig
from app.schemas import (
    TopicCreate, TopicUpdate, Topic as TopicSchema, TopicWithResponses,
    AIResponse as AIResponseSchema, AIResponseWithRating,
    SelectedArticleCreate, SelectedArticleUpdate, SelectedArticle as SelectedArticleSchema,
    ArticleWithPublications, Publication as PublicationSchema,
    GenerateContentRequest, BatchGenerateRequest, BatchPublishRequest,
    DashboardStats, AIProvider, Platform
)
from app.ai_services import ai_service
from app.publisher import publisher_service

# Create FastAPI app
app = FastAPI(
    title="AI Blog Automation System",
    description="Automated blogging with multi-AI research and publishing to Blogger & Medium",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==================== HEALTH & STATUS ====================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "AI Blog Automation System",
        "version": "1.0.0"
    }


@app.get("/api/stats", response_model=DashboardStats)
async def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get dashboard statistics"""
    total_topics = db.query(Topic).count()
    queued_topics = db.query(Topic).filter(Topic.status == "queued").count()
    generated_topics = db.query(Topic).filter(Topic.status.in_(["generated", "selected"])).count()
    published_articles = db.query(SelectedArticle).filter(SelectedArticle.status == "published").count()
    total_publications = db.query(Publication).filter(Publication.status == "published").count()
    blogger_pubs = db.query(Publication).filter(Publication.platform == "blogger", Publication.status == "published").count()
    medium_pubs = db.query(Publication).filter(Publication.platform == "medium", Publication.status == "published").count()
    
    # Average word count
    avg_result = db.query(AIResponse.word_count).filter(AIResponse.word_count.isnot(None)).all()
    avg_word_count = sum(r[0] for r in avg_result) / len(avg_result) if avg_result else None
    
    return DashboardStats(
        total_topics=total_topics,
        queued_topics=queued_topics,
        generated_topics=generated_topics,
        published_articles=published_articles,
        total_publications=total_publications,
        blogger_publications=blogger_pubs,
        medium_publications=medium_pubs,
        avg_word_count=avg_word_count
    )


# ==================== TOPICS ====================

@app.get("/api/topics", response_model=List[TopicSchema])
async def get_topics(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all topics with optional filtering"""
    query = db.query(Topic)
    
    if status:
        query = query.filter(Topic.status == status)
    
    topics = query.order_by(Topic.created_at.desc()).offset(skip).limit(limit).all()
    return topics


@app.get("/api/topics/{topic_id}", response_model=TopicWithResponses)
async def get_topic(topic_id: int, db: Session = Depends(get_db)):
    """Get a specific topic with all AI responses"""
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    return topic


@app.post("/api/topics", response_model=TopicSchema)
async def create_topic(topic: TopicCreate, db: Session = Depends(get_db)):
    """Create a new blog topic"""
    db_topic = Topic(**topic.dict())
    db.add(db_topic)
    db.commit()
    db.refresh(db_topic)
    return db_topic


@app.put("/api/topics/{topic_id}", response_model=TopicSchema)
async def update_topic(
    topic_id: int,
    topic_update: TopicUpdate,
    db: Session = Depends(get_db)
):
    """Update a topic"""
    db_topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not db_topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    update_data = topic_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_topic, field, value)
    
    db.commit()
    db.refresh(db_topic)
    return db_topic


@app.delete("/api/topics/{topic_id}")
async def delete_topic(topic_id: int, db: Session = Depends(get_db)):
    """Delete a topic and all related data"""
    db_topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not db_topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    db.delete(db_topic)
    db.commit()
    return {"message": "Topic deleted successfully"}


# ==================== AI GENERATION ====================

@app.post("/api/generate")
async def generate_content(
    request: GenerateContentRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate content for a topic using specified AI providers"""
    topic = db.query(Topic).filter(Topic.id == request.topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    # Update status
    topic.status = "generating"
    db.commit()
    
    # Determine which providers to use
    providers = request.providers if request.providers else [p.value for p in AIProvider]
    
    # Generate in background
    background_tasks.add_task(
        generate_for_topic,
        topic_id=request.topic_id,
        providers=providers,
        db=db
    )
    
    return {
        "message": f"Content generation started for '{topic.title}'",
        "providers": providers
    }


async def generate_for_topic(topic_id: int, providers: List[str], db: Session):
    """Background task to generate content from multiple AI providers"""
    topic = db.query(Topic).filter(Topic.id == topic_id).first()
    if not topic:
        return
    
    results = []
    
    for provider in providers:
        try:
            # Generate content
            result = await ai_service.generate_content(
                provider=provider,
                title=topic.title,
                description=topic.description,
                keywords=topic.keywords
            )
            
            # Save AI response
            ai_response = AIResponse(
                topic_id=topic_id,
                ai_provider=provider,
                title=result.get("title"),
                content=result.get("content"),
                research_summary=result.get("research_summary"),
                word_count=result.get("word_count")
            )
            db.add(ai_response)
            results.append(provider)
            
        except Exception as e:
            print(f"Error generating with {provider}: {str(e)}")
            continue
    
    # Update topic status
    if results:
        topic.status = "generated"
    else:
        topic.status = "queued"  # Reset if all failed
    
    db.commit()


@app.post("/api/generate/batch")
async def batch_generate(
    request: BatchGenerateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Generate content for multiple topics"""
    topics = db.query(Topic).filter(Topic.id.in_(request.topic_ids)).all()
    if not topics:
        raise HTTPException(status_code=404, detail="No topics found")
    
    providers = request.providers if request.providers else [p.value for p in AIProvider]
    
    for topic in topics:
        topic.status = "generating"
        background_tasks.add_task(
            generate_for_topic,
            topic_id=topic.id,
            providers=providers,
            db=db
        )
    
    db.commit()
    
    return {
        "message": f"Batch generation started for {len(topics)} topics",
        "providers": providers
    }


# ==================== AI RESPONSES ====================

@app.get("/api/responses/{topic_id}", response_model=List[AIResponseSchema])
async def get_responses_for_topic(topic_id: int, db: Session = Depends(get_db)):
    """Get all AI responses for a topic"""
    responses = db.query(AIResponse).filter(AIResponse.topic_id == topic_id).all()
    return responses


@app.put("/api/responses/rate")
async def rate_response(
    rating_data: AIResponseWithRating,
    db: Session = Depends(get_db)
):
    """Rate an AI response"""
    response = db.query(AIResponse).filter(AIResponse.id == rating_data.response_id).first()
    if not response:
        raise HTTPException(status_code=404, detail="Response not found")
    
    response.rating = rating_data.rating
    db.commit()
    return {"message": "Rating saved"}


# ==================== SELECTED ARTICLES ====================

@app.get("/api/articles", response_model=List[ArticleWithPublications])
async def get_articles(
    status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all selected articles"""
    query = db.query(SelectedArticle)
    
    if status:
        query = query.filter(SelectedArticle.status == status)
    
    articles = query.order_by(SelectedArticle.selected_at.desc()).offset(skip).limit(limit).all()
    return articles


@app.get("/api/articles/{article_id}", response_model=ArticleWithPublications)
async def get_article(article_id: int, db: Session = Depends(get_db)):
    """Get a specific article"""
    article = db.query(SelectedArticle).filter(SelectedArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return article


@app.post("/api/articles", response_model=SelectedArticleSchema)
async def create_selected_article(
    article: SelectedArticleCreate,
    db: Session = Depends(get_db)
):
    """Select an AI response and create editable article"""
    # Verify topic and response exist
    topic = db.query(Topic).filter(Topic.id == article.topic_id).first()
    if not topic:
        raise HTTPException(status_code=404, detail="Topic not found")
    
    response = db.query(AIResponse).filter(AIResponse.id == article.selected_response_id).first()
    if not response:
        raise HTTPException(status_code=404, detail="AI response not found")
    
    # Check if article already exists for this topic
    existing = db.query(SelectedArticle).filter(SelectedArticle.topic_id == article.topic_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Article already selected for this topic")
    
    # Create selected article
    db_article = SelectedArticle(**article.dict())
    db.add(db_article)
    
    # Update topic status
    topic.status = "selected"
    
    db.commit()
    db.refresh(db_article)
    return db_article


@app.put("/api/articles/{article_id}", response_model=SelectedArticleSchema)
async def update_article(
    article_id: int,
    article_update: SelectedArticleUpdate,
    db: Session = Depends(get_db)
):
    """Update an article"""
    db_article = db.query(SelectedArticle).filter(SelectedArticle.id == article_id).first()
    if not db_article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    update_data = article_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_article, field, value)
    
    db.commit()
    db.refresh(db_article)
    return db_article


# ==================== PUBLISHING ====================

@app.post("/api/publish/{article_id}/{platform}")
async def publish_article(
    article_id: int,
    platform: Platform,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Publish an article to specified platform"""
    article = db.query(SelectedArticle).filter(SelectedArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    
    # Check if already published to this platform
    existing_pub = db.query(Publication).filter(
        Publication.article_id == article_id,
        Publication.platform == platform.value,
        Publication.status == "published"
    ).first()
    
    if existing_pub:
        raise HTTPException(status_code=400, detail=f"Already published to {platform.value}")
    
    # Create publication record
    publication = Publication(
        article_id=article_id,
        platform=platform.value,
        status="pending"
    )
    db.add(publication)
    db.commit()
    db.refresh(publication)
    
    # Publish in background
    background_tasks.add_task(
        publish_to_platform,
        publication_id=publication.id,
        article_id=article_id,
        platform=platform.value,
        db=db
    )
    
    return {"message": f"Publishing to {platform.value} started", "publication_id": publication.id}


async def publish_to_platform(publication_id: int, article_id: int, platform: str, db: Session):
    """Background task to publish article"""
    publication = db.query(Publication).filter(Publication.id == publication_id).first()
    article = db.query(SelectedArticle).filter(SelectedArticle.id == article_id).first()
    
    if not publication or not article:
        return
    
    try:
        result = await publisher_service.publish_article(
            platform=platform,
            title=article.title,
            content=article.edited_content,
            tags=article.tags
        )
        
        publication.url = result.get("url")
        publication.platform_post_id = result.get("post_id")
        publication.status = "published"
        publication.published_at = datetime.utcnow()
        
        # Update article status if both platforms published
        blogger_pub = db.query(Publication).filter(
            Publication.article_id == article_id,
            Publication.platform == "blogger",
            Publication.status == "published"
        ).first()
        
        medium_pub = db.query(Publication).filter(
            Publication.article_id == article_id,
            Publication.platform == "medium",
            Publication.status == "published"
        ).first()
        
        if blogger_pub and medium_pub:
            article.status = "published"
            topic = db.query(Topic).filter(Topic.id == article.topic_id).first()
            if topic:
                topic.status = "published"
        
    except Exception as e:
        publication.status = "failed"
        publication.error_message = str(e)
    
    db.commit()


@app.post("/api/publish/batch")
async def batch_publish(
    request: BatchPublishRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Publish multiple articles to multiple platforms"""
    articles = db.query(SelectedArticle).filter(SelectedArticle.id.in_(request.article_ids)).all()
    if not articles:
        raise HTTPException(status_code=404, detail="No articles found")
    
    publications_created = []
    
    for article in articles:
        for platform in request.platforms:
            # Check if already published
            existing = db.query(Publication).filter(
                Publication.article_id == article.id,
                Publication.platform == platform.value,
                Publication.status == "published"
            ).first()
            
            if existing:
                continue
            
            # Create publication
            publication = Publication(
                article_id=article.id,
                platform=platform.value,
                status="pending"
            )
            db.add(publication)
            db.flush()
            
            # Schedule publishing
            background_tasks.add_task(
                publish_to_platform,
                publication_id=publication.id,
                article_id=article.id,
                platform=platform.value,
                db=db
            )
            
            publications_created.append(f"{article.title} -> {platform.value}")
    
    db.commit()
    
    return {
        "message": f"Batch publishing started",
        "publications": publications_created
    }


# ==================== PUBLICATIONS ====================

@app.get("/api/publications", response_model=List[PublicationSchema])
async def get_publications(
    platform: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all publications"""
    query = db.query(Publication)
    
    if platform:
        query = query.filter(Publication.platform == platform)
    if status:
        query = query.filter(Publication.status == status)
    
    publications = query.order_by(Publication.published_at.desc()).all()
    return publications


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
