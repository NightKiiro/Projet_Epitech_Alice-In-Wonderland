import os
import json
import re
import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize

CACHE_DIR = ".cache"
os.makedirs(CACHE_DIR, exist_ok=True)


# ---------------------------
# Load book from Gutenberg
# ---------------------------
def load_book(book_id: str) -> str:
    url = f"https://www.gutenberg.org/files/{book_id}/{book_id}-0.txt"
    response = requests.get(url)

    if response.status_code != 200:
        raise Exception(f"Failed to fetch book {book_id}")

    return response.text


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

    # remove very small sections
    sections = [s.strip() for s in sections if len(s.split()) > 50]

    return sections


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
# Cache handling
# ---------------------------
def cache_path(book_id):
    return os.path.join(CACHE_DIR, f"topics_{book_id}.json")


def load_cache(book_id):
    path = cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r") as f:
            return json.load(f)
    return None


def save_cache(book_id, data):
    with open(cache_path(book_id), "w") as f:
        json.dump(data, f, indent=2)


# ---------------------------
# Main feature
# ---------------------------
def topics(book_id: str):
    # Check cache
    cached = load_cache(book_id)
    if cached:
        print("Loaded from cache")
        return cached

    # Pipeline
    text = load_book(book_id)
    text = clean_gutenberg(text)
    text = preprocess(text)
    sections = split_sections(text)
    results = extract_topics(sections)

    # Save
    save_cache(book_id, results)

    return results


# ---------------------------
# CLI usage
# ---------------------------
if __name__ == "__main__":
    import sys

    if len(sys.argv) != 3 or sys.argv[1] != "--topics":
        print("Usage: python bookworm.py --topics <ID>")
        sys.exit(1)

    book_id = sys.argv[2]
    result = topics(book_id)

    print(json.dumps(result, indent=2))