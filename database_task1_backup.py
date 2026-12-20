import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd


PROJECT_FOLDER = Path(__file__).resolve().parent
DATABASE_FOLDER = PROJECT_FOLDER / "database"
DATABASE_PATH = DATABASE_FOLDER / "icu_amr_sentinel.db"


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


def get_connection():
    DATABASE_FOLDER.mkdir(exist_ok=True)

    connection = sqlite3.connect(
        DATABASE_PATH,
        check_same_thread=False,
    )

    connection.row_factory = sqlite3.Row

    return connection


def create_tables():
    connection = get_connection()

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS laboratory_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sample_id TEXT NOT NULL,
            patient_code TEXT NOT NULL,
            icu_unit TEXT NOT NULL,
            specimen_type TEXT NOT NULL,
            collection_date TEXT NOT NULL,
            report_date TEXT NOT NULL,
            organism TEXT NOT NULL,
            antibiotic TEXT NOT NULL,
            susceptibility TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (
                sample_id,
                organism,
                antibiotic
            )
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS alert_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT NOT NULL,
            priority TEXT NOT NULL,
            icu_unit TEXT NOT NULL,
            organism TEXT NOT NULL,
            antibiotic TEXT NOT NULL,
            sample_id TEXT NOT NULL,
            reason TEXT NOT NULL,
            review_status TEXT NOT NULL DEFAULT 'Open',
            reviewer_name TEXT,
            review_notes TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            reviewed_at TEXT
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS patient_cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT NOT NULL UNIQUE,
            patient_session_id TEXT NOT NULL,
            specimen_type TEXT NOT NULL,
            ward TEXT NOT NULL,
            organism TEXT,
            recent_antibiotic_exposure TEXT,
            previous_resistant_isolate INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS prescriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id TEXT NOT NULL,
            antibiotic TEXT NOT NULL,
            prescription_date TEXT NOT NULL,
            duration_days INTEGER,
            status TEXT NOT NULL DEFAULT 'Active',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (case_id) REFERENCES patient_cases(case_id)
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS antibiotic_reference (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            antibiotic TEXT NOT NULL UNIQUE,
            aware_category TEXT NOT NULL,
            restricted_status TEXT NOT NULL DEFAULT 'Standard',
            route TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS upload_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            rows_received INTEGER NOT NULL DEFAULT 0,
            rows_inserted INTEGER NOT NULL DEFAULT 0,
            rows_rejected INTEGER NOT NULL DEFAULT 0,
            upload_status TEXT NOT NULL,
            uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS federated_rounds (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            site_name TEXT NOT NULL,
            model_round INTEGER NOT NULL,
            local_record_count INTEGER NOT NULL DEFAULT 0,
            round_status TEXT NOT NULL,
            synchronization_time TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS simulation_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            scenario_name TEXT NOT NULL,
            projected_resistance_rate REAL,
            projected_mismatch_rate REAL,
            projected_antibiotic_use REAL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()
    connection.close()


def validate_dataframe(dataframe):
    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in dataframe.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    data = dataframe.copy()

    data["collection_date"] = pd.to_datetime(
        data["collection_date"],
        errors="coerce",
    )

    data["report_date"] = pd.to_datetime(
        data["report_date"],
        errors="coerce",
    )

    if data["collection_date"].isna().any():
        raise ValueError(
            "One or more collection dates are invalid."
        )

    if data["report_date"].isna().any():
        raise ValueError(
            "One or more report dates are invalid."
        )

    data["susceptibility"] = (
        data["susceptibility"]
        .astype(str)
        .str.upper()
        .str.strip()
    )

    invalid_values = sorted(
        set(data["susceptibility"])
        - {"S", "I", "R"}
    )

    if invalid_values:
        raise ValueError(
            "Invalid susceptibility value(s): "
            + ", ".join(invalid_values)
        )

    return data


def save_laboratory_results(dataframe):
    create_tables()

    data = validate_dataframe(dataframe)
    connection = get_connection()

    inserted_count = 0

    for _, row in data.iterrows():
        cursor = connection.execute(
            """
            INSERT OR IGNORE INTO laboratory_results (
                sample_id,
                patient_code,
                icu_unit,
                specimen_type,
                collection_date,
                report_date,
                organism,
                antibiotic,
                susceptibility
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(row["sample_id"]),
                str(row["patient_code"]),
                str(row["icu_unit"]),
                str(row["specimen_type"]),
                row["collection_date"].strftime("%Y-%m-%d"),
                row["report_date"].strftime("%Y-%m-%d"),
                str(row["organism"]),
                str(row["antibiotic"]),
                str(row["susceptibility"]),
            ),
        )

        inserted_count += cursor.rowcount

    connection.commit()
    connection.close()

    return inserted_count


def load_laboratory_results():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            sample_id,
            patient_code,
            icu_unit,
            specimen_type,
            collection_date,
            report_date,
            organism,
            antibiotic,
            susceptibility,
            created_at
        FROM laboratory_results
        ORDER BY collection_date DESC
        """,
        connection,
    )

    connection.close()

    return dataframe


def get_database_summary():
    create_tables()

    connection = get_connection()

    result = connection.execute(
        """
        SELECT
            COUNT(*) AS total_records,
            COUNT(DISTINCT icu_unit) AS total_icu_units,
            COUNT(DISTINCT organism) AS total_organisms,
            COALESCE(
                SUM(
                    CASE
                        WHEN susceptibility = 'R'
                        THEN 1
                        ELSE 0
                    END
                ),
                0
            ) AS resistant_records
        FROM laboratory_results
        """
    ).fetchone()

    connection.close()

    return dict(result)


def clear_laboratory_results():
    connection = get_connection()

    connection.execute(
        "DELETE FROM laboratory_results"
    )

    connection.commit()
    connection.close()


def save_alert_review(
    alert_type,
    priority,
    icu_unit,
    organism,
    antibiotic,
    sample_id,
    reason,
    review_status,
    reviewer_name,
    review_notes,
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO alert_reviews (
            alert_type,
            priority,
            icu_unit,
            organism,
            antibiotic,
            sample_id,
            reason,
            review_status,
            reviewer_name,
            review_notes,
            reviewed_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            alert_type,
            priority,
            icu_unit,
            organism,
            antibiotic,
            sample_id,
            reason,
            review_status,
            reviewer_name,
            review_notes,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        ),
    )

    connection.commit()
    connection.close()


def load_alert_reviews():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            alert_type,
            priority,
            icu_unit,
            organism,
            antibiotic,
            sample_id,
            reason,
            review_status,
            reviewer_name,
            review_notes,
            created_at,
            reviewed_at
        FROM alert_reviews
        ORDER BY created_at DESC
        """,
        connection,
    )

    connection.close()

    return dataframe


def save_patient_case(
    case_id,
    patient_session_id,
    specimen_type,
    ward,
    organism=None,
    recent_antibiotic_exposure=None,
    previous_resistant_isolate=False,
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT OR REPLACE INTO patient_cases (
            case_id,
            patient_session_id,
            specimen_type,
            ward,
            organism,
            recent_antibiotic_exposure,
            previous_resistant_isolate
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            case_id,
            patient_session_id,
            specimen_type,
            ward,
            organism,
            recent_antibiotic_exposure,
            int(previous_resistant_isolate),
        ),
    )

    connection.commit()
    connection.close()


def load_patient_cases():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            case_id,
            patient_session_id,
            specimen_type,
            ward,
            organism,
            recent_antibiotic_exposure,
            previous_resistant_isolate,
            created_at
        FROM patient_cases
        ORDER BY created_at DESC
        """,
        connection,
    )

    connection.close()

    return dataframe


def save_prescription(
    case_id,
    antibiotic,
    prescription_date,
    duration_days=None,
    status="Active",
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO prescriptions (
            case_id,
            antibiotic,
            prescription_date,
            duration_days,
            status
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            case_id,
            antibiotic,
            prescription_date,
            duration_days,
            status,
        ),
    )

    connection.commit()
    connection.close()


def load_prescriptions():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            case_id,
            antibiotic,
            prescription_date,
            duration_days,
            status,
            created_at
        FROM prescriptions
        ORDER BY prescription_date DESC
        """,
        connection,
    )

    connection.close()

    return dataframe


def seed_antibiotic_reference():
    create_tables()

    reference_data = [
        ("Amikacin", "Reserve", "Restricted", "IV"),
        ("Cefepime", "Watch", "Restricted", "IV"),
        ("Ceftriaxone", "Watch", "Standard", "IV"),
        ("Ciprofloxacin", "Watch", "Restricted", "Oral/IV"),
        ("Colistin", "Reserve", "Highly Restricted", "IV"),
        ("Meropenem", "Reserve", "Highly Restricted", "IV"),
        ("Nitrofurantoin", "Access", "Standard", "Oral"),
        ("Piperacillin-Tazobactam", "Watch", "Restricted", "IV"),
        ("Vancomycin", "Watch", "Restricted", "IV"),
    ]

    connection = get_connection()

    connection.executemany(
        """
        INSERT OR IGNORE INTO antibiotic_reference (
            antibiotic,
            aware_category,
            restricted_status,
            route
        )
        VALUES (?, ?, ?, ?)
        """,
        reference_data,
    )

    connection.commit()
    connection.close()


def load_antibiotic_reference():
    seed_antibiotic_reference()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            antibiotic,
            aware_category,
            restricted_status,
            route,
            created_at
        FROM antibiotic_reference
        ORDER BY antibiotic
        """,
        connection,
    )

    connection.close()

    return dataframe


