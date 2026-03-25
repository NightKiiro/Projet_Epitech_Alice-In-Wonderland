import argparse
import json
import sys

from src.entities import extract_entities_with_cache
from src.lexdiv import lexdiv_from_book
from src.similar import similar_from_book
from tools import load_book


def build_parser() -> argparse.ArgumentParser:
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
    parser.add_argument("--lexdiv", type=int)
    parser.add_argument("--topics", type=int)
    parser.add_argument("--entities", type=str)
    parser.add_argument("--summarize", type=int)
    parser.add_argument("--similar", type=int)
    parser.add_argument("--card", type=int)

    args = parser.parse_args()

    try:
        if args.lexdiv is not None:
            print_json(lexdiv_from_book(args.lexdiv))
            return

        if args.similar is not None:
            print_json(similar_from_book(args.similar))
            return

        if args.topics is not None:
            print("Feature --topics en cours de développement...")
            return

        if args.entities is not None:
            book_id = args.entities
            text = load_book(book_id)
            result = extract_entities_with_cache(text, book_id)
            print(result)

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