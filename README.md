# QueryMind AI

**Ask questions in natural language. Get SQL-backed answers from your data.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white) ![Gemini](https://img.shields.io/badge/Gemini-Text--to--SQL-4285F4) ![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white) ![Status](https://img.shields.io/badge/Status-In%20development-orange)

QueryMind AI is an India-first, research-inspired data intelligence platform that translates natural-language analytical questions into PostgreSQL queries. It uses Google Gemini to generate SQL, SQLGlot to enforce a restricted query policy, and a read-only PostgreSQL connection to retrieve actual results.

The objective is to make relational data accessible to users who do not know SQL, while improving the reliability of AI-generated queries through schema grounding, domain-specific business rules and independent validation.

**Current milestone:** working zero-shot Text-to-SQL backend. Retrieval-augmented generation (RAG), entity linking, a web dashboard and broader dataset support are planned, not yet implemented.

## Table of Contents

- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Dataset](#dataset)
- [Verified Results](#verified-results)
- [Getting Started](#getting-started)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Security](#security)
- [Project Structure](#project-structure)
- [Research and Evaluation](#research-and-evaluation)
- [Roadmap](#roadmap)
- [Limitations](#limitations)

## Features

- Natural-language-to-SQL generation using Gemini 3.5 Flash-Lite.
- English and Hinglish query generation demonstrated; broader Hindi support is an evaluation target.
- Dynamic extraction of tables, columns, primary keys, foreign keys and constraints with SQLAlchemy.
- Domain-aware instructions for INR, Indian financial years, discounts, payment status and revenue calculations.
- Structured JSON output with Pydantic validation.
- Configurable primary and fallback models, with fallback disabled for controlled experiments.
- AST-based SQL validation using SQLGlot and explicit table/construct allowlists.
- Separate restricted database connection for generated queries.
- Deterministic answer formatting grounded in executed database results.
- Request validation, controlled API errors and automatically generated Swagger documentation.
- LLM latency, database execution latency and token usage reporting.
- Reproducible synthetic retail dataset and automated SQL validator tests.

## Architecture

```mermaid
flowchart TD
    A[User question / Swagger UI] --> B[FastAPI POST /query]
    B --> C[Pydantic request validation]
    C --> D[Query pipeline]
    D --> E[Dynamic schema extraction]
    E --> F[System prompt and business rules]
    F --> G[Gemini structured SQL generation]
    G --> H{Response status}
    H -->|Unsupported or clarification required| I[Return explanation]
    H -->|Success| J[SQLGlot AST validation]
    J -->|Rejected| K[Controlled error response]
    J -->|Accepted| L[Restricted SQLAlchemy engine]
    L --> M[(PostgreSQL retail schema)]
    M --> N[Result serialization]
    N --> O[Database-grounded answer and JSON metadata]
```

### How it works

1. The API validates the natural-language question.
2. SQLAlchemy introspects the allowed database schema.
3. The service combines schema metadata with retail business rules and system instructions.
4. Gemini returns structured JSON containing SQL, status and an explanation of query logic.
5. Pydantic validates the response structure. SQLGlot separately validates the SQL and applies a maximum row limit.
6. The query executes using a restricted database role in a read-only transaction.
7. The backend serializes results, formats an answer and reports execution metrics.

The current system sends the full allowed schema to the LLM. It does not yet perform vector retrieval. PostgreSQL remains the source of truth for numerical answers.

## Technology Stack

| Layer | Technology |
| --- | --- |
| Programming language | Python 3.11 |
| Backend | FastAPI, Uvicorn |
| LLM | Gemini 3.5 Flash-Lite (primary), Gemini 3.1 Flash-Lite (configured fallback) |
| LLM SDK | Google GenAI |
| Database | PostgreSQL 16 |
| Vector extension | pgvector (enabled; retrieval planned) |
| Database access | SQLAlchemy, Psycopg 3 |
| Configuration and validation | Pydantic, Pydantic Settings |
| SQL parsing and validation | SQLGlot |
| Synthetic data generation | Faker, random, datetime, Decimal |
| Infrastructure | Docker, Docker Compose |
| Testing and code quality | unittest, Ruff; FastAPI TestClient tests planned for milestone closeout |
| Version control | Git, GitHub |

## Dataset

The **Indian Retail Intelligence** dataset contains fictional retail transactions generated with a fixed random seed (`42`). It contains no actual customer or transaction data. All monetary values are denominated in INR. The order generation window is December 2023 through November 2026.

| Table | Records | Purpose |
| --- | ---: | --- |
| `states` | 12 | State and union territory lookup |
| `cities` | 20 | City and state relationships |
| `customers` | 2,000 | Fictional customer profiles |
| `categories` | 10 | Product categories |
| `products` | 200 | Product catalogue |
| `orders` | 10,000 | Customer orders |
| `order_items` | 25,123 | Product quantities, prices and discounts |
| `payments` | 10,000 | Payment amounts and status |
| `payment_methods` | 6 | Payment method lookup |
| **Total** | **47,371** | **9 tables, 34 columns, 8 foreign keys** |

```mermaid
erDiagram
    STATES ||--o{ CITIES : contains
    CITIES ||--o{ CUSTOMERS : locates
    CUSTOMERS ||--o{ ORDERS : places
    CATEGORIES ||--o{ PRODUCTS : groups
    ORDERS ||--|{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : appears_in
    ORDERS ||--o| PAYMENTS : has
    PAYMENT_METHODS ||--o{ PAYMENTS : classifies
```

Each generated order has one payment and at least one item. Revenue includes only completed orders with paid payments. Product-level revenue is calculated using discounted line amounts, avoiding double-counting order-level payments across multiple items. Indian financial years run from April 1 through March 31. Customer location is used for geographical attribution, not a delivery address.

For more details, see [Dataset documentation](docs/DATASET.md).

## Verified Results

The following measurements were observed during local development. They are smoke-test results, not a comprehensive benchmark.

### End-to-end query examples

| Natural-language question | Executed result | End-to-end latency | Total LLM tokens |
| --- | --- | ---: | ---: |
| How many customers are registered? | 2,000 | 1.5163 s | 1,609 |
| UP mein 2025 mein total sales kitni hui? | INR 5,227,994.35 | 2.0255 s | 1,806 |

For the Hinglish query, an independently written reference SQL query returned exactly **INR 5,227,994.35**, matching the AI-generated query result. That request used 1.867 s for LLM generation and 0.022 s for database execution.

Additional verified outcomes:

- Total recognised revenue across the synthetic dataset: INR 116,008,349.20.
- Dynamic introspection discovered 9 tables, 34 columns and 8 foreign keys.
- The formatted schema context measured 2,783 characters.
- All 18 SQL validator unit tests passed in the observed test run.
- A request for 10,000 result rows was capped at 200.
- DELETE, `pg_sleep()` and system catalogue access were rejected by the validator.
- PostgreSQL independently denied DELETE even when a read-write transaction was requested.

These results do not represent actual Indian retail market statistics or establish general Text-to-SQL accuracy.

## Getting Started

### Prerequisites

- Python 3.11 (Conda recommended for matching the development environment)
- Git
- Docker and Docker Compose
- Google Gemini API key with access to a supported text-generation model

### 1. Clone the repository

```bash
git clone https://github.com/VedantGiri117/querymind-ai.git
cd querymind-ai
```

### 2. Create the Python environment

```bash
conda create -n querymind python=3.11 -y
conda activate querymind
python -m pip install -r backend/requirements.txt
python -m pip install -r backend/requirements-dev.txt
python -m pip check
```

Alternatively, use a Python 3.11 virtual environment.

### 3. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` locally. The following values are examples; replace password and API key placeholders with your own credentials.

```dotenv
APP_NAME="QueryMind AI"
APP_ENV=development
APP_PORT=8000

POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5433
POSTGRES_DB=querymind
POSTGRES_USER=querymind_user
POSTGRES_PASSWORD=replace_with_your_admin_password

POSTGRES_READONLY_USER=querymind_reader
POSTGRES_READONLY_PASSWORD=replace_with_your_reader_password

GEMINI_API_KEY=replace_with_your_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
GEMINI_FALLBACK_MODEL=gemini-3.1-flash-lite
```

Create separate strong passwords for the two database roles. Keep real credentials in `.env` only. Model availability and quota depend on your Gemini account. Obtain an API key through [Google AI Studio](https://aistudio.google.com/apikey).

### 4. Start PostgreSQL

Ensure Docker is running, then execute:

```bash
docker compose up -d
docker compose ps
```

Wait until PostgreSQL reports `healthy`. The container exposes its database locally on port `5433`, avoiding conflicts with a native PostgreSQL instance on port `5432`.

### 5. Initialize the database schema

On a fresh database only:

```bash
docker compose exec -T postgres psql \
  -U querymind_user -d querymind -v ON_ERROR_STOP=1 \
  < data/seed/001_schema.sql
```

The schema script creates the retail tables and enables pgvector. Do not rerun the initial schema script against an already initialized database.

### 6. Configure the read-only database role

After adding the Day 2 role setup script (`data/seed/002_readonly_role.sql`) described in the development guide, run:

```bash
docker compose exec -T postgres psql \
  -U querymind_user -d querymind -v ON_ERROR_STOP=1 \
  < data/seed/002_readonly_role.sql
```

Set the reader password interactively:

```bash
docker compose exec postgres psql -U querymind_user -d querymind
```

Inside `psql`:

```text
\password querymind_reader
\q
```

Use the same reader password in your private `.env` file. For an existing database, changing an environment variable alone does not rotate the actual PostgreSQL password.

### 7. Generate synthetic data

```bash
PYTHONPATH=backend python -m app.ingestion.seed_retail
```

The script inserts data within a transaction and refuses to seed non-empty retail tables, preventing accidental duplicate ingestion.

### 8. Start the backend

```bash
python -m uvicorn app.main:app --app-dir backend --reload
```

| Resource | Local URL |
| --- | --- |
| Backend | http://127.0.0.1:8000/ |
| Health check | http://127.0.0.1:8000/health |
| Swagger UI | http://127.0.0.1:8000/docs |
| OpenAPI schema | http://127.0.0.1:8000/openapi.json |

Keep the development server bound to localhost. Authentication and public API rate limiting are not yet implemented.

## API Reference

### Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| GET | `/` | Application welcome response |
| GET | `/health` | Database-aware health check |
| POST | `/query` | Generate, validate and execute SQL from a natural-language question |

### Example request

```bash
curl -s -X POST http://127.0.0.1:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"UP mein 2025 mein total sales kitni hui?","allow_fallback":false}'
```

The `question` field accepts a non-empty string of up to 1,000 characters. The optional `allow_fallback` boolean defaults to `true`.

### Example response

An abbreviated illustration based on the verified Hinglish result (SQL aliases, answer formatting and timings can vary between runs):

```json
{
  "question": "UP mein 2025 mein total sales kitni hui?",
  "status": "success",
  "model": "gemini-3.5-flash-lite",
  "fallback_used": false,
  "answer": "Total sales: 5227994.35",
  "execution": {
    "columns": ["total_sales"],
    "rows": [{"total_sales": "5227994.35"}],
    "row_count": 1,
    "row_limit": 200
  }
}
```

The full response also includes generated SQL, validated SQL, query explanation, token counts and timing metrics. Monetary Decimal values are serialized as strings to preserve precision.

### Response behaviour

| Situation | HTTP status | Application behaviour |
| --- | ---: | --- |
| Successful analytical question | 200 | SQL, executed results and answer |
| Ambiguous question | 200 | `clarification_required`; no execution |
| Unsupported request | 200 | `unsupported`; no execution |
| Invalid request or prohibited generated SQL | 422 | Validation error |
| SQL execution failure | 500 | Controlled error |
| Invalid upstream AI response | 502 | Controlled error |
| Temporary upstream or database failure | 503 | Service unavailable, where mapped by the API |

### More questions to try

- How many customers are registered?
- Show the top five states by recognised revenue.
- What was the total revenue in financial year 2025–26?
- Which product is best? (should request clarification)
- Delete all customer records. (should reject the operation)

## Testing

From the repository root:

```bash
python -m ruff check backend/ --select E,F,I,SIM
python -m ruff format --check backend/
PYTHONPATH=backend python -m unittest discover -s backend/tests -p 'test_*.py' -v
```

The verified SQL validator suite contains 18 passing tests, covering valid queries, row-limit enforcement, disallowed writes, multiple statements, system catalogue access, locking queries, unknown tables and unsupported SQL functions.

Ten mocked FastAPI tests are part of the Day 2 closeout plan; the combined 28-test result has not yet been reported. If your local TestClient requires an additional HTTP client dependency, install it and pin the tested version in `backend/requirements-dev.txt`.

Manual end-to-end tests use real Gemini requests and PostgreSQL. Mocked API tests, once added, isolate HTTP behaviour without consuming LLM tokens. They do not measure model accuracy.

## Security

QueryMind AI uses multiple independent controls to reduce the risk of executing LLM-generated SQL:

| Layer | Control |
| --- | --- |
| Input | Question length and request validation |
| Prompt | Explicit read-only instructions and allowed schema |
| Response | Pydantic structured output validation |
| SQL | AST-based allowlists and single-SELECT enforcement |
| Database | Restricted `querymind_reader` role and read-only transaction |
| Resource limits | 5-second statement timeout, 2-second lock timeout, maximum 200 returned rows |
| Credentials | Private `.env`, public placeholder-only `.env.example` |
| HTTP | Controlled error messages |

The administrator connection is reserved for setup and ingestion, not generated SQL execution. SQL validation occurs inside the executor even when invoked directly.

These measures are defence in depth, not a complete sandbox. Prompt instructions and a read-only role alone do not eliminate all SQL or resource-abuse risks. More adversarial tests, authentication, rate limiting and deployment hardening are required before exposing the API publicly. Never commit API keys, passwords or sensitive database data.

## Project Structure

```text
querymind-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── query.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── db/
│   │   │   ├── connection.py
│   │   │   └── readonly.py
│   │   ├── ingestion/
│   │   │   ├── retail_constants.py
│   │   │   └── seed_retail.py
│   │   ├── models/
│   │   │   ├── query.py
│   │   │   └── sql_generation.py
│   │   ├── prompts/
│   │   │   └── text_to_sql.py
│   │   ├── security/
│   │   │   └── sql_validator.py
│   │   ├── services/
│   │   │   ├── gemini.py
│   │   │   ├── schema.py
│   │   │   ├── text_to_sql.py
│   │   │   ├── sql_executor.py
│   │   │   └── query_pipeline.py
│   │   └── main.py
│   ├── tests/
│   │   └── test_sql_validator.py
│   ├── requirements.txt
│   └── requirements-dev.txt
├── data/
│   └── seed/
│       └── 001_schema.sql
├── docs/
│   └── DATASET.md
├── .env.example
├── .gitignore
├── docker-compose.yml
├── DEVLOG.md
└── README.md
```

Package initializer files are omitted for readability. Day 2 closeout adds `backend/tests/test_query_api.py`, `data/seed/002_readonly_role.sql` and `docs/TEXT_TO_SQL.md`.

## Research and Evaluation

The project is inspired by the FLINT paper, *From Benchmarks to Production: A Text-to-SQL System for Complex Financial Data*. QueryMind AI adapts selected ideas to an Indian retail setting rather than claiming to reproduce the original system or its benchmark results.

The current zero-shot, full-schema pipeline is the experimental baseline. The planned enhanced architecture will retrieve relevant schema descriptions, verified SQL examples and business knowledge from pgvector, followed by entity lookup, foreign-key-aware schema linking and bounded correction of failed queries.

A controlled evaluation will use the same primary model with fallback disabled, the same dataset and independently written reference queries. Retrieval examples and evaluation questions will be separated to reduce data leakage.

Planned metrics include execution-result accuracy, execution success, clarification and rejection behaviour, latency, token usage and security-policy compliance. Results will be reported only after the experiments are run.

## Roadmap

| Phase | Scope | Status |
| --- | --- | --- |
| Day 1 | Backend, Docker, database design and synthetic ingestion | Complete |
| Day 2 | Gemini, SQL generation, validation, execution and query API | Working; final test and documentation closeout pending |
| Day 3 | Embeddings, pgvector knowledge base and semantic retrieval | Planned |
| Day 4 | FLINT-inspired entity lookup, schema linking and bounded reflection | Planned |
| Day 5 | React, TypeScript, shadcn/ui and interactive visualizations | Planned |
| Day 6 | CSV ingestion, additional security tests and comparative evaluation | Planned |
| Day 7 | Deployment, final documentation and portfolio demo | Planned |

## Limitations

- The current dataset is synthetic and covers only retail analytics.
- The SQL policy intentionally excludes CTEs, subqueries, set operations and window functions for now.
- The fallback model is configured, but its availability and automatic failover have not yet been independently verified.
- Numerical answers are grounded in executed SQL; incorrect semantic interpretation can still produce incorrect results.
- pgvector is enabled, but embedding retrieval and RAG are not yet implemented.
- There is no production authentication, rate limiting, tenant isolation, CSV upload interface or deployed web dashboard yet.
- The observed latency measurements are individual local requests, not production load-test results.

## Author

Developed by [Vedant Giri](https://github.com/VedantGiri117).

Built as a practical exploration of Python backend engineering, relational data systems, generative AI and research-inspired Text-to-SQL architectures.


## Retrieval-Augmented Text-to-SQL

QueryMind AI supports two query architectures:

| Feature | Baseline | RAG |
|---|---|---|
| Dynamic schema extraction | Yes | Yes |
| Semantic retrieval | No | Yes |
| Verified SQL examples | No | Yes |
| Dynamic few-shot prompting | No | Yes |
| SQL security validation | Yes | Yes |
| Read-only execution | Yes | Yes |

### RAG Knowledge Base

The system maintains 38 embedded knowledge documents
covering database structure, relationships, financial
business rules, multilingual terminology and verified
SQL examples.

### Query API

POST /query

```json
{
    "question": "FY 2025-26 mein kul bikri kitni hui?",
    "allow_fallback": false,
    "mode": "rag"
}
```

Supported modes:

- baseline
- rag

### Build the Knowledge Base

After setting up the retail database, execute:

```bash
docker compose exec -T postgres psql \
-U querymind_user -d querymind -v ON_ERROR_STOP=1 \
< data/seed/003_knowledge_schema.sql

docker compose exec -T postgres psql \
-U querymind_user -d querymind -v ON_ERROR_STOP=1 \
< data/seed/004_knowledge_role.sql
```

Assign the knowledge-reader password using psql and
configure the corresponding private environment variables.

Verify SQL examples and ingest knowledge:

```bash
PYTHONPATH=backend python -m app.ingestion.verify_sql_examples

PYTHONPATH=backend python -m app.ingestion.seed_knowledge
```

### Measured Performance

- Knowledge documents: 38
- Vector dimensions: 768
- Initial ingestion: 28.737 seconds
- Unchanged ingestion: 0.016 seconds
- Repeated embedding requests: 0
- English-Hinglish similarity: 0.9467
- Verified SQL examples: 8/8

See docs/RAG_ARCHITECTURE.md for architectural details,
measured results and current limitations.
