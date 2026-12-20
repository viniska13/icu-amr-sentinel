from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from services.dashboard_analytics import (
    calculate_dashboard_metrics,
    create_time_summary,
    load_dashboard_data,
    resistance_by_antibiotic,
    resistance_by_organism,
    resistance_by_unit,
)
from services.theme import (
    apply_theme,
    render_disclaimer,
    render_footer,
    render_header,
)


PROJECT_FOLDER = Path(__file__).resolve().parent
DEFAULT_DATASET = (
    PROJECT_FOLDER / "data" / "icu_lab_results.csv"
)


apply_theme(
    "ICU-AMR Sentinel"
)


@st.cache_data
def read_uploaded_dataset(
    uploaded_file,
):
    return pd.read_csv(uploaded_file)


@st.cache_data
def read_default_dataset():
    return load_dashboard_data()


def prepare_dataset(dataframe):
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
            "The dataset is missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    dataframe["organism"] = (
        dataframe["organism"]
        .astype(str)
        .str.strip()
    )

    dataframe["antibiotic"] = (
        dataframe["antibiotic"]
        .astype(str)
        .str.strip()
    )

    dataframe["susceptibility"] = (
        dataframe["susceptibility"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    allowed_values = {"S", "I", "R"}

    invalid_values = set(
        dataframe["susceptibility"].unique()
    ) - allowed_values

    if invalid_values:
        raise ValueError(
            "Invalid susceptibility values: "
            + ", ".join(sorted(invalid_values))
            + ". Expected only S, I, or R."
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


def neon_chart_layout(
    figure,
    height=380,
):
    figure.update_layout(
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="Manrope, Segoe UI, sans-serif",
            color="#102C2A",
        ),
        coloraxis_showscale=False,
        margin=dict(
            l=10,
            r=10,
            t=30,
            b=10,
        ),
    )

    return figure


def render_cover():
    st.markdown(
        """
        <div style="
            background:
                linear-gradient(
                    135deg,
                    #052B2A 0%,
                    #063C3A 50%,
                    #087D6D 100%
                );
            border-radius: 24px;
            padding: 2.1rem 2.4rem;
            margin-bottom: 1.35rem;
            box-shadow:
                0 12px 30px rgba(5, 43, 42, 0.22);
        ">
            <div style="
                color: #18E6A4;
                font-size: 0.82rem;
                font-weight: 800;
                letter-spacing: 0.16rem;
                text-transform: uppercase;
            ">
                ICU surveillance intelligence
            </div>

            <div style="
                color: #FFFFFF;
                font-size: 2.65rem;
                line-height: 1.08;
                font-weight: 850;
                letter-spacing: -0.04rem;
                margin-top: 0.65rem;
            ">
                ICU-AMR Sentinel
            </div>

            <div style="
                color: #D8FFF3;
                font-size: 1.05rem;
                margin-top: 0.7rem;
            ">
                Antimicrobial-resistance surveillance
            </div>

            <div style="
                color: #B7DDD4;
                font-size: 0.9rem;
                margin-top: 1.1rem;
                max-width: 720px;
            ">
                A professional workspace for reviewing laboratory
                resistance patterns, data quality, alerts, and
                surveillance reports.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label,
    value,
    note,
):
    st.markdown(
        f"""
        <div style="
            background: #FFFFFF;
            border: 1px solid #BFEDE1;
            border-radius: 18px;
            min-height: 130px;
            padding: 1.1rem;
            box-shadow:
                0 7px 20px rgba(5, 43, 42, 0.08);
        ">
            <div style="
                color: #617A77;
                font-size: 0.85rem;
                font-weight: 700;
            ">
                {label}
            </div>

            <div style="
                color: #063C3A;
                font-size: 2rem;
                font-weight: 850;
                margin-top: 0.55rem;
            ">
                {value}
            </div>

            <div style="
                color: #00A879;
                font-size: 0.78rem;
                font-weight: 800;
                margin-top: 0.35rem;
            ">
                {note}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_overview(dataframe):
    render_cover()

    render_header(
        "Dashboard",
        "Antimicrobial-resistance surveillance and analytics.",
    )

    kpi_one, kpi_two, kpi_three, kpi_four = (
        st.columns(4)
    )

    metrics = calculate_dashboard_metrics(
        dataframe
    )

    with kpi_one:
        render_kpi_card(
            "Laboratory results",
            f"{metrics['total_results']:,}",
            "Records reviewed",
        )

    with kpi_two:
        render_kpi_card(
            "Resistant results",
            f"{metrics['resistant_results']:,}",
            "Susceptibility result R",
        )

    with kpi_three:
        render_kpi_card(
            "Resistance rate",
            f"{metrics['resistance_rate']:.1%}",
            "Descriptive surveillance",
        )

    with kpi_four:
        render_kpi_card(
            "Data quality",
            f"{metrics['duplicate_count']:,}",
            "Duplicate records",
        )

    st.markdown("")

    organism_column, antibiotic_column = (
        st.columns(2, gap="large")
    )

    with organism_column:
        st.subheader("Resistance by organism")

        organism_summary = resistance_by_organism(
            dataframe
        )

        organism_chart = px.bar(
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
            labels={
                "organism": "Organism",
                "resistance_rate": "Resistance rate",
            },
        )

        organism_chart.update_yaxes(
            tickformat=".0%"
        )

        neon_chart_layout(
            organism_chart
        )

        st.plotly_chart(
            organism_chart,
            use_container_width=True,
        )

    with antibiotic_column:
        st.subheader("Resistance by antibiotic")

        antibiotic_summary = (
            resistance_by_antibiotic(dataframe)
        )

        antibiotic_chart = px.bar(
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
            labels={
                "antibiotic": "Antibiotic",
                "resistance_rate": "Resistance rate",
            },
        )

        antibiotic_chart.update_xaxes(
            tickformat=".0%"
        )

        neon_chart_layout(
            antibiotic_chart
        )

        st.plotly_chart(
            antibiotic_chart,
            use_container_width=True,
        )

    st.markdown("")

    trend_column, alert_column = (
        st.columns(2, gap="large")
    )

    with trend_column:
        st.subheader("Resistance trend")

        time_summary = create_time_summary(
            dataframe
        )

        if time_summary.empty:
            st.info(
                "A time trend is unavailable because the "
                "dataset has no usable date column."
            )
        else:
            trend_chart = px.line(
                time_summary,
                x="period",
                y="resistance_rate",
                markers=True,
                labels={
                    "period": "Period",
                    "resistance_rate": "Resistance rate",
                },
            )

            trend_chart.update_traces(
                line_color="#00C896",
                line_width=4,
                marker_color="#063C3A",
                marker_size=9,
            )

            trend_chart.update_yaxes(
                tickformat=".0%"
            )

            neon_chart_layout(
                trend_chart,
                height=350,
            )

            st.plotly_chart(
                trend_chart,
                use_container_width=True,
            )

    with alert_column:
        st.subheader("Surveillance alerts")

        if metrics["duplicate_count"] > 0:
            st.warning(
                f"{metrics['duplicate_count']} duplicate "
                "record(s) detected."
            )

        if metrics["resistance_rate"] >= 0.50:
            st.error(
                "High descriptive resistance rate: "
                f"{metrics['resistance_rate']:.1%}."
            )
        elif metrics["resistance_rate"] >= 0.30:
            st.warning(
                "Elevated descriptive resistance rate: "
                f"{metrics['resistance_rate']:.1%}."
            )
        else:
            st.success(
                "No high-priority resistance threshold alert."
            )

        st.info(
            f"{metrics['organism_count']} organisms and "
            f"{metrics['antibiotic_count']} antibiotics "
            "are represented."
        )

    unit_summary = resistance_by_unit(
        dataframe
    )

    if not unit_summary.empty:
        st.markdown("")
        st.subheader("Resistance by ICU unit")

        unit_chart = px.bar(
            unit_summary,
            x="icu_unit",
            y="resistance_rate",
            color="resistance_rate",
            color_continuous_scale=[
                "#C7FFF0",
                "#18E6A4",
                "#00C896",
                "#063C3A",
            ],
            text_auto=".1%",
            labels={
                "icu_unit": "ICU unit",
                "resistance_rate": "Resistance rate",
            },
        )

        unit_chart.update_yaxes(
            tickformat=".0%"
        )

        neon_chart_layout(
            unit_chart,
            height=350,
        )

        st.plotly_chart(
            unit_chart,
            use_container_width=True,
        )

    render_disclaimer()
    render_footer()


def render_dataset_status(dataframe):
    render_header(
        "Dataset Status",
        "Review the active dataset and load a replacement CSV.",
    )

    st.subheader("Active dataset")

    st.success(
        "The dataset loaded successfully."
    )

    st.write(
        f"Rows: {len(dataframe)}"
    )

    st.write(
        f"Columns: {', '.join(dataframe.columns)}"
    )

    st.dataframe(
        dataframe,
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        "Download active dataset",
        data=dataframe.to_csv(
            index=False
        ).encode("utf-8"),
        file_name="icu_amr_active_dataset.csv",
        mime="text/csv",
    )

    st.divider()

    st.subheader("Upload a replacement dataset")

    uploaded_file = st.file_uploader(
        "Upload a CSV file",
        type=["csv"],
        help=(
            "The CSV must contain organism, antibiotic, "
            "and susceptibility columns."
        ),
    )

    if uploaded_file is not None:
        try:
            uploaded_dataframe = (
                read_uploaded_dataset(uploaded_file)
            )

            uploaded_dataframe = prepare_dataset(
                uploaded_dataframe
            )

            st.session_state[
                "uploaded_dataset"
            ] = uploaded_dataframe

            st.success(
                "The uploaded dataset passed basic validation."
            )

            st.dataframe(
                uploaded_dataframe,
                use_container_width=True,
                hide_index=True,
            )

            st.info(
                "The uploaded dataset is active for this "
                "session only. It is not written over the "
                "original CSV."
            )

        except Exception as error:
            st.error(
                "The uploaded CSV could not be used."
            )
            st.exception(error)

    st.divider()

    st.subheader("Required columns")

    st.code(
        "organism\n"
        "antibiotic\n"
        "susceptibility",
        language="text",
    )

    st.subheader("Optional columns")

    st.code(
        "date\n"
        "icu_unit\n"
        "patient_id\n"
        "record_id\n"
        "dataset_source",
        language="text",
    )

    render_disclaimer()
    render_footer()


st.sidebar.markdown(
    """
    <div style="
        font-size: 1.35rem;
        font-weight: 850;
        padding: 0.8rem 0 1.2rem 0;
        letter-spacing: 0.02rem;
    ">
        ICU-AMR Sentinel
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.caption(
    "Antimicrobial-resistance surveillance"
)

st.sidebar.divider()

selected_view = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Dataset status",
    ],
    label_visibility="collapsed",
)

st.sidebar.divider()

st.sidebar.caption(
    "Prototype for professional review"
)

st.sidebar.caption(
    "No automated prescribing"
)


try:
    if "uploaded_dataset" in st.session_state:
        active_dataframe = st.session_state[
            "uploaded_dataset"
        ]
    else:
        active_dataframe = read_default_dataset()

except Exception as error:
    st.error(
        "The dashboard could not load the laboratory dataset."
    )
    st.exception(error)
    st.stop()


if selected_view == "Dashboard":
    render_overview(
        active_dataframe
    )
else:
    render_dataset_status(
        active_dataframe
    )