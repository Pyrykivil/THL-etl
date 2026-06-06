-- BI-ready views for Metabase dashboards
-- Run after schema.sql and after fact_visits is populated

-- 1. Total visits by ICD-10 chapter per year
CREATE OR REPLACE VIEW analytics.v_visits_by_chapter AS
SELECT
    EXTRACT(YEAR FROM visit_date)::INTEGER AS year,
    icd10_chapter,
    SUM(visit_count) AS total_visits
FROM analytics.fact_visits
GROUP BY year, icd10_chapter
ORDER BY year, total_visits DESC;

-- 2. Year-over-year change per chapter (excludes partial years)
CREATE OR REPLACE VIEW analytics.v_yoy_change AS
SELECT
    curr.icd10_chapter,
    curr.year,
    curr.total_visits,
    prev.total_visits AS prev_year_visits,
    ROUND(
        100.0 * (curr.total_visits - prev.total_visits) / NULLIF(prev.total_visits, 0),
        1
    ) AS pct_change
FROM analytics.v_visits_by_chapter curr
LEFT JOIN analytics.v_visits_by_chapter prev
    ON curr.icd10_chapter = prev.icd10_chapter
    AND curr.year = prev.year + 1
ORDER BY curr.year, curr.icd10_chapter;

-- 3. All-time top chapters by total visit volume
CREATE OR REPLACE VIEW analytics.v_top_chapters AS
SELECT
    icd10_chapter,
    SUM(visit_count) AS total_visits,
    MIN(EXTRACT(YEAR FROM visit_date))::INTEGER AS first_year,
    MAX(EXTRACT(YEAR FROM visit_date))::INTEGER AS last_year
FROM analytics.fact_visits
GROUP BY icd10_chapter
ORDER BY total_visits DESC;
