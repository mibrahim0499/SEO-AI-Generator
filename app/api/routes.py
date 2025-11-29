"""API routes for article generation."""
from typing import Dict
from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.request import ArticleRequest
from app.models.response import ArticleResponse
from app.models.job import ArticleJob, JobStatus
from app.services.article_orchestrator import ArticleOrchestrator
from app.services.job_manager import JobManager
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services
job_manager = JobManager()
orchestrator = ArticleOrchestrator(job_manager=job_manager)


async def process_article_generation(job_id: str, request: ArticleRequest):
    """Background task to process article generation."""
    try:
        # Update job status to running
        job_manager.update_job_status(job_id, JobStatus.RUNNING)
        
        # Generate article (pass job_id for state saving)
        result = await orchestrator.generate_article(request, job_id=job_id)
        
        # Update job with result
        job_manager.update_job_status(job_id, JobStatus.COMPLETED, result=result)
        
    except Exception as e:
        logger.error(f"Error processing job {job_id}: {e}", exc_info=True)
        job_manager.update_job_status(
            job_id,
            JobStatus.FAILED,
            error_message=str(e)
        )


@router.post("/articles/generate", response_model=Dict[str, str])
async def generate_article(
    request: ArticleRequest,
    background_tasks: BackgroundTasks
):
    """
    Submit an article generation request.
    
    Returns job ID for tracking the generation process.
    """
    try:
        # Create job
        job_id = job_manager.create_job(request)
        
        # Start background task
        background_tasks.add_task(process_article_generation, job_id, request)
        
        return {
            "job_id": job_id,
            "status": "pending",
            "message": "Article generation started. Use the job_id to check status."
        }
        
    except Exception as e:
        logger.error(f"Error creating article generation job: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to create job: {str(e)}")


@router.get("/articles/{job_id}", response_model=ArticleJob)
async def get_job_status(job_id: str):
    """
    Get the status of an article generation job.
    """
    job = job_manager.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    return job


@router.get("/articles/{job_id}/result", response_model=ArticleResponse)
async def get_article_result(job_id: str):
    """
    Get the generated article result.
    
    Only returns result if job is completed.
    """
    job = job_manager.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    if job.status == JobStatus.PENDING:
        raise HTTPException(
            status_code=202,
            detail="Job is still pending. Please check again later."
        )
    
    if job.status == JobStatus.RUNNING:
        raise HTTPException(
            status_code=202,
            detail="Job is still running. Please check again later."
        )
    
    if job.status == JobStatus.FAILED:
        raise HTTPException(
            status_code=500,
            detail=f"Job failed: {job.error_message or 'Unknown error'}"
        )
    
    if job.status == JobStatus.COMPLETED and job.result:
        return job.result
    
    raise HTTPException(
        status_code=500,
        detail="Job completed but result is missing"
    )


@router.post("/articles/{job_id}/resume", response_model=Dict[str, str])
async def resume_job(job_id: str, background_tasks: BackgroundTasks):
    """
    Resume a failed or interrupted job from its last saved state.
    
    Returns job ID and status.
    """
    job = job_manager.get_job(job_id)
    
    if not job:
        raise HTTPException(status_code=404, detail=f"Job {job_id} not found")
    
    if job.status not in [JobStatus.FAILED, JobStatus.RUNNING]:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot resume job with status: {job.status.value}"
        )
    
    # Check if intermediate state exists
    state = job_manager.get_intermediate_state(job_id)
    if not state:
        raise HTTPException(
            status_code=400,
            detail="Cannot resume job: no intermediate state found"
        )
    
    # Mark job for resumption
    if job_manager.resume_job(job_id):
        # Start background task to resume
        background_tasks.add_task(process_article_generation, job_id, job.request)
        
        return {
            "job_id": job_id,
            "status": "pending",
            "message": f"Job resumption started from step: {state.get('current_step')}"
        }
    else:
        raise HTTPException(
            status_code=500,
            detail="Failed to resume job"
        )

