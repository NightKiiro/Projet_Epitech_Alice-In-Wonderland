import argparse
import json
import sys
from src.summarize import summarize

from src.entities import extract_entities_with_cache
from src.lexdiv import lexdiv_from_book
from src.similar import similar_from_book
from src.topics import clean_gutenberg, summarize, extract_topics
from tools import load_book

def build_parser():
    parser = argparse.ArgumentParser(
        description="Bookworm NLP Tool"
    )

    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--lexdiv", type=str, help="Compute lexical diversity metrics for a book ID or title",
    )
    group.add_argument(
        "--topics", type=str, help="Extract topics from a book ID or title",
    )
    group.add_argument(
        "--entities", type=str, help="Extract entities from a book ID or title",
    )
    group.add_argument(
        "--summarize", type=str, help="Summarize a book ID or title",
    )
    group.add_argument(
        "--similar", type=str, help="Find similar books for a book ID or title",
    )
    group.add_argument(
        "--card", type=str, help="Generate a full book card for a book ID or title",
    )

    return parser



def print_json(data: dict) -> None:
    print(json.dumps(data, indent=4, ensure_ascii=False))



def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.summarize:
            result = summarize(args.summarize)
            print(result)
            return

        print("Bookworm en cours de développement...")

        if args.similar is not None:
            print_json(similar_from_book(args.similar))
            return

        if args.topics is not None:
            text = load_book(args.topics)
            text = clean_gutenberg(text)

            topics = extract_topics(text)

            print("\n--- TOPICS ---\n")
            print(topics)

        if args.entities is not None:
            book_id = args.entities
            text = load_book(book_id)
            result = extract_entities_with_cache(text, book_id)
            print(result)
            return

        if args.summarize is not None:
            print("Feature --summarize en cours de développement...")
            return

        if args.card is not None:
            print("Feature --card en cours de développement...")
            return

        parser.print_help()

    except FileNotFoundError as error:
        print(f"Erreur: {error}", file=sys.stderr)
        raise SystemExit(1)
    except Exception as error:
        print(f"Erreur inattendue: {error}", file=sys.stderr)
        raise SystemExit(1)

if __name__ == "__main__":
    main()