import streamlit as st

from services.dashboard_analytics import load_dashboard_data
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "Data Quality",
    "Validate completeness, duplicates, formats, and surveillance fields.",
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


total_rows = len(dataframe)

duplicate_rows = int(
    dataframe.duplicated().sum()
)

missing_cells = int(
    dataframe.isna().sum().sum()
)

required_columns = [
    "organism",
    "antibiotic",
    "susceptibility",
]

missing_columns = [
    column
    for column in required_columns
    if column not in dataframe.columns
]

invalid_values = 0

if "susceptibility" in dataframe.columns:
    invalid_values = int(
        (
            ~dataframe["susceptibility"]
            .astype(str)
            .str.upper()
            .isin(["S", "I", "R"])
        ).sum()
    )


one, two, three, four = st.columns(4)

with one:
    st.metric(
        "Rows",
        total_rows,
    )

with two:
    st.metric(
        "Duplicates",
        duplicate_rows,
    )

with three:
    st.metric(
        "Missing cells",
        missing_cells,
    )

with four:
    st.metric(
        "Invalid susceptibility",
        invalid_values,
    )


st.divider()

if missing_columns:
    st.error(
        "Missing required columns: "
        + ", ".join(missing_columns)
    )
else:
    st.success(
        "All required columns are available."
    )

if duplicate_rows:
    st.warning(
        f"{duplicate_rows} duplicate row(s) detected."
    )
else:
    st.success(
        "No exact duplicate rows detected."
    )

if invalid_values:
    st.error(
        f"{invalid_values} invalid susceptibility value(s) found."
    )
else:
    st.success(
        "Susceptibility values use S, I, or R."
    )


st.subheader("Missing values by column")

missing_summary = (
    dataframe.isna()
    .sum()
    .reset_index()
)

missing_summary.columns = [
    "column",
    "missing_values",
]

st.dataframe(
    missing_summary,
    use_container_width=True,
    hide_index=True,
)


st.subheader("Dataset preview")

st.dataframe(
    dataframe.head(25),
    use_container_width=True,
    hide_index=True,
)


st.download_button(
    "Download dataset",
    data=dataframe.to_csv(
        index=False
    ).encode("utf-8"),
    file_name="icu_amr_dataset.csv",
    mime="text/csv",
)


finish_page()