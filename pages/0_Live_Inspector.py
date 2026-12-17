"""
Sentix AI — Live Single-Text Inspector
======================================
"""

import pandas as pd
import plotly.express as px
import streamlit as st

from ui.components import dark_section, hero, section, stat
from ui.charts import APPLE_SENTIMENT_COLORS, render_chart
from backend_legacy.loaders import (
    analyze_batch,
    get_base_topic_model,
    load_sample_csv_bytes,
)
from pipeline import (
    load_sentiment_model,
    predict_domain_category,
    predict_sentiment_full,
    predict_topic_single,
    preprocess_stream_a,
    preprocess_stream_b,
)

# ── Hero ─────────────────────────────────────────────────────────────────────
hero(
    eyebrow="Sentix AI",
    title="Understand every voice.",
    lead="Dual-stream NLP inference, fine-tuned TinyBERT polarity, and unsupervised BERTopic intelligence - running locally.",
)

# ── Overview KPIs (Combined Ensemble on Sample Corpus) ───────────────────────

# ── Live Single-Text Inspector ───────────────────────────────────────────────
section("Live Inspector.", "Type any review, tweet, or headline for instant polarity and theme analysis.")

with st.container(border=True):
    user_text = st.text_area(
        "Input text",
        height=110,
        value="",
        placeholder="Paste any customer review, tweet, or headline...",
        label_visibility="collapsed",
    )
    c_btn1, c_btn2, _ = st.columns([1.2, 0.8, 3])
    with c_btn1:
        analyze_clicked = st.button("Run Analysis", type="primary", use_container_width=True)
    with c_btn2:
        if st.button("Clear", type="secondary", use_container_width=True):
            st.session_state["last_analysis"] = None
            st.toast("Analysis cleared.")

if "last_analysis" not in st.session_state:
    st.session_state["last_analysis"] = None

if analyze_clicked:
    if user_text.strip():
        with st.status("Analyzing with combined NLP ensemble...", expanded=False) as status:
            pipe, _ = load_sentiment_model("ensemble")
            best_label, conf, lat, probs = predict_sentiment_full(pipe, user_text.strip())
            cat_label, cat_conf = predict_domain_category(user_text.strip())
            topic_m = get_base_topic_model()
            tid, kws = predict_topic_single(topic_m, user_text.strip()) if topic_m else (0, "")
            st.session_state["last_analysis"] = {
                "label": best_label,
                "confidence": conf,
                "latency_ms": lat,
                "probabilities": probs,
                "category": cat_label,
                "category_confidence": cat_conf,
                "topic_id": tid,
                "topic_keywords": kws,
                "stream_a": preprocess_stream_a(user_text.strip()),
                "stream_b": preprocess_stream_b(user_text.strip()),
            }
            status.update(label="Analysis complete", state="complete")
        st.toast(f"Predicted {best_label} ({conf:.1%})")
    else:
        st.warning("Enter text above before running analysis.")

res = st.session_state.get("last_analysis")
if res is not None:
    section("Results.", "Full 3-class probability distribution and dual-stream text preparation.")

    m1, m2, m3 = st.columns(3)
    with m1:
        stat("Sentiment", res["label"], f"{res['confidence']:.1%} confidence")
    with m2:
        stat("Category", res["category"], f"{res['category_confidence']:.1%} match")
    with m3:
        stat("Latency", f"{res['latency_ms']:.1f} ms", "Combined ensemble")

    s1, s2 = st.columns(2)
    with s1:
        with st.container(border=True):
            st.markdown("**Stream A — Lexical**")
            st.caption("Lowercased, stop-words removed, lemmatized for TF-IDF & BERTopic.")
            st.code(res["stream_a"] or "(empty)", language="text")
    with s2:
        with st.container(border=True):
            st.markdown("**Stream B — Contextual**")
            st.caption("Case and punctuation preserved for transformer self-attention.")
            st.code(res["stream_b"] or "(empty)", language="text")

    probs_df = pd.DataFrame([
        {"Sentiment": "Positive", "Probability": res["probabilities"].get("Positive", 0.0)},
        {"Sentiment": "Mixed / Neutral", "Probability": res["probabilities"].get("Mixed / Neutral", 0.0)},
        {"Sentiment": "Negative", "Probability": res["probabilities"].get("Negative", 0.0)},
    ])

    c_left, c_right = st.columns(2)
    with c_left:
        fig_donut = px.pie(
            probs_df, names="Sentiment", values="Probability",
            color="Sentiment", color_discrete_map=APPLE_SENTIMENT_COLORS, hole=0.62,
        )
        fig_donut.update_traces(
            textinfo="percent", textposition="inside",
            marker=dict(line=dict(color="rgba(0,0,0,0)", width=2)),
            hovertemplate="%{label}: %{percent}<extra></extra>",
        )
        fig_donut.update_layout(
            height=310,
            annotations=[dict(text=f"<b>{res['label']}</b><br>{res['confidence']:.1%}", x=0.5, y=0.5, font_size=15, font_color="#0071e3", showarrow=False)],
        )
        render_chart(fig_donut, title="Probability Distribution", caption="Full 3-class Softmax output.")

    with c_right:
        fig_bar = px.bar(
            probs_df, x="Sentiment", y="Probability",
            color="Sentiment", color_discrete_map=APPLE_SENTIMENT_COLORS,
            text=probs_df["Probability"].apply(lambda p: f"{p*100:.1f}%"),
        )
        max_p = probs_df["Probability"].max()
        fig_bar.update_traces(
            textposition="outside", cliponaxis=False,
            textfont=dict(color="#98989d"),
            marker_line_width=0,
            hovertemplate="%{x}: %{y:.1%}<extra></extra>",
        )
        fig_bar.update_layout(
            height=310,
            yaxis=dict(title="", tickformat=".0%", range=[0, max(max_p * 1.28, 0.45)]),
            xaxis=dict(title=""),
            showlegend=False,
        )
        render_chart(fig_bar, title="Confidence Comparison", caption="Per-class posterior probability.")

dark_section(
    "Dual-Stream Architecture.",
    "Statistical topic modeling strips stop-words; transformers rely on punctuation and negation. Keeping both streams separate preserves accuracy on both.",
)
