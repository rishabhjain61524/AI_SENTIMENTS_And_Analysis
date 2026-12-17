"""
NLP Pipeline for Text Mining and Sentiment Analysis
=====================================================
Dual-stream preprocessing, TinyBERT sentiment analysis, and BERTopic topic modeling.
"""

import os
os.environ["TOKENIZERS_PARALLELISM"] = "false"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import re
import time
import string
import warnings

import nltk
import numpy as np
import pandas as pd
import streamlit as st
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

warnings.filterwarnings("ignore")

# ---------------------------------------------------------------------------
# NLTK bootstrap (download once, cached on disk)
# ---------------------------------------------------------------------------
_NLTK_DATA = ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]

def _ensure_nltk():
    for pkg in _NLTK_DATA:
        nltk.download(pkg, quiet=True)

_ensure_nltk()

# ---------------------------------------------------------------------------
# Dual-Stream Preprocessing
# ---------------------------------------------------------------------------

_stop_words = set(stopwords.words("english"))
_lemmatizer = WordNetLemmatizer()


def preprocess_stream_a(text: str) -> str:
    """Stream A – heavy cleaning for keyword / TF-IDF stats.
    Lowercasing, punctuation removal, stop-word removal, lemmatization.
    """
    text = text.lower()
    text = re.sub(rf"[{re.escape(string.punctuation)}]", " ", text)
    tokens = text.split()
    tokens = [_lemmatizer.lemmatize(t) for t in tokens if t not in _stop_words and len(t) > 1]
    return " ".join(tokens)


def preprocess_stream_b(text: str) -> str:
    """Stream B – minimal, case-preserving cleaning for transformer inference.
    Only strips excess whitespace and stray control chars.
    """
    text = re.sub(r"[\r\n\t]+", " ", text)
    text = re.sub(r"\s{2,}", " ", text)
    return text.strip()


# ---------------------------------------------------------------------------
# Sentiment Engine  (cached with st.cache_resource)
# ---------------------------------------------------------------------------

def get_available_models():
    """Return ordered list of (display_label, model_path) for installed local & HF models."""
    candidates = [
        ("TinyBERT Full 3-Class — Balanced (tinybert_yelp_full_3class)", "./tinybert_yelp_full_3class"),
        ("TinyBERT ABSA — Mixed Sentiment (tinybert_absa_model)", "./tinybert_absa_model"),
        ("Conflict Detector — Mixed/Contrast (Copy of Copy of conflict_detector_antigravity)", "./Copy of Copy of conflict_detector_antigravity"),
        ("Combined Multi-Domain (tinybert_yelp_new_combined)", "./tinybert_yelp_new_combined"),
        ("Yelp 30k 3-Class (tinybert_yelp_3class)", "./tinybert_yelp_3class"),
        ("Amazon Reviews (amazon_review_with_sentiment_saved)", "./amazon_review_with_sentiment_saved"),
        ("Hotel Reviews (hotel_reviews_classified (2)_saved)", "./hotel_reviews_classified (2)_saved"),
        ("Hotel Reviews ML (hotel_reviews_ml_ready_saved)", "./hotel_reviews_ml_ready_saved"),
        ("IMDb Movies (IMDB-Dataset_saved)", "./IMDB-Dataset_saved"),
        ("MovieLens Ratings (movies_ratings_ml_ready_saved)", "./movies_ratings_ml_ready_saved"),
        ("Reddit Comments (reddit_comments_classified (1)_saved)", "./reddit_comments_classified (1)_saved"),
    ]
    available = [(lbl, path) for lbl, path in candidates if os.path.isdir(path)]
    available.append(("Twitter-RoBERTa (Hugging Face)", "cardiffnlp/twitter-roberta-base-sentiment-latest"))
    return available


_ENSEMBLE_WEIGHTS = {
    "./tinybert_yelp_full_3class": 4.0,
    "./tinybert_absa_model": 2.5,
    "./Copy of Copy of conflict_detector_antigravity": 2.0,
    "./tinybert_yelp_3class": 2.0,
    "./IMDB-Dataset_saved": 1.5,
    "./reddit_comments_classified (1)_saved": 1.5,
    "./movies_ratings_ml_ready_saved": 1.0,
    "./tinybert_yelp_new_combined": 0.5,
    "./amazon_review_with_sentiment_saved": 0.5,
    "./hotel_reviews_classified (2)_saved": 0.5,
    "./hotel_reviews_ml_ready_saved": 0.5,
}


class EnsembleSentimentPipeline:
    """Combines all local fine-tuned TinyBERT models into one weighted 3-class ensemble."""

    def __init__(self, pipes_and_weights):
        self.models = pipes_and_weights

    def __call__(self, texts, batch_size: int = 16):
        is_single = isinstance(texts, str)
        batch_texts = [texts] if is_single else list(texts)
        n = len(batch_texts)
        agg_list = [{"Positive": 0.0, "Mixed / Neutral": 0.0, "Negative": 0.0} for _ in range(n)]
        total_w = 0.0

        for pipe, w in self.models:
            preds = pipe(batch_texts, batch_size=batch_size) if not is_single else pipe(batch_texts)
            for i, r in enumerate(preds):
                scores = r if isinstance(r, list) else [r]
                _, _, probs = _aggregate_probs(scores)
                for k in ("Positive", "Mixed / Neutral", "Negative"):
                    agg_list[i][k] += w * probs[k]
            total_w += w

        out = []
        for agg in agg_list:
            out.append([
                {"label": k, "score": agg[k] / max(total_w, 1e-9)}
                for k in ("Positive", "Mixed / Neutral", "Negative")
            ])
        return out


@st.cache_resource(show_spinner="Loading combined sentiment models …")
def load_sentiment_model(selected_model: str = None):
    """Load the combined multi-domain TinyBERT ensemble (or a specific model if requested)."""
    from transformers import pipeline as hf_pipeline

    if selected_model is None or selected_model == "ensemble":
        local_paths = [p for _, p in get_available_models() if p.startswith("./")]
        loaded = []
        for path in local_paths:
            try:
                p = hf_pipeline(
                    "sentiment-analysis",
                    model=path,
                    tokenizer=path,
                    top_k=None,
                    truncation=True,
                    max_length=512,
                )
                loaded.append((p, _ENSEMBLE_WEIGHTS.get(path, 1.0)))
            except Exception:
                continue
        if loaded:
            return EnsembleSentimentPipeline(loaded), f"Combined TinyBERT Ensemble ({len(loaded)} Models)"

    model_candidates = []
    if selected_model and selected_model != "ensemble":
        model_candidates.append(selected_model)
    model_candidates.extend([
        "./tinybert_yelp_full_3class",
        "./tinybert_yelp_3class",
        "./tinybert_yelp_new_combined",
        "cardiffnlp/twitter-roberta-base-sentiment-latest",
        "finiteautomata/bertweet-base-sentiment-analysis",
    ])
    # Deduplicate while preserving order
    seen = set()
    ordered = [m for m in model_candidates if not (m in seen or seen.add(m))]

    for model_name in ordered:
        try:
            pipe = hf_pipeline(
                "sentiment-analysis",
                model=model_name,
                tokenizer=model_name,
                top_k=None,          # return all class scores
                truncation=True,
                max_length=512,
            )
            return pipe, model_name
        except Exception:
            continue
    raise RuntimeError("Could not load any sentiment model.")


_LABEL_MAP = {
    # Standard 3-class
    "positive": "Positive",
    "neutral":  "Mixed / Neutral",
    "negative": "Negative",
    "Positive": "Positive",
    "Neutral":  "Mixed / Neutral",
    "Negative": "Negative",
    # Hotel models (+ve / -ve)
    "+ve": "Positive",
    "-ve": "Negative",
    # Reddit / Sentiment140 / Conflict Detector style (0 = Negative, 1 = Mixed / Neutral, 4 = Positive)
    "0": "Negative",
    "1": "Mixed / Neutral",
    "4": "Positive",
    # MovieLens star ratings (0.5 - 5.0)
    "0.5": "Negative", "1.0": "Negative", "1.5": "Negative", "2.0": "Negative",
    "2.5": "Mixed / Neutral",  "3.0": "Mixed / Neutral",  "3.5": "Mixed / Neutral",
    "4.0": "Positive", "4.5": "Positive", "5.0": "Positive",
    # bertweet / generic
    "pos": "Positive", "neu": "Mixed / Neutral", "neg": "Negative",
    "POS": "Positive", "NEU": "Mixed / Neutral", "NEG": "Negative",
    "LABEL_0": "Negative",
    "LABEL_1": "Mixed / Neutral",
    "LABEL_2": "Positive",
}


