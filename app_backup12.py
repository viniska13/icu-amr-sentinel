from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from database import (
    create_tables,
    get_database_summary,
    load_alert_reviews,
    load_laboratory_results,
    save_alert_review,
    save_laboratory_results,
)


PROJECT_FOLDER = Path(__file__).resolve().parent
DEFAULT_DATA_PATH = PROJECT_FOLDER / "data" / "icu_lab_results.csv"


st.set_page_config(
    page_title="ICU-AMR Sentinel",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


GREEN = "#087F5B"
DARK_GREEN = "#075B43"
DEEP_GREEN = "#102A27"
SIDEBAR_GREEN = "#EAF4F0"
BORDER_GREEN = "#CFE3DC"
MEDIUM_GREEN = "#3FAF83"
SOFT_GREEN = "#DDF3EA"
MUTED = "#66736A"
WHITE = "#FFFFFF"
WARNING_GREEN = "#F0F8F1"
WARNING_BORDER = "#B7D8BB"
ALERT_RED = "#B42318"
ALERT_BACKGROUND = "#FFF5F4"
ALERT_BORDER = "#F0C3BE"


REQUIRED_COLUMNS = [
    "sample_id",
    "patient_code",
    "icu_unit",
    "specimen_type",
    "collection_date",
    "report_date",
    "organism",
    "antibiotic",
    "susceptibility",
]


create_tables()


st.markdown(
    f"""
    <style>
    @import url(
        'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
    );

    html, body, [class*="css"] {{
        font-family: "Inter", sans-serif;
    }}

    .stApp {{
        background-color: #F7FAF9;
    }}

    .main .block-container {{
        max-width: 1480px;
        padding-top: 28px;
        padding-bottom: 48px;
    }}

    [data-testid="stSidebar"] {{
        background-color: {SIDEBAR_GREEN};
        border-right: 1px solid {BORDER_GREEN};
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 24px;
    }}

    [data-testid="stSidebar"] * {{
        color: {DEEP_GREEN};
    }}

    .sidebar-brand {{
        background: linear-gradient(135deg, {DARK_GREEN}, {GREEN});
        color: {WHITE};
        border-radius: 20px;
        padding: 22px;
        margin-bottom: 24px;
        box-shadow: 0 8px 24px rgba(7, 91, 67, 0.20);
    }}

    .sidebar-brand h1 {{
        margin: 0;
        font-size: 23px;
        font-weight: 800;
        letter-spacing: -0.5px;
    }}

    .sidebar-brand p {{
        margin: 8px 0 0;
        font-size: 12px;
        line-height: 1.5;
        opacity: 0.90;
    }}

    .page-header {{
        background: linear-gradient(135deg, #FFFFFF, #F1FAF6);
        border: 1px solid {BORDER_GREEN};
        border-radius: 22px;
        padding: 26px 30px;
        margin-bottom: 24px;
        box-shadow: 0 8px 24px rgba(7, 91, 67, 0.07);
    }}

    .page-header h1 {{
        margin: 0;
        color: {DEEP_GREEN};
        font-size: 29px;
        font-weight: 800;
        letter-spacing: -0.8px;
    }}

    .page-header p {{
        margin: 8px 0 0;
        color: {MUTED};
        font-size: 13px;
    }}

    .online-badge {{
        display: inline-block;
        margin-top: 14px;
        padding: 7px 13px;
        border-radius: 999px;
        background-color: {SOFT_GREEN};
        border: 1px solid {BORDER_GREEN};
        color: {DARK_GREEN};
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 0.04em;
    }}

    .section-title {{
        color: {DEEP_GREEN};
        font-size: 20px;
        font-weight: 800;
        margin: 26px 0 5px;
        letter-spacing: -0.3px;
    }}

    .section-subtitle {{
        color: {MUTED};
        font-size: 13px;
        margin-bottom: 14px;
    }}

    .status-card {{
        background-color: {WARNING_GREEN};
        border: 1px solid {WARNING_BORDER};
        border-radius: 14px;
        padding: 16px;
        color: {DARK_GREEN};
        line-height: 1.55;
    }}

    .status-card strong {{
        font-size: 14px;
    }}

    .status-card span {{
        color: {MUTED};
        font-size: 12px;
    }}

    .alert-card {{
        background-color: {ALERT_BACKGROUND};
        border: 1px solid {ALERT_BORDER};
        border-radius: 14px;
        padding: 16px;
        color: {ALERT_RED};
        line-height: 1.55;
        margin-top: 12px;
    }}

    .alert-card strong {{
        font-size: 14px;
    }}

    .alert-card span {{
        color: #7A271A;
        font-size: 12px;
    }}

    .footer {{
        color: {MUTED};
        text-align: center;
        font-size: 11px;
        padding-top: 32px;
    }}

    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER_GREEN};
        border-radius: 14px;
        overflow: hidden;
    }}

    div[data-testid="stMetric"] {{
        background-color: #FFFFFF;
        border: 1px solid {BORDER_GREEN};
        border-radius: 17px;
        padding: 16px;
        box-shadow: 0 6px 18px rgba(7, 91, 67, 0.06);
    }}

    div[data-testid="stMetricLabel"] {{
        color: {MUTED};
    }}

    div[data-testid="stMetricValue"] {{
        color: {DARK_GREEN};
    }}

    button[kind="primary"] {{
        background-color: {GREEN};
        border: 1px solid {GREEN};
        color: {WHITE};
        border-radius: 9px;
    }}

    button[kind="secondary"] {{
        border-radius: 9px;
        border-color: {BORDER_GREEN};
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def load_default_data():
    if not DEFAULT_DATA_PATH.exists():
        return None

    try:
        return pd.read_csv(DEFAULT_DATA_PATH)
    except Exception as error:
        st.error(f"Unable to load default data: {error}")
        return None


def validate_data(dataframe):
    errors = []
    warnings = []

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing_columns:
        errors.append(
            "Missing columns: " + ", ".join(missing_columns)
        )
        return errors, warnings

    data = dataframe.copy()

    data["collection_date"] = pd.to_datetime(
        data["collection_date"],
        errors="coerce",
    )

    data["report_date"] = pd.to_datetime(
        data["report_date"],
        errors="coerce",
    )

    invalid_collection_dates = int(
        data["collection_date"].isna().sum()
    )

    invalid_report_dates = int(
        data["report_date"].isna().sum()
    )

    if invalid_collection_dates > 0:
        errors.append(
            f"{invalid_collection_dates} invalid collection date value(s)."
        )

    if invalid_report_dates > 0:
        errors.append(
            f"{invalid_report_dates} invalid report date value(s)."
        )

    invalid_susceptibility = (
        ~data["susceptibility"]
        .astype(str)
        .str.upper()
        .str.strip()
        .isin(["S", "I", "R"])
    )

    if invalid_susceptibility.any():
        errors.append(
            "Susceptibility values must be S, I, or R."
        )

    important_columns = [
        "sample_id",
        "patient_code",
        "icu_unit",
        "specimen_type",
        "organism",
        "antibiotic",
        "susceptibility",
    ]

    missing_values = data[important_columns].isna().sum()
    missing_values = missing_values[missing_values > 0]

    for column, count in missing_values.items():
        warnings.append(
            f"{column}: {count} missing value(s)."
        )

    duplicate_count = int(
        data.duplicated(
            subset=["sample_id", "organism", "antibiotic"]
        ).sum()
    )

    if duplicate_count > 0:
        warnings.append(
            f"{duplicate_count} possible duplicate record(s)."
        )

    date_order_problem = int(
        (
            data["report_date"] < data["collection_date"]
        ).sum()
    )

    if date_order_problem > 0:
        warnings.append(
            f"{date_order_problem} report date(s) occur before "
            "the collection date."
        )

    return errors, warnings


def prepare_data(dataframe):
    data = dataframe.copy()

    data["collection_date"] = pd.to_datetime(
        data["collection_date"],
        errors="coerce",
    )

    data["report_date"] = pd.to_datetime(
        data["report_date"],
        errors="coerce",
    )

    data["susceptibility"] = (
        data["susceptibility"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    return data


def create_alerts(dataframe):
    alerts = []

    resistant_data = dataframe[
        dataframe["susceptibility"] == "R"
    ]

    for _, row in resistant_data.iterrows():
        alerts.append(
            {
                "priority": "Review",
                "alert_type": "Resistant laboratory result",
                "icu_unit": row["icu_unit"],
                "organism": row["organism"],
                "antibiotic": row["antibiotic"],
                "sample_id": row["sample_id"],
                "reason": (
                    f"Resistance reported to {row['antibiotic']}."
                ),
            }
        )

    grouped = (
        resistant_data
        .groupby(["icu_unit", "organism"])
        .size()
        .reset_index(name="resistant_count")
    )

    for _, row in grouped.iterrows():
        if row["resistant_count"] >= 3:
            alerts.append(
                {
                    "priority": "High",
                    "alert_type": "Possible resistance cluster",
                    "icu_unit": row["icu_unit"],
                    "organism": row["organism"],
                    "antibiotic": "Multiple",
                    "sample_id": "Multiple",
                    "reason": (
                        f"{int(row['resistant_count'])} resistant results "
                        f"for {row['organism']} in {row['icu_unit']}."
                    ),
                }
            )

    return pd.DataFrame(alerts)


def show_header():
    st.markdown(
        """
        <div class="page-header">
            <h1>ICU surveillance command centre</h1>
            <p>
                Antimicrobial-resistance intelligence for professional review
            </p>
            <span class="online-badge">● SYSTEM ONLINE</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.caption(
        "Prototype using synthetic laboratory data. "
        "This tool supports professional review and does not replace "
        "clinical judgement."
    )


st.sidebar.markdown(
    """
    <div class="sidebar-brand">
        <h1>ICU-AMR Sentinel</h1>
        <p>AMR surveillance and clinical decision support</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown("### Workspace")

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "Laboratory Reports",
        "AMR Analytics",
        "Alerts",
        "Data Quality",
        "Database Records",
    ],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.markdown("### Data source")

uploaded_file = st.sidebar.file_uploader(
    "Upload ICU laboratory CSV",
    type=["csv"],
)

save_to_database = st.sidebar.checkbox(
    "Save accepted upload to database",
    value=True,
)

if uploaded_file is not None:
    try:
        uploaded_data = pd.read_csv(uploaded_file)
        upload_errors, upload_warnings = validate_data(
            uploaded_data
        )

        if upload_errors:
            st.sidebar.error("Uploaded file contains errors.")

            for error in upload_errors:
                st.sidebar.write(f"❌ {error}")

            raw_data = load_default_data()

        else:
            raw_data = uploaded_data
            st.sidebar.success("Uploaded file accepted.")

            if save_to_database:
                try:
                    inserted_count = save_laboratory_results(
                        uploaded_data
                    )

                    st.sidebar.info(
                        f"{inserted_count} new record(s) saved "
                        "to database."
                    )

                except Exception as error:
                    st.sidebar.error(
                        f"Could not save to database: {error}"
                    )

            if upload_warnings:
                st.sidebar.warning(
                    f"{len(upload_warnings)} warning(s) detected."
                )

    except Exception as error:
        st.sidebar.error(
            f"Could not read uploaded file: {error}"
        )
        raw_data = load_default_data()

else:
    raw_data = load_default_data()
    st.sidebar.caption("Using default synthetic ICU data.")


if raw_data is None:
    st.error(
        "No dataset found. Check data/icu_lab_results.csv."
    )
    st.stop()


missing_columns = [
    column
    for column in REQUIRED_COLUMNS
    if column not in raw_data.columns
]

if missing_columns:
    st.error(
        "Dataset is missing: " + ", ".join(missing_columns)
    )
    st.stop()


df = prepare_data(raw_data)


st.sidebar.divider()
st.sidebar.markdown("### Filters")

icu_options = sorted(
    df["icu_unit"].dropna().unique().tolist()
)

organism_options = sorted(
    df["organism"].dropna().unique().tolist()
)

selected_icu = st.sidebar.multiselect(
    "ICU unit",
    options=icu_options,
    default=icu_options,
)

selected_organism = st.sidebar.multiselect(
    "Organism",
    options=organism_options,
    default=organism_options,
)

filtered = df[
    df["icu_unit"].isin(selected_icu)
    & df["organism"].isin(selected_organism)
].copy()

alerts = create_alerts(filtered)

show_header()


if page == "Overview":
    st.markdown(
        '<div class="section-title">Today at a glance</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "Monitor laboratory activity, resistance, and surveillance alerts."
        "</div>",
        unsafe_allow_html=True,
    )

    total_results = len(filtered)

    resistant_results = int(
        (filtered["susceptibility"] == "R").sum()
    )

    active_alerts = len(alerts)
    icu_count = filtered["icu_unit"].nunique()

    resistance_percentage = (
        round((resistant_results / total_results) * 100, 1)
        if total_results > 0
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Laboratory results",
            total_results,
            help="Total records matching the selected filters.",
        )

    with col2:
        st.metric(
            "Resistant results",
            resistant_results,
            help="Results marked R and requiring professional review.",
        )

    with col3:
        st.metric(
            "Active alerts",
            active_alerts,
            help="Surveillance notifications generated from the filtered data.",
        )

    with col4:
        st.metric(
            "ICU units",
            icu_count,
            help="Number of ICU units represented in the filtered dataset.",
        )

    st.info(
        f"Current filtered resistance rate: "
        f"**{resistance_percentage}%** "
        f"({resistant_results} of {total_results} records marked resistant)."
    )

    st.markdown(
        '<div class="section-title">Resistance overview</div>',
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.65, 1])

    with left:
        with st.container(border=True):
            st.markdown("#### Resistance by organism")

            if filtered.empty:
                st.info("No records match the current filters.")
            else:
                organism_summary = (
                    filtered.assign(
                        resistant=filtered["susceptibility"].eq("R")
                    )
                    .groupby("organism")["resistant"]
                    .mean()
                    .mul(100)
                    .reset_index(name="resistance_rate")
                )

                figure = px.bar(
                    organism_summary,
                    x="organism",
                    y="resistance_rate",
                    color_discrete_sequence=[MEDIUM_GREEN],
                    labels={
                        "organism": "Organism",
                        "resistance_rate": "Resistance (%)",
                    },
                )

                figure.update_layout(
                    height=350,
                    plot_bgcolor=WHITE,
                    paper_bgcolor=WHITE,
                    font_color=DEEP_GREEN,
                    showlegend=False,
                    yaxis={
                        "gridcolor": "#E8F1E9",
                        "zerolinecolor": "#E8F1E9",
                    },
                    xaxis={
                        "showgrid": False,
                    },
                    margin={
                        "l": 10,
                        "r": 10,
                        "t": 20,
                        "b": 10,
                    },
                )

                st.plotly_chart(
                    figure,
                    use_container_width=True,
                )

    with right:
        with st.container(border=True):
            st.markdown("#### Operational status")

            st.markdown(
                """
                <div class="status-card">
                    <strong>● Data pipeline operational</strong>
                    <br>
                    <span>
                    Records are available for surveillance analysis.
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown(
                """
                <div class="alert-card">
                    <strong>Review policy</strong>
                    <br>
                    <span>
                    Possible clusters require authorized microbiology and
                    infection-control review.
                    </span>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown(
        '<div class="section-title">Recent laboratory activity</div>',
        unsafe_allow_html=True,
    )

    st.dataframe(
        filtered.tail(8),
        use_container_width=True,
        hide_index=True,
    )


elif page == "Laboratory Reports":
    st.markdown(
        '<div class="section-title">Laboratory reports</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "Review culture and antimicrobial susceptibility records."
        "</div>",
        unsafe_allow_html=True,
    )

    search_text = st.text_input(
        "Search reports",
        placeholder="Search sample, patient, organism, or antibiotic",
    )

    report_data = filtered.copy()

    if search_text:
        search_text = search_text.lower()

        searchable = report_data.astype(str).apply(
            lambda column: column.str.lower().str.contains(
                search_text,
                na=False,
            )
        )

        report_data = report_data[
            searchable.any(axis=1)
        ]

    st.dataframe(
        report_data,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download filtered report",
        data=report_data.to_csv(index=False),
        file_name="icu_laboratory_report.csv",
        mime="text/csv",
    )


elif page == "AMR Analytics":
    st.markdown(
        '<div class="section-title">AMR analytics</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "A clean surveillance summary of susceptibility patterns."
        "</div>",
        unsafe_allow_html=True,
    )

    if filtered.empty:
        st.info("No records match the current filters.")
    else:
        antibiogram = pd.crosstab(
            [
                filtered["organism"],
                filtered["antibiotic"],
            ],
            filtered["susceptibility"],
            normalize="index",
        ).mul(100).round(1)

        for category in ["S", "I", "R"]:
            if category not in antibiogram.columns:
                antibiogram[category] = 0

        antibiogram = antibiogram[
            ["S", "I", "R"]
        ].reset_index()

        antibiogram = antibiogram.rename(
            columns={
                "S": "Susceptible (%)",
                "I": "Intermediate (%)",
                "R": "Resistant (%)",
            }
        )

        st.dataframe(
            antibiogram,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Surveillance summary only. "
            "Not an automatic treatment recommendation."
        )

        resistance_by_antibiotic = (
            filtered.assign(
                resistant=filtered["susceptibility"].eq("R")
            )
            .groupby("antibiotic")["resistant"]
            .mean()
            .mul(100)
            .reset_index(name="resistance_rate")
        )

        figure = px.bar(
            resistance_by_antibiotic,
            x="antibiotic",
            y="resistance_rate",
            color_discrete_sequence=[MEDIUM_GREEN],
            labels={
                "antibiotic": "Antibiotic",
                "resistance_rate": "Resistance (%)",
            },
        )

        figure.update_layout(
            height=360,
            plot_bgcolor=WHITE,
            paper_bgcolor=WHITE,
            font_color=DEEP_GREEN,
            showlegend=False,
            yaxis={
                "gridcolor": "#E8F1E9",
                "zerolinecolor": "#E8F1E9",
            },
            xaxis={
                "showgrid": False,
            },
            margin={
                "l": 10,
                "r": 10,
                "t": 20,
                "b": 10,
            },
        )

        st.plotly_chart(
            figure,
            use_container_width=True,
        )


elif page == "Alerts":
    st.markdown(
        '<div class="section-title">AMR alert centre</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "Prioritized surveillance signals for professional review."
        "</div>",
        unsafe_allow_html=True,
    )

    if alerts.empty:
        st.success("No alerts found for the current filters.")
    else:
        high_alerts = int(
            (alerts["priority"] == "High").sum()
        )

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Total alerts",
                len(alerts),
                help="All surveillance notifications.",
            )

        with col2:
            st.metric(
                "High-priority alerts",
                high_alerts,
                help="Possible resistance cluster signals.",
            )

        st.dataframe(
            alerts,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown("### Review an alert")

        selected_alert = st.selectbox(
            "Select alert",
            options=range(len(alerts)),
            format_func=lambda index: (
                f"{alerts.iloc[index]['priority']} · "
                f"{alerts.iloc[index]['organism']} · "
                f"{alerts.iloc[index]['icu_unit']} · "
                f"{alerts.iloc[index]['sample_id']}"
            ),
        )

        selected_row = alerts.iloc[selected_alert]

        with st.form("alert_review_form"):
            reviewer_name = st.text_input(
                "Reviewer name",
                placeholder="Enter authorized reviewer name",
            )

            review_status = st.selectbox(
                "Review status",
                [
                    "Open",
                    "Under Review",
                    "Reviewed",
                    "Escalated",
                ],
            )

            review_notes = st.text_area(
                "Review notes",
                placeholder=(
                    "Document the professional review, "
                    "follow-up, or escalation decision."
                ),
            )

            submitted = st.form_submit_button(
                "Save alert review",
                type="primary",
            )

        if submitted:
            if not reviewer_name.strip():
                st.error(
                    "Enter the reviewer name before saving."
                )
            elif not review_notes.strip():
                st.error(
                    "Enter review notes before saving."
                )
            else:
                try:
                    save_alert_review(
                        alert_type=str(
                            selected_row["alert_type"]
                        ),
                        priority=str(
                            selected_row["priority"]
                        ),
                        icu_unit=str(
                            selected_row["icu_unit"]
                        ),
                        organism=str(
                            selected_row["organism"]
                        ),
                        antibiotic=str(
                            selected_row["antibiotic"]
                        ),
                        sample_id=str(
                            selected_row["sample_id"]
                        ),
                        reason=str(
                            selected_row["reason"]
                        ),
                        review_status=review_status,
                        reviewer_name=reviewer_name.strip(),
                        review_notes=review_notes.strip(),
                    )

                    st.success(
                        "Alert review saved successfully."
                    )

                except Exception as error:
                    st.error(
                        f"Could not save alert review: {error}"
                    )

        st.markdown("### Review history")

        review_history = load_alert_reviews()

        if review_history.empty:
            st.info(
                "No alert reviews have been recorded yet."
            )
        else:
            st.dataframe(
                review_history,
                use_container_width=True,
                hide_index=True,
            )

        st.info(
            "Alerts support surveillance and review. "
            "They do not independently diagnose infection "
            "or prescribe treatment."
        )


elif page == "Data Quality":
    st.markdown(
        '<div class="section-title">Data-quality review</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "Check whether laboratory data is complete and consistent."
        "</div>",
        unsafe_allow_html=True,
    )

    quality_errors, quality_warnings = validate_data(df)

    if quality_errors:
        st.error(
            "Critical data-quality errors found."
        )

        for error in quality_errors:
            st.write(f"❌ {error}")
    else:
        st.success(
            "No critical data-quality errors found."
        )

    if quality_warnings:
        st.warning(
            f"{len(quality_warnings)} warning(s) found."
        )

        for warning in quality_warnings:
            st.write(f"⚠️ {warning}")
    else:
        st.success(
            "No data-quality warnings found."
        )

    st.subheader("Required data fields")

    st.dataframe(
        pd.DataFrame(
            {
                "Field": REQUIRED_COLUMNS,
                "Status": ["Required"] * len(REQUIRED_COLUMNS),
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


elif page == "Database Records":
    st.markdown(
        '<div class="section-title">Database records</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="section-subtitle">'
        "Laboratory records stored in SQLite."
        "</div>",
        unsafe_allow_html=True,
    )

    try:
        summary = get_database_summary()

        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric(
                "Database records",
                summary.get("total_records", 0),
            )

        with col2:
            st.metric(
                "ICU units",
                summary.get("total_icu_units", 0),
            )

        with col3:
            st.metric(
                "Organisms",
                summary.get("total_organisms", 0),
            )

        with col4:
            st.metric(
                "Resistant records",
                summary.get("resistant_records", 0) or 0,
            )

        database_data = load_laboratory_results()

        if database_data.empty:
            st.info(
                "The database is empty. "
                "Upload a valid CSV from the sidebar."
            )
        else:
            st.dataframe(
                database_data,
                use_container_width=True,
                hide_index=True,
            )

            st.download_button(
                "Download database records",
                data=database_data.to_csv(index=False),
                file_name="database_laboratory_records.csv",
                mime="text/csv",
            )

    except Exception as error:
        st.error(
            f"Could not load database records: {error}"
        )


st.markdown(
    f"""
    <div class="footer">
        ICU-AMR Sentinel · Prototype version ·
        Last refreshed: {datetime.now().strftime('%d %b %Y, %H:%M')}
        <br>
        Synthetic data only · Not clinically validated
    </div>
    """,
    unsafe_allow_html=True,
)