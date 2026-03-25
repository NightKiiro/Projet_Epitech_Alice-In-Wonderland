import spacy
from collections import Counter
import json
import os

nlp = spacy.load("en_core_web_sm")

CACHE_DIR = "cache_entities"
os.makedirs(CACHE_DIR, exist_ok=True)

# ------------------------
# Préprocessing
# ------------------------
def preprocess_text(text):
    text = text.replace("\n", " ")
    text = " ".join(text.split())
    return text.strip()

# ------------------------
# Normalisation
# ------------------------
def normalize(name):
    name = name.strip()
    if name.endswith("’s") or name.endswith("'s"):
        name = name[:-2]
    return name

# ------------------------
# Validation générale
# ------------------------
def is_valid_entity(ent):
    text = ent.text.strip()

    if len(text) < 2:
        return False
    if any(char.isdigit() for char in text):
        return False
    if not any(token.pos_ == "PROPN" for token in ent):
        return False

    return True

# ------------------------
# Détection personnages
# ------------------------
def is_character(ent):
    # PERSON + majorité de noms propres
    if ent.label_ != "PERSON":
        return False

    propn_ratio = sum(1 for t in ent if t.pos_ == "PROPN") / len(ent)
    return propn_ratio >= 0.6

# ------------------------
# Détection lieux
# ------------------------
def is_location(ent):
    return ent.label_ in {"GPE", "LOC", "FAC"}

# ------------------------
# Fusion variantes
# ------------------------
def merge_similar(counter):
    merged = Counter()

    for name, count in counter.items():
        key = name.lower()
        merged[key] += count

    final = {}
    for key in merged:
        variants = [n for n in counter if n.lower() == key]
        best = max(variants, key=lambda x: counter[x])
        final[best] = merged[key]

    return final

# ------------------------
# Extraction principale
# ------------------------
def extract_entities(text):
    text = preprocess_text(text)
    doc = nlp(text)

    char_counter = Counter()
    loc_counter = Counter()

    for ent in doc.ents:
        if not is_valid_entity(ent):
            continue

        name = normalize(ent.text)

        if is_character(ent):
            char_counter[name] += 1

        elif is_location(ent):
            loc_counter[name] += 1

    # Fusion
    char_counter = merge_similar(char_counter)
    loc_counter = merge_similar(loc_counter)

    # Seuils
    max_char = max(char_counter.values(), default=1)
    max_loc = max(loc_counter.values(), default=1)

    characters = {
        name for name, count in char_counter.items()
        if count >= max(2, max_char * 0.02)
    }

    locations = {
        name for name, count in loc_counter.items()
        if count >= max(1, max_loc * 0.01)
    }

    return {
        "characters": sorted(characters),
        "locations": sorted(locations)
    }

# ------------------------
# Cache
# ------------------------
def get_cache_path(book_id):
    return os.path.join(CACHE_DIR, f"entities_{book_id}.json")

def extract_entities_with_cache(text, book_id):
    path = get_cache_path(book_id)

    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    result = extract_entities(text)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return result