"""Job tracking models."""
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from app.models.request import ArticleRequest
from app.models.response import ArticleResponse


class JobStatus(str, Enum):
    """Job status enumeration."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class ArticleJob(BaseModel):
    """Article generation job model."""
    job_id: str = Field(..., description="Unique job identifier")
    status: JobStatus = Field(..., description="Current job status")
    request: ArticleRequest = Field(..., description="Original request")
    result: Optional[ArticleResponse] = Field(None, description="Generated article result")
    error_message: Optional[str] = Field(None, description="Error message if job failed")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Job creation timestamp")
    completed_at: Optional[datetime] = Field(None, description="Job completion timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

