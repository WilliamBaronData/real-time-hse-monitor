# 📡 Real-time HSE Monitoring System

**OSHA Compliance & Risk Analytics | Data Science Portfolio**

[![Python](https://img.shields.io/badge/Python-3.10+-blue)](https://python.org)
[![Plotly Dash](https://img.shields.io/badge/Plotly_Dash-2.x-purple)](https://dash.plotly.com)
[![License](https://img.shields.io/badge/License-Restricted-red)](#license)

## Overview

Real-time occupational health monitoring dashboard simulating
industrial sensor data across Houston energy facilities.
Updates every 4 seconds with live alerts, risk scores,
and worker exposure tracking.

Applicable to any industry requiring continuous environmental
monitoring — energy, manufacturing, construction,
pharmaceuticals, healthcare, aerospace, and data centers.

![Dashboard Preview](assets/screenshots/dashboard_preview.png)

## Business Questions Answered

- 🚨 Which sites have active critical alerts right now?
- 👷 How many workers are currently exposed to risk?
- ☠️ What type of hazard is triggering alerts?
- 📈 What is the live risk score trend?
- 🏭 Which shift has the highest risk level?

## Sensors Monitored

| Sensor | OSHA/NIOSH Limit | Warning |
|--------|-----------------|---------|
| CO (ppm) | 35 ppm | 35 ppm |
| H2S (ppm) | 1 ppm | 1 ppm |
| Noise (dB) | 85 dB | 85 dB |
| PM2.5 (ug/m3) | 35 ug/m3 | 35 ug/m3 |
| Temperature (C) | 35C | 35C |
| O2 (%) | 19.5% min | 19.5% |

## Industrial Sites

- Baytown Refinery
- Deer Park Chemical Plant
- Texas City Terminal
- Pasadena Petrochemical
- La Porte Facility
- Houston Ship Channel

## Project Structure
```
real_time_monitoring/
├── src/
│   ├── schema.py       # Sensor types, thresholds, alert levels
│   ├── data_stream.py  # Real-time sensor data simulator
│   └── analysis.py     # KPI functions and alert detection
├── dashboard/
│   └── app.py          # Plotly Dash live dashboard (4s updates)
├── data/streams/       # git ignored
└── requirements.txt
```

## How to Run
```bash
# 1. Clone
git clone https://github.com/WilliamBaronData/real-time-hse-monitor.git
cd real-time-hse-monitor

# 2. Virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Generate sensor data
python src/data_stream.py

# 5. Launch dashboard
python dashboard/app.py
# Open: http://127.0.0.1:8052
```

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Pandas | Data pipeline |
| Plotly Dash | Live dashboard |
| NumPy | Sensor simulation |
| Flask | Backend server |

## License

© 2025 William Baron. All rights reserved.

This project is shared for portfolio and educational purposes only.
Commercial use, redistribution, or claiming authorship is prohibited
without explicit written permission from the author.

---
*Project 3 of 3 — HSE Data Science Portfolio*
*Previous: Air Quality & Health Risk Dashboard*
*Previous: OSHA Accident Analysis Dashboard*
