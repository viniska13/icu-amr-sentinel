import streamlit as st

from services.dashboard_analytics import load_dashboard_data
from services.page_setup import (
    finish_page,
    setup_page,
)


setup_page(
    "Patient Case",
    "Review laboratory context and patient-level surveillance inputs.",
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


st.subheader("Case search")

search_term = st.text_input(
    "Search records",
    placeholder=(
        "Search by patient, organism, antibiotic, "
        "or ICU unit"
    ),
)

filtered = dataframe.copy()

if search_term.strip():
    search_term = search_term.strip().lower()

    searchable_columns = [
        column
        for column in [
            "patient_id",
            "record_id",
            "organism",
            "antibiotic",
            "icu_unit",
            "susceptibility",
        ]
        if column in filtered.columns
    ]

    mask = False

    for column in searchable_columns:
        mask = mask | (
            filtered[column]
            .astype(str)
            .str.lower()
            .str.contains(
                search_term,
                na=False,
            )
        )

    filtered = filtered[mask]


st.subheader("Available records")

st.write(
    f"Showing {len(filtered)} of {len(dataframe)} records."
)

st.dataframe(
    filtered,
    use_container_width=True,
    hide_index=True,
)


st.subheader("Selected record")

if filtered.empty:
    st.info(
        "No record matches the current search."
    )
else:
    selected_position = st.selectbox(
        "Choose a record",
        range(len(filtered)),
        format_func=lambda position: (
            f"Record {position + 1}"
        ),
    )

    selected_record = filtered.iloc[
        selected_position
    ]

    left, right = st.columns(2)

    with left:
        st.metric(
            "Organism",
            str(
                selected_record.get(
                    "organism",
                    "Unavailable",
                )
            ),
        )

        st.metric(
            "Antibiotic",
            str(
                selected_record.get(
                    "antibiotic",
                    "Unavailable",
                )
            ),
        )

    with right:
        st.metric(
            "Susceptibility",
            str(
                selected_record.get(
                    "susceptibility",
                    "Unavailable",
                )
            ),
        )

        st.metric(
            "ICU unit",
            str(
                selected_record.get(
                    "icu_unit",
                    "Unavailable",
                )
            ),
        )

    st.dataframe(
        selected_record.to_frame(
            name="Value"
        ),
        use_container_width=True,
    )


finish_page(
    "This page displays surveillance records for review. "
    "It does not identify infection or recommend treatment."
)