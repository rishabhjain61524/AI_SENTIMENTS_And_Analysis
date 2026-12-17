"""
Sentix AI — Entry Point & Navigation Router
===========================================
"""

import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import streamlit as st

st.set_page_config(
    page_title="Sentix AI",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from ui.style import inject_css  # noqa: E402

if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "System"

_, _theme_col = st.columns([5.2, 1.4])
with _theme_col:
    _mode = st.session_state["theme_mode"]
    _btn_label = {
        "System": "Auto · System",
        "Dark": "Dark Mode",
        "Light": "Light Mode",
    }[_mode]
    if st.button(_btn_label, type="secondary", use_container_width=True, key="theme_toggle_btn"):
        st.session_state["theme_mode"] = {"System": "Dark", "Dark": "Light", "Light": "System"}[_mode]
        st.rerun()

inject_css(st.session_state["theme_mode"])

pg = st.navigation([
    st.Page("pages/0_Live_Inspector.py", title="Live Inspector", default=True),
    st.Page("pages/1_Google_News.py", title="Google News"),
    st.Page("pages/2_Batch_Analytics.py", title="Batch Analytics"),
])
pg.run()
