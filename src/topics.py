import os
import json
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize


CACHE_DIR = ".cache"
DATA_DIR = "data/raw"

os.makedirs(CACHE_DIR, exist_ok=True)


# ---------------------------
# Load book from local storage
# ---------------------------
def load_book(book_id: int) -> str:
    for file in os.listdir(DATA_DIR):
        if file.startswith(f"{book_id}_"):
            path = os.path.join(DATA_DIR, file)
            with open(path, "r", encoding="utf-8") as f:
                return f.read()

    raise Exception("Livre non trouvé. Utilise --download avant.")


# ---------------------------
# Remove Gutenberg headers
# ---------------------------
def clean_gutenberg(text: str) -> str:
    start = re.search(r"\*\*\* START OF.*\*\*\*", text)
    end = re.search(r"\*\*\* END OF.*\*\*\*", text)

    if start and end:
        return text[start.end():end.start()]
    return text


# ---------------------------
# Preprocessing
# ---------------------------
def preprocess(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z\s]", " ", text)

    tokens = word_tokenize(text)
    stop_words = set(stopwords.words("english"))

    tokens = [t for t in tokens if t not in stop_words and len(t) > 2]

    return " ".join(tokens)


# ---------------------------
# Split into sections
# ---------------------------
def split_sections(text: str):
    sections = re.split(r"chapter\s+\w+", text)

    return [s.strip() for s in sections if len(s.split()) > 50]


# ---------------------------
# Extract top words
# ---------------------------
def extract_topics(sections, top_k=10):
    vectorizer = TfidfVectorizer(max_features=1000)
    tfidf_matrix = vectorizer.fit_transform(sections)

    feature_names = vectorizer.get_feature_names_out()

    results = {}

    for i, row in enumerate(tfidf_matrix):
        scores = row.toarray()[0]

        top_indices = scores.argsort()[::-1][:top_k]
        top_words = [feature_names[idx] for idx in top_indices]

        results[i + 1] = top_words

    return results


# ---------------------------
# Cache
# ---------------------------
def cache_path(book_id):
    return os.path.join(CACHE_DIR, f"topics_{book_id}.json")


def load_cache(book_id):
    if os.path.exists(cache_path(book_id)):
        with open(cache_path(book_id), "r") as f:
            return json.load(f)
    return None


def save_cache(book_id, data):
    with open(cache_path(book_id), "w") as f:
        json.dump(data, f, indent=2)


# ---------------------------
# Main feature
# ---------------------------
def topics(book_id: int):
    cached = load_cache(book_id)
    if cached:
        print("Loaded from cache")
        return cached

    text = load_book(book_id)
    text = clean_gutenberg(text)
    text = preprocess(text)
    sections = split_sections(text)
    results = extract_topics(sections)

    save_cache(book_id, results)

    return results