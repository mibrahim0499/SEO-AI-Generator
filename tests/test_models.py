"""Tests for Pydantic models."""
import pytest
from app.models.request import ArticleRequest
from app.models.response import (
    ArticleResponse,
    SERPResult,
    KeywordAnalysis,
    InternalLink,
    ExternalReference,
    SEOMetadata
)
from app.models.job import ArticleJob, JobStatus


def test_article_request():
    """Test ArticleRequest model."""
    request = ArticleRequest(
        topic="test topic",
        target_word_count=1500,
        language="en"
    )
    
    assert request.topic == "test topic"
    assert request.target_word_count == 1500
    assert request.language == "en"
    
    # Test default values
    request_default = ArticleRequest(topic="test")
    assert request_default.target_word_count == 1500
    assert request_default.language == "en"


def test_serp_result():
    """Test SERPResult model."""
    result = SERPResult(
        rank=1,
        url="https://example.com",
        title="Test Title",
        snippet="Test snippet"
    )
    
    assert result.rank == 1
    assert result.url == "https://example.com"
    assert result.title == "Test Title"
    assert result.snippet == "Test snippet"


def test_keyword_analysis():
    """Test KeywordAnalysis model."""
    analysis = KeywordAnalysis(
        primary_keyword="test",
        secondary_keywords=["keyword1", "keyword2"]
    )
    
    assert analysis.primary_keyword == "test"
    assert len(analysis.secondary_keywords) == 2


def test_internal_link():
    """Test InternalLink model."""
    link = InternalLink(
        anchor_text="Click here",
        target_topic="related topic",
        suggested_placement="Section 2"
    )
    
    assert link.anchor_text == "Click here"
    assert link.target_topic == "related topic"
    assert link.suggested_placement == "Section 2"


def test_external_reference():
    """Test ExternalReference model."""
    ref = ExternalReference(
        url="https://example.com",
        title="Example Source",
        placement_context="Introduction section"
    )
    
    assert ref.url == "https://example.com"
    assert ref.title == "Example Source"
    assert ref.placement_context == "Introduction section"


def test_seo_metadata():
    """Test SEOMetadata model."""
    metadata = SEOMetadata(
        title_tag="Test Title",
        meta_description="Test description"
    )
    
    assert metadata.title_tag == "Test Title"
    assert metadata.meta_description == "Test description"


def test_article_response():
    """Test ArticleResponse model."""
    response = ArticleResponse(
        article_content="<h1>Test</h1><p>Content</p>",
        seo_metadata=SEOMetadata(
            title_tag="Test Title",
            meta_description="Test description"
        ),
        keyword_analysis=KeywordAnalysis(
            primary_keyword="test",
            secondary_keywords=["keyword1"]
        ),
        internal_links=[],
        external_references=[],
        word_count=100,
        serp_results=[]
    )
    
    assert response.word_count == 100
    assert len(response.internal_links) == 0
    assert len(response.external_references) == 0


def test_article_job():
    """Test ArticleJob model."""
    from datetime import datetime
    from app.models.request import ArticleRequest
    
    request = ArticleRequest(topic="test")
    
    job = ArticleJob(
        job_id="test-id",
        status=JobStatus.PENDING,
        request=request
    )
    
    assert job.job_id == "test-id"
    assert job.status == JobStatus.PENDING
    assert job.request.topic == "test"

