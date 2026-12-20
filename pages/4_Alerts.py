import streamlit as st

from services.dashboard_analytics import load_dashboard_data
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "Alerts",
    "Review resistance and data-quality signals requiring attention.",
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


overall_rate = (
    dataframe["is_resistant"].mean()
    if len(dataframe) > 0
    else 0
)

duplicate_count = int(
    dataframe.duplicated().sum()
)

alert_count = 0


st.subheader("Current alerts")

if duplicate_count > 0:
    alert_count += 1
    st.error(
        f"{duplicate_count} duplicate record(s) detected."
    )

if overall_rate >= 0.50:
    alert_count += 1
    st.error(
        f"High descriptive resistance rate: "
        f"{overall_rate:.1%}."
    )
elif overall_rate >= 0.30:
    alert_count += 1
    st.warning(
        f"Elevated descriptive resistance rate: "
        f"{overall_rate:.1%}."
    )

if alert_count == 0:
    st.success(
        "No configured high-priority alerts detected."
    )


st.divider()

one, two, three = st.columns(3)

with one:
    st.metric(
        "Active alerts",
        alert_count,
    )

with two:
    st.metric(
        "Records reviewed",
        len(dataframe),
    )

with three:
    st.metric(
        "Resistance rate",
        f"{overall_rate:.1%}",
    )


st.subheader("Resistance overview")

organism_summary = (
    dataframe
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

st.dataframe(
    organism_summary.sort_values(
        "resistance_rate",
        ascending=False,
    ),
    use_container_width=True,
    hide_index=True,
)


finish_page(
    "Alerts are rule-based surveillance signals. They do "
    "not confirm outbreaks, diagnoses, or treatment needs."
)