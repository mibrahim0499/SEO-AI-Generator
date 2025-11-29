# SEO Article Generator - Application Flow

## High-Level Architecture

```
┌─────────────┐
│   Client    │
│  (Browser/  │
│   API Call) │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────┐
│           FastAPI Application                    │
│  ┌───────────────────────────────────────────┐  │
│  │         API Routes (routes.py)             │  │
│  │  - POST /articles/generate                │  │
│  │  - GET  /articles/{job_id}                │  │
│  │  - GET  /articles/{job_id}/result        │  │
│  └──────┬────────────────────────────────────┘  │
│         │                                        │
│         ▼                                        │
│  ┌───────────────────────────────────────────┐  │
│  │      Job Manager (job_manager.py)          │  │
│  │  - Creates job in SQLite                  │  │
│  │  - Tracks status (pending→running→done)   │  │
│  └──────┬────────────────────────────────────┘  │
│         │                                        │
│         ▼                                        │
│  ┌───────────────────────────────────────────┐  │
│  │  Article Orchestrator (orchestrator.py)    │  │
│  │  Coordinates all services                   │  │
│  └──────┬────────────────────────────────────┘  │
└─────────┼────────────────────────────────────────┘
          │
          ▼
┌─────────────────────────────────────────────────┐
│         Service Layer (7 Services)               │
└─────────────────────────────────────────────────┘
```

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 1: API REQUEST                          │
│  POST /api/v1/articles/generate                                 │
│  {                                                                │
│    "topic": "best productivity tools",                           │
│    "target_word_count": 1500,                                    │
│    "language": "en"                                             │
│  }                                                                │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│                    STEP 2: JOB CREATION                          │
│  • JobManager.create_job()                                       │
│  • Generate unique job_id (UUID)                                 │
│  • Save to SQLite database                                      │
│  • Status: PENDING                                              │
│  • Return job_id to client                                      │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 3: BACKGROUND TASK STARTED                   │
│  • FastAPI BackgroundTasks.add_task()                          │
│  • Update job status: PENDING → RUNNING                        │
│  • Start async article generation                               │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│         STEP 4: SERP ANALYSIS (serp_analyzer.py)                │
│  • Query SerpAPI with topic                                     │
│  • Fetch top 10 search results                                  │
│  • Extract: rank, URL, title, snippet                         │
│  • Fallback to mock data if API fails                           │
│  Output: List[SERPResult]                                       │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│      STEP 5: TOPIC EXTRACTION (topic_extractor.py)             │
│  • Analyze SERP results                                         │
│  • Extract common themes and keywords                           │
│  • Identify subtopics                                            │
│  • Determine search intent (informational/commercial/etc)       │
│  • Identify content patterns (list, guide, comparison, etc)     │
│  Output: {                                                      │
│    common_themes: [...],                                         │
│    subtopics: [...],                                            │
│    search_intent: "informational",                              │
│    content_patterns: ["list_format"]                            │
│  }                                                               │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│      STEP 6: OUTLINE GENERATION (outline_generator.py)          │
│  • Generate H1 title based on patterns                          │
│  • Create H2 sections (main sections)                          │
│  • Generate H3 subsections for each H2                          │
│  • Adjust structure based on word count                         │
│  Output: {                                                      │
│    h1: "Best Productivity Tools: Complete Guide",              │
│    sections: [                                                  │
│      {h2: "Introduction", h3: [...]},                           │
│      {h2: "Top Tools", h3: [...]},                             │
│      ...                                                        │
│    ]                                                             │
│  }                                                               │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│    STEP 7: ARTICLE GENERATION (article_generator.py)             │
│  • Build comprehensive prompt with:                            │
│    - Outline structure                                          │
│    - SERP context                                                │
│    - SEO requirements                                            │
│    - Target word count                                           │
│  • Call Groq API (llama-3.3-70b-versatile)                     │
│  • Generate full article content                                │
│  • Format HTML structure (H1, H2, H3, paragraphs)              │
│  Output: HTML article content                                   │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│    STEP 8: SEO METADATA GENERATION (article_generator.py)       │
│  • Generate title tag (max 60 chars)                           │
│  • Generate meta description (max 160 chars)                   │
│  • Call Groq API for each                                       │
│  Output: {title_tag, meta_description}                         │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│      STEP 9: SEO VALIDATION (seo_validator.py)                 │
│  • Check keyword in H1 and first paragraph                      │
│  • Validate heading structure (H1, H2, H3)                      │
│  • Verify word count (within 10% tolerance)                    │
│  • Check keyword density (1-2% ideal)                           │
│  • Detect keyword stuffing                                      │
│  • Validate metadata length                                     │
│  Output: Validation report with issues/warnings                 │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│   STEP 10: LINK STRATEGY (link_strategist.py)                   │
│  Internal Links (3-5):                                          │
│  • Extract from subtopics and themes                            │
│  • Generate anchor text                                          │
│  • Suggest placement context                                    │
│                                                                  │
│  External References (2-4):                                     │
│  • Use top SERP results as authoritative sources                │
│  • Prioritize .edu, .gov, .org domains                         │
│  • Determine placement context                                  │
│  Output: {                                                      │
│    internal_links: [{anchor_text, target_topic, ...}],         │
│    external_references: [{url, title, placement_context}]      │
│  }                                                               │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│         STEP 11: ASSEMBLE RESPONSE                              │
│  • Combine all components:                                      │
│    - Article content                                            │
│    - SEO metadata                                               │
│    - Keyword analysis                                            │
│    - Internal/external links                                    │
│    - Word count                                                  │
│    - SERP results                                                │
│  • Create ArticleResponse object                                │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│         STEP 12: SAVE & UPDATE JOB                              │
│  • Save result to SQLite database                               │
│  • Update job status: RUNNING → COMPLETED                      │
│  • Store completed_at timestamp                                │
└────────────────────┬────────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────────┐
│              STEP 13: CLIENT RETRIEVES RESULT                   │
│  GET /api/v1/articles/{job_id}/result                          │
│  • Returns complete ArticleResponse                             │
│  • Includes all generated content                              │
└─────────────────────────────────────────────────────────────────┘
```

## Detailed Service Flow

### 1. API Layer (`app/api/routes.py`)
- **Entry Point**: FastAPI routes handle HTTP requests
- **Job Management**: Creates and tracks jobs asynchronously
- **Background Processing**: Uses FastAPI BackgroundTasks for long-running operations

### 2. Job Manager (`app/services/job_manager.py`)
- **Persistence**: SQLite database stores job state
- **Status Tracking**: pending → running → completed/failed
- **Resumability**: Jobs can be queried at any time

### 3. Article Orchestrator (`app/services/article_orchestrator.py`)
- **Coordinator**: Manages the entire generation pipeline
- **Error Handling**: Catches and logs errors at each step
- **Data Flow**: Passes data between services in sequence

### 4. Core Services (7 Services)

#### a) SERP Analyzer (`serp_analyzer.py`)
- Fetches real search results from SerpAPI
- Falls back to mock data if API fails
- Returns structured SERP data

#### b) Topic Extractor (`topic_extractor.py`)
- Analyzes SERP results using text processing
- Extracts themes, subtopics, and patterns
- Identifies search intent

#### c) Outline Generator (`outline_generator.py`)
- Creates H1/H2/H3 structure
- Adapts to content patterns (list, guide, etc.)
- Adjusts for target word count

#### d) Article Generator (`article_generator.py`)
- Builds comprehensive prompts
- Calls Groq API for content generation
- Formats HTML output
- Generates SEO metadata

#### e) SEO Validator (`seo_validator.py`)
- Validates keyword placement
- Checks heading hierarchy
- Verifies word count
- Detects keyword stuffing

#### f) Link Strategist (`link_strategist.py`)
- Generates internal linking opportunities
- Identifies authoritative external sources
- Provides placement context

### 5. Data Models (`app/models/`)
- **Request Models**: Validate input (topic, word count, language)
- **Response Models**: Structure output (article, metadata, links)
- **Job Models**: Track job state and status

## Data Flow Example

```
Input:
{
  "topic": "best productivity tools",
  "target_word_count": 1500,
  "language": "en"
}

