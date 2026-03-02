"""
analysis.py
===========
Real-time analysis and alert functions.

USAGE:
  from analysis import load_stream, get_kpis, get_active_alerts
"""

import sys
import numpy as np
import pandas as pd
from pathlib import Path
from datetime import datetime, timedelta

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from schema import SITES, THRESHOLDS, ALERT_TYPES

STREAMS_DIR = PROJECT_ROOT / "data" / "streams"


def load_stream():
    path = STREAMS_DIR / "sensor_stream.csv"
    if not path.exists():
        raise FileNotFoundError(
            "Stream not found.\n"
            "Run: python src/data_stream.py"
        )
    df = pd.read_csv(path, low_memory=False)
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df


def get_kpis(df):
    """Compute real-time KPI cards."""
    total_readings  = len(df)
    active_alerts   = int(df["alert_triggered"].sum())
    critical_count  = int((df["risk_level"] == "Critical").sum())
    avg_risk        = df["risk_score"].mean()
    sites_monitored = df["site_id"].nunique()
    workers_exposed = int(df[df["alert_triggered"]]["worker_count"].sum())
    top_alert       = df[df["alert_triggered"]]["alert_type"].value_counts().index[0] if active_alerts > 0 else "ALL_CLEAR"
    alert_rate      = active_alerts / max(total_readings, 1) * 100
    avg_co          = df["co_ppm"].mean()   if "co_ppm"  in df.columns else 0
    avg_h2s         = df["h2s_ppm"].mean()  if "h2s_ppm" in df.columns else 0
    avg_noise       = df["noise_db"].mean() if "noise_db" in df.columns else 0
    critical_sites  = df[df["risk_level"]=="Critical"]["site_id"].nunique()

    return {
        "total_readings":   total_readings,
        "active_alerts":    active_alerts,
        "critical_count":   critical_count,
        "avg_risk_score":   round(avg_risk, 1),
        "sites_monitored":  sites_monitored,
        "workers_exposed":  workers_exposed,
        "top_alert_type":   top_alert,
        "alert_rate":       f"{alert_rate:.1f}%",
        "avg_co_ppm":       round(avg_co, 2),
        "avg_h2s_ppm":      round(avg_h2s, 3),
        "avg_noise_db":     round(avg_noise, 1),
        "critical_sites":   critical_sites,
    }


def get_active_alerts(df, top_n=20):
    """Get most recent active alerts."""
    alerts = df[df["alert_triggered"]].copy()
    alerts = alerts.sort_values("timestamp", ascending=False).head(top_n)
    return alerts[[
        "timestamp","site_name","zone","alert_type",
        "risk_level","risk_score","worker_count",
        "co_ppm","h2s_ppm","temperature_c","noise_db"
    ]]


def get_site_summary(df):
    """Risk summary per site."""
    return (
        df.groupby(["site_id","site_name"])
          .agg(
              readings      = ("sensor_id","count"),
              avg_risk      = ("risk_score","mean"),
              max_risk      = ("risk_score","max"),
              alerts        = ("alert_triggered","sum"),
              critical      = ("risk_level", lambda x: (x=="Critical").sum()),
              avg_co        = ("co_ppm","mean"),
              avg_noise     = ("noise_db","mean"),
              workers       = ("worker_count","sum"),
          )
          .round(2)
          .reset_index()
          .sort_values("avg_risk", ascending=False)
    )


def get_sensor_trend(df):
    """Readings over time — for real-time trend chart."""
    df = df.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df["minute"]    = df["timestamp"].dt.floor("min")
    return (
        df.groupby("minute")
          .agg(
              avg_risk  = ("risk_score","mean"),
              alerts    = ("alert_triggered","sum"),
              avg_co    = ("co_ppm","mean"),
              avg_noise = ("noise_db","mean"),
          )
          .round(2)
          .reset_index()
          .sort_values("minute")
    )


def get_alert_breakdown(df):
    """Alert counts by type."""
    return (
        df[df["alert_triggered"]]
          .groupby("alert_type")
          .agg(
              count    = ("alert_type","count"),
              avg_risk = ("risk_score","mean"),
              workers  = ("worker_count","sum"),
          )
          .round(2)
          .reset_index()
          .sort_values("count", ascending=False)
    )


def get_zone_heatmap(df):
    """Risk heatmap by site and zone."""
    return (
        df.groupby(["site_name","zone"])
          .agg(avg_risk=("risk_score","mean"))
          .round(1)
          .reset_index()
          .pivot(index="site_name", columns="zone", values="avg_risk")
          .fillna(0)
    )


def get_shift_comparison(df):
    """Compare risk levels across shifts."""
    return (
        df.groupby("shift")
          .agg(
              readings  = ("shift","count"),
              avg_risk  = ("risk_score","mean"),
              alerts    = ("alert_triggered","sum"),
              critical  = ("risk_level", lambda x: (x=="Critical").sum()),
          )
          .round(2)
          .reset_index()
          .sort_values("avg_risk", ascending=False)
    )


if __name__ == "__main__":
    df  = load_stream()
    kpi = get_kpis(df)
    print("\n  Real-time KPIs:")
    for k, v in kpi.items():
        print(f"    {k:<22}: {v}")
