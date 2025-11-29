"""Tests for job resumption functionality."""
import pytest
from app.services.job_manager import JobManager
from app.models.request import ArticleRequest
from app.models.job import JobStatus
from app.database.db import Database
import tempfile
import os


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    db = Database(db_path=path)
    yield db
    os.unlink(path)


@pytest.fixture
def job_manager(temp_db):
    """Create a JobManager with temporary database."""
    return JobManager(db=temp_db)


def test_save_and_get_intermediate_state(job_manager):
    """Test saving and retrieving intermediate state."""
    request = ArticleRequest(topic="test topic", target_word_count=1000)
    job_id = job_manager.create_job(request)
    
    state = {
        "serp_results": [{"rank": 1, "url": "test.com", "title": "Test", "snippet": "Test snippet"}],
        "themes_data": {"subtopics": ["subtopic1"]},
        "current_step": "serp_analysis"
    }
    
    job_manager.save_intermediate_state(job_id, "serp_analysis", state)
    
    retrieved_state = job_manager.get_intermediate_state(job_id)
    assert retrieved_state is not None
    assert retrieved_state["current_step"] == "serp_analysis"
    assert "serp_results" in retrieved_state


def test_resume_job(job_manager):
    """Test resuming a failed job."""
    request = ArticleRequest(topic="test topic")
    job_id = job_manager.create_job(request)
    
    # Mark as failed
    job_manager.update_job_status(job_id, JobStatus.FAILED, error_message="Test error")
    
    # Save intermediate state
    state = {"serp_results": [], "current_step": "serp_analysis"}
    job_manager.save_intermediate_state(job_id, "serp_analysis", state)
    
    # Resume job
    result = job_manager.resume_job(job_id)
    assert result is True
    
    # Check status changed to pending
    job = job_manager.get_job(job_id)
    assert job.status == JobStatus.PENDING


def test_resume_job_without_state(job_manager):
    """Test resuming a job without intermediate state fails."""
    request = ArticleRequest(topic="test topic")
    job_id = job_manager.create_job(request)
    
    # Mark as failed
    job_manager.update_job_status(job_id, JobStatus.FAILED)
    
    # Try to resume without state
    result = job_manager.resume_job(job_id)
    assert result is False


def test_get_running_jobs(job_manager):
    """Test getting all running jobs."""
    request1 = ArticleRequest(topic="topic 1")
    request2 = ArticleRequest(topic="topic 2")
    
    job_id1 = job_manager.create_job(request1)
    job_id2 = job_manager.create_job(request2)
    
    # Mark both as running
    job_manager.update_job_status(job_id1, JobStatus.RUNNING)
    job_manager.update_job_status(job_id2, JobStatus.RUNNING)
    
    # Save state for one
    job_manager.save_intermediate_state(job_id1, "article_generation", {"test": "data"})
    
    running_jobs = job_manager.get_running_jobs()
    assert len(running_jobs) == 2
    assert any(j["job_id"] == job_id1 for j in running_jobs)
    assert any(j["job_id"] == job_id2 for j in running_jobs)

