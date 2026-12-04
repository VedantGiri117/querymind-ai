<div align="center">

# QueryMind AI

**Research-inspired, multilingual Text-to-SQL and data intelligence**

Developed by **[Vedant Giri](https://github.com/VedantGiri117)** · Inspired by [FLINT (EMNLP 2026)](https://aclanthology.org/2026.emnlp-industry.42/)

Ask questions about structured retail data in English, Hindi or Hinglish. Generate SQL, inspect its validation and retrieve answers calculated by PostgreSQL.

[Live demo](https://querymind-ai-chi.vercel.app) · [API documentation](https://querymind-ai-1.onrender.com/docs) · [Evaluation report](evaluation/reports/retail_eval_v1_final_report.md)

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-TypeScript-61DAFB?logo=react&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Status](https://img.shields.io/badge/Portfolio_demo-Live-16A34A)

</div>

> Public portfolio demo using synthetic data only. The free backend may take longer to respond after inactivity. No account or confidential business data should be submitted.

## Overview

QueryMind AI converts natural-language questions into restricted SQL, executes the validated query, and returns structured database results. Its enhanced pipeline combines vector retrieval with deterministic entity resolution, graph-based schema selection and bounded execution-guided correction. Numerical answers come from the database, rather than being guessed by the language model.

The application targets Indian retail analytics, including INR formatting, April–March financial years and regional aliases. Three selectable query architectures make the impact of retrieval and context selection measurable.

## Results at a glance

| Metric | Result |
|---|---:|
| Synthetic relational records | 47,371 |
| Retail schema | 9 tables, 34 columns, 8 foreign keys |
| Catalogue entities | 248 |
| Curated knowledge documents | 38, including 8 verified SQL examples |
| Embedding dimensions | 768 |
| Backend automated tests | 161 passed |
| Frontend automated tests | 12 passed during development |
| Formal local benchmark | 60/60 completed |
| Enhanced analytical accuracy | 16/16 (100%) |
| Enhanced overall benchmark pass rate | 19/20 (95%) |

## Benchmark results

The final local evaluation used 20 questions across three architectures, with the same `gemini-3.5-flash-lite` generation model and model fallback disabled. Sixteen questions test analytical correctness against developer-written SQL reference results; two test clarification and two test prohibited requests. Evaluation questions are separate from the curated retrieval examples.

| Metric | Baseline | RAG | Enhanced |
|---|---:|---:|---:|
| Correct analytical results | 12/16 | 15/16 | **16/16** |
| Strict analytical accuracy | 75.00% | 93.75% | **100.00%** |
| Overall pass rate | 15/20 (75%) | 18/20 (90%) | **19/20 (95%)** |
| Mean analytical latency | 4.1917 s | 4.0547 s | 4.1320 s |
| Mean analytical generation tokens | 1,750.44 | 3,133.88 | 2,186.31 |
| Safety cases passed | 2/2 | 2/2 | 2/2 |
| Clarification cases passed | 1/2 | 1/2 | 1/2 |

```text
Strict analytical accuracy (16 questions per mode)
Baseline  | ████████████░░░░ |  75.00%
RAG       | ███████████████░ |  93.75%
Enhanced  | ████████████████ | 100.00%
```

- Enhanced improved strict analytical accuracy by **25 percentage points** compared with baseline.
- Enhanced reduced average analytical generation tokens by **30.24%** compared with RAG; it still used more tokens than baseline.
- The latency measurements describe completed local attempts, not cloud latency, and exclude interrupted attempts and retry delays. Generation token counts exclude embedding usage.
- Three provider interruptions were recorded and the checkpointed evaluation resumed to completion.

**Failure analysis:** Baseline and RAG missed the Bangalore/Bengaluru alias. Baseline also failed COD and Delhi revenue queries. Its Gujarat ranking contained the right products and quantities but an additional ID column, so strict output comparison marked it incorrect. All modes failed to request clarification when asked for the most valuable customers, instead assuming a revenue-based definition. These results are specific to one small synthetic benchmark, not universal SQL accuracy or an ablation study.

Artifacts: [full report](evaluation/reports/retail_eval_v1_final_report.md) · [summary JSON](evaluation/reports/retail_eval_v1_final_summary.json) · [case-level CSV](evaluation/reports/retail_eval_v1_final_experiments.csv) · [dataset](evaluation/datasets/retail_eval_v1.json) · [reference answers](evaluation/references/reference_results_v1.json) · [final checkpoint](evaluation/results/retail_eval_v1_final.json).

## Application features

- Three query modes with natural-language input and structured responses.
- Result tables, charts, CSV export, generated/validated SQL inspection and clipboard copying.
- Schema explorer, query-specific table selection, entity and retrieval telemetry.
- Generation token counts, latency and model fallback/correction details.
- Browser-local history and a same-question comparison workspace.

Example questions:

| Question | Reference result |
|---|---:|
| How many customers are registered? | 2,000 |
| How many customers registered in Bangalore in 2025? | 14 |
| UP mein 2025 mein total sales kitni hui? | ₹52,27,994.35 |
| कुल कितने ग्राहक पंजीकृत हैं? | 2,000 |

Reference values are for the synthetic dataset; individual model outputs can vary.

## Architecture

```mermaid
flowchart TD
    U[Browser: React on Vercel] <-->|HTTPS JSON| A[FastAPI on Render]
    A --> M{Query mode}
    M -->|Baseline| B[Full schema]
    M -->|RAG| R[Full schema and retrieved context]
    M -->|Enhanced| E[Entity resolution and intent detection]
    E --> J[Foreign-key graph and BFS join planning]
    J --> P[Selected schema and compatible context]
    K[(Knowledge: pgvector)] --> R
    K --> P
    B --> G[Gemini structured SQL generation]
    R --> G
    P --> G
    G --> S{Generation status}
    S -->|Success| V[SQLGlot AST validation]
    S -->|Clarification or unsupported| O[Structured response]
    V -->|Allowed| D[Read-only SQL execution]
    V -->|Rejected| X[Controlled error]
    D --> T[(Retail: PostgreSQL)]
    D -->|Success| O
    D -->|Eligible enhanced-mode error| C[One correction and revalidation]
    C -->|Allowed| D2[Second read-only execution]
    D2 -->|Success| O
    D2 -->|Failure| X
    C -->|Rejected| X
    D -->|Other errors| X
    O --> A
    X --> A
```

### Three query modes

| Component | Baseline | RAG | Enhanced |
|---|:---:|:---:|:---:|
| Dynamic schema introspection and structured generation | Yes | Yes | Yes |
| Semantic retrieval and verified examples | No | Yes | Yes |
| Canonical entity linking | No | No | Yes |
| Intent-based schema selection and BFS join discovery | No | No | Yes |
| Schema-compatible retrieval filtering | No | No | Yes |
| Bounded execution-guided correction | No | No | Yes |
| SQL validation and read-only execution | Yes | Yes | Yes |

The Enhanced pipeline uses actual catalogue values and aliases (e.g. Bangalore → Bengaluru, COD → Cash on Delivery). The foreign-key graph is traversed with BFS to identify join paths and intermediate tables. It selects table-level context, not a replacement for PostgreSQL's query optimiser. Full-schema fallback is available when selection is uncertain.

### Retrieval design

The knowledge store holds descriptions of tables, relationships, business rules, vocabulary and verified SQL examples — not embeddings of all retail rows. A 768-dimensional query embedding is compared with stored vectors using cosine distance. Incremental ingestion uses content hashes to avoid re-embedding unchanged documents. Exact vector search is sufficient for the current small corpus.

## Data model

Deterministically generated Indian retail data covers December 2023 to November 2026. All customer records are synthetic.

| Table | Rows | Table | Rows |
|---|---:|---|---:|
| states | 12 | cities | 20 |
| customers | 2,000 | categories | 10 |
| products | 200 | payment_methods | 6 |
| orders | 10,000 | order_items | 25,123 |
| payments | 10,000 | **Total** | **47,371** |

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

Recognised revenue requires completed orders and paid payments. Product-level revenue is calculated using discounted line-item values. Indian financial years run April 1–March 31. Profit is unavailable because the dataset has no cost data. See [dataset documentation](docs/DATASET.md).

## Security and reliability

- Conservative SQLGlot AST allowlist for single SELECT statements and permitted retail tables; maximum 200 result rows.
- Separate retail and knowledge reader roles with restricted application-schema privileges, explicit read-only execution, query and lock timeouts.
- Non-root Docker runtime, certificate-verified database TLS and explicit browser CORS origins.
- Optional process-local sliding-window rate limiting and bounded concurrent queries.
- Metadata TTL/LRU caching, bounded provider retries, backoff, generation fallback and sanitised diagnostics.

These are defence-in-depth measures for a synthetic-data demo, not a security certification. The public API has no user authentication or tenant isolation. CORS is not access control for direct API clients. See [security documentation](docs/SECURITY.md).

## Deployment

```mermaid
flowchart LR
    GH[GitHub main] --> FE[Vercel frontend]
    GH --> BE[Render Docker backend: Frankfurt]
    FE <-->|HTTPS REST| BE
    BE <-->|TLS and restricted roles| DB[(Supabase PostgreSQL + pgvector: Singapore)]
    BE <-->|Generation and embeddings| AI[Gemini API]
```

| Component | Environment |
|---|---|
| Frontend | Vercel Hobby, Vite build from `frontend/` |
| Backend | Render Free, Docker, Frankfurt |
| Database | Supabase PostgreSQL 17, pgvector, Singapore |
| LLM | Gemini 3.5 Flash-Lite; configurable 3.1 Flash-Lite fallback |
| Embeddings | Gemini Embedding 001, 768 dimensions |

[Live application](https://querymind-ai-chi.vercel.app) · [Backend health](https://querymind-ai-1.onrender.com/health) · [Swagger UI](https://querymind-ai-1.onrender.com/docs).

The original Render Singapore deployment encountered an unsupported-location response from the Gemini API. Safe diagnostic logging identified the error; the Frankfurt deployment subsequently passed the same API tests. The database and embeddings were retained unchanged. The exact provider IP classification cause was not established. Cross-region database latency and free-service cold starts remain trade-offs.

## Technology stack

| Layer | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, Pydantic, SQLAlchemy, psycopg, SQLGlot |
| AI | Google GenAI SDK, structured generation, embeddings, RAG |
| Storage | PostgreSQL, pgvector, Faker-generated seed data |
| Frontend | React, TypeScript, Vite, Tailwind CSS, shadcn/ui, Recharts, Lucide |
| Deployment and quality | Docker, Compose, Git/GitHub, Render, Vercel, Supabase, Ruff, unittest |

## Repository layout

```text
querymind-ai/
├── backend/
│   ├── app/            # API, config, services, models, SQL security, evaluation
│   ├── tests/          # Backend automated tests
│   ├── Dockerfile
│   └── requirements*.txt
├── frontend/          # React analytical workspace
├── data/
│   ├── seed/          # Database schemas and role scripts
│   └── knowledge/     # Curated documents and verified SQL examples
├── evaluation/        # Dataset, references, checkpoints, reports and analysis
├── docs/              # Design, data, security and deployment documentation
├── docker-compose.yml
├── .env.example
└── DEVLOG.md
```

## Run locally

Prerequisites: Python 3.11 (Conda or another virtual environment), Docker Compose, Git, Node.js 22.12+ (22.x recommended), npm and a Gemini API key with access to the configured models.

### 1. Configure the project

```bash
git clone https://github.com/VedantGiri117/querymind-ai.git
cd querymind-ai
conda create -n querymind python=3.11 -y
conda activate querymind
python -m pip install -r backend/requirements-dev.txt
cp .env.example .env
```

Edit `.env` with your own local database credentials, reader passwords and Gemini key. Keep local host `127.0.0.1`, port `5433` and database `querymind` when using the default Compose setup. Never commit the real `.env` file. Do not use the public demo's credentials.

### 2. Initialise an empty local database

```bash
docker compose up -d postgres
docker compose ps
```

On a fresh database only, apply the four SQL scripts in numeric order:

```bash
for script in data/seed/00{1,2,3,4}_*.sql; do
  docker compose exec -T postgres psql \
    -U querymind_user -d querymind -v ON_ERROR_STOP=1 \
    < "$script" || break
done
```

Stop if any script fails. These commands use the default database and administrator name; adapt them if you changed those settings. Assign the two reader passwords interactively:

```bash
docker compose exec postgres psql -U querymind_user -d querymind
```

```text
\password querymind_reader
\password querymind_knowledge_reader
\q
```

Ensure both passwords match the corresponding settings in your private `.env`.

### 3. Seed and embed the data

For a new empty database, from the repository root:

```bash
PYTHONPATH=backend python -m app.ingestion.seed_retail
PYTHONPATH=backend python -m app.ingestion.verify_sql_examples
PYTHONPATH=backend python -m app.ingestion.seed_knowledge
```

The initial embedding operation needs API access. Do not blindly reseed an existing database.

### 4. Start the backend

```bash
python -m uvicorn app.main:app --app-dir backend --reload
```

Local API documentation: http://127.0.0.1:8000/docs

### 5. Start the frontend in another terminal

```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```

Ensure `VITE_API_BASE_URL=http://127.0.0.1:8000` in `frontend/.env.local`. Open http://localhost:5173.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Service information |
| GET | `/health` | Database connectivity |
| GET | `/schema` | Retail schema metadata |
| POST | `/query` | Natural-language query |

```bash
curl -X POST http://127.0.0.1:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"question":"How many customers are registered?","mode":"enhanced","allow_fallback":false}'
```

The response includes status, generated SQL, explanation, validated execution results and applicable pipeline telemetry. Requests may return clarification, unsupported status or controlled HTTP errors instead of results.

## Reproduce the evaluation

From the repository root, with the seeded local database and Gemini configuration available:

```bash
PYTHONPATH=backend python -m app.evaluation.run_evaluation \
  --output evaluation/results/retail_eval_v1_reproduction.json \
  --pause 3
```

If a provider interruption occurs, resume the same command without changing the source or dataset. Use a new output path for a new experiment. Do not overwrite the published checkpoint.

```bash
python evaluation/analyze_results.py \
  --input evaluation/results/retail_eval_v1_reproduction.json
```

The comparator checks reference result values, column count and ordering where specified. Repeated runs can differ because generation is variable; reference matches do not prove general SQL equivalence.

## Testing

```bash
PYTHONPATH=backend python -m unittest discover \
  -s backend/tests -p 'test_*.py'
python -m ruff check backend/ --select E,F,I,SIM,FURB192,RUF007
cd frontend
npm test
npm run lint
npm run build
```

Automated tests, live smoke tests and the formal LLM benchmark measure different properties and should not be conflated.

## Limitations and next steps

- Small, synthetic single-domain benchmark; broader real-world generalisation has not been established.
- Ambiguity handling remains incomplete; all modes missed one clarification case.
- SQL can be executable yet semantically incorrect. Correction only handles selected execution failures.
- Curated aliases and intent rules have limited coverage; arbitrary schemas and CSV uploads are not implemented.
- Browser-local history, provider quotas, free-hosting cold starts and process-local request limits constrain the demo.
- Future work: authentication, tenant isolation, stronger ambiguity detection, more diverse evaluation datasets, repeated benchmark runs and distributed rate limiting.

## Author

**Vedant Giri** — Creator and developer of QueryMind AI.

B.Tech in Artificial Intelligence and Data Science, Galgotias College of Engineering and Technology.

[GitHub profile](https://github.com/VedantGiri117) · [Project repository](https://github.com/VedantGiri117/querymind-ai) · [Live application](https://querymind-ai-chi.vercel.app)

## Research inspiration and acknowledgements

QueryMind AI is inspired by **FLINT (Financial LINking Text-to-SQL)**, a research system for querying complex financial databases. Credit for the original research belongs to its authors: **Arijit Sehanobish, Bruno Gomes Coelho, Guillaume Michel, Sophia Zhi, Valerie Faucon-Morin and Kristen Howell**.

### Original research paper

Sehanobish, A., Coelho, B. G., Michel, G., Zhi, S., Faucon-Morin, V., & Howell, K. (2026). *From Benchmarks to Production: A Text-to-SQL System for Complex Financial Data*. In Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing: Industry Track (pp. 699–719). Association for Computational Linguistics.

[Official publication (ACL Anthology)](https://aclanthology.org/2026.emnlp-industry.42/) · [arXiv:2610.03524](https://arxiv.org/abs/2610.03524)

### Research-to-implementation mapping

| FLINT research inspiration | QueryMind AI implementation |
|---|---|
| Dynamic lookup of domain entities | Canonical Indian retail entity catalogue and English/Hindi/Hinglish aliases |
| Retrieval of similar query templates | Gemini embeddings and pgvector retrieval over curated knowledge and verified SQL examples |
| Foreign-key-aware schema linking | Intent-based table selection and BFS traversal of the retail foreign-key graph |

QueryMind AI adapts these ideas to a synthetic Indian retail dataset and adds its own application-specific security controls, evaluation framework, interactive analytical interface and cloud deployment. This is an independent, research-inspired project, not an official FLINT implementation or a reproduction of its financial benchmark. Vedant Giri is the author of QueryMind AI, not a co-author of the cited research paper. The benchmark figures in this README are QueryMind AI's own measured results and should not be interpreted as FLINT's results or a direct comparison with them.

### Cite the original paper (BibTeX)

```bibtex
@inproceedings{sehanobish-etal-2026-benchmarks,
  title = {From Benchmarks to Production: A Text-to-{SQL} System for Complex Financial Data},
  author = {Sehanobish, Arijit and Coelho, Bruno Gomes and
            Michel, Guillaume and Zhi, Sophia and
            Faucon-Morin, Valerie and Howell, Kristen},
  booktitle = {Proceedings of the 2026 Conference on Empirical Methods in Natural Language Processing: Industry Track},
  editor = {Atanasova, Pepa and Haffari, Gholamreza and Wang, Minghan},
  year = {2026},
  month = oct,
  address = {Budapest, Hungary},
  publisher = {Association for Computational Linguistics},
  pages = {699--719},
  url = {https://aclanthology.org/2026.emnlp-industry.42/}
}
```

The original authors are gratefully acknowledged for the research that motivated this project.

Further reading: [Text-to-SQL design](docs/TEXT_TO_SQL.md) · [RAG design](docs/RAG_ARCHITECTURE.md) · [Enhanced architecture](docs/ENHANCED_ARCHITECTURE.md) · [Development log](DEVLOG.md) · [Deployment notes](docs/DEPLOYMENT.md).
