import os
import re
import json
from collections import Counter



RAW_DATA_DIR = "data/raw"


def find_book_file(query: str) -> str:
    """
    Permet de trouver un livre par ID ou par nom
    """
    if query.isdigit():
        # recherche par ID
        for filename in os.listdir(RAW_DATA_DIR):
            if filename.startswith(query + "_") or filename == f"{query}.txt":
                return os.path.join(RAW_DATA_DIR, filename)
        raise FileNotFoundError(f"Livre avec ID {query} non trouvé")

    # recherche par nom
    query = query.lower()

    for filename in os.listdir(RAW_DATA_DIR):
        if query in filename.lower():
            return os.path.join(RAW_DATA_DIR, filename)

    raise FileNotFoundError(f"Livre '{query}' non trouvé")

def clean_gutenberg_text(text: str) -> str:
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


def tokenize_words(text: str) -> list[str]:
    return re.findall(r"[a-z]+(?:'[a-z]+)?", text)


def compute_lexdiv(tokens: list[str]) -> dict:
    if not tokens:
        return {
            "tok": 0,
            "typ": 0,
            "hap": 0,
            "ttr": 0.0,
            "mwl": 0.0,
            "mwf": 0.0,
        }

    frequencies = Counter(tokens)

    tok = len(tokens)
    typ = len(frequencies)
    hap = sum(1 for count in frequencies.values() if count == 1)
    ttr = typ / tok
    mwl = sum(len(token) for token in tokens) / tok
    mwf = tok / typ

    return {
        "tok": tok,
        "typ": typ,
        "hap": hap,
        "ttr": round(ttr, 4),
        "mwl": round(mwl, 4),
        "mwf": round(mwf, 4),
    }


CACHE_DIR = "cache"

def lexdiv_from_book(query: str) -> dict:
    os.makedirs(CACHE_DIR, exist_ok=True)

    # 1. Trouver le fichier d'abord
    path = find_book_file(query)

    # 2. Construire le nom du cache à partir du vrai fichier
    filename = os.path.basename(path).replace(".txt", "")
    cache_file = os.path.join(CACHE_DIR, f"lexdiv_{filename}.json")

    # 3. Si déjà calculé → charger
    if os.path.exists(cache_file):
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)

    # 4. Sinon → calcul
    with open(path, "r", encoding="utf-8") as file:
        raw_text = file.read()

    clean_text = clean_gutenberg_text(raw_text)
    tokens = tokenize_words(clean_text)

    result = compute_lexdiv(tokens)

    # 5. Sauvegarde
    with open(cache_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4)

    return result