def _normalise_label(raw_label: str) -> str:
    return _LABEL_MAP.get(str(raw_label).strip(), str(raw_label).capitalize())


def predict_sentiment(pipe, text: str):
    """Return (label, confidence, latency_ms) for a single text."""
    label, conf, lat, _ = predict_sentiment_full(pipe, text)
    return label, conf, lat


def _aggregate_probs(scores):
    probs = {"Positive": 0.0, "Mixed / Neutral": 0.0, "Negative": 0.0}
    for item in scores:
        norm = _normalise_label(item["label"])
        if norm in probs:
            probs[norm] += float(item["score"])
    probs = {k: round(v, 4) for k, v in probs.items()}

    best_label = max(probs, key=probs.get)
    best_conf = probs[best_label]

    # Mixed / Conflict polarity rule: if both Positive and Negative are strongly
    # present (>= 25% each) or top polarity confidence is below 48%, classify as Mixed / Neutral.
    pos_p, neg_p, mix_p = probs["Positive"], probs["Negative"], probs["Mixed / Neutral"]
    if (pos_p >= 0.25 and neg_p >= 0.25) or best_conf < 0.48:
        best_label = "Mixed / Neutral"
        best_conf = round(max(mix_p, min(0.95, pos_p + neg_p - abs(pos_p - neg_p) + mix_p)), 4)

    return best_label, best_conf, probs


def predict_sentiment_full(pipe, text: str):
    """Return (label, confidence, latency_ms, probs_dict) for a single text."""
    cleaned = preprocess_stream_b(text)
    start = time.perf_counter()
    results = pipe(cleaned)
    elapsed_ms = (time.perf_counter() - start) * 1000

    scores = results[0] if isinstance(results[0], list) else results
    best_label, best_conf, probs = _aggregate_probs(scores)
    return best_label, best_conf, round(elapsed_ms, 2), probs


def predict_sentiment_batch(pipe, texts):
    """Batch inference – passes all texts through pipeline with batching for high speed."""
    cleaned = [preprocess_stream_b(t) for t in texts]
    start = time.perf_counter()
    results = pipe(cleaned, batch_size=16)
    total_ms = (time.perf_counter() - start) * 1000
    avg_lat = round(total_ms / max(len(texts), 1), 2)

    labels, confs, lats = [], [], []
    for r in results:
        scores = r if isinstance(r, list) else [r]
        best_label, best_conf, _ = _aggregate_probs(scores)
        labels.append(best_label)
        confs.append(best_conf)
        lats.append(avg_lat)
    return labels, confs, lats


