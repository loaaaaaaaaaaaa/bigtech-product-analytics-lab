"""Create a stakeholder-friendly Excel analysis workbook."""

from __future__ import annotations

import json

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.table import Table, TableStyleInfo

from src.config import DATA_PROCESSED, EXCEL, ensure_directories


HEADER_FILL = PatternFill("solid", fgColor="1F4E78")
HEADER_FONT = Font(color="FFFFFF", bold=True)
TITLE_FONT = Font(size=16, bold=True, color="1F1F1F")
NOTE_FONT = Font(size=10, color="666666")


def add_dataframe_sheet(
    workbook: Workbook,
    title: str,
    frame: pd.DataFrame,
    *,
    table_name: str,
) -> None:
    sheet = workbook.create_sheet(title)
    sheet.append(list(frame.columns))
    for row in frame.itertuples(index=False, name=None):
        sheet.append(list(row))
    for cell in sheet[1]:
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center")
    table = Table(
        displayName=table_name,
        ref=f"A1:{chr(64 + len(frame.columns))}{len(frame) + 1}",
    )
    table.tableStyleInfo = TableStyleInfo(
        name="TableStyleMedium2",
        showRowStripes=True,
    )
    sheet.add_table(table)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = table.ref
    for column in sheet.columns:
        width = max(len(str(cell.value)) if cell.value is not None else 0 for cell in column)
        sheet.column_dimensions[column[0].column_letter].width = min(max(width + 3, 12), 55)


def main() -> None:
    ensure_directories()
    monthly = pd.read_csv(DATA_PROCESSED / "monthly_kpis.csv")
    rfm = pd.read_csv(DATA_PROCESSED / "rfm_segments.csv")
    ab_metrics = pd.read_csv(DATA_PROCESSED / "ab_metrics.csv")
    ab_tests = pd.read_csv(DATA_PROCESSED / "ab_proportion_tests.csv")
    quality = pd.read_csv(DATA_PROCESSED / "data_quality.csv")
    retail_summary = json.loads(
        (DATA_PROCESSED / "retail_summary.json").read_text(encoding="utf-8")
    )
    ab_summary = json.loads(
        (DATA_PROCESSED / "ab_summary.json").read_text(encoding="utf-8")
    )

    workbook = Workbook()
    overview = workbook.active
    overview.title = "Overview"
    overview["A1"] = "Retail Growth & Cookie Cats Experiment"
    overview["A1"].font = TITLE_FONT
    overview["A2"] = "A reproducible SQL + experimentation portfolio project"
    overview["A2"].font = NOTE_FONT
    overview["A4"] = "Retail KPI"
    overview["B4"] = "Value"
    overview["A5"] = "Total revenue"
    overview["B5"] = retail_summary["total_revenue"]
    overview["A6"] = "Orders"
    overview["B6"] = retail_summary["orders"]
    overview["A7"] = "Identified customers"
    overview["B7"] = retail_summary["customers"]
    overview["A8"] = "Champions revenue share"
    overview["B8"] = retail_summary["champions_revenue_share_pct"] / 100
    overview["B8"].number_format = "0.0%"
    overview["B5"].number_format = "€#,##0"
    overview["A10"] = "A/B guardrail"
    overview["B10"] = "Result"
    overview["A11"] = "Users"
    overview["B11"] = ab_summary["users"]
    overview["A12"] = "Day-7 retention lift"
    overview["B12"] = ab_summary["retention_7_absolute_lift"]
    overview["B12"].number_format = "0.00%"
    overview["A13"] = "Day-7 BH-adjusted p-value"
    overview["B13"] = float(ab_tests.iloc[1]["p_value_bh"])
    overview["A14"] = "Decision"
    overview["B14"] = "Do not roll out gate_40"
    overview["A16"] = "Important note"
    overview["B16"] = (
        "Cookie Cats has no usable pre-treatment covariates in this file; "
        "heterogeneity analysis is intentionally not fabricated."
    )
    overview["B16"].alignment = Alignment(wrap_text=True, vertical="top")
    overview.column_dimensions["A"].width = 32
    overview.column_dimensions["B"].width = 65
    for cell in ("A4", "B4", "A10", "B10"):
        overview[cell].fill = HEADER_FILL
        overview[cell].font = HEADER_FONT

    add_dataframe_sheet(workbook, "Monthly KPI", monthly, table_name="MonthlyKPI")
    add_dataframe_sheet(workbook, "RFM Segments", rfm, table_name="RFMSegments")
    add_dataframe_sheet(workbook, "AB Metrics", ab_metrics, table_name="ABMetrics")
    add_dataframe_sheet(workbook, "AB Tests", ab_tests, table_name="ABTests")
    add_dataframe_sheet(workbook, "Data Quality", quality, table_name="DataQuality")

    monthly_sheet = workbook["Monthly KPI"]
    revenue_chart = LineChart()
    revenue_chart.title = "Monthly Revenue"
    revenue_chart.y_axis.title = "Revenue"
    revenue_chart.x_axis.title = "Month"
    data = Reference(monthly_sheet, min_col=2, min_row=1, max_row=len(monthly) + 1)
    categories = Reference(monthly_sheet, min_col=1, min_row=2, max_row=len(monthly) + 1)
    revenue_chart.add_data(data, titles_from_data=True)
    revenue_chart.set_categories(categories)
    revenue_chart.height = 8
    revenue_chart.width = 18
    monthly_sheet.add_chart(revenue_chart, "N2")

    rfm_sheet = workbook["RFM Segments"]
    revenue_bar = BarChart()
    revenue_bar.title = "Revenue by RFM Segment"
    revenue_bar.y_axis.title = "Revenue"
    data = Reference(rfm_sheet, min_col=3, min_row=1, max_row=len(rfm) + 1)
    categories = Reference(rfm_sheet, min_col=1, min_row=2, max_row=len(rfm) + 1)
    revenue_bar.add_data(data, titles_from_data=True)
    revenue_bar.set_categories(categories)
    revenue_bar.height = 8
    revenue_bar.width = 18
    rfm_sheet.add_chart(revenue_bar, "J2")

    ab_sheet = workbook["AB Metrics"]
    ab_chart = BarChart()
    ab_chart.title = "Retention by Variant"
    ab_chart.y_axis.title = "Retention"
    data = Reference(ab_sheet, min_col=3, max_col=4, min_row=1, max_row=3)
    categories = Reference(ab_sheet, min_col=1, min_row=2, max_row=3)
    ab_chart.add_data(data, titles_from_data=True)
    ab_chart.set_categories(categories)
    ab_chart.height = 8
    ab_chart.width = 16
    ab_sheet.add_chart(ab_chart, "K2")

    output = EXCEL / "retail_growth_and_ab_analysis.xlsx"
    workbook.save(output)
    print(f"Excel workbook written to {output}")


if __name__ == "__main__":
    main()