↓ SERP Analysis
SERP Results: [
  {rank: 1, title: "15 Best Tools...", snippet: "..."},
  {rank: 2, title: "Top Productivity...", snippet: "..."},
  ...
]

↓ Topic Extraction
Themes: {
  common_themes: ["productivity", "tools", "remote"],
  subtopics: ["collaboration", "task management"],
  search_intent: "commercial",
  content_patterns: ["list_format"]
}

↓ Outline Generation
Outline: {
  h1: "Best Productivity Tools: Complete Guide",
  sections: [
    {h2: "Introduction", h3: ["Why Tools Matter", ...]},
    {h2: "Top Tools", h3: ["Recommendations", ...]},
    ...
  ]
}

↓ Article Generation (Groq API)
Article: "<h1>Best Productivity Tools...</h1><p>...</p>"

↓ SEO Metadata
Metadata: {
  title_tag: "Best Productivity Tools in 2025",
  meta_description: "Discover the top productivity tools..."
}

↓ Validation
Validation: {
  is_valid: true,
  word_count: 1523,
  keyword_density: 1.5%,
  issues: []
}

↓ Link Strategy
Links: {
  internal: [{anchor: "Task Management", target: "..."}],
  external: [{url: "...", title: "..."}]
}

↓ Final Output
ArticleResponse: {
  article_content: "...",
  seo_metadata: {...},
  keyword_analysis: {...},
  internal_links: [...],
  external_references: [...],
  word_count: 1523,
  serp_results: [...]
}
```

## Error Handling Flow

```
┌─────────────────┐
│  Error Occurs   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Try/Except in Orchestrator     │
│  • Logs error details           │
│  • Raises exception             │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Background Task Catches        │
│  • Updates job status: FAILED   │
│  • Stores error message          │
└────────┬────────────────────────┘
         │
         ▼
┌─────────────────────────────────┐
│  Client Queries Job Status      │
│  GET /articles/{job_id}         │
│  • Returns error_message        │
└─────────────────────────────────┘
```

## Timing Estimates

- **SERP Analysis**: 2-5 seconds
- **Topic Extraction**: < 1 second
- **Outline Generation**: < 1 second
- **Article Generation**: 30-120 seconds (Groq API)
- **SEO Metadata**: 10-20 seconds (2 API calls)
- **Validation**: < 1 second
- **Link Strategy**: < 1 second
- **Total**: ~1-3 minutes per article

## Key Design Patterns

1. **Agent-Based Architecture**: Each service is independent and testable
2. **Orchestrator Pattern**: Central coordinator manages workflow
3. **Job Queue Pattern**: Async processing with status tracking
4. **Fallback Strategy**: Mock data if external APIs fail
5. **Validation Layer**: Ensures quality before returning results

