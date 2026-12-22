import pandas as pd
import streamlit as st

from backend import repository as repo
from backend.calculations import fd, planned, wavg
from frontend import charts, ui

st.title("Progress Monitoring")
st.caption("Weighted progress, WBS analysis, delayed and critical activities")
p = ui.current()
snap = repo.latest_snapshot(p["id"]) if p else None
if not snap:
    ui.empty()
    st.stop()
A, dd = repo.activities(snap["id"]), snap["data_date"]
c1, c2 = st.columns(2)
wbs_f = c1.multiselect("WBS", sorted({a["wbs"] for a in A}))
st_f = c2.multiselect("Status", ["Not Started", "In Progress", "Completed"])
F = [a for a in A if (not wbs_f or a["wbs"] in wbs_f) and (not st_f or a["st"] in st_f)]
ui.kpis([("Activities", len(F), "", ui.PRI), ("Weighted actual", ui.fmt(wavg(F, lambda a: a["pct"])) + "%", "", ui.PRI), ("Weighted planned", ui.fmt(wavg(F, lambda a: planned(a, dd))) + "%", "", ui.ACC)])
rows = []
for w in sorted({a["wbs"] for a in A}):
    L = [a for a in A if a["wbs"] == w]
    x, y = wavg(L, lambda a: a["pct"]), wavg(L, lambda a: planned(a, dd))
    rows.append({"WBS": w, "Activities": len(L), "Actual %": x, "Planned %": y, "Variance": None if x is None or y is None else x - y})
df = pd.DataFrame(rows)
a, b = st.columns(2)
with a, ui.card('wbstable'):
    st.subheader("WBS-wise weighted progress")
    st.dataframe(df, hide_index=True, width="stretch")
with b, ui.card('wbschart'):
    st.plotly_chart(charts.wbs_bar(df), width="stretch")
ui.tag("METHOD", f"Basis in this file: {', '.join(sorted({a['basis'] for a in A}))}. Weighted average = Σ(progress × original duration) ÷ Σ original duration; milestones excluded. Planned is linear between baseline start and finish at data date {fd(dd)}. Variance = actual − planned.")
st.subheader("Delayed and critical activities")
late = lambda a: bool(a["bf"] and a["bf"] < dd)
crit = lambda a: a["fl"] is not None and a["fl"] <= 0
d = [{"ID": a["id"], "Activity": a["name"], "WBS": a["wbs"], "Status": a["st"], "%": a["pct"], "Baseline finish": fd(a["bf"]), "Float (d)": a["fl"], "Flag": ("late " if late(a) else "") + ("critical" if crit(a) else "")} for a in F if a["st"] != "Completed" and (late(a) or crit(a))]
st.dataframe(pd.DataFrame(d), hide_index=True, width="stretch")
full = pd.DataFrame([{"ID": a["id"], "Activity": a["name"], "WBS": a["wbs"], "Status": a["st"], "Progress %": a["pct"], "Basis": a["basis"], "Baseline start": fd(a["bs"]), "Baseline finish": fd(a["bf"]), "Float d": a["fl"]} for a in F])
st.download_button("Export activities CSV", full.to_csv(index=False).encode("utf-8-sig"), "activities.csv", "text/csv")
