"""Request models for article generation."""
from pydantic import BaseModel, Field


class ArticleRequest(BaseModel):
    """Request model for article generation."""
    topic: str = Field(..., description="Primary keyword or topic for the article")
    target_word_count: int = Field(default=1500, ge=500, le=5000, description="Target word count for the article")
    language: str = Field(default="en", description="Language preference (ISO 639-1 code)")

