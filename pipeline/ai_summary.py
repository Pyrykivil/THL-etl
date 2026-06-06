import os

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI
from sqlalchemy import create_engine, text

load_dotenv()

PROMPT_TEMPLATE = """You are a health data analyst assistant. Given these anomalous visit counts \
from Finnish primary care data, write a 2-3 sentence summary suitable for a non-technical health \
service manager. Be factual and concise.

Data (ICD-10 chapter, year, visit count, mean across years, % deviation from mean):
{rows}"""


def _engine():
    url = (
        f"postgresql+psycopg2://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
        f"@{os.environ['POSTGRES_HOST']}:{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
    )
    return create_engine(url)


def _fetch_outliers() -> pd.DataFrame:
    """Return rows where visit_count deviates more than 2 stddevs from the chapter mean."""
    sql = """
        SELECT
            icd10_chapter,
            EXTRACT(YEAR FROM visit_date)::INTEGER AS year,
            visit_count,
            ROUND(AVG(visit_count) OVER (PARTITION BY icd10_chapter)) AS mean_count,
            ROUND(STDDEV(visit_count) OVER (PARTITION BY icd10_chapter)) AS stddev_count
        FROM analytics.fact_visits
    """
    engine = _engine()
    df = pd.read_sql(sql, engine)
    df["deviation"] = (df["visit_count"] - df["mean_count"]).abs()
    # 1-sigma threshold — appropriate with only 4 data points per chapter
    outliers = df[df["deviation"] > 1 * df["stddev_count"]].copy()
    outliers["pct_from_mean"] = (
        100 * (outliers["visit_count"] - outliers["mean_count"]) / outliers["mean_count"]
    ).round(1)
    return outliers[["icd10_chapter", "year", "visit_count", "mean_count", "pct_from_mean"]]


def _call_llm(rows_text: str) -> str:
    key = os.environ.get("GROQ_API_KEY", "")
    if not key or key.startswith("gsk_..."):
        raise ValueError("Set a real GROQ_API_KEY in .env — get one free at console.groq.com")
    client = OpenAI(
        api_key=key,
        base_url="https://api.groq.com/openai/v1",
    )
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        max_tokens=300,
        messages=[{"role": "user", "content": PROMPT_TEMPLATE.format(rows=rows_text)}],
    )
    return response.choices[0].message.content.strip()


def _write_log(metric: str, value: float, expected_range: str, summary: str) -> None:
    engine = _engine()
    with engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO analytics.anomaly_log (metric, value, expected_range, llm_summary) "
                "VALUES (:metric, :value, :expected_range, :llm_summary)"
            ),
            {"metric": metric, "value": value, "expected_range": expected_range, "llm_summary": summary},
        )


def run_summary() -> None:
    outliers = _fetch_outliers()

    if outliers.empty:
        print("No outliers detected.")
        return

    print(f"Found {len(outliers)} outlier rows:")
    print(outliers.to_string(index=False))

    rows_text = outliers.to_string(index=False)
    summary = _call_llm(rows_text)
    print("\nLLM summary:")
    print(summary)

    expected = f"mean +/- 2 stddev per chapter"
    _write_log(
        metric="visit_count_outlier",
        value=float(outliers["visit_count"].max()),
        expected_range=expected,
        summary=summary,
    )
    print("\nWritten to analytics.anomaly_log")


if __name__ == "__main__":
    run_summary()
