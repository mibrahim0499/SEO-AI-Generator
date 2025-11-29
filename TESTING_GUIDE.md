# Testing Guide for SEO Article Generator

## Prerequisites

1. Make sure the server is running:
   ```bash
   source venv/bin/activate
   uvicorn app.main:app --reload
   ```

2. Ensure your `.env` file has valid API keys:
   - `SERP_API_KEY` (or it will use mock data)
   - `GROK_API_KEY` (required for article generation)

## Testing Flow

### Step 1: Health Check
Verify the server is running and healthy.

**Request:**
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy"
}
```

---

### Step 2: Submit Article Generation Request
Create a new article generation job.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/v1/articles/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  }'
```

**Expected Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Article generation started. Use the job_id to check status."
}
```

**Save the `job_id` for next steps!**

---

### Step 3: Check Job Status
Poll the job status until it's completed.

**Request:**
```bash
# Replace {job_id} with the actual job_id from Step 2
curl "http://localhost:8000/api/v1/articles/{job_id}"
```

**Possible Responses:**

**While Running:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "running",
  "request": {
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  },
  "created_at": "2025-01-15T10:00:00",
  "updated_at": "2025-01-15T10:01:00"
}
```

**When Completed:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "request": {
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  },
  "created_at": "2025-01-15T10:00:00",
  "completed_at": "2025-01-15T10:02:30",
  "updated_at": "2025-01-15T10:02:30"
}
```

**If Failed:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "failed",
  "error_message": "Error description here",
  "created_at": "2025-01-15T10:00:00",
  "completed_at": "2025-01-15T10:00:30"
}
```

---

### Step 4: Retrieve Generated Article
Get the complete article result (only works when status is "completed").

**Request:**
```bash
# Replace {job_id} with the actual job_id
curl "http://localhost:8000/api/v1/articles/{job_id}/result"
```

**Expected Response:**
```json
{
  "article_content": "<h1>Best Productivity Tools for Remote Teams: Complete Guide</h1><p>...</p>",
  "seo_metadata": {
    "title_tag": "Best Productivity Tools for Remote Teams in 2025",
    "meta_description": "Discover the top productivity tools that help remote teams collaborate effectively..."
  },
  "keyword_analysis": {
    "primary_keyword": "best productivity tools for remote teams",
    "secondary_keywords": ["remote collaboration", "team productivity", "workflow tools"]
  },
  "internal_links": [
    {
      "anchor_text": "Remote Collaboration",
      "target_topic": "remote collaboration tools",
      "suggested_placement": "Section discussing remote collaboration"
    }
  ],
  "external_references": [
    {
      "url": "https://example.com/research",
      "title": "Remote Work Productivity Study 2025",
      "placement_context": "Statistics or research section - cite for data and evidence"
    }
  ],
  "word_count": 1523,
  "serp_results": [
    {
      "rank": 1,
      "url": "https://example.com/...",
      "title": "...",
      "snippet": "..."
    }
  ]
}
```

---

## Complete Test Script

Save this as `test_api.sh`:

