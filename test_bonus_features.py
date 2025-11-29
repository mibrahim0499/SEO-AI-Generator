#!/usr/bin/env python3
"""
Test script to demonstrate bonus features on existing article.
Tests: Quality Scoring, FAQ Generation, and Job Resumption
"""
import json
import sys
from app.models.response import ArticleResponse, SERPResult
from app.services.quality_scorer import QualityScorer
from app.services.faq_generator import FAQGenerator

def load_test_result():
    """Load the test result from JSON file."""
    try:
        with open("test_result.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("❌ test_result.json not found")
        sys.exit(1)

def test_quality_scoring(article_data):
    """Test quality scoring on the existing article."""
    print("=" * 80)
    print("BONUS FEATURE 1: CONTENT QUALITY SCORER")
    print("=" * 80)
    
    scorer = QualityScorer()
    
    article_content = article_data["article_content"]
    topic = article_data["keyword_analysis"]["primary_keyword"]
    
    # Create mock themes_data from secondary keywords
    themes_data = {
        "subtopics": article_data["keyword_analysis"]["secondary_keywords"]
    }
    
    # Create mock SEO validation
    seo_validation = {
        "is_valid": True,
        "score": 100
    }
    
    print(f"\n📊 Scoring article about: {topic}")
    print(f"Word count: {article_data['word_count']}")
    
    result = scorer.score_article(
        article_content,
        topic,
        themes_data,
        seo_validation
    )
    
    print(f"\n✅ Quality Score: {result['quality_score']}/100")
    print(f"   Needs Revision: {result['needs_revision']}")
    
    print(f"\n📈 Detailed Scores:")
    for dimension, score in result['scores'].items():
        print(f"   - {dimension.replace('_', ' ').title()}: {score}/25")
    
    if result['feedback']:
        print(f"\n💡 Feedback:")
        for feedback_item in result['feedback']:
            print(f"   • {feedback_item}")
    else:
        print(f"\n✅ No issues found!")
    
    return result

def test_faq_generation(article_data):
    """Test FAQ generation from SERP results."""
    print("\n" + "=" * 80)
    print("BONUS FEATURE 2: FAQ SECTION GENERATOR")
    print("=" * 80)
    
    generator = FAQGenerator()
    
    # Convert SERP results to SERPResult objects
    serp_results = [
        SERPResult(**result) for result in article_data["serp_results"]
    ]
    
    print(f"\n🔍 Extracting questions from {len(serp_results)} SERP results...")
    
    questions = generator.extract_questions_from_serp(serp_results)
    
    print(f"\n✅ Extracted {len(questions)} questions:")
    for i, q in enumerate(questions, 1):
        print(f"   {i}. {q}")
    
    if questions:
        print(f"\n📝 Generating FAQ section...")
        print("   (This would call Groq API to generate answers)")
        print("   (Skipping API call for demo - would generate answers in production)")
        
        # Show what the FAQ section would look like
        faq_items = [
            {"question": q, "answer": f"[Answer for: {q}]"}
            for q in questions[:5]
        ]
        
        html = generator.format_faq_html(faq_items)
        print(f"\n📄 FAQ HTML Preview (first 500 chars):")
        print(html[:500] + "...")
    else:
        print("\n⚠️  No questions extracted from SERP results")
    
    return questions

def test_job_resumption():
    """Test job resumption functionality."""
    print("\n" + "=" * 80)
    print("BONUS FEATURE 3: JOB RESUMPTION (DURABILITY)")
    print("=" * 80)
    
    from app.services.job_manager import JobManager
    from app.models.job import JobStatus
    
    job_manager = JobManager()
    
    # Get the failed job
    failed_job_id = "4f2b22d1-c685-4369-859c-848dd54945c5"
    job = job_manager.get_job(failed_job_id)
    
    if job:
        print(f"\n📋 Job Details:")
        print(f"   Job ID: {job.job_id}")
        print(f"   Status: {job.status.value}")
        print(f"   Topic: {job.request.topic}")
        print(f"   Error: {job.error_message or 'None'}")
        
        # Check for intermediate state
        state = job_manager.get_intermediate_state(failed_job_id)
        if state:
            print(f"\n💾 Intermediate State Found:")
            print(f"   Current Step: {state.get('current_step')}")
            print(f"   Has SERP Results: {'serp_results' in state}")
            print(f"   Has Themes Data: {'themes_data' in state}")
            print(f"   Has Outline: {'outline' in state}")
            print(f"   Has Article Content: {'article_content' in state}")
            
            print(f"\n✅ This job can be resumed!")
            print(f"   Use: POST /api/v1/articles/{failed_job_id}/resume")
        else:
            print(f"\n⚠️  No intermediate state found")
            print(f"   This job was created before state saving was implemented")
            print(f"   New jobs will automatically save state at each step")
    else:
        print(f"\n❌ Job not found")
    
    # Show running jobs
    running_jobs = job_manager.get_running_jobs()
    print(f"\n🔄 Running Jobs: {len(running_jobs)}")
    for job_data in running_jobs:
        print(f"   - {job_data['job_id']} (step: {job_data.get('current_step', 'N/A')})")

def main():
    """Run all bonus feature tests."""
    print("\n" + "=" * 80)
    print("TESTING BONUS FEATURES ON EXISTING ARTICLE")
    print("=" * 80)
    
    # Load test result
    article_data = load_test_result()
    
    # Test 1: Quality Scoring
    quality_result = test_quality_scoring(article_data)
    
    # Test 2: FAQ Generation
    questions = test_faq_generation(article_data)
    
    # Test 3: Job Resumption
    test_job_resumption()
    
    # Summary
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"✅ Quality Score: {quality_result['quality_score']}/100")
    print(f"   {'⚠️  Needs Revision' if quality_result['needs_revision'] else '✅ Quality is good'}")
    print(f"✅ FAQ Questions Extracted: {len(questions)}")
    print(f"✅ Job Resumption: Available for jobs with intermediate state")
    print("\n" + "=" * 80)

if __name__ == "__main__":
    main()

