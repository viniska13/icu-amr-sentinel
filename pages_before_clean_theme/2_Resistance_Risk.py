import streamlit as st

from models.resistance_risk import (
    load_training_data,
    estimate_resistance_risk,
)


st.set_page_config(
    page_title="Resistance Risk",
    page_icon="🧠",
    layout="wide",
)


st.title("🧠 Resistance-Risk Estimator")

st.warning(
    "Prototype surveillance estimator only. "
    "It is not clinically validated and must not replace "
    "microbiology results or clinician judgement."
)


try:
    dataframe = load_training_data()
except Exception as error:
    st.error(f"Could not load laboratory data: {error}")
    st.stop()


required_columns = {
    "organism",
    "antibiotic",
    "susceptibility",
}

missing_columns = required_columns - set(
    dataframe.columns
)

if missing_columns:
    st.error(
        "The laboratory CSV is missing these columns: "
        + ", ".join(sorted(missing_columns))
    )
    st.stop()


organisms = sorted(
    dataframe["organism"]
    .dropna()
    .astype(str)
    .str.strip()
    .unique()
    .tolist()
)

antibiotics = sorted(
    dataframe["antibiotic"]
    .dropna()
    .astype(str)
    .str.strip()
    .unique()
    .tolist()
)


if not organisms:
    st.error("No organisms were found in the laboratory dataset.")
    st.stop()

if not antibiotics:
    st.error("No antibiotics were found in the laboratory dataset.")
    st.stop()


st.subheader("Patient and laboratory inputs")

with st.form("risk_form"):
    organism = st.selectbox(
        "Organism",
        options=organisms,
    )

    antibiotic = st.selectbox(
        "Antibiotic",
        options=antibiotics,
    )

    recent_exposure = st.checkbox(
        "Recent antibiotic exposure",
        help=(
            "Select this when the patient recently received "
            "antibiotic treatment."
        ),
    )

    previous_resistant_isolate = st.checkbox(
        "Previous resistant isolate",
        help=(
            "Select this when the patient previously had "
            "a resistant laboratory isolate."
        ),
    )

    submitted = st.form_submit_button(
        "Estimate resistance risk",
        type="primary",
        use_container_width=True,
    )


if submitted:
    try:
        result = estimate_resistance_risk(
            organism=organism,
            antibiotic=antibiotic,
            recent_antibiotic_exposure=recent_exposure,
            previous_resistant_isolate=(
                previous_resistant_isolate
            ),
        )
    except Exception as error:
        st.error(f"Could not calculate risk: {error}")
        st.stop()

    st.divider()

    risk_column, level_column, confidence_column = (
        st.columns(3)
    )

    with risk_column:
        st.metric(
            "Prototype risk",
            f"{result['risk_percent']:.1f}%",
        )

    with level_column:
        st.metric(
            "Risk level",
            result["risk_level"],
        )

    with confidence_column:
        st.metric(
            "Confidence",
            result["confidence"],
        )

    st.subheader("Risk interpretation")

    if result["risk_level"] == "High":
        st.error(
            "High prototype risk. Review the underlying "
            "microbiology and patient context carefully."
        )
    elif result["risk_level"] == "Medium":
        st.warning(
            "Medium prototype risk. Additional professional "
            "review and microbiology evidence are important."
        )
    else:
        st.success(
            "Low prototype risk. This result still requires "
            "professional review."
        )

    st.subheader("Evidence")

    pair_column, organism_column, antibiotic_column = (
        st.columns(3)
    )

    with pair_column:
        pair_rate = result["pair_rate"]

        if pair_rate is None:
            st.metric(
                "Organism-antibiotic rate",
                "No data",
            )
        else:
            st.metric(
                "Organism-antibiotic rate",
                f"{pair_rate:.0%}",
            )

    with organism_column:
        organism_rate = result["organism_rate"]

        if organism_rate is None:
            st.metric(
                "Organism resistance rate",
                "No data",
            )
        else:
            st.metric(
                "Organism resistance rate",
                f"{organism_rate:.0%}",
            )

    with antibiotic_column:
        antibiotic_rate = result["antibiotic_rate"]

        if antibiotic_rate is None:
            st.metric(
                "Antibiotic resistance rate",
                "No data",
            )
        else:
            st.metric(
                "Antibiotic resistance rate",
                f"{antibiotic_rate:.0%}",
            )

    st.subheader("Why this estimate was produced")

    for reason in result["reasons"]:
        st.write(f"- {reason}")

    st.info(
        f"The local dataset contains "
        f"{result['sample_count']} laboratory records. "
        "This small-data prototype is for surveillance "
        "demonstration only and is not a clinical prescription."
    )

else:
    st.info(
        "Choose an organism and antibiotic, then click "
        "Estimate resistance risk."
    )