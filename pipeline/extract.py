import json
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

DATA_DIR = Path(__file__).parent.parent / "data" / "raw"
API_URL = "https://sampo.thl.fi/pivot/prod/fi/avo/perus14/fact_ahil_perus14.json"


_HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; THL-ETL-Pipeline/1.0)"}


def _download(url: str, dest: Path) -> Path:
    dest.mkdir(parents=True, exist_ok=True)
    out = dest / "avohilmo_perus14.json"
    r = requests.get(url, headers=_HEADERS, timeout=60)
    r.raise_for_status()
    out.write_bytes(r.content)
    print(f"Downloaded {len(r.content):,} bytes -> {out}")
    return out


def _parse_jsonstat(path: Path) -> pd.DataFrame:
    ds = json.loads(path.read_text(encoding="utf-8"))["dataset"]
    icd_labels = list(ds["dimension"]["icd10"]["category"]["label"].values())
    year_labels = list(ds["dimension"]["aika"]["category"]["label"].values())
    values = ds["value"]
    n_years = len(year_labels)

    rows = []
    for i, icd in enumerate(icd_labels):
        if icd.startswith("Kaikki"):
            continue
        for j, year in enumerate(year_labels):
            if not year.isdigit():
                continue
            raw_val = values.get(str(i * n_years + j))
            if raw_val is None:
                continue
            rows.append({
                "visit_date": pd.Timestamp(f"{year}-01-01"),
                "region": "Finland",
                "municipality": None,
                "visit_type": None,
                "icd10_code": icd,
                "age_group": None,
                "gender": None,
                "visit_count": int(raw_val),
            })

    return pd.DataFrame(rows)


def extract() -> pd.DataFrame:
    raw_file = _download(API_URL, DATA_DIR)
    df = _parse_jsonstat(raw_file)
    print(f"Extracted {len(df)} rows")
    print(df.to_string())
    return df


if __name__ == "__main__":
    extract()
