"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


# Enums
class TopicStatus(str, Enum):
    QUEUED = "queued"
    GENERATING = "generating"
    GENERATED = "generated"
    SELECTED = "selected"
    PUBLISHED = "published"


class AIProvider(str, Enum):
    CLAUDE = "claude"
    GEMINI = "gemini"
    GPT4 = "gpt4"
    GROK = "grok"


class Platform(str, Enum):
    BLOGGER = "blogger"
    MEDIUM = "medium"


class PublicationStatus(str, Enum):
    PENDING = "pending"
    PUBLISHED = "published"
    FAILED = "failed"


# Topic Schemas
class TopicBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=500)
    description: Optional[str] = None
    keywords: Optional[str] = None
    scheduled_date: Optional[datetime] = None


class TopicCreate(TopicBase):
    pass


class TopicUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=500)
    description: Optional[str] = None
    keywords: Optional[str] = None
    status: Optional[TopicStatus] = None
    scheduled_date: Optional[datetime] = None


class Topic(TopicBase):
    id: int
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


# AI Response Schemas
class AIResponseBase(BaseModel):
    topic_id: int
    ai_provider: AIProvider
    title: Optional[str] = None
    content: str
    research_summary: Optional[str] = None
    word_count: Optional[int] = None


class AIResponseCreate(AIResponseBase):
    pass


class AIResponse(AIResponseBase):
    id: int
    generated_at: datetime
    rating: Optional[float] = None
    
    class Config:
        from_attributes = True


class AIResponseWithRating(BaseModel):
    response_id: int
    rating: float = Field(..., ge=1, le=5)


# Selected Article Schemas
class SelectedArticleBase(BaseModel):
    title: str = Field(..., min_length=5, max_length=500)
    edited_content: str = Field(..., min_length=100)
    tags: Optional[str] = None
    scheduled_publish_date: Optional[datetime] = None


class SelectedArticleCreate(BaseModel):
    topic_id: int
    selected_response_id: int
    title: str = Field(..., min_length=5, max_length=500)
    edited_content: str = Field(..., min_length=100)
    tags: Optional[str] = None
    scheduled_publish_date: Optional[datetime] = None


class SelectedArticleUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=5, max_length=500)
    edited_content: Optional[str] = Field(None, min_length=100)
    tags: Optional[str] = None
    status: Optional[str] = None
    scheduled_publish_date: Optional[datetime] = None


class SelectedArticle(SelectedArticleBase):
    id: int
    topic_id: int
    selected_response_id: int
    status: str
    selected_at: datetime
    
    class Config:
        from_attributes = True


# Publication Schemas
class PublicationCreate(BaseModel):
    article_id: int
    platform: Platform


class Publication(BaseModel):
    id: int
    article_id: int
    platform: str
    url: Optional[str] = None
    platform_post_id: Optional[str] = None
    status: str
    published_at: Optional[datetime] = None
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True


# Generation Request
class GenerateContentRequest(BaseModel):
    topic_id: int
    providers: Optional[List[AIProvider]] = None  # If None, use all providers
    
    @validator('providers')
    def validate_providers(cls, v):
        if v is not None and len(v) == 0:
            raise ValueError("At least one provider must be specified")
        return v


# Batch Operations
class BatchGenerateRequest(BaseModel):
    topic_ids: List[int] = Field(..., min_items=1)
    providers: Optional[List[AIProvider]] = None


class BatchPublishRequest(BaseModel):
    article_ids: List[int] = Field(..., min_items=1)
    platforms: List[Platform] = Field(..., min_items=1)


# Dashboard/Analytics
class DashboardStats(BaseModel):
    total_topics: int
    queued_topics: int
    generated_topics: int
    published_articles: int
    total_publications: int
    blogger_publications: int
    medium_publications: int
    avg_word_count: Optional[float] = None


class TopicWithResponses(Topic):
    ai_responses: List[AIResponse] = []
    
    class Config:
        from_attributes = True


class ArticleWithPublications(SelectedArticle):
    publications: List[Publication] = []
    
    class Config:
        from_attributes = True


# System Config
class SystemConfigUpdate(BaseModel):
    daily_post_time: Optional[str] = None  # Format: "HH:MM"
    auto_publish_enabled: Optional[bool] = None
    default_ai_providers: Optional[str] = None  # Comma-separated
    
    @validator('daily_post_time')
    def validate_time_format(cls, v):
        if v is not None:
            try:
                datetime.strptime(v, "%H:%M")
            except ValueError:
                raise ValueError("Time must be in HH:MM format")
        return v
