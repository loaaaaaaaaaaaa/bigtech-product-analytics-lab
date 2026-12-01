"""Shared project paths and metric settings."""

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"
EXCEL = ROOT / "excel"
ASSETS = ROOT / "assets"
SQL = ROOT / "sql"

DB_PATH = ROOT / "retail_analytics.duckdb"
COOKIE_PATH = DATA_RAW / "cookie_cats.csv"
RETAIL_PATH = DATA_RAW / "online_retail_II.xlsx"
TRANSACTIONS_PATH = DATA_PROCESSED / "transactions.parquet"


def ensure_directories() -> None:
    for path in (DATA_RAW, DATA_PROCESSED, REPORTS, EXCEL, ASSETS):
        path.mkdir(parents=True, exist_ok=True)

