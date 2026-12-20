from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


PROJECT_FOLDER = Path(__file__).resolve().parent
PAGES_FOLDER = PROJECT_FOLDER / "pages"
DATASET_PATH = (
    PROJECT_FOLDER / "data" / "icu_lab_results.csv"
)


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

    .hero-card {
        background:
            linear-gradient(
                135deg,
                #052B2A 0%,
                #063C3A 50%,
                #087D6D 100%
            );
        border-radius: 26px;
        padding: 2.8rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 14px 32px rgba(5, 43, 42, 0.24);
    }

    .hero-kicker {
        color: #18E6A4;
        font-size: 0.82rem;
        font-weight: 800;
        letter-spacing: 0.16rem;
        text-transform: uppercase;
        margin-bottom: 1rem;
    }

    .hero-title {
        color: #FFFFFF;
        font-size: 3.2rem;
        line-height: 1.05;
        font-weight: 850;
        letter-spacing: -0.05rem;
    }

    .hero-subtitle {
        color: #D8FFF3;
        font-size: 1.18rem;
        margin-top: 0.8rem;
    }

    .hero-description {
        color: #B7DDD4;
        font-size: 0.95rem;
        line-height: 1.65;
        margin-top: 1.2rem;
        max-width: 660px;
    }

    .hero-illustration {
        align-items: center;
        background:
            radial-gradient(
                circle,
                rgba(24, 230, 164, 0.28),
                rgba(0, 200, 150, 0.05) 45%,
                transparent 70%
            );
        border: 1px solid rgba(24, 230, 164, 0.45);
        border-radius: 24px;
        display: flex;
        height: 250px;
        justify-content: center;
        margin: auto;
        max-width: 300px;
        position: relative;
    }

    .illustration-cross {
        color: #18E6A4;
        font-size: 7rem;
        font-weight: 800;
        line-height: 1;
        text-shadow:
            0 0 8px rgba(24, 230, 164, 0.85),
            0 0 26px rgba(24, 230, 164, 0.6);
    }

    .illustration-ring {
        border: 2px solid rgba(216, 255, 243, 0.65);
        border-radius: 50%;
        height: 175px;
        position: absolute;
        width: 175px;
    }

    .section-card {
        background: #FFFFFF;
        border: 1px solid #BFEDE1;
        border-radius: 18px;
        min-height: 145px;
        padding: 1.25rem;
        box-shadow: 0 7px 20px rgba(5, 43, 42, 0.08);
    }

    .section-card h3 {
        color: #063C3A;
        font-size: 1.05rem;
        margin-top: 0;
    }

    .section-card p {
        color: #617A77;
        font-size: 0.86rem;
        line-height: 1.55;
    }

    .notice-card {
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


def prepare_data(dataframe):
    dataframe = dataframe.copy()

    required_columns = {
        "organism",
        "antibiotic",
        "susceptibility",
    }

    missing_columns = (
        required_columns - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(
                sorted(missing_columns)
            )
        )

    dataframe["susceptibility"] = (
        dataframe["susceptibility"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    dataframe["is_resistant"] = (
        dataframe["susceptibility"] == "R"
    ).astype(int)

    if "date" in dataframe.columns:
        dataframe["date"] = pd.to_datetime(
            dataframe["date"],
            errors="coerce",
        )

    return dataframe


@st.cache_data
def load_data():
    dataframe = pd.read_csv(
        DATASET_PATH
    )

    return prepare_data(
        dataframe
    )


def render_hero():
    left, right = st.columns(
        [1.7, 1],
        gap="large",
    )

    with left:
        st.markdown(
            '<div class="hero-card">',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="hero-kicker">'
            "ICU surveillance intelligence"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="hero-title">'
            "ICU-AMR Sentinel"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="hero-subtitle">'
            "Antimicrobial-resistance surveillance"
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="hero-description">'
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

    with right:
        st.markdown(
            '<div class="hero-card">',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="hero-illustration">'
            '<div class="illustration-ring"></div>'
            '<div class="illustration-cross">+</div>'
            "</div>",
            unsafe_allow_html=True,
        )

        st.markdown(
            "</div>",
            unsafe_allow_html=True,
        )


def render_home():
    render_sidebar_brand()

    try:
        dataframe = load_data()
    except Exception as error:
        st.error(
            "The dataset could not be loaded."
        )
        st.exception(error)
        st.stop()

    render_hero()

    st.title("Dashboard")

    st.caption(
        "Antimicrobial-resistance surveillance and analytics."
    )

    st.success(
        "Professional review",
        icon=None,
    )

    total_results = len(dataframe)

    resistant_results = int(
        dataframe["is_resistant"].sum()
    )

    resistance_rate = (
        resistant_results / total_results
        if total_results > 0
        else 0
    )

    duplicate_count = int(
        dataframe.duplicated().sum()
    )

    st.subheader("Overview")

    overview_one, overview_two, overview_three = (
        st.columns(3)
    )

    with overview_one:
        st.markdown(
            '<div class="section-card">'
            "<h3>Dataset overview</h3>"
            "<p>"
            "Review the active dataset, coverage, organisms, "
            "antibiotics, and surveillance source."
            "</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    with overview_two:
        st.markdown(
            '<div class="section-card">'
            "<h3>Upload dataset</h3>"
            "<p>"
            "Load a larger CSV dataset using the required "
            "laboratory fields."
            "</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    with overview_three:
        st.markdown(
            '<div class="section-card">'
            "<h3>Surveillance report</h3>"
            "<p>"
            "Review and download descriptive surveillance "
            "summaries."
            "</p>"
            "</div>",
            unsafe_allow_html=True,
        )

    st.divider()

    st.subheader("Current surveillance status")

    one, two, three, four = st.columns(4)

    with one:
        st.metric(
            "Laboratory results",
            total_results,
        )

    with two:
        st.metric(
            "Resistant results",
            resistant_results,
        )

    with three:
        st.metric(
            "Resistance rate",
            f"{resistance_rate:.1%}",
        )

    with four:
        st.metric(
            "Duplicate records",
            duplicate_count,
        )

    st.divider()

    left, right = st.columns(2)

    organism_summary = (
        dataframe
        .groupby("organism")
        .agg(
            total_results=(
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
        / organism_summary["total_results"]
    )

    antibiotic_summary = (
        dataframe
        .groupby("antibiotic")
        .agg(
            total_results=(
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
        / antibiotic_summary["total_results"]
    )

    with left:
        st.subheader("Resistance by organism")

        chart = px.bar(
            organism_summary,
            x="organism",
            y="resistance_rate",
            color="resistance_rate",
            color_continuous_scale=[
                "#C7FFF0",
                "#18E6A4",
                "#00C896",
                "#063C3A",
            ],
            text_auto=".1%",
        )

        chart.update_yaxes(
            tickformat=".0%"
        )

        chart.update_layout(
            height=390,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            coloraxis_showscale=False,
            margin=dict(
                l=10,
                r=10,
                t=25,
                b=10,
            ),
        )

        st.plotly_chart(
            chart,
            use_container_width=True,
        )

    with right:
        st.subheader("Resistance by antibiotic")

        chart = px.bar(
            antibiotic_summary,
            x="resistance_rate",
            y="antibiotic",
            orientation="h",
            color="resistance_rate",
            color_continuous_scale=[
                "#C7FFF0",
                "#18E6A4",
                "#00C896",
                "#063C3A",
            ],
            text_auto=".1%",
        )

        chart.update_xaxes(
            tickformat=".0%"
        )

        chart.update_layout(
            height=390,
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            coloraxis_showscale=False,
            margin=dict(
                l=10,
                r=10,
                t=25,
                b=10,
            ),
        )

        st.plotly_chart(
            chart,
            use_container_width=True,
        )

    st.markdown(
        '<div class="notice-card">'
        "<strong>Health and safety notice:</strong> "
        "This application provides descriptive antimicrobial "
        "resistance surveillance support only. It does not "
        "diagnose infection, prescribe treatment, or replace "
        "microbiology, clinical judgement, or antimicrobial "
        "stewardship review."
        "</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="footer-text">'
        "ICU-AMR Sentinel | Prototype surveillance application | "
        "Professional review required"
        "</div>",
        unsafe_allow_html=True,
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