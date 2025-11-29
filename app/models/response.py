"""Response models for article generation."""
from pydantic import BaseModel, Field
from typing import List, Optional


class SERPResult(BaseModel):
    """Individual search engine result."""
    rank: int = Field(..., description="Search result rank (1-10)")
    url: str = Field(..., description="URL of the search result")
    title: str = Field(..., description="Title of the search result")
    snippet: str = Field(..., description="Snippet/description from search result")


class KeywordAnalysis(BaseModel):
    """Keyword analysis for the article."""
    primary_keyword: str = Field(..., description="Primary keyword/topic")
    secondary_keywords: List[str] = Field(default_factory=list, description="Secondary keywords identified")


class InternalLink(BaseModel):
    """Internal linking suggestion."""
    anchor_text: str = Field(..., description="Anchor text for the link")
    target_topic: str = Field(..., description="Target page/topic to link to")
    suggested_placement: Optional[str] = Field(None, description="Suggested section for placement")


class ExternalReference(BaseModel):
    """External reference/citation."""
    url: str = Field(..., description="URL of the authoritative source")
    title: str = Field(..., description="Title or description of the source")
    placement_context: str = Field(..., description="Context for where this citation should be placed")
    relevance: Optional[str] = Field(None, description="Why this source is relevant")


class SEOMetadata(BaseModel):
    """SEO metadata for the article."""
    title_tag: str = Field(..., description="SEO title tag (H1 or meta title)")
    meta_description: str = Field(..., max_length=160, description="Meta description (max 160 characters)")


class FAQItem(BaseModel):
    """FAQ item with question and answer."""
    question: str = Field(..., description="FAQ question")
    answer: str = Field(..., description="FAQ answer")


class ArticleResponse(BaseModel):
    """Complete article generation response."""
    article_content: str = Field(..., description="Full article content with HTML structure")
    seo_metadata: SEOMetadata = Field(..., description="SEO metadata")
    keyword_analysis: KeywordAnalysis = Field(..., description="Keyword analysis")
    internal_links: List[InternalLink] = Field(default_factory=list, description="Internal linking suggestions (3-5)")
    external_references: List[ExternalReference] = Field(default_factory=list, description="External references (2-4)")
    word_count: int = Field(..., description="Actual word count of the generated article")
    serp_results: List[SERPResult] = Field(default_factory=list, description="SERP results analyzed")
    faq_section: List[FAQItem] = Field(default_factory=list, description="FAQ section with questions and answers")
    quality_score: Optional[int] = Field(None, ge=0, le=100, description="Article quality score (0-100)")
    revision_count: int = Field(default=0, description="Number of revisions performed")
    quality_feedback: List[str] = Field(default_factory=list, description="Quality feedback and improvement suggestions")

