"""FastAPI application entry point."""
import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes
from app.config import settings
from app.services.job_manager import JobManager
from app.services.article_orchestrator import ArticleOrchestrator
from app.models.job import JobStatus

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


async def auto_resume_jobs():
    """Auto-resume jobs that were running when server crashed."""
    try:
        job_manager = JobManager()
        running_jobs = job_manager.get_running_jobs()
        
        if running_jobs:
            logger.info(f"Found {len(running_jobs)} running jobs to resume")
            
            for job_data in running_jobs:
                job_id = job_data["job_id"]
                state = job_data.get("intermediate_state")
                
                if state:
                    # Get the original request
                    job = job_manager.get_job(job_id)
                    if job and job.request:
                        logger.info(f"Marking job {job_id} for resumption from step {state.get('current_step')}")
                        # Mark as pending - can be resumed via API endpoint
                        job_manager.resume_job(job_id)
        else:
            logger.info("No running jobs to resume")
    except Exception as e:
        logger.error(f"Error during auto-resume: {e}", exc_info=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    # Startup
    logger.info("Starting SEO Article Generator API...")
    await auto_resume_jobs()
    yield
    # Shutdown
    logger.info("Shutting down SEO Article Generator API...")


app = FastAPI(
    title="SEO Article Generator",
    description="Backend service for generating SEO-optimized articles",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(routes.router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "SEO Article Generator API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}

