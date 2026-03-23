import os
import re
import nltk
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from tools import clean_filename

DATA_DIR = "data/raw"
CACHE_DIR = "data/cache"


# ---------------------------
# Load book
# ---------------------------
def load_book(book_id):
    files = os.listdir(DATA_DIR)

    for f in files:
        if f.startswith(str(book_id) + "_"):
            path = os.path.join(DATA_DIR, f)
            with open(path, "r", encoding="utf-8") as file:
                return file.read()

    raise FileNotFoundError("Livre non trouvé. Télécharge-le d'abord.")


# ---------------------------
# Clean Gutenberg text
# ---------------------------
def clean_gutenberg(text):
    text = re.sub(r"\*\*\* START OF .* \*\*\*", "", text)
    text = re.sub(r"\*\*\* END OF .* \*\*\*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


# ---------------------------
# Split into sentences
# ---------------------------
def split_sentences(text):
    return nltk.sent_tokenize(text)


# ---------------------------
# Score sentences (TF-IDF)
# ---------------------------
def score_sentences(sentences):
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(sentences)

    scores = tfidf_matrix.sum(axis=1)
    return np.array(scores).flatten()


# ---------------------------
# Extract summary
# ---------------------------
def extract_summary(sentences, scores, top_n=5):
    top_indices = scores.argsort()[::-1][:top_n]
    top_indices = sorted(top_indices)

    return " ".join([sentences[i] for i in top_indices])


# ---------------------------
# Cache
# ---------------------------
def summary_cache_path(book_id):
    os.makedirs(CACHE_DIR, exist_ok=True)
    return os.path.join(CACHE_DIR, f"summary_{book_id}.txt")


def load_summary_cache(book_id):
    path = summary_cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return None


def save_summary_cache(book_id, summary):
    path = summary_cache_path(book_id)
    with open(path, "w", encoding="utf-8") as f:
        f.write(summary)


# ---------------------------
# MAIN FUNCTION
# ---------------------------
def summarize(book_id: str):
    cached = load_summary_cache(book_id)
    if cached:
        print("Loaded from cache")
        return cached

    text = load_book(book_id)
    text = clean_gutenberg(text)

    sentences = split_sentences(text)
    sentences = [s for s in sentences if len(s.split()) > 5]

    scores = score_sentences(sentences)
    summary = extract_summary(sentences, scores, top_n=5)

    save_summary_cache(book_id, summary)

    return summary