import os
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer

FEATURES = ["temperature_c", "vibration_mm_s", "pressure_bar", "rpm", "current_a"]

def make_historical_dataset(n=12000, seed=42):
    """Create synthetic historical labelled data for a reproducible classroom demo."""
    rng = np.random.default_rng(seed)
    temp = rng.normal(68, 12, n).clip(35, 120)
    vibration = rng.normal(3.2, 1.8, n).clip(0.1, 15)
    pressure = rng.normal(5.0, 0.9, n).clip(0.5, 8)
    rpm = rng.normal(1750, 180, n).clip(500, 2400)
    current = rng.normal(12.5, 3.0, n).clip(2, 30)

    # Synthetic risk mechanism: abnormal operating conditions increase 24-hour failure likelihood.
    score = (
        0.075 * (temp - 75)
        + 0.75 * (vibration - 4.5)
        + 0.85 * (3.8 - pressure)
        + 0.004 * (1450 - rpm)
        + 0.22 * (current - 15)
    )
    probability = 1 / (1 + np.exp(-score))
    labels = (rng.random(n) < probability).astype(int)

    data = pd.DataFrame({
        "temperature_c": temp,
        "vibration_mm_s": vibration,
        "pressure_bar": pressure,
        "rpm": rpm,
        "current_a": current,
        "failure_within_24h": labels
    })
    # Add a small amount of missing sensor data to exercise imputation.
    for column in FEATURES:
        missing = rng.random(n) < 0.01
        data.loc[missing, column] = np.nan
    return data

def main():
    os.makedirs("models", exist_ok=True)
    data = make_historical_dataset()
    X = data[FEATURES]
    y = data["failure_within_24h"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", RandomForestClassifier(
            n_estimators=180, max_depth=12, min_samples_leaf=3,
            class_weight="balanced", random_state=42, n_jobs=-1
        ))
    ])
    pipeline.fit(X_train, y_train)
    probabilities = pipeline.predict_proba(X_test)[:, 1]
    predictions = (probabilities >= 0.5).astype(int)
    print("Evaluation on held-out synthetic test data:")
    print(classification_report(y_test, predictions, zero_division=0))
    print(f"ROC-AUC: {roc_auc_score(y_test, probabilities):.3f}")
    joblib.dump({"model": pipeline, "features": FEATURES}, "models/failure_model.joblib")
    print("Saved model to models/failure_model.joblib")

if __name__ == "__main__":
    main()
