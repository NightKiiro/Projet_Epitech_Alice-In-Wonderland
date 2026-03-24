import argparse
import nltk
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from src.summarize import summarize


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

    # ---------------------------
    # SUMMARIZE
    # ---------------------------
    if args.summarize:
        result = summarize(str(args.summarize))
        print(result)
        return
    
    print("Bookworm en cours de développement...")


if __name__ == "__main__":
    main()