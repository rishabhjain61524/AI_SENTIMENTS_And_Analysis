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

inject_css()

pg = st.navigation([
    st.Page("pages/0_Live_Inspector.py", title="Live Inspector", default=True),
    st.Page("pages/1_Google_News.py", title="Google News"),
    st.Page("pages/2_Batch_Analytics.py", title="Batch Analytics"),
])
pg.run()
