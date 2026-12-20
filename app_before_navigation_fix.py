from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from services.theme import (
    apply_theme,
    render_cover,
    render_disclaimer,
    render_footer,
    render_header,
    render_kpi_card,
    render_feature_card,
)


PROJECT_FOLDER = Path(__file__).resolve().parent
DATASET_PATH = (
    PROJECT_FOLDER / "data" / "icu_lab_results.csv"
)


apply_theme(
    "ICU-AMR Sentinel"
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
            "The dataset is missing: "
            + ", ".join(
                sorted(missing_columns)
            )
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

    invalid_values = set(
        dataframe["susceptibility"].unique()
    ) - {"S", "I", "R"}

    if invalid_values:
        raise ValueError(
            "Susceptibility values must be S, I, or R. "
            "Invalid values: "
            + ", ".join(
                sorted(invalid_values)
            )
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
def load_dataset():
    if not DATASET_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_PATH}"
        )

    dataframe = pd.read_csv(
        DATASET_PATH
    )

    return prepare_data(
        dataframe
    )


def calculate_metrics(dataframe):
    total_results = len(dataframe)

    resistant_results = int(
        dataframe["is_resistant"].sum()
    )

    resistance_rate = (
        resistant_results / total_results
        if total_results > 0
        else 0
    )

    return {
        "total_results": total_results,
        "resistant_results": resistant_results,
        "resistance_rate": resistance_rate,
        "duplicate_count": int(
            dataframe.duplicated().sum()
        ),
        "organism_count": int(
            dataframe["organism"].nunique()
        ),
        "antibiotic_count": int(
            dataframe["antibiotic"].nunique()
        ),
    }


