import pandas as pd
import streamlit as st

from backend import repository as repo
from backend.calculations import fd, scurve, stats
from frontend import charts, ui

st.title("Project Dashboard")
p = ui.current()
if not p:
    ui.empty()
    st.stop()
st.caption(f"{p['id']} · {p['name']}")
snap = repo.latest_snapshot(p["id"])
if snap:
    dd = snap["data_date"]
    acts = repo.activities(snap["id"])
    s = stats(acts, dd)
    ui.kpis([("Weighted progress", ui.fmt(s["act"]) + "%", "by activity duration", ui.PRI), ("Planned", ui.fmt(s["pl"]) + "%", "data date " + fd(dd), ui.ACC), ("Variance", ui.fmt(s["var"]), "percentage points", ui.BAD if (s["var"] or 0) < -5 else ui.OK)])
    ui.kpis([("Late activities", len(s["late"]), "incomplete, baseline finish passed", ui.WARN), ("Critical (float ≤ 0)", len(s["crit"]), "incomplete", ui.BAD), ("Finish slip", "n/a" if s["slip"] is None else f"{s['slip']} d", "source forecast vs baseline", ui.WARN)])
    a, b = st.columns(2)
    with a, ui.card('scurve'):
        st.subheader("S-curve")
        pts = scurve(acts)
        if pts:
            st.plotly_chart(charts.scurve(pts, dd, s["act"]), width="stretch")
            ui.tag("CALCULATED", "Planned = linear baseline progress weighted by duration. Actual history comes from saved snapshots.")
        else:
            st.info("No baseline dates in the source file, so no planned S-curve can be drawn.")
    with b, ui.card('history'):
        st.subheader("Snapshot history")
        sn = pd.DataFrame([{"Data date": fd(x["data_date"]), "File": x["file"], "Actual %": x["actual"], "Planned %": x["planned"], "Late": x["late"], "Critical": x["crit"], "Forecast finish": fd(x["forecast_finish"])} for x in repo.snapshots(p["id"])])
        st.dataframe(sn, hide_index=True, width="stretch")
        if len(sn) > 1:
            st.plotly_chart(charts.trend(sn), width="stretch")
        ui.tag("SOURCE", f"Baseline finish {fd(s['bf'])} · source forecast finish {fd(s['ef'])}. No independent forecast is generated.")
else:
    st.info("No schedule uploaded for this project yet.")
st.subheader("Project record")
with st.form("record"):
    fields = [("name", "Name"), ("category", "Category"), ("owner", "Owner"), ("dept", "Department"), ("pm", "Project manager"), ("stage", "Lifecycle stage"), ("status", "Status override"), ("budget", "Approved budget"), ("actual", "Actual expenditure"), ("scope", "Scope")]
    cols = st.columns(3)
    vals = {k: cols[i % 3].text_input(label, "" if p.get(k) is None else str(p[k])) for i, (k, label) in enumerate(fields)}
    if st.form_submit_button("Save record"):
        repo.update_project(p["id"], **vals)
        st.rerun()

with st.expander("Delete data"):
    versions = repo.snapshots(p["id"])
    if versions:
        names = {v["id"]: f"{fd(v['data_date'])} · {v['file']}" for v in versions}
        sid = st.selectbox("Schedule version to delete", list(names), format_func=names.get)
        if st.button("Delete this version"):
            repo.delete_snapshot(sid)
            st.rerun()
    ok = st.checkbox("I understand: this deletes the whole project, all its schedule versions and its risks")
    if st.button("Delete project", disabled=not ok):
        repo.delete_project(p["id"])
        st.rerun()
