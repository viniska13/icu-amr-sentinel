from pathlib import Path

import streamlit as st


PROJECT_FOLDER = Path(__file__).resolve().parent
PAGES_FOLDER = PROJECT_FOLDER / "pages"


st.set_page_config(
    page_title="ICU-AMR Sentinel",
    layout="wide",
    initial_sidebar_state="expanded",
)


st.markdown(
    """
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap'
    );

    html,
    body,
    [class*="css"] {
        font-family: "Manrope", "Segoe UI", sans-serif;
    }

    .stApp {
        background:
            radial-gradient(
                circle at top right,
                rgba(0, 200, 150, 0.14),
                transparent 30%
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
        border-right: 1px solid rgba(24, 230, 164, 0.45);
    }

    [data-testid="stSidebar"] * {
        color: #F2FFFB !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.22);
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 12px;
        padding: 0.5rem 0.7rem;
        font-weight: 700;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: rgba(24, 230, 164, 0.25);
    }

    h1,
    h2,
    h3 {
        color: #063C3A !important;
        font-weight: 800 !important;
        letter-spacing: -0.02em;
    }

    p,
    label,
    .stMarkdown {
        color: #102C2A;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #BFEDE1;
        border-radius: 18px;
        padding: 1rem;
        box-shadow: 0 7px 20px rgba(5, 43, 42, 0.08);
    }

    [data-testid="stMetricLabel"] {
        color: #617A77 !important;
        font-weight: 700;
    }

    [data-testid="stMetricValue"] {
        color: #063C3A !important;
        font-weight: 800;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid #BFEDE1;
        border-radius: 14px;
        overflow: hidden;
        background-color: #FFFFFF;
    }

    .stButton > button,
    .stDownloadButton > button {
        background: linear-gradient(
            90deg,
            #00C896,
            #18E6A4
        );
        color: #052B2A;
        border: 0;
        border-radius: 12px;
        font-weight: 800;
        box-shadow: 0 5px 14px rgba(0, 200, 150, 0.25);
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #18E6A4;
        color: #052B2A;
        border: 0;
    }

    [data-testid="stAlert"] {
        border-radius: 14px;
        border-left-width: 5px;
    }

    .cover-kicker {
        color: #18E6A4;
        font-size: 0.82rem;
        font-weight: 800;
        letter-spacing: 0.16rem;
        text-align: center;
        text-transform: uppercase;
    }

    .cover-title {
        color: #FFFFFF;
        font-size: 3.2rem;
        line-height: 1.08;
        font-weight: 850;
        letter-spacing: -0.045rem;
        text-align: center;
        margin-top: 0.7rem;
    }

    .cover-subtitle {
        color: #D8FFF3;
        font-size: 1.18rem;
        text-align: center;
        margin-top: 0.75rem;
    }

    .cover-description {
        color: #B7DDD4;
        font-size: 0.94rem;
        line-height: 1.6;
        text-align: center;
        margin: 1.1rem auto 0 auto;
        max-width: 720px;
    }

    .cover-background {
        background:
            linear-gradient(
                135deg,
                #052B2A 0%,
                #063C3A 50%,
                #087D6D 100%
            );
        border-radius: 24px;
        padding: 2.8rem 2rem;
        margin: 0 auto 1.5rem auto;
        box-shadow: 0 12px 30px rgba(5, 43, 42, 0.22);
    }

    .feature-card {
        background: #FFFFFF;
        border: 1px solid #BFEDE1;
        border-radius: 18px;
        min-height: 150px;
        padding: 1.25rem;
        box-shadow: 0 7px 20px rgba(5, 43, 42, 0.08);
    }

    .feature-title {
        color: #063C3A;
        font-size: 1.05rem;
        font-weight: 850;
    }

    .feature-description {
        color: #617A77;
        font-size: 0.86rem;
        line-height: 1.5;
        margin-top: 0.5rem;
    }

    .health-notice {
        background-color: #FFF8E8;
        border: 1px solid #F2D28A;
        border-left: 5px solid #F4A340;
        border-radius: 13px;
        color: #674D18;
        font-size: 0.88rem;
        margin-top: 1rem;
        padding: 0.9rem;
    }

    .footer-text {
        color: #617A77;
        font-size: 0.78rem;
        padding: 1.5rem 0 0.5rem 0;
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def render_sidebar_brand():
    st.sidebar.markdown(
        "## ICU-AMR Sentinel"
    )

    st.sidebar.caption(
        "Antimicrobial-resistance surveillance"
    )

    st.sidebar.divider()

    st.sidebar.caption(
        "Prototype for professional review"
    )

    st.sidebar.caption(
        "No automated prescribing"
    )


def render_cover():
    st.markdown(
        '<div class="cover-background">',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cover-kicker">'
        "ICU surveillance intelligence"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cover-title">'
        "ICU-AMR Sentinel"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cover-subtitle">'
        "Antimicrobial-resistance surveillance"
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cover-description">'
        "A professional workspace for reviewing laboratory "
        "resistance patterns, data quality, alerts, and "
        "surveillance reports."
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        "</div>",
        unsafe_allow_html=True,
    )


def render_home():
    render_sidebar_brand()

    render_cover()

    st.title("Dashboard")

    st.caption(
        "Antimicrobial-resistance surveillance and analytics."
    )

    st.success(
        "Professional review",
        icon=None,
    )

    st.subheader("Overview")

    first, second, third = st.columns(3)

    with first:
        st.markdown(
            '<div class="feature-card">'
            '<div class="feature-title">'
            "Dataset overview"
            "</div>"
            '<div class="feature-description">'
            "Review the active dataset, coverage, organisms, "
            "antibiotics, and surveillance source."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with second:
        st.markdown(
            '<div class="feature-card">'
            '<div class="feature-title">'
            "Upload dataset"
            "</div>"
            '<div class="feature-description">'
            "Load a larger CSV dataset using the required "
            "laboratory fields."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    with third:
        st.markdown(
            '<div class="feature-card">'
            '<div class="feature-title">'
            "Surveillance report"
            "</div>"
            '<div class="feature-description">'
            "Review and download descriptive surveillance "
            "summaries."
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.divider()

    st.subheader("Available pages")

    st.info(
        "Use the navigation menu on the left to open Patient "
        "Case, Resistance Risk, Data Quality, Alerts, AMR "
        "Analytics, and Surveillance Report."
    )

    st.warning(
        "This application provides descriptive antimicrobial "
        "resistance surveillance support only. It does not "
        "diagnose infection, prescribe treatment, or replace "
        "microbiology, clinical judgement, or antimicrobial "
        "stewardship review.",
        icon=None,
    )

    st.caption(
        "ICU-AMR Sentinel | Prototype surveillance application | "
        "Professional review required"
    )


page_definitions = [
    st.Page(
        render_home,
        title="Dashboard",
        url_path="",
        default=True,
    ),
    st.Page(
        str(PAGES_FOLDER / "1_Patient_Case.py"),
        title="Patient Case",
        url_path="Patient_Case",
    ),
    st.Page(
        str(PAGES_FOLDER / "2_Resistance_Risk.py"),
        title="Resistance Risk",
        url_path="Resistance_Risk",
    ),
    st.Page(
        str(PAGES_FOLDER / "3_Data_Quality.py"),
        title="Data Quality",
        url_path="Data_Quality",
    ),
    st.Page(
        str(PAGES_FOLDER / "4_Alerts.py"),
        title="Alerts",
        url_path="Alerts",
    ),
    st.Page(
        str(PAGES_FOLDER / "5_AMR_Analytics.py"),
        title="AMR Analytics",
        url_path="AMR_Analytics",
    ),
    st.Page(
        str(PAGES_FOLDER / "6_Surveillance_Report.py"),
        title="Surveillance Report",
        url_path="Surveillance_Report",
    ),
]


selected_page = st.navigation(
    page_definitions,
    position="sidebar",
)


selected_page.run()