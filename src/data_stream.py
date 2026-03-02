"""
data_stream.py
==============
Simulates real-time sensor data from industrial sites.
Generates one reading per sensor every few seconds.

USAGE:
  python src/data_stream.py
"""

import sys
import time
import random
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from schema import SITES, THRESHOLDS, ALERT_TYPES, SHIFTS

STREAMS_DIR = PROJECT_ROOT / "data" / "streams"
STREAMS_DIR.mkdir(parents=True, exist_ok=True)

rng = np.random.default_rng()


def get_current_shift():
    hour = datetime.now().hour
    if 6 <= hour < 14:
        return "Day"
    elif 14 <= hour < 22:
        return "Evening"
    else:
        return "Night"


def generate_sensor_reading(site_id, sensor_num, anomaly_prob=0.05):
    """Generate one sensor reading with occasional anomalies."""
    now   = datetime.now()
    shift = get_current_shift()

    # Base values with slight randomness
    is_anomaly = random.random() < anomaly_prob

    temp     = rng.normal(28, 3) + (8  if is_anomaly else 0)
    humidity = rng.normal(65, 10)
    noise    = rng.normal(75, 8) + (20 if is_anomaly else 0)
    pm25     = rng.normal(18, 5) + (25 if is_anomaly else 0)
    voc      = rng.normal(200, 50) + (600 if is_anomaly else 0)
    co       = rng.normal(10, 3) + (30 if is_anomaly else 0)
    h2s      = rng.normal(0.3, 0.1) + (5 if is_anomaly else 0)
    o2       = rng.normal(20.9, 0.3) - (3 if is_anomaly else 0)
    hr       = rng.normal(75, 10) + (25 if is_anomaly else 0)
    body_t   = rng.normal(36.8, 0.3) + (1.5 if is_anomaly else 0)
    fatigue  = rng.normal(40, 15) + (35 if is_anomaly else 0)

    reading = {
        "sensor_id":      f"{site_id}_S{sensor_num:03d}",
        "site_id":        site_id,
        "site_name":      SITES[site_id]["name"],
        "zone":           f"Zone-{chr(65 + sensor_num % 4)}",
        "worker_count":   int(rng.integers(2, 15)),
        "timestamp":      now.isoformat(),
        "date":           now.strftime("%Y-%m-%d"),
        "hour":           now.hour,
        "shift":          shift,
        "temperature_c":  round(float(np.clip(temp,    15, 55)),  1),
        "humidity_pct":   round(float(np.clip(humidity, 20, 99)), 1),
        "noise_db":       round(float(np.clip(noise,   40, 130)), 1),
        "dust_pm25":      round(float(np.clip(pm25,     0, 150)), 2),
        "voc_ppb":        round(float(np.clip(voc,      0, 2000)),1),
        "co_ppm":         round(float(np.clip(co,       0, 500)), 2),
        "h2s_ppm":        round(float(np.clip(h2s,      0, 50)),  3),
        "o2_pct":         round(float(np.clip(o2,       10, 23)), 2),
        "heart_rate_bpm": round(float(np.clip(hr,       50, 180)),1),
        "body_temp_c":    round(float(np.clip(body_t,   35, 42)), 1),
        "fatigue_score":  round(float(np.clip(fatigue,  0, 100)), 1),
        "is_anomaly":     is_anomaly,
    }

    # Calculate risk score and alerts
    reading = calculate_risk(reading)
    return reading


def calculate_risk(r):
    """Calculate composite risk score and trigger alerts."""
    violations = []
    risk_pts   = 0

    for metric, limits in THRESHOLDS.items():
        if metric not in r:
            continue
        val = r[metric]
        # O2 is inverse — low is dangerous
        if metric == "o2_pct":
            if val <= limits["critical"]:
                violations.append("O2_DEFICIENCY")
                risk_pts += 40
            elif val <= limits["warning"]:
                risk_pts += 20
        else:
            if val >= limits["critical"]:
                risk_pts += 30
                if metric in ["co_ppm","h2s_ppm","voc_ppb"]:
                    violations.append("GAS_LEAK")
                elif metric in ["temperature_c","body_temp_c"]:
                    violations.append("HEAT_STRESS")
                elif metric == "noise_db":
                    violations.append("NOISE_EXPOSURE")
                elif metric == "dust_pm25":
                    violations.append("AIR_QUALITY")
                elif metric == "fatigue_score":
                    violations.append("FATIGUE")
            elif val >= limits["warning"]:
                risk_pts += 15

    risk_score = min(risk_pts, 100)

    if risk_score >= 75:
        risk_level = "Critical"
    elif risk_score >= 50:
        risk_level = "High"
    elif risk_score >= 25:
        risk_level = "Moderate"
    else:
        risk_level = "Low"

    r["risk_score"]      = round(risk_score, 1)
    r["risk_level"]      = risk_level
    r["alert_triggered"] = len(violations) > 0
    r["alert_type"]      = violations[0] if violations else "ALL_CLEAR"
    return r


def stream_to_file(n_readings=500, interval_sec=0):
    """
    Generate a stream of sensor readings and save to CSV.
    interval_sec=0 means generate all at once (for demo).
    """
    print("=" * 58)
    print("  Real-time Sensor Data Stream — Houston Industrial")
    print("=" * 58)

    out_path = STREAMS_DIR / "sensor_stream.csv"
    all_readings = []

    site_ids = list(SITES.keys())
    n_sensors_per_site = 5

    for i in range(n_readings):
        site_id    = random.choice(site_ids)
        sensor_num = random.randint(1, n_sensors_per_site)
        reading    = generate_sensor_reading(site_id, sensor_num,
                                             anomaly_prob=0.08)
        all_readings.append(reading)

        if interval_sec > 0:
            time.sleep(interval_sec)

    df = pd.DataFrame(all_readings)
    df.to_csv(out_path, index=False)

    alerts = df[df["alert_triggered"]].shape[0]
    critical = df[df["risk_level"] == "Critical"].shape[0]

    print(f"\n  {len(df):,} sensor readings generated")
    print(f"  {alerts:,} alerts triggered ({alerts/len(df)*100:.1f}%)")
    print(f"  {critical:,} critical readings")
    print(f"  Sites covered: {df['site_id'].nunique()}")
    print(f"  Saved -> {out_path.name}\n")
    return df


if __name__ == "__main__":
    stream_to_file(n_readings=500)
