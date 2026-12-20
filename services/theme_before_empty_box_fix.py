import streamlit as st


def apply_theme(page_title):
    st.set_page_config(
        page_title=page_title,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    css = """
<style>
html,
body,
[data-testid="stAppViewContainer"] {
    font-family: "Segoe UI", Arial, sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at top right,
            rgba(0, 200, 150, 0.14),
            transparent 35%
        ),
        #EAF8F4;
}

[data-testid="stHeader"] {
    background-color: transparent;
}

[data-testid="stSidebar"] {
    background:
        linear-gradient(
            180deg,
            #052B2A 0%,
            #063C3A 56%,
            #087D6D 100%
        );
    border-right: 1px solid #18E6A4;
}

[data-testid="stSidebar"] * {
    color: #F2FFFB !important;
}

[data-testid="stSidebar"] hr {
    border-color: rgba(255, 255, 255, 0.22);
}

h1,
h2,
h3 {
    color: #063C3A;
    font-weight: 800;
    letter-spacing: -0.02em;
}

[data-testid="stMetric"] {
    background-color: #FFFFFF;
    border: 1px solid #BFEDE1;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 6px 18px rgba(5, 43, 42, 0.07);
}

[data-testid="stMetricLabel"] {
    color: #617A77;
}

[data-testid="stMetricValue"] {
    color: #063C3A;
}

[data-testid="stDataFrame"] {
    border: 1px solid #BFEDE1;
    border-radius: 12px;
    overflow: hidden;
    background-color: #FFFFFF;
}

.stButton > button,
.stDownloadButton > button {
    background:
        linear-gradient(
            90deg,
            #00C896,
            #18E6A4
        );
    color: #052B2A;
    border: 1px solid #00C896;
    border-radius: 10px;
    font-weight: 700;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #18E6A4;
    color: #052B2A;
    border-color: #063C3A;
}

[data-testid="stAlert"] {
    border-radius: 14px;
}

[data-baseweb="select"] > div,
[data-baseweb="input"] > div,
textarea {
    border-radius: 11px;
}
</style>
"""

    st.markdown(
        css,
        unsafe_allow_html=True,
    )


def render_header(title, subtitle):
    """
    Display the page heading directly.
    No empty HTML wrapper is created above the title.
    """
    st.title(title)
    st.caption(subtitle)
    st.caption("Professional review")
    st.divider()


def render_cover():
    """
    Compatibility function for existing imports.
    The Dashboard in app.py uses its own banner.
    """
    st.title("ICU-AMR Sentinel")

    st.caption(
        "Antimicrobial-resistance surveillance"
    )

    st.write(
        "Review laboratory resistance patterns, explore "
        "surveillance data, assess data quality, and prepare "
        "reports for professional review."
    )


def render_feature_card(title, description):
    """
    Display feature text without an empty HTML wrapper.
    """
    st.subheader(title)
    st.caption(description)


def render_kpi_card(label, value, note):
    """
    Use a native metric instead of a separate HTML wrapper.
    """
    st.metric(
        label=label,
        value=value,
    )

    if note:
        st.caption(note)


def render_disclaimer(text=None):
    if text is None:
        text = (
            "This application provides descriptive antimicrobial "
            "resistance surveillance support only. It does not "
            "diagnose infection, prescribe treatment, or replace "
            "microbiology, clinical judgement, or antimicrobial "
            "stewardship review."
        )

    st.warning(text)


def render_footer():
    st.caption(
        "ICU-AMR Sentinel | Prototype surveillance application | "
        "Professional review required"
    )