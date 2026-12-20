from pathlib import Path
import html

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT / "data" / "icu_lab_results.csv"

NEON = "#18E6A4"
TEAL = "#063C3A"
MINT = "#EAF8F4"


st.set_page_config(
    page_title="ICU-AMR Sentinel",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_styles():
    css = """
<style>
.stApp {
    background: radial-gradient(
        circle at top right,
        rgba(0,200,150,0.14),
        transparent 35%
    ), #EAF8F4;
}
[data-testid="stHeader"] {
    background: transparent;
}
[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg, #052B2A 0%, #063C3A 56%, #087D6D 100%
    );
    border-right: 1px solid #18E6A4;
}
[data-testid="stSidebar"] * {
    color: #F2FFFB !important;
}
h1, h2, h3 {
    color: #063C3A;
}
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #BFEDE1;
    border-radius: 16px;
    padding: 18px;
    box-shadow: 0 6px 18px rgba(5,43,42,0.07);
}
[data-testid="stMetricValue"] {
    color: #063C3A;
}
.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(90deg, #00C896, #18E6A4);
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
[data-testid="stDataFrame"] {
    border: 1px solid #BFEDE1;
    border-radius: 12px;
}
#icu-amr-banner,
#icu-amr-banner div,
#icu-amr-banner span,
#icu-amr-banner p {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def render_banner():
    banner = (
        '<section id="icu-amr-banner" style="'
        'background:linear-gradient(130deg,#052B2A,#063C3A,#087D6D);'
        'border:1px solid #18E6A4;'
        'border-top:5px solid #18E6A4;'
        'border-radius:24px;'
        'padding:42px 24px;'
        'margin:8px 0 26px 0;'
        'text-align:center;'
        'box-shadow:0 12px 30px rgba(5,43,42,0.20);'
        '">'
        '<div style="'
        'color:#FFFFFF !important;'
        '-webkit-text-fill-color:#FFFFFF !important;'
        'font-size:12px;'
        'font-weight:800;'
        'letter-spacing:3px;'
        'margin-bottom:18px;'
        '">'
        'ICU SURVEILLANCE INTELLIGENCE'
        '</div>'
        '<div style="'
        'display:inline-flex;'
        'align-items:center;'
        'justify-content:center;'
        'width:58px;height:58px;'
        'border:2px solid #18E6A4;'
        'border-radius:18px;'
        'margin-bottom:18px;'
        'box-shadow:0 0 24px rgba(24,230,164,0.25);'
        '">'
        '<svg xmlns="http://www.w3.org/2000/svg" '
        'width="38" height="38" viewBox="0 0 48 48" '
        'fill="none" aria-label="Surveillance shield">'
        '<path d="M24 4L40 10V23C40 33 33 40 24 44'
        'C15 40 8 33 8 23V10L24 4Z" '
        'stroke="#18E6A4" stroke-width="2.5"/>'
        '<path d="M13 24H19L22 17L27 31L30 24H35" '
        'stroke="#D8FFF3" stroke-width="2.5" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        '</svg>'
        '</div>'
        '<div style="'
        'color:#FFFFFF !important;'
        '-webkit-text-fill-color:#FFFFFF !important;'
        'font-family:Arial,sans-serif;'
        'font-size:clamp(30px,4.5vw,58px);'
        'font-weight:800;'
        'line-height:1.15;'
        'letter-spacing:-1px;'
        'overflow-wrap:anywhere;'
        '">'
        'ICU-AMR Sentinel'
        '</div>'
        '<div style="'
        'color:#FFFFFF !important;'
        '-webkit-text-fill-color:#FFFFFF !important;'
        'font-size:clamp(16px,2vw,21px);'
        'line-height:1.5;'
        'margin-top:14px;'
        '">'
        'Antimicrobial-resistance surveillance'
        '</div>'
        '<div style="'
        'color:#FFFFFF !important;'
        '-webkit-text-fill-color:#FFFFFF !important;'
        'font-size:14px;'
        'line-height:1.8;'
        'max-width:700px;'
        'margin:18px auto 0 auto;'
        '">'
        'Review laboratory resistance patterns, explore surveillance '
        'data, assess data quality, and prepare reports for '
        'professional review.'
        '</div>'
        '</section>'
    )

    st.markdown(banner, unsafe_allow_html=True)


def prepare_data(raw):
    frame = raw.copy()
    frame.columns = frame.columns.astype(str).str.strip()

    required = ["organism", "antibiotic", "susceptibility"]
    missing = [name for name in required if name not in frame.columns]

    if missing:
        raise ValueError(
            "Missing required columns: " + ", ".join(missing)
        )

    if frame.empty:
        raise ValueError("The CSV contains no data rows.")

    for column in required:
        values = frame[column].astype("string").str.strip()

        if values.isna().any() or values.eq("").any():
            raise ValueError(
                f"Column '{column}' contains missing or blank values."
            )

        frame[column] = values

    frame["susceptibility"] = (
        frame["susceptibility"].str.upper()
    )

    invalid = ~frame["susceptibility"].isin(["S", "I", "R"])

    if invalid.any():
        values = sorted(
            frame.loc[invalid, "susceptibility"].unique().tolist()
        )
        raise ValueError(
            "Susceptibility must be S, I, or R. Found: "
            + ", ".join(values)
        )

    frame["is_resistant"] = (
        frame["susceptibility"].eq("R").astype(int)
    )

    if "date" in frame.columns:
        frame["date"] = pd.to_datetime(
            frame["date"], errors="coerce"
        )

    return frame


@st.cache_data
def read_default_data(path, modified_time):
    return prepare_data(pd.read_csv(path))


def get_active_data():
    if "uploaded_dataset" in st.session_state:
        return st.session_state["uploaded_dataset"].copy()

    if not DATA_PATH.exists():
        return None

    return read_default_data(
        str(DATA_PATH),
        DATA_PATH.stat().st_mtime_ns,
    ).copy()


def summarize(frame, column):
    result = (
        frame.groupby(column, dropna=False)["is_resistant"]
        .agg(total_results="size", resistant_results="sum")
        .reset_index()
    )

    result["resistance_rate"] = (
        result["resistant_results"] / result["total_results"]
    )

    return result.sort_values(
        "resistance_rate", ascending=False
    )


def draw_bar(summary, category, horizontal=False):
    colors = [NEON, "#00C896", "#55F4C4", "#00A879"]

    if horizontal:
        figure = px.bar(
            summary,
            x="resistance_rate",
            y=category,
            orientation="h",
            text="resistance_rate",
            color=category,
            color_discrete_sequence=colors,
        )
        figure.update_xaxes(
            tickformat=".0%",
            range=[0, 1.15],
            title="Resistance rate",
        )
        figure.update_yaxes(
            title=None,
            categoryorder="total ascending",
        )
    else:
        figure = px.bar(
            summary,
            x=category,
            y="resistance_rate",
            text="resistance_rate",
            color=category,
            color_discrete_sequence=colors,
        )
        figure.update_yaxes(
            tickformat=".0%",
            range=[0, 1.15],
            title="Resistance rate",
        )
        figure.update_xaxes(title=None)

    figure.update_traces(
        texttemplate="%{text:.1%}",
        textposition="outside",
        cliponaxis=False,
        marker_line_color=TEAL,
        marker_line_width=1,
    )

    figure.update_layout(
        height=390,
        showlegend=False,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color=TEAL,
        margin=dict(l=20, r=25, t=35, b=30),
    )

    st.plotly_chart(figure, use_container_width=True)


def draw_neon_line(frame):
    st.subheader("Resistance pattern — neon line graph")

    dated = pd.DataFrame()

    if "date" in frame.columns:
        dated = frame.dropna(subset=["date"]).copy()

    if not dated.empty:
        dated["day"] = dated["date"].dt.normalize()

        line_data = (
            dated.groupby("day")["is_resistant"]
            .agg(total_results="size", resistant_results="sum")
            .reset_index()
            .sort_values("day")
        )

        line_data["resistance_rate"] = (
            line_data["resistant_results"]
            / line_data["total_results"]
        )

        x_values = line_data["day"]
        y_values = line_data["resistance_rate"]
        x_title = "Date"

        hover_template = (
            "Date: %{x|%d %b %Y}<br>"
            "Resistance rate: %{y:.1%}"
            "<extra></extra>"
        )

        st.caption(
            "Daily resistance rate: resistant results divided by "
            "all S, I, and R results on each recorded date. "
            "Rows without usable dates are excluded."
        )

    else:
        window = 5

        line_data = frame.reset_index(drop=True).copy()
        line_data["record_position"] = range(
            1, len(line_data) + 1
        )

        line_data["resistance_rate"] = (
            line_data["is_resistant"]
            .rolling(window=window, min_periods=1)
            .mean()
        )

        x_values = line_data["record_position"]
        y_values = line_data["resistance_rate"]
        x_title = "Record position in CSV"

        hover_template = (
            "Record position: %{x}<br>"
            "Rolling resistance rate: %{y:.1%}"
            "<extra></extra>"
        )

        st.caption(
            "No usable dates are available. This line shows the "
            "resistance rate among the latest five records in CSV "
            "order, using fewer records at the start. "
            "It is a record-sequence view, not a time trend."
        )

    figure = go.Figure()

    # Wide translucent traces create the glow behind the main line.
    for width, color in [
        (15, "rgba(24,230,164,0.08)"),
        (9, "rgba(24,230,164,0.16)"),
    ]:
        figure.add_trace(
            go.Scatter(
                x=x_values,
                y=y_values,
                mode="lines",
                line=dict(
                    color=color,
                    width=width,
                    shape="linear",
                ),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    figure.add_trace(
        go.Scatter(
            x=x_values,
            y=y_values,
            mode="lines+markers",
            name="Resistance rate",
            line=dict(
                color=NEON,
                width=3,
                shape="linear",
            ),
            marker=dict(
                size=7,
                color=NEON,
                line=dict(
                    color=TEAL,
                    width=1,
                ),
            ),
            fill="tozeroy",
            fillcolor="rgba(24,230,164,0.12)",
            hovertemplate=hover_template,
        )
    )

    figure.update_layout(
        height=380,
        showlegend=False,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(color=TEAL),
        hovermode="x unified",
        margin=dict(l=20, r=25, t=30, b=35),
        xaxis=dict(
            title=x_title,
            showgrid=False,
            zeroline=False,
        ),
        yaxis=dict(
            title="Resistance rate",
            tickformat=".0%",
            range=[-0.03, 1.05],
            gridcolor="#E3F3ED",
            zeroline=False,
        ),
    )

    st.plotly_chart(
        figure,
        use_container_width=True,
        key="additional_neon_resistance_line",
    )

    if len(line_data) < 2:
        st.info(
            "Only one point is available. More records or dates "
            "are needed to draw a connected line."
        )


def upload_panel():
    st.subheader("Upload dataset")

    st.caption(
        "Required columns: organism, antibiotic, susceptibility. "
        "Susceptibility values must be S, I, or R."
    )

    with st.form("dataset_upload_form"):
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=["csv"],
        )
        submitted = st.form_submit_button("Use uploaded dataset")

    if submitted:
        if uploaded_file is None:
            st.warning("Choose a CSV file first.")
        else:
            try:
                frame = prepare_data(pd.read_csv(uploaded_file))
                st.session_state["uploaded_dataset"] = frame
                st.session_state["dataset_name"] = uploaded_file.name
                st.rerun()
            except Exception as error:
                st.error(str(error))

    if "uploaded_dataset" in st.session_state:
        st.caption(
            "Dashboard upload is session-only. Your original CSV "
            "is not overwritten. Existing page files may still "
            "read the original CSV through their own loader."
        )

        if st.button("Return to original dataset"):
            st.session_state.pop("uploaded_dataset", None)
            st.session_state.pop("dataset_name", None)
            st.rerun()


def render_dashboard():
    render_banner()

    st.header("Dashboard")

    overview, dataset_tab, upload_tab = st.tabs(
        ["Overview", "Dataset status", "Upload dataset"]
    )

    with upload_tab:
        upload_panel()

    try:
        frame = get_active_data()
    except Exception as error:
        st.error(f"The dataset could not be loaded: {error}")
        return

    if frame is None:
        with overview:
            st.info(
                "No default dataset was found. Open Upload dataset "
                "to load a CSV."
            )
        with dataset_tab:
            st.info("No active dataset.")
        return

    source_name = st.session_state.get(
        "dataset_name", DATA_PATH.name
    )

    with overview:
        st.caption(
            "Descriptive surveillance overview · Professional review"
        )

        total = len(frame)
        resistant = int(frame["is_resistant"].sum())
        rate = resistant / total

        columns = st.columns(4)

        columns[0].metric("Laboratory results", f"{total:,}")
        columns[1].metric("Resistant results", f"{resistant:,}")
        columns[2].metric("Resistance rate", f"{rate:.1%}")
        columns[3].metric(
            "Exact duplicate rows",
            int(frame.duplicated().sum()),
        )

        st.divider()

        left, right = st.columns(2)

        with left:
            st.subheader("Resistance by organism")
            draw_bar(
                summarize(frame, "organism"),
                "organism",
            )

        with right:
            st.subheader("Resistance by antibiotic")
            draw_bar(
                summarize(frame, "antibiotic"),
                "antibiotic",
                horizontal=True,
            )

        st.caption(
            "Rates describe rows with result R divided by all "
            "included S, I, and R rows. They are not patient-level "
            "infection rates or validated clinical risk scores."
        )

        if "icu_unit" in frame.columns:
            st.subheader("Resistance by ICU unit")
            draw_bar(
                summarize(frame, "icu_unit"),
                "icu_unit",
            )

        # Additional graph only; the existing bar charts remain unchanged.
        draw_neon_line(frame)

        st.subheader("Resistance trend")

        if "date" not in frame.columns:
            st.info(
                "The dataset has no date column. "
                "A time trend cannot be calculated."
            )
        else:
            dated = frame.dropna(subset=["date"]).copy()

            if dated.empty:
                st.info("No usable dates are available.")
            else:
                dated["month"] = (
                    dated["date"].dt.to_period("M").dt.to_timestamp()
                )

                trend = (
                    dated.groupby("month")["is_resistant"]
                    .mean()
                    .reset_index(name="resistance_rate")
                )

                figure = px.line(
                    trend,
                    x="month",
                    y="resistance_rate",
                    markers=True,
                )
                figure.update_traces(
                    line_color="#00C896",
                    line_width=4,
                    marker_color=TEAL,
                    marker_size=9,
                )
                figure.update_yaxes(
                    tickformat=".0%",
                    range=[0, 1],
                    title="Resistance rate",
                )
                figure.update_layout(
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font_color=TEAL,
                    xaxis_title="Month",
                )
                st.plotly_chart(
                    figure, use_container_width=True
                )

        st.subheader("Data review notes")

        duplicates = int(frame.duplicated().sum())

        if duplicates:
            st.warning(
                f"{duplicates} exact duplicate row(s) detected. "
                "Review identifiers before deciding whether to remove them."
            )
        else:
            st.info("No exact duplicate rows detected.")

        st.caption(
            f"Active dataset: {html.escape(source_name)} · "
            f"{frame['organism'].nunique()} organisms · "
            f"{frame['antibiotic'].nunique()} antibiotics"
        )

    with dataset_tab:
        st.subheader("Active dataset")
        st.write(f"Source: {source_name}")
        st.write(
            f"{len(frame):,} rows · {len(frame.columns)} columns"
        )

        st.dataframe(
            frame,
            use_container_width=True,
            hide_index=True,
        )

        st.download_button(
            "Download active dataset",
            data=frame.to_csv(index=False).encode("utf-8"),
            file_name="icu_amr_active_dataset.csv",
            mime="text/csv",
        )

    st.divider()
    st.caption(
        "Health and safety notice: Descriptive surveillance only. "
        "This application does not diagnose infection, prescribe "
        "treatment, or replace clinical, microbiology, or "
        "antimicrobial stewardship review."
    )


apply_styles()

with st.sidebar:
    st.subheader("ICU-AMR Sentinel")
    st.caption("Antimicrobial-resistance surveillance")
    st.divider()


pages = [
    st.Page(
        render_dashboard,
        title="Dashboard",
        default=True,
    ),
]

existing_pages = [
    ("1_Patient_Case.py", "Patient Case", "Patient_Case"),
    ("2_Resistance_Risk.py", "Resistance Risk", "Resistance_Risk"),
    ("3_Data_Quality.py", "Data Quality", "Data_Quality"),
    ("4_Alerts.py", "Alerts", "Alerts"),
    ("5_AMR_Analytics.py", "AMR Analytics", "AMR_Analytics"),
    (
        "6_Surveillance_Report.py",
        "Surveillance Report",
        "Surveillance_Report",
    ),
]

missing_pages = []

for filename, title, url_path in existing_pages:
    relative_path = Path("pages") / filename

    if (ROOT / relative_path).exists():
        pages.append(
            st.Page(
                relative_path.as_posix(),
                title=title,
                url_path=url_path,
            )
        )
    else:
        missing_pages.append(str(relative_path))

# WHO_GLASS_INTEGRATION
pages.append(st.Page("pages/8_ML_Models.py", title="ML Models", url_path="WHO_GLASS"))

navigation = st.navigation(pages)

with st.sidebar:
    st.divider()
    st.caption("Prototype for professional review")
    st.caption("No automated prescribing")

    if missing_pages:
        st.warning(
            "Some page files are missing:\n\n"
            + "\n\n".join(missing_pages)
        )

navigation.run()