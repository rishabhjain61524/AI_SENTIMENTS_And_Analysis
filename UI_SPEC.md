# UI_SPEC.md — Sentix AI

## 1. Pages & Views
1. **Overview / Live Inspector (`app.py` / `pages/1_Live_Inspector.py`)**
   - Global top KPIs (from batch dataset): `Total Reviews`, `Dominant Sentiment`, `Avg Latency`, `Active Topics`
   - Single-text inference form (`st.text_area`, `Run Analysis` button, `Clear` button)
   - Single-text KPIs: `Sentiment`, `Category`, `Latency`, `Topic Cluster`
   - Dual-stream preprocessing comparison: `Stream A — Lexical`, `Stream B — Contextual`
   - Side-by-side Plotly charts: `Probability Distribution` (Donut) and `Confidence Comparison` (Bar)
2. **Live Google News (`pages/2_Google_News.py`)**
   - Search form: `Query` (`st.text_input`), `Timeframe` (`st.selectbox`), `Articles` (`st.slider`), `Fetch Live News` (`st.button`)
   - News KPIs: `Articles`, `Category`, `Pos / Neg`, `Avg Latency`
   - Side-by-side Plotly charts: `Sentiment Distribution` (Donut) and `Topics vs. Sentiment` (Stacked Bar)
   - `Live News Data` (`st.dataframe`) + `Export CSV` (`st.download_button`)
3. **Batch Analytics (`pages/3_Batch_Analytics.py`)**
   - Sidebar / global controls: `Sentiment Model Engine` (`st.selectbox`), `Upload CSV` (`st.file_uploader`), `Filter Sentiment` (`st.multiselect`), `Filter Source` (`st.multiselect`), `Filter Topic` (`st.multiselect`)
   - Side-by-side Plotly charts: `Sentiment Distribution` (Donut) and `Topics vs. Sentiment` (Stacked Bar)
   - `Enriched Dataset` (`st.dataframe`) + `Export CSV` (`st.download_button`)

## 2. Inputs, Controls & Session-State Keys
| Control | Widget | Session-State Key | Default |
| :--- | :--- | :--- | :--- |
| Model Engine | `st.selectbox` | `selected_model_label` (or widget state) | Index `0` (`tinybert_yelp_full_3class`) |
| Upload CSV | `st.file_uploader` | — | `None` (falls back to `sample_reviews.csv`) |
| Filter Sentiment | `st.multiselect` | — | All unique sentiments |
| Filter Source | `st.multiselect` | — | All unique sources |
| Filter Topic | `st.multiselect` | — | All unique topic labels |
| Single-Text Input | `st.text_area` | — | `""` |
| Single-Text Result | `st.session_state` | `last_analysis` | `None` |
| News Query | `st.text_input` | — | `""` |
| News Timeframe | `st.selectbox` | — | `"Last 7 Days (7d)"` |
| News Article Count | `st.slider` | — | `20` (`10`–`50`, step `5`) |
| News Results | `st.session_state` | `news_results` | `None` |

## 3. Logic Layer Functions (`pipeline.py` & `backend_legacy/loaders.py`)
- `get_available_models() -> list[tuple[str, str]]`
- `load_sentiment_model(selected_model: str = None) -> tuple[Pipeline, str]`
- `predict_sentiment_full(pipe, text: str) -> tuple[str, float, float, dict[str, float]]`
- `predict_domain_category(text: str) -> tuple[str, float]`
- `predict_topic_single(topic_model, text: str) -> tuple[int, str]`
- `preprocess_stream_a(text: str) -> str`
- `preprocess_stream_b(text: str) -> str`
- `run_pipeline(df: pd.DataFrame, model_path: str = None) -> tuple[pd.DataFrame, BERTopic, str]`
- `fetch_google_news(query: str, period: str = "7d", max_results: int = 25) -> pd.DataFrame`
- Cached UI loaders (moved verbatim to `backend_legacy/loaders.py`):
  - `load_sample_csv_bytes() -> bytes`
  - `analyze_batch(file_bytes: bytes, model_path: str) -> tuple[pd.DataFrame | None, BERTopic | None, str]`
  - `fetch_and_analyze_news(query: str, period: str, max_results: int, model_path: str) -> tuple[pd.DataFrame | None, str | None]`
  - `get_base_topic_model() -> BERTopic | None`

## 4. Charts & Tables
1. **Single-Text Probability Distribution:** Donut (`hole=0.62`), centered winning label + %, `Positive`/`Neutral`/`Negative`.
2. **Single-Text Confidence Comparison:** Bar chart with percentage labels on top.
3. **Google News Sentiment Distribution:** Donut (`hole=0.60`), centered total articles, `Positive`/`Neutral`/`Negative`.
4. **Google News Topics vs. Sentiment:** Stacked bar chart (`topic_label` vs `count`, colored by `sentiment`).
5. **Google News Data Table:** `st.dataframe` (`id`, `source`, `category`, `category_confidence`, `sentiment`, `confidence`, `topic_label`, `text`, `timestamp`) + CSV export.
6. **Batch Sentiment Distribution:** Donut (`hole=0.60`), centered total reviews.
7. **Batch Topics vs. Sentiment:** Stacked bar chart (`topic_label` vs `count`, colored by `sentiment`).
8. **Batch Enriched Dataset Table:** `st.dataframe` (`id`, `source`, `category`, `category_confidence`, `sentiment`, `confidence`, `latency_ms`, `topic_label`, `text`) + CSV export.
