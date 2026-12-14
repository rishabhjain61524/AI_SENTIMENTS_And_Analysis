"""
AI-Based Text Mining & Sentiment Analysis Dashboard
=====================================================
Layout:
1. Header Banner
2. Live Single-Text NLP Inspector (Empty text box by default)
3. Dynamic Single-Text Breakdown Charts (Donut + Bar) upon clicking "Run Real-Time Analysis"
4. Sidebar CSV Uploader (Optional batch mode): displays KPI metrics, topic charts,
   and Enriched Data Explorer inside st.expander("Batch Dataset Analytics", expanded=True).
"""

import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from pipeline import (
    load_sentiment_model,
    predict_sentiment_full,
    predict_topic_single,
    preprocess_stream_a,
    preprocess_stream_b,
    fit_topic_model,
    run_pipeline,
)

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Sentiment & Text Mining",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── White & Blue Custom Theme Styling ─────────────────────────────────────────
st.markdown("""
<style>
    /* Global Background & Font */
    .stApp {
        background-color: #f8faff;
        color: #0f172a;
    }
    
    /* Header Container */
    .header-box {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%);
        padding: 22px 30px;
        border-radius: 16px;
        color: white;
        margin-bottom: 22px;
        box-shadow: 0 8px 20px -4px rgba(37, 99, 235, 0.22);
    }
    .header-box h1 {
        color: #ffffff !important;
        font-size: 1.95rem !important;
        font-weight: 800 !important;
        margin: 0 0 4px 0 !important;
        letter-spacing: -0.5px;
    }
    .header-box p {
        color: #dbeafe !important;
        font-size: 0.95rem !important;
        margin: 0 !important;
    }

    /* Card Box */
    .white-card {
        background-color: #ffffff;
        border: 1px solid #bfdbfe;
        border-radius: 14px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.05);
    }

    /* Metric Cards */
    div[data-testid="stMetric"] {
        background-color: #ffffff;
        border: 1px solid #bfdbfe;
        border-radius: 14px;
        padding: 12px 16px;
        box-shadow: 0 4px 12px rgba(37, 99, 235, 0.05);
    }
    div[data-testid="stMetric"] label {
        font-size: 0.80rem !important;
        font-weight: 600 !important;
        color: #1e3a8a !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: 1.7rem !important;
        font-weight: 800 !important;
        color: #0f172a !important;
    }

    /* Section Headings */
    .section-title {
        color: #1e3a8a;
        font-size: 1.20rem;
        font-weight: 700;
        margin-top: 6px;
        margin-bottom: 14px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    /* Sentiment Badges */
    .badge-pos {
        background-color: #ecfdf5;
        color: #047857;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 9999px;
        border: 1px solid #a7f3d0;
        display: inline-block;
    }
    .badge-neu {
        background-color: #fffbeb;
        color: #b45309;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 9999px;
        border: 1px solid #fde68a;
        display: inline-block;
    }
    .badge-neg {
        background-color: #fef2f2;
        color: #b91c1c;
        font-weight: 700;
        padding: 5px 14px;
        border-radius: 9999px;
        border: 1px solid #fecaca;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

# ── Color Palette Constants ───────────────────────────────────────────────────
SENTIMENT_COLORS = {
    "Positive": "#10b981",  # Vibrant Emerald Green
    "Neutral":  "#f59e0b",  # Warm Amber / Yellow
    "Negative": "#ef4444",  # Crimson Red
}

# ── Header Banner ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="header-box">
    <h1>✨ AI Text Mining & Sentiment Analysis</h1>
    <p>Real-Time Transformer Sentiment Polarity • Dual-Stream NLP Preprocessing • Topic Intelligence</p>
</div>
""", unsafe_allow_html=True)

# ── Cached Base Topic Model (Fallback for single text when no CSV uploaded) ───
@st.cache_resource(show_spinner=False)
def get_base_topic_model():
    try:
        df_sample = pd.read_csv("sample_reviews.csv")
        docs = tuple(df_sample["text"].tolist())
        topic_model, _, _ = fit_topic_model(docs)
        return topic_model
    except Exception:
        return None

# ══════════════════════════════════════════════════════════════════════════════
# 1. LIVE SINGLE-TEXT NLP INSPECTOR (AT THE VERY TOP)
# ══════════════════════════════════════════════════════════════════════════════
st.markdown('<div class="section-title">🔬 Live Single-Text NLP Inspector</div>', unsafe_allow_html=True)

with st.container():
    st.markdown("""
    <div style="background-color: #ffffff; border: 1px solid #bfdbfe; border-radius: 14px; padding: 18px 22px; margin-bottom: 16px; box-shadow: 0 4px 12px rgba(37,99,235,0.04);">
        <p style="color: #475569; margin: 0 0 10px 0; font-size: 0.92rem;">
            Type or paste any customer review, tweet, or feedback below and click <b>Run Real-Time Analysis</b> to inspect preprocessing streams, sentiment confidence distribution, and topic assignments.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Empty text box by default
    user_text = st.text_area(
        "Enter text to analyze:",
        height=90,
        value="",
        placeholder="e.g. The customer support team resolved my issue in under 5 minutes. Outstanding service!",
        label_visibility="collapsed",
    )

    col_btn, _ = st.columns([1, 4])
    with col_btn:
        analyze_clicked = st.button("⚡ Run Real-Time Analysis", type="primary", use_container_width=True)

# ── Session State for Analyzed Single Text ─────────────────────────────────────
if "last_analysis" not in st.session_state:
    st.session_state["last_analysis"] = None

if analyze_clicked:
    if user_text.strip():
        with st.spinner("Analyzing text with TinyBERT/RoBERTa..."):
            pipe, model_name = load_sentiment_model()
            best_label, conf, lat, probs = predict_sentiment_full(pipe, user_text.strip())
            
            topic_m = get_base_topic_model()
            if topic_m:
                tid, kws = predict_topic_single(topic_m, user_text.strip())
            else:
                tid, kws = 0, ""

            st.session_state["last_analysis"] = {
                "text": user_text.strip(),
                "label": best_label,
                "confidence": conf,
                "latency_ms": lat,
                "probabilities": probs,
                "topic_id": tid,
                "topic_keywords": kws,
                "stream_a": preprocess_stream_a(user_text.strip()),
                "stream_b": preprocess_stream_b(user_text.strip()),
                "model_name": model_name,
            }
    else:
        st.warning("⚠️ Please enter some review text in the box above before running analysis.")

# ══════════════════════════════════════════════════════════════════════════════
# DYNAMIC SINGLE-TEXT BREAKDOWN CHARTS (RENDER ONLY WHEN ANALYZED)
# ══════════════════════════════════════════════════════════════════════════════
res = st.session_state.get("last_analysis")

if res is not None:
    badge_class = "badge-pos" if res["label"] == "Positive" else ("badge-neg" if res["label"] == "Negative" else "badge-neu")
    emoji = "🟢" if res["label"] == "Positive" else ("🔴" if res["label"] == "Negative" else "🟡")
    
    st.markdown(f"""
    <div style="background-color: #ffffff; border: 1.5px solid #bfdbfe; border-radius: 14px; padding: 18px 24px; margin-top: 14px; margin-bottom: 20px; box-shadow: 0 4px 14px rgba(37,99,235,0.08);">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 16px;">
            <div>
                <span style="font-size: 0.80rem; color: #64748b; font-weight: 700; text-transform: uppercase;">Predicted Sentiment</span><br>
                <span class="{badge_class}" style="font-size: 1.15rem; margin-top: 4px;">{emoji} {res['label']} ({res['confidence']:.1%})</span>
            </div>
            <div>
                <span style="font-size: 0.80rem; color: #64748b; font-weight: 700; text-transform: uppercase;">Inference Speed</span><br>
                <span style="font-size: 1.15rem; font-weight: 800; color: #1e3a8a;">⚡ {res['latency_ms']:.1f} ms</span>
            </div>
            <div>
                <span style="font-size: 0.80rem; color: #64748b; font-weight: 700; text-transform: uppercase;">Topic Cluster</span><br>
                <span style="font-size: 1.10rem; font-weight: 800; color: #2563eb;">Topic #{res['topic_id']}</span>
            </div>
            <div>
                <span style="font-size: 0.80rem; color: #64748b; font-weight: 700; text-transform: uppercase;">Model Used</span><br>
                <code style="color: #1e3a8a; font-size: 0.88rem;">{res['model_name']}</code>
            </div>
        </div>
        {f'<div style="margin-top: 12px; font-size: 0.88rem; color: #475569; border-top: 1px dashed #e2e8f0; padding-top: 8px;"><b>Topic Keywords:</b> {res["topic_keywords"]}</div>' if res["topic_keywords"] else ''}
    </div>
    """, unsafe_allow_html=True)

    # Preprocessing Stream Comparison
    c_s1, c_s2 = st.columns(2)
    with c_s1:
        st.markdown("**Stream A (TF-IDF / Lexical)** *(Lowercased, punctuation stripped, stop-words removed, lemmatized)*")
        st.code(res["stream_a"], language="text")
    with c_s2:
        st.markdown("**Stream B (Transformer)** *(Minimal cleaning, casing and punctuation preserved)*")
        st.code(res["stream_b"], language="text")

    # Probability Distribution DataFrame for Charts
    probs_df = pd.DataFrame([
        {"Sentiment": "Positive", "Probability": res["probabilities"].get("Positive", 0.0)},
        {"Sentiment": "Neutral",  "Probability": res["probabilities"].get("Neutral", 0.0)},
        {"Sentiment": "Negative", "Probability": res["probabilities"].get("Negative", 0.0)},
    ])

    st.markdown('<div class="section-title">📊 Full Sentiment Probability Breakdown</div>', unsafe_allow_html=True)
    c_donut, c_bar = st.columns(2)

    with c_donut:
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #bfdbfe; border-radius: 12px; padding: 12px 16px 4px 16px; margin-bottom: 8px;">
            <span style="font-weight: 700; color: #1e3a8a; font-size: 0.95rem;">🍩 Class Probability Breakdown</span>
        </div>
        """, unsafe_allow_html=True)

        fig_donut = px.pie(
            probs_df,
            names="Sentiment",
            values="Probability",
            color="Sentiment",
            color_discrete_map=SENTIMENT_COLORS,
            hole=0.60,
        )
        fig_donut.update_traces(
            textinfo="percent",
            textposition="inside",
            insidetextorientation="horizontal",
            textfont=dict(size=14, color="#ffffff", family="sans-serif"),
            marker=dict(line=dict(color="#ffffff", width=3)),
            hoverinfo="label+percent",
        )
        fig_donut.update_layout(
            template="plotly_white",
            margin=dict(t=15, b=30, l=15, r=15),
            height=320,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            annotations=[
                dict(
                    text=f"<b>{res['label']}</b><br><span style='font-size:14px; color:#64748b;'>{res['confidence']:.1%}</span>",
                    x=0.5, y=0.5,
                    font_size=18,
                    font_color="#0f172a",
                    showarrow=False,
                )
            ],
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=-0.18,
                xanchor="center",
                x=0.5,
                font=dict(size=12, color="#0f172a"),
            ),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with c_bar:
        st.markdown("""
        <div style="background-color: #ffffff; border: 1px solid #bfdbfe; border-radius: 12px; padding: 12px 16px 4px 16px; margin-bottom: 8px;">
            <span style="font-weight: 700; color: #1e3a8a; font-size: 0.95rem;">📊 Class Confidence Scores</span>
        </div>
        """, unsafe_allow_html=True)

        fig_bar = px.bar(
            probs_df,
            x="Sentiment",
            y="Probability",
            color="Sentiment",
            color_discrete_map=SENTIMENT_COLORS,
            text=probs_df["Probability"].apply(lambda p: f"{p*100:.1f}%"),
        )
        max_p = probs_df["Probability"].max()
        fig_bar.update_traces(
            textposition="outside",
            marker=dict(line=dict(color="#ffffff", width=1.5)),
            textfont=dict(size=13, color="#0f172a", family="sans-serif", weight="bold"),
            cliponaxis=False,
        )
        fig_bar.update_layout(
            template="plotly_white",
            margin=dict(t=25, b=30, l=45, r=20),
            height=320,
            paper_bgcolor="#ffffff",
            plot_bgcolor="#ffffff",
            yaxis=dict(
                title="Confidence",
                tickformat=".0%",
                range=[0, max(max_p * 1.30, 0.45)],
                gridcolor="#f1f5f9",
                tickfont=dict(size=11, color="#64748b"),
                title_font=dict(size=12, color="#64748b"),
            ),
            xaxis=dict(
                title="",
                tickfont=dict(size=13, color="#1e3a8a", weight="bold"),
            ),
            showlegend=False,
        )
        st.plotly_chart(fig_bar, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
# 2. SIDEBAR & BATCH DATASET ANALYTICS (EXPANDABLE OPTIONAL MODE)
# ══════════════════════════════════════════════════════════════════════════════
st.sidebar.markdown("### 📂 Data Source (Optional)")
uploaded_file = st.sidebar.file_uploader(
    "Upload custom CSV (must contain a `text` column):",
    type=["csv"],
    help="Upload a batch CSV file to view dataset-level analytics.",
)

# Optional toggle to also explore the bundled Yelp review sample
use_sample = st.sidebar.checkbox("Or explore bundled sample reviews", value=False)

has_batch_data = (uploaded_file is not None) or use_sample

@st.cache_data(show_spinner="Processing Batch Dataset...")
def analyze_batch(file_bytes: bytes):
    df_in = pd.read_csv(io.BytesIO(file_bytes))
    if "text" not in df_in.columns:
        return None, None, "CSV must contain a 'text' column."
    df_out, t_model, m_name = run_pipeline(df_in)
    return df_out, t_model, m_name

if has_batch_data:
    st.markdown("---")
    with st.expander("📊 Batch Dataset Analytics", expanded=True):
        if uploaded_file is not None:
            bytes_data = uploaded_file.getvalue()
            source_desc = f"Uploaded File (`{uploaded_file.name}`)"
        else:
            with open("sample_reviews.csv", "rb") as f:
                bytes_data = f.read()
            source_desc = "Bundled Sample Dataset (`sample_reviews.csv`)"

        batch_df, batch_topic_model, err_or_name = analyze_batch(bytes_data)

        if batch_df is None:
            st.error(err_or_name)
        else:
            st.markdown(f'<div class="section-title">📈 Batch Overview: {source_desc}</div>', unsafe_allow_html=True)
            
            # Sidebar Filter controls for batch dataset
            st.sidebar.markdown("---")
            st.sidebar.markdown("### 🔍 Dataset Filters")
            all_sents = sorted(batch_df["sentiment"].unique())
            sel_sents = st.sidebar.multiselect("Sentiment Filter", options=all_sents, default=all_sents)

            avail_sources = sorted(batch_df["source"].unique()) if "source" in batch_df.columns else []
            sel_sources = st.sidebar.multiselect("Source Filter", options=avail_sources, default=avail_sources) if avail_sources else avail_sources

            avail_topics = sorted(batch_df["topic_label"].unique())
            sel_topics = st.sidebar.multiselect("Topic Filter", options=avail_topics, default=avail_topics)

            # Apply filters
            mask = batch_df["sentiment"].isin(sel_sents) & batch_df["topic_label"].isin(sel_topics)
            if avail_sources:
                mask &= batch_df["source"].isin(sel_sources)
            f_batch = batch_df[mask].copy().reset_index(drop=True)

            # Dataset-level KPI Cards
            k1, k2, k3, k4, k5 = st.columns(5)
            tot = len(f_batch)
            p_c = (f_batch["sentiment"] == "Positive").sum()
            u_c = (f_batch["sentiment"] == "Neutral").sum()
            n_c = (f_batch["sentiment"] == "Negative").sum()
            avg_l = f_batch["latency_ms"].mean() if tot > 0 else 0

            k1.metric("Total Reviews", f"{tot:,}")
            k2.metric("🟢 Positive", f"{p_c} ({p_c/max(tot,1):.0%})")
            k3.metric("🟡 Neutral", f"{u_c} ({u_c/max(tot,1):.0%})")
            k4.metric("🔴 Negative", f"{n_c} ({n_c/max(tot,1):.0%})")
            k5.metric("Avg Latency", f"{avg_l:.1f} ms")

            # Batch Topic Cluster Breakdown Chart
            if tot > 0:
                st.markdown('<div class="section-title" style="margin-top: 18px;">📌 Topic Cluster vs. Sentiment Split</div>', unsafe_allow_html=True)
                cross = (
                    f_batch.groupby(["topic_label", "sentiment"])
                    .size()
                    .reset_index(name="count")
                )
                fig_topic_bar = px.bar(
                    cross,
                    x="topic_label",
                    y="count",
                    color="sentiment",
                    color_discrete_map=SENTIMENT_COLORS,
                    barmode="stack",
                    labels={"topic_label": "Topic", "count": "Review Count", "sentiment": "Sentiment"},
                )
                fig_topic_bar.update_layout(
                    template="plotly_white",
                    xaxis_tickangle=-25,
                    margin=dict(t=30, b=30, l=20, r=20),
                    height=360,
                    paper_bgcolor="#ffffff",
                    plot_bgcolor="#ffffff",
                    legend=dict(orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5),
                    legend_title_text="",
                )
                fig_topic_bar.update_traces(marker=dict(line=dict(color="#ffffff", width=1)))
                st.plotly_chart(fig_topic_bar, use_container_width=True)

            # Enriched Data Explorer Table & CSV Export
            st.markdown('<div class="section-title" style="margin-top: 18px;">📋 Enriched Data Explorer</div>', unsafe_allow_html=True)
            cols_show = [c for c in [
                "id", "source", "sentiment", "confidence", "latency_ms",
                "topic_id", "topic_label", "top_keywords", "text", "stream_a", "stream_b", "timestamp"
            ] if c in f_batch.columns]

            st.dataframe(
                f_batch[cols_show],
                use_container_width=True,
                height=320,
                column_config={
                    "sentiment": st.column_config.TextColumn("Sentiment"),
                    "confidence": st.column_config.ProgressColumn("Confidence", format="%.2f", min_value=0.0, max_value=1.0),
                    "latency_ms": st.column_config.NumberColumn("Latency (ms)", format="%.1f ms"),
                }
            )

            csv_data = f_batch[cols_show].to_csv(index=False).encode("utf-8")
            st.download_button(
                "📥 Download Analyzed CSV Report",
                data=csv_data,
                file_name="analyzed_sentiments_report.csv",
                mime="text/csv",
                type="primary",
            )
