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
# Filtrage général
# ------------------------
def is_valid_entity(ent):
    text = ent.text.strip()
    if len(text) < 3:
        return False
    if text.isupper():
        return False
    if any(char.isdigit() for char in text):
        return False
    if any(c in text for c in ["—", "(", ")", "’t"]):
        return False
    if not any(token.pos_ == "PROPN" for token in ent):
        return False
    return True

# ------------------------
# Personnages
# ------------------------
def looks_like_character(ent):
    return all(token.pos_ == "PROPN" for token in ent)

# Personnages connus à forcer
FORCED_CHARACTERS = [
    "Cheshire Cat",
    "White Rabbit",
    "Mad Hatter",
    "Queen of Hearts",
    "King of Hearts"
]

# Faux positifs à exclure
CHARACTER_BLACKLIST = {"Beau", "Caucus"}

# ------------------------
# Lieux
# ------------------------
def is_valid_location(ent, character_names):
    text = ent.text.strip()
    text_lower = text.lower()

    LOCATION_BLACKLIST = {
        "cat", "mouse", "duck", "panther", "pigeon",
        "crab", "magpie", "tortoise",
        "duchess", "king", "queen",
        "latin grammar", "grammar",
        "the lobster quadrille",
        "turkey", "esq", "tillie", "dinah"
    }

    if text_lower in LOCATION_BLACKLIST:
        return False
    if text_lower in character_names:
        return False
    if text_lower.startswith("the "):
        return False
    if len(text.split()) > 3:
        return False
    for word in text.split():
        if not word[0].isupper():
            return False
    return True

# ------------------------
# Post-traitement : fusion des variantes
# ------------------------
def merge_similar_entities(counter):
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

    # -------- PERSONNAGES --------
    for ent in doc.ents:
        if not is_valid_entity(ent):
            continue
        name = normalize(ent.text)
        if ent.label_ == "PERSON" and looks_like_character(ent):
            if name in CHARACTER_BLACKLIST:
                continue
            char_counter[name] += 1

    # Ajouter les personnages forcés
    for name in FORCED_CHARACTERS:
        char_counter[name] += 2

    character_names = set(name.lower() for name in char_counter)

    # -------- LIEUX --------
    for ent in doc.ents:
        if not is_valid_entity(ent):
            continue
        name = normalize(ent.text)
        if ent.label_ in {"GPE", "LOC"} and is_valid_location(ent, character_names):
            loc_counter[name] += 1

    # Fusion des variantes
    char_counter = merge_similar_entities(char_counter)
    loc_counter = merge_similar_entities(loc_counter)

    # Seuils
    characters = {name for name, count in char_counter.items() if count >= 2}
    locations = {name for name, count in loc_counter.items() if count >= 1}

    return {
        "characters": sorted(characters),
        "locations": sorted(locations)
    }

# ------------------------
# Gestion du cache
# ------------------------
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