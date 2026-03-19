import argparse
import json

import argparse
from src.topics import load_book, clean_gutenberg, summarize, extract_topics

def main():

    parser = argparse.ArgumentParser(
        description="Bookworm NLP Tool"
    )

    parser.add_argument("--lexdiv", type=int)
    parser.add_argument("--topics", type=int)
    parser.add_argument("--entities", type=int)
    parser.add_argument("--summarize", type=int)
    parser.add_argument("--similar", type=int)
    parser.add_argument("--card", type=int)

    args = parser.parse_args()

    print("Bookworm en cours de développement...")

    # ---------------------------
    # TOPICS
    # ---------------------------
    if args.topics:
        text = load_book(args.topics)
        text = clean_gutenberg(text)

        topics = extract_topics(text)

        print("\n--- TOPICS ---\n")
        print(topics)

if __name__ == "__main__":
    main()