from pathlib import Path
import runpy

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
        background: transparent;
    }

    [data-testid="stSidebar"] {
        background:
            linear-gradient(
                180deg,
                #052B2A 0%,
                #063C3A 55%,
                #087D6D 100%
            );
        border-right: 1px solid rgba(24, 230, 164, 0.4);
    }

    [data-testid="stSidebar"] * {
        color: #F2FFFB !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255, 255, 255, 0.22);
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 12px;
        padding: 0.45rem 0.65rem;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: rgba(24, 230, 164, 0.24);
    }

    h1,
    h2,
    h3 {
        color: #063C3A !important;
        font-weight: 800 !important;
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
        box-shadow: 0 6px 20px rgba(5, 43, 42, 0.08);
    }

    [data-testid="stMetricLabel"] {
        color: #617A77 !important;
        font-weight: 700;
    }

    [data-testid="stMetricValue"] {
        color: #063C3A !important;
        font-weight: 850;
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
        border: none;
        border-radius: 12px;
        font-weight: 800;
        min-height: 2.6rem;
        box-shadow: 0 5px 14px rgba(0, 200, 150, 0.25);
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover {
        background: #18E6A4;
        color: #052B2A;
        border: none;
    }

    [data-testid="stAlert"] {
        border-radius: 14px;
        border-left-width: 5px;
    }

    [data-testid="stExpander"] {
        background-color: #FFFFFF;
        border: 1px solid #BFEDE1;
        border-radius: 14px;
    }

    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div,
    textarea {
        border-radius: 11px !important;
        border-color: #BFEDE1 !important;
    }

    .sentinel-brand {
        font-size: 1.35rem;
        font-weight: 850;
        padding: 0.8rem 0 1.2rem 0;
        letter-spacing: 0.02rem;
    }

    .page-header {
        background:
            linear-gradient(
                120deg,
                rgba(255, 255, 255, 0.98),
                rgba(222, 250, 241, 0.98)
            );
        border: 1px solid #BFEDE1;
        border-radius: 22px;
        padding: 1.35rem 1.5rem;
        margin-bottom: 1.1rem;
        box-shadow: 0 8px 22px rgba(5, 43, 42, 0.08);
    }

    .page-title {
        color: #063C3A;
        font-size: 2.2rem;
        font-weight: 900;
        margin: 0;
    }

    .page-subtitle {
        color: #617A77;
        font-size: 0.95rem;
        margin-top: 0.4rem;
    }

    .page-badge {
        display: inline-block;
        background-color: rgba(0, 200, 150, 0.15);
        color: #063C3A;
        border: 1px solid rgba(0, 200, 150, 0.45);
        border-radius: 999px;
        padding: 0.35rem 0.75rem;
        font-size: 0.8rem;
        font-weight: 800;
        margin-top: 0.75rem;
    }

    .health-disclaimer {
        background-color: #FFF8E8;
        border: 1px solid #F2D28A;
        border-left: 5px solid #F4A340;
        border-radius: 13px;
        padding: 0.85rem;
        color: #674D18;
        font-size: 0.88rem;
        margin-top: 1rem;
    }

    .sentinel-footer {
        color: #617A77;
        font-size: 0.78rem;
        text-align: center;
        padding: 1.5rem 0 0.5rem 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.sidebar.markdown(
    """
    <div class="sentinel-brand">
        ICU-AMR Sentinel
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.caption(
    "Antimicrobial-resistance surveillance"
)

st.sidebar.divider()


page_files = {
    "Dashboard": None,
    "Patient Case": "1_Patient_Case.py",
    "Resistance Risk": "2_Resistance_Risk.py",
    "Data Quality": "3_Data_Quality.py",
    "Alerts": "4_Alerts.py",
    "AMR Analytics": "5_AMR_Analytics.py",
    "Surveillance Report": "6_Surveillance_Report.py",
}


selected_page = st.sidebar.radio(
    "Navigation",
    list(page_files.keys()),
    label_visibility="collapsed",
)


st.sidebar.divider()

st.sidebar.caption(
    "Prototype for professional review"
)

st.sidebar.caption(
    "No automated prescribing"
)


def render_header(title, subtitle):
    st.markdown(
        f"""
        <div class="page-header">
            <div class="page-title">
                {title}
            </div>
            <div class="page-subtitle">
                {subtitle}
            </div>
            <div class="page-badge">
                Professional review
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_disclaimer(text=None):
    if text is None:
        text = (
            "This application provides descriptive antimicrobial "
            "resistance surveillance support only. It does not "
            "diagnose infection, prescribe treatment, or replace "
            "microbiology, clinical judgement, or antimicrobial "
            "stewardship review."
        )

    st.markdown(
        f"""
        <div class="health-disclaimer">
            <strong>Health and safety notice:</strong>
            {text}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        """
        <div class="sentinel-footer">
            ICU-AMR Sentinel | Prototype surveillance application |
            Professional review required
        </div>
        """,
        unsafe_allow_html=True,
    )


if selected_page == "Dashboard":
    dashboard_file = PROJECT_FOLDER / "app_dashboard_content.py"

    if dashboard_file.exists():
        runpy.run_path(
            str(dashboard_file),
            run_name="__main__",
        )
    else:
        render_header(
            "Dashboard",
            "Antimicrobial-resistance surveillance and analytics.",
        )

        st.info(
            "Your existing dashboard is currently in app.py. "
            "The shared theme is active, but the original dashboard "
            "content remains in the saved backup file."
        )

        st.markdown(
            """
            To restore the full dashboard content, use the backup
            named `app_before_final_theme.py`, or move its dashboard
            content into `app_dashboard_content.py`.
            """
        )

        render_disclaimer()
        render_footer()

else:
    selected_file = page_files[selected_page]
    target_file = PAGES_FOLDER / selected_file

    if not target_file.exists():
        st.error(
            f"Page file was not found: {target_file}"
        )
        st.stop()

    render_header(
        selected_page,
        "ICU-AMR Sentinel professional surveillance workspace.",
    )

    runpy.run_path(
        str(target_file),
        run_name="__main__",
    )

    render_disclaimer()
    render_footer()