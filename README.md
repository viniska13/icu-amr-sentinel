<div align="center">

# 🧫 ICU-AMR Sentinel

### Turning hard-to-read antibiotic lab tables into charts, checks and reports anyone can understand

![Python](https://img.shields.io/badge/Python-3.10+-0f766e?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-14b8a6?style=for-the-badge&logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-34d399?style=for-the-badge&logo=scikitlearn&logoColor=white)
![Data](https://img.shields.io/badge/Data-Synthetic%20%2B%20WHO%20GLASS-0d9488?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Research%20Prototype-6ee7b7?style=for-the-badge)

### 🚀 [**Open the Live App**](YOUR_APP_URL)

</div>

---

## 🩺 The Problem

The ICU is where very sick patients stay, and **resistant infections are a serious worry there**.

Hospital labs test bacteria against antibiotics. Every test gives one result:

| Result | Meaning |
|:---:|---|
| 🟢 **S** | Susceptible: the antibiotic works |
| 🟡 **I** | Intermediate: it works only partly |
| 🔴 **R** | Resistant: the antibiotic does not work |

These results sit in large tables with hundreds of rows. **One row tells you about one patient. Counting across many patients shows which antibiotics are failing more often.** ICU-AMR Sentinel does that counting automatically once a data file is loaded.

---

## ✨ What It Does

| | Feature | What you get |
|:---:|---|---|
| 📊 | **Dashboard** | Resistance overview with filters and neon-style charts |
| 🧑‍⚕️ | **Patient Case** | Search a simulated patient and see their S / I / R results |
| ⚠️ | **Resistance Risk** | Which organism and antibiotic pairs show the highest resistance |
| ✅ | **Data Quality** | Checks for missing values, duplicates and invalid entries |
| 🚨 | **Alerts** | Simple demonstration threshold rules (30% and 50% resistance) |
| 📈 | **AMR Analytics** | Resistance by organism, antibiotic and ICU unit |
| 📝 | **Surveillance Report** | Downloadable summary report |
| 🌍 | **WHO GLASS** | Public country-level resistance data with its own filters, quality checks and report |
| 🤖 | **ML Models** | Random Forest and Logistic Regression compared on the synthetic data |

---

## 🗂️ Two Datasets, Kept Separate

| | 🧪 Synthetic ICU data | 🌍 WHO GLASS-derived data |
|---|---|---|
| **File** | `data/icu_lab_results.csv` | `data/who_glass_aggregated.csv` |
| **Size** | 270 lab results | 6,402 aggregate summary rows |
| **Covers** | 50 simulated patients, 10 organisms, 10 antibiotics, 5 ICU units | 71 countries/territories, 2017 to 2020, 8 organism categories |
| **Meaning of a row** | One simulated lab result | A country-level summary, not a patient |
| **Used by** | Dashboard and the original pages | The WHO GLASS page |

> 🔒 **Honest by design:** the synthetic data is made up for demonstration. The WHO data is aggregate, so it has no patients and no ICU units. The two are **never merged**, and the app never presents simulated patients as WHO facts.

---

## 🏗️ How It Works

```mermaid
flowchart LR
    A[(CSV files)] --> B[pandas]
    B --> C[Filters]
    C --> D[Resistance calculations]
    D --> E[Charts]
    D --> F[Quality checks]
    D --> G[Alerts]
    D --> H[Reports]
    B --> I[ML models]
```

**Four layers:** Streamlit interface → page screens → Python logic → CSV data.

<details>
<summary><b>📁 Project structure</b></summary>

```text
icu-amr-sentinel/
├── app.py                  # navigation, banner and theme
├── pages/                  # one file per screen
├── services/               # shared theme, analytics and ML code
├── data/                   # CSV datasets
├── requirements.txt
└── README.md
```

</details>

<details>
<summary><b>🧮 How resistance is calculated</b></summary>

- **Synthetic data:** resistance % = number of R results ÷ total results.
- **WHO data:** resistance % = resistant count ÷ interpretable AST count. The page also checks that the reported percentage matches the one calculated from the counts.

</details>

---

## ⚡ Run It Locally

```bash
git clone https://github.com/viniska13/icu-amr-sentinel.git
cd icu-amr-sentinel
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Then open `http://localhost:8501`.

---

## 🛡️ Responsible Use

- This is a **descriptive surveillance prototype**, not a validated clinical tool.
- It **does not prescribe antibiotics** and does not confirm outbreaks.
- The 30% and 50% alert thresholds are **demonstration rules**.
- ML results come from small synthetic data and are **for learning only**.
- It analyses loaded files and is **not real-time**.

---

## 🔭 Future Work

- [ ] Load de-identified lab exports with proper permission
- [ ] Clinical validation with hospital experts
- [ ] Login and security
- [ ] PDF reports

---

<div align="center">

**Built by YOUR NAME**

🧫 *Better tables. Clearer patterns. Smarter surveillance.* 🧫

[🚀 Open the Live App](YOUR_APP_URL)

</div>
