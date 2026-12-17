"""
Sentix AI — Batch Dataset Analytics
====================================
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from ui.components import hero, section, stat
from ui.charts import APPLE_SENTIMENT_COLORS, render_chart
from backend_legacy.loaders import analyze_batch, load_sample_csv_bytes

st.sidebar.markdown("### Dataset & Filters")
uploaded_file = st.sidebar.file_uploader("Upload CSV (`text` column)", type=["csv"])
bytes_data = uploaded_file.getvalue() if uploaded_file is not None else load_sample_csv_bytes()
batch_df, _, batch_err_or_name = analyze_batch(bytes_data, "ensemble")

if batch_df is not None:
    sel_sentiments = st.sidebar.multiselect(
        "Filter Sentiment",
        options=sorted(batch_df["sentiment"].unique()),
        default=sorted(batch_df["sentiment"].unique()),
    )
    avail_sources = sorted(batch_df["source"].unique()) if "source" in batch_df.columns else []
    sel_sources = (
        st.sidebar.multiselect("Filter Source", options=avail_sources, default=avail_sources)
        if avail_sources
        else []
    )
    avail_topics = sorted(batch_df["topic_label"].unique())
    sel_topics = st.sidebar.multiselect("Filter Topic", options=avail_topics, default=avail_topics)

    mask = batch_df["sentiment"].isin(sel_sentiments) & batch_df["topic_label"].isin(sel_topics)
    if avail_sources:
        mask &= batch_df["source"].isin(sel_sources)
    f_batch = batch_df[mask].copy().reset_index(drop=True)
else:
    f_batch = pd.DataFrame()

hero(
    eyebrow="Batch Analytics",
    title="Every review, at scale.",
    lead="Upload any multi-domain CSV or explore the bundled corpus with interactive sentiment and topic filters.",
)

if batch_df is None:
    st.error(batch_err_or_name)
elif len(f_batch) == 0:
    st.info("No rows match the current sidebar filters.")
else:
    tot = len(f_batch)
    pos_c = int((f_batch["sentiment"] == "Positive").sum())
    neg_c = int((f_batch["sentiment"] == "Negative").sum())
    avg_lat = f_batch["latency_ms"].mean()
    dom_sent = f_batch["sentiment"].value_counts().index[0]
    dom_pct = f_batch["sentiment"].value_counts(normalize=True).iloc[0] * 100
    active_topics = f_batch["topic_id"].nunique()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        stat("Total Reviews", f"{tot:,}", f"{pos_c} Positive · {neg_c} Negative")
    with k2:
        stat("Dominant Sentiment", dom_sent, f"{dom_pct:.1f}% share")
    with k3:
        stat("Avg Latency", f"{avg_lat:.1f} ms", "Per document")
    with k4:
        stat("Active Topics", f"{active_topics}", "BERTopic clusters")

    section("Visual Breakdown.", "Polarity share and joint sentiment-topic distribution.")

    bc1, bc2 = st.columns(2)
    with bc1:
        b_counts = f_batch["sentiment"].value_counts().reset_index()
        b_counts.columns = ["Sentiment", "Count"]
        fig_b_donut = px.pie(
            b_counts, names="Sentiment", values="Count",
            color="Sentiment", color_discrete_map=APPLE_SENTIMENT_COLORS, hole=0.60,
        )
        fig_b_donut.update_traces(textinfo="percent", textposition="inside", marker=dict(line=dict(color="rgba(0,0,0,0)", width=2)))
        fig_b_donut.update_layout(
            height=330,
            annotations=[dict(text=f"<b>{tot}</b><br>Reviews", x=0.5, y=0.5, font_size=15, font_color="#0071e3", showarrow=False)],
        )
        render_chart(fig_b_donut, title="Sentiment Distribution", caption="Filtered dataset polarity breakdown.")

    with bc2:
        cross = f_batch.groupby(["topic_label", "sentiment"]).size().reset_index(name="count")
        fig_topic_bar = px.bar(
            cross, x="topic_label", y="count", color="sentiment",
            color_discrete_map=APPLE_SENTIMENT_COLORS, barmode="stack",
            labels={"topic_label": "", "count": "Reviews", "sentiment": ""},
        )
        fig_topic_bar.update_layout(height=330, xaxis_tickangle=-25)
        render_chart(fig_topic_bar, title="Topics vs. Sentiment", caption="Joint sentiment-topic distribution across clusters.")

    section("Enriched Dataset.", "Full analyzed records ready for CSV export.")
    with st.container(border=True):
        cols_show = [c for c in ["id", "source", "category", "category_confidence", "sentiment", "confidence", "latency_ms", "topic_label", "text"] if c in f_batch.columns]
        st.dataframe(f_batch[cols_show], use_container_width=True, height=360)
        st.download_button(
            "Export CSV",
            data=f_batch[cols_show].to_csv(index=False).encode("utf-8"),
            file_name="analyzed_sentiments_report.csv",
            mime="text/csv",
        )
