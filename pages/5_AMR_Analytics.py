import plotly.express as px
import streamlit as st

from services.dashboard_analytics import load_dashboard_data
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "AMR Analytics",
    "Explore descriptive antimicrobial-resistance patterns.",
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


organisms = sorted(
    dataframe["organism"]
    .dropna()
    .astype(str)
    .unique()
)

antibiotics = sorted(
    dataframe["antibiotic"]
    .dropna()
    .astype(str)
    .unique()
)


one, two = st.columns(2)

with one:
    selected_organisms = st.multiselect(
        "Select organisms",
        organisms,
        default=organisms,
    )

with two:
    selected_antibiotics = st.multiselect(
        "Select antibiotics",
        antibiotics,
        default=antibiotics,
    )


filtered = dataframe[
    dataframe["organism"].isin(
        selected_organisms
    )
    & dataframe["antibiotic"].isin(
        selected_antibiotics
    )
].copy()


if filtered.empty:
    st.warning(
        "No records match the selected filters."
    )
    finish_page()
    st.stop()


organism_summary = (
    filtered
    .groupby("organism")
    .agg(
        results=(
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
    / organism_summary["results"]
)


antibiotic_summary = (
    filtered
    .groupby("antibiotic")
    .agg(
        results=(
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
    / antibiotic_summary["results"]
)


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
        height=420,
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
        height=420,
        plot_bgcolor="white",
        paper_bgcolor="white",
        coloraxis_showscale=False,
    )

    st.plotly_chart(
        chart,
        use_container_width=True,
    )


st.subheader("Analytics table")

st.dataframe(
    organism_summary,
    use_container_width=True,
    hide_index=True,
)


finish_page()