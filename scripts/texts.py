"""Centralized UI text for the app. Keep wording here so app.py stays clean."""

# Page / headings
PAGE_TITLE = "Insurance Fraud Risk"
APP_TITLE = "Insurance Claims & Fraud Risk"

# Dataset
DATASET_URL = "https://www.kaggle.com/datasets/shivamb/vehicle-claim-fraud-detection"


def dataset_missing(csv_name):
    """Error message shown when the dataset CSV is not found."""
    return (
        f"Dataset '{csv_name}' is missing from the scripts/ folder.\n\n"
        f"Download it from Kaggle: {DATASET_URL}\n\n"
        "Place it in the scripts/ folder, then reload the page."
    )
# Status messages
BUILDING_DB = "Building the database for the first time..."


def db_ready(db_name):
    """Success message shown once the database is available."""
    return f"Database ready: {db_name}"

# Tabs
TAB_LABELS = ["Overview", "Fraud drivers", "Distributions", "Trends","Risk Check"]

# Overview KPIs
KPI_TOTAL = "Total claims"
KPI_FRAUD = "Fraudulent claims"
KPI_RATE = "Fraud rate"
KPI_MAKES = "Car makes"
OVERVIEW_CAPTION = (
    "Historical motor-insurance claims (1994–1996). Fraud is rare (~6%), so the "
    "dashboard focuses on where it concentrates above that baseline."
)

# Temporary tab placeholders (removed as charts are added)
PLACEHOLDER_DRIVERS = "Fraud-rate charts will go here (by fault, vehicle category, base policy, area, make)."
PLACEHOLDER_DIST = "Distribution charts will go here (age, overall fraud vs genuine)."
PLACEHOLDER_TRENDS = "Trend charts will go here (fraud rate by month)."
# Chart titles
CHART_FAULT = "Fraud rate by fault"
NAV_LABEL = "Go to"


CHART_VEHICLE = "Fraud rate by vehicle category"
CHART_BASE_POLICY = "Fraud rate by base policy" 
CHART_AREA = "Fraud rate by accident area"  
CHART_MAKE = "Fraud rate by make"
CHART_PAST_CLAIMS = "Fraud rate by past number of claims"
CHART_AGE_BAND = "Fraud rate by policyholder age"
CHART_HEATMAP = "Fraud rate: fault × vehicle category"
CHART_COUNTS = "Claims by base policy (fraud vs genuine)"
CHART_AGE_HIST = "Age distribution (fraud vs genuine)"
CHART_FRAUD_GENUINE = "Overall fraud vs genuine"
CHART_MONTH = "Fraud rate by month"
# Risk Check page
RISK_TITLE = "Assess a single claim"
RISK_CAPTION = "Pick the claim details below and get an estimated fraud-risk level."
RISK_BUTTON = "Assess risk"