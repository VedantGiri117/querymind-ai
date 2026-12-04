<div align="center">

# QueryMind AI

### Multilingual, research-inspired Text-to-SQL and data intelligence

Ask analytical questions in English, Hindi or Hinglish. QueryMind AI translates them into validated SQL and executes them against a relational database to produce data-grounded answers.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-REST_API-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)
![pgvector](https://img.shields.io/badge/pgvector-Vector_Search-4169E1)
![Gemini](https://img.shields.io/badge/Gemini-Generative_AI-4285F4?logo=google&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)
![Status](https://img.shields.io/badge/Development-Day_4_of_7-0D9488)

**Baseline Text-to-SQL · Retrieval-Augmented Generation · Graph-based Enhanced Text-to-SQL**

</div>

---

## Overview

QueryMind AI is a backend-first AI engineering project that enables users to query structured business data using natural language instead of writing SQL manually. It is designed around Indian retail terminology, INR-denominated transactions, April–March financial years and multilingual entity aliases.

Rather than asking an LLM to invent numerical answers, the application uses Gemini to generate SQL and PostgreSQL to calculate the results. The enhanced pipeline combines semantic retrieval with deterministic entity resolution, graph-based schema linking and bounded execution-guided SQL correction.

The project maintains three independently selectable architectures to support controlled evaluation of retrieval and context engineering. It is an independent implementation inspired by the FLINT Text-to-SQL research system, not an exact reproduction.

> **Development status:** Days 1–4 backend implementation. Intended for local development and research experiments. The frontend, CSV upload workflow, independent evaluation and public deployment are planned for Days 5–7.

## Implementation at a glance

| Component | Current milestone |
|---|---:|
| Synthetic relational records | 47,371 |
| Retail tables / columns / foreign keys | 9 / 34 / 8 |
| Database catalogue entities | 248 |
| Embedded knowledge documents | 38 |
| Embedding dimensions | 768 |
| Verified SQL examples | 8 |
| Selectable query architectures | 3 |
| Automated tests | 100 passing (local developer verification) |
| SQL correction budget | At most one logical correction attempt |

## Contents

- [Capabilities](#capabilities)
- [System architecture](#system-architecture)
- [Query modes](#query-modes)
- [Data model](#data-model)
- [Engineering implementation](#engineering-implementation)
- [Security model](#security-model)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Local setup](#local-setup)
- [API reference](#api-reference)
- [Testing](#testing)
- [Development measurements](#development-measurements)
- [Roadmap](#roadmap)
- [Limitations](#limitations)
- [Research attribution](#research-attribution)

## Capabilities

- Natural-language analytics over a relational retail dataset, with tested English, Hindi and Hinglish examples.
- Structured SQL generation and response validation using Gemini and Pydantic.
- Live schema introspection rather than a manually maintained schema prompt.
- Persistent vector search over curated database knowledge and verified SQL examples.
- Incremental knowledge ingestion using content hashes and PostgreSQL upserts.
- Deterministic entity matching against actual database values and curated aliases.
- BFS-based join-path discovery, including intermediate tables.
- Selective table-level schema linking and compatible retrieval filtering.
- One bounded SQL correction attempt for eligible database execution errors.
- Restricted SQL execution, result limits and performance telemetry.
- A consistent FastAPI endpoint supporting three processing modes.

## System architecture

```mermaid
flowchart TD
    Q[English / Hindi / Hinglish question] --> API[FastAPI + Pydantic]
    API --> M{Query mode}
    M -->|Baseline| B[Full schema + system instructions]
    M -->|RAG| R[Full schema + retrieved knowledge and examples]
    M -->|Enhanced| E[Entity linking + semantic retrieval]
    E --> I[Analytical intent detection]
    I --> J[BFS join planning + selective schema]
    J --> P[Focused prompt + compatible examples]
    B --> G[Gemini structured SQL generation]
    R --> G
    P --> G
    G --> S{Generation status}
    S -->|Unsupported or clarification| A[Structured API response]
    S -->|Success| V[SQLGlot validation]
    V -->|Allowed| D[PostgreSQL read-only execution]
    V -->|Rejected| X[Controlled error response]
    D -->|Success| A
    D -->|Eligible error in enhanced mode only| C[One correction attempt]
    C --> V2[Revalidate corrected SQL]
    V2 -->|Allowed| D2[Second read-only execution]
    V2 -->|Rejected| X
    D2 -->|Success| A
    D2 -->|Failure| X
    D -->|Other errors| X
    C -->|Unsupported or clarification| A
```

### Storage and access boundaries

```mermaid
flowchart LR
    K[Curated JSON + verified SQL] --> IN[Knowledge ingestion]
    IN --> EMB[Gemini document embeddings]
    EMB --> KD[(knowledge.documents)]
    Q[User question] --> QE[Gemini query embedding]
    QE --> KR[Knowledge reader]
    KR --> KD
    KR --> CT[Retrieved context]
    CT --> LLM[SQL generation]
    LLM --> VAL[SQL validation]
    VAL --> RR[Retail reader]
    RR --> RD[(retail schema)]
    RD --> RES[Database results]
```

The knowledge store contains curated schema descriptions, business definitions and examples, not embeddings of all retail rows. The retail database remains the source of numerical answers.

## Query modes

| Feature | Baseline | RAG | Enhanced |
|---|:---:|:---:|:---:|
| Dynamic schema introspection | Yes | Yes | Yes |
| Gemini structured generation | Yes | Yes | Yes |
| Full-schema prompting | Yes | Yes | Fallback when needed |
| Semantic retrieval | No | Yes | Yes |
| Dynamic few-shot examples | No | Yes | Yes |
| Explicit database entity linking | No | No | Yes |
| Rule-based intent detection | No | No | Yes |
| BFS join discovery | No | No | Yes |
| Selective schema context | No | No | Yes |
| Schema-compatible retrieval filtering | No | No | Yes |
| Execution-guided SQL correction | No | No | Yes |
| SQL security validation | Yes | Yes | Yes |
| Read-only database execution | Yes | Yes | Yes |

Baseline is the API default for backward compatibility. Enhanced mode is the most feature-rich implementation; whether it is more accurate overall remains an evaluation question.

## Data model

The initial dataset is deterministic, synthetic Indian retail data covering December 2023 through November 2026. It is not a real business dataset.

| Table | Records | Purpose |
|---|---:|---|
| `retail.states` | 12 | States and union territories |
| `retail.cities` | 20 | Customer geography |
| `retail.customers` | 2,000 | Synthetic registered customers |
| `retail.categories` | 10 | Product categories |
| `retail.products` | 200 | Product catalogue |
| `retail.payment_methods` | 6 | Payment methods |
| `retail.orders` | 10,000 | Order dates, customers and status |
| `retail.order_items` | 25,123 | Quantities, unit prices and discounts |
| `retail.payments` | 10,000 | Order payment amounts and status |
| **Total** | **47,371** | |

```mermaid
erDiagram
    STATES ||--o{ CITIES : contains
    CITIES ||--o{ CUSTOMERS : has
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    CATEGORIES ||--o{ PRODUCTS : groups
    ORDERS ||--o| PAYMENTS : has
    PAYMENT_METHODS ||--o{ PAYMENTS : used_by
```

### Business definitions

Recognised revenue includes completed orders with paid payments. Order-level revenue uses payment amounts; product-level revenue uses discounted line-item amounts, rounded to two decimal places per line. The model must avoid multiplying order-level payments across multiple order items. Customer geography is determined through the customer-to-city-to-state relationship.

Indian financial years run from April 1 through March 31. Date filters use an inclusive start and exclusive end where appropriate. Profit is not available because the dataset has no cost information.

## Engineering implementation

### Day 1 — Backend and relational database

Established the Python 3.11 environment, FastAPI application, Docker-based PostgreSQL instance, SQLAlchemy connection pooling, database configuration and health endpoint. Designed the normalized nine-table retail schema and seeded deterministic synthetic data using Python and Faker.

### Day 2 — Secure baseline Text-to-SQL

Integrated Gemini structured generation, a dynamic schema extractor, business-aware system prompts and Pydantic output validation. Implemented SQLGlot AST validation, a dedicated read-only execution role, query timeouts, row limits, JSON serialization and a database-grounded answer formatter. Added API and SQL-validation tests.

### Day 3 — Retrieval-augmented generation

The persistent knowledge corpus contains:

| Document type | Count |
|---|---:|
| Table descriptions | 9 |
| Business rules | 8 |
| Relationships | 8 |
| Domain vocabulary | 5 |
| Verified SQL examples | 8 |
| **Total** | **38** |

The ingestion pipeline validates documents, detects changes using SHA-256 hashes, embeds new or changed content and upserts it into PostgreSQL. Unchanged documents are skipped. The knowledge table stores a 768-dimensional vector, model identifier, document type, content hash and JSONB metadata.

Retrieval uses a single query embedding, cosine similarity and separate ranking of knowledge documents and SQL examples. The default retrieval configuration is five knowledge documents and three examples. Exact vector search is appropriate for this small corpus; an approximate nearest-neighbour index is not necessary at the current scale.

Verified examples supply dynamic few-shot context. SQL examples are developer-authored and verified against the synthetic database before being used for retrieval. Development examples must be kept separate from future held-out evaluation questions.

### Day 4 — FLINT-inspired enhanced architecture

**Entity resolution.** The catalogue contains 12 states, 20 cities, 10 categories, 200 products and 6 payment methods. Unicode normalization, case folding, tokenization, hash-map indexing and longest-phrase matching resolve canonical names and aliases. For example, `UP` resolves to Uttar Pradesh and `COD` to Cash on Delivery. Actual identifiers are loaded from PostgreSQL, not hardcoded. Ambiguities are preserved instead of selecting arbitrary records.

**Graph-based schema linking.** Tables form nodes and foreign keys form bidirectional traversal edges while preserving original join-column information. The current graph has nine connected nodes and eight edges. BFS uses a deque and parent tracking to discover minimum-hop join paths. Its traversal cost is O(V + E); it is not a replacement for PostgreSQL's query optimiser.

**Intent and context engineering.** Rule-based analytical intent detection and linked entities identify required tables. BFS adds intermediate tables. The focused schema retains all columns of selected tables, filters incompatible knowledge/examples and includes resolved entity identifiers and valid join conditions. Detected uncertainty triggers a full-schema fallback.

**Execution-guided correction.** Eligible SQLSTATE errors (for example, undefined columns) trigger at most one logical correction-generation operation. The correction receives the original question, failed SQL, original system prompt and a fixed, sanitised error description. Corrected SQL must pass the same validator and read-only execution controls. Security rejections, permission errors, timeouts and connection failures are not corrected automatically.

**Integration.** All three modes share the `/query` endpoint. Enhanced responses expose entity, schema, retrieval, correction and performance metadata for debugging and future frontend visualisation.

## Security model

| Control | Purpose |
|---|---|
| `querymind_user` | Administrative setup and offline ingestion |
| `querymind_reader` | Restricted SELECT access to retail data |
| `querymind_knowledge_reader` | Restricted knowledge-store retrieval |
| SQLGlot AST allowlist | Reject prohibited SQL structures and non-allowlisted tables |
| Read-only transactions | Prevent data modification during query execution |
| Statement / lock timeout | Bound database execution and lock waiting (5s / 2s for retail queries) |
| Maximum result size | Up to 200 returned rows for generated SQL |
| Structured response model | Validate the shape of generated SQL responses |
| Bounded correction | Avoid unbounded generation/execution loops |
| Environment configuration | Keep private credentials outside version control |

Generated SQL is treated as untrusted input. The current validator intentionally excludes constructs such as CTEs, subqueries, set operations and window functions. Fixed developer-written ingestion and catalogue queries are separate from LLM-generated SQL.

These controls are layered safeguards, not a production-grade sandbox or a guarantee against every attack. The application should not be exposed publicly without additional security work.

## Technology stack

| Layer | Tools |
|---|---|
| Language and environment | Python 3.11, Conda |
| API | FastAPI, Pydantic, Uvicorn |
| Database | PostgreSQL 16, pgvector 0.8.7 |
| Database access | SQLAlchemy, Psycopg |
| Generation | Google GenAI SDK; configured Gemini Flash-Lite models |
| Embeddings | Gemini embeddings, 768 dimensions |
| SQL safety | SQLGlot |
| Data generation | Faker, Python Decimal |
| Algorithms | Hash maps, sets, adjacency lists, BFS |
| Infrastructure | Docker Compose |
| Testing and quality | unittest, unittest.mock, FastAPI TestClient, Ruff |
| Version control | Git, GitHub |

Model identifiers and secrets are configured through the environment. No LangChain, LlamaIndex or separate graph database is required by the current implementation.

## Repository structure

Key files as of Day 4 (package initializers and some supporting files omitted):

```text
querymind-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/query.py
│   │   ├── core/config.py
│   │   ├── db/
│   │   │   ├── connection.py
│   │   │   ├── readonly.py
│   │   │   └── knowledge.py
│   │   ├── models/
│   │   │   ├── query.py
│   │   │   ├── knowledge.py
│   │   │   └── sql_generation.py
│   │   ├── ingestion/
│   │   │   ├── seed_retail.py
│   │   │   ├── retail_constants.py
│   │   │   ├── knowledge_loader.py
│   │   │   ├── verify_sql_examples.py
│   │   │   └── seed_knowledge.py
│   │   ├── prompts/
│   │   │   ├── text_to_sql.py
│   │   │   ├── rag_text_to_sql.py
│   │   │   ├── enhanced_text_to_sql.py
│   │   │   └── sql_correction.py
│   │   ├── security/sql_validator.py
│   │   └── services/
│   │       ├── gemini.py
│   │       ├── embeddings.py
│   │       ├── schema.py
│   │       ├── text_to_sql.py
│   │       ├── sql_executor.py
│   │       ├── query_pipeline.py
│   │       ├── retrieval.py
│   │       ├── rag_text_to_sql.py
│   │       ├── rag_pipeline.py
│   │       ├── entity_lookup.py
│   │       ├── entity_aliases.py
│   │       ├── entity_linker.py
│   │       ├── schema_graph.py
│   │       ├── join_paths.py
│   │       ├── intent_detector.py
│   │       ├── schema_linker.py
│   │       ├── enhanced_context.py
│   │       ├── sql_correction.py
│   │       └── enhanced_pipeline.py
│   ├── tests/
│   ├── requirements.txt
│   └── requirements-dev.txt
├── data/
│   ├── seed/
│   │   ├── 001_schema.sql
│   │   ├── 002_readonly_role.sql
│   │   ├── 003_knowledge_schema.sql
│   │   └── 004_knowledge_role.sql
│   └── knowledge/
│       ├── retail_knowledge.json
│       ├── sql_examples.json
│       └── verified_sql_examples.json
├── docs/
│   ├── DATASET.md
│   ├── TEXT_TO_SQL.md
│   ├── RAG_ARCHITECTURE.md
│   └── ENHANCED_ARCHITECTURE.md
├── .env.example
├── DEVLOG.md
└── README.md
```

## Local setup

### Prerequisites

Python 3.11 (or Conda), Docker with Compose, Git and a valid Gemini API key with access to the configured generation and embedding models.

### 1. Clone and configure

```bash
git clone https://github.com/VedantGiri117/querymind-ai.git
cd querymind-ai
conda create -n querymind python=3.11 -y
conda activate querymind
python -m pip install -r backend/requirements-dev.txt
cp .env.example .env
```

Edit `.env` locally using the variable names in `.env.example`. Configure database credentials, both restricted reader accounts and the AI model settings. Never commit `.env` or actual API keys. The local Docker mapping used during development is `127.0.0.1:5433` to the container's PostgreSQL port `5432`.

### 2. Start PostgreSQL and initialize a fresh database

```bash
docker compose up -d
docker compose ps
```

For a fresh database, apply the schema and role scripts in order. The following commands assume the default development database and administrative username; adapt them if you change those settings. If the schema has already been initialized, do not blindly rerun the schema creation or retail seed steps.

```bash
for script in data/seed/001_schema.sql \
              data/seed/002_readonly_role.sql \
              data/seed/003_knowledge_schema.sql \
              data/seed/004_knowledge_role.sql; do
  docker compose exec -T postgres psql \
    -U querymind_user -d querymind -v ON_ERROR_STOP=1 \
    < "$script" || break
done
```

Set the restricted reader passwords interactively:

```bash
docker compose exec postgres psql -U querymind_user -d querymind
```

```text
\password querymind_reader
\password querymind_knowledge_reader
\q
```

Use the same private passwords in the corresponding `.env` settings. Do not place passwords in SQL scripts or shell history.

### 3. Seed retail data and build the knowledge corpus

For a newly initialized, empty retail database:

```bash
PYTHONPATH=backend python -m app.ingestion.seed_retail
```

Then verify the SQL examples and ingest the knowledge corpus:

```bash
PYTHONPATH=backend python -m app.ingestion.verify_sql_examples
PYTHONPATH=backend python -m app.ingestion.seed_knowledge
```

Knowledge ingestion requires embedding API access on the initial run or when documents change. Unchanged content is skipped by the incremental ingestion mechanism.

### 4. Start the API locally

```bash
python -m uvicorn app.main:app --app-dir backend --reload
```

- Swagger UI: <http://127.0.0.1:8000/docs>
- Health check: <http://127.0.0.1:8000/health>
- OpenAPI schema: <http://127.0.0.1:8000/openapi.json>

The development API is not intended for unauthenticated public exposure.

## API reference

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Application information |
| GET | `/health` | Database connectivity check |
| POST | `/query` | Natural-language analytical query |

### Request

```json
{
  "question": "UP mein 2025 mein total sales kitni hui?",
  "mode": "enhanced",
  "allow_fallback": false
}
```

`question` is a nonempty string of up to 1,000 characters after whitespace trimming. `mode` accepts `baseline`, `rag` or `enhanced` and defaults to `baseline`. `allow_fallback` defaults to `true`; disable it for same-model comparisons.

### Example using curl

```bash
curl -X POST http://127.0.0.1:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"How many customers are registered?","mode":"enhanced","allow_fallback":false}'
```

### Response fields

The API returns the generation status, SQL, explanation, answer and executed result rows when successful. Depending on the selected mode, the response also includes model identifiers, token counts, total latency, retrieval metadata, linked entities, selected tables, join conditions and correction metadata. Non-applicable metadata is null or absent.

Generation statuses are `success`, `clarification_required` and `unsupported`. Security-policy rejections and operational failures can instead return HTTP errors. Actual SQL aliases, generated explanations and latency vary between requests.

### Example analytical questions

| Question | Known development reference |
|---|---|
| How many customers are registered? | 2,000 |
| How many orders have been placed? | 10,000 |
| What is the total recognised revenue? | ₹11,60,08,349.20 |
| UP mein 2025 mein total sales kitni hui? | ₹52,27,994.35 |
| FY 2025-26 mein kul bikri kitni hui? | ₹3,81,35,004.65 |
| How many completed orders were paid using UPI? | 1,371 |

These are known synthetic-data reference answers, not guaranteed outputs of every generation attempt.

## Testing

```bash
PYTHONPATH=backend python -m unittest discover \
  -s backend/tests -p 'test_*.py' -v
```

| Test group | Tests |
|---|---:|
| SQL validation | 18 |
| Original API | 10 |
| Baseline / RAG mode selection | 6 |
| Entity linking | 12 |
| Schema graph | 10 |
| BFS and join planning | 10 |
| Intent and schema linking | 10 |
| Enhanced context | 8 |
| SQL correction | 10 |
| Enhanced pipeline / API | 6 |
| **Total** | **100** |

These unit and mocked integration tests are distinct from live LLM evaluation. Passing them does not establish 100% SQL generation accuracy.

```bash
python -m pip check
python -m ruff check backend/ --select E,F,I,SIM,FURB192,RUF007
python -m ruff format backend/ --check
```

## Development measurements

The following measurements were collected during local development. They are individual experiments or small smoke-test sets, not a statistically robust held-out benchmark.

### Incremental knowledge ingestion

| Run | Documents inserted / skipped | Logical embedding operations | Elapsed |
|---|---|---:|---:|
| Initial | 38 inserted | 38 | 28.737 s |
| Unchanged rerun | 38 skipped | 0 | 0.016 s |

### Multilingual embedding smoke test

| Pair | Cosine similarity |
|---|---:|
| Equivalent English and Hinglish revenue questions | 0.9467 |
| English revenue question and unrelated cooking question | 0.6380 |

These are measured similarity scores, not language-understanding accuracy percentages.

### Selective schema context

For the UP customer-count question:

| Metric | Full schema | Selected schema |
|---|---:|---:|
| Tables | 9 | 3 |
| Columns | 34 | 10 |
| Foreign keys | 8 | 2 |
| Schema characters | 2,783 | 706 |

**66.67% fewer tables and 74.63% fewer schema characters.** For the global customer-count question, enhanced mode selected one of nine tables (88.89% table reduction). These figures do not imply an equivalent token reduction for the entire prompt.

### Prompt character comparison

| Development question | RAG | Enhanced |
|---|---:|---:|
| UP customer count | 9,931 | 6,224 |
| Total revenue | 10,722 | 6,597 |
| Completed UPI orders | 10,165 | 7,466 |
| UP + UPI + Furniture revenue | 10,999 | 11,035 |
| **Total** | **41,817** | **31,322** |

Aggregate system-prompt character reduction: **25.10%** across these four development questions. The complex question needed all nine tables and produced a slightly larger enhanced prompt.

### Three-mode live generation comparison

Question: `UP mein 2025 mein total sales kitni hui?`

Same generation model: Gemini 3.5 Flash-Lite; model fallback disabled. All three modes returned the known reference answer of **₹52,27,994.35**.

| Metric | Baseline | RAG | Enhanced |
|---|---:|---:|---:|
| Input tokens | 1,567 | 3,016 | 2,157 |
| Output tokens | 232 | 236 | 205 |
| Total generation tokens | 1,799 | 3,252 | 2,362 |
| End-to-end seconds | 10.8255 | 2.2081 | 2.6403 |
| Schema tables | 9 | 9 | 5 |
| Correction attempts | 0 | 0 | 0 |
| Reference match | Yes | Yes | Yes |

Enhanced mode consumed **28.48% fewer input tokens and 27.37% fewer total generation tokens than RAG** in this single experiment. It consumed more tokens than baseline and took slightly longer than RAG. Generation latency is variable; no general speed or accuracy advantage is claimed. Token totals cover reported successful generation responses and exclude embedding tokens and unreported failed attempts.

### SQL correction smoke test

The deliberately invalid query `SELECT COUNT(customer_ids) FROM retail.customers` produced SQLSTATE `42703` (undefined column). The correction returned `SELECT COUNT(*) AS value FROM retail.customers` and matched the reference count of 2,000 customers.

- Logical correction attempts: 1
- Correction generation latency: 2.145 seconds
- Correction generation tokens: 1,439
- Corrected SQL execution: 0.0112 seconds

This demonstrates one successful recovery, not a general correction success rate.

## Roadmap

| Day | Scope | Status |
|---|---|---|
| 1 | Backend foundations, PostgreSQL and synthetic retail data | Implemented |
| 2 | Gemini integration, secure baseline Text-to-SQL and REST API | Implemented |
| 3 | Embeddings, pgvector, ingestion and RAG pipeline | Implemented |
| 4 | Entity resolution, BFS schema linking, focused prompts, SQL correction and enhanced API | Implemented locally |
| 5 | React / Vite / TypeScript analytics dashboard, SQL viewer and charts | Planned |
| 6 | CSV ingestion and held-out three-mode evaluation | Planned |
| 7 | Deployment, production-readiness review and portfolio documentation | Planned |

Day 4 is the current backend milestone. A final project README will replace this interim version after completion of the seven-day plan.

## Limitations

- Synthetic retail data only; no real business-data integration or public CSV upload yet.
- Curated aliases and intent rules have limited coverage; arbitrary misspellings and multilingual phrasing may not resolve correctly.
- Table-level selection may omit necessary information even with the uncertainty fallback.
- Retrieval compatibility is not a guarantee of semantic relevance.
- A valid SQL query can produce a semantically incorrect answer. Execution-guided correction addresses detectable execution errors, not all business-logic errors.
- Independent verification of the complex UP discounted-product revenue result remains unconfirmed in the development record.
- Held-out accuracy, robustness and repeated latency evaluation remain pending.
- Authentication, tenant isolation, rate limiting, monitoring, stronger adversarial testing and public deployment are not implemented.

## Research attribution

The project takes architectural inspiration from *FLINT: From Benchmarks to Production: A Text-to-SQL System for Complex Financial Data*, particularly its use of entity lookup, example retrieval, schema linking, SQL generation and execution-guided reflection. QueryMind AI adapts these ideas using its own implementation, Indian retail schema, deterministic rules and evaluation plan. It does not claim to reproduce FLINT's reported benchmark results.

Relevant technology documentation: [FastAPI](https://fastapi.tiangolo.com/), [PostgreSQL](https://www.postgresql.org/docs/), [pgvector](https://github.com/pgvector/pgvector), [Gemini API](https://ai.google.dev/gemini-api/docs), [SQLAlchemy](https://docs.sqlalchemy.org/), [SQLGlot](https://github.com/tobymao/sqlglot).

Further project documentation: [Dataset](docs/DATASET.md), [Text-to-SQL](docs/TEXT_TO_SQL.md), [RAG architecture](docs/RAG_ARCHITECTURE.md), [Enhanced architecture](docs/ENHANCED_ARCHITECTURE.md), [Development log](DEVLOG.md).

 
## Day 5 — Frontend Engineering and Analytical Workspace

QueryMind AI provides a responsive analytical workspace
for interacting with its Text-to-SQL architectures.

### Frontend Technology Stack

- React and TypeScript
- Vite
- Tailwind CSS v4
- shadcn/ui with Radix Nova
- Lucide React
- Recharts
- Geist and JetBrains Mono
- Fetch API
- Browser localStorage

### Design System

The application follows a restrained 60–30–10 colour
distribution.

| Role | Colour |
|---|---|
| Calm — Graphite | #101112 |
| Support — Warm charcoal | #262524 |
| Accent — Vibrant orange | #F97316 |

### Implemented Frontend Features

- Responsive application shell and collapsible sidebar.
- Natural-language query composer.
- Baseline, RAG and Enhanced architecture selection.
- Backend health monitoring through manual refresh.
- Request cancellation and duplicate submission protection.
- Dynamic database result tables and pagination.
- Indian numerical formatting with decimal preservation.
- CSV export with basic formula injection mitigation.
- Generated and validated SQL inspection.
- SQL syntax highlighting and clipboard copying.
- Automatic bar, line and optional pie-chart selection.
- Lazy-loaded Recharts visualisation.
- Entity resolution and retrieval explainability.
- Token usage and backend performance telemetry.
- Schema optimisation statistics.
- Interactive full-database schema explorer.
- Query-specific selected-schema visualisation.
- Execution-guided SQL correction telemetry.
- Browser-local query history.
- Live three-architecture performance comparison.

### API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application information |
| GET | /health | Database connectivity |
| GET | /schema | Database schema metadata |
| POST | /query | Natural-language query execution |

### Schema Visualisation

The frontend retrieves actual table definitions, primary
keys and foreign-key relationships through a dedicated
schema metadata endpoint.

A lightweight SVG graph uses breadth-first traversal
to arrange related database tables into levels.

The Enhanced query result additionally visualises its
selected schema and intermediate bridge tables.

The selected schema graph represents generation context,
not necessarily the joins used by the final SQL.

### Day 5 Preliminary Benchmark

Question:
UP mein 2025 mein total sales kitni hui?

| Architecture | Latency | Generation tokens | Schema tables |
|---|---:|---:|---:|
| Baseline | 1.83 s | 1803 | 9 |
| RAG | 2.29 s | 3237 | 9 |
| Enhanced | 11.05 s | 2376 | 5 |

All three architectures reported successful execution.

Enhanced reduced schema table count by 44.44%
and generation tokens by 26.60% compared with RAG.

These are individual experimental measurements,
not average performance or formal accuracy results.

Independent correctness evaluation and latency
investigation are planned for Day 6.

### Frontend Setup

From the repository root:

    cd frontend
    npm install
    cp .env.example .env.local
    npm run dev

The frontend expects FastAPI to be running on
http://127.0.0.1:8000.

### Frontend Verification

    npm test
    npm run lint
    npm run build

### Current Limitations

- The Indian retail dataset is synthetic.
- Query history is stored locally in the browser.
- Browser cancellation does not guarantee backend cancellation.
- SQL generation remains subject to a conservative allowlist.
- Charts support a limited set of result structures.
- Chart rendering uses JavaScript numerical precision.
- Generation tokens exclude embedding token usage.
- Successful SQL execution does not establish answer correctness.
- Public deployment and production security hardening
  are not yet complete.

### Development Progress

- [x] Day 1: Database and project foundation
- [x] Day 2: Baseline Text-to-SQL and SQL security
- [x] Day 3: Vector retrieval and RAG architecture
- [x] Day 4: Entity linking, selective schema and SQL correction
- [ ] Day 5: Frontend workspace — final verification
- [ ] Day 6: Evaluation, reliability and security hardening
- [ ] Day 7: Deployment, documentation and portfolio preparation


## Performance and Reliability

QueryMind AI implements a thread-safe in-memory
TTL/LRU cache for database schema metadata and
entity catalogue lookups.

### Local Performance Benchmarks

| Component | Uncached | Warm Cache | Reduction |
|---|---:|---:|---:|
| Schema extraction | 25.3145 ms | 0.0711 ms | 99.72% |
| Entity catalogue | 2.0725 ms | 0.4023 ms | 80.59% |

Schema extraction achieved a 356.23x speedup,
while entity catalogue lookup achieved a 5.15x
speedup in local microbenchmarks.

These measurements represent individual metadata
operations, not end-to-end AI query latency.

### Reliability

- Bounded Gemini API retries.
- Exponential backoff with jitter.
- Configurable generation model fallback.
- HTTP request timeouts.
- Sanitized error logging.
- PostgreSQL connection pooling.

### Security

- SQLGlot AST-based SQL validation.
- Restricted SELECT query structures.
- Separate read-only PostgreSQL roles.
- Schema and table allowlists.
- Maximum 200 result rows.
- Database execution timeouts.
- Optional sliding-window rate limiting.
- Concurrent query protection.

### Evaluation Framework

An independent evaluation dataset contains
20 questions across three architectures:

- Baseline Text-to-SQL
- RAG-assisted Text-to-SQL
- Enhanced Text-to-SQL

The framework supports 60 planned experiments,
verified SQL reference answers, result comparison,
token measurement and latency analysis.

Final comparative evaluation is pending.

### Testing and Containerization

- 161 backend automated tests passed.
- Dockerized FastAPI backend.
- Non-root container execution.
- PostgreSQL and pgvector integration.
- Configurable CORS and database TLS.
- Docker health checks.

See docs/SECURITY.md and docs/DEPLOYMENT.md
for implementation details and limitations.


<div align="center">

**QueryMind AI — Day 5 backend milestone**

</div>
