import streamlit as st

st.set_page_config(
    page_title="ICU-AMR Sentinel",
    page_icon="🏥",
    layout="wide"
)

st.title("ICU-AMR Sentinel")
st.subheader("Explainable AMR Surveillance for Intensive Care Units")

st.info(
    "This academic prototype analyses synthetic ICU laboratory data "
    "to identify antimicrobial-resistance trends and possible clusters."
)

st.warning(
    "Decision-support prototype only. It does not diagnose patients "
    "or prescribe antibiotics."
)

st.success("Application setup is successful.")