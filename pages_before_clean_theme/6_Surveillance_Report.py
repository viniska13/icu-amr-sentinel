from datetime import datetime

import pandas as pd
import streamlit as st

from services.data_quality import (
    load_raw_laboratory_data,
    validate_laboratory_csv,
)


st.set_page_config(
    page_title="Surveillance Report",
    page_icon="📄",
    layout="wide",
)


st.title("📄 Surveillance Report")

st.warning(
    "This report is for AMR surveillance and professional "
    "review only. It is not a diagnosis, prescription, or "
    "replacement for microbiology and clinical judgement."
)


try:
    dataframe = load_raw_laboratory_data()
    validation_result = validate_laboratory_csv()

except Exception as error:
    st.error(
        "Could not generate the surveillance report."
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
).astype(int)


total_results = len(dataframe)
resistant_results = int(
    dataframe["is_resistant"].sum()
)
resistance_rate = (
    resistant_results / total_results
    if total_results > 0
    else 0.0
)
duplicate_count = validation_result[
    "duplicate_count"
]


organism_summary = (
    dataframe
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


antibiotic_summary = (
    dataframe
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


pair_summary = (
    dataframe
    .groupby(
        [
            "organism",
            "antibiotic",
        ],
        as_index=False,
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
)

pair_summary["resistance_rate"] = (
    pair_summary["resistant_results"]
    / pair_summary["total_results"]
)

high_rate_pairs = pair_summary[
    pair_summary["resistance_rate"] >= 0.50
].copy()


report_time = datetime.now().strftime(
    "%Y-%m-%d %H:%M:%S"
)

report_lines = [
    "ICU-AMR Sentinel Surveillance Report",
    f"Generated: {report_time}",
    "",
    "SAFETY NOTICE",
    "This report supports AMR surveillance and "
    "professional review only.",
    "It does not diagnose infection or prescribe "
    "antimicrobial treatment.",
    "",
    "DATASET SUMMARY",
    f"Dataset valid: {validation_result['valid']}",
    f"Laboratory rows: {total_results}",
    f"Resistant results: {resistant_results}",
    f"Resistance rate: {resistance_rate:.1%}",
    f"Duplicate records: {duplicate_count}",
    "",
    "ORGANISM SUMMARY",
]

for _, row in organism_summary.iterrows():
    report_lines.append(
        f"{row['organism']} | "
        f"results={int(row['total_results'])} | "
        f"resistant={int(row['resistant_results'])} | "
        f"rate={row['resistance_rate']:.1%}"
    )

report_lines.extend(
    [
        "",
        "ANTIBIOTIC SUMMARY",
    ]
)

for _, row in antibiotic_summary.iterrows():
    report_lines.append(
        f"{row['antibiotic']} | "
        f"results={int(row['total_results'])} | "
        f"resistant={int(row['resistant_results'])} | "
        f"rate={row['resistance_rate']:.1%}"
    )

report_lines.extend(
    [
        "",
        "HIGH-RATE ORGANISM-ANTIBIOTIC PAIRS",
    ]
)

if high_rate_pairs.empty:
    report_lines.append(
        "No pairs met the 50% alert threshold."
    )
else:
    for _, row in high_rate_pairs.iterrows():
        report_lines.append(
            f"{row['organism']} + "
            f"{row['antibiotic']} | "
            f"results={int(row['total_results'])} | "
            f"resistant={int(row['resistant_results'])} | "
            f"rate={row['resistance_rate']:.1%}"
        )

report_text = "\n".join(report_lines)


st.subheader("Report summary")

summary_one, summary_two, summary_three, summary_four = (
    st.columns(4)
)

with summary_one:
    st.metric(
        "Dataset status",
        "Valid" if validation_result["valid"] else "Invalid",
    )

with summary_two:
    st.metric(
        "Laboratory results",
        total_results,
    )

with summary_three:
    st.metric(
        "Resistant results",
        resistant_results,
    )

with summary_four:
    st.metric(
        "Resistance rate",
        f"{resistance_rate:.1%}",
    )


st.subheader("Quality indicators")

quality_one, quality_two, quality_three = st.columns(3)

with quality_one:
    st.metric(
        "Duplicate records",
        duplicate_count,
    )

with quality_two:
    st.metric(
        "Organisms",
        validation_result["organism_count"],
    )

with quality_three:
    st.metric(
        "Antibiotics",
        validation_result["antibiotic_count"],
    )


st.subheader("Organism summary")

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


st.subheader("Antibiotic summary")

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


st.subheader("Report download")

st.download_button(
    label="Download surveillance report",
    data=report_text,
    file_name="icu_amr_surveillance_report.txt",
    mime="text/plain",
    use_container_width=True,
)


st.download_button(
    label="Download organism summary CSV",
    data=organism_summary.to_csv(index=False),
    file_name="icu_amr_organism_summary.csv",
    mime="text/csv",
    use_container_width=True,
)


st.download_button(
    label="Download antibiotic summary CSV",
    data=antibiotic_summary.to_csv(index=False),
    file_name="icu_amr_antibiotic_summary.csv",
    mime="text/csv",
    use_container_width=True,
)


st.info(
    "Review the generated report with the microbiology, "
    "infection-prevention, and antimicrobial-stewardship "
    "teams before using it for formal decisions."
)