from pathlib import Path

import pandas as pd


PROJECT_FOLDER = Path(__file__).resolve().parents[1]
CSV_PATH = PROJECT_FOLDER / "data" / "icu_lab_results.csv"


REQUIRED_COLUMNS = {
    "organism",
    "antibiotic",
    "susceptibility",
}


def load_training_data():
    if not CSV_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {CSV_PATH}"
        )

    dataframe = pd.read_csv(CSV_PATH)

    missing_columns = (
        REQUIRED_COLUMNS - set(dataframe.columns)
    )

    if missing_columns:
        raise ValueError(
            "Missing columns: "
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

    dataframe["is_resistant"] = (
        dataframe["susceptibility"] == "R"
    ).astype(int)

    return dataframe


def calculate_global_resistance_rate(dataframe):
    if dataframe.empty:
        return 0.0

    return float(dataframe["is_resistant"].mean())


def calculate_pair_resistance_rate(
    dataframe,
    organism,
    antibiotic,
):
    filtered = dataframe[
        (dataframe["organism"] == organism)
        & (dataframe["antibiotic"] == antibiotic)
    ]

    if filtered.empty:
        return None

    return float(filtered["is_resistant"].mean())


def calculate_organism_resistance_rate(
    dataframe,
    organism,
):
    filtered = dataframe[
        dataframe["organism"] == organism
    ]

    if filtered.empty:
        return None

    return float(filtered["is_resistant"].mean())


def calculate_antibiotic_resistance_rate(
    dataframe,
    antibiotic,
):
    filtered = dataframe[
        dataframe["antibiotic"] == antibiotic
    ]

    if filtered.empty:
        return None

    return float(filtered["is_resistant"].mean())


def estimate_resistance_risk(
    organism,
    antibiotic,
    recent_antibiotic_exposure=False,
    previous_resistant_isolate=False,
):
    dataframe = load_training_data()

    global_rate = calculate_global_resistance_rate(
        dataframe
    )

    pair_rate = calculate_pair_resistance_rate(
        dataframe,
        organism,
        antibiotic,
    )

    organism_rate = calculate_organism_resistance_rate(
        dataframe,
        organism,
    )

    antibiotic_rate = calculate_antibiotic_resistance_rate(
        dataframe,
        antibiotic,
    )

    evidence_rates = [
        rate
        for rate in [
            pair_rate,
            organism_rate,
            antibiotic_rate,
        ]
        if rate is not None
    ]

    if evidence_rates:
        base_rate = sum(evidence_rates) / len(
            evidence_rates
        )
    else:
        base_rate = global_rate

    risk_score = base_rate
    reasons = []

    if pair_rate is not None:
        reasons.append(
            f"Organism-antibiotic resistance rate: "
            f"{pair_rate:.0%}"
        )

    if organism_rate is not None:
        reasons.append(
            f"Organism resistance rate: "
            f"{organism_rate:.0%}"
        )

    if antibiotic_rate is not None:
        reasons.append(
            f"Antibiotic resistance rate: "
            f"{antibiotic_rate:.0%}"
        )

    if recent_antibiotic_exposure:
        risk_score += 0.10
        reasons.append(
            "Recent antibiotic exposure increased "
            "the prototype risk score by 10 percentage points."
        )

    if previous_resistant_isolate:
        risk_score += 0.15
        reasons.append(
            "Previous resistant isolate increased "
            "the prototype risk score by 15 percentage points."
        )

    risk_score = max(0.0, min(1.0, risk_score))

    if risk_score >= 0.67:
        risk_level = "High"
    elif risk_score >= 0.34:
        risk_level = "Medium"
    else:
        risk_level = "Low"

    confidence = "Low"

    if pair_rate is not None:
        pair_count = len(
            dataframe[
                (dataframe["organism"] == organism)
                & (dataframe["antibiotic"] == antibiotic)
            ]
        )

        if pair_count >= 10:
            confidence = "Moderate"

    else:
        reasons.append(
            "No direct organism-antibiotic pair was found "
            "in the local dataset."
        )

    reasons.append(
        "This is a prototype estimate based on local "
        "surveillance data and is not a clinical prescription."
    )

    return {
        "risk_score": risk_score,
        "risk_percent": risk_score * 100,
        "risk_level": risk_level,
        "confidence": confidence,
        "global_rate": global_rate,
        "pair_rate": pair_rate,
        "organism_rate": organism_rate,
        "antibiotic_rate": antibiotic_rate,
        "sample_count": len(dataframe),
        "reasons": reasons,
    }