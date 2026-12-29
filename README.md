# Insurance Claims Analytics & Fraud Risk Assessment

Motor-insurance claims analytics and fraud-risk dashboard.
University of Warsaw — Python & SQL individual project (Ahmed Hassan, 500496).

## Repository

https://github.com/ahmedpop1/Fraud-Detection

## Dataset

Vehicle Insurance Claim Fraud Detection (Kaggle):
https://www.kaggle.com/datasets/shivamb/vehicle-claim-fraud-detection

Download `fraud_oracle.csv` from the link above and place it in the `scripts/` folder
(next to `database.py`). The dataset is **not** included in this archive (code only).

## How to run

1. Install dependencies: `pip install -r requirements.txt`
2. Build the database: `python scripts/database.py` (creates `app.db` from the CSV)
3. Launch the app: `streamlit run app.py`

## Deployed app

<!-- TODO: add the Streamlit Community Cloud public link before submission -->

## Files

- `app.py` — Streamlit dashboard (presentation layer)
- `scripts/database.py` — builds the SQLite database (`app.db`)
- `scripts/data_cleaning.py` — loads and cleans the raw CSV
- `scripts/analysis.py` — analysis functions and business logic
- `scripts/plots.py` — Seaborn / Matplotlib charts
- `requirements.txt` — Python dependencies
