import os

import streamlit as st

from backend import assistant as ai
from backend import repository as repo
from frontend import ui

st.title("AI Assistant")
st.caption("Ask questions, get guidance or generate outputs (summaries, reports, tables) from your project data and documents")
ss = st.session_state
names = list(ai.PROVIDERS)
cfg = ss.setdefault("ai_cfg", {"provider": names[0], "keys": {}, "models": {}, "list": []})


def preset_key(prov):
    n = ai.PROVIDERS[prov]["env"]
    try:
        v = st.secrets.get(n)
    except Exception:
        v = None
    return v or os.getenv(n, "")


with st.expander("Settings: free AI provider and API key", expanded=not (cfg["keys"].get(cfg["provider"]) or preset_key(cfg["provider"]))):
    prov = st.selectbox("Provider", names, index=names.index(cfg["provider"]))
    if prov != cfg["provider"]:
        cfg["provider"], cfg["list"] = prov, []
        st.rerun()
    P = ai.PROVIDERS[prov]
    key = st.text_input("API key", value=cfg["keys"].get(prov) or preset_key(prov), type="password", help="Kept only in this browser session. Not saved in the database.")
    cfg["keys"][prov] = key
    st.markdown(f"Get a free key: [{P['url']}]({P['url']}). Free plans and model names change, so use **Load models** to see what your key can use.")
    c1, c2 = st.columns([3, 1])
    if cfg["list"]:
        cur = cfg["models"].get(prov, P["model"])
        model = c1.selectbox("Model", cfg["list"], index=cfg["list"].index(cur) if cur in cfg["list"] else 0)
    else:
        model = c1.text_input("Model", value=cfg["models"].get(prov, P["model"]))
    cfg["models"][prov] = model
    if c2.button("Load models", disabled=not key):
        try:
            cfg["list"] = ai.list_models(P["base"], key)
            st.rerun()
        except ai.ApiError as e:
            st.error(str(e))
    st.warning("Privacy: your question and the relevant project data/document excerpts are sent to the selected provider. Free tiers may use prompts to improve their products. Do not use confidential company data unless that is acceptable.")

prov, key, model = cfg["provider"], cfg["keys"].get(cfg["provider"]), cfg["models"].get(cfg["provider"], ai.PROVIDERS[cfg["provider"]]["model"])
pnames = {p["id"]: p["name"] for p in repo.projects()}
cur = ui.current()
with st.expander("Upload files for the assistant", expanded=not repo.documents()):
    st.caption(f"Files attach to the active project: {cur['name'] if cur else 'General (no project)'}. Supported: PDF, Word, Excel, CSV, PowerPoint, text, plus .xer / .xml schedules.")
    ui.upload_box("Drop files here", "page")
D = repo.documents()
labels = {d["id"]: f"{d['filename']} ({pnames.get(d['project_id'], 'General')})" for d in D}
focus = st.multiselect("Ask about specific document(s) (optional; otherwise the assistant searches all documents)", list(labels), format_func=labels.get) if D else []
hist = ss.setdefault("chat", [])
QUICK = ["Give me an executive summary of the portfolio", "Which projects need management escalation and why?", "Summarize delays and critical activities of the active project",
         "Which lessons learned apply to the active project?", "Draft a monthly progress report for the active project", "How do I use this app?"]
cols = st.columns(3)
for i, q in enumerate(QUICK):
    if cols[i % 3].button(q, key=f"quick{i}", width="stretch"):
        ss["_q"] = q
for i, m in enumerate(hist):
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m["role"] == "assistant":
            if m.get("src"):
                st.caption("Documents used: " + ", ".join(m["src"]))
            st.download_button("Download answer", m["content"], f"projectiq_answer_{i}.md", key=f"dl{i}")
q = st.chat_input("Ask about your projects, risks, lessons, documents, or how to use ProjectIQ...") or ss.pop("_q", None)
if q:
    if not key:
        st.warning("Add a free API key in Settings above first.")
    else:
        hist.append({"role": "user", "content": q})
        ctx, used = ai.build_context(q, ss.get("pid"), focus)
        try:
            with st.spinner("Thinking..."):
                ans = ai.chat(ai.PROVIDERS[prov]["base"], key, model, ai.SYSTEM + "\n\nCONTEXT\n" + ctx, [{"role": m["role"], "content": m["content"]} for m in hist])
            hist.append({"role": "assistant", "content": ans, "src": used})
        except ai.ApiError as e:
            hist.pop()
            st.error(str(e))
        else:
            st.rerun()
c = st.columns([1, 1, 4])
if c[0].button("Clear chat"):
    ss["chat"] = []
    st.rerun()
with st.expander("What the assistant can see (data sent with your next question)"):
    last = next((m["content"] for m in reversed(hist) if m["role"] == "user"), "")
    st.text(ai.build_context(last, ss.get("pid"), focus)[0])