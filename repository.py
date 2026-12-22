import pandas as pd
import streamlit as st

from backend import repository as repo
from frontend import ui

st.title("Project Repository")
st.caption("One permanent record per project, updated by each upload")
ps = repo.projects()
if not ps:
    ui.empty()
    st.stop()
rows = [{"ID": p["id"], "Name": p["name"], "Category": p["category"] or "–", "Owner": p["owner"] or "–", "Dept": p["dept"] or "–", "PM": p["pm"] or "–",
         "Source": p["tool"] or "–", "Snapshots": len(repo.snapshots(p["id"])), "Missing fields": sum(1 for k in ("category", "owner", "dept", "pm", "budget") if not p[k])} for p in ps]
df = pd.DataFrame(rows)
st.dataframe(df, hide_index=True, width="stretch")
st.caption("Re-uploading a file with the same project name updates the record and adds a snapshot; history is never overwritten. Blank fields are shown as missing, never guessed.")
st.download_button("Download CSV (opens in Excel)", df.to_csv(index=False).encode("utf-8-sig"), "projectiq_repository.csv", "text/csv")
