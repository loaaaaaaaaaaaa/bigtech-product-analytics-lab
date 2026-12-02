"""Interactive Streamlit dashboard for retail growth and Cookie Cats A/B results."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

st.set_page_config(
    page_title="Product Analytics Lab",
    page_icon="📊",
    layout="wide",
)


@st.cache_data
def load_data():
    monthly = pd.read_csv(DATA / "monthly_kpis.csv")
    rfm = pd.read_csv(DATA / "rfm_segments.csv")
    cohort = pd.read_csv(DATA / "cohort_retention.csv")
    ab_metrics = pd.read_csv(DATA / "ab_metrics.csv")
    ab_tests = pd.read_csv(DATA / "ab_proportion_tests.csv")
    ab_bootstrap = pd.read_csv(DATA / "ab_rounds_bootstrap.csv")
    quality = pd.read_csv(DATA / "data_quality.csv")
    retail_summary = json.loads((DATA / "retail_summary.json").read_text(encoding="utf-8"))
    ab_summary = json.loads((DATA / "ab_summary.json").read_text(encoding="utf-8"))
    return (
        monthly,
        rfm,
        cohort,
        ab_metrics,
        ab_tests,
        ab_bootstrap,
        quality,
        retail_summary,
        ab_summary,
    )


(
    monthly,
    rfm,
    cohort,
    ab_metrics,
    ab_tests,
    ab_bootstrap,
    quality,
    retail_summary,
    ab_summary,
) = load_data()

st.title("Product Analytics Casebook")
st.caption(
    "Retail growth diagnosis on UCI Online Retail II + experiment evaluation "
    "on the Cookie Cats A/B test"
)

overview, customers, experiment, quality_tab = st.tabs(
    ["Growth overview", "Customer segments", "A/B experiment", "Data quality"]
)

with overview:
    column_1, column_2, column_3, column_4 = st.columns(4)
    column_1.metric("Valid revenue", f"€{retail_summary['total_revenue']:,.0f}")
    column_2.metric("Orders", f"{retail_summary['orders']:,}")
    column_3.metric("Customers", f"{retail_summary['customers']:,}")
    column_4.metric(
        "Month-1 retention",
        f"{retail_summary['month_1_retention_mean_pct']:.1f}%",
    )

    figure = px.line(
        monthly,
        x="month",
        y="revenue",
        markers=True,
        title="Monthly valid revenue",
        labels={"month": "Month", "revenue": "Revenue"},
    )
    figure.add_vrect(
        x0="2011-12",
        x1="2011-12",
        fillcolor="grey",
        opacity=0.14,
        line_width=0,
        annotation_text="Partial month",
        annotation_position="top left",
    )
    figure.update_layout(template="plotly_white", hovermode="x unified")
    st.plotly_chart(figure, use_container_width=True)

    lower_1, lower_2 = st.columns(2)
    with lower_1:
        average_order = px.line(
            monthly,
            x="month",
            y="avg_order_value",
            markers=True,
            title="Average order value",
        )
        average_order.update_layout(template="plotly_white")
        st.plotly_chart(average_order, use_container_width=True)
    with lower_2:
        customer_trend = px.line(
            monthly,
            x="month",
            y="purchasing_customers",
            markers=True,
            title="Monthly purchasing customers",
        )
        customer_trend.update_layout(template="plotly_white")
        st.plotly_chart(customer_trend, use_container_width=True)

with customers:
    rfm_figure = px.bar(
        rfm.sort_values("revenue"),
        x="revenue",
        y="segment",
        orientation="h",
        color="revenue_share_pct",
        title="Revenue by RFM segment",
        text="revenue_share_pct",
        labels={"revenue": "Revenue", "segment": "Segment"},
    )
    rfm_figure.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    rfm_figure.update_layout(template="plotly_white", coloraxis_showscale=False)
    st.plotly_chart(rfm_figure, use_container_width=True)

    retention_pivot = cohort.pivot(
        index="cohort_month",
        columns="month_index",
        values="retention_pct",
    )
    heatmap = go.Figure(
        data=go.Heatmap(
            z=retention_pivot.values,
            x=retention_pivot.columns,
            y=retention_pivot.index,
            colorscale="Blues",
            colorbar={"title": "Retention %"},
            hovertemplate="Cohort=%{y}<br>Month=%{x}<br>Retention=%{z:.1f}%<extra></extra>",
        )
    )
    heatmap.update_layout(
        title="Monthly cohort retention",
        xaxis_title="Months since first purchase",
        yaxis_title="Cohort",
        template="plotly_white",
        height=620,
    )
    st.plotly_chart(heatmap, use_container_width=True)

with experiment:
    treatment = ab_tests.copy()
    treatment["metric"] = treatment["metric"].replace(
        {"retention_1": "Day-1 retention", "retention_7": "Day-7 retention"}
    )
    st.subheader("Experiment validity")
    st.write(
        f"Sample-ratio chi-square p-value: **{ab_summary['srm_p_value']:.4f}**. "
        "The result is above the strict 0.1% SRM alarm threshold but should be monitored."
    )
    st.subheader("Retention impact")
    retention_long = ab_metrics.melt(
        id_vars="variant",
        value_vars=["retention_1_rate", "retention_7_rate"],
        var_name="metric",
        value_name="rate",
    )
    retention_long["metric"] = retention_long["metric"].map(
        {
            "retention_1_rate": "Day-1 retention",
            "retention_7_rate": "Day-7 retention",
        }
    )
    retention_figure = px.bar(
        retention_long,
        x="metric",
        y="rate",
        color="variant",
        barmode="group",
        title="Retention by experiment variant",
        text_auto=".2%",
    )
    retention_figure.update_yaxes(tickformat=".0%")
    retention_figure.update_layout(template="plotly_white")
    st.plotly_chart(retention_figure, use_container_width=True)

    st.dataframe(
        treatment[
            [
                "metric",
                "control_rate",
                "treatment_rate",
                "absolute_lift",
                "ci95_low",
                "ci95_high",
                "p_value",
                "p_value_bh",
            ]
        ].style.format(
            {
                "control_rate": "{:.2%}",
                "treatment_rate": "{:.2%}",
                "absolute_lift": "{:.2%}",
                "ci95_low": "{:.2%}",
                "ci95_high": "{:.2%}",
                "p_value": "{:.4f}",
                "p_value_bh": "{:.4f}",
            }
        ),
        hide_index=True,
        use_container_width=True,
    )
    st.subheader("Extreme-user sensitivity")
    st.dataframe(ab_bootstrap, hide_index=True, use_container_width=True)
    st.error(
        "Decision: do not roll out gate_40. Day-7 retention is lower and no credible "
        "engagement gain remains after excluding the extreme player."
    )

with quality_tab:
    st.dataframe(quality, hide_index=True, use_container_width=True)
    st.markdown(
        """
        **Validation checks**
        - No orphan date or product keys.
        - Valid sales contain only positive quantities and prices.
        - Cookie Cats contains 90,189 unique users.
        - One extreme user is explicitly tested through sensitivity analysis.
        """
    )
