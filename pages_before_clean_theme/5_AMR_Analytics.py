import streamlit as st
import pandas as pd

from services.data_quality import (
    load_raw_laboratory_data,
    validate_laboratory_csv,
)


st.set_page_config(
    page_title="AMR Analytics",
    page_icon="📊",
    layout="wide",
)


st.title("📊 AMR Analytics")

st.warning(
    "This analytics page supports surveillance and "
    "professional review. It does not diagnose infection "
    "and does not prescribe antimicrobial treatment."
)


try:
    dataframe = load_raw_laboratory_data()
    validation_result = validate_laboratory_csv()

except Exception as error:
    st.error(
        "Could not load the laboratory dataset."
    )

    st.exception(error)
    st.stop()


dataframe = dataframe.copy()

required_columns = {
    "organism",
    "antibiotic",
    "susceptibility",
}

missing_columns = (
    required_columns - set(dataframe.columns)
)

if missing_columns:
    st.error(
        "The dataset is missing required columns: "
        + ", ".join(sorted(missing_columns))
    )
    st.stop()


dataframe["organism"] = (
    dataframe["organism"]
    .astype(str)
    .str.strip()
)

dataframe["antibiotic"] = (
    dataframe["antibiotic"]
    .astype(str)
    .str.strip()
)

dataframe["susceptibility"] = (
    dataframe["susceptibility"]
    .astype(str)
    .str.upper()
    .str.strip()
)

dataframe["is_resistant"] = (
    dataframe["susceptibility"] == "R"
).astype(int)


st.sidebar.header("Analytics filters")

organism_options = sorted(
    dataframe["organism"]
    .dropna()
    .unique()
    .tolist()
)

antibiotic_options = sorted(
    dataframe["antibiotic"]
    .dropna()
    .unique()
    .tolist()
)

selected_organisms = st.sidebar.multiselect(
    "Organism",
    options=organism_options,
    default=organism_options,
)

selected_antibiotics = st.sidebar.multiselect(
    "Antibiotic",
    options=antibiotic_options,
    default=antibiotic_options,
)

filtered_dataframe = dataframe[
    dataframe["organism"].isin(selected_organisms)
    & dataframe["antibiotic"].isin(selected_antibiotics)
].copy()


if filtered_dataframe.empty:
    st.info(
        "No laboratory records match the selected filters."
    )
    st.stop()


total_results = len(filtered_dataframe)
resistant_results = int(
    filtered_dataframe["is_resistant"].sum()
)
resistance_rate = (
    resistant_results / total_results
)


metric_one, metric_two, metric_three, metric_four = (
    st.columns(4)
)

with metric_one:
    st.metric(
        "Laboratory results",
        total_results,
    )

with metric_two:
    st.metric(
        "Resistant results",
        resistant_results,
    )

with metric_three:
    st.metric(
        "Resistance rate",
        f"{resistance_rate:.1%}",
    )

with metric_four:
    st.metric(
        "Duplicate records",
        validation_result["duplicate_count"],
    )


st.divider()

st.subheader("Resistance by organism")

organism_summary = (
    filtered_dataframe
    .groupby("organism", as_index=False)
    .agg(
        total_results=(
            "susceptibility",
            "count",
        ),
        resistant_results=(
            "is_resistant",
            "sum",
        ),
    )
)

organism_summary["resistance_rate"] = (
    organism_summary["resistant_results"]
    / organism_summary["total_results"]
)

organism_summary = organism_summary.sort_values(
    "resistance_rate",
    ascending=False,
)

organism_display = organism_summary.copy()

organism_display["resistance_rate"] = (
    organism_display["resistance_rate"]
    .map(lambda value: f"{value:.1%}")
)

st.dataframe(
    organism_display,
    use_container_width=True,
    hide_index=True,
)


st.subheader("Resistance by antibiotic")

antibiotic_summary = (
    filtered_dataframe
    .groupby("antibiotic", as_index=False)
    .agg(
        total_results=(
            "susceptibility",
            "count",
        ),
        resistant_results=(
            "is_resistant",
            "sum",
        ),
    )
)

antibiotic_summary["resistance_rate"] = (
    antibiotic_summary["resistant_results"]
    / antibiotic_summary["total_results"]
)

antibiotic_summary = antibiotic_summary.sort_values(
    "resistance_rate",
    ascending=False,
)

antibiotic_display = antibiotic_summary.copy()

antibiotic_display["resistance_rate"] = (
    antibiotic_display["resistance_rate"]
    .map(lambda value: f"{value:.1%}")
)

st.dataframe(
    antibiotic_display,
    use_container_width=True,
    hide_index=True,
)


if "icu_unit" in filtered_dataframe.columns:
    st.subheader("Resistance by ICU unit")

    unit_summary = (
        filtered_dataframe
        .groupby("icu_unit", as_index=False)
        .agg(
            total_results=(
                "susceptibility",
                "count",
            ),
            resistant_results=(
                "is_resistant",
                "sum",
            ),
        )
    )

    unit_summary["resistance_rate"] = (
        unit_summary["resistant_results"]
        / unit_summary["total_results"]
    )

    unit_summary = unit_summary.sort_values(
        "resistance_rate",
        ascending=False,
    )

    unit_display = unit_summary.copy()

    unit_display["resistance_rate"] = (
        unit_display["resistance_rate"]
        .map(lambda value: f"{value:.1%}")
    )

    st.dataframe(
        unit_display,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.info(
        "No ICU-unit column is available in the current dataset."
    )


st.subheader("Interpretation guidance")

if resistance_rate >= 0.30:
    st.error(
        f"The filtered dataset has a resistance rate of "
        f"{resistance_rate:.1%}. Review the underlying "
        "laboratory records and local surveillance context."
    )
elif resistance_rate > 0:
    st.warning(
        f"The filtered dataset has a resistance rate of "
        f"{resistance_rate:.1%}. Continue professional review."
    )
else:
    st.success(
        "No resistant results were found for the selected filters."
    )


st.info(
    "Rates are descriptive summaries of the available local "
    "dataset. They should not be interpreted as treatment "
    "recommendations or as a substitute for clinical review."
)