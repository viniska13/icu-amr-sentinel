import streamlit as st

from services.data_quality import (
    validate_laboratory_csv,
)


st.set_page_config(
    page_title="Data Quality",
    page_icon="✅",
    layout="wide",
)


st.title("✅ Data Quality")

st.caption(
    "Validation status for the current ICU laboratory dataset."
)


try:
    result = validate_laboratory_csv()

    st.success(
        "Laboratory dataset passed validation."
    )

    st.divider()

    status_column, row_column, rate_column = (
        st.columns(3)
    )

    with status_column:
        st.metric(
            "Dataset status",
            "Valid" if result["valid"] else "Invalid",
        )

    with row_column:
        st.metric(
            "Laboratory rows",
            result["row_count"],
        )

    with rate_column:
        st.metric(
            "Resistance rate",
            f"{result['resistance_rate']:.1%}",
        )

    st.subheader("Laboratory data summary")

    metric_one, metric_two, metric_three, metric_four = (
        st.columns(4)
    )

    with metric_one:
        st.metric(
            "Resistant",
            result["resistant_count"],
        )

    with metric_two:
        st.metric(
            "Susceptible",
            result["susceptible_count"],
        )

    with metric_three:
        st.metric(
            "Intermediate",
            result["intermediate_count"],
        )

    with metric_four:
        st.metric(
            "Duplicates",
            result["duplicate_count"],
        )

    st.subheader("Dataset dimensions")

    dimension_one, dimension_two = st.columns(2)

    with dimension_one:
        st.metric(
            "Unique organisms",
            result["organism_count"],
        )

    with dimension_two:
        st.metric(
            "Unique antibiotics",
            result["antibiotic_count"],
        )

    if result["duplicate_count"] > 0:
        st.warning(
            f"{result['duplicate_count']} duplicate "
            "laboratory record(s) were detected. "
            "Review duplicates before using the dataset "
            "for formal reporting."
        )
    else:
        st.info(
            "No duplicate laboratory records were detected."
        )

    st.info(
        "This page reports data-quality checks only. "
        "It does not replace laboratory verification or "
        "professional clinical review."
    )

except Exception as error:
    st.error(
        "Laboratory dataset failed validation."
    )

    st.exception(error)

    st.warning(
        "Correct the laboratory data before using "
        "surveillance or resistance-risk results."
    )