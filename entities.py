import spacy

nlp = spacy.load("en_core_web_sm")

def clean_entity(text):
    text = text.strip()
    
    if "CHAPTER" in text.upper() or "BOOK" in text.upper() or "’s" in text or "'s" in text:
        return ""

    if "." in text or "\n" in text:
        parts = text.replace("\n", " ").split(".")
        if len(parts) > 1 and len(parts[0].strip()) > 0 and parts[0].strip()[0].isupper():
            text = parts[0].strip()
        else:
            return ""

    return text


def extract_entities(text):
    doc = nlp(text)
    characters = set()
    locations = set()

    blacklist = {"Said", "Stolen", "Majesty", "Kings", "Beau", "Beautiful Soup", "Latitude", "Un_important", "Dinn", "Down", "Longitude", "Miss", "Hjckrrh", "Hearthrug"}

    force_as_person = {"Cheshire Cat", "Cheshire Puss"}

    for i in doc.ents:
        name = clean_entity(i.text)
        
        if not name:
            continue
            
        if name in blacklist:
            continue

        if name in force_as_person:
            characters.add(name)
            continue

        if len(name) < 3:
            continue

        if not name[0].isupper():
            continue

        if name in characters:
            continue

        if i.label_ == "PERSON":
            characters.add(name)

        elif i.label_ == "GPE":
            locations.add(name)

    return {
        "characters": sorted(characters),
        "locations": sorted(locations)
    }