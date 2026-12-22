import streamlit as st

from backend import repository as repo
from backend import services
from frontend import charts, ui

st.title("Portfolio Dashboard")
st.caption("Executive view across all project records")
df = services.portfolio_df()
if df.empty:
    ui.empty()
    st.stop()
S = df["Status"].tolist()
delayed = df[df["Variance (pts)"].fillna(0) < -5]
bud, act = df["Budget"].sum(), df["Actual cost"].sum()
ui.kpis([("Total projects", len(df), "", ui.PRI), ("Ongoing", S.count("Ongoing"), "", ui.ACC), ("Completed", S.count("Completed"), "", ui.OK), ("Not started", S.count("Not Started"), "", ui.PRI)])
ui.kpis([("Delayed", len(delayed), "more than 5 pts behind plan", ui.BAD), ("Approved budget", f"{bud:,.0f}" if bud else "n/a", "entered in repository", ui.WARN), ("Actual spend", f"{act:,.0f}" if act else "n/a", "entered in repository", ui.WARN), ("Open risks", int(df["Open risks"].sum()), "", ui.BAD)])
a, b = st.columns([3, 2])
with a, ui.card('projects'):
    st.subheader("Projects")
    st.dataframe(df.drop(columns=["Budget", "Actual cost"]), hide_index=True, width="stretch", column_config={
        "Progress %": st.column_config.ProgressColumn(min_value=0, max_value=100, format="%.1f"),
        "Planned %": st.column_config.NumberColumn(format="%.1f"),
        "Variance (pts)": st.column_config.NumberColumn(format="%+.1f")})
    st.caption("Drill down: choose the project in the sidebar, then open Project Dashboard.")
with b, ui.card('status'):
    st.subheader("Status mix")
    st.plotly_chart(charts.status_pie(S), width="stretch")
st.markdown("**Management intervention:** " + (", ".join(delayed["Project"]) if len(delayed) else "no project breaches the 5-point variance threshold."))
