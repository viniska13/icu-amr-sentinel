import streamlit as st
import pandas as pd

from services.data_quality import (
    validate_laboratory_csv,
    load_raw_laboratory_data,
)


st.set_page_config(
    page_title="Alerts",
    page_icon="🚨",
    layout="wide",
)


st.title("🚨 Surveillance Alerts")

st.warning(
    "Alerts support surveillance review only. "
    "They do not replace microbiology confirmation, "
    "clinical assessment, or antimicrobial stewardship review."
)


try:
    validation_result = validate_laboratory_csv()
    dataframe = load_raw_laboratory_data()

except Exception as error:
    st.error(
        "Could not load the laboratory dataset."
    )

    st.exception(error)
    st.stop()


dataframe = dataframe.copy()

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
)


resistant_records = dataframe[
    dataframe["is_resistant"]
].copy()


pair_summary = (
    dataframe
    .groupby(
        [
            "organism",
            "antibiotic",
        ],
        dropna=False,
    )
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
    .reset_index()
)

pair_summary["resistance_rate"] = (
    pair_summary["resistant_results"]
    / pair_summary["total_results"]
)

high_rate_pairs = pair_summary[
    (
        pair_summary["resistance_rate"] >= 0.50
    )
    & (
        pair_summary["total_results"] >= 1
    )
].copy()

duplicate_count = validation_result[
    "duplicate_count"
]

overall_resistance_rate = validation_result[
    "resistance_rate"
]


st.subheader("Alert summary")

alert_one, alert_two, alert_three, alert_four = (
    st.columns(4)
)

with alert_one:
    st.metric(
        "Total alerts",
        (
            len(resistant_records)
            + len(high_rate_pairs)
            + (1 if duplicate_count > 0 else 0)
        ),
    )

with alert_two:
    st.metric(
        "Resistant results",
        len(resistant_records),
    )

with alert_three:
    st.metric(
        "High-rate pairs",
        len(high_rate_pairs),
    )

with alert_four:
    st.metric(
        "Duplicate alerts",
        1 if duplicate_count > 0 else 0,
    )


st.divider()

if overall_resistance_rate >= 0.30:
    st.error(
        f"High overall resistance alert: "
        f"{overall_resistance_rate:.1%} of laboratory results "
        "are marked resistant."
    )
else:
    st.success(
        f"Overall resistance rate is "
        f"{overall_resistance_rate:.1%}."
    )


if duplicate_count > 0:
    st.warning(
        f"Data-quality alert: {duplicate_count} duplicate "
        "laboratory record(s) were detected."
    )


if len(high_rate_pairs) > 0:
    st.warning(
        "One or more organism-antibiotic pairs have "
        "a resistance rate of at least 50%."
    )


st.subheader("Resistant laboratory results")

if resistant_records.empty:
    st.success(
        "No resistant laboratory results were found."
    )
else:
    display_columns = [
        column
        for column in [
            "organism",
            "antibiotic",
            "susceptibility",
        ]
        if column in resistant_records.columns
    ]

    st.dataframe(
        resistant_records[display_columns],
        use_container_width=True,
        hide_index=True,
    )


st.subheader("High-rate organism-antibiotic pairs")

if high_rate_pairs.empty:
    st.info(
        "No organism-antibiotic pairs met the alert threshold."
    )
else:
    high_rate_display = high_rate_pairs.copy()

    high_rate_display["resistance_rate"] = (
        high_rate_display["resistance_rate"]
        .map(lambda value: f"{value:.1%}")
    )

    st.dataframe(
        high_rate_display,
        use_container_width=True,
        hide_index=True,
    )


st.subheader("Recommended review")

st.write(
    "1. Confirm the laboratory result and organism identification."
)

st.write(
    "2. Review the patient context and clinical status."
)

st.write(
    "3. Review local antimicrobial susceptibility guidance."
)

st.write(
    "4. Escalate unusual or high-risk patterns to "
    "microbiology and antimicrobial stewardship personnel."
)

st.info(
    "This page provides surveillance alerts from the local "
    "laboratory dataset. It does not recommend or prescribe "
    "an antibiotic."
)