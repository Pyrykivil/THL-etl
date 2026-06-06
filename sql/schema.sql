-- Auto-runs on first docker compose up
-- Creates schemas and tables for the THL ETL pipeline

CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS analytics;

-- Staging: loaded as-is from THL
CREATE TABLE IF NOT EXISTS raw.visits (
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

-- Clean fact table
CREATE TABLE IF NOT EXISTS analytics.fact_visits (
    id              SERIAL PRIMARY KEY,
    visit_date      DATE        NOT NULL,
    region          TEXT        NOT NULL,
    visit_type      TEXT,
    icd10_chapter   TEXT,
    age_group       TEXT,
    gender          TEXT,
    visit_count     INTEGER     NOT NULL,
    loaded_at       TIMESTAMP   DEFAULT NOW()
);

-- AI anomaly log
CREATE TABLE IF NOT EXISTS analytics.anomaly_log (
    id              SERIAL PRIMARY KEY,
    detected_at     TIMESTAMP   DEFAULT NOW(),
    metric          TEXT,
    value           NUMERIC,
    expected_range  TEXT,
    llm_summary     TEXT
);

