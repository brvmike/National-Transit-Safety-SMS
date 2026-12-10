# National Transit Worker Safety Risk SMS Dashboard

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25030056.svg)](https://doi.org/10.5281/zenodo.25030056)
![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)
![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)

**Author:** Chinonso Eziefule
**Live Interactive Demo:** [National Transit Worker Safety Risk Dashboard](https://national-transit-safety-sms.streamlit.app)
**Companion Industry Publication:** *"Using a data-driven framework to reduce transit worker fatalities"*, *Mass Transit* (2026)  
**Technical Documentation:** [`WHITEPAPER.pdf`](./WHITEPAPER.pdf)

---

## Executive Summary

Engineered in direct response to the **Federal Transit Administration’s (FTA) General Directive 24-1** and the **Public Transportation Agency Safety Plan (PTASP) Final Rule**, this open-source data engineering and machine learning framework transforms live web-streamed **National Transit Database (NTD)** records into actionable, predictive worker safety risk scores.

By combining **XGBoost** predictive modeling with **SHAP (SHapley Additive exPlanations)** explainable AI, the framework provides transit agencies, state safety oversight agencies (SSOAs), and transportation researchers with a modernized, cloud-scalable blueprint to proactively predict and mitigate transit worker fatalities, injuries, and assaults across the United States.

---

## System Architecture

This pipeline transitions public transit safety monitoring from legacy, manual spreadsheet risk matrices to an automated, cloud-backed Safety Management System (SMS) with clean separation of concerns:

1. **Automated Data Ingestion (`ingest_ntd_data.py`):** Connects directly to the FTA's public Socrata Open Data REST API to ingest 111,000+ historical NTD incident logs, dynamically joins transactional streams against local agency reference metadata, geocodes municipal targets via `pgeocode`, and loads a clean relational schema into **Microsoft Azure SQL Database**.
2. **Predictive & Explainability Engine (`train_risk_model.py`):** Trains an XGBoost Regressor on multi-year incident severity profiles to generate forward-looking risk scores and SHAP feature attributions across temporal, environmental, and operational variables.
3. **Executive Safety Dashboard (`app.py`):** Connects securely to the cloud database via **Streamlit** and **Plotly**, giving safety leadership an interactive interface for risk diagnostics and resource allocation.

---

## Key Features

- **Live REST API Ingestion:** Pulls enterprise-scale JSON payloads directly from the federal NTD gateway with explicit request constraints and connection timeouts.
- **Explainable AI (SHAP):** Replaces opaque "black-box" risk scores with dynamic waterfall visualizations pinpointing the operational drivers (e.g., worker fatigue, assault trends) behind an agency's risk score.
- **Longitudinal Trend Analysis:** Tracks 12-month trailing time-series performance to evaluate mitigation effectiveness and seasonal anomalies.
- **National Peer Benchmarking:** Contextualizes local agency risk against national federal aggregates to support targeted safety interventions and DOT grant justifications.
- **Defensive Data Auditing:** Applies explicit numeric coercion (`pd.to_numeric`) to shield downstream ML pipelines from public API schema drift or malformed values.

---

## Technical Stack

- **Language:** Python 3.10+
- **Data Ingestion:** `requests` (Socrata Open Data REST API)
- **Predictive Modeling & XAI:** `xgboost`, `scikit-learn`, `shap`
- **Data Engineering (ETL):** `pandas`, `numpy`, `pgeocode`, `SQLAlchemy`
- **Database:** Microsoft Azure SQL (via `pyodbc`)
- **Visualization & UI:** `streamlit`, `plotly`
- **Alerting Integrations:** Twilio API, Azure Logic Apps

---

## Repository Structure

```text
├── app.py                              # Main Streamlit Executive Dashboard
├── ingest_ntd_data.py                  # Automated Live NTD API Ingestion & ETL Pipeline
├── train_risk_model.py                 # XGBoost Training & SHAP Explainability Engine
├── WHITEPAPER.pdf                      # Technical Architecture & Policy White Paper (FTA Directive 24-1)
├── CITATION.cff                        # Machine-Readable Software Citation Metadata
├── requirements.txt                    # Python Dependencies
├── LICENSE                             # MIT License
└── data/                               # Isolated Reference Directory
    └── 2024_Agency_Information.csv     # Local Static Master Reference Metadata
```

---

## Federal Compliance & Industry Impact

This framework demonstrates a transparent, repeatable architecture enabling mid-to-large U.S. transit agencies to align with federal data-driven Safety Management System (SMS) mandates without requiring dedicated internal machine learning infrastructure.

---

## Local Installation & Execution

### 1. Clone the Repository
```bash
git clone [https://github.com/brvmike/National-Transit-Safety-SMS.git](https://github.com/brvmike/National-Transit-Safety-SMS.git)
cd National-Transit-Safety-SMS
```

### 2. Configure Local Reference Data
The pipeline streams live incident logs from the federal NTD API and anchors them geographically using the annual agency metadata table:
1. Create a `data/` directory in the project root.
2. Download the **2024 Annual Database Agency Information** CSV from the FTA National Transit Database.
3. Save the file as `data/2024_Agency_Information.csv`.

### 3. Install Dependencies
Ensure **Python 3.10 or higher** is installed, then run:
```bash
pip install -r requirements.txt
```

### 4. Configure Azure SQL Credentials
Update the Azure SQL connection block in `ingest_ntd_data.py`, `train_risk_model.py`, and `app.py` with your active server credentials *(recommended: load via environment variables rather than committing credentials to source control)*:
```python
server = 'your-transit-server.database.windows.net'
database = 'TransitSafetyDB'
username = 'your_username'
password = 'your_password'
```

### 5. Run the Ingestion Pipeline & Model Training
```bash
python ingest_ntd_data.py
python train_risk_model.py
```

### 6. Launch the Dashboard
```bash
streamlit run app.py
```

---

## Citation

If you reference this framework, codebase, or accompanying technical white paper in research, agency benchmarking, or policy work, please use the **"Cite this repository"** button on GitHub or cite as:

> Eziefule, C. (2026). *National Transit Worker Safety Risk SMS Dashboard: An Open-Source Explainable AI Framework for FTA General Directive 24-1* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25030056

## License

This project is released under the [MIT License](./LICENSE).
