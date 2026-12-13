import random
from datetime import datetime, timezone

def generate_sensor_reading():
    """Generate a plausible simulated reading for five industrial sensor metrics."""
    # Most readings are normal; occasional abnormal readings simulate degradation.
    degraded = random.random() < 0.18
    if degraded:
        temperature = random.uniform(88, 112)
        vibration = random.uniform(7.0, 12.0)
        pressure = random.uniform(2.0, 3.2)
        rpm = random.uniform(900, 1250)
        current = random.uniform(18, 27)
    else:
        temperature = random.gauss(68, 6)
        vibration = max(0.1, random.gauss(3.0, 0.8))
        pressure = random.gauss(5.2, 0.45)
        rpm = random.gauss(1780, 90)
        current = random.gauss(12.5, 1.8)
    return {
        "temperature_c": round(max(20, temperature), 2),
        "vibration_mm_s": round(max(0, vibration), 3),
        "pressure_bar": round(max(0.1, pressure), 3),
        "rpm": round(max(0, rpm), 1),
        "current_a": round(max(0, current), 2),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
