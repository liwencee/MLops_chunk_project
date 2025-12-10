# data_pipeline/ingest.py
import pandas as pd
import os

RAW_PATH = os.getenv("RAW_DATA_PATH", "./data/raw.csv")
PROCESSED_PATH = os.getenv("PROCESSED_PATH", "./data/processed.csv")


def load_raw(path=RAW_PATH):
    df = pd.read_csv(path)
    return df


def preprocess(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    # basic cleaning for Telco churn style dataset
    if "customerID" in df.columns:
        df = df.drop(columns=["customerID"])
    df.fillna(method="ffill", inplace=True)

    # convert TotalCharges to numeric if exists
    if "TotalCharges" in df.columns:
        df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce").fillna(0)

    if "Churn" in df.columns:
        df["Churn"] = df["Churn"].map({"Yes": 1, "No": 0})
    return df


def save_processed(df: pd.DataFrame, path=PROCESSED_PATH):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    df.to_csv(path, index=False)


if __name__ == "__main__":
    df = load_raw()
    df = preprocess(df)
    save_processed(df)
    print("Saved processed to", PROCESSED_PATH)
