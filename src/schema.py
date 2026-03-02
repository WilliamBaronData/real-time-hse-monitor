"""
schema.py
=========
Single source of truth for Real-time Monitoring project.
Defines sensor types, thresholds, and alert levels.
"""

# Canonical column names
CANONICAL_COLS = {
    # Identity
    "sensor_id":        "string",
    "site_id":          "string",
    "zone":             "string",
    "worker_count":     "Int64",
    # Timestamp
    "timestamp":        "datetime64[ns]",
    "date":             "datetime64[ns]",
    "hour":             "Int64",
    "shift":            "string",
    # Environmental sensors
    "temperature_c":    "float64",
    "humidity_pct":     "float64",
    "noise_db":         "float64",
    "dust_pm25":        "float64",
    "voc_ppb":          "float64",
    "co_ppm":           "float64",
    "h2s_ppm":          "float64",
    "o2_pct":           "float64",
    # Worker biometrics
    "heart_rate_bpm":   "float64",
    "body_temp_c":      "float64",
    "fatigue_score":    "float64",
    # Derived
    "risk_score":       "float64",
    "risk_level":       "string",
    "alert_triggered":  "bool",
    "alert_type":       "string",
}

# Industrial sites in Houston area
SITES = {
    "SITE_001": {"name": "Baytown Refinery",      "lat": 29.7355, "lon": -95.0155, "type": "Refinery"},
    "SITE_002": {"name": "Deer Park Chemical",    "lat": 29.7052, "lon": -95.1239, "type": "Chemical"},
    "SITE_003": {"name": "Texas City Terminal",   "lat": 29.3838, "lon": -94.9027, "type": "Terminal"},
    "SITE_004": {"name": "Pasadena Petrochem",    "lat": 29.6911, "lon": -95.2091, "type": "Petrochemical"},
    "SITE_005": {"name": "La Porte Facility",     "lat": 29.6658, "lon": -95.0193, "type": "Processing"},
    "SITE_006": {"name": "Houston Ship Channel",  "lat": 29.7375, "lon": -95.2707, "type": "Port"},
}

# OSHA / NIOSH threshold limits
THRESHOLDS = {
    "temperature_c":  {"warning": 35.0,  "critical": 40.0,  "unit": "°C"},
    "humidity_pct":   {"warning": 80.0,  "critical": 90.0,  "unit": "%"},
    "noise_db":       {"warning": 85.0,  "critical": 100.0, "unit": "dB"},
    "dust_pm25":      {"warning": 35.0,  "critical": 55.0,  "unit": "ug/m3"},
    "voc_ppb":        {"warning": 500.0, "critical": 1000.0,"unit": "ppb"},
    "co_ppm":         {"warning": 35.0,  "critical": 200.0, "unit": "ppm"},
    "h2s_ppm":        {"warning": 1.0,   "critical": 10.0,  "unit": "ppm"},
    "o2_pct":         {"warning": 19.5,  "critical": 18.0,  "unit": "%"},
    "heart_rate_bpm": {"warning": 100.0, "critical": 120.0, "unit": "bpm"},
    "body_temp_c":    {"warning": 37.5,  "critical": 38.5,  "unit": "°C"},
    "fatigue_score":  {"warning": 65.0,  "critical": 85.0,  "unit": "score"},
}

# Alert types
ALERT_TYPES = {
    "GAS_LEAK":       {"severity": "CRITICAL", "color": "#EF4444"},
    "HEAT_STRESS":    {"severity": "HIGH",     "color": "#F97316"},
    "NOISE_EXPOSURE": {"severity": "MODERATE", "color": "#EAB308"},
    "AIR_QUALITY":    {"severity": "HIGH",     "color": "#F97316"},
    "FATIGUE":        {"severity": "MODERATE", "color": "#EAB308"},
    "O2_DEFICIENCY":  {"severity": "CRITICAL", "color": "#EF4444"},
    "ALL_CLEAR":      {"severity": "LOW",      "color": "#10B981"},
}

# Shifts
SHIFTS = {
    "Day":     {"start": 6,  "end": 14},
    "Evening": {"start": 14, "end": 22},
    "Night":   {"start": 22, "end": 6},
}
