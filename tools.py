import argparse
import requests 
import os
import re

def clean_filename(title):
    title = title.lower()
    title = re.sub(r'[^a-z0-9]+', '_', title)
    return title.strip('_')

BASE_URL = "https://www.gutenberg.org/files"


def get_book_info(book_id):
    """
    Retourne des informations simples sur un livre Gutenberg
    """
    url = f"https://gutendex.com/books/{book_id}"

    try:
        r = requests.get(url)
        data = r.json()

        title = data["title"]
        authors = [a["name"] for a in data["authors"]]

        return {
            "id": book_id,
            "title": title,
            "authors": authors
        }

    except Exception:
        print("Erreur lors de la récupération des infos.")
        return None


def download_book(book_id):
    """
    Télécharge le livre Gutenberg brut
    """
    url = f"{BASE_URL}/{book_id}/{book_id}-0.txt"
    response = requests.get(url)

    if response.status_code != 200:
        print("Livre introuvable.")
        return

    data = get_book_info(book_id)

    os.makedirs("data/raw", exist_ok=True)

    safe_title = clean_filename(data["title"])
    path = f"data/raw/{book_id}_{safe_title}.txt"

    if os.path.exists(path):
        print("Ce livre est deja download")
        return

    with open(path, "w", encoding="utf-8") as f:
        f.write(response.text)

    print(f"Livre téléchargé : {path}")

def main():

    parser = argparse.ArgumentParser(
        description="Outils Project Gutenberg"
    )

    parser.add_argument(
        "--info",
        type=int,
        help="Afficher les infos d'un livre"
    )

    parser.add_argument(
        "--download",
        type=int,
        help="Télécharger un livre Gutenberg"
    )

    args = parser.parse_args()

    if args.info:
        info = get_book_info(args.info)
        print(info)

    elif args.download:
        download_book(args.download)

    else:
        parser.print_help()

def load_book(book_id):
    """
    Charge un livre depuis data/raw avec son ID
    """

    folder = "data/raw"

    for filename in os.listdir(folder):
        if filename.startswith(f"{book_id}_"):
            path = os.path.join(folder, filename)

            with open(path, "r", encoding="utf-8") as f:
                return f.read()

    raise FileNotFoundError("Livre non téléchargé")


if __name__ == "__main__":
    main()