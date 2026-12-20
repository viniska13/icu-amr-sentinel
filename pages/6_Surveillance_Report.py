from datetime import datetime

import streamlit as st

from services.dashboard_analytics import load_dashboard_data
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "Surveillance Report",
    "Generate a descriptive antimicrobial-resistance report.",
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


antibiotic_summary = (
    dataframe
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


report_title = st.text_input(
    "Report title",
    value=(
        "ICU Antimicrobial Resistance "
        "Surveillance Report"
    ),
)

prepared_by = st.text_input(
    "Prepared by",
    value="ICU-AMR Sentinel",
)


report_lines = [
    report_title,
    "=" * len(report_title),
    "",
    f"Prepared by: {prepared_by}",
    f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
    "",
    "Dataset overview",
    "----------------",
    f"Total records: {len(dataframe)}",
    f"Organisms: {dataframe['organism'].nunique()}",
    f"Antibiotics: {dataframe['antibiotic'].nunique()}",
    f"Resistance rate: {overall_rate:.1%}",
    "",
    "Resistance by organism",
    "---------------------",
]


for _, row in organism_summary.iterrows():
    report_lines.append(
        f"{row['organism']}: "
        f"{row['resistance_rate']:.1%}"
    )


report_lines.extend(
    [
        "",
        "Resistance by antibiotic",
        "-----------------------",
    ]
)


for _, row in antibiotic_summary.iterrows():
    report_lines.append(
        f"{row['antibiotic']}: "
        f"{row['resistance_rate']:.1%}"
    )


report_lines.extend(
    [
        "",
        "Interpretation notice",
        "--------------------",
        "This is a descriptive surveillance report. "
        "It is not a diagnosis, treatment recommendation, "
        "or replacement for professional clinical and "
        "microbiology review.",
    ]
)


report_text = "\n".join(
    report_lines
)


st.subheader("Report preview")

st.text_area(
    "Generated report",
    value=report_text,
    height=500,
)


st.download_button(
    "Download report",
    data=report_text.encode("utf-8"),
    file_name="icu_amr_surveillance_report.txt",
    mime="text/plain",
)


st.subheader("Organism summary")

st.dataframe(
    organism_summary,
    use_container_width=True,
    hide_index=True,
)


st.subheader("Antibiotic summary")

st.dataframe(
    antibiotic_summary,
    use_container_width=True,
    hide_index=True,
)


finish_page()