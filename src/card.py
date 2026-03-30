import os
import json

from tools import get_book_info, load_book

from src.lexdiv import lexdiv_from_book
from src.entities import extract_entities_with_cache
from src.similar import similar_from_book
from src.summarize import summarize as summarize_book
from src.topics import clean_gutenberg, extract_topics


CACHE_DIR = "cache_cards"
os.makedirs(CACHE_DIR, exist_ok=True)


# Cache
def cache_path(book_id: str) -> str:
    return os.path.join(CACHE_DIR, f"card_{book_id}.json")


def load_cache(book_id: str):
    path = cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def save_cache(book_id: str, data: dict):
    path = cache_path(book_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# Main card
def build_card(book_id: str) -> dict:
    # Cache
    cached = load_cache(book_id)
    if cached:
        return cached

    # Info
    info = get_book_info(int(book_id))
    if info is None:
        raise Exception("Impossible de récupérer les infos du livre")

    # Load text
    text = load_book(book_id)

    # Lexical Diversity
    lexdiv = lexdiv_from_book(book_id)

    # Topics
    clean_text = clean_gutenberg(text)
    topics = extract_topics(clean_text)

    # Entities
    entities = extract_entities_with_cache(text, book_id)

    # Summurize
    summary = summarize_book(int(book_id))

    # Similar Book
    similar_raw = similar_from_book(book_id)
    similar = [b["book"] for b in similar_raw["similar_books"]]

    # Final Card
    card = {
        "info": {
            "id": str(info["id"]),
            "authors": ", ".join(info["authors"]),
            "bookshelves": "N/A"
        },
        "lexdiv": lexdiv,
        "topics": topics,
        "entities": entities,
        "summary": summary,
        "similar": similar
    }

    # Save cache
    save_cache(book_id, card)

    return card