# ---------------------------------------------------------------------------
# Topic Modeling  (cached with st.cache_resource)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Fitting topic model …")
def fit_topic_model(docs_tuple: tuple):
    """Fit BERTopic on a tuple of docs (hashable for caching)."""
    from bertopic import BERTopic
    from sklearn.feature_extraction.text import CountVectorizer
    from umap import UMAP
    from hdbscan import HDBSCAN

    docs = [str(d) for d in docs_tuple]
    n_docs = len(docs)
    n_unique = len({d.strip().lower() for d in docs if d.strip()})

    # UMAP spectral/simplicial embedding requires enough unique documents
    if n_docs < 6 or n_unique < 6:
        return None, [0] * n_docs, None

    try:
        umap_model = UMAP(
            n_neighbors=min(5, max(2, n_unique - 2)),
            n_components=min(5, max(2, min(n_docs, n_unique) - 2)),
            min_dist=0.0,
            metric="cosine",
            random_state=42,
        )
        hdbscan_model = HDBSCAN(
            min_cluster_size=min(3, max(2, n_docs // 3)),
            min_samples=1,
            metric="euclidean",
            prediction_data=True,
        )
        vectorizer = CountVectorizer(stop_words="english", ngram_range=(1, 2))

        topic_model = BERTopic(
            umap_model=umap_model,
            hdbscan_model=hdbscan_model,
            vectorizer_model=vectorizer,
            min_topic_size=min(3, max(2, n_docs // 2)),
            nr_topics=None,
            verbose=False,
        )
        topics, probs = topic_model.fit_transform(docs)
        return topic_model, topics, probs
    except Exception:
        # Fallback cleanly when UMAP/HDBSCAN fails on sparse or near-duplicate inputs
        return None, [0] * n_docs, None


def get_topic_info(topic_model):
    """Return a tidy DataFrame of topic id, label, and top keywords."""
    if topic_model is None:
        return pd.DataFrame([{"topic_id": 0, "topic_label": "0_general_news", "top_keywords": ""}])
    info = topic_model.get_topic_info()
    rows = []
    for _, row in info.iterrows():
        tid = row["Topic"]
        if tid == -1:
            label = "Outlier / Unclustered"
        else:
            label = row.get("Name", f"Topic {tid}")
        # top c-TF-IDF keywords
        try:
            kws = topic_model.get_topic(tid)
            kw_str = ", ".join([w for w, _ in kws[:6]])
        except Exception:
            kw_str = ""
        rows.append({"topic_id": tid, "topic_label": label, "top_keywords": kw_str})
    return pd.DataFrame(rows)


def predict_topic_single(topic_model, text: str):
    """Predict topic for a single new document safely."""
    try:
        topics, _ = topic_model.transform([text])
        tid = int(topics[0])
        kws = topic_model.get_topic(tid)
        kw_str = ", ".join([w for w, _ in kws[:6]]) if kws else ""
    except Exception:
        tid = 0
        try:
            kws = topic_model.get_topic(0)
            kw_str = ", ".join([w for w, _ in kws[:6]]) if kws else ""
        except Exception:
            kw_str = ""
    return tid, kw_str


# ---------------------------------------------------------------------------
# Full Pipeline Runner
# ---------------------------------------------------------------------------

def run_pipeline(df: pd.DataFrame, model_path: str = None):
    """Run the full NLP pipeline on a DataFrame with a 'text' column.
    Returns enriched DataFrame.
    """
    pipe, model_name = load_sentiment_model(model_path)

    # Clean and reset index
    df = df.copy().reset_index(drop=True)
    df["stream_a"] = df["text"].astype(str).apply(preprocess_stream_a)
    df["stream_b"] = df["text"].astype(str).apply(preprocess_stream_b)

    # Sentiment inference (on Stream B)
    texts = df["stream_b"].tolist()
    labels, confs, lats = predict_sentiment_batch(pipe, texts)
    
    # Assign safely matching length
    n = len(df)
    df["sentiment"] = labels[:n]
    df["confidence"] = confs[:n]
    df["latency_ms"] = lats[:n]

    # Topic modeling (on raw text)
    docs_tuple = tuple(df["text"].tolist())
    topic_model, topics, probs = fit_topic_model(docs_tuple)
    df["topic_id"] = list(topics)[:n]

    if topic_model is None:
        from collections import Counter
        tokens = [w for s in df["stream_a"].tolist() for w in str(s).split() if len(w) > 2]
        top_words = [w for w, _ in Counter(tokens).most_common(4)]
        fallback_label = "0_" + "_".join(top_words) if top_words else "0_general_topic"
        df["topic_label"] = fallback_label
        df["top_keywords"] = ", ".join(top_words)
    else:
        topic_info = get_topic_info(topic_model)
        topic_map = dict(zip(topic_info["topic_id"], topic_info["topic_label"]))
        kw_map = dict(zip(topic_info["topic_id"], topic_info["top_keywords"]))
        df["topic_label"] = df["topic_id"].map(topic_map).fillna("General")
        df["top_keywords"] = df["topic_id"].map(kw_map).fillna("")

    # Semantic domain / category classification
    cats, cat_confs = predict_domain_categories_batch(df["stream_b"].tolist())
    df["category"] = cats[:n]
    df["category_confidence"] = cat_confs[:n]

    return df, topic_model, model_name


# ---------------------------------------------------------------------------
# Semantic Domain / Category Classifier (uses all-MiniLM-L6-v2)
# ---------------------------------------------------------------------------

_DOMAIN_PROTOTYPES = {
    "Political News": "government, elections, political parties, parliament, ministers, legislation, policy, campaign, voting, cabinet",
    "Economic News": "business, economy, inflation, GDP, stock market, employment, banking, trade, finance, corporate earnings, pricing",
    "Sports News": "cricket, football, Olympics, tennis, tournament, match, stadium, athlete, player, coach, championship, league, IPL",
    "Entertainment News": "movies, film, television, celebrities, music, awards, box office, Netflix, cinema, actor, concert, series",
    "Crime News": "criminal cases, police, arrest, murder, theft, fraud, court, investigation, law enforcement, verdict, accused",
    "Educational News": "schools, colleges, universities, examinations, board exams, students, scholarships, education policy, curriculum",
    "Health News": "medical discoveries, diseases, hospitals, healthcare, public health, doctors, vaccines, medicine, clinical, fitness",
    "Science & Technology": "scientific research, space, ISRO, NASA, inventions, artificial intelligence, AI, smartphones, software, gadget, technology",
    "Environmental News": "climate change, pollution, air quality, wildlife, conservation, floods, earthquakes, natural disasters, sustainability",
    "International News": "global affairs, foreign diplomacy, treaties, international conflict, United Nations, foreign countries, overseas",
    "Local News": "city events, municipal, district, town, traffic, local administration, regional civic updates, mayor, neighborhood",
    "National News": "nationwide developments, national infrastructure, country-wide policy, railways, highways, federal announcement",
    "Social News": "social issues, public welfare, community developments, NGOs, charity, civic rights, housing, inequality",
    "Food & Restaurants": "food, restaurant, dining, cafe, menu, chef, meal, dish, taste, cuisine, pizza, burger, healthy food",
    "Travel & Hospitality": "hotel, travel, flight, Airbnb, booking, room, vacation, resort, tourism, hospitality, sightseeing",
    "Product Review": "customer support, service, refund, delivery, order, shipping, staff, helpdesk, warranty, return",
}


@st.cache_resource(show_spinner=False)
def _load_domain_embedder():
    from sentence_transformers import SentenceTransformer

    embedder = SentenceTransformer("all-MiniLM-L6-v2")
    labels = list(_DOMAIN_PROTOTYPES.keys())
    proto_texts = list(_DOMAIN_PROTOTYPES.values())
    proto_embs = embedder.encode(proto_texts, normalize_embeddings=True)
    return embedder, labels, proto_embs


def _scores_to_category(sims: np.ndarray):
    # Temperature-scaled softmax over cosine similarities for crisp confidence %
    scaled = sims * 15.0
    exp_s = np.exp(scaled - np.max(scaled))
    probs = exp_s / exp_s.sum()
    best_idx = int(np.argmax(probs))
    return best_idx, round(float(probs[best_idx]), 4)


def predict_domain_category(text: str):
    """Return (category_label, confidence) for a single text."""
    embedder, labels, proto_embs = _load_domain_embedder()
    vec = embedder.encode([preprocess_stream_b(text)], normalize_embeddings=True)[0]
    sims = np.dot(proto_embs, vec)
    best_idx, conf = _scores_to_category(sims)
    return labels[best_idx], conf


def predict_domain_categories_batch(texts):
    """Return (categories, confidences) for a list of texts."""
    if not texts:
        return [], []
    embedder, labels, proto_embs = _load_domain_embedder()
    vecs = embedder.encode([preprocess_stream_b(t) for t in texts], normalize_embeddings=True)
    sim_matrix = np.dot(vecs, proto_embs.T)
    cats, confs = [], []
    for sims in sim_matrix:
        best_idx, conf = _scores_to_category(sims)
        cats.append(labels[best_idx])
        confs.append(conf)
    return cats, confs


# ---------------------------------------------------------------------------
# Live Google News Fetcher
# ---------------------------------------------------------------------------

def fetch_google_news(query: str, period: str = "7d", max_results: int = 25) -> pd.DataFrame:
    """Fetch live Google News articles for a query & time period ('1d', '7d', '30d')."""
    # pyrefly: ignore[missing-import]
    from gnews import GNews

    google_news = GNews(language="en", period=period, max_results=max_results)
    articles = google_news.get_news(query)

    rows = []
    for idx, art in enumerate(articles or [], start=1):
        title = (art.get("title") or "").strip()
        desc = (art.get("description") or "").strip()
        # Combine title + description if description adds new text
        full_text = f"{title}. {desc}" if desc and desc not in title else title
        if not full_text:
            continue
        pub = art.get("publisher") or {}
        source_name = pub.get("title", "Google News") if isinstance(pub, dict) else str(pub)
        rows.append({
            "id": idx,
            "source": source_name,
            "text": full_text,
            "timestamp": art.get("published date", ""),
        })

    return pd.DataFrame(rows)

