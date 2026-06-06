import pandas as pd


def transform(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw extract DataFrame into analytics.fact_visits shape."""
    out = df.copy()

    # Derive single-letter ICD-10 chapter from the full label (e.g. "J" from "J00-J99 ...")
    out["icd10_chapter"] = out["icd10_code"].str[0]

    # Drop rows that can't be loaded into fact_visits
    out = out.dropna(subset=["visit_date", "visit_count"])
    out = out[out["visit_count"] > 0]

    # region NOT NULL constraint — filter any unexpected nulls
    out = out.dropna(subset=["region"])

    out["visit_date"] = pd.to_datetime(out["visit_date"])
    out["visit_count"] = out["visit_count"].astype(int)

    return out[["visit_date", "region", "visit_type", "icd10_chapter", "age_group", "gender", "visit_count"]]


if __name__ == "__main__":
    from pipeline.extract import extract

    raw = extract()
    clean = transform(raw)
    print(f"Transformed {len(clean)} rows")
    print(clean.to_string())
