import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()


def _engine():
    url = (
        f"postgresql+psycopg2://{os.environ['POSTGRES_USER']}:{os.environ['POSTGRES_PASSWORD']}"
        f"@{os.environ['POSTGRES_HOST']}:{os.environ['POSTGRES_PORT']}/{os.environ['POSTGRES_DB']}"
    )
    return create_engine(url)


def load_raw(df: pd.DataFrame) -> None:
    """Truncate raw.visits and insert the extract DataFrame."""
    engine = _engine()
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE raw.visits RESTART IDENTITY"))
        df.to_sql("visits", conn, schema="raw", if_exists="append", index=False)
    print(f"Loaded {len(df)} rows into raw.visits")


def load_facts(df: pd.DataFrame) -> None:
    """Truncate analytics.fact_visits and insert the transform DataFrame."""
    engine = _engine()
    with engine.begin() as conn:
        conn.execute(text("TRUNCATE TABLE analytics.fact_visits RESTART IDENTITY"))
        df.to_sql("fact_visits", conn, schema="analytics", if_exists="append", index=False)
    print(f"Loaded {len(df)} rows into analytics.fact_visits")


if __name__ == "__main__":
    from pipeline.extract import extract
    from pipeline.transform import transform

    raw_df = extract()
    load_raw(raw_df)

    clean_df = transform(raw_df)
    load_facts(clean_df)

    print("Pipeline complete.")
