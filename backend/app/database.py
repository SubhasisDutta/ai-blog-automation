"""
Database models and initialization for AI Blog Automation System
"""
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey, Float, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
import os

# Database setup
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./blog_automation.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Database Models
class Topic(Base):
    """Blog topics queue"""
    __tablename__ = "topics"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    keywords = Column(String(500), nullable=True)  # Comma-separated keywords
    status = Column(String(50), default="queued")  # queued, generating, generated, selected, published
    created_at = Column(DateTime, default=datetime.utcnow)
    scheduled_date = Column(DateTime, nullable=True)
    
    # Relationships
    ai_responses = relationship("AIResponse", back_populates="topic", cascade="all, delete-orphan")
    selected_article = relationship("SelectedArticle", back_populates="topic", uselist=False)


class AIResponse(Base):
    """AI-generated content responses"""
    __tablename__ = "ai_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False)
    ai_provider = Column(String(50), nullable=False)  # claude, gemini, gpt4, grok
    title = Column(String(500), nullable=True)
    content = Column(Text, nullable=False)
    research_summary = Column(Text, nullable=True)
    word_count = Column(Integer, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow)
    rating = Column(Float, nullable=True)  # User rating 1-5
    
    # Relationships
    topic = relationship("Topic", back_populates="ai_responses")


class SelectedArticle(Base):
    """Selected and edited articles ready for publishing"""
    __tablename__ = "selected_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, ForeignKey("topics.id"), nullable=False, unique=True)
    selected_response_id = Column(Integer, ForeignKey("ai_responses.id"), nullable=False)
    title = Column(String(500), nullable=False)
    edited_content = Column(Text, nullable=False)
    tags = Column(String(500), nullable=True)  # Comma-separated tags
    status = Column(String(50), default="draft")  # draft, scheduled, published
    selected_at = Column(DateTime, default=datetime.utcnow)
    scheduled_publish_date = Column(DateTime, nullable=True)
    
    # Relationships
    topic = relationship("Topic", back_populates="selected_article")
    selected_response = relationship("AIResponse")
    publications = relationship("Publication", back_populates="article", cascade="all, delete-orphan")


class Publication(Base):
    """Published articles tracking"""
    __tablename__ = "publications"
    
    id = Column(Integer, primary_key=True, index=True)
    article_id = Column(Integer, ForeignKey("selected_articles.id"), nullable=False)
    platform = Column(String(50), nullable=False)  # blogger, medium
    url = Column(String(1000), nullable=True)
    platform_post_id = Column(String(200), nullable=True)
    status = Column(String(50), default="pending")  # pending, published, failed
    published_at = Column(DateTime, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Relationships
    article = relationship("SelectedArticle", back_populates="publications")


class SystemConfig(Base):
    """System configuration and settings"""
    __tablename__ = "system_config"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, nullable=False)
    value = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# Database initialization
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)
    print("✅ Database initialized successfully!")
    
    # Add default system configurations
    db = SessionLocal()
    try:
        default_configs = [
            {"key": "daily_post_time", "value": "09:00"},
            {"key": "auto_publish_enabled", "value": "false"},
            {"key": "default_ai_providers", "value": "claude,gemini,gpt4,grok"},
        ]
        
        for config in default_configs:
            existing = db.query(SystemConfig).filter(SystemConfig.key == config["key"]).first()
            if not existing:
                db.add(SystemConfig(**config))
        
        db.commit()
        print("✅ Default configurations added!")
    except Exception as e:
        print(f"❌ Error adding default configs: {e}")
        db.rollback()
    finally:
        db.close()


def get_db():
    """Dependency for getting database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


if __name__ == "__main__":
    init_db()
