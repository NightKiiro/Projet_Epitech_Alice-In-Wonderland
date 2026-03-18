import argparse

from src.lexdiv import lexdiv_from_book
from src.similar import similar_from_book


def main() -> None:
    parser = argparse.ArgumentParser(description="Bookworm NLP Tool")

    parser.add_argument("--lexdiv", type=str, help="Compute lexical diversity metrics")
    parser.add_argument("--topics", type=str, help="Extract topics from a book")
    parser.add_argument("--entities", type=str, help="Extract entities from a book")
    parser.add_argument("--summarize", type=str, help="Summarize a book")
    parser.add_argument("--similar", type=str, help="Find similar books")
    parser.add_argument("--card", type=str, help="Generate a full book card")

    args = parser.parse_args()

    try:
        if args.lexdiv is not None:
            result = lexdiv_from_book(args.lexdiv)
            print(result)

        elif args.topics is not None:
            print("Feature --topics en cours de développement...")

        elif args.entities is not None:
            print("Feature --entities en cours de développement...")

        elif args.summarize is not None:
            print("Feature --summarize en cours de développement...")

        elif args.similar is not None:
            result = similar_from_book(args.similar)
            print(result)

        elif args.card is not None:
            print("Feature --card en cours de développement...")

        else:
            parser.print_help()

    except FileNotFoundError as error:
        print(f"Erreur: {error}")
    except Exception as error:
        print(f"Erreur inattendue: {error}")


if __name__ == "__main__":
    main()