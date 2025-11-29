# SEO Article Generator - Backend Service

## 📹 Video Walkthrough

**Watch the complete system demonstration:**
**[🎥 Loom Video Walkthrough](https://www.loom.com/share/8c7e533e091c4c8199380f7251b281ff)**

This comprehensive video walkthrough demonstrates:
- Complete system architecture and design
- Step-by-step article generation process
- All core features in action
- All bonus features (Job Resumability, Quality Scorer, FAQ Generator)
- API usage examples
- Testing and validation

**Recommended**: Watch the video first to get a complete understanding of the system before diving into the technical details below.

---

## Backend Engineer Position - Take-Home Assessment

### Context

We're building a content generation platform that helps businesses create SEO-optimized articles at scale. One of our core features is an intelligent agent that can analyze search engine results and produce high-quality, keyword-optimized content that ranks well while still reading naturally.

### The Problem

Design and implement a backend service that generates SEO-optimized articles for a given topic. The system should be intelligent about how it approaches content creation - not just generating text, but actually understanding what's ranking on search engines and why.

### What We're Looking For

Build an agent-based system that takes a topic (like "best productivity tools for remote teams") and produces a complete, publish-ready article. The agent should:

1. Research the competitive landscape by analyzing the top 10 search results for relevant keywords
2. Identify what topics and subtopics are being covered by successful content
3. Generate a structured outline that addresses the same search intent
4. Produce a full article that follows SEO best practices without feeling robotic

### Technical Requirements

**Input Structure:**
- Topic or primary keyword
- Target word count (default 1500)
- Language preference

**Expected Output:**
- Article with proper heading hierarchy (H1, H2, H3)
- SEO metadata (title tag, meta description)
- Keyword analysis showing primary and secondary keywords used
- Structured data that can be validated programmatically
- Internal linking suggestions (3-5 relevant anchor texts with suggested target pages)
- External references (2-4 authoritative sources to cite, with context for placement)

**Architecture Considerations:**
- Use structured data models throughout (Pydantic or similar)
- Handle external API failures gracefully
- Persist generation jobs so they can be tracked and resumed
- Validate that output actually meets SEO criteria

**SERP Analysis:**
You'll need to work with search result data. You can use services like SerpAPI, DataForSEO, or ValueSERP to fetch real search results, or mock the data if you prefer. The data structure should include at minimum: rank, URL, title, and snippet for each of the top 10 results. The agent should extract common themes and topics from these results to inform the outline.

If mocking the data, structure it realistically - for example:
```json
{
  "rank": 1,
  "url": "https://example.com/productivity-tools",
  "title": "15 Best Productivity Tools for Remote Teams in 2025",
  "snippet": "Discover the top productivity tools that help remote teams collaborate..."
}
```

**Quality Bar:**
The generated articles should demonstrate actual SEO principles: primary keyword in title and introduction, proper header structure, coverage of related subtopics, and most importantly - they should read like a human wrote them, not a content mill bot.

**Linking Strategy:**
- Internal links: Identify 3-5 opportunities to link to related content (e.g., "SEO keyword research tools", "content optimization checklist"). Include the anchor text and suggested target page/topic.
- External links: Select 2-4 authoritative sources to reference (think industry reports, academic studies, or established publications). Specify where in the article each citation would add credibility.

### Bonus Points

- Job management system with status tracking (pending, running, completed, failed)
- Durability - if the process crashes after collecting SERP data, it should be able to resume
- Content quality scorer that evaluates the draft and triggers revisions
- FAQ section generated from common questions in search results
- Test coverage that validates SEO constraints

### What to Submit

A GitHub repository with:
- Complete working code
- README explaining how to run it
- At least one example showing input -> output
- Brief explanation of your design decisions
- Tests demonstrating the system works

### Time Expectation

This is a substantial assignment. We expect it will take 4-6 hours for a senior engineer. Don't feel pressured to implement every bonus feature - we'd rather see a well-architected core system than a rushed implementation with everything half-done.

### Evaluation

We'll be looking at:
- Code organization and architecture decisions
- How well the agent logic synthesizes SERP data into article structure
- Quality of the generated content (does it actually follow SEO principles?)
- Error handling and validation
- Documentation clarity

If you have questions or need clarification, feel free to reach out. We're evaluating your problem-solving approach as much as your coding ability.

---

## How It Works: Complete System Explanation

### Overview

The SEO Article Generator is an intelligent, agent-based system that transforms a simple topic into a complete, SEO-optimized article. The system doesn't just generate text—it performs competitive research, analyzes what's ranking, understands search intent, and produces content that follows SEO best practices while reading naturally.

### Complete Workflow: From Request to Published Article

#### Step 1: Request Submission
When you submit an article generation request:

```json
{
  "topic": "best productivity tools for remote teams",
  "target_word_count": 1500,
  "language": "en"
}
```

**What Happens:**
1. The API receives the request and validates it using Pydantic models
2. A unique `job_id` is generated (UUID)
3. A job record is created in SQLite with status `pending`
4. The request is queued for background processing
5. The API immediately returns the `job_id` so you can track progress

**Why Async?** Article generation takes 1-3 minutes. Using FastAPI's `BackgroundTasks`, the system processes articles asynchronously, allowing you to check status and retrieve results when ready.

---

#### Step 2: SERP Analysis (Competitive Research)

**Purpose**: Understand what's currently ranking for your topic

**Process**:
1. **API Call**: System calls SerpAPI with your topic as the search query
2. **Data Extraction**: Retrieves top 10 search results, including:
   - Rank position (1-10)
   - URL
   - Title
   - Snippet/description
3. **Fallback Handling**: If SerpAPI fails (missing key, rate limit, network error), the system uses realistic mock data to ensure the process continues
4. **State Saving**: Results are saved to database as intermediate state (for resumability)

**Example SERP Result**:
```json
{
  "rank": 1,
  "url": "https://thedigitalprojectmanager.com/tools/collaboration-tools-for-remote-teams/",
  "title": "26 Best Collaboration Tools for Remote Teams in 2025",
  "snippet": "Proofhub is a collaboration tool for remote teams providing comprehensive project management..."
}
```

**Why This Matters**: The system learns from what's ranking to understand:
- What topics successful articles cover
- What format works (lists, guides, comparisons)
- What keywords and phrases are important
- What questions users are asking

---

#### Step 3: Topic & Subtopic Extraction

**Purpose**: Identify themes, subtopics, and search intent from SERP results

**Process**:
1. **Theme Analysis**: Analyzes all SERP titles and snippets to find common themes
2. **Subtopic Identification**: Extracts specific subtopics mentioned across multiple results
3. **Intent Detection**: Determines search intent:
   - **Informational**: User wants to learn (e.g., "how to", "what is")
   - **Commercial**: User wants to compare/buy (e.g., "best", "top", "review")
   - **Navigational**: User wants to find a specific site
   - **Transactional**: User wants to take action
4. **Pattern Recognition**: Detects content patterns:
   - List format ("10 best...", "Top 5...")
   - Guide format ("Complete guide to...", "Everything you need to know...")
   - Comparison format ("X vs Y", "Which is better...")
   - How-to format ("How to...", "Step-by-step...")

**Example Output**:
```json
{
  "subtopics": [
    "task management",
    "collaboration tools",
    "communication platforms",
    "time tracking",
    "project management"
  ],
  "search_intent": "commercial",
  "content_patterns": ["list_format", "guide_format"]
}
```

**Why This Matters**: This analysis informs the outline structure. If top results are lists, the article should be a list. If they're guides, it should be comprehensive. The system matches the format that's proven to rank.

---

#### Step 4: Outline Generation

**Purpose**: Create a structured outline that matches successful content patterns

**Process**:
1. **H1 Generation**: Creates main title based on:
   - Topic
   - Detected content patterns
   - Search intent
2. **H2 Sections**: Generates major sections based on:
   - Subtopic coverage
   - Content patterns (introduction, main content, conclusion)
   - Target word count (more sections for longer articles)
3. **H3 Subsections**: Creates subsections under each H2 for detailed coverage
4. **FAQ Integration**: If informational intent detected, adds FAQ section to outline

**Example Outline**:
```json
{
  "h1": "Best Productivity Tools for Remote Teams in 2025: Complete Guide",
  "sections": [
    {
      "h2": "Introduction to Best Productivity Tools for Remote Teams",
      "h3": ["Why Best Productivity Tools For Remote Teams Matters", "What to Expect in This Guide"]
    },
    {
      "h2": "Top Best Productivity Tools For Remote Teams Options",
      "h3": ["Top Recommendations", "Detailed Reviews", "Comparison Table"]
    },
    {
      "h2": "Key Features to Consider",
      "h3": ["Essential Features", "Advanced Features", "What to Look For"]
    },
    {
      "h2": "Frequently Asked Questions",
      "h3": []
    },
    {
      "h2": "Conclusion",
      "h3": ["Key Takeaways", "Next Steps", "Final Thoughts"]
    }
  ]
}
```

**Why This Matters**: The outline ensures:
- Proper heading hierarchy (H1 → H2 → H3) for SEO
- Comprehensive coverage of all important subtopics
- Structure that matches what's ranking
- Natural flow from introduction to conclusion

---

#### Step 5: Article Generation (The Magic)

**Purpose**: Generate the actual article content following the outline

**Process**:
1. **Prompt Construction**: Builds a comprehensive prompt for Groq API that includes:
   - The generated outline (must follow exactly)
   - SERP results context (what's ranking)
   - Themes and subtopics to cover
   - Target word count
   - SEO requirements (keyword placement, natural language)
   - Writing style guidelines (human-like, engaging, informative)
2. **API Call**: Sends request to Groq API (llama-3.3-70b-versatile model)
3. **Content Generation**: Groq generates article following the outline
4. **HTML Formatting**: Post-processes content to ensure proper HTML structure
5. **State Saving**: Saves generated article as intermediate state

**Key Features of Generated Content**:
- Follows outline structure exactly (H1, H2, H3)
- Includes primary keyword naturally in title and introduction
- Covers all identified subtopics
- Matches target word count
- Reads naturally (not robotic)
- Includes examples, details, and specifics

**Example Generated Content**:
```html
<h1>Best Productivity Tools for Remote Teams in 2025: Complete Guide</h1>
<p>As the world becomes increasingly digital, the need for the best productivity tools for remote teams has never been more pressing...</p>
<h2>Introduction to Best Productivity Tools For Remote Teams</h2>
<h3>Why Best Productivity Tools For Remote Teams Matters</h3>
<p>Remote work can be challenging, especially when it comes to managing a team...</p>
```

---

#### Step 6: Quality Scoring & Revision (Bonus Feature)

**Purpose**: Ensure article quality meets standards

**Process**:
1. **Quality Evaluation**: Quality scorer evaluates article on 4 dimensions:
   - **Readability (0-25)**: Sentence length, variety, structure
   - **Content Depth (0-25)**: Subtopic coverage, detail level, examples
   - **Engagement (0-25)**: Active voice, variety, transitions
   - **Natural Language (0-25)**: AI pattern detection, sentence variety
2. **Score Calculation**: Total score (0-100) with SEO validation bonus/penalty
3. **Revision Decision**: If score < 70:
   - Builds revision prompt with specific feedback
   - Calls Groq API again with improvement instructions
   - Re-scores revised version
   - Max 2 revision attempts
4. **Quality Metrics**: Includes score, revision count, and feedback in response

**Example Quality Result**:
```json
{
  "quality_score": 85,
  "revision_count": 0,
  "quality_feedback": [
    "Sentence length varies too much",
    "Word variety is low - consider using synonyms"
  ]
}
```

**Why This Matters**: Ensures articles are:
- Readable and engaging
- Comprehensive and detailed
- Natural-sounding (not AI-generated)
- High quality before delivery

---

#### Step 7: SEO Metadata Generation

**Purpose**: Create optimized title tag and meta description

**Process**:
1. **Title Tag**: Generates SEO-optimized title (max 60 characters)
   - Includes primary keyword
   - Compelling and click-worthy
   - Uses Groq API for natural language
2. **Meta Description**: Creates meta description (max 160 characters)
   - Includes primary keyword
   - Compelling summary
   - Encourages clicks

**Example Output**:
```json
{
  "title_tag": "Best Productivity Tools for Remote Teams",
  "meta_description": "Boost team efficiency with the best productivity tools for remote teams, discover top picks for seamless collaboration and maximum productivity"
}
```

---

#### Step 8: SEO Validation

**Purpose**: Verify article meets SEO requirements

**Process**: Validates:
1. **Keyword Placement**: Primary keyword in title, H1, and introduction
2. **Heading Hierarchy**: Proper H1 → H2 → H3 structure
3. **Word Count**: Within 10% tolerance of target
4. **Keyword Density**: 1-2% (optimal range, not stuffed)
5. **Metadata Length**: Title ≤ 60 chars, meta description ≤ 160 chars

**Validation Result**:
```json
{
  "is_valid": true,
  "score": 95,
  "issues": []
}
```

If validation fails, issues are logged but process continues (graceful degradation).

---

#### Step 9: Link Strategy Generation

**Purpose**: Provide internal and external linking suggestions

**Process**:
1. **Internal Links**: Identifies 3-5 opportunities to link to related content
   - Based on extracted subtopics
   - Provides anchor text and target topic
   - Suggests placement context
2. **External References**: Selects 2-4 authoritative sources
   - Prioritizes .edu, .gov, .org domains
   - Top-ranking SERP results
   - Provides placement context and relevance

**Example Output**:
```json
{
  "internal_links": [
    {
      "anchor_text": "Remote Collaboration",
      "target_topic": "remote collaboration tools",
      "suggested_placement": "Section discussing remote collaboration"
    }
  ],
  "external_references": [
    {
      "url": "https://thedigitalprojectmanager.com/tools/collaboration-tools-for-remote-teams/",
      "title": "26 Best Collaboration Tools for Remote Teams in 2025",
      "placement_context": "Relevant section where this information adds value",
      "relevance": "Top-ranking source providing authoritative information"
    }
  ]
}
```

---

#### Step 10: FAQ Section Generation (Bonus Feature)

**Purpose**: Generate FAQ section from search results

**Process**:
1. **Question Extraction**: Analyzes SERP results for question patterns:
   - What, How, Why, When, Where questions
   - Questions in titles (ending with `?`)
   - "People Also Ask" style questions
2. **Answer Generation**: For each extracted question:
   - Uses article content as context
   - Calls Groq API to generate concise, informative answers
   - Limits to 5-7 most relevant questions
3. **HTML Formatting**: Formats as proper FAQ section with H2/H3 structure

**Example Output**:
```json
{
  "faq_section": [
    {
      "question": "What are the best remote work solutions for small teams?",
      "answer": "The best remote work solutions for small teams include collaboration tools like Slack for communication, Asana for project management, and Zoom for video conferencing..."
    }
  ]
}
```

---

#### Step 11: Final Assembly & Response

**Purpose**: Combine all components into final response

**Process**:
1. **Response Assembly**: Combines:
   - Article content (HTML)
   - SEO metadata
   - Keyword analysis
   - Internal links
   - External references
   - FAQ section
   - Quality metrics
   - SERP results
   - Word count
2. **Job Completion**: Updates job status to `completed`
3. **State Persistence**: Final result saved to database
4. **Response Ready**: Article can be retrieved via API

**Complete Response Structure**:
```json
{
  "article_content": "<h1>...</h1>...",
  "seo_metadata": {...},
  "keyword_analysis": {...},
  "internal_links": [...],
  "external_references": [...],
  "faq_section": [...],
  "quality_score": 85,
  "revision_count": 0,
  "quality_feedback": [...],
  "word_count": 1871,
  "serp_results": [...]
}
```

---

### Job Resumability: How It Works (Bonus Feature)

**Problem**: If the server crashes or process fails mid-generation, the job is lost.

**Solution**: Intermediate state saving at each step.

**How It Works**:
1. **State Saving**: After each major step, the system saves:
   - Current step name (e.g., "serp_analysis_completed")
   - All intermediate data (SERP results, themes, outline, article content)
   - Job status
2. **Resume Capability**: If job fails:
   - State is preserved in database
   - Job can be resumed via `POST /articles/{job_id}/resume`
   - System continues from last saved step
   - Skips already-completed work
3. **Auto-Resume**: On server restart:
   - System checks for running jobs
   - Automatically marks them for resumption
   - Jobs can be manually resumed

**Example Resume Flow**:
```
Job fails at "article_generation" step
→ State saved: {serp_results, themes_data, outline}
→ Resume job
→ Skips SERP analysis, topic extraction, outline generation
→ Continues from article generation
→ Completes successfully
```

---

### Data Flow Diagram

```
User Request
    ↓
API Endpoint (POST /articles/generate)
    ↓
Job Manager (Create Job, Save to DB)
    ↓
Background Task Started
    ↓
Article Orchestrator
    ↓
┌─────────────────────────────────────┐
│ Step 1: SERP Analyzer                │
│ → Fetch search results                │
│ → Save state: serp_analysis          │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 2: Topic Extractor             │
│ → Extract themes & subtopics        │
│ → Save state: topic_extraction      │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 3: Outline Generator            │
│ → Generate H1/H2/H3 structure        │
│ → Save state: outline_generation    │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 4: Article Generator            │
│ → Generate content via Groq API      │
│ → Save state: article_generation    │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 5: Quality Scorer               │
│ → Score article (0-100)              │
│ → Trigger revision if < 70          │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 6: SEO Validator                │
│ → Validate SEO requirements          │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 7: Link Strategist              │
│ → Generate internal/external links   │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 8: FAQ Generator                │
│ → Extract questions from SERP       │
│ → Generate answers                  │
└──────────────┬────────────────────────┘
               ↓
┌─────────────────────────────────────┐
│ Step 9: Final Assembly               │
│ → Combine all components            │
│ → Update job status: completed      │
└──────────────┬────────────────────────┘
               ↓
         Final Response
         (Available via API)
```

---

### Key Design Principles

1. **Modularity**: Each service has a single responsibility
2. **Resilience**: Graceful handling of API failures
3. **Durability**: State persistence for resumability
4. **Quality**: Automatic quality scoring and revision
5. **SEO-First**: Every step considers SEO best practices
6. **Natural Language**: Content reads like a human wrote it

---

## Implementation

### Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   
   Create a `.env` file in the project root:
   ```bash
   # SERP API Configuration
   SERP_API_KEY=your_serpapi_key_here
   SERP_API_PROVIDER=serpapi
   
   # Groq Configuration
   GROQ_API_KEY=your_groq_api_key_here
   GROQ_MODEL=llama-3.3-70b-versatile  # Options: llama-3.3-70b-versatile, llama-3.1-8b-instant, qwen/qwen3-32b, etc.
   
   # Application Configuration
   DEFAULT_WORD_COUNT=1500
   DEFAULT_LANGUAGE=en
   DATABASE_PATH=./data/articles.db
   ```

3. **Run the Application**
   ```bash
   uvicorn app.main:app --reload
   ```

   The API will be available at `http://localhost:8000`
   - API Documentation: `http://localhost:8000/docs`
   - Alternative docs: `http://localhost:8000/redoc`

### Example Usage

#### 1. Generate an Article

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

**Response:**
```json
{
  "job_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "pending",
  "message": "Article generation started. Use the job_id to check status."
}
```

#### 2. Check Job Status

```bash
curl "http://localhost:8000/api/v1/articles/{job_id}"
```

**Response:**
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
  "completed_at": "2025-01-15T10:02:30"
}
```

#### 3. Get Generated Article

```bash
curl "http://localhost:8000/api/v1/articles/{job_id}/result"
```

**Response:**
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
  "serp_results": [...]
}
```

### Running Tests

```bash
pytest tests/
```

### Project Structure

```
/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── models/                  # Pydantic data models
│   │   ├── request.py          # Input models
│   │   ├── response.py         # Output models
│   │   └── job.py              # Job tracking models
│   ├── services/               # Business logic services
│   │   ├── serp_analyzer.py    # SERP data fetching
│   │   ├── topic_extractor.py  # Topic/subtopic extraction
│   │   ├── outline_generator.py # Outline creation
│   │   ├── article_generator.py # Article generation (Groq)
│   │   ├── seo_validator.py    # SEO validation
│   │   ├── link_strategist.py  # Internal/external links
│   │   ├── job_manager.py      # Job tracking
│   │   └── article_orchestrator.py # Main orchestrator
│   ├── api/
│   │   └── routes.py           # API endpoints
│   └── database/
│       └── db.py               # SQLite database operations
├── tests/                      # Test files
├── data/                       # SQLite database storage
└── requirements.txt            # Python dependencies
```

## Detailed System Architecture

### High-Level Overview

The SEO Article Generator is built as an **agent-based system** where multiple specialized services work together through a central orchestrator to produce SEO-optimized articles. The system follows a pipeline architecture where each service processes data and passes it to the next, with state persistence at each step for durability.

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    FastAPI Application                   │
│  ┌───────────────────────────────────────────────────┐   │
│  │              API Routes Layer                     │   │
│  │  POST /articles/generate                          │   │
│  │  GET  /articles/{job_id}                           │   │
│  │  GET  /articles/{job_id}/result                    │   │
│  │  POST /articles/{job_id}/resume (Bonus)            │   │
│  └──────────────────┬────────────────────────────────┘   │
│                      │                                      │
│  ┌───────────────────▼────────────────────────────────┐   │
│  │            Job Manager (State Persistence)           │   │
│  │  - Create/Update/Query Jobs                          │   │
│  │  - Save/Load Intermediate State                      │   │
│  │  - Resume Functionality                              │   │
│  └──────────────────┬──────────────────────────────────┘   │
│                      │                                       │
│  ┌───────────────────▼────────────────────────────────┐   │
│  │         Article Orchestrator (Pipeline Coordinator)  │   │
│  │  Coordinates all services in sequence                │   │
│  │  Handles state saving and resumption                 │   │
│  └──────────────────┬──────────────────────────────────┘   │
└──────────────────────┼───────────────────────────────────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ SERP        │ │ Topic       │ │ Outline     │
│ Analyzer    │ │ Extractor   │ │ Generator   │
└──────┬──────┘ └──────┬──────┘ └──────┬──────┘
       │               │               │
       └───────────────┼───────────────┘
                       ▼
              ┌─────────────────┐
              │ Article         │
              │ Generator       │
              │ (Groq API)      │
              └────────┬────────┘
                       │
       ┌───────────────┼───────────────┐
       │               │               │
       ▼               ▼               ▼
┌─────────────┐ ┌─────────────┐ ┌─────────────┐
│ SEO         │ │ Quality     │ │ Link        │
│ Validator   │ │ Scorer      │ │ Strategist  │
│             │ │ (Bonus)     │ │             │
└─────────────┘ └─────────────┘ └─────────────┘
                       │
                       ▼
              ┌─────────────────┐
              │ FAQ Generator   │
              │ (Bonus)         │
              └─────────────────┘
```

## Design Decisions

### Architecture

**Agent-Based Modular Design**: The system is built as a series of independent services (SERP analyzer, topic extractor, outline generator, article generator, etc.) that work together through an orchestrator. This design provides:

- **Modularity**: Each service has a single responsibility and can be tested independently
- **Maintainability**: Changes to one component don't affect others
- **Extensibility**: New services can be added easily (e.g., content quality scorer, FAQ generator)
- **Testability**: Each service can be unit tested in isolation
- **Scalability**: Services can be refactored into microservices if needed

### Data Models

**Pydantic Throughout**: All data structures use Pydantic models for:
- **Type Safety**: Catch errors at runtime before they cause issues
- **Validation**: Automatic validation of input/output data
- **Documentation**: Self-documenting API with automatic OpenAPI schema generation

### SERP Integration

**Real API with Graceful Fallback**: The system uses SerpAPI for real search results but falls back to realistic mock data if:
- API key is missing
- API request fails
- Rate limits are hit

This ensures the system works even during development or if external services are unavailable.

### Job Management & Durability

**SQLite for Simplicity**: Jobs are persisted in SQLite for:
- **No External Dependencies**: Works out of the box without setting up PostgreSQL/MySQL
- **Durability**: Jobs survive server restarts
- **Resumability**: Complete implementation with intermediate state saving

**State Persistence Strategy**:
- **Intermediate State**: Saved after each major step (SERP analysis, topic extraction, outline generation, article generation)
- **Current Step Tracking**: Tracks which step the job was at when it stopped
- **Resume Logic**: Can resume from any saved step, skipping already-completed work
- **Auto-Resume**: On server startup, running jobs are automatically marked for resumption
- **Manual Resume**: API endpoint allows manual resumption of failed jobs

**State Structure**:
```json
{
  "current_step": "article_generation",
  "serp_results": [...],
  "themes_data": {...},
  "outline": {...},
  "article_content": "..."
}
```

### SEO Validation

**Built-in Quality Checks**: The SEO validator ensures generated articles meet requirements:
- Keyword placement in title and introduction
- Proper heading hierarchy (H1, H2, H3)
- Word count within tolerance
- Keyword density in optimal range (1-2%)
- Detection of keyword stuffing

### Content Generation

**Groq with SEO-Optimized Prompts**: The article generator uses carefully crafted prompts that:
- Include SERP context to understand what's ranking
- Follow the generated outline structure exactly
- Emphasize natural, human-like writing
- Include SEO requirements in the prompt itself

**Revision Mechanism** (Bonus Feature):
- **Quality Threshold**: Articles scoring below 70/100 trigger automatic revision
- **Revision Process**: 
  1. Quality scorer evaluates article
  2. If score < 70, specific feedback is generated
  3. Revision prompt includes feedback and improvement instructions
  4. Groq API generates revised version
  5. Re-scored and validated
- **Max Attempts**: Limited to 2 revisions to prevent infinite loops
- **Quality Tracking**: Revision count and quality score included in response

### Error Handling

**Graceful Degradation**: The system handles failures at multiple levels:
- SERP API failures → fallback to mock data
- Groq API failures → clear error messages
- Validation failures → warnings logged but process continues
- Job failures → status tracked with error messages

### Testing Strategy

**Focused Test Coverage**: Tests cover:
- Core business logic (SEO validator, topic extractor)
- Data models (Pydantic validation)
- API endpoints (request/response handling)
- Mock data generation (SERP analyzer fallback)

Tests use mocking where appropriate to avoid external API calls during testing.

## Key Features Implemented

### ✅ Core Requirements (All Implemented)

1. **SERP Analysis**
   - Fetches top 10 search results from SerpAPI
   - Extracts rank, URL, title, and snippet for each result
   - Graceful fallback to mock data if API fails
   - Results inform article structure and content

2. **Topic and Subtopic Extraction**
   - Analyzes SERP results to identify common themes
   - Extracts subtopics using pattern matching and NLP techniques
   - Identifies search intent (informational, commercial, navigational, transactional)
   - Detects content patterns (list format, guide format, comparison, how-to)

3. **Structured Outline Generation**
   - Creates H1/H2/H3 hierarchy based on SERP analysis
   - Adapts structure to content patterns and search intent
   - Adjusts section count based on target word count
   - Ensures outline addresses search intent comprehensively

4. **Full Article Generation**
   - Uses Groq API (llama-3.3-70b-versatile) for content generation
   - Follows generated outline structure exactly
   - Applies SEO best practices (keyword placement, natural language)
   - Generates content matching target word count
   - Produces HTML-formatted output with proper heading hierarchy

5. **SEO Metadata**
   - Generates optimized title tag (max 60 characters)
   - Creates compelling meta description (max 160 characters)
   - Includes primary keyword naturally
   - Uses Groq API for metadata generation

6. **Keyword Analysis**
   - Identifies primary keyword (from input topic)
   - Extracts secondary keywords from SERP analysis
   - Provides keyword breakdown for SEO tracking

7. **Internal Linking Strategy**
   - Generates 3-5 internal linking suggestions
   - Provides anchor text and target topic/page
   - Suggests placement context within article
   - Based on extracted subtopics and themes

8. **External References**
   - Identifies 2-4 authoritative sources from SERP results
   - Prioritizes .edu, .gov, .org domains and top-ranking results
   - Provides placement context for citations
   - Includes relevance explanation

9. **SEO Validation**
   - Validates keyword placement (title, H1, introduction)
   - Checks heading hierarchy (H1, H2, H3)
   - Verifies word count (within 10% tolerance)
   - Validates keyword density (1-2% ideal range)
   - Detects keyword stuffing patterns
   - Validates metadata length constraints

10. **Job Management**
    - Tracks job status (pending → running → completed/failed)
    - Persists jobs in SQLite database
    - Provides job status API endpoints
    - Stores complete request and result data

### ✅ Bonus Features (All Implemented)

1. **Job Resumability (Durability)**
   - **Intermediate State Saving**: Saves state after each major step:
     - After SERP analysis
     - After topic extraction
     - After outline generation
     - After article generation
   - **Resume Capability**: Jobs can resume from any saved step
   - **Auto-Resume**: On server restart, running jobs are marked for resumption
   - **Manual Resume**: `POST /api/v1/articles/{job_id}/resume` endpoint
   - **State Persistence**: All intermediate data stored in SQLite

2. **Content Quality Scorer**
   - **Multi-Dimensional Scoring** (0-100 points):
     - Readability (0-25): Sentence length, variety, structure
     - Content Depth (0-25): Subtopic coverage, detail level, examples
     - Engagement (0-25): Active voice, variety, transitions
     - Natural Language (0-25): AI pattern detection, sentence variety
   - **Automatic Revision**: Triggers revision if score < 70
   - **Max 2 Revisions**: Prevents infinite loops
   - **Detailed Feedback**: Provides specific improvement suggestions
   - **Quality Metrics**: Included in article response

3. **FAQ Section Generator**
   - **Question Extraction**: Extracts questions from SERP results using pattern matching
   - **Answer Generation**: Uses Groq API to generate context-aware answers
   - **Integration**: Automatically added to article outline and content
   - **HTML Formatting**: Properly formatted FAQ section with H2/H3 structure
   - **Limit**: 5-7 most relevant questions

4. **Comprehensive Test Coverage**
   - Tests for SERP analyzer (with mocked responses)
   - Tests for SEO validator (all validation rules)
   - Tests for API endpoints (request/response handling)
   - Tests for job resumption functionality
   - Tests for FAQ generator
   - Tests for quality scorer
   - Tests for data models (Pydantic validation)

## Future Enhancements

Potential improvements for production:

### Already Implemented ✅
- ✅ Resume capability for failed jobs
- ✅ Content quality scorer with automatic revisions
- ✅ FAQ section generation from search results

### Production-Ready Improvements
- **Multiple SERP Providers**: Support for DataForSEO, ValueSERP as alternatives to SerpAPI
- **Caching Layer**: Cache SERP results to reduce API calls and improve response times
- **Rate Limiting**: Implement request throttling to prevent API abuse
- **Webhook Support**: Send notifications when jobs complete (webhook URLs in request)
- **Batch Processing**: Generate multiple articles in parallel
- **Content Templates**: Pre-defined templates for different content types (blog posts, guides, reviews)
- **Multi-language Support**: Enhanced support for non-English languages
- **Image Suggestions**: Generate image suggestions based on article content
- **Schema Markup**: Automatically generate JSON-LD schema markup for articles
- **A/B Testing**: Test different article structures and measure performance
- **Analytics Integration**: Track article performance and SEO metrics
- **Content Calendar**: Schedule article generation for future dates
- **Export Formats**: Export articles in multiple formats (Markdown, WordPress, HTML, PDF)