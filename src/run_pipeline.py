"""Run the complete data preparation and analytics pipeline."""

from __future__ import annotations

import subprocess
import sys


STEPS = (
    "scripts.download_data",
    "src.prepare_data",
    "src.build_database",
    "src.retail_analysis",
    "src.ab_test_analysis",
    "src.create_reports",
    "src.create_excel",
)


def run(module: str) -> None:
    print(f"\n=== {module} ===")
    subprocess.run([sys.executable, "-m", module], check=True)


def main() -> None:
    for step in STEPS:
        run(step)


if __name__ == "__main__":
    main()
