import sqlite3
from pathlib import Path
import pandas as pd
import urllib.request
from scripts.data_cleaning import clean_data
# Anchor paths to the project root (this file lives in scripts/)
BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = Path(__file__).resolve().parent / "fraud_oracle.csv"
DATASET_URL = "https://github.com/ahmedpop1/Fraud-Detection/releases/download/data-v1/fraud_oracle.csv"
DB_PATH = BASE_DIR / "app.db"

# Map the raw CSV column names to our snake_case names
RENAME = {
    "Month": "month", "WeekOfMonth": "week_of_month", "DayOfWeek": "day_of_week",
    "Make": "make", "AccidentArea": "accident_area",
    "DayOfWeekClaimed": "day_of_week_claimed", "MonthClaimed": "month_claimed",
    "WeekOfMonthClaimed": "week_of_month_claimed", "Sex": "sex",
    "MaritalStatus": "marital_status", "Age": "age", "Fault": "fault",
    "PolicyType": "policy_type", "VehicleCategory": "vehicle_category",
    "VehiclePrice": "vehicle_price", "FraudFound_P": "fraud_found",
    "PolicyNumber": "claim_id", "RepNumber": "rep_number",
    "Deductible": "deductible", "DriverRating": "driver_rating",
    "Days_Policy_Accident": "days_policy_accident",
    "Days_Policy_Claim": "days_policy_claim",
    "PastNumberOfClaims": "past_number_of_claims",
    "AgeOfVehicle": "age_of_vehicle", "AgeOfPolicyHolder": "age_of_policyholder",
    "PoliceReportFiled": "police_report_filed", "WitnessPresent": "witness_present",
    "AgentType": "agent_type", "NumberOfSuppliments": "number_of_suppliments",
    "AddressChange_Claim": "address_change_claim", "NumberOfCars": "number_of_cars",
    "Year": "year", "BasePolicy": "base_policy",
}

SCHEMA = """
DROP TABLE IF EXISTS vehicles;
DROP TABLE IF EXISTS customers;
DROP TABLE IF EXISTS policies;
DROP TABLE IF EXISTS incidents;
DROP TABLE IF EXISTS claims;
DROP TABLE IF EXISTS makes;

CREATE TABLE makes (
    make_id    INTEGER PRIMARY KEY,
    make_name  TEXT NOT NULL UNIQUE
);
CREATE TABLE claims (
    claim_id               INTEGER PRIMARY KEY,
    fraud_found            INTEGER NOT NULL,
    month_claimed          TEXT,
    day_of_week_claimed    TEXT,
    week_of_month_claimed  INTEGER,
    past_number_of_claims  TEXT,
    number_of_suppliments  TEXT
);
CREATE TABLE customers (
    claim_id             INTEGER PRIMARY KEY,
    sex                  TEXT,
    marital_status       TEXT,
    age                  INTEGER,
    age_of_policyholder  TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims (claim_id)
);
CREATE TABLE policies (
    claim_id              INTEGER PRIMARY KEY,
    policy_type           TEXT,
    base_policy           TEXT,
    deductible            INTEGER,
    driver_rating         INTEGER,
    agent_type            TEXT,
    rep_number            INTEGER,
    number_of_cars        TEXT,
    address_change_claim  TEXT,
    days_policy_accident  TEXT,
    days_policy_claim     TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims (claim_id)
);
CREATE TABLE vehicles (
    claim_id          INTEGER PRIMARY KEY,
    make_id           INTEGER,
    vehicle_category  TEXT,
    vehicle_price     TEXT,
    age_of_vehicle    TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims (claim_id),
    FOREIGN KEY (make_id)  REFERENCES makes (make_id)
);
CREATE TABLE incidents (
    claim_id             INTEGER PRIMARY KEY,
    accident_area        TEXT,
    fault                TEXT,
    month                TEXT,
    week_of_month        INTEGER,
    day_of_week          TEXT,
    year                 INTEGER,
    police_report_filed  TEXT,
    witness_present      TEXT,
    FOREIGN KEY (claim_id) REFERENCES claims (claim_id)
);
CREATE VIEW IF NOT EXISTS make_claims AS
SELECT c.claim_id, c.fraud_found, m.make_name
FROM claims   c
JOIN vehicles v ON c.claim_id = v.claim_id
JOIN makes    m ON v.make_id  = m.make_id;
"""
def ensure_dataset(csv_path=CSV_PATH):
    """Download the dataset CSV from the GitHub release if it's missing."""
    if csv_path.exists():
        return
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        urllib.request.urlretrieve(DATASET_URL, csv_path)
    except Exception:
        # download failed (delete any half-downloaded (broken) file)
        if csv_path.exists():
            csv_path.unlink()

def build_database(df, db_path=DB_PATH):
    """Build app.db from a DataFrame and return the db path."""
    df = df.copy()
    # Make sure columns are our snake_case names
    if "PolicyNumber" in df.columns:
        df = df.rename(columns=RENAME)

    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)  # drop + recreate all tables

    # makes lookup: one row per unique make, with its own id
    makes = df[["make"]].drop_duplicates().reset_index(drop=True)
    makes.insert(0, "make_id", range(1, len(makes) + 1))
    makes = makes.rename(columns={"make": "make_name"})
    makes.to_sql("makes", conn, if_exists="append", index=False)

    # attach make_id back onto each row
    make_to_id = dict(zip(makes["make_name"], makes["make_id"]))
    df["make_id"] = df["make"].map(make_to_id)

    # fill each table (parent 'claims' before the children)
    df[["claim_id", "fraud_found", "month_claimed", "day_of_week_claimed",
        "week_of_month_claimed", "past_number_of_claims",
        "number_of_suppliments"]].to_sql("claims", conn, if_exists="append", index=False)

    df[["claim_id", "sex", "marital_status", "age",
        "age_of_policyholder"]].to_sql("customers", conn, if_exists="append", index=False)

    df[["claim_id", "policy_type", "base_policy", "deductible", "driver_rating",
        "agent_type", "rep_number", "number_of_cars", "address_change_claim",
        "days_policy_accident", "days_policy_claim"]].to_sql("policies", conn, if_exists="append", index=False)

    df[["claim_id", "make_id", "vehicle_category", "vehicle_price",
        "age_of_vehicle"]].to_sql("vehicles", conn, if_exists="append", index=False)

    df[["claim_id", "accident_area", "fault", "month", "week_of_month",
        "day_of_week", "year", "police_report_filed",
        "witness_present"]].to_sql("incidents", conn, if_exists="append", index=False)

    conn.commit()
    conn.close()
    return db_path
def ensure_database(db_path=DB_PATH):
    """Build the database on first run if it doesn't exist.
    Raises FileNotFoundError if the dataset CSV is missing."""
    if db_path.exists():
        return
    ensure_dataset()
    if not CSV_PATH.exists():
        raise FileNotFoundError(CSV_PATH)
    raw_df = pd.read_csv(CSV_PATH)
    clean_df = clean_data(raw_df)
    build_database(clean_df, db_path)
def run_query(sql, params=None, db_path=DB_PATH):
    """Run a SQL query against the database and return the result as a DataFrame."""
    with sqlite3.connect(db_path) as conn:
        return pd.read_sql_query(sql, conn, params=params)
if __name__ == "__main__":
    ensure_database()
    raw = pd.read_csv(CSV_PATH)
    print(f"app  created with {len(raw)} claims at: {DB_PATH}")