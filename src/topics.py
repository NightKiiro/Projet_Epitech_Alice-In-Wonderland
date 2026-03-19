import os
import re
import json

from sklearn.feature_extraction.text import TfidfVectorizer
import numpy as np


CACHE_DIR = ".cache"
DATA_DIR = "data/raw"

os.makedirs(CACHE_DIR, exist_ok=True)


# ---------------------------
# Load book
# ---------------------------
def load_book(book_id: int) -> str:
    for file in os.listdir(DATA_DIR):
        if file.startswith(f"{book_id}_"):
            with open(os.path.join(DATA_DIR, file), "r", encoding="utf-8") as f:
                return f.read()

    raise Exception("Livre non trouvé. Utilise --download avant.")


# ---------------------------
# Clean Gutenberg
# ---------------------------
def clean_gutenberg(text: str) -> str:
    start = re.search(r"\*\*\* START OF.*\*\*\*", text)
    end = re.search(r"\*\*\* END OF.*\*\*\*", text)

    if start and end:
        return text[start.end():end.start()]
    return text


# ---------------------------
# Split sentences
# ---------------------------
def split_sentences(text: str):
    sentences = re.split(r'(?<=[.!?]) +', text)
    return [s.strip() for s in sentences if len(s.split()) > 5]


# ---------------------------
# Extractive summarization
# ---------------------------
def summarize_text(text: str, n_sentences=5):
    sentences = split_sentences(text)

    if len(sentences) < n_sentences:
        return " ".join(sentences)

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(sentences)

    scores = np.asarray(tfidf.sum(axis=1)).ravel()

    ranked = np.argsort(scores)[::-1][:n_sentences]
    ranked = sorted(ranked)

    summary = " ".join([sentences[i] for i in ranked])

    return summary


# ---------------------------
# Cache
# ---------------------------
def cache_path(book_id):
    return os.path.join(CACHE_DIR, f"summary_{book_id}.txt")


def load_cache(book_id):
    if os.path.exists(cache_path(book_id)):
        with open(cache_path(book_id), "r", encoding="utf-8") as f:
            return f.read()
    return None


def save_cache(book_id, data):
    with open(cache_path(book_id), "w", encoding="utf-8") as f:
        f.write(data)


# ---------------------------
# Main summarization feature
# ---------------------------
def summarize(book_id: int):
    cached = load_cache(book_id)
    if cached:
        print("Loaded from cache")
        return cached

    text = load_book(book_id)
    text = clean_gutenberg(text)

    summary = summarize_text(text)

    save_cache(book_id, summary)

    return summary


# =========================================================
# TOPIC MODELING
# =========================================================


def split_sections(text: str, n_sections: int = 10):

    paragraphs = [
        p.strip()
        for p in text.split("\n\n")
        if len(p.split()) > 20
    ]

    if len(paragraphs) == 0:
        return []

    if len(paragraphs) < n_sections:
        return [" ".join(paragraphs)]

    chunk_size = len(paragraphs) // n_sections

    sections = []
    for i in range(n_sections):
        start = i * chunk_size
        end = (i + 1) * chunk_size if i < n_sections - 1 else len(paragraphs)
        sections.append(" ".join(paragraphs[start:end]))

    return sections


def extract_topics(text: str, n_sections: int = 10, top_k: int = 10):

    sections = split_sections(text, n_sections)

    if not sections:
        return {}

    vectorizer = TfidfVectorizer(
        stop_words="english",
        max_features=5000
    )

    tfidf = vectorizer.fit_transform(sections)
    words = np.array(vectorizer.get_feature_names_out())

    topics = {}

    for i in range(len(sections)):
        row = tfidf[i].toarray().flatten()

        if row.sum() == 0:
            topics[i + 1] = []
            continue

        top_indices = row.argsort()[::-1][:top_k]
        topics[i + 1] = words[top_indices].tolist()

    return topics