"""Tests for SERP analyzer service."""
import pytest
from app.services.serp_analyzer import SERPAnalyzer
from app.models.response import SERPResult


def test_serp_analyzer_mock_results():
    """Test SERP analyzer with mock data fallback."""
    analyzer = SERPAnalyzer()
    
    # Test with a query that will trigger mock data
    # (assuming API key is not set or API fails)
    results = analyzer._generate_mock_results("productivity tools", 10)
    
    assert len(results) == 10
    assert all(isinstance(r, SERPResult) for r in results)
    assert results[0].rank == 1
    assert results[0].url.startswith("http")
    assert len(results[0].title) > 0
    assert len(results[0].snippet) > 0


def test_serp_result_structure():
    """Test SERPResult model structure."""
    result = SERPResult(
        rank=1,
        url="https://example.com/test",
        title="Test Title",
        snippet="Test snippet content"
    )
    
    assert result.rank == 1
    assert result.url == "https://example.com/test"
    assert result.title == "Test Title"
    assert result.snippet == "Test snippet content"

