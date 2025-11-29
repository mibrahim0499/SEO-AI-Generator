"""Models package."""
from app.models.request import ArticleRequest
from app.models.response import (
    ArticleResponse,
    SERPResult,
    KeywordAnalysis,
    InternalLink,
    ExternalReference,
    SEOMetadata,
    FAQItem
)
from app.models.job import ArticleJob, JobStatus

__all__ = [
    "ArticleRequest",
    "ArticleResponse",
    "SERPResult",
    "KeywordAnalysis",
    "InternalLink",
    "ExternalReference",
    "SEOMetadata",
    "FAQItem",
    "ArticleJob",
    "JobStatus",
]

