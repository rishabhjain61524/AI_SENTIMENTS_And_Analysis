"""Verbatim cached data-loading helpers moved from app.py for multi-page sharing."""

import io
import pandas as pd
import streamlit as st

from pipeline import (
    fetch_google_news,
    fit_topic_model,
    run_pipeline,
)


@st.cache_data(show_spinner=False)
def load_sample_csv_bytes() -> bytes:
    with open("sample_reviews.csv", "rb") as f:
        return f.read()


@st.cache_data(show_spinner="Analyzing batch dataset...")
def analyze_batch(file_bytes: bytes, model_path: str):
    df_in = pd.read_csv(io.BytesIO(file_bytes))
    if "text" not in df_in.columns:
        return None, None, "CSV must contain a 'text' column."
    df_out, t_model, m_name = run_pipeline(df_in, model_path=model_path)
    return df_out, t_model, m_name


@st.cache_data(show_spinner="Fetching & analyzing live Google News...")
def fetch_and_analyze_news(query: str, period: str, max_results: int, model_path: str):
    raw_df = fetch_google_news(query, period=period, max_results=max_results)
    if raw_df.empty:
        return None, None
    enriched, _, m_name = run_pipeline(raw_df, model_path=model_path)
    return enriched, m_name


@st.cache_resource(show_spinner=False)
def get_base_topic_model():
    try:
        df_sample = pd.read_csv(io.BytesIO(load_sample_csv_bytes()))
        topic_model, _, _ = fit_topic_model(tuple(df_sample["text"].tolist()))
        return topic_model
    except Exception:
        return None
