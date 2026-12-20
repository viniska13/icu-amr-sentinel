from pathlib import Path

import pandas as pd


PROJECT_FOLDER = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_FOLDER / "data" / "icu_lab_results.csv"


def load_dashboard_data():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {CSV_PATH}"
        )

    dataframe = pd.read_csv(CSV_PATH)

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
            "Dataset is missing columns: "
            + ", ".join(sorted(missing_columns))
        )

    dataframe = dataframe.copy()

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


def calculate_dashboard_metrics(dataframe):
    total_results = int(len(dataframe))

    resistant_results = int(
        dataframe["is_resistant"].sum()
    )

    resistance_rate = (
        resistant_results / total_results
        if total_results > 0
        else 0.0
    )

    organism_count = int(
        dataframe["organism"].nunique()
    )

    antibiotic_count = int(
        dataframe["antibiotic"].nunique()
    )

    duplicate_count = int(
        dataframe.duplicated(
            subset=[
                "organism",
                "antibiotic",
                "susceptibility",
            ]
        ).sum()
    )

    return {
        "total_results": total_results,
        "resistant_results": resistant_results,
        "resistance_rate": resistance_rate,
        "organism_count": organism_count,
        "antibiotic_count": antibiotic_count,
        "duplicate_count": duplicate_count,
    }


def resistance_by_organism(dataframe):
    result = (
        dataframe
        .groupby("organism", as_index=False)
        .agg(
            total_results=(
                "susceptibility",
                "count",
            ),
            resistant_results=(
                "is_resistant",
                "sum",
            ),
        )
    )

    result["resistance_rate"] = (
        result["resistant_results"]
        / result["total_results"]
    )

    return result.sort_values(
        "resistance_rate",
        ascending=False,
    )


def resistance_by_antibiotic(dataframe):
    result = (
        dataframe
        .groupby("antibiotic", as_index=False)
        .agg(
            total_results=(
                "susceptibility",
                "count",
            ),
            resistant_results=(
                "is_resistant",
                "sum",
            ),
        )
    )

    result["resistance_rate"] = (
        result["resistant_results"]
        / result["total_results"]
    )

    return result.sort_values(
        "resistance_rate",
        ascending=False,
    )


def resistance_by_unit(dataframe):
    if "icu_unit" not in dataframe.columns:
        return pd.DataFrame()

    result = (
        dataframe
        .groupby("icu_unit", as_index=False)
        .agg(
            total_results=(
                "susceptibility",
                "count",
            ),
            resistant_results=(
                "is_resistant",
                "sum",
            ),
        )
    )

    result["resistance_rate"] = (
        result["resistant_results"]
        / result["total_results"]
    )

    return result.sort_values(
        "resistance_rate",
        ascending=False,
    )


def create_time_summary(dataframe):
    if "date" not in dataframe.columns:
        return pd.DataFrame()

    usable = dataframe.dropna(
        subset=["date"]
    ).copy()

    if usable.empty:
        return pd.DataFrame()

    usable["period"] = (
        usable["date"]
        .dt.to_period("M")
        .astype(str)
    )

    result = (
        usable
        .groupby("period", as_index=False)
        .agg(
            total_results=(
                "susceptibility",
                "count",
            ),
            resistant_results=(
                "is_resistant",
                "sum",
            ),
        )
    )

    result["resistance_rate"] = (
        result["resistant_results"]
        / result["total_results"]
    )

    return result