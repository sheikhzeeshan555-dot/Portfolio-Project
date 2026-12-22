import pandas as pd
import streamlit as st

from backend import repository as repo
from backend import services
from frontend import charts

st.title("Lessons Learned")
st.caption("Organisational knowledge, with evidence-based recurrence")
ids = [p["id"] for p in repo.projects()]
with st.form("lesson", clear_on_submit=True):
    c = st.columns(2)
    pid, cat = c[0].selectbox("Project", ids or ["-"]), c[1].selectbox("Category", charts.CATS)
    issue = st.text_input("Issue")
    c = st.columns(4)
    root, impact, act, rec = c[0].text_input("Root cause"), c[1].text_input("Impact"), c[2].text_input("Corrective action"), c[3].text_input("Recommendation")
    if st.form_submit_button("Add") and issue:
        repo.add_lesson(project_id=pid, category=cat, issue=issue, root_cause=root, impact=impact, action=act, recommendation=rec)
        st.rerun()
L = repo.lessons()
if not L:
    st.info("No lessons recorded. None are fabricated.")
    st.stop()
df = pd.DataFrame(L).drop(columns=["demo"])
a, b = st.columns(2)
with a:
    st.plotly_chart(charts.lessons_bar(df), width="stretch")
    rec_ = services.recurring_categories(L)
    st.markdown('<span class="tag">EVIDENCE</span>Recurring only when lessons come from 2+ different projects: ' + (", ".join(f"**{k}** ({v} projects)" for k, v in rec_.items()) or "none yet."), unsafe_allow_html=True)
with b:
    st.dataframe(df.replace("", "not established"), hide_index=True, width="stretch")
    lid = st.selectbox("Entry # to delete", df["id"].tolist())
    if st.button("Delete lesson"):
        repo.delete_row("lessons", lid)
        st.rerun()
