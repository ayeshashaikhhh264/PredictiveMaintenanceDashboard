import os
import joblib
import pandas as pd
from flask import Flask, request, jsonify

MODEL_PATH = os.getenv("MODEL_PATH", "models/failure_model.joblib")
bundle = joblib.load(MODEL_PATH)
model, features = bundle["model"], bundle["features"]
app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify({"status": "ok"})

@app.post("/predict")
def predict():
    payload = request.get_json(silent=True) or {}
    missing = [feature for feature in features if feature not in payload]
    if missing:
        return jsonify({"error": "Missing required sensor fields", "missing": missing}), 400
    try:
        row = pd.DataFrame([{feature: float(payload[feature]) for feature in features}])
        probability = float(model.predict_proba(row)[0][1])
        threshold = float(os.getenv("ALERT_THRESHOLD", "0.70"))
        return jsonify({
            "failure_probability": probability,
            "alert": probability >= threshold,
            "threshold": threshold,
            "prediction_window": "24 hours"
        })
    except (TypeError, ValueError):
        return jsonify({"error": "Sensor values must be numeric"}), 400

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
