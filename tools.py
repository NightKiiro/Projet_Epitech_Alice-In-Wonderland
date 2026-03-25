import argparse
import os
import re
from typing import Optional

import requests


BASE_GUTENDEX_URL = "https://gutendex.com/books"
BASE_GUTENBERG_URL = "https://www.gutenberg.org/files"
RAW_DATA_DIR = "data/raw"


def clean_filename(title: str) -> str:
    """Transforme un titre en nom de fichier safe."""
    title = title.lower()
    title = re.sub(r"[^a-z0-9]+", "_", title)
    return title.strip("_")


def get_book_info(book_id: int) -> Optional[dict]:
    """Retourne des informations simples sur un livre Gutenberg via Gutendex."""
    url = f"{BASE_GUTENDEX_URL}/{book_id}"

    try:
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        data = response.json()

        title = data.get("title", "unknown_title")
        authors = [author.get("name", "unknown_author") for author in data.get("authors", [])]

        return {
            "id": book_id,
            "title": title,
            "authors": authors,
        }

    except requests.RequestException:
        print(f"Erreur lors de la récupération des infos pour le livre {book_id}.")
        return None


def build_book_path(book_id: int, title: str) -> str:
    """Construit le chemin local d'un livre téléchargé."""
    safe_title = clean_filename(title)
    return os.path.join(RAW_DATA_DIR, f"{book_id}_{safe_title}.txt")


def download_book(book_id: int) -> None:
    """Télécharge un livre Gutenberg brut à partir de son ID."""
    data = get_book_info(book_id)
    if data is None:
        print("Impossible de récupérer les infos du livre.")
        return

    os.makedirs(RAW_DATA_DIR, exist_ok=True)

    path = build_book_path(book_id, data["title"])

    if os.path.exists(path):
        print(f"Ce livre est deja download : {path}")
        return

    url_candidates = [
        f"{BASE_GUTENBERG_URL}/{book_id}/{book_id}-0.txt",
        f"{BASE_GUTENBERG_URL}/{book_id}/{book_id}.txt",
    ]

    response = None
    for url in url_candidates:
        try:
            test_response = requests.get(url, timeout=20)
            if test_response.status_code == 200:
                response = test_response
                break
        except requests.RequestException:
            continue

    if response is None:
        print(f"Livre introuvable pour l'ID {book_id}.")
        return

    with open(path, "w", encoding="utf-8") as file:
        file.write(response.text)

    print(f"Livre téléchargé : {path}")


def download_multiple_books(book_ids: list[int]) -> None:
    """Télécharge plusieurs livres à partir d'une liste d'IDs."""
    for book_id in book_ids:
        print(f"\n--- Téléchargement du livre {book_id} ---")
        download_book(book_id)


def download_books_by_author(author_name: str) -> None:
    """Télécharge tous les livres trouvés pour un auteur donné."""
    try:
        response = requests.get(
            BASE_GUTENDEX_URL,
            params={"search": author_name},
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        print("Erreur lors de la recherche par auteur.")
        return

    results = data.get("results", [])

    if not results:
        print("Aucun livre trouvé pour cet auteur.")
        return

    downloaded_count = 0

    for book in results:
        authors = [author.get("name", "") for author in book.get("authors", [])]

        if any(author_name.lower() in author.lower() for author in authors):
            book_id = book["id"]
            print(f"Téléchargement : {book['title']}")
            download_book(book_id)
            downloaded_count += 1

    if downloaded_count == 0:
        print("Aucun livre correspondant exactement à cet auteur.")


def download_books_by_subject(subject: str) -> None:
    """Télécharge tous les livres trouvés pour une catégorie / sujet donné."""
    try:
        response = requests.get(
            BASE_GUTENDEX_URL,
            params={"topic": subject},
            timeout=20,
        )
        response.raise_for_status()
        data = response.json()
    except requests.RequestException:
        print("Erreur lors de la recherche par catégorie.")
        return

    results = data.get("results", [])

    if not results:
        print("Aucun livre trouvé pour cette catégorie.")
        return

    for book in results:
        print(f"Téléchargement : {book['title']}")
        download_book(book["id"])


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Outils Project Gutenberg")

    parser.add_argument(
        "--info",
        type=int,
        help="Afficher les infos d'un livre via son ID",
    )

    parser.add_argument(
        "--download",
        action="store_true",
        help="Télécharger un ou plusieurs livres",
    )

    download_group = parser.add_mutually_exclusive_group()
    download_group.add_argument(
        "--book",
        type=int,
        nargs="+",
        help="Télécharger un ou plusieurs livres par ID (ex: --book 11 84 1342)",
    )
    download_group.add_argument(
        "--author",
        type=str,
        help="Télécharger tous les livres d'un auteur",
    )
    download_group.add_argument(
        "--subject",
        type=str,
        help="Télécharger tous les livres d'une catégorie",
    )

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.info is not None:
        info = get_book_info(args.info)
        print(info)
        return

    if args.download:
        if args.book is not None:
            download_multiple_books(args.book)
        elif args.author is not None:
            download_books_by_author(args.author)
        elif args.subject is not None:
            download_books_by_subject(args.subject)
        else:
            print("Erreur : précise --book, --author ou --subject avec --download")
        return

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
