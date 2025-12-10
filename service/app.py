# service/app.py
from fastapi import FastAPI
from pydantic import BaseModel
import pandas as pd
import os
from ml_model import load_model
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

app = FastAPI(title="Churn Inference")

MODEL = None
def get_model():
    global MODEL
    if MODEL is None:
        MODEL = load_model()
    return MODEL

REQUEST_COUNT = Counter('request_count', 'Total HTTP requests')
REQUEST_LATENCY = Histogram('request_latency_seconds', 'Latency in seconds')

class InputData(BaseModel):
    features: dict

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict")
def predict(payload: InputData):
    REQUEST_COUNT.inc()
    import time
    start = time.time()
    model = get_model()
    df = pd.DataFrame([payload.features])
    proba = model.predict_proba(df)[:,1]
    latency = time.time() - start
    REQUEST_LATENCY.observe(latency)
    return {"probability": float(proba[0]), "latency": latency}

@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