def save_upload_history(
    filename,
    rows_received,
    rows_inserted,
    rows_rejected,
    upload_status,
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO upload_history (
            filename,
            rows_received,
            rows_inserted,
            rows_rejected,
            upload_status
        )
        VALUES (?, ?, ?, ?, ?)
        """,
        (
            filename,
            rows_received,
            rows_inserted,
            rows_rejected,
            upload_status,
        ),
    )

    connection.commit()
    connection.close()


def load_upload_history(limit=20):
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            filename,
            rows_received,
            rows_inserted,
            rows_rejected,
            upload_status,
            uploaded_at
        FROM upload_history
        ORDER BY uploaded_at DESC
        LIMIT ?
        """,
        connection,
        params=(limit,),
    )

    connection.close()

    return dataframe


def save_federated_round(
    site_name,
    model_round,
    local_record_count,
    round_status,
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO federated_rounds (
            site_name,
            model_round,
            local_record_count,
            round_status
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            site_name,
            model_round,
            local_record_count,
            round_status,
        ),
    )

    connection.commit()
    connection.close()


def load_federated_rounds():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            site_name,
            model_round,
            local_record_count,
            round_status,
            synchronization_time
        FROM federated_rounds
        ORDER BY model_round DESC, site_name
        """,
        connection,
    )

    connection.close()

    return dataframe


def save_simulation_run(
    scenario_name,
    projected_resistance_rate,
    projected_mismatch_rate,
    projected_antibiotic_use,
):
    create_tables()

    connection = get_connection()

    connection.execute(
        """
        INSERT INTO simulation_runs (
            scenario_name,
            projected_resistance_rate,
            projected_mismatch_rate,
            projected_antibiotic_use
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            scenario_name,
            projected_resistance_rate,
            projected_mismatch_rate,
            projected_antibiotic_use,
        ),
    )

    connection.commit()
    connection.close()


def load_simulation_runs():
    create_tables()

    connection = get_connection()

    dataframe = pd.read_sql_query(
        """
        SELECT
            id,
            scenario_name,
            projected_resistance_rate,
            projected_mismatch_rate,
            projected_antibiotic_use,
            created_at
        FROM simulation_runs
        ORDER BY created_at DESC
        """,
        connection,
    )

    connection.close()

    return dataframe


if __name__ == "__main__":
    create_tables()
    seed_antibiotic_reference()
    print(f"Database created at: {DATABASE_PATH}")