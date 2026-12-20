# ICU-AMR Sentinel

A Streamlit dashboard that turns antibiotic susceptibility (S / I / R) tables from ICU laboratories into charts, data-quality checks and downloadable reports.

**Live demo:** YOUR_APP_URL

## Why this project

Intensive care units treat very sick patients, and resistant infections are a serious worry there. Lab results sit in large tables that are hard to read. Reading one row tells you about one patient. Counting across many results shows which antibiotics are failing more often. This app does that counting once a data file is loaded.

S = the antibiotic works, I = it works only partly, R = resistant (it does not work).

## Features

- Dashboard with resistance overview and filters
- Patient Case search
- Resistance Risk view
- Data Quality checks (missing values, duplicates, invalid entries)
- Alerts using simple demonstration thresholds
- AMR Analytics by organism, antibiotic and ICU unit
- Surveillance Report download
- WHO GLASS page using aggregate public data
- ML Models page comparing Random Forest and Logistic Regression

## Datasets

| Dataset | File | Contents |
|---|---|---|
| Synthetic ICU data | data/icu_lab_results.csv | 270 simulated lab results, 50 simulated patients, 10 organisms, 10 antibiotics, 5 ICU units |
| WHO GLASS-derived data | data/who_glass_aggregated.csv | 6,402 aggregate summary rows, 71 countries/territories, 2017-2020, 8 organism categories |

The synthetic data is made up for demonstration. The WHO data is country-level aggregate data, not individual patients or ICU units. The two datasets are never merged.

## Architecture

CSV file -> pandas -> filters -> calculations -> charts, quality checks, alerts, reports -> optional ML models

- app.py: navigation, banner and theme
- pages/: one file per screen
- services/: shared theme, analytics and ML code
- data/: CSV files

## Run locally

1. Install Python 3.10 or newer.
2. Create a virtual environment: python -m venv venv
3. Activate it: venv\Scripts\activate
4. Install packages: pip install -r requirements.txt
5. Start the app: streamlit run app.py

## Future Scope

- This is a descriptive surveillance prototype. It is not a validated clinical tool.
- It does not prescribe antibiotics or confirm outbreaks.
- Alert thresholds (such as 30% and 50% resistance) are demonstration rules.
- ML results come from small synthetic data and are for learning only.
- It analyses loaded files and is not real-time.

## Future work

- Load de-identified lab exports with proper permission
- Clinical validation with hospital experts
- Login and security
- PDF reports

## Author

Viniska K S
