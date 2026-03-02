"""
app.py - Real-time HSE Monitor
Run: python dashboard/app.py
Open: http://127.0.0.1:8052
"""

import sys
from pathlib import Path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html
import dash_bootstrap_components as dbc
from data_stream import stream_to_file
from analysis import (load_stream, get_kpis, get_active_alerts,
                      get_site_summary, get_sensor_trend,
                      get_alert_breakdown, get_shift_comparison)
from schema import SITES, THRESHOLDS, ALERT_TYPES

df_master = load_stream()
print(f"  Loaded {len(df_master):,} sensor readings")

C = {
    "bg":"#0A0E1A","panel":"#111827","panel2":"#1A2035","border":"#1F2D45",
    "primary":"#3B82F6","danger":"#EF4444","warning":"#F59E0B",
    "success":"#10B981","purple":"#8B5CF6","cyan":"#06B6D4",
    "text":"#F1F5F9","muted":"#64748B","high":"#F97316",
}
RISK_COLORS = {"Critical":"#EF4444","High":"#F97316","Moderate":"#EAB308","Low":"#10B981"}
PLOT_BASE = dict(paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                 font_color=C["text"],font_family="monospace",
                 margin=dict(l=10,r=10,t=35,b=10))

def kpi_card(icon, label, value, color, card_id):
    return html.Div([
        html.Div(f"{icon}  {label}",style={"fontSize":"9px","color":C["muted"],
            "letterSpacing":"2px","textTransform":"uppercase","marginBottom":"5px"}),
        html.Div(str(value),id=card_id,style={"fontSize":"24px","fontWeight":"700","color":color}),
    ],style={"background":C["panel"],"border":f"1px solid {C['border']}",
             "borderLeft":f"3px solid {color}","borderRadius":"8px",
             "padding":"14px 16px","flex":"1","minWidth":"120px"})

def chart_card(title, graph_id, height="260px", flex="1", subtitle=""):
    return html.Div([
        html.Div([
            html.Span(title,style={"fontSize":"9px","color":C["muted"],
                                   "letterSpacing":"2px","textTransform":"uppercase"}),
            html.Span(f" - {subtitle}",style={"fontSize":"8px","color":C["primary"]}) if subtitle else html.Span(),
        ],style={"marginBottom":"8px"}),
        dcc.Graph(id=graph_id,config={"displayModeBar":False},style={"height":height}),
    ],style={"flex":flex,"background":C["panel"],"border":f"1px solid {C['border']}",
             "borderRadius":"8px","padding":"16px"})

app = Dash(__name__,
    external_stylesheets=[dbc.themes.DARKLY,
        "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&display=swap"],
    title="Real-time HSE Monitor",
    suppress_callback_exceptions=True)

