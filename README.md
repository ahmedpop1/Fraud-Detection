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

## Fraud-risk scoring (Risk Check)

The **Risk Check** page estimates the fraud risk of a single claim from six
factors. Each weight reflects how far that group's measured fraud rate sits
**above the overall ~6% baseline** — so an average claim scores ~0, and only
above-baseline factors add risk:

| Group fraud rate   | Points | Meaning             |
|--------------------|--------|---------------------|
| ≥ 9%               | 2      | strongly elevated   |
| 6–9%               | 1      | moderately elevated |
| < 6% (baseline)    | 0      | not elevated        |

**Points by factor** (measured fraud rate in brackets)

- **Fault:** Policy Holder 1 (7.9%) · Third Party 0 (0.9%)
- **Base policy:** All Perils 2 (10.2%) · Collision 1 (7.3%) · Liability 0 (0.7%)
- **Vehicle category:** Utility 2 (11.3%) · Sedan 1 (8.2%) · Sport 0 (1.6%)
- **Past number of claims:** none 1 (7.8%) · 1 → 1 (6.2%) · 2 to 4 → 0 (5.4%) · more than 4 → 0 (3.4%)
- **Age band:** 16–25 → 2 (9.7–14.8%) · 31–35 → 1 (6.4%) · all other bands → 0 (~5%)
- **Accident area:** Rural 1 (8.3%) · Urban 0 (5.7%)

The six points are summed (max 9) and mapped to a risk level:

| Total score | Risk level |
|-------------|------------|
| 0–3         | Low        |
| 4–5         | Medium     |
| 6–9         | High       |

**Validation.** Scoring all 15,420 claims, the measured fraud rate rises cleanly
across the bands — confirming the score genuinely separates risk:

| Band   | Share of claims | Fraud rate within |
|--------|-----------------|-------------------|
| Low    | 48%             | 2.1%              |
| Medium | 44%             | 8.1%              |
| High   | 8%              | 17.9%             |

The High band holds ~8% of claims (close to the ~6% overall fraud rate) yet
carries roughly 3× the baseline fraud rate.

**Notes**

- *Past claims is counter-intuitive:* claimants with no past claims show the
  highest fraud rate (7.8%) and those with 4+ the lowest (3.4%) — the weights
  follow the data, not intuition.
- *Young-age bands are small samples* (18–20 has only 15 claims), so their high
  rates are noisy, but the "younger = riskier" direction is consistent.

## How to run

1. Install dependencies: `pip install -r requirements.txt`
2. Build the database: `python -m scripts.database` (creates `app.db` from the CSV)
3. Launch the app: `streamlit run app.py`

## Deployed app

<!-- TODO: add the Streamlit Community Cloud public link before submission -->

## Files

- `app.py` — Streamlit dashboard (presentation layer)
- `scripts/database.py` — builds the SQLite database (`app.db`)
- `scripts/data_cleaning.py` — loads and cleans the raw CSV
- `scripts/analysis.py` — analysis functions and business logic
- `scripts/plots.py` — Seaborn / Matplotlib charts
- `scripts/risk.py` — fraud-risk scoring (Strategy pattern + RiskScorer)
- `scripts/texts.py` — centralized UI text
- `requirements.txt` — Python dependencies
