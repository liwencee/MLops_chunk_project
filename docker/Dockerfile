# docker/Dockerfile
FROM python:3.10-slim
WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY service /app/service
WORKDIR /app/service

ENV MLFLOW_TRACKING_URI=http://mlflow:5000
ENV REGISTERED_MODEL_NAME=churn-rf
ENV MODEL_STAGE=Production

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
