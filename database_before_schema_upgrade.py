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
            SUM(
                CASE
                    WHEN susceptibility = 'R'
                    THEN 1
                    ELSE 0
                END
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



if __name__ == "__main__":
    create_tables()
    print(f"Database created at: {DATABASE_PATH}")