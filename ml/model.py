# service/ml_model.py
import os
import mlflow

MLFLOW_TRACKING_URI = os.getenv("MLFLOW_TRACKING_URI", "http://127.0.0.1:5000")
MODEL_NAME = os.getenv("REGISTERED_MODEL_NAME", "churn-rf")
MODEL_STAGE = os.getenv("MODEL_STAGE", "Production")  # use Production stage

mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

def load_model():
    # load production model from model registry
    uri = f"models:/{MODEL_NAME}/{MODEL_STAGE}"
    model = mlflow.pyfunc.load_model(uri)
    return model
