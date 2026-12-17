"""
Sentix AI — Live Google News Intelligence
==========================================
"""

import plotly.express as px
import streamlit as st

from ui.components import hero, section, stat
from ui.charts import APPLE_SENTIMENT_COLORS, render_chart
from backend_legacy.loaders import fetch_and_analyze_news

hero(
    eyebrow="Live Intelligence",
    title="News, understood.",
    lead="Fetch live English headlines from Google News, detect the domain, and surface sentiment across discovered topics.",
)

with st.container(border=True):
    nc1, nc2, nc3 = st.columns([2, 1, 1])
    with nc1:
        news_query = st.text_input("Query", placeholder="e.g., Gautam Gambhir, Nvidia, Electric Vehicles")
    with nc2:
        period_label = st.selectbox("Timeframe", ["Last 24 Hours (1d)", "Last 7 Days (7d)", "Last 30 Days (30d)"], index=1)
        period_map = {"Last 24 Hours (1d)": "1d", "Last 7 Days (7d)": "7d", "Last 30 Days (30d)": "30d"}
    with nc3:
        news_count = st.slider("Articles", 10, 50, 20, 5)
    fetch_btn = st.button("Fetch Live News", type="primary")

if "news_results" not in st.session_state:
    st.session_state["news_results"] = None

if fetch_btn:
    if news_query.strip():
        with st.status(f"Fetching news for '{news_query.strip()}'...", expanded=False) as status:
            ndf, _ = fetch_and_analyze_news(news_query.strip(), period_map[period_label], news_count, "ensemble")
            if ndf is None:
                status.update(label="No articles found", state="error")
                st.warning("No articles found for that query.")
                st.session_state["news_results"] = None
            else:
                st.session_state["news_results"] = {"query": news_query.strip(), "df": ndf}
                status.update(label=f"Analyzed {len(ndf)} articles", state="complete")
                st.toast(f"Analyzed {len(ndf)} articles.")
    else:
        st.warning("Enter a search query first.")

news_res = st.session_state.get("news_results")
if news_res is not None:
    ndf = news_res["df"]
    n_tot = len(ndf)
    n_pos = int((ndf["sentiment"] == "Positive").sum())
    n_neu = int((ndf["sentiment"] == "Mixed / Neutral").sum())
    n_neg = int((ndf["sentiment"] == "Negative").sum())
    dom_cat = ndf["category"].value_counts().index[0] if "category" in ndf.columns and n_tot > 0 else "General"
    dom_cat_conf = ndf.loc[ndf["category"] == dom_cat, "category_confidence"].mean() if "category" in ndf.columns and n_tot > 0 else 0.0

    section("Coverage Overview.", f"Results for \"{news_res['query']}\" across {n_tot} articles.")

    nk1, nk2, nk3, nk4 = st.columns(4)
    with nk1:
        stat("Articles", f"{n_tot}", news_res["query"])
    with nk2:
        stat("Category", dom_cat, f"{dom_cat_conf:.1%} match")
    with nk3:
        stat("Pos / Neg", f"{n_pos} / {n_neg}", f"{n_neu} Mixed / Neutral")
    with nk4:
        stat("Avg Latency", f"{ndf['latency_ms'].mean():.1f} ms", "Per article")

    c1, c2 = st.columns(2)
    with c1:
        n_sent_counts = ndf["sentiment"].value_counts().reset_index()
        n_sent_counts.columns = ["Sentiment", "Count"]
        fig_n_donut = px.pie(
            n_sent_counts, names="Sentiment", values="Count",
            color="Sentiment", color_discrete_map=APPLE_SENTIMENT_COLORS, hole=0.60,
        )
        fig_n_donut.update_traces(textinfo="percent", textposition="inside", marker=dict(line=dict(color="rgba(0,0,0,0)", width=2)))
        fig_n_donut.update_layout(
            height=320,
            annotations=[dict(text=f"<b>{n_tot}</b><br>Articles", x=0.5, y=0.5, font_size=15, font_color="#0071e3", showarrow=False)],
        )
        render_chart(fig_n_donut, title="Sentiment Distribution", caption="Share of Positive, Mixed / Neutral, and Negative articles.")

    with c2:
        n_cross = ndf.groupby(["topic_label", "sentiment"]).size().reset_index(name="count")
        fig_n_bar = px.bar(
            n_cross, x="topic_label", y="count", color="sentiment",
            color_discrete_map=APPLE_SENTIMENT_COLORS, barmode="stack",
            labels={"topic_label": "", "count": "Articles", "sentiment": ""},
        )
        fig_n_bar.update_layout(height=320, xaxis_tickangle=-25)
        render_chart(fig_n_bar, title="Topics vs. Sentiment", caption="Article counts grouped by BERTopic cluster.")

    section("Live News Data.", "Inspect individual articles and export the enriched dataset.")
    with st.container(border=True):
        n_cols = [c for c in ["id", "source", "category", "category_confidence", "sentiment", "confidence", "topic_label", "text", "timestamp"] if c in ndf.columns]
        st.dataframe(ndf[n_cols], use_container_width=True, height=340)
        st.download_button(
            "Export CSV",
            data=ndf[n_cols].to_csv(index=False).encode("utf-8"),
            file_name=f"google_news_{news_res['query'].replace(' ', '_')}.csv",
            mime="text/csv",
        )
