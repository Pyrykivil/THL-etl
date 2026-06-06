# THL Health Data ETL Pipeline

> Working document — paste this at the start of every AI session for full context.

## Goal

Build a data engineering portfolio project for a Data Engineer Trainee application at Nordic Healthcare Group (NHG). The project demonstrates: ETL pipeline construction, PostgreSQL data modelling, Python scripting, and AI-assisted analytics — using real Finnish open health data from THL.

## Target role

**Company:** Nordic Healthcare Group (NHG)  
**Role:** Data Engineer Trainee (4–6 months, paid)  
**Team:** Analytics & Insight, part of Products business  
**Their stack:** PostgreSQL, Power BI, Python, AI tools (Copilot, ChatGPT)  
**Why this project fits:** Mirrors their stack exactly; uses health domain data relevant to their clients

## Tech stack

| Layer | Tool | Notes |
|---|---|---|
| Language | Python 3.12 | pandas, SQLAlchemy, requests |
| Database | PostgreSQL 16 | running in Docker |
| Orchestration | cron / manual | Airflow only if time allows |
| AI layer | OpenAI API | anomaly summarisation |
| Visualisation | matplotlib + Metabase | Metabase in Docker |
| Infra | Docker Compose | postgres + metabase + pipeline |
| Version control | Git + GitHub | public repo, link in CV |

## Data source

**THL Avohilmo** — primary care visit data (open, no registration needed)  
URL: https://thl.fi/fi/tilastot-ja-data/aineistot-ja-palvelut/avoin-data  
Fallback: HILMO inpatient discharge data (same portal)

Fields of interest: visit date, region (maakunta), visit type, diagnosis (ICD-10), age group, gender

## Project structure

```
thl-etl/
├── PROJECT.md              ← this file
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env.example
├── .env                    ← gitignored
├── pipeline/
│   ├── __init__.py
│   ├── extract.py          ← fetch from THL API / CSV
│   ├── transform.py        ← clean, validate, normalise
│   ├── load.py             ← write to PostgreSQL
│   └── ai_summary.py       ← call OpenAI, return plain text summary
├── sql/
│   ├── schema.sql          ← CREATE TABLE statements
│   └── views.sql           ← BI-ready views for Metabase
├── notebooks/
│   └── exploration.ipynb   ← initial data exploration
└── README.md               ← public-facing, links to screenshots
```

## Database schema (draft)

```sql
-- Raw staging table (loaded as-is from THL)
CREATE TABLE raw.visits (
    id              SERIAL PRIMARY KEY,
    loaded_at       TIMESTAMP DEFAULT NOW(),
    visit_date      DATE,
    region          TEXT,
    municipality    TEXT,
    visit_type      TEXT,
    icd10_code      TEXT,
    age_group       TEXT,
    gender          TEXT,
    visit_count     INTEGER
);

-- Clean fact table (after transform)
CREATE TABLE analytics.fact_visits (
    id              SERIAL PRIMARY KEY,
    visit_date      DATE        NOT NULL,
    region          TEXT        NOT NULL,
    visit_type      TEXT,
    icd10_chapter   TEXT,       -- derived from icd10_code first char
    age_group       TEXT,
    gender          TEXT,
    visit_count     INTEGER     NOT NULL,
    loaded_at       TIMESTAMP   DEFAULT NOW()
);

-- Anomaly log (populated by ai_summary.py)
CREATE TABLE analytics.anomaly_log (
    id              SERIAL PRIMARY KEY,
    detected_at     TIMESTAMP   DEFAULT NOW(),
    metric          TEXT,
    value           NUMERIC,
    expected_range  TEXT,
    llm_summary     TEXT
);
```

## ETL flow

```
THL open data (CSV / API)
        ↓ extract.py
  raw.visits (staging)
        ↓ transform.py
  analytics.fact_visits
        ↓ ai_summary.py
  anomaly_log + console report
        ↓
  Metabase dashboard (views.sql)
```

## AI component

`ai_summary.py` runs after each load. It:
1. Queries Postgres for outliers (visit_count > mean + 2*stddev by region/week)
2. Sends a structured prompt to OpenAI GPT-4o-mini
3. Writes the plain-text summary back to `analytics.anomaly_log`

Prompt template (adjust as needed):
```
You are a health data analyst assistant. Given these anomalous visit counts
from Finnish primary care data, write a 2–3 sentence summary suitable for
a non-technical health service manager. Be factual and concise.

Data: {rows}
```

## Current status

- [x] Week 1 — Setup & explore
  - [x] Git repo initialised
  - [x] Docker environment running (postgres + metabase)
  - [x] THL dataset downloaded and inspected
  - [x] schema.sql written and applied
- [x] Week 2 — ETL pipeline
  - [x] extract.py working
  - [x] transform.py working
  - [x] load.py working
  - [x] end-to-end run successful
- [x] Week 3 — AI + visualisation
  - [x] ai_summary.py working (Groq llama-3.1-8b-instant, free tier)
  - [x] views.sql written
  - [x] Metabase dashboard with 3+ charts
- [ ] Week 4 — Polish & ship
  - [ ] README with screenshots
  - [ ] Clean git history
  - [ ] v1.0 tag pushed

## How to run

```bash
# 1. Start infrastructure
docker compose up -d

# 2. Apply schema
docker exec -i thl_postgres psql -U pipeline -d thldb < sql/schema.sql

# 3. Run pipeline
python -m pipeline.extract
python -m pipeline.transform
python -m pipeline.load
python -m pipeline.ai_summary

# 4. Open Metabase
open http://localhost:3000
```

## Environment variables (.env)

```
POSTGRES_USER=pipeline
POSTGRES_PASSWORD=changeme
POSTGRES_DB=thldb
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
OPENAI_API_KEY=sk-...
```

## Notes for AI sessions

- Always check `## Current status` first to know where we are
- Prefer simple, readable Python over clever one-liners
- SQL should be compatible with PostgreSQL 16
- Keep OpenAI calls cheap: use gpt-4o-mini, max_tokens=300
- When suggesting schema changes, update schema.sql in this doc too
