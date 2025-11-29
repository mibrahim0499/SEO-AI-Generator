"""Job manager service for tracking article generation jobs."""
import uuid
from typing import Optional
from datetime import datetime
from app.database.db import Database
from app.models.job import ArticleJob, JobStatus
from app.models.request import ArticleRequest
from app.models.response import ArticleResponse
import logging

logger = logging.getLogger(__name__)


class JobManager:
    """Service for managing article generation jobs."""
    
    def __init__(self, db: Optional[Database] = None):
        self.db = db or Database()
    
    def create_job(self, request: ArticleRequest) -> str:
        """
        Create a new article generation job.
        
        Args:
            request: Article generation request
            
        Returns:
            Job ID
        """
        job_id = str(uuid.uuid4())
        
        request_data = {
            "topic": request.topic,
            "target_word_count": request.target_word_count,
            "language": request.language
        }
        
        self.db.create_job(job_id, request_data)
        logger.info(f"Created job {job_id} for topic: {request.topic}")
        
        return job_id
    
    def get_job(self, job_id: str) -> Optional[ArticleJob]:
        """
        Get job by ID.
        
        Args:
            job_id: Job identifier
            
        Returns:
            ArticleJob object or None if not found
        """
        job_data = self.db.get_job(job_id)
        
        if not job_data:
            return None
        
        # Reconstruct request
        request_data = job_data.get("request_data", {})
        request = ArticleRequest(
            topic=request_data.get("topic", ""),
            target_word_count=request_data.get("target_word_count", 1500),
            language=request_data.get("language", "en")
        )
        
        # Reconstruct result if available
        result = None
        if job_data.get("result_data"):
            result_data = job_data["result_data"]
            try:
                result = ArticleResponse(**result_data)
            except Exception as e:
                logger.error(f"Error reconstructing result for job {job_id}: {e}")
        
        # Parse timestamps
        created_at = datetime.fromisoformat(job_data["created_at"]) if job_data.get("created_at") else datetime.utcnow()
        completed_at = datetime.fromisoformat(job_data["completed_at"]) if job_data.get("completed_at") else None
        updated_at = datetime.fromisoformat(job_data["updated_at"]) if job_data.get("updated_at") else datetime.utcnow()
        
        return ArticleJob(
            job_id=job_id,
            status=JobStatus(job_data["status"]),
            request=request,
            result=result,
            error_message=job_data.get("error_message"),
            created_at=created_at,
            completed_at=completed_at,
            updated_at=updated_at
        )
    
    def update_job_status(
        self,
        job_id: str,
        status: JobStatus,
        result: Optional[ArticleResponse] = None,
        error_message: Optional[str] = None
    ) -> None:
        """
        Update job status.
        
        Args:
            job_id: Job identifier
            status: New status
            result: Article result (if completed)
            error_message: Error message (if failed)
        """
        result_data = None
        if result:
            result_data = result.model_dump()
        
        self.db.update_job_status(
            job_id=job_id,
            status=status.value,
            result_data=result_data,
            error_message=error_message
        )
        
        logger.info(f"Updated job {job_id} to status: {status.value}")
    
    def save_intermediate_state(
        self,
        job_id: str,
        current_step: str,
        intermediate_state: dict
    ) -> None:
        """
        Save intermediate state for job resumability.
        
        Args:
            job_id: Job identifier
            current_step: Current step name (e.g., "serp_analysis", "article_generation")
            intermediate_state: Dictionary containing state data
        """
        self.db.save_intermediate_state(job_id, current_step, intermediate_state)
        logger.debug(f"Saved intermediate state for job {job_id} at step {current_step}")
    
    def get_intermediate_state(self, job_id: str) -> Optional[dict]:
        """
        Get intermediate state for a job.
        
        Args:
            job_id: Job identifier
            
        Returns:
            Dictionary with intermediate state and current_step, or None if not found
        """
        return self.db.get_intermediate_state(job_id)
    
    def resume_job(self, job_id: str) -> bool:
        """
        Mark a job for resumption by changing status from failed to pending.
        
        Args:
            job_id: Job identifier
            
        Returns:
            True if job was successfully marked for resumption, False otherwise
        """
        job = self.get_job(job_id)
        if not job:
            logger.error(f"Cannot resume job {job_id}: job not found")
            return False
        
        if job.status not in [JobStatus.FAILED, JobStatus.RUNNING]:
            logger.warning(f"Cannot resume job {job_id}: status is {job.status.value}")
            return False
        
        # Check if intermediate state exists
        state = self.get_intermediate_state(job_id)
        if not state:
            logger.warning(f"Cannot resume job {job_id}: no intermediate state found")
            return False
        
        # Change status to pending so it can be picked up again
        self.db.update_job_status(job_id, "pending")
        logger.info(f"Marked job {job_id} for resumption from step {state.get('current_step')}")
        return True
    
    def get_running_jobs(self) -> list:
        """
        Get all jobs with 'running' status (for auto-resume on server start).
        
        Returns:
            List of job data dictionaries with intermediate state
        """
        return self.db.get_running_jobs()

