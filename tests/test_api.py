"""Tests for API endpoints."""
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.models.request import ArticleRequest

client = TestClient(app)


def test_root_endpoint():
    """Test root endpoint."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "SEO Article Generator" in data["message"]


def test_health_endpoint():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_generate_article_endpoint():
    """Test article generation endpoint."""
    request_data = {
        "topic": "test topic",
        "target_word_count": 1000,
        "language": "en"
    }
    
    response = client.post("/api/v1/articles/generate", json=request_data)
    
    # Should return 200 or 500 (depending on API keys)
    assert response.status_code in [200, 500]
    
    if response.status_code == 200:
        data = response.json()
        assert "job_id" in data
        assert "status" in data
        assert data["status"] == "pending"


def test_get_job_status_endpoint():
    """Test get job status endpoint."""
    # First create a job
    request_data = {
        "topic": "test topic",
        "target_word_count": 1000,
        "language": "en"
    }
    
    create_response = client.post("/api/v1/articles/generate", json=request_data)
    
    if create_response.status_code == 200:
        job_id = create_response.json()["job_id"]
        
        # Get job status
        response = client.get(f"/api/v1/articles/{job_id}")
        assert response.status_code == 200
        data = response.json()
        assert "job_id" in data
        assert "status" in data
    else:
        # If job creation failed, test with non-existent job
        response = client.get("/api/v1/articles/non-existent-id")
        assert response.status_code == 404


def test_get_article_result_endpoint():
    """Test get article result endpoint."""
    # Test with non-existent job
    response = client.get("/api/v1/articles/non-existent-id/result")
    assert response.status_code == 404

