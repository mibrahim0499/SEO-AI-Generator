#!/usr/bin/env python3
"""
Test script to demonstrate job resumption feature.
Creates a job with intermediate state and tests resumption.
"""
import json
from app.services.job_manager import JobManager
from app.models.request import ArticleRequest
from app.models.job import JobStatus
from app.models.response import SERPResult

def test_job_resumption():
    """Test the complete job resumption flow."""
    print("=" * 80)
    print("TESTING JOB RESUMPTION FEATURE")
    print("=" * 80)
    
    job_manager = JobManager()
    
    # Create a new job
    print("\n1️⃣  Creating a new job...")
    request = ArticleRequest(
        topic="test productivity tools",
        target_word_count=1000,
        language="en"
    )
    job_id = job_manager.create_job(request)
    print(f"   ✅ Job created: {job_id}")
    
    # Simulate saving intermediate state (as if job crashed after SERP analysis)
    print("\n2️⃣  Simulating job crash after SERP analysis...")
    serp_results = [
        {"rank": 1, "url": "https://example.com/1", "title": "Test Tool 1", "snippet": "Best tool for productivity"},
        {"rank": 2, "url": "https://example.com/2", "title": "Test Tool 2", "snippet": "Top productivity solution"}
    ]
    
    intermediate_state = {
        "serp_results": serp_results,
        "themes_data": {
            "subtopics": ["task management", "collaboration"],
            "search_intent": "informational"
        },
        "current_step": "serp_analysis"
    }
    
    job_manager.save_intermediate_state(job_id, "serp_analysis", intermediate_state)
    job_manager.update_job_status(job_id, JobStatus.RUNNING)
    print(f"   ✅ Saved intermediate state at step: serp_analysis")
    print(f"   ✅ Job status: RUNNING")
    
    # Check intermediate state
    print("\n3️⃣  Checking saved intermediate state...")
    state = job_manager.get_intermediate_state(job_id)
    if state:
        print(f"   ✅ State retrieved successfully")
        print(f"   - Current step: {state.get('current_step')}")
        print(f"   - SERP results: {len(state.get('serp_results', []))} results")
        print(f"   - Has themes_data: {'themes_data' in state}")
    else:
        print(f"   ❌ No state found")
        return
    
    # Simulate job failure
    print("\n4️⃣  Simulating job failure...")
    job_manager.update_job_status(job_id, JobStatus.FAILED, error_message="Simulated crash")
    job = job_manager.get_job(job_id)
    print(f"   ✅ Job status: {job.status.value}")
    print(f"   - Error: {job.error_message}")
    
    # Test resume functionality
    print("\n5️⃣  Testing resume functionality...")
    can_resume = job_manager.resume_job(job_id)
    if can_resume:
        print(f"   ✅ Job can be resumed!")
        job = job_manager.get_job(job_id)
        print(f"   - New status: {job.status.value}")
        print(f"   - Ready to resume from step: {state.get('current_step')}")
    else:
        print(f"   ❌ Cannot resume job")
        return
    
    # Show what would happen on resume
    print("\n6️⃣  Resume Flow (what would happen):")
    print(f"   - Job would continue from: {state.get('current_step')}")
    print(f"   - Would skip SERP analysis (already done)")
    print(f"   - Would continue with topic extraction")
    print(f"   - Then outline generation")
    print(f"   - Then article generation")
    print(f"   - And complete the rest of the pipeline")
    
    print("\n" + "=" * 80)
    print("✅ JOB RESUMPTION TEST COMPLETE")
    print("=" * 80)
    print(f"\nTo actually resume this job, use:")
    print(f"   curl -X POST http://localhost:8000/api/v1/articles/{job_id}/resume")
    print(f"\nOr check job status:")
    print(f"   curl http://localhost:8000/api/v1/articles/{job_id}")

if __name__ == "__main__":
    test_job_resumption()