app.layout = html.Div([
    dcc.Interval(id="interval",interval=4000,n_intervals=0),

    html.Div([
        html.Div([
            html.Div([
                html.Span("LIVE",style={"background":C["danger"],"color":"white",
                    "padding":"2px 8px","borderRadius":"3px","fontSize":"11px",
                    "fontWeight":"700","marginRight":"12px","letterSpacing":"2px"}),
                html.Span("REAL-TIME HSE MONITOR",style={"color":C["text"],
                    "fontSize":"28px","fontWeight":"900"}),
            ],style={"display":"flex","alignItems":"center"}),
            html.Div("Occupational Health & Safety - Houston Industrial Sites",
                     style={"color":C["muted"],"fontSize":"10px","letterSpacing":"3px",
                            "textTransform":"uppercase","marginTop":"4px"}),
        ]),
        html.Div([
            html.Div(id="live-clock",style={"color":C["cyan"],"fontSize":"20px",
                "fontFamily":"monospace","fontWeight":"600","letterSpacing":"2px"}),
            html.Div("HOUSTON, TX - INDUSTRIAL MONITORING",
                     style={"color":C["muted"],"fontSize":"8px",
                            "letterSpacing":"2px","textAlign":"right"}),
        ]),
    ],style={"background":C["panel"],"borderBottom":f"1px solid {C['border']}",
             "padding":"16px 28px","display":"flex",
             "justifyContent":"space-between","alignItems":"center"}),

    html.Div(id="alert-banner"),

    html.Div([
        kpi_card("📡","Total Readings",  "—",C["primary"], "kpi-readings"),
        kpi_card("🚨","Active Alerts",   "—",C["danger"],  "kpi-alerts"),
        kpi_card("☠️","Critical",        "—",C["danger"],  "kpi-critical"),
        kpi_card("📊","Avg Risk Score",  "—",C["warning"], "kpi-risk"),
        kpi_card("🏭","Sites Monitored", "—",C["cyan"],    "kpi-sites"),
        kpi_card("👷","Workers Exposed", "—",C["high"],    "kpi-workers"),
        kpi_card("⚠️","Alert Rate",      "—",C["warning"], "kpi-rate"),
        kpi_card("🔝","Top Alert Type",  "—",C["purple"],  "kpi-top-alert"),
    ],style={"display":"flex","gap":"10px","flexWrap":"wrap","padding":"14px 28px"}),

    html.Div([
        html.Div([
            html.Div([
                html.Div("LIVE RISK SCORE TREND - UPDATES EVERY 4 SECONDS",
                         style={"fontSize":"9px","color":C["muted"],"letterSpacing":"2px",
                                "marginBottom":"8px","textTransform":"uppercase"}),
                dcc.Graph(id="g-trend",config={"displayModeBar":False},style={"height":"280px"}),
            ],style={"flex":"1.6","background":C["panel"],"border":f"1px solid {C['border']}",
                     "borderRadius":"8px","padding":"16px"}),
            chart_card("ALERTS BY TYPE","g-alerts","280px","1","ANSWERS: What triggered alerts?"),
        ],style={"display":"flex","gap":"12px"}),

        html.Div([
            chart_card("RISK BY SITE","g-sites","260px","1.2","ANSWERS: Which sites are highest risk?"),
            chart_card("RISK BY SHIFT","g-shift","260px","0.8","ANSWERS: When is risk highest?"),
            chart_card("GAS LEVELS - CO & H2S","g-gas","260px","1","ANSWERS: Current exposure?"),
        ],style={"display":"flex","gap":"12px","marginTop":"12px"}),

        html.Div([
            html.Div([
                html.Div("ACTIVE ALERTS - REAL-TIME FEED",
                         style={"fontSize":"9px","color":C["muted"],"letterSpacing":"2px",
                                "marginBottom":"8px","textTransform":"uppercase"}),
                html.Div(id="alerts-table"),
            ],style={"flex":"1.5","background":C["panel"],"border":f"1px solid {C['border']}",
                     "borderRadius":"8px","padding":"16px"}),
            chart_card("RISK LEVEL DISTRIBUTION","g-risk-dist","300px","0.8"),
            html.Div([
                html.Div("SENSOR READINGS - ENVIRONMENTAL",
                         style={"fontSize":"9px","color":C["muted"],"letterSpacing":"2px",
                                "marginBottom":"8px","textTransform":"uppercase"}),
                dcc.Graph(id="g-env",config={"displayModeBar":False},style={"height":"260px"}),
            ],style={"flex":"1","background":C["panel"],"border":f"1px solid {C['border']}",
                     "borderRadius":"8px","padding":"16px"}),
        ],style={"display":"flex","gap":"12px","marginTop":"12px"}),

    ],style={"padding":"0 28px 28px"}),

    html.Div("HSE Data Science Portfolio - Project 3/3  |  Real-time Sensor Monitoring  |  Houston Industrial Sites",
             style={"textAlign":"center","padding":"12px","borderTop":f"1px solid {C['border']}",
                    "background":C["panel"],"color":C["muted"],"fontSize":"9px","letterSpacing":"1px"}),

],style={"background":C["bg"],"minHeight":"100vh","color":C["text"]})


@app.callback(Output("live-clock","children"),Input("interval","n_intervals"))
def cb_clock(n):
    from datetime import datetime
    return datetime.now().strftime("%H:%M:%S")


@app.callback(Output("alert-banner","children"),Input("interval","n_intervals"))
def cb_banner(n):
    df  = load_stream()
    kpi = get_kpis(df)
    if kpi["critical_count"] > 0:
        return html.Div([
            html.Span("CRITICAL ALERT - ",style={"fontWeight":"700"}),
            html.Span(f"{kpi['critical_count']} critical readings across "
                      f"{kpi['critical_sites']} sites - "
                      f"Top alert: {kpi['top_alert_type']} - "
                      f"{kpi['workers_exposed']} workers potentially exposed"),
        ],style={"background":"rgba(239,68,68,0.15)","border":"1px solid rgba(239,68,68,0.4)",
                 "borderLeft":"4px solid #EF4444","padding":"10px 28px",
                 "fontSize":"12px","color":"#FCA5A5","fontFamily":"monospace","letterSpacing":"1px"})
    return html.Div("ALL SYSTEMS NORMAL - No critical alerts detected",
        style={"background":"rgba(16,185,129,0.1)","border":"1px solid rgba(16,185,129,0.3)",
               "borderLeft":"4px solid #10B981","padding":"10px 28px",
               "fontSize":"12px","color":"#6EE7B7","fontFamily":"monospace"})


