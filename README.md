# ICU-AMR Sentinel

ICU-AMR Sentinel is a prototype antimicrobial-resistance surveillance and clinical decision-support application for professional review.

It provides laboratory surveillance summaries, resistance-risk estimation, data-quality validation, alerts, analytics, and downloadable reports.

## Important safety notice

This application is a prototype.

It does not:

- Diagnose infection.
- Prescribe antibiotics.
- Replace microbiology results.
- Replace clinician judgement.
- Replace antimicrobial-stewardship review.
- Replace local hospital guidelines.
- Replace infection-prevention procedures.

All outputs must be reviewed by qualified healthcare and microbiology professionals.

## Features

The application includes:

- ICU surveillance dashboard.
- Patient case entry.
- Laboratory and prescription records.
- Prototype resistance-risk estimator.
- Data-quality validation.
- Surveillance alerts.
- AMR analytics.
- Downloadable surveillance reports.
- Application logging.
- Automated tests.

## Application pages

1. Overview
2. Patient Case
3. Resistance Risk
4. Data Quality
5. Alerts
6. AMR Analytics
7. Surveillance Report

## Project structure

```text
icu-amr-sentinel/
├── app.py
├── README.md
├── check_db.py
├── data/
│   └── icu_lab_results.csv
├── database/
├── models/
│   ├── __init__.py
│   └── resistance_risk.py
├── pages/
│   ├── 1_Patient_Case.py
│   ├── 2_Resistance_Risk.py
│   ├── 3_Data_Quality.py
│   ├── 4_Alerts.py
│   ├── 5_AMR_Analytics.py
│   └── 6_Surveillance_Report.py
├── services/
│   ├── __init__.py
│   ├── app_logging.py
│   └── data_quality.py
├── tests/
│   ├── __init__.py
│   ├── test_resistance_risk.py
│   ├── test_data_quality.py
│   └── test_task6_hardening.py
├── logs/
│   └── application.log
├── task4_test_result.txt
├── task5_test_result.txt
└── task6_test_result.txt
```

## Requirements

Recommended environment:

- Windows, macOS, or Linux.
- Python 3.10 or newer.
- A Python virtual environment.
- Streamlit.
- Pandas.
- SQLite support through Python.

## Installation

Open PowerShell in the project directory:

```powershell
cd C:\Users\Owner\Desktop\icu-amr-sentinel
```

Create a virtual environment if one does not already exist:

```powershell
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Install required packages:

```powershell
python -m pip install --upgrade pip
pip install streamlit pandas
```

## Run the application

From the project directory, run:

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

Open:

```text
http://localhost:8501
```

## Run the database check

```powershell
.\venv\Scripts\python.exe .\check_db.py
```

This verifies database record counts.

## Run all tests

```powershell
.\venv\Scripts\python.exe -m unittest discover -s tests -p "test*.py" -v
```

A successful run ends with:

```text
OK
```

## Laboratory CSV format

The laboratory CSV must contain:

```text
organism
antibiotic
susceptibility
```

Allowed susceptibility values are:

```text
S
I
R
```

Meaning:

- `S`: Susceptible.
- `I`: Intermediate.
- `R`: Resistant.

Example:

```csv
organism,antibiotic,susceptibility
E. coli,Ceftriaxone,R
Klebsiella pneumoniae,Meropenem,S
Pseudomonas aeruginosa,Ciprofloxacin,I
```

## Data-quality validation

The application checks:

- Required columns.
- Empty datasets.
- Missing values.
- Blank values.
- Invalid susceptibility values.
- Duplicate records.
- Resistance-rate bounds.
- Organism counts.
- Antibiotic counts.

Validation should be reviewed before relying on analytics or alerts.

## Prototype resistance-risk estimator

The Resistance Risk page uses local surveillance data to calculate a prototype estimate from:

- Organism resistance rate.
- Antibiotic resistance rate.
- Organism-antibiotic pair rate.
- Recent antibiotic exposure.
- Previous resistant isolate.

This is not a clinically validated prediction model.

Small datasets can produce unstable or misleading estimates. The risk score must not be used as an independent treatment decision.

## Alerts

The Alerts page identifies:

- Resistant laboratory results.
- High-rate organism-antibiotic pairs.
- Duplicate records.
- Elevated overall resistance rates.

Alerts require professional review and laboratory confirmation.

## Reports

The Surveillance Report page provides:

- A text surveillance report.
- An organism summary CSV.
- An antibiotic summary CSV.

Reports should be reviewed by microbiology, infection-prevention, and antimicrobial-stewardship personnel before formal use.

## Logging

Application logs are written to:

```text
logs/application.log
```

Logs should contain operational events only.

Do not write the following to logs:

- Patient names.
- Patient identifiers.
- Clinical notes.
- Unnecessary health information.
- Passwords.
- Authentication tokens.
- Secrets.

## Production limitations

Before production use, the system would require:

- Clinical validation.
- Security review.
- Privacy review.
- Hospital governance approval.
- Authentication and authorization.
- Audit-trail design.
- Data-retention policy.
- Backup and recovery procedures.
- Larger validated datasets.
- Model-performance evaluation.
- Monitoring for data drift.
- Formal clinical safety assessment.

## Completed implementation tasks

```text
Task 1 — Dashboard
Task 2 — Patient Case
Task 3 — Resistance Risk
Task 4 — Automated model tests
Task 5 — Data quality validation
Task 6 — Application hardening
Task 7 — Data Quality page
Task 8 — Surveillance Alerts
Task 9 — AMR Analytics
Task 10 — Surveillance Report and exports
Task 11 — Final integration testing
Task 12 — Final documentation
```

## Final disclaimer

ICU-AMR Sentinel is a prototype for demonstration, education, and development.

It must not be used to independently diagnose, treat, or prescribe.

All outputs require qualified professional review.