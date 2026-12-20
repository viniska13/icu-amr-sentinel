import sqlite3
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parents[1]
DATABASE_PATH = (
    PROJECT_FOLDER
    / "database"
    / "icu_amr_sentinel.db"
)


EXPECTED_TABLES = {
    "laboratory_results",
    "alert_reviews",
    "patient_cases",
    "prescriptions",
    "antibiotic_reference",
    "upload_history",
    "federated_rounds",
    "simulation_runs",
}


def test_database_exists():
    assert DATABASE_PATH.exists()


def test_required_tables_exist():
    connection = sqlite3.connect(DATABASE_PATH)

    tables = {
        row[0]
        for row in connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            """
        ).fetchall()
    }

    connection.close()

    assert EXPECTED_TABLES.issubset(tables)


def test_original_laboratory_records_are_preserved():
    connection = sqlite3.connect(DATABASE_PATH)

    count = connection.execute(
        "SELECT COUNT(*) FROM laboratory_results"
    ).fetchone()[0]

    connection.close()

    assert count == 10