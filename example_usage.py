"""
Example script demonstrating how to use the SEO Article Generator API.

This script shows how to:
1. Submit an article generation request
2. Poll for job status
3. Retrieve the generated article
"""

import requests
import time
import json

BASE_URL = "http://localhost:8000/api/v1"


def generate_article(topic: str, word_count: int = 1500, language: str = "en"):
    """Generate an article and return the result."""
    
    # Step 1: Submit generation request
    print(f"Submitting article generation request for: {topic}")
    response = requests.post(
        f"{BASE_URL}/articles/generate",
        json={
            "topic": topic,
            "target_word_count": word_count,
            "language": language
        }
    )
    response.raise_for_status()
    job_data = response.json()
    job_id = job_data["job_id"]
    print(f"Job created: {job_id}")
    print(f"Status: {job_data['status']}\n")
    
    # Step 2: Poll for completion
    print("Waiting for article generation to complete...")
    max_wait = 300  # 5 minutes max
    wait_time = 0
    poll_interval = 5  # Check every 5 seconds
    
    while wait_time < max_wait:
        time.sleep(poll_interval)
        wait_time += poll_interval
        
        response = requests.get(f"{BASE_URL}/articles/{job_id}")
        response.raise_for_status()
        job = response.json()
        status = job["status"]
        
        print(f"Status: {status} (waited {wait_time}s)")
        
        if status == "completed":
            print("Article generation completed!\n")
            break
        elif status == "failed":
            error = job.get("error_message", "Unknown error")
            raise Exception(f"Job failed: {error}")
    
    if wait_time >= max_wait:
        raise Exception("Job timed out")
    
    # Step 3: Retrieve the article
    print("Retrieving generated article...")
    response = requests.get(f"{BASE_URL}/articles/{job_id}/result")
    response.raise_for_status()
    article = response.json()
    
    return article


def print_article_summary(article):
    """Print a summary of the generated article."""
    print("=" * 80)
    print("ARTICLE SUMMARY")
    print("=" * 80)
    print(f"\nSEO Metadata:")
    print(f"  Title: {article['seo_metadata']['title_tag']}")
    print(f"  Meta Description: {article['seo_metadata']['meta_description']}")
    
    print(f"\nKeyword Analysis:")
    print(f"  Primary Keyword: {article['keyword_analysis']['primary_keyword']}")
    print(f"  Secondary Keywords: {', '.join(article['keyword_analysis']['secondary_keywords'][:5])}")
    
    print(f"\nArticle Stats:")
    print(f"  Word Count: {article['word_count']}")
    print(f"  Internal Links: {len(article['internal_links'])}")
    print(f"  External References: {len(article['external_references'])}")
    
    print(f"\nInternal Links:")
    for link in article['internal_links']:
        print(f"  - {link['anchor_text']} → {link['target_topic']}")
    
    print(f"\nExternal References:")
    for ref in article['external_references']:
        print(f"  - {ref['title']}")
        print(f"    URL: {ref['url']}")
        print(f"    Placement: {ref['placement_context']}")
    
    print(f"\nArticle Content Preview (first 500 chars):")
    content = article['article_content']
    # Remove HTML tags for preview
    import re
    text = re.sub(r'<[^>]+>', ' ', content)
    print(text[:500] + "...")


if __name__ == "__main__":
    try:
        # Example: Generate an article about productivity tools
        article = generate_article(
            topic="best productivity tools for remote teams",
            word_count=1500,
            language="en"
        )
        
        print_article_summary(article)
        
        # Optionally save to file
        with open("generated_article.json", "w") as f:
            json.dump(article, f, indent=2)
        print("\nFull article saved to generated_article.json")
        
    except requests.exceptions.RequestException as e:
        print(f"API Error: {e}")
        print("\nMake sure the server is running:")
        print("  uvicorn app.main:app --reload")
    except Exception as e:
        print(f"Error: {e}")