@app.callback(
    Output("kpi-readings","children"),Output("kpi-alerts","children"),
    Output("kpi-critical","children"),Output("kpi-risk","children"),
    Output("kpi-sites","children"),Output("kpi-workers","children"),
    Output("kpi-rate","children"),Output("kpi-top-alert","children"),
    Input("interval","n_intervals"))
def cb_kpis(n):
    df  = load_stream()
    kpi = get_kpis(df)
    return (f"{kpi['total_readings']:,}",f"{kpi['active_alerts']:,}",
            f"{kpi['critical_count']:,}",str(kpi["avg_risk_score"]),
            str(kpi["sites_monitored"]),f"{kpi['workers_exposed']:,}",
            kpi["alert_rate"],kpi["top_alert_type"])


@app.callback(Output("g-trend","figure"),Input("interval","n_intervals"))
def cb_trend(n):
    df    = load_stream()
    trend = get_sensor_trend(df)
    fig   = go.Figure()
    fig.add_trace(go.Scatter(x=trend["minute"],y=trend["avg_risk"],name="Avg Risk",
        mode="lines",line=dict(color=C["warning"],width=2.5),
        fill="tozeroy",fillcolor="rgba(245,158,11,0.08)"))
    fig.add_trace(go.Scatter(x=trend["minute"],y=trend["alerts"],name="Alerts",
        mode="lines+markers",line=dict(color=C["danger"],width=1.5,dash="dash"),
        marker=dict(size=5),yaxis="y2"))
    fig.add_hline(y=50,line_dash="dot",line_color=C["danger"],
                  annotation_text="High Risk Threshold",
                  annotation_font_color=C["danger"],annotation_font_size=9)
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["muted"],tickfont=dict(size=8)),
        yaxis=dict(showgrid=True,gridcolor=C["border"],color=C["muted"],title="Risk Score"),
        yaxis2=dict(overlaying="y",side="right",showgrid=False,color=C["danger"],title="Alerts"),
        legend=dict(bgcolor="rgba(0,0,0,0)",font_color=C["muted"],font_size=9))
    return fig


@app.callback(Output("g-alerts","figure"),Input("interval","n_intervals"))
def cb_alerts(n):
    df   = load_stream()
    data = get_alert_breakdown(df)
    if data.empty:
        return go.Figure()
    fig = go.Figure(go.Bar(x=data["count"],y=data["alert_type"],orientation="h",
        marker_color=[ALERT_TYPES.get(t,{}).get("color",C["muted"]) for t in data["alert_type"]],
        text=data["count"],textposition="outside",textfont=dict(color=C["muted"],size=10)))
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["muted"]),
        yaxis=dict(showgrid=False,color=C["text"],tickfont=dict(size=9)))
    return fig


@app.callback(Output("g-sites","figure"),Input("interval","n_intervals"))
def cb_sites(n):
    df   = load_stream()
    data = get_site_summary(df)
    fig  = go.Figure(go.Bar(x=data["avg_risk"],y=data["site_name"],orientation="h",
        marker=dict(color=data["avg_risk"],
                    colorscale=[[0,C["success"]],[0.5,C["warning"]],[1,C["danger"]]]),
        text=data["avg_risk"].round(1),textposition="outside",
        textfont=dict(color=C["muted"],size=10)))
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["muted"],range=[0,100]),
        yaxis=dict(showgrid=False,color=C["text"],tickfont=dict(size=9)))
    return fig


@app.callback(Output("g-shift","figure"),Input("interval","n_intervals"))
def cb_shift(n):
    df   = load_stream()
    data = get_shift_comparison(df)
    fig  = go.Figure(go.Bar(x=data["shift"],y=data["avg_risk"],
        marker_color=[C["primary"],C["warning"],C["danger"]][:len(data)],
        text=data["avg_risk"].round(1),textposition="outside",
        textfont=dict(color=C["muted"],size=11)))
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["text"]),
        yaxis=dict(showgrid=False,visible=False),bargap=0.3)
    return fig


@app.callback(Output("g-gas","figure"),Input("interval","n_intervals"))
def cb_gas(n):
    df   = load_stream()
    data = get_site_summary(df)
    fig  = go.Figure()
    fig.add_trace(go.Bar(name="Avg CO (ppm)",x=data["site_name"],y=data["avg_co"].round(2),
        marker_color=C["warning"],text=data["avg_co"].round(2),
        textposition="outside",textfont=dict(size=9)))
    fig.add_hline(y=35,line_dash="dot",line_color=C["danger"],
                  annotation_text="OSHA CO Limit: 35ppm",
                  annotation_font_color=C["danger"],annotation_font_size=8)
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["muted"],tickfont=dict(size=8),tickangle=15),
        yaxis=dict(showgrid=True,gridcolor=C["border"],color=C["muted"]),
        legend=dict(bgcolor="rgba(0,0,0,0)",font_color=C["muted"],font_size=9))
    return fig


