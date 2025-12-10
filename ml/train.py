# ml/train.py
import os
import json
import tempfile
import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow.tracking import MlflowClient
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import roc_auc_score, accuracy_score

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
PROCESSED_CSV = os.getenv("PROCESSED_PATH", "./data/processed.csv")
REGISTERED_MODEL_NAME = os.getenv("REGISTERED_MODEL_NAME", "churn-rf")
RANDOM_STATE = int(os.getenv("RANDOM_STATE", 42))

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)
client = MlflowClient(tracking_uri=MLFLOW_TRACKING_URI)

def ensure_registered_model(name):
    try:
        client.get_registered_model(name)
        print("Registered model exists:", name)
    except Exception:
        client.create_registered_model(name)
        print("Created registered model:", name)

def load_data(path):
    df = pd.read_csv(path)
    if "Churn" not in df.columns:
        raise RuntimeError("processed csv must include 'Churn'")
    return df

def build_preprocessor(df, target="Churn"):
    X = df.drop(columns=[target])
    num_cols = X.select_dtypes(include=["int64","float64"]).columns.tolist()
    cat_cols = X.select_dtypes(include=["object","category"]).columns.tolist()

    num_t = Pipeline([("imputer", SimpleImputer(strategy="median"))])
    cat_t = Pipeline([("imputer", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore", sparse=False))])

    pre = ColumnTransformer([("num", num_t, num_cols), ("cat", cat_t, cat_cols)])
    return pre

def train_and_log(df, model_name):
    X = df.drop(columns=["Churn"])
    y = df["Churn"]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)

    pre = build_preprocessor(df)
    clf = RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE)
    pipeline = Pipeline([("pre", pre), ("clf", clf)])

    ensure_registered_model(model_name)

    with mlflow.start_run() as run:
        pipeline.fit(X_train, y_train)
        probs = pipeline.predict_proba(X_test)[:,1]
        preds = (probs > 0.5).astype(int)
        auc = float(roc_auc_score(y_test, probs))
        acc = float(accuracy_score(y_test, preds))

        mlflow.log_param("model_type", "RandomForest")
        mlflow.log_param("n_estimators", 100)
        mlflow.log_metric("auc", auc)
        mlflow.log_metric("accuracy", acc)

        # feature list artifact
        feat_file = tempfile.NamedTemporaryFile(delete=False, suffix=".json").name
        with open(feat_file, "w") as f:
            json.dump({"features": X.columns.tolist()}, f)
        mlflow.log_artifact(feat_file, artifact_path="metadata")

        # log and register
        mlflow.sklearn.log_model(pipeline, artifact_path="model", registered_model_name=model_name)
        print("Run complete. AUC:", auc, "Acc:", acc, "run_id:", run.info.run_id)

    return run.info.run_id

def main():
    df = load_data(PROCESSED_CSV)
    run_id = train_and_log(df, REGISTERED_MODEL_NAME)
    print("Finished. run_id:", run_id)

if __name__ == "__main__":
    main()
