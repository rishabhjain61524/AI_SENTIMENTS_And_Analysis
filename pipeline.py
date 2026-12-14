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

@st.cache_resource(show_spinner="Loading sentiment model …")
def load_sentiment_model():
    """Load a lightweight 3-class sentiment model from Hugging Face."""
    from transformers import pipeline as hf_pipeline

    # Primary: cardiffnlp/twitter-roberta-base-sentiment-latest  (3-class, fast)
    # Fallback chain keeps startup resilient.
    model_candidates = [
        "cardiffnlp/twitter-roberta-base-sentiment-latest",
        "finiteautomata/bertweet-base-sentiment-analysis",
    ]
    for model_name in model_candidates:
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
    # cardiffnlp labels
    "positive": "Positive",
    "neutral":  "Neutral",
    "negative": "Negative",
    # bertweet / other possible labels
    "pos": "Positive",
    "neu": "Neutral",
    "neg": "Negative",
    "POS": "Positive",
    "NEU": "Neutral",
    "NEG": "Negative",
    "LABEL_0": "Negative",
    "LABEL_1": "Neutral",
    "LABEL_2": "Positive",
}


def _normalise_label(raw_label: str) -> str:
    return _LABEL_MAP.get(raw_label, raw_label.capitalize())


def predict_sentiment(pipe, text: str):
    """Return (label, confidence, latency_ms) for a single text."""
    label, conf, lat, _ = predict_sentiment_full(pipe, text)
    return label, conf, lat


def predict_sentiment_full(pipe, text: str):
    """Return (label, confidence, latency_ms, probs_dict) for a single text."""
    cleaned = preprocess_stream_b(text)
    start = time.perf_counter()
    results = pipe(cleaned)
    elapsed_ms = (time.perf_counter() - start) * 1000

    scores = results[0] if isinstance(results[0], list) else results
    probs = {"Positive": 0.0, "Neutral": 0.0, "Negative": 0.0}
    for item in scores:
        norm = _normalise_label(item["label"])
        probs[norm] = round(float(item["score"]), 4)

    best = max(scores, key=lambda x: x["score"])
    best_label = _normalise_label(best["label"])
    return best_label, round(float(best["score"]), 4), round(elapsed_ms, 2), probs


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
        best = max(scores, key=lambda x: x["score"])
        labels.append(_normalise_label(best["label"]))
        confs.append(round(best["score"], 4))
        lats.append(avg_lat)
    return labels, confs, lats


# ---------------------------------------------------------------------------
# Topic Modeling  (cached with st.cache_resource)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner="Fitting topic model …")
def fit_topic_model(_docs: tuple):
    """Fit BERTopic on a tuple of docs (hashable for caching)."""
    from bertopic import BERTopic
    from sklearn.feature_extraction.text import CountVectorizer
    from umap import UMAP
    from hdbscan import HDBSCAN

    docs = list(_docs)

    umap_model = UMAP(
        n_neighbors=5,
        n_components=5,
        min_dist=0.0,
        metric="cosine",
        random_state=42,
    )
    hdbscan_model = HDBSCAN(
        min_cluster_size=3,
        min_samples=1,
        metric="euclidean",
        prediction_data=True,
    )
    vectorizer = CountVectorizer(stop_words="english", ngram_range=(1, 2))

    topic_model = BERTopic(
        umap_model=umap_model,
        hdbscan_model=hdbscan_model,
        vectorizer_model=vectorizer,
        min_topic_size=3,
        nr_topics="auto",
        verbose=False,
    )
    topics, probs = topic_model.fit_transform(docs)
    return topic_model, topics, probs


def get_topic_info(topic_model):
    """Return a tidy DataFrame of topic id, label, and top keywords."""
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

def run_pipeline(df: pd.DataFrame):
    """Run the full NLP pipeline on a DataFrame with a 'text' column.
    Returns enriched DataFrame.
    """
    pipe, model_name = load_sentiment_model()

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

    topic_info = get_topic_info(topic_model)
    topic_map = dict(zip(topic_info["topic_id"], topic_info["topic_label"]))
    kw_map = dict(zip(topic_info["topic_id"], topic_info["top_keywords"]))
    df["topic_label"] = df["topic_id"].map(topic_map).fillna("General")
    df["top_keywords"] = df["topic_id"].map(kw_map).fillna("")

    return df, topic_model, model_name

