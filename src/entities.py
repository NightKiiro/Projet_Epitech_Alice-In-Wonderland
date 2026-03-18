import spacy
from collections import Counter
import hashlib
import json
import os


nlp = spacy.load("en_core_web_trf",)
CACHE_DIR = "cache_entities"
os.makedirs(CACHE_DIR, exist_ok=True)

def is_valid_entity(ent):
    text = ent.text.strip()
    if len(text) < 3:
        return False
    
    if "Beau" in text or "Soo" in text:
        return False

    if text.isupper():
        return False

    if "\n" in text or "." in text:
        return False

    return True


def looks_like_character(ent):
    return any(token.pos_ == "PROPN" for token in ent)


def normalize(name):
    return name.strip()

def extract_entities(text):
    doc = nlp(text)
    char_counter = Counter()
    loc_counter = Counter()
    for ent in doc.ents:
        if not is_valid_entity(ent):
            continue

        name = normalize(ent.text)
        if ent.label_ == "PERSON" and looks_like_character(ent):
            char_counter[name] += 1

        elif ent.label_ in {"GPE", "LOC"}:
            loc_counter[name] += 1

    characters = {name for name, count in char_counter.items() if count >= 2}
    locations = {name for name, count in loc_counter.items() if count >= 1}
    return {
        "characters": sorted(characters),
        "locations": sorted(locations)
    }

def get_cache_path(book_id):
    filename = f"entities_{book_id}.json"
    return os.path.join(CACHE_DIR, filename)


def extract_entities_with_cache(text, book_id):
    path = get_cache_path(book_id)
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    result = extract_entities(text)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result