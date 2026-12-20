import sqlite3
from pathlib import Path


PROJECT_FOLDER = Path(__file__).resolve().parent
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


def main():
    if not DATABASE_PATH.exists():
        print("Database does not exist:")
        print(DATABASE_PATH)
        return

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

    print("Database:", DATABASE_PATH)
    print("Tables:")

    for table in sorted(tables):
        print(f"  - {table}")

    missing_tables = EXPECTED_TABLES - tables

    if missing_tables:
        print("Missing tables:")

        for table in sorted(missing_tables):
            print(f"  - {table}")
    else:
        print("All expected tables exist.")

    if "laboratory_results" in tables:
        laboratory_count = connection.execute(
            "SELECT COUNT(*) FROM laboratory_results"
        ).fetchone()[0]

        print("Laboratory records:", laboratory_count)

    if "patient_cases" in tables:
        patient_case_count = connection.execute(
            "SELECT COUNT(*) FROM patient_cases"
        ).fetchone()[0]

        print("Patient cases:", patient_case_count)

    if "prescriptions" in tables:
        prescription_count = connection.execute(
            "SELECT COUNT(*) FROM prescriptions"
        ).fetchone()[0]

        print("Prescriptions:", prescription_count)

    if "antibiotic_reference" in tables:
        antibiotic_count = connection.execute(
            "SELECT COUNT(*) FROM antibiotic_reference"
        ).fetchone()[0]

        print("Antibiotic reference records:", antibiotic_count)

    connection.close()


if __name__ == "__main__":
    main()