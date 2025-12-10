# MLOps with MLflow + Prefect + Docker + minikube (local)

Prereqs:
- Docker
- minikube
- kubectl
- Python 3.10+
- pip

Steps (run in project root):

1) Prepare data
- Put a Telco churn CSV as ./data/raw.csv
  (Example column names expected: customerID, gender, SeniorCitizen, tenure, TotalCharges, Churn etc.)
- Or adapt data_pipeline/ingest.py to match your CSV

2) Start MLflow server (local, via docker-compose)
$ docker-compose up -d
This starts MLflow server at http://localhost:5000 (artifacts stored at ./mlflow_artifacts)

3) Run Prefect ETL flow (preprocess)
$ python -m pip install -r requirements.txt
$ python data_pipeline/flow.py

This will create ./data/processed.csv

4) Train and register model (MLflow)
$ python ml/train.py
This will log experiment and register model under the name 'churn-rf' in MLflow. Open http://localhost:5000 to view run details.

5) Prepare minikube (start)
$ minikube start --driver=docker

6) Build docker image and load into minikube
# make minikube use docker daemon
$ eval $(minikube -p minikube docker-env)
$ docker build -t churn-inference:latest -f docker/Dockerfile .
(we built an image named churn-inference:latest inside minikube's docker)

PowerShell helper and notes
- If you are on Windows PowerShell, use the included helper script to ensure the build context is the repository root. From the project root run:

```powershell
.\docker\build.ps1
```

- Alternatively, explicitly pass the repo root as the build context from any folder:

```powershell
docker build -f docker/Dockerfile -t churn-inference:latest .
```

- Important: the final `.` is the build context — run the command from the repository root (or use the helper) so `requirements.txt` and the `service/` folder are available to `COPY` in the Dockerfile.

7) Deploy to minikube
$ kubectl apply -f k8s/deployment.yaml
$ kubectl apply -f k8s/service.yaml

8) Access service
# get nodeport
$ kubectl get svc churn-api-svc
# or forward port locally
$ kubectl port-forward deployment/churn-api 8000:8000
Then:
$ curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"features": {"gender":"Female", "SeniorCitizen":0, "tenure":12}}'

9) Smoke test
$ python deploy/smoke_test.py --url http://127.0.0.1:8000

Notes:
- If service cannot reach MLflow at http://host.minikube.internal:5000, you can run MLflow inside the cluster or use `minikube tunnel` and configure networking. Alternatively, change MLFLOW_TRACKING_URI to your mlflow container within minikube.
- To run Prefect on schedule, install Prefect Orion/Cloud and create a deployment (out of scope here but easy to add).
