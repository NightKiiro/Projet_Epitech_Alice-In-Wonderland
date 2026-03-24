import os
import re
import requests
import nltk
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


CACHE_DIR = ".cache"
os.makedirs(CACHE_DIR, exist_ok=True)


# ---------------------------
# Load book
# ---------------------------
def load_book(book_id: str) -> str:
    url = f"https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt"
    response = requests.get(url)

    if response.status_code != 200:
        raise Exception(f"Erreur téléchargement livre {book_id}")

    return response.text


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

    # garder ordre du texte
    top_indices = sorted(top_indices)

    summary = " ".join([sentences[i] for i in top_indices])
    return summary


# ---------------------------
# Cache
# ---------------------------
def cache_path(book_id):
    return os.path.join(CACHE_DIR, f"summary_{book_id}.txt")


def load_cache(book_id):
    path = cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r") as f:
            return f.read()
    return None


def save_cache(book_id, summary):
    with open(cache_path(book_id), "w") as f:
        f.write(summary)


# ---------------------------
# MAIN FUNCTION
# ---------------------------
def summarize(book_id: str, top_n: int = 5) -> str:
    # cache
    cached = load_cache(book_id)
    if cached:
        return cached

    # pipeline
    text = load_book(book_id)
    text = clean_gutenberg(text)

    sentences = split_sentences(text)
    sentences = [s for s in sentences if len(s.split()) > 5]

    scores = score_sentences(sentences)

    summary = extract_summary(sentences, scores, top_n)

    # save
    save_cache(book_id, summary)

    return summary


# ---------------------------
# CLI direct (optionnel)
# ---------------------------
if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3:
        print("Usage: python bookworm.py --summarize <book_id>")
        exit(1)

    book_id = sys.argv[1]
    print(summarize(book_id))