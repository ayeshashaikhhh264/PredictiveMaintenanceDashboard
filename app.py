import os, time, json
from datetime import datetime, timezone
import pandas as pd
import streamlit as st
import joblib
import requests
from data_generator import generate_sensor_reading

st.set_page_config(page_title="Predictive Maintenance", page_icon="🛠️", layout="wide")
st.title("🛠️ Predictive Maintenance Dashboard")
st.caption("Live simulated equipment telemetry • 24-hour failure-risk estimate")

MODEL_PATH = os.getenv("MODEL_PATH", "models/failure_model.joblib")
API_URL = os.getenv("MODEL_API_URL", "http://localhost:8000/predict")
THRESHOLD = float(os.getenv("ALERT_THRESHOLD", "0.70"))

@st.cache_resource
def load_model():
    if os.path.exists(MODEL_PATH):
        return joblib.load(MODEL_PATH)
    return None

model_bundle = load_model()
if model_bundle is None:
    st.error("Trained model not found. Run `python train_model.py` first.")
    st.stop()

model = model_bundle["model"]
features = model_bundle["features"]

if "history" not in st.session_state:
    st.session_state.history = []
if "alerts" not in st.session_state:
    st.session_state.alerts = []

def predict_probability(row):
    try:
        response = requests.post(API_URL, json=row, timeout=1.5)
        response.raise_for_status()
        return float(response.json()["failure_probability"]), "API"
    except Exception:
        frame = pd.DataFrame([{key: row[key] for key in features}])
        return float(model.predict_proba(frame)[0][1]), "Local model"

placeholder = st.empty()
controls = st.sidebar
controls.header("Simulation controls")
refresh_seconds = controls.slider("Refresh interval (seconds)", 1, 10, 2)
auto_refresh = controls.checkbox("Auto-refresh", value=True)
controls.caption(f"Alert threshold: {THRESHOLD:.0%}")
if controls.button("Generate one reading"):
    st.session_state.history.append(generate_sensor_reading())
    st.rerun()
if controls.button("Clear session history"):
    st.session_state.history = []
    st.session_state.alerts = []
    st.rerun()

if not st.session_state.history or auto_refresh:
    reading = generate_sensor_reading()
    probability, source = predict_probability(reading)
    reading["failure_probability"] = probability
    reading["prediction_source"] = source
    reading["timestamp"] = datetime.now(timezone.utc).isoformat()
    st.session_state.history.append(reading)
    st.session_state.history = st.session_state.history[-250:]
    if probability >= THRESHOLD:
        alert = {"time": reading["timestamp"], "probability": probability,
                 "message": f"High failure risk: {probability:.1%}"}
        if not st.session_state.alerts or st.session_state.alerts[-1]["message"] != alert["message"]:
            st.session_state.alerts.append(alert)

df = pd.DataFrame(st.session_state.history)
latest = df.iloc[-1]
risk = float(latest["failure_probability"])
c1, c2, c3, c4 = st.columns(4)
c1.metric("Failure probability (next 24h)", f"{risk:.1%}", delta="High risk" if risk >= THRESHOLD else "Below threshold")
c2.metric("Temperature", f'{latest["temperature_c"]:.1f} °C')
c3.metric("Vibration", f'{latest["vibration_mm_s"]:.2f} mm/s')
c4.metric("Pressure", f'{latest["pressure_bar"]:.2f} bar')

if risk >= THRESHOLD:
    st.error(f"🚨 ALERT: Predicted failure risk is {risk:.1%}, above the {THRESHOLD:.0%} threshold.")
else:
    st.success(f"Equipment status: monitoring normally. Risk is below the {THRESHOLD:.0%} alert threshold.")

left, right = st.columns(2)
with left:
    st.subheader("Sensor trends")
    chart_cols = ["temperature_c", "vibration_mm_s", "pressure_bar"]
    st.line_chart(df.set_index("timestamp")[chart_cols])
with right:
    st.subheader("Failure probability trend")
    st.line_chart(df.set_index("timestamp")[["failure_probability"]])
st.subheader("Additional sensor metrics")
m1, m2 = st.columns(2)
m1.metric("Motor speed", f'{latest["rpm"]:.0f} RPM')
m2.metric("Electrical current", f'{latest["current_a"]:.1f} A')

st.subheader("Recent readings")
display_cols = ["timestamp", "temperature_c", "vibration_mm_s", "pressure_bar", "rpm", "current_a", "failure_probability"]
st.dataframe(df[display_cols].tail(20), use_container_width=True, hide_index=True)

st.subheader("Alert history")
if st.session_state.alerts:
    st.dataframe(pd.DataFrame(st.session_state.alerts).tail(20), use_container_width=True, hide_index=True)
else:
    st.info("No threshold alerts in this session.")

st.caption(f"Prediction source: {latest['prediction_source']} • Model trained on synthetic labelled data. This is an educational prototype, not a certified safety system.")

if auto_refresh:
    time.sleep(refresh_seconds)
    st.rerun()
