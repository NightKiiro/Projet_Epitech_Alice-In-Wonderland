import os
import re
import json
from typing import List, Dict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


RAW_DATA_DIR = "data/raw"
CACHE_DIR = "cache"


def find_book_file(query: str) -> str:
    """
    Trouve un livre par ID ou par nom dans data/raw
    """
    if not os.path.exists(RAW_DATA_DIR):
        raise FileNotFoundError("Le dossier data/raw est introuvable.")

    if query.isdigit():
        for filename in os.listdir(RAW_DATA_DIR):
            if filename.startswith(query + "_") or filename == f"{query}.txt":
                return os.path.join(RAW_DATA_DIR, filename)
        raise FileNotFoundError(f"Livre avec ID {query} non trouvé.")

    query = query.lower()

    for filename in os.listdir(RAW_DATA_DIR):
        if query in filename.lower():
            return os.path.join(RAW_DATA_DIR, filename)

    raise FileNotFoundError(f"Livre '{query}' non trouvé.")


def get_all_book_files() -> List[str]:
    """
    Retourne tous les fichiers .txt présents dans data/raw
    """
    files = [
        os.path.join(RAW_DATA_DIR, f)
        for f in os.listdir(RAW_DATA_DIR)
        if f.endswith(".txt")
    ]

    if not files:
        raise FileNotFoundError("Aucun livre trouvé dans data/raw.")

    return sorted(files)


def clean_gutenberg_text(text: str) -> str:
    """
    Nettoyage du texte Gutenberg
    """
    start_pattern = r"\*\*\* START OF (THIS|THE) PROJECT GUTENBERG EBOOK .*?\*\*\*"
    end_pattern = r"\*\*\* END OF (THIS|THE) PROJECT GUTENBERG EBOOK .*?\*\*\*"

    start_match = re.search(start_pattern, text, flags=re.IGNORECASE | re.DOTALL)
    end_match = re.search(end_pattern, text, flags=re.IGNORECASE | re.DOTALL)

    if start_match:
        text = text[start_match.end():]

    if end_match:
        text = text[:end_match.start()]

    text = text.lower()
    text = re.sub(r"\s+", " ", text).strip()

    return text


def load_book_text(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def file_label(path: str) -> str:
    """
    Transforme un chemin en label lisible
    """
    return os.path.basename(path).replace(".txt", "")


def compute_similar_books(query: str, top_n: int = 5) -> Dict:
    """
    Calcule la similarité entre un livre et tous les autres
    """
    target_path = find_book_file(query)
    all_paths = get_all_book_files()

    documents = []
    labels = []

    for path in all_paths:
        raw_text = load_book_text(path)
        clean_text = clean_gutenberg_text(raw_text)

        documents.append(clean_text)
        labels.append(file_label(path))

    # TF-IDF
    vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf_matrix = vectorizer.fit_transform(documents)

    # Trouver index du livre cible
    target_label = file_label(target_path)
    target_index = labels.index(target_label)

    # Similarité cosinus
    similarities = cosine_similarity(
        tfidf_matrix[target_index],
        tfidf_matrix
    ).flatten()

    # Construire les résultats
    results = []
    for i, score in enumerate(similarities):
        if i != target_index:
            results.append({
                "book": labels[i],
                "score": round(float(score), 4)
            })

    # Trier
    results.sort(key=lambda x: x["score"], reverse=True)

    return {
        "query": target_label,
        "similar_books": results[:top_n]
    }


def similar_from_book(query: str, top_n: int = 5) -> Dict:
    """
    Version avec cache JSON
    """
    os.makedirs(CACHE_DIR, exist_ok=True)

    target_path = find_book_file(query)
    target_label = file_label(target_path)

    cache_file = os.path.join(CACHE_DIR, f"similar_{target_label}.json")

    # Charger cache si existe
    if os.path.exists(cache_file):
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # Sinon calcul
    result = compute_similar_books(query, top_n)

    # Sauvegarde
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4)

    return result