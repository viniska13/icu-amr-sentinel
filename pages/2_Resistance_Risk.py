import plotly.express as px
import streamlit as st

from services.dashboard_analytics import (
    load_dashboard_data,
)
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "Resistance Risk",
    "Review descriptive resistance indicators for professional assessment.",
)


@st.cache_data
def get_data():
    return load_dashboard_data()


try:
    dataframe = get_data()
except Exception as error:
    st.error(
        "The laboratory dataset could not be loaded."
    )
    st.exception(error)
    st.stop()


organism_summary = (
    dataframe
    .groupby("organism")
    .agg(
        total_results=(
            "is_resistant",
            "size",
        ),
        resistant_results=(
            "is_resistant",
            "sum",
        ),
    )
    .reset_index()
)

organism_summary["resistance_rate"] = (
    organism_summary["resistant_results"]
    / organism_summary["total_results"]
)

organism_summary = organism_summary.sort_values(
    "resistance_rate",
    ascending=False,
)


antibiotic_summary = (
    dataframe
    .groupby("antibiotic")
    .agg(
        total_results=(
            "is_resistant",
            "size",
        ),
        resistant_results=(
            "is_resistant",
            "sum",
        ),
    )
    .reset_index()
)

antibiotic_summary["resistance_rate"] = (
    antibiotic_summary["resistant_results"]
    / antibiotic_summary["total_results"]
)

antibiotic_summary = antibiotic_summary.sort_values(
    "resistance_rate",
    ascending=False,
)


overall_rate = (
    dataframe["is_resistant"].mean()
    if len(dataframe) > 0
    else 0
)


one, two, three = st.columns(3)

with one:
    st.metric(
        "Overall resistance",
        f"{overall_rate:.1%}",
    )

with two:
    st.metric(
        "Organisms",
        dataframe["organism"].nunique(),
    )

with three:
    st.metric(
        "Antibiotics",
        dataframe["antibiotic"].nunique(),
    )


st.divider()

left, right = st.columns(2)

with left:
    st.subheader("Resistance by organism")

    chart = px.bar(
        organism_summary,
        x="organism",
        y="resistance_rate",
        color="resistance_rate",
        color_continuous_scale=[
            "#C7FFF0",
            "#18E6A4",
            "#00C896",
            "#063C3A",
        ],
        text_auto=".1%",
    )

    chart.update_yaxes(
        tickformat=".0%"
    )

    chart.update_layout(
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
    )

    st.plotly_chart(
        chart,
        use_container_width=True,
    )

with right:
    st.subheader("Resistance by antibiotic")

    chart = px.bar(
        antibiotic_summary,
        x="resistance_rate",
        y="antibiotic",
        orientation="h",
        color="resistance_rate",
        color_continuous_scale=[
            "#C7FFF0",
            "#18E6A4",
            "#00C896",
            "#063C3A",
        ],
        text_auto=".1%",
    )

    chart.update_xaxes(
        tickformat=".0%"
    )

    chart.update_layout(
        height=400,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
    )

    st.plotly_chart(
        chart,
        use_container_width=True,
    )


if overall_rate >= 0.50:
    st.error(
        "The descriptive resistance rate is high."
    )
elif overall_rate >= 0.30:
    st.warning(
        "The descriptive resistance rate is elevated."
    )
else:
    st.success(
        "The descriptive resistance rate is below "
        "the configured review threshold."
    )


finish_page(
    "Resistance indicators are descriptive surveillance "
    "outputs and are not independent prescribing decisions."
)