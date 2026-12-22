"""Shared UI pieces: styling, KPI cards, sidebar (active project, upload, demo buttons)."""
import streamlit as st

from backend import database, demo, documents, parsers
from backend import repository as repo

PRI, ACC, WARN, BAD, OK = "#4f46e5", "#0d9488", "#d97706", "#e11d48", "#059669"
CSS = """<style>
[data-testid=stSidebar]{background:linear-gradient(180deg,#1e1b4b,#0f172a)}
.kpi{background:#fff;border-radius:16px;padding:16px 18px 14px 22px;border:1px solid #ece6ff;box-shadow:inset 5px 0 0 var(--c),0 2px 10px rgba(79,70,229,.07);margin-bottom:12px;transition:transform .2s ease,box-shadow .2s ease}
.kpi:hover{transform:translateY(-4px);box-shadow:inset 5px 0 0 var(--c),0 12px 26px rgba(79,70,229,.18)}
[class*="st-key-card_"]{background:#fff;border:1px solid #ece6ff;border-radius:16px;padding:18px;box-shadow:0 2px 10px rgba(79,70,229,.07);transition:transform .2s ease,box-shadow .2s ease}
[class*="st-key-card_"]:hover{transform:translateY(-3px);box-shadow:0 12px 26px rgba(79,70,229,.15)}
.kpi .l{font-size:11px;text-transform:uppercase;letter-spacing:.07em;opacity:.7}
.kpi .v{font-size:28px;font-weight:800;letter-spacing:-.5px}.kpi .n{font-size:11px;opacity:.6}
.logo{font-size:26px;font-weight:800;color:#fff!important}.logo b{color:#2dd4bf}
.tag{font-size:10px;font-weight:700;padding:2px 6px;border-radius:5px;background:rgba(100,116,139,.25);margin-right:6px}
</style>"""


def setup():
    st.set_page_config(page_title="ProjectIQ", page_icon="📊", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    if database.init():  # very first run: start with demo data
        demo.load()


def card(name):
    """White rounded card with a soft hover lift (styled by the st-key-card_ CSS rule)."""
    return st.container(key=f"card_{name}")


def fmt(v, d=1):
    return "n/a" if v is None else f"{v:,.{d}f}"


def kpis(items):
    for col, (label, value, note, color) in zip(st.columns(len(items)), items):
        col.markdown(f'<div class="kpi" style="--c:{color}"><div class="l">{label}</div><div class="v">{value}</div><div class="n">{note}</div></div>', unsafe_allow_html=True)


def tag(kind, text):
    st.markdown(f'<span class="tag">{kind}</span>{text}', unsafe_allow_html=True)


def empty():
    st.info("No project data yet. Upload a Primavera P6 (.xer) or MS Project (.xml) file from the sidebar, or click Load demo.")


def current():
    pid = st.session_state.get("pid")
    return repo.project(pid) if pid else None


def handle_files(files):
    """Schedules (.xer/.xml) become project snapshots; everything else is stored as a document of the active project."""
    ss, msgs = st.session_state, []
    for f in files:
        ext = f.name.rsplit(".", 1)[-1].lower()
        try:
            if ext in ("xer", "xml"):
                raw = documents.decode_text(f.getvalue())
                parsed = parsers.parse_xer(raw, f.name) if ext == "xer" else parsers.parse_xml(raw, f.name)
                ss["_new_pid"] = repo.ingest(parsed, f.name)
                msgs.append(("ok", f"Schedule loaded: {f.name} ({len(parsed['acts'])} activities)"))
            else:
                text, note = documents.extract_text(f.name, f.getvalue())
                repo.add_document(ss.get("pid"), f.name, ext, f.size, text, note)
                msgs.append(("ok" if text else "warn", f"Saved document: {f.name} ({len(text):,} characters read)" + (f" - {note}" if note else "")))
        except Exception as e:
            msgs.append(("err", f"{f.name}: {e}"))
    ss["_flash"] = msgs


def upload_box(label, key):
    """File uploader that processes files immediately, then resets itself so the same file can be uploaded again."""
    ss = st.session_state
    n = ss.setdefault("_upl_n", 0)
    files = st.file_uploader(label, type=["xer", "xml"] + documents.TYPES, accept_multiple_files=True, key=f"{key}_{n}")
    if files:
        handle_files(files)
        ss["_upl_n"] = n + 1
        st.rerun()


def show_flash():
    for kind, m in st.session_state.pop("_flash", []):
        {"ok": st.success, "warn": st.warning, "err": st.error}[kind](m)


def sidebar():
    ss = st.session_state
    if "_new_pid" in ss:
        ss["pid"] = ss.pop("_new_pid")
    with st.sidebar:
        st.markdown('<div class="logo">Project<b>IQ</b></div>', unsafe_allow_html=True)
        ps = repo.projects()
        if ps:
            names = {p["id"]: p["name"] for p in ps}
            if ss.get("pid") not in names:
                ss["pid"] = ps[0]["id"]
            st.selectbox("Active project", list(names), format_func=names.get, key="pid")
        upload_box("Upload schedules (.xer / .xml) or documents (PDF, Word, Excel, CSV, PowerPoint, text)", "side")
        c1, c2 = st.columns(2)
        if c1.button("Load demo"):
            demo.load()
            st.rerun()
        if c2.button("Clear demo"):
            repo.clear_demo()
            ss.pop("pid", None)
            st.rerun()
        st.caption("Facts, calculations and observations are labelled separately.")