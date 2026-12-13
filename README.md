# Predictive Maintenance Dashboard with Real-Time Alerts

An educational end-to-end predictive maintenance prototype. It simulates five industrial sensor streams, trains a Random Forest binary classifier for failure risk within the next 24 hours, displays live-style telemetry in Streamlit, exposes model predictions through Flask, and supports Docker deployment.

> **Important:** The included data is synthetic. This project demonstrates an architecture and workflow; it is not validated for real industrial safety or operational decisions.

## Features

- Five metrics: temperature, vibration, pressure, motor RPM, and electrical current.
- Simulated sensor readings with normal and degraded operating patterns.
- Random Forest binary classifier with median imputation for missing sensor values.
- Failure probability and configurable alert threshold (default 0.70).
- Streamlit dashboard with current values, trends, recent readings, and session alert history.
- Flask model-serving API with health and prediction endpoints.
- Optional SMTP email-alert helper.
- Docker and Docker Compose deployment.

## Project structure

```text
PredictiveMaintenanceDashboard/
├── app.py
├── api.py
├── alerting.py
├── data_generator.py
├── train_model.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
└── README.md
```

## Requirements

- Python 3.10 or 3.11 recommended
- pip
- Docker Desktop (optional, for container deployment)

## Run locally on Windows

Open Command Prompt or the VS Code terminal in this project folder.

1. Create a virtual environment:

   ```bash
   py -m venv .venv
   .venv\Scripts\activate
   ```

2. Install dependencies:

   ```bash
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Train the model:

   ```bash
   python train_model.py
   ```

   This creates `models/failure_model.joblib`. Training prints a classification report and ROC-AUC score using a held-out synthetic test set.

4. Start the prediction API in a second terminal:

   ```bash
   .venv\Scripts\activate
   python api.py
   ```

   API health check: `http://localhost:8000/health`

5. Start the dashboard in a third terminal:

   ```bash
   .venv\Scripts\activate
   streamlit run app.py
   ```

   Open the local URL shown by Streamlit, usually `http://localhost:8501`.

The dashboard calls the Flask API. If the API is unavailable, it automatically falls back to the local model.

## Run with Docker

From the project directory:

```bash
docker compose up --build
```

Open:
- Dashboard: `http://localhost:8501`
- Model API health: `http://localhost:8000/health`

Stop containers with:

```bash
docker compose down
```

The Docker image trains the model during build. Rebuild after changing the training code or dependencies.

## API example

Send a POST request to `http://localhost:8000/predict` with JSON:

```json
{
  "temperature_c": 96.2,
  "vibration_mm_s": 8.1,
  "pressure_bar": 2.8,
  "rpm": 1120,
  "current_a": 22.4
}
```

Example response:

```json
{
  "failure_probability": 0.82,
  "alert": true,
  "threshold": 0.7,
  "prediction_window": "24 hours"
}
```

The probability shown above is illustrative; actual values are produced by the trained model.

## Alerts

The dashboard displays an alert when the predicted probability is at least `ALERT_THRESHOLD` (default `0.70`). Change the threshold by setting the environment variable before starting the app/API.

An optional SMTP helper is provided in `alerting.py`. Configure these environment variables locally (never commit secrets):

- `SMTP_HOST`
- `SMTP_PORT` (default 587)
- `SMTP_USER`
- `SMTP_PASSWORD`
- `ALERT_EMAIL`

Call `send_email_alert(probability)` from a trusted backend workflow when the threshold is crossed. The demo dashboard itself records in-app alerts; it does not send email automatically.

## Data quality and production considerations

- Missing values: the model pipeline imputes missing feature values with training medians.
- Sensor drift: this demo does not automatically correct drift. Production deployments should monitor feature distributions, calibrate sensors, and retrain after reviewed drift.
- High-velocity streams: the demo uses a local simulated generator. Kafka can replace `data_generator.py` for a production streaming implementation.
- Alert reliability: add deduplication, retries, audit logs, and notification-provider monitoring before production use.
- Model quality: replace synthetic labels with real, time-aligned maintenance records; use chronological validation and monitor precision, recall, false alarms, calibration, and data leakage.

## Runbook

### Deployment
1. Install Docker Desktop and start it.
2. Open a terminal in the project directory.
3. Run `docker compose up --build`.
4. Check `http://localhost:8000/health` for `{"status":"ok"}`.
5. Open `http://localhost:8501` and confirm sensor values and charts update.
6. Confirm the dashboard shows the latest prediction and alert status.

### Operations
- Check container output: `docker compose logs -f dashboard` and `docker compose logs -f model-api`.
- Restart services: `docker compose restart`.
- Stop services: `docker compose down`.
- Change alert threshold using `ALERT_THRESHOLD`, then recreate containers.
- Rebuild after code/model dependency changes: `docker compose up --build`.

### Troubleshooting
- **Missing model file:** run `python train_model.py`, or rebuild Docker image.
- **Dashboard says API unavailable:** check the model-api container and port 8000; dashboard has local-model fallback.
- **Port already in use:** stop the conflicting application or change the host-side port in `docker-compose.yml`.
- **Email not sent:** verify SMTP environment variables and provider security settings. Do not place passwords in source files or GitHub.

## Limitations

This project uses generated sample data and simulated labels, not actual factory sensor history. Model scores are only meaningful for the synthetic data-generating process. Do not use this prototype to make real maintenance or safety decisions without domain validation, real labelled data, security review, and operational testing.
