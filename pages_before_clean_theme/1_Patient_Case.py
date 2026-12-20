import uuid
from datetime import date

import streamlit as st

from database import (
    create_tables,
    load_patient_cases,
    load_prescriptions,
    save_patient_case,
    save_prescription,
)


st.set_page_config(
    page_title="Patient Case",
    page_icon="🧑‍⚕️",
    layout="wide",
)


create_tables()


def create_case_id():
    today = date.today().strftime("%Y%m%d")
    short_id = uuid.uuid4().hex[:6].upper()
    return f"AMR-{today}-{short_id}"


st.title("🧑‍⚕️ Patient Case Workflow")

st.markdown(
    """
    Enter a patient/session case for antimicrobial-resistance
    risk analysis and stewardship review.
    """
)

st.warning(
    "Prototype decision-support tool only. "
    "It does not replace a qualified clinician, local policy, "
    "microbiology review, or antimicrobial stewardship team."
)


with st.form("patient_case_form"):
    st.subheader("Case information")

    first_column, second_column = st.columns(2)

    with first_column:
        case_id = st.text_input(
            "Case ID",
            value=create_case_id(),
            help="Unique identifier for this case.",
        )

        patient_session_id = st.text_input(
            "Patient or session ID",
            placeholder="SESSION-001",
        )

        ward = st.text_input(
            "Ward / ICU unit",
            placeholder="ICU-A",
        )

        specimen_type = st.selectbox(
            "Specimen type",
            [
                "Blood",
                "Urine",
                "Sputum",
                "Endotracheal aspirate",
                "Wound swab",
                "CSF",
                "Other",
            ],
        )

    with second_column:
        organism = st.text_input(
            "Organism, if known",
            placeholder="E. coli",
        )

        recent_antibiotic_exposure = st.text_input(
            "Recent antibiotic exposure",
            placeholder="Ceftriaxone within last 30 days",
        )

        previous_resistant_isolate = st.checkbox(
            "Previous resistant isolate reported",
        )

        current_antibiotic = st.text_input(
            "Current prescribed antibiotic",
            placeholder="Ceftriaxone",
        )

        prescription_date = st.date_input(
            "Prescription date",
            value=date.today(),
        )

        duration_days = st.number_input(
            "Duration in days",
            min_value=0,
            max_value=365,
            value=0,
            step=1,
        )

    submitted = st.form_submit_button(
        "Save patient case",
        type="primary",
        use_container_width=True,
    )


if submitted:
    errors = []

    case_id = case_id.strip()
    patient_session_id = patient_session_id.strip()
    ward = ward.strip()
    organism = organism.strip()
    recent_antibiotic_exposure = (
        recent_antibiotic_exposure.strip()
    )
    current_antibiotic = current_antibiotic.strip()

    if not case_id:
        errors.append("Case ID is required.")

    if not patient_session_id:
        errors.append("Patient or session ID is required.")

    if not ward:
        errors.append("Ward / ICU unit is required.")

    if not specimen_type:
        errors.append("Specimen type is required.")

    if errors:
        for error in errors:
            st.error(error)
    else:
        try:
            save_patient_case(
                case_id=case_id,
                patient_session_id=patient_session_id,
                specimen_type=specimen_type,
                ward=ward,
                organism=organism or None,
                recent_antibiotic_exposure=(
                    recent_antibiotic_exposure or None
                ),
                previous_resistant_isolate=(
                    previous_resistant_isolate
                ),
            )

            prescription_saved = False

            if current_antibiotic:
                save_prescription(
                    case_id=case_id,
                    antibiotic=current_antibiotic,
                    prescription_date=(
                        prescription_date.strftime("%Y-%m-%d")
                    ),
                    duration_days=(
                        duration_days
                        if duration_days > 0
                        else None
                    ),
                    status="Active",
                )

                prescription_saved = True

            st.success(
                f"Patient case {case_id} saved successfully."
            )

            if prescription_saved:
                st.info(
                    f"Prescription for {current_antibiotic} "
                    "was also saved."
                )

        except Exception as error:
            error_message = str(error)

            if "UNIQUE constraint failed" in error_message:
                st.error(
                    "This Case ID already exists. "
                    "Please enter a different Case ID."
                )
            else:
                st.error(
                    "The case could not be saved. "
                    f"Details: {error_message}"
                )


st.divider()


st.subheader("Saved patient cases")

patient_cases = load_patient_cases()

if patient_cases.empty:
    st.info("No patient cases have been saved yet.")
else:
    st.dataframe(
        patient_cases,
        use_container_width=True,
        hide_index=True,
    )


st.subheader("Saved prescriptions")

prescriptions = load_prescriptions()

if prescriptions.empty:
    st.info("No prescriptions have been saved yet.")
else:
    st.dataframe(
        prescriptions,
        use_container_width=True,
        hide_index=True,
    )