
### Day 1 — Implementation Results

- Implemented FastAPI backend and Swagger documentation.
- Configured PostgreSQL and pgvector using Docker Compose.
- Established SQLAlchemy and Psycopg database connectivity.
- Implemented database-aware health checks.
- Verified HTTP 200 and HTTP 503 failure handling.
- Resolved Ruff import sorting warnings.
- Designed nine relational tables with eight foreign keys.
- Generated 47,371 synthetic Indian retail records.
- Implemented reproducible Python data ingestion.
- Used atomic transactions and parameterised SQL.
- Executed the first multi-table business intelligence query.

### Day 2 Objectives

- Create a restricted read-only PostgreSQL role.
- Integrate and test the Google Gemini API.
- Implement dynamic database schema extraction.
- Generate PostgreSQL queries from natural language.
- Implement SQLGlot validation.
- Execute validated SQL using restricted credentials.
- Build the first functional POST /query endpoint.


## Day 2 - Gemini and Text-to-SQL

### Completed Implementation

- Restricted PostgreSQL execution role.
- Separate SQLAlchemy read-only engine.
- Gemini API integration and token tracking.
- Configurable primary and fallback models.
- Dynamic database schema introspection.
- Zero-shot domain-aware prompt engineering.
- Pydantic structured SQL generation.
- SQLGlot AST-based validation.
- Automated SQL security tests.
- Restricted SQL execution and serialization.
- End-to-end Text-to-SQL query pipeline.
- FastAPI POST /query endpoint.
- Deterministic database-grounded answer formatting.

### Verified Results

- 18 SQL validator tests passed.
- English and Hinglish SQL generation demonstrated.
- Customer count verified: 2,000.
- UP 2025 revenue verified: INR 5,227,994.35.
- Generated result matched independent reference SQL.
- Observed end-to-end latency: 2.0255 seconds.

### Day 3 Objectives

- Understand embeddings and vector similarity.
- Integrate an embedding model.
- Create the pgvector knowledge schema.
- Build a domain-specific knowledge base.
- Store verified SQL examples.
- Implement semantic retrieval.
- Introduce RAG-enhanced SQL generation.


## Day 3 — Retrieval-Augmented Generation

### Completed Implementation

- Gemini embedding model integration.
- 768-dimensional normalized embeddings.
- Cosine similarity and multilingual experiments.
- PostgreSQL vector knowledge schema.
- Dedicated read-only knowledge retrieval account.
- Thirty curated domain knowledge documents.
- Eight independently verified SQL examples.
- SHA-256 content hashing.
- Incremental and resumable knowledge ingestion.
- PostgreSQL UPSERT-based document management.
- Persistent vector storage.
- Category-aware semantic retrieval.
- Dynamic few-shot prompting.
- RAG-enhanced structured SQL generation.
- End-to-end RAG execution pipeline.
- Baseline and RAG API mode selection.

### Verified Results

- 38 successfully stored knowledge documents.
- 768 dimensions per embedding.
- Approximately 114 kB of stored vectors.
- 8/8 verified SQL examples.
- First ingestion completed in 28.737 seconds.
- Unchanged ingestion completed in 0.016 seconds.
- Zero repeated embedding requests.
- English-Hinglish cosine similarity: 0.9467.
- Financial-year revenue and UPI queries matched
  their reference results.
- Both query architectures accessible through Swagger.

### Research Observations

The RAG architecture currently uses more context
than the baseline because retrieved knowledge is
added to the complete database schema.

Semantic retrieval sometimes misses important
geographical information in complex questions.

This motivates the implementation of explicit
entity linking and selective schema linking.

### Day 4 Objectives

- Database entity lookup.
- Indian entity aliases.
- Entity linking.
- Foreign-key relationship graphs.
- Relevant table selection.
- Join-path discovery.
- Selective schema context.
- Controlled SQL error correction.
- FLINT-inspired enhanced query pipeline.



## Day 4 — Advanced FLINT-Inspired Text-to-SQL

### Completed Implementation

- Database entity catalogue.
- Deterministic multilingual entity resolution.
- Indian entity aliases and abbreviation handling.
- Unicode-aware tokenization.
- Hash-map-based longest-phrase matching.
- Dynamic foreign-key relationship graphs.
- BFS shortest join-path discovery.
- Multi-table join planning.
- Rule-based analytical intent detection.
- Selective schema linking.
- Full-schema fallback for detected uncertainty.
- Schema-compatible retrieval filtering.
- Enhanced system prompt construction.
- SQLSTATE-based error classification.
- Execution-guided SQL correction.
- Complete enhanced query pipeline.
- Three-mode FastAPI integration.
- Automated regression and integration tests.

### Development Results

