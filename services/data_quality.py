from pathlib import Path

import pandas as pd


PROJECT_FOLDER = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_FOLDER / "data" / "icu_lab_results.csv"

REQUIRED_COLUMNS = {
    "organism",
    "antibiotic",
    "susceptibility",
}

ALLOWED_SUSCEPTIBILITY_VALUES = {
    "S",
    "I",
    "R",
}


def load_raw_laboratory_data(csv_path=CSV_PATH):
    csv_path = Path(csv_path)

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Laboratory dataset not found: {csv_path}"
        )

    dataframe = pd.read_csv(csv_path)

    if dataframe.empty:
        raise ValueError(
            "Laboratory dataset is empty."
        )

    return dataframe


def validate_laboratory_data(dataframe):
    if not isinstance(dataframe, pd.DataFrame):
        raise TypeError(
            "Laboratory data must be a pandas DataFrame."
        )

    if dataframe.empty:
        raise ValueError(
            "Laboratory dataset is empty."
        )

    missing_columns = (
        REQUIRED_COLUMNS - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(sorted(missing_columns))
        )

    cleaned = dataframe.copy()

    for column in [
        "organism",
        "antibiotic",
        "susceptibility",
    ]:
        cleaned[column] = (
            cleaned[column]
            .astype("string")
            .str.strip()
        )

    missing_value_counts = (
        cleaned[
            [
                "organism",
                "antibiotic",
                "susceptibility",
            ]
        ]
        .isna()
        .sum()
    )

    missing_values = {
        column: int(count)
        for column, count in missing_value_counts.items()
        if count > 0
    }

    if missing_values:
        raise ValueError(
            "Missing required values: "
            + str(missing_values)
        )

    empty_value_counts = {}

    for column in [
        "organism",
        "antibiotic",
        "susceptibility",
    ]:
        empty_count = int(
            (
                cleaned[column]
                .astype(str)
                .str.len()
                == 0
            ).sum()
        )

        if empty_count > 0:
            empty_value_counts[column] = empty_count

    if empty_value_counts:
        raise ValueError(
            "Blank required values: "
            + str(empty_value_counts)
        )

    cleaned["susceptibility"] = (
        cleaned["susceptibility"]
        .str.upper()
    )

    observed_values = set(
        cleaned["susceptibility"].unique()
    )

    invalid_values = (
        observed_values
        - ALLOWED_SUSCEPTIBILITY_VALUES
    )

    if invalid_values:
        raise ValueError(
            "Invalid susceptibility values: "
            + ", ".join(sorted(invalid_values))
            + ". Allowed values are S, I, and R."
        )

    duplicate_count = int(
        cleaned.duplicated(
            subset=[
                "organism",
                "antibiotic",
                "susceptibility",
            ]
        ).sum()
    )

    resistance_labels = (
        cleaned["susceptibility"] == "R"
    ).astype(int)

    if not resistance_labels.isin([0, 1]).all():
        raise ValueError(
            "Resistance labels must be 0 or 1."
        )

    resistance_rate = float(
        resistance_labels.mean()
    )

    if not 0.0 <= resistance_rate <= 1.0:
        raise ValueError(
            "Resistance rate must be between 0 and 1."
        )

    return {
        "valid": True,
        "row_count": int(len(cleaned)),
        "column_count": int(len(cleaned.columns)),
        "duplicate_count": duplicate_count,
        "resistant_count": int(
            resistance_labels.sum()
        ),
        "susceptible_count": int(
            (
                cleaned["susceptibility"] == "S"
            ).sum()
        ),
        "intermediate_count": int(
            (
                cleaned["susceptibility"] == "I"
            ).sum()
        ),
        "resistance_rate": resistance_rate,
        "organism_count": int(
            cleaned["organism"].nunique()
        ),
        "antibiotic_count": int(
            cleaned["antibiotic"].nunique()
        ),
    }


def validate_laboratory_csv(csv_path=CSV_PATH):
    dataframe = load_raw_laboratory_data(csv_path)
    return validate_laboratory_data(dataframe)