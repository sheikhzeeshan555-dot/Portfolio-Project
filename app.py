"""ProjectIQ entry point: page setup, shared sidebar, and navigation between screens."""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # project root, so "backend" can be imported

from frontend import ui

ui.setup()
ui.sidebar()
ui.show_flash()
pages = [
    st.Page("views/portfolio.py", title="Portfolio Dashboard", icon="📊", default=True),
    st.Page("views/repository.py", title="Project Repository", icon="🗂️"),
    st.Page("views/project.py", title="Project Dashboard", icon="🎯"),
    st.Page("views/compare.py", title="Compare", icon="⚖️"),
    st.Page("views/progress.py", title="Progress Monitoring", icon="📈"),
    st.Page("views/risks.py", title="Risk & Issues", icon="⚠️"),
    st.Page("views/lessons.py", title="Lessons Learned", icon="💡"),
    st.Page("views/documents.py", title="Documents", icon="📄"),
    st.Page("views/assistant.py", title="AI Assistant", icon="🤖"),
]
st.navigation(pages).run()