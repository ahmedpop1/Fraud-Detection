import numpy as np


def clean_data(df):
    """Take the raw DataFrame and return a cleaned copy."""
    df = df.copy()
    # AgeOfPolicyHolder = "16 to 17"
    df.loc[df["Age"] == 0, "Age"] = 16
    for col in ["MonthClaimed", "DayOfWeekClaimed"]:
        df.loc[df[col] == "0", col] = np.nan
    return df