import os
import re
import json
import numpy as np
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer

CACHE_DIR = "cache_summarize"
DATA_DIR = "data/raw"

os.makedirs(CACHE_DIR, exist_ok=True)

# ---------------
# LOAD BOOK
# ---------------
def load_book(book_id: int) -> str:
    for file in os.listdir(DATA_DIR):
        if file.startswith(f"{book_id}_"):
            with open(os.path.join(DATA_DIR, file), "r", encoding="utf-8") as f:
                return f.read()
    raise FileNotFoundError("Livre non trouvé. Utilise --download avant.")

# ---------------
# CLEAN GUTENBERG + TEXT
# ---------------
def clean_gutenberg(text: str) -> str:
    start = re.search(r"\*\*\* START OF.*\*\*\*", text)
    end = re.search(r"\*\*\* END OF.*\*\*\*", text)
    if start and end:
        text = text[start.end():end.start()]

    # nettoyage essentiel
    text = re.sub(r'CHAPTER\s+[IVXLC]+\.*', ' ', text)
    text = re.sub(r'_([^_]+)_', r'\1', text)
    text = re.sub(r'\n+', ' ', text)
    text = re.sub(r'\s+', ' ', text)

    return text.strip()

# ---------------
# SENTENCE SPLIT (CLEAN + FILTRE FORT)
# ---------------
def split_sentences(text: str):
    raw = re.split(r'(?<=[.!?]) +', text)

    sentences = []
    for s in raw:
        s = s.strip()

        if len(s.split()) < 10:
            continue
        if '"' in s or "“" in s or "”" in s:
            continue
        if " said " in s.lower():
            continue
        if s.endswith("?"):
            continue
        if any(x in s for x in [";", "_", ":"]):
            continue

        sentences.append(s)

    return sentences

# ---------------
# FIND MAIN SUBJECT
# ---------------
def find_subject(text: str) -> str:
    words = re.findall(r"\b[A-Z][a-z]+\b", text)

    excluded = {
        "The", "This", "That", "His", "Her", "Its", "It",
        "He", "She", "They", "One", "Two"
    }

    filtered = [w for w in words if w not in excluded]

    if not filtered:
        return None

    return Counter(filtered).most_common(1)[0][0]

# ---------------
# SUMMARIZATION (FINAL VERSION)
# ---------------
def summarize_text(text: str, n_sentences: int = 5) -> str:
    sentences = split_sentences(text)

    if len(sentences) == 0:
        return "No summary available."

    # TF-IDF scoring
    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf = vectorizer.fit_transform(sentences)
    scores = np.asarray(tfidf.sum(axis=1)).ravel()

    # pénalité longueur
    lengths = np.array([len(s.split()) for s in sentences])
    scores = scores / (lengths + 1)

    # meilleures phrases (on prend large puis on filtre)
    top_idx = np.argsort(scores)[::-1][:8]
    selected = [sentences[i] for i in sorted(top_idx)]

    # nettoyage supplémentaire
    cleaned = []
    for s in selected:
        if any(x in s for x in ["!", "—"]):
            continue
        cleaned.append(s)

    if len(cleaned) < 3:
        cleaned = selected[:3]

    # ==============================
    # STRUCTURE NARRATIVE
    # ==============================
    subject = find_subject(text)
    if not subject:
        subject = "the main character"

    beginning = cleaned[0]
    middle = cleaned[len(cleaned)//2]
    end = cleaned[-1]

    def simplify(s):
        s = re.sub(r'^[A-Z][a-z]+\s+', '', s)
        return s.strip()

    beginning = simplify(beginning)
    middle = simplify(middle)
    end = simplify(end)

    # ==============================
    # GÉNÉRATION FINALE
    # ==============================
    summary = (
        f"The story follows {subject}, who {beginning.lower()}\n"
        f"As the story progresses, {middle.lower()}\n"
        f"In the end, {end.lower()}\n"
    )

    return summary

# ---------------
# CACHE JSON
# ---------------
def cache_path(book_id: int) -> str:
    return os.path.join(CACHE_DIR, f"summary_{book_id}.json")

def load_cache(book_id: int):
    path = cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("value")
    return None

def save_cache(book_id: int, summary: str):
    path = cache_path(book_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"value": summary}, f, ensure_ascii=False, indent=3)

# ---------------
# MAIN FUNCTION
# ---------------
def summarize(book_id: int) -> str:
    cached = load_cache(book_id)
    if cached:
        return cached

    text = load_book(book_id)
    text = clean_gutenberg(text)

    summary = summarize_text(text, n_sentences=5)

    save_cache(book_id, summary)
    return summary