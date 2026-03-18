import argparse

from src.entities import extract_entities_with_cache
from tools import load_book

def main():

    parser = argparse.ArgumentParser(
        description="Bookworm NLP Tool"
    )

    parser.add_argument("--lexdiv", type=int)
    parser.add_argument("--topics", type=int)
    parser.add_argument("--entities", type=str)
    parser.add_argument("--summarize", type=int)
    parser.add_argument("--similar", type=int)
    parser.add_argument("--card", type=int)

    args = parser.parse_args()

    try:
        if args.lexdiv is not None:
            print("Feature --entities en cours de développement...")

        elif args.topics is not None:
            print("Feature --topics en cours de développement...")

        elif args.entities is not None:
            book_id = args.entities
            text = load_book(book_id)
            result = extract_entities_with_cache(text, book_id)
            print(result)

        elif args.summarize is not None:
            print("Feature --summarize en cours de développement...")

        elif args.similar is not None:
            print("Feature --similar en cours de développement...")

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