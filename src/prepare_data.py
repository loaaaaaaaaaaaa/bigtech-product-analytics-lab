"""Clean the public datasets and create analysis-ready files."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from src.config import (
    COOKIE_PATH,
    DATA_PROCESSED,
    RETAIL_PATH,
    TRANSACTIONS_PATH,
    ensure_directories,
)


def clean_retail() -> pd.DataFrame:
    sheets = pd.read_excel(
        RETAIL_PATH,
        sheet_name=None,
        dtype={
            "Invoice": "string",
            "StockCode": "string",
            "Description": "string",
            "Customer ID": "float64",
        },
    )
    retail = pd.concat(sheets.values(), ignore_index=True)
    retail.columns = [
        "invoice_id",
        "stock_code",
        "description",
        "quantity",
        "invoice_datetime",
        "unit_price",
        "customer_id",
        "country",
    ]

    retail["invoice_id"] = retail["invoice_id"].str.strip()
    retail["stock_code"] = retail["stock_code"].str.strip()
    retail["description"] = (
        retail["description"].fillna("Unknown").str.strip().str.replace(r"\s+", " ", regex=True)
    )
    retail["customer_id"] = retail["customer_id"].astype("Int64")
    retail["country"] = retail["country"].fillna("Unknown").str.strip()
    retail["invoice_datetime"] = pd.to_datetime(retail["invoice_datetime"], errors="coerce")
    retail["quantity"] = pd.to_numeric(retail["quantity"], errors="coerce").fillna(0).astype(int)
    retail["unit_price"] = pd.to_numeric(retail["unit_price"], errors="coerce").fillna(0.0)

    retail = retail.dropna(subset=["invoice_datetime"])
    retail = retail.drop_duplicates()
    retail["is_cancelled"] = retail["invoice_id"].str.upper().str.startswith("C")
    retail["is_return"] = retail["is_cancelled"] | (retail["quantity"] < 0)
    retail["is_adjustment"] = (
        retail["stock_code"].isna()
        | ~retail["stock_code"].str.match(r"^\d", na=False)
    )
    retail["is_valid_sale"] = (
        ~retail["is_cancelled"]
        & (retail["quantity"] > 0)
        & (retail["unit_price"] > 0)
        & (~retail["is_adjustment"])
    )
    retail["revenue"] = retail["quantity"] * retail["unit_price"]
    retail["invoice_date"] = retail["invoice_datetime"].dt.normalize()
    retail["year"] = retail["invoice_datetime"].dt.year
    retail["month"] = retail["invoice_datetime"].dt.to_period("M").astype(str)
    retail["week"] = (
        retail["invoice_datetime"]
        .dt.to_period("W-MON")
        .dt.start_time.dt.normalize()
    )
    retail["has_customer"] = retail["customer_id"].notna()
    retail = retail.sort_values(["invoice_datetime", "invoice_id", "stock_code"]).reset_index(
        drop=True
    )
    return retail


def clean_cookie_cats() -> pd.DataFrame:
    cookie = pd.read_csv(COOKIE_PATH)
    expected = {"userid", "version", "sum_gamerounds", "retention_1", "retention_7"}
    if not expected.issubset(cookie.columns):
        raise ValueError("Cookie Cats columns do not match the expected schema")
    cookie = cookie.drop_duplicates(subset=["userid"])
    cookie["retention_1"] = cookie["retention_1"].astype(int)
    cookie["retention_7"] = cookie["retention_7"].astype(int)
    cookie["variant"] = cookie["version"].map(
        {"gate_30": "control", "gate_40": "treatment"}
    )
    if cookie["variant"].isna().any():
        raise ValueError("Unexpected Cookie Cats group label")
    return cookie


def main() -> None:
    ensure_directories()
    print("Cleaning Online Retail II...")
    retail = clean_retail()
    retail.to_parquet(TRANSACTIONS_PATH, index=False)
    print("Cleaning Cookie Cats...")
    cookie = clean_cookie_cats()
    cookie.to_csv(DATA_PROCESSED / "cookie_cats_clean.csv", index=False)
    print(f"Transactions: {len(retail):,} rows -> {TRANSACTIONS_PATH}")
    print(f"Cookie Cats users: {len(cookie):,}")
    print(f"Valid sales rows: {retail['is_valid_sale'].sum():,}")
    print(f"Return/cancellation rows: {retail['is_return'].sum():,}")


if __name__ == "__main__":
    main()