```bash
#!/bin/bash

BASE_URL="http://localhost:8000/api/v1"

echo "=== Step 1: Health Check ==="
curl -s http://localhost:8000/health | jq .
echo -e "\n"

echo "=== Step 2: Submit Article Generation ==="
RESPONSE=$(curl -s -X POST "$BASE_URL/articles/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "best productivity tools for remote teams",
    "target_word_count": 1500,
    "language": "en"
  }')

echo "$RESPONSE" | jq .
JOB_ID=$(echo "$RESPONSE" | jq -r '.job_id')
echo -e "\nJob ID: $JOB_ID\n"

if [ "$JOB_ID" == "null" ] || [ -z "$JOB_ID" ]; then
  echo "Error: Failed to create job"
  exit 1
fi

echo "=== Step 3: Polling Job Status ==="
MAX_WAIT=300
WAIT_TIME=0
POLL_INTERVAL=5

while [ $WAIT_TIME -lt $MAX_WAIT ]; do
  STATUS_RESPONSE=$(curl -s "$BASE_URL/articles/$JOB_ID")
  STATUS=$(echo "$STATUS_RESPONSE" | jq -r '.status')
  
  echo "Status: $STATUS (waited ${WAIT_TIME}s)"
  
  if [ "$STATUS" == "completed" ]; then
    echo "✓ Job completed!"
    break
  elif [ "$STATUS" == "failed" ]; then
    ERROR=$(echo "$STATUS_RESPONSE" | jq -r '.error_message')
    echo "✗ Job failed: $ERROR"
    exit 1
  fi
  
  sleep $POLL_INTERVAL
  WAIT_TIME=$((WAIT_TIME + POLL_INTERVAL))
done

if [ $WAIT_TIME -ge $MAX_WAIT ]; then
  echo "✗ Job timed out"
  exit 1
fi

echo -e "\n=== Step 4: Retrieve Article Result ==="
RESULT=$(curl -s "$BASE_URL/articles/$JOB_ID/result")
echo "$RESULT" | jq '{
  seo_metadata,
  keyword_analysis,
  word_count,
  internal_links_count: (.internal_links | length),
  external_references_count: (.external_references | length)
}'

echo -e "\n=== Article Content Preview (first 500 chars) ==="
echo "$RESULT" | jq -r '.article_content' | head -c 500
echo "..."
```

Make it executable:
```bash
chmod +x test_api.sh
./test_api.sh
```

---

## Using Python Test Script

The `example_usage.py` file provides a complete Python example:

```bash
python example_usage.py
```

---

## Testing Different Scenarios

### Test 1: Short Article (500 words)
```bash
curl -X POST "http://localhost:8000/api/v1/articles/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "quick tips for productivity",
    "target_word_count": 500,
    "language": "en"
  }'
```

### Test 2: Long Article (2500 words)
```bash
curl -X POST "http://localhost:8000/api/v1/articles/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "comprehensive guide to remote work",
    "target_word_count": 2500,
    "language": "en"
  }'
```

### Test 3: Different Language
```bash
curl -X POST "http://localhost:8000/api/v1/articles/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "topic": "mejores herramientas de productividad",
    "target_word_count": 1500,
    "language": "es"
  }'
```

### Test 4: Invalid Job ID
```bash
curl "http://localhost:8000/api/v1/articles/invalid-job-id"
# Expected: 404 Not Found
```

### Test 5: Get Result Before Completion
```bash
# Use a job_id that's still running
curl "http://localhost:8000/api/v1/articles/{job_id}/result"
# Expected: 202 Accepted with message about job still running
```

---

## Expected Processing Time

- **SERP Analysis**: 2-5 seconds
- **Topic Extraction**: < 1 second
- **Outline Generation**: < 1 second
- **Article Generation**: 30-120 seconds (depends on Grok API)
- **SEO Metadata**: 10-20 seconds
- **Validation & Links**: < 5 seconds

**Total**: Approximately 1-3 minutes per article

---

## Troubleshooting

### Issue: Job stays in "pending" status
- Check server logs for errors
- Verify API keys are set correctly
- Check if background tasks are running

### Issue: Job fails immediately
- Check `.env` file has valid API keys
- Verify Grok API key is valid
- Check server logs for detailed error messages

### Issue: Article generation takes too long
- Grok API might be slow or rate-limited
- Check your API quota/limits
- Try with a smaller word count first

### Issue: 404 on job_id
- Make sure you're using the correct job_id
- Check if the job was created successfully
- Verify database file exists in `./data/articles.db`

---

## Using the API Documentation

Visit http://localhost:8000/docs for interactive API documentation where you can:
- See all available endpoints
- Test endpoints directly in the browser
- View request/response schemas
- Try different parameters

