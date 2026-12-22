"""Plotly figures."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from .ui import ACC, BAD, PRI, WARN, fmt

CATS = ["Engineering / technical", "Planning & scheduling", "Procurement & long-lead", "Contractor / consultant", "Scope & cost", "Construction, commissioning & handover", "Contractual & stakeholder"]


def status_pie(statuses):
    f = px.pie(names=statuses, hole=.6, color_discrete_sequence=[ACC, "#059669", PRI, WARN])
    return f.update_layout(margin=dict(t=10, b=10), height=300)


def scurve(points, dd, actual):
    f = go.Figure(go.Scatter(x=pd.to_datetime([p[0] for p in points], unit="ms"), y=[p[1] for p in points], name="Planned (baseline)", line=dict(color=PRI, width=3)))
    f.add_trace(go.Scatter(x=[pd.to_datetime(dd, unit="ms")], y=[actual], mode="markers+text", text=[f"Actual {fmt(actual)}%"], textposition="top left", marker=dict(size=12, color=ACC), name="Actual"))
    return f.update_layout(height=340, margin=dict(t=10), yaxis_title="Cumulative %", legend=dict(orientation="h"))


def trend(df):
    f = px.line(df.melt("Data date", ["Actual %", "Planned %"]), x="Data date", y="value", color="variable", markers=True, color_discrete_sequence=[ACC, PRI])
    return f.update_layout(height=260, margin=dict(t=10), legend_title=None, yaxis_title="%")


def wbs_bar(df):
    f = px.bar(df.melt("WBS", ["Actual %", "Planned %"]), x="WBS", y="value", color="variable", barmode="group", color_discrete_sequence=[ACC, PRI])
    return f.update_layout(height=320, margin=dict(t=10), legend_title=None)


def risk_hist(df):
    f = px.histogram(df, x="severity", color="type", category_orders={"severity": ["Low", "Medium", "High"]}, color_discrete_sequence=[PRI, BAD])
    return f.update_layout(height=280, xaxis_title="Severity")


def lessons_bar(df):
    g = df.groupby("category").size().reindex(CATS).fillna(0).reset_index(name="Lessons")
    return px.bar(g, x="Lessons", y="category", orientation="h", color_discrete_sequence=[ACC]).update_layout(height=340, yaxis_title=None, margin=dict(t=10))


def compare_bar(df):
    f = px.bar(df.melt("Project", ["Progress %", "Planned %"]), x="Project", y="value", color="variable", barmode="group", color_discrete_sequence=[ACC, PRI])
    return f.update_layout(height=320, margin=dict(t=10), legend_title=None, yaxis_title="%")
