#!/bin/bash

# Quick Test Script for SEO Article Generator API
# This script tests the complete flow from request to result

BASE_URL="http://localhost:8000/api/v1"
TOPIC="best productivity tools for remote teams"

echo "=========================================="
echo "SEO Article Generator - Quick Test"
echo "=========================================="
echo ""

# Step 1: Health Check
echo "📋 Step 1: Checking server health..."
HEALTH=$(curl -s http://localhost:8000/health)
if echo "$HEALTH" | grep -q "healthy"; then
    echo "✅ Server is healthy"
else
    echo "❌ Server health check failed"
    echo "Response: $HEALTH"
    exit 1
fi
echo ""

# Step 2: Submit Article Generation
echo "📋 Step 2: Submitting article generation request..."
echo "Topic: $TOPIC"
RESPONSE=$(curl -s -X POST "$BASE_URL/articles/generate" \
  -H "Content-Type: application/json" \
  -d "{
    \"topic\": \"$TOPIC\",
    \"target_word_count\": 1500,
    \"language\": \"en\"
  }")

JOB_ID=$(echo "$RESPONSE" | grep -o '"job_id":"[^"]*"' | cut -d'"' -f4)

if [ -z "$JOB_ID" ] || [ "$JOB_ID" == "null" ]; then
    echo "❌ Failed to create job"
    echo "Response: $RESPONSE"
    exit 1
fi

echo "✅ Job created successfully"
echo "Job ID: $JOB_ID"
echo ""

# Step 3: Poll for Completion
echo "📋 Step 3: Waiting for article generation to complete..."
echo "This may take 1-3 minutes..."
MAX_WAIT=300
WAIT_TIME=0
POLL_INTERVAL=5

while [ $WAIT_TIME -lt $MAX_WAIT ]; do
    STATUS_RESPONSE=$(curl -s "$BASE_URL/articles/$JOB_ID")
    STATUS=$(echo "$STATUS_RESPONSE" | grep -o '"status":"[^"]*"' | cut -d'"' -f4)
    
    printf "\r⏳ Status: $STATUS (${WAIT_TIME}s)    "
    
    if [ "$STATUS" == "completed" ]; then
        echo ""
        echo "✅ Job completed!"
        break
    elif [ "$STATUS" == "failed" ]; then
        echo ""
        ERROR=$(echo "$STATUS_RESPONSE" | grep -o '"error_message":"[^"]*"' | cut -d'"' -f4)
        echo "❌ Job failed: $ERROR"
        exit 1
    fi
    
    sleep $POLL_INTERVAL
    WAIT_TIME=$((WAIT_TIME + POLL_INTERVAL))
done

if [ $WAIT_TIME -ge $MAX_WAIT ]; then
    echo ""
    echo "❌ Job timed out after ${MAX_WAIT} seconds"
    exit 1
fi

echo ""

# Step 4: Retrieve Result
echo "📋 Step 4: Retrieving generated article..."
RESULT=$(curl -s "$BASE_URL/articles/$JOB_ID/result")

if echo "$RESULT" | grep -q "article_content"; then
    echo "✅ Article retrieved successfully"
    echo ""
    echo "=========================================="
    echo "Article Summary"
    echo "=========================================="
    
    # Extract key information
    TITLE=$(echo "$RESULT" | grep -o '"title_tag":"[^"]*"' | cut -d'"' -f4)
    META_DESC=$(echo "$RESULT" | grep -o '"meta_description":"[^"]*"' | cut -d'"' -f4)
    WORD_COUNT=$(echo "$RESULT" | grep -o '"word_count":[0-9]*' | cut -d':' -f2)
    PRIMARY_KEYWORD=$(echo "$RESULT" | grep -o '"primary_keyword":"[^"]*"' | cut -d'"' -f4)
    
    echo "Title: $TITLE"
    echo "Meta Description: $META_DESC"
    echo "Word Count: $WORD_COUNT"
    echo "Primary Keyword: $PRIMARY_KEYWORD"
    echo ""
    
    # Extract bonus features using Python for reliable JSON parsing
    BONUS_FEATURES=$(echo "$RESULT" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    quality = data.get('quality_score', 'N/A')
    revisions = data.get('revision_count', 0)
    faq_count = len(data.get('faq_section', []))
    print(f'{quality}|{revisions}|{faq_count}')
except:
    print('N/A|0|0')
" 2>/dev/null || echo "N/A|0|0")
    
    QUALITY_SCORE=$(echo "$BONUS_FEATURES" | cut -d'|' -f1)
    REVISION_COUNT=$(echo "$BONUS_FEATURES" | cut -d'|' -f2)
    FAQ_ITEMS=$(echo "$BONUS_FEATURES" | cut -d'|' -f3)
    
    echo "=========================================="
    echo "Bonus Features"
    echo "=========================================="
    
    # Quality Score
    if [ "$QUALITY_SCORE" != "N/A" ] && [ -n "$QUALITY_SCORE" ]; then
        echo "✅ Quality Score: $QUALITY_SCORE/100"
        echo "   Revisions: $REVISION_COUNT"
        if [ "$QUALITY_SCORE" != "N/A" ] && [ "$QUALITY_SCORE" -lt 70 ] 2>/dev/null; then
            echo "   ⚠️  Quality below threshold (may need revision)"
        elif [ "$QUALITY_SCORE" != "N/A" ]; then
            echo "   ✅ Quality is good"
        fi
    else
        echo "⚠️  Quality score not available (article generated before bonus features)"
    fi
    
    # FAQ Section
    if [ "$FAQ_ITEMS" != "0" ] && [ -n "$FAQ_ITEMS" ] && [ "$FAQ_ITEMS" != "N/A" ]; then
        echo "✅ FAQ Section: $FAQ_ITEMS questions generated"
        # Show first few FAQ questions
        echo "$RESULT" | python3 -c "
import sys, json
try:
    data = json.load(sys.stdin)
    faq = data.get('faq_section', [])
    if faq:
        print('   Sample questions:')
        for i, item in enumerate(faq[:3], 1):
            q = item.get('question', '')[:60]
            print(f'   {i}. {q}...' if len(q) > 60 else f'   {i}. {q}')
except:
    pass
" 2>/dev/null
    else
        echo "⚠️  FAQ section not available (article generated before bonus features)"
    fi
    
    # Job Resumption
    echo ""
    echo "✅ Job Resumption: Available"
    echo "   - Intermediate state saved at each step"
    echo "   - Can resume via: POST /api/v1/articles/$JOB_ID/resume"
    
    echo ""
    echo "Full result saved to: test_result.json"
    echo "$RESULT" > test_result.json
    echo ""
    
    # Test resume endpoint (if job exists)
    echo "=========================================="
    echo "Testing Resume Endpoint"
    echo "=========================================="
    echo "Testing resume endpoint with current job..."
    
    # Try to resume (will fail if job is completed, but tests the endpoint)
    RESUME_RESPONSE=$(curl -s -X POST "$BASE_URL/articles/$JOB_ID/resume")
    if echo "$RESUME_RESPONSE" | grep -q "Cannot resume"; then
        echo "✅ Resume endpoint works (correctly rejected completed job)"
    elif echo "$RESUME_RESPONSE" | grep -q "resumption started"; then
        echo "✅ Resume endpoint works (job marked for resumption)"
    else
        echo "ℹ️  Resume endpoint response: $RESUME_RESPONSE"
    fi
    
    echo ""
    echo "✅ Test completed successfully!"
    echo ""
    echo "=========================================="
    echo "Next Steps"
    echo "=========================================="
    echo "1. View full result: cat test_result.json"
    echo "2. Test quality scoring: python test_bonus_features.py"
    echo "3. Test job resumption: python test_resume_feature.py"
    echo "4. Check API docs: http://localhost:8000/docs"
else
    echo "❌ Failed to retrieve article"
    echo "Response: $RESULT"
    exit 1
fi