@app.callback(Output("alerts-table","children"),Input("interval","n_intervals"))
def cb_table(n):
    df = load_stream()
    try:
        alerts = get_active_alerts(df, top_n=8)
        if alerts is None or len(alerts) == 0:
            return html.Div("No active alerts",
                style={"color":C["success"],"fontSize":"12px","padding":"20px"})
        rows = []
        for _, row in alerts.iterrows():
            color = RISK_COLORS.get(str(row.get("risk_level","Low")), C["muted"])
            rows.append(html.Tr([
                html.Td(str(row.get("site_name",""))[:20],
                    style={"color":C["subtle"],"padding":"5px 8px","fontSize":"10px"}),
                html.Td(str(row.get("zone","")),
                    style={"color":C["subtle"],"padding":"5px 8px","fontSize":"10px"}),
                html.Td(html.Span(str(row.get("alert_type","")),style={
                    "background":"rgba(239,68,68,0.15)","color":"#FCA5A5",
                    "padding":"2px 6px","borderRadius":"3px","fontSize":"9px"}),
                    style={"padding":"5px 8px"}),
                html.Td(html.Span(str(row.get("risk_level","")),style={
                    "color":color,"fontWeight":"700","fontSize":"10px"}),
                    style={"padding":"5px 8px"}),
                html.Td(f"{float(row.get('risk_score',0)):.0f}",
                    style={"color":color,"fontWeight":"700","fontSize":"12px","padding":"5px 8px"}),
                html.Td(f"{int(row.get('worker_count',0))} workers",
                    style={"color":C["muted"],"fontSize":"9px","padding":"5px 8px"}),
            ],style={"borderBottom":f"1px solid {C['border']}"}))
        return html.Table([
            html.Thead(html.Tr([
                html.Th(h,style={"color":C["muted"],"fontSize":"8px","letterSpacing":"2px",
                                 "padding":"5px 8px","textTransform":"uppercase","fontWeight":"500"})
                for h in ["Site","Zone","Alert","Level","Score","Workers"]
            ])),
            html.Tbody(rows),
        ],style={"width":"100%","borderCollapse":"collapse"})
    except Exception as e:
        return html.Div(f"Loading alerts...",
            style={"color":C["muted"],"fontSize":"11px","padding":"20px"})


@app.callback(Output("g-risk-dist","figure"),Input("interval","n_intervals"))
def cb_risk_dist(n):
    df   = load_stream()
    data = df["risk_level"].value_counts().reset_index()
    data.columns = ["level","count"]
    order = ["Critical","High","Moderate","Low"]
    data["level"] = pd.Categorical(data["level"],categories=order,ordered=True)
    data = data.sort_values("level")
    fig  = go.Figure(go.Pie(labels=data["level"],values=data["count"],hole=0.55,
        marker=dict(colors=[RISK_COLORS.get(r,C["muted"]) for r in data["level"]]),
        textfont=dict(size=10,color=C["text"]),textinfo="label+percent"))
    fig.update_layout(**PLOT_BASE,showlegend=False,
        annotations=[dict(text="Risk<br>Level",x=0.5,y=0.5,
                          font_size=10,font_color=C["muted"],showarrow=False)])
    return fig


@app.callback(Output("g-env","figure"),Input("interval","n_intervals"))
def cb_env(n):
    df   = load_stream()
    data = get_site_summary(df)
    fig  = go.Figure()
    fig.add_trace(go.Scatter(x=data["site_name"],y=data["avg_risk"],name="Avg Risk",
        mode="lines+markers",line=dict(color=C["danger"],width=2),marker=dict(size=8)))
    fig.add_trace(go.Scatter(x=data["site_name"],y=data["alerts"],name="Total Alerts",
        mode="lines+markers",line=dict(color=C["warning"],width=2,dash="dash"),
        marker=dict(size=6),yaxis="y2"))
    fig.update_layout(**PLOT_BASE,
        xaxis=dict(showgrid=False,color=C["muted"],tickfont=dict(size=8),tickangle=15),
        yaxis=dict(showgrid=True,gridcolor=C["border"],color=C["muted"],title="Risk"),
        yaxis2=dict(overlaying="y",side="right",showgrid=False,color=C["warning"],title="Alerts"),
        legend=dict(bgcolor="rgba(0,0,0,0)",font_color=C["muted"],font_size=9))
    return fig


if __name__ == "__main__":
    print(f"\n{'='*52}")
    print(f"  Real-time HSE Monitor - Houston Industrial")
    print(f"  {len(df_master):,} sensor readings")
    print(f"  Updates every 4 seconds")
    print(f"  Open: http://127.0.0.1:8052")
    print(f"{'='*52}\n")
    app.run(debug=True, host="127.0.0.1", port=8052)
