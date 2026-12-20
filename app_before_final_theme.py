from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from services.dashboard_analytics import (
    calculate_dashboard_metrics,
    create_time_summary,
    load_dashboard_data,
    resistance_by_antibiotic,
    resistance_by_organism,
    resistance_by_unit,
)
from services.theme import (
    apply_theme,
    render_disclaimer,
    render_footer,
    render_header,
)


PROJECT_FOLDER = Path(__file__).resolve().parent


apply_theme(
    "ICU-AMR Sentinel"
)


@st.cache_data
def get_dashboard_data():
    return load_dashboard_data()


try:
    dataframe = get_dashboard_data()
    metrics = calculate_dashboard_metrics(dataframe)

except Exception as error:
    st.error(
        "The dashboard could not load the laboratory dataset."
    )
    st.exception(error)
    st.stop()


st.sidebar.markdown(
    """
    <div style="
        font-size: 1.35rem;
        font-weight: 800;
        padding: 0.8rem 0 1.2rem 0;
    ">
        ICU-AMR Sentinel
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.caption(
    "Antimicrobial-resistance surveillance"
)

st.sidebar.divider()

st.sidebar.caption(
    "Prototype for professional review"
)

st.sidebar.caption(
    "No automated prescribing"
)


render_header(
    "Dashboard",
    "Antimicrobial-resistance surveillance and analytics.",
)


st.markdown(
    f"""
    <div style="
        background: rgba(0, 200, 150, 0.12);
        border: 1px solid rgba(0, 200, 150, 0.35);
        border-radius: 999px;
        display: inline-block;
        padding: 0.35rem 0.8rem;
        color: #063C3A;
        font-weight: 800;
        margin-bottom: 1rem;
    ">
        Source: ICU laboratory demo dataset
    </div>
    """,
    unsafe_allow_html=True,
)


metric_one, metric_two, metric_three, metric_four = (
    st.columns(4)
)

with metric_one:
    st.metric(
        "Laboratory results",
        metrics["total_results"],
    )

with metric_two:
    st.metric(
        "Resistant results",
        metrics["resistant_results"],
    )

with metric_three:
    st.metric(
        "Resistance rate",
        f"{metrics['resistance_rate']:.1%}",
    )

with metric_four:
    st.metric(
        "Duplicate records",
        metrics["duplicate_count"],
    )


st.divider()


organism_column, antibiotic_column = st.columns(
    2,
    gap="large",
)


with organism_column:
    st.subheader("Resistance by organism")

    organism_summary = resistance_by_organism(
        dataframe
    ).copy()

    organism_chart = px.bar(
        organism_summary,
        x="organism",
        y="resistance_rate",
        color="resistance_rate",
        color_continuous_scale=[
            "#B8F7E4",
            "#00C896",
            "#063C3A",
        ],
        text_auto=".1%",
        labels={
            "organism": "Organism",
            "resistance_rate": "Resistance rate",
        },
    )

    organism_chart.update_layout(
        height=380,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
        yaxis_tickformat=".0%",
        margin=dict(
            l=10,
            r=10,
            t=25,
            b=10,
        ),
    )

    st.plotly_chart(
        organism_chart,
        use_container_width=True,
    )


with antibiotic_column:
    st.subheader("Resistance by antibiotic")

    antibiotic_summary = resistance_by_antibiotic(
        dataframe
    ).copy()

    antibiotic_chart = px.bar(
        antibiotic_summary,
        x="resistance_rate",
        y="antibiotic",
        orientation="h",
        color="resistance_rate",
        color_continuous_scale=[
            "#B8F7E4",
            "#00C896",
            "#063C3A",
        ],
        text_auto=".1%",
        labels={
            "antibiotic": "Antibiotic",
            "resistance_rate": "Resistance rate",
        },
    )

    antibiotic_chart.update_layout(
        height=380,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
        xaxis_tickformat=".0%",
        margin=dict(
            l=10,
            r=10,
            t=25,
            b=10,
        ),
    )

    st.plotly_chart(
        antibiotic_chart,
        use_container_width=True,
    )


st.divider()


trend_column, alert_column = st.columns(
    2,
    gap="large",
)


with trend_column:
    st.subheader("Resistance trend")

    time_summary = create_time_summary(
        dataframe
    )

    if time_summary.empty:
        st.info(
            "A time trend is unavailable because the "
            "current dataset has no usable date column."
        )
    else:
        trend_chart = px.line(
            time_summary,
            x="period",
            y="resistance_rate",
            markers=True,
            labels={
                "period": "Period",
                "resistance_rate": "Resistance rate",
            },
        )

        trend_chart.update_traces(
            line_color="#00C896",
            line_width=4,
        )

        trend_chart.update_layout(
            height=330,
            plot_bgcolor="white",
            paper_bgcolor="white",
            yaxis_tickformat=".0%",
        )

        st.plotly_chart(
            trend_chart,
            use_container_width=True,
        )


with alert_column:
    st.subheader("Surveillance alerts")

    if metrics["duplicate_count"] > 0:
        st.warning(
            f"{metrics['duplicate_count']} duplicate laboratory "
            "record(s) detected."
        )

    if metrics["resistance_rate"] >= 0.30:
        st.error(
            f"Overall resistance is "
            f"{metrics['resistance_rate']:.1%}."
        )

    if metrics["duplicate_count"] == 0 and (
        metrics["resistance_rate"] < 0.30
    ):
        st.success(
            "No high-priority alerts detected."
        )

    st.info(
        f"{metrics['organism_count']} organisms and "
        f"{metrics['antibiotic_count']} antibiotics are "
        "represented in the dataset."
    )


unit_summary = resistance_by_unit(dataframe)

if not unit_summary.empty:
    st.divider()
    st.subheader("Resistance by ICU unit")

    unit_chart = px.bar(
        unit_summary,
        x="icu_unit",
        y="resistance_rate",
        color="resistance_rate",
        color_continuous_scale=[
            "#B8F7E4",
            "#00C896",
            "#063C3A",
        ],
        text_auto=".1%",
        labels={
            "icu_unit": "ICU unit",
            "resistance_rate": "Resistance rate",
        },
    )

    unit_chart.update_layout(
        height=330,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
        yaxis_tickformat=".0%",
    )

    st.plotly_chart(
        unit_chart,
        use_container_width=True,
    )
else:
    st.info(
        "ICU-unit comparison is unavailable because the "
        "current dataset has no icu_unit column."
    )


render_disclaimer()
render_footer()