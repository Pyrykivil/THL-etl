# THL Health Data ETL Pipeline

A data engineering portfolio project built with real Finnish open health data from THL (Finnish Institute for Health and Welfare). Demonstrates a full ETL pipeline, PostgreSQL data modelling, and AI-assisted anomaly detection — using the same stack as Nordic Healthcare Group (NHG): **Python, PostgreSQL, and AI tools**.

## Dashboard

![THL Primary Care Overview Dashboard](fulldashboard.jpg)

![Visit Trends by Disease Category](closercropoftrendsdashb.jpg)

## What it does

Fetches aggregated primary care visit data from the THL Avohilmo API, loads it into PostgreSQL, detects statistical anomalies, and generates plain-language summaries using an LLM. Results are visualised in a Metabase dashboard.

```
THL Avohilmo API (public)
        ↓ extract.py        — fetches JSON-stat data, parses into DataFrame
  raw.visits (staging)
        ↓ transform.py      — cleans, derives ICD-10 chapter codes
  analytics.fact_visits
        ↓ ai_summary.py     — detects outliers, summarises with Llama 3.1 via Groq
  analytics.anomaly_log
        ↓ views.sql
  Metabase dashboard
```

## Tech stack

| Layer | Tool |
|---|---|
| Language | Python 3.12 |
| Database | PostgreSQL 16 (Docker) |
| Visualisation | Metabase (Docker) |
| AI | Llama 3.1 8B via Groq API (free tier) |
| Data source | THL Avohilmo — sampo.thl.fi public API |

## Key findings

- **Z-chapter** (health service contacts) and **K-chapter** (digestive diseases) are the highest-volume categories, each with ~6M visits across 2023–2026
- **U-chapter** (COVID-related codes) shows the sharpest anomaly: 114k visits in 2023 dropping to 3k by 2026, flagged automatically by the AI component
- **D-chapter** (blood diseases) saw the strongest growth: +24.8% from 2023 to 2024
- Mental health (F-chapter) visits trended upward from 705k (2023) to 812k (2025)

## Quick start

```bash
# 1. Clone and configure
git clone https://github.com/Pyrykivil/thl-etl.git
cd thl-etl
cp .env.example .env
# Edit .env — add your GROQ_API_KEY (free at console.groq.com)

# 2. Start infrastructure
docker compose up -d

# 3. Run pipeline
pip install -r requirements.txt
python -m pipeline.extract
python -m pipeline.transform
python -m pipeline.load
python -m pipeline.ai_summary

# 4. Open dashboard
# http://localhost:3000
```

## Project structure

```
thl-etl/
├── pipeline/
│   ├── extract.py      — fetch from THL Avohilmo API
│   ├── transform.py    — clean and normalise
│   ├── load.py         — write to PostgreSQL
│   └── ai_summary.py  — anomaly detection + LLM summary
├── sql/
│   ├── schema.sql      — table definitions (auto-applied on docker compose up)
│   └── views.sql       — BI views for Metabase
├── docker-compose.yml  — postgres + metabase
└── .env.example
```

## Data source

**THL Avohilmo** — Finnish primary care visit statistics, publicly available at no cost.  
Endpoint: `https://sampo.thl.fi/pivot/prod/fi/avo/perus14/fact_ahil_perus14.json`  
Licence: CC BY 4.0
