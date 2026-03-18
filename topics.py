import os
import json
import re
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from tools import download_book, clean_filename

# Make sure to run once:
# import nltk
# nltk.download('punkt')
# nltk.download('stopwords')

CACHE_DIR = ".cache"
RAW_DIR = "data/raw"
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(RAW_DIR, exist_ok=True)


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

    filtered_tokens = []
    for t in tokens:
        if t not in stop_words:
            if len(t) > 2:
                filtered_tokens.append(t)

    return " ".join(filtered_tokens)


# ---------------------------
# Split into sections
# ---------------------------
def split_sections(text: str):
    raw_sections = re.split(r"chapter\s+\w+", text)
    sections = []

    for s in raw_sections:
        s = s.strip()
        if len(s.split()) > 50:
            sections.append(s)

    return sections


# ---------------------------
# Extract top words
# ---------------------------
def extract_topics(sections, top_k=10):
    vectorizer = TfidfVectorizer(max_features=1000)
    tfidf_matrix = vectorizer.fit_transform(sections)
    feature_names = vectorizer.get_feature_names_out()

    results = {}
    for i in range(tfidf_matrix.shape[0]):
        row = tfidf_matrix[i]
        scores = row.toarray()[0]

        # Tri manuel pour obtenir les indices des top mots
        top_indices = []
        for j in range(len(scores)):
            top_indices.append((scores[j], j))

        # Tri décroissant par score
        for m in range(len(top_indices)):
            for n in range(m + 1, len(top_indices)):
                if top_indices[m][0] < top_indices[n][0]:
                    top_indices[m], top_indices[n] = top_indices[n], top_indices[m]

        top_words = []
        count = 0
        for score, idx in top_indices:
            if count < top_k:
                top_words.append(feature_names[idx])
                count += 1
            else:
                break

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
def topics(book_id: int):
    # Check cache
    cached = load_cache(book_id)
    if cached:
        print("Loaded from cache")
        return cached

    # Download book if needed
    download_book(book_id)

    # Find the file path
    safe_title = clean_filename("unknown")  # fallback
    # Cherche le fichier correspondant dans RAW_DIR
    for fname in os.listdir(RAW_DIR):
        if fname.startswith(str(book_id) + "_"):
            safe_title = fname[len(str(book_id)) + 1:-4]  # retire id_ et .txt
            file_path = os.path.join(RAW_DIR, fname)
            break

    # Lire le texte
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    text = clean_gutenberg(text)
    text = preprocess(text)
    sections = split_sections(text)
    results = extract_topics(sections)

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

    book_id = int(sys.argv[2])
    result = topics(book_id)

    print(json.dumps(result, indent=2))