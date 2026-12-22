import pandas as pd
import streamlit as st

from backend import documents as docs
from backend import repository as repo
from frontend import ui

st.title("Documents")
st.caption("Reports, closeout documents, registers and other files. Their text is searchable by the AI Assistant")
ps = {p["id"]: p["name"] for p in repo.projects()}
D = repo.documents()
st.info("Upload from the sidebar: files attach to the Active project. Supported: " + ", ".join("." + t for t in docs.TYPES) + ". Only the extracted text is stored, not the original file. Scanned PDFs need OCR, which is not included.")
ui.upload_box("Upload documents here", "docs")
if not D:
    st.stop()
df = pd.DataFrame([{"ID": d["id"], "File": d["filename"], "Type": d["ext"], "Project": ps.get(d["project_id"], "General"), "Size (KB)": round(d["size"] / 1024, 1), "Characters": d["n_chars"], "Uploaded": d["uploaded"], "Note": d["note"] or ""} for d in D])
flt = st.selectbox("Show", ["All"] + sorted(df["Project"].unique()))
view = df if flt == "All" else df[df["Project"] == flt]
with ui.card("docs"):
    st.dataframe(view, hide_index=True, width="stretch")
if len(view):
    did = st.selectbox("Open document", view["ID"].tolist(), format_func=lambda i: f"{i} · {df.loc[df['ID'] == i, 'File'].iloc[0]}")
    with st.expander("Extracted text preview", expanded=True):
        t = repo.document_text(did)
        st.text(t[:4000] + ("\n...(preview only)" if len(t) > 4000 else "") or "No text extracted.")
    c = st.columns(3)
    target = c[0].selectbox("Attach to project", [""] + list(ps), format_func=lambda i: ps.get(i, "General (no project)"))
    if c[1].button("Move document"):
        repo.move_document(did, target)
        st.rerun()
    if c[2].button("Delete document"):
        repo.delete_document(did)
        st.rerun()