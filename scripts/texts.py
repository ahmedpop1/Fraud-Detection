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