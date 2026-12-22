import pandas as pd
import streamlit as st

from backend import repository as repo
from frontend import charts, ui

st.title("Risk & Issue Management")
st.caption("Register with escalation rule")
ids = [p["id"] for p in repo.projects()]
with st.form("risk", clear_on_submit=True):
    c = st.columns(4)
    pid, typ = c[0].selectbox("Project", ids or ["-"]), c[1].selectbox("Type", ["Risk", "Issue"])
    prob, sev = c[2].selectbox("Probability", ["Low", "Medium", "High"]), c[3].selectbox("Severity", ["Low", "Medium", "High"])
    desc = st.text_input("Description")
    c = st.columns(4)
    impact, owner, mit, status = c[0].text_input("Impact"), c[1].text_input("Owner"), c[2].text_input("Mitigation"), c[3].selectbox("Status", ["Open", "Mitigating", "Closed"])
    due = st.date_input("Target date")
    if st.form_submit_button("Add") and desc:
        repo.add_risk(project_id=pid, type=typ, description=desc, impact=impact, probability=prob, severity=sev, owner=owner, mitigation=mit, due=str(due), status=status)
        st.rerun()
R = repo.risks()
if R:
    df = pd.DataFrame(R).drop(columns=["demo"])
    df["escalation"] = ["ESCALATE" if r["severity"] == "High" and r["status"] != "Closed" else "–" for r in R]
    st.dataframe(df, hide_index=True, width="stretch")
    st.plotly_chart(charts.risk_hist(df), width="stretch")
    c = st.columns(4)
    rid = c[0].selectbox("Entry #", df["id"].tolist())
    new = c[1].selectbox("New status", ["Open", "Mitigating", "Closed"])
    if c[2].button("Update status"):
        repo.set_risk_status(rid, new)
        st.rerun()
    if c[3].button("Delete entry"):
        repo.delete_row("risks", rid)
        st.rerun()
else:
    st.info("No entries. Nothing is pre-filled; only logged items appear.")
ui.tag("GOVERNANCE", "Configured rule: High severity and not Closed = escalate to management.")