- 248 database entities across five types.
- Nine graph nodes and eight foreign-key edges.
- 66.67% table reduction for the UP customer query.
- 74.63% schema character reduction for that query.
- 88.89% table reduction for global customer count.
- 28.48% fewer input tokens versus RAG in the
  UP revenue development experiment.
- 27.37% fewer total generation tokens versus RAG
  in the same experiment.
- Successful recovery from an undefined-column error.
- 100 automated tests passing, as locally verified.
- Baseline, RAG and Enhanced modes accessible
  through the FastAPI interface.

### Research Observations

The enhanced architecture reduces irrelevant
context for simpler analytical questions.

Complex questions may require the complete schema.

Execution-guided correction successfully repaired
a deliberately introduced SQL error but cannot
guarantee semantic correctness.

Overall accuracy and latency improvements must
be established through held-out evaluation.

### Day 5 Objectives

- React frontend development.
- TypeScript integration.
- Tailwind CSS and component library.
- Dashboard layout.
- Query interface.
- Architecture mode selection.
- Dynamic result tables.
- Data visualization.
- Generated SQL viewer.
- Entity and schema-linking visualizations.
- Performance metrics dashboard.
- Frontend and backend integration.


## Day 5 — Frontend Engineering

Date: 4 December 2026

### Completed Implementation

- Step 41: React, TypeScript, Vite and Tailwind foundation.
- Step 42: shadcn/ui Nova components and custom theme.
- Step 43: FastAPI integration, CORS and typed API client.
- Step 44: Responsive application shell and navigation.
- Step 45: Functional query execution and request lifecycle.
- Step 46: Result tables, CSV export and SQL inspector.
- Step 47: Recharts and deterministic chart selection.
- Step 48: AI explainability and execution telemetry.
- Step 49: Persistent history and architecture benchmarks.
- Step 50: Schema visualisation and regression testing.

### Engineering Decisions

- Retained the graphite, charcoal and orange design system.
- Used native Fetch instead of introducing Axios.
- Used localStorage for demonstration query history.
- Used SVG and BFS for schema visualisation.
- Enabled model fallback during regular queries.
- Disabled model fallback during controlled comparisons.
- Preserved PostgreSQL decimal strings for precise results.
- Lazy-loaded the charting library.
- Retained the backend SQL validation policy.

### Preliminary Results

For the Uttar Pradesh 2025 revenue question:

Baseline: 1.83 seconds, 1803 generation tokens.
RAG: 2.29 seconds, 3237 generation tokens.
Enhanced: 11.05 seconds, 2376 generation tokens.

Enhanced schema reduction: 44.44%.
Enhanced generation token reduction vs RAG: 26.60%.

These measurements represent one comparison run.
Formal correctness and latency evaluation remain pending.

### Day 6 Priorities

- Independent reference-answer evaluation.
- Architecture accuracy comparison.
- Latency profiling and optimisation.
- Additional SQL security and adversarial tests.
- Provider failure handling and rate limiting.
- Review CSV ingestion and dataset expansion scope.
- Deployment readiness and production configuration.



### Backend metadata caching

Implemented a thread-safe, bounded TTL/LRU cache with
defensive copying and monotonic expiry.

Local PostgreSQL microbenchmarks:

| Component | Uncached median | Cached median | Reduction |
|---|---:|---:|---:|
| Schema extraction | 25.3145 ms | 0.0711 ms | 99.72% |
| Entity catalogue | 2.0725 ms | 0.4023 ms | 80.59% |

Schema extraction achieved a 356.23x speedup.
Entity catalogue lookup achieved a 5.15x speedup.

Each benchmark used 10 uncached calls and 100 warm
cache calls. Both passed result-equivalence checks.

These measurements apply to individual metadata
functions, not end-to-end AI response latency.

All 143 backend tests passed after cache integration.


## Day 6 — Evaluation, Optimization and Reliability

### Completed

- Created an independent 20-question evaluation dataset.
- Generated 16 verified analytical reference answers.
- Implemented a resumable evaluation framework.
- Implemented schema and entity catalogue caching.
- Measured local metadata performance improvements.
- Added bounded provider retries and model fallback.
- Added API rate limiting and concurrency protection.
- Strengthened SQL AST and query structure validation.
- Verified restricted PostgreSQL database privileges.
- Passed 161 backend automated tests.
- Containerized the FastAPI backend using Docker.
- Verified frontend rendering and backend connectivity.
- Created security and deployment documentation.

### Development Challenges Resolved

- Missing Pydantic configuration field.
- Missing HTTPX runtime dependency in Docker.
- Duplicate Vite development process.
- Incorrect frontend environment file location.
- Frontend and backend port configuration.

### Deferred

- Complete comparative evaluation and accuracy report.
- Cloud deployment.
- Authentication and tenant isolation.
- Private dataset uploads.