def calculate_summary(dataframe, column):
    summary = (
        dataframe
        .groupby(column)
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

    summary["resistance_rate"] = (
        summary["resistant_results"]
        / summary["total_results"]
    )

    return summary.sort_values(
        "resistance_rate",
        ascending=False,
    )


def style_chart(
    figure,
    height=380,
):
    figure.update_layout(
        height=height,
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font={
            "family": "Manrope, Segoe UI, sans-serif",
            "color": "#102C2A",
        },
        coloraxis_showscale=False,
        margin={
            "l": 10,
            "r": 10,
            "t": 30,
            "b": 10,
        },
    )

    return figure


def render_dashboard(dataframe):
    render_cover()

    render_header(
        "Dashboard",
        "Antimicrobial-resistance surveillance and analytics.",
    )

    metrics = calculate_metrics(
        dataframe
    )

    metric_one, metric_two, metric_three, metric_four = (
        st.columns(4)
    )

    with metric_one:
        render_kpi_card(
            "Laboratory results",
            f"{metrics['total_results']:,}",
            "Records reviewed",
        )

    with metric_two:
        render_kpi_card(
            "Resistant results",
            f"{metrics['resistant_results']:,}",
            "Susceptibility result R",
        )

    with metric_three:
        render_kpi_card(
            "Resistance rate",
            f"{metrics['resistance_rate']:.1%}",
            "Descriptive surveillance",
        )

    with metric_four:
        render_kpi_card(
            "Data quality",
            f"{metrics['duplicate_count']:,}",
            "Duplicate records",
        )

    st.divider()

    st.subheader("Overview")

    overview_one, overview_two, overview_three = (
        st.columns(3)
    )

    with overview_one:
        render_feature_card(
            "Overview",
            "Review the active dataset, coverage, and "
            "current surveillance status.",
        )

    with overview_two:
        render_feature_card(
            "Upload dataset",
            "Load a larger CSV dataset using the required "
            "organism, antibiotic, and susceptibility fields.",
        )

    with overview_three:
        render_feature_card(
            "Surveillance report",
            "Use the report page to review and download "
            "descriptive surveillance summaries.",
        )

    st.divider()

    organism_summary = calculate_summary(
        dataframe,
        "organism",
    )

    antibiotic_summary = calculate_summary(
        dataframe,
        "antibiotic",
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Resistance by organism")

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

        style_chart(
            organism_chart
        )

        st.plotly_chart(
            organism_chart,
            use_container_width=True,
        )

    with right:
        st.subheader("Resistance by antibiotic")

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

        style_chart(
            antibiotic_chart
        )

        st.plotly_chart(
            antibiotic_chart,
            use_container_width=True,
        )

    st.divider()

    st.subheader("Additional surveillance overview")

    trend_column, alert_column = (
        st.columns(2)
    )

    with trend_column:
        st.subheader("Resistance trend")

        if "date" not in dataframe.columns:
            st.info(
                "Add a date column to display the "
                "resistance trend."
            )
        else:
            trend_data = dataframe.dropna(
                subset=["date"]
            ).copy()

            if trend_data.empty:
                st.info(
                    "No usable date values are available."
                )
            else:
                trend_data["period"] = (
                    trend_data["date"]
                    .dt.to_period("M")
                    .astype(str)
                )

                trend_summary = (
                    trend_data
                    .groupby("period")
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

                trend_summary["resistance_rate"] = (
                    trend_summary["resistant_results"]
                    / trend_summary["total_results"]
                )

                trend_chart = px.line(
                    trend_summary,
                    x="period",
                    y="resistance_rate",
                    markers=True,
                    labels={
                        "period": "Period",
                        "resistance_rate": (
                            "Resistance rate"
                        ),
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

                style_chart(
                    trend_chart,
                    height=340,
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
                "No high-priority resistance alert."
            )

        st.info(
            f"{metrics['organism_count']} organisms and "
            f"{metrics['antibiotic_count']} antibiotics "
            "are represented."
        )

    st.divider()

    st.subheader("Dataset coverage")

    coverage_one, coverage_two, coverage_three = (
        st.columns(3)
    )

    with coverage_one:
        st.metric(
            "Organisms",
            metrics["organism_count"],
        )

    with coverage_two:
        st.metric(
            "Antibiotics",
            metrics["antibiotic_count"],
        )

    with coverage_three:
        st.metric(
            "Dataset rows",
            metrics["total_results"],
        )

    render_disclaimer()
    render_footer()


def render_dataset_page(dataframe):
    render_header(
        "Dataset Status",
        "Review and upload antimicrobial-resistance datasets.",
    )

    metrics = calculate_metrics(
        dataframe
    )

    first, second, third = st.columns(3)

    with first:
        st.metric(
            "Rows",
            metrics["total_results"],
        )

    with second:
        st.metric(
            "Organisms",
            metrics["organism_count"],
        )

    with third:
        st.metric(
            "Antibiotics",
            metrics["antibiotic_count"],
        )

    st.subheader("Active dataset")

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

    st.subheader("Upload dataset")

    uploaded_file = st.file_uploader(
        "Choose a CSV file",
        type=["csv"],
        help=(
            "Required columns: organism, antibiotic, "
            "susceptibility."
        ),
    )

    if uploaded_file is not None:
        try:
            uploaded_data = pd.read_csv(
                uploaded_file
            )

            uploaded_data = prepare_data(
                uploaded_data
            )

            st.session_state[
                "uploaded_dataset"
            ] = uploaded_data

            st.success(
                "The uploaded dataset passed validation."
            )

            st.dataframe(
                uploaded_data,
                use_container_width=True,
                hide_index=True,
            )

        except Exception as error:
            st.error(
                "The uploaded file could not be used."
            )
            st.exception(error)

    st.divider()

    st.subheader("Required CSV columns")

    st.code(
        "organism\n"
        "antibiotic\n"
        "susceptibility",
        language="text",
    )

    st.subheader("Optional CSV columns")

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


def render_navigation():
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

    selected = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Dataset status",
            "Patient Case",
            "Resistance Risk",
            "Data Quality",
            "Alerts",
            "AMR Analytics",
            "Surveillance Report",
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

    return selected


try:
    if "uploaded_dataset" in st.session_state:
        active_data = st.session_state[
            "uploaded_dataset"
        ]
    else:
        active_data = load_dataset()

except Exception as error:
    st.error(
        "The dashboard could not load the dataset."
    )
    st.exception(error)
    st.stop()


selected_page = render_navigation()


if selected_page == "Dashboard":
    render_dashboard(
        active_data
    )

elif selected_page == "Dataset status":
    render_dataset_page(
        active_data
    )

else:
    st.info(
        "The selected page remains available in the "
        "pages folder. Use the page navigation when it is "
        "enabled in your Streamlit configuration."
    )