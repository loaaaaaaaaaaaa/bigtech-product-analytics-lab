"""Integrity and statistical tests for the portfolio project."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

from src.config import DATA_PROCESSED, DB_PATH


class DataIntegrityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sales = pd.read_parquet(DATA_PROCESSED / "transactions.parquet")
        cls.cookie = pd.read_csv(DATA_PROCESSED / "cookie_cats_clean.csv")
        cls.connection = duckdb.connect(str(DB_PATH), read_only=True)

    @classmethod
    def tearDownClass(cls):
        cls.connection.close()

    def test_expected_row_counts(self):
        self.assertEqual(len(self.sales), 1_033_036)
        self.assertEqual(len(self.cookie), 90_189)
        self.assertEqual(self.sales.loc[self.sales["is_valid_sale"]].shape[0], 1_003_214)

    def test_no_duplicate_experiment_users(self):
        self.assertFalse(self.cookie["userid"].duplicated().any())
        self.assertEqual(set(self.cookie["version"]), {"gate_30", "gate_40"})

    def test_no_orphan_dimension_keys(self):
        orphan_dates = self.connection.execute(
            """
            SELECT count(*)
            FROM fact_sales f
            LEFT JOIN dim_date d USING (date_key)
            WHERE d.date_key IS NULL
            """
        ).fetchone()[0]
        orphan_products = self.connection.execute(
            """
            SELECT count(*)
            FROM fact_sales f
            LEFT JOIN dim_product p USING (stock_code)
            WHERE p.stock_code IS NULL
            """
        ).fetchone()[0]
        self.assertEqual(orphan_dates, 0)
        self.assertEqual(orphan_products, 0)


class StatisticalTests(unittest.TestCase):
    def test_two_proportion_direction(self):
        control = np.array([1] * 448 + [0] * 552)
        treatment = np.array([1] * 442 + [0] * 558)
        p_control = control.mean()
        p_treatment = treatment.mean()
        self.assertAlmostEqual(p_treatment - p_control, -0.006)

    def test_ab_outputs_cover_primary_metrics(self):
        tests = pd.read_csv(DATA_PROCESSED / "ab_proportion_tests.csv")
        self.assertEqual(set(tests["metric"]), {"retention_1", "retention_7"})
        self.assertTrue((tests["ci95_low"] <= tests["ci95_high"]).all())
        self.assertTrue((tests["p_value"].between(0, 1)).all())

    def test_rfm_shares_sum_to_100(self):
        rfm = pd.read_csv(DATA_PROCESSED / "rfm_segments.csv")
        self.assertAlmostEqual(rfm["customer_share_pct"].sum(), 100, places=1)
        self.assertAlmostEqual(rfm["revenue_share_pct"].sum(), 100, places=1)

    def test_decision_memo_exists(self):
        summary = json.loads(
            (DATA_PROCESSED / "ab_summary.json").read_text(encoding="utf-8")
        )
        self.assertIn("Do not roll out", summary["decision"])


if __name__ == "__main__":
    unittest.main()
