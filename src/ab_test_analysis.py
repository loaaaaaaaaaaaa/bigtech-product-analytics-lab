"""Statistical evaluation of the Cookie Cats A/B experiment."""

from __future__ import annotations

import json

import numpy as np
import pandas as pd
from scipy import stats

from src.config import DATA_PROCESSED, ensure_directories


def two_proportion_test(control, treatment) -> dict[str, float]:
    n1, n2 = len(control), len(treatment)
    p1, p2 = control.mean(), treatment.mean()
    pooled = (control.sum() + treatment.sum()) / (n1 + n2)
    standard_error = np.sqrt(pooled * (1 - pooled) * (1 / n1 + 1 / n2))
    z_stat = (p2 - p1) / standard_error
    difference = p2 - p1
    unpooled_se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    return {
        "control_rate": p1,
        "treatment_rate": p2,
        "absolute_lift": difference,
        "relative_lift_pct": 100 * difference / p1,
        "ci95_low": difference - 1.96 * unpooled_se,
        "ci95_high": difference + 1.96 * unpooled_se,
        "z_stat": z_stat,
        "p_value": 2 * stats.norm.sf(abs(z_stat)),
    }


def bootstrap_difference(control, treatment, repetitions=2000, seed=2026) -> dict[str, float]:
    rng = np.random.default_rng(seed)
    mean_differences = np.empty(repetitions)
    median_differences = np.empty(repetitions)
    for index in range(repetitions):
        control_sample = rng.choice(control, len(control), replace=True)
        treatment_sample = rng.choice(treatment, len(treatment), replace=True)
        mean_differences[index] = treatment_sample.mean() - control_sample.mean()
        median_differences[index] = np.median(treatment_sample) - np.median(control_sample)
    return {
        "mean_difference": treatment.mean() - control.mean(),
        "mean_ci95_low": np.quantile(mean_differences, 0.025),
        "mean_ci95_high": np.quantile(mean_differences, 0.975),
        "median_difference": np.median(treatment) - np.median(control),
        "median_ci95_low": np.quantile(median_differences, 0.025),
        "median_ci95_high": np.quantile(median_differences, 0.975),
    }


def main() -> None:
    ensure_directories()
    users = pd.read_csv(DATA_PROCESSED / "cookie_cats_clean.csv")
    control = users[users["variant"] == "control"]
    treatment = users[users["variant"] == "treatment"]

    counts = users["variant"].value_counts()
    srm = stats.chisquare(
        [counts["control"], counts["treatment"]],
        f_exp=[len(users) / 2, len(users) / 2],
    )
    metrics = (
        users.groupby("variant")
        .agg(
            users=("userid", "count"),
            retention_1_rate=("retention_1", "mean"),
            retention_7_rate=("retention_7", "mean"),
            avg_game_rounds=("sum_gamerounds", "mean"),
            median_game_rounds=("sum_gamerounds", "median"),
            p95_game_rounds=("sum_gamerounds", lambda x: x.quantile(0.95)),
            max_game_rounds=("sum_gamerounds", "max"),
            extreme_user_rate=("sum_gamerounds", lambda x: (x >= 1000).mean()),
        )
        .reset_index()
    )
    metrics.to_csv(DATA_PROCESSED / "ab_metrics.csv", index=False)

    tests = []
    for metric in ("retention_1", "retention_7"):
        result = two_proportion_test(control[metric], treatment[metric])
        tests.append({"metric": metric, **result, "test": "two_proportion_z"})
    tests_frame = pd.DataFrame(tests)
    tests_frame["p_value_bh"] = stats.false_discovery_control(tests_frame["p_value"])
    tests_frame.to_csv(DATA_PROCESSED / "ab_proportion_tests.csv", index=False)

    rounds_bootstrap = bootstrap_difference(
        control["sum_gamerounds"].to_numpy(),
        treatment["sum_gamerounds"].to_numpy(),
    )
    filtered_control = control.loc[
        control["sum_gamerounds"] < control["sum_gamerounds"].max(), "sum_gamerounds"
    ]
    filtered_treatment = treatment.loc[
        treatment["sum_gamerounds"] < control["sum_gamerounds"].max(), "sum_gamerounds"
    ]
    filtered_bootstrap = bootstrap_difference(
        filtered_control.to_numpy(),
        filtered_treatment.to_numpy(),
        repetitions=1500,
        seed=2027,
    )
    mann_whitney = stats.mannwhitneyu(
        filtered_control,
        filtered_treatment,
        alternative="two-sided",
    )
    bootstrap_frame = pd.DataFrame(
        [
            {"sample": "full", **rounds_bootstrap},
            {"sample": "exclude_max_outlier", **filtered_bootstrap},
        ]
    )
    bootstrap_frame.to_csv(DATA_PROCESSED / "ab_rounds_bootstrap.csv", index=False)

    summary = {
        "users": int(len(users)),
        "control_users": int(len(control)),
        "treatment_users": int(len(treatment)),
        "srm_chi2": float(srm.statistic),
        "srm_p_value": float(srm.pvalue),
        "retention_1_p_value": float(tests_frame.iloc[0]["p_value"]),
        "retention_1_absolute_lift": float(tests_frame.iloc[0]["absolute_lift"]),
        "retention_7_p_value": float(tests_frame.iloc[1]["p_value"]),
        "retention_7_absolute_lift": float(tests_frame.iloc[1]["absolute_lift"]),
        "mann_whitney_p_value_after_excluding_max": float(mann_whitney.pvalue),
        "max_game_rounds": int(users["sum_gamerounds"].max()),
        "decision": (
            "Do not roll out gate_40. Day-7 retention is lower and there is no "
            "credible compensating engagement gain after outlier sensitivity analysis."
        ),
    }
    (DATA_PROCESSED / "ab_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
