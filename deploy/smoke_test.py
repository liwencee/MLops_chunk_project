# deploy/smoke_test.py
import requests
import time
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--url", default="http://127.0.0.1:8000")
args = parser.parse_args()

def test_prediction(url):
    payload = {"features": {"gender": "Female", "SeniorCitizen": 0, "tenure": 12}}
    try:
        r = requests.post(url + "/predict", json=payload, timeout=5)
        print("status", r.status_code, "resp", r.json())
        return r.status_code == 200
    except Exception as e:
        print("error", e)
        return False

if __name__ == "__main__":
    ok = test_prediction(args.url)
    if not ok:
        print("Smoke test FAILED")
        exit(1)
    print("Smoke test PASSED")
