import argparse
from pathlib import Path

from whoosh import index
from whoosh.qparser import MultifieldParser, OrGroup

BASE_DIR = Path(__file__).resolve().parent
INDEX_DIR = BASE_DIR / "index_store"

NO_MATCH_SCORE = 3.0
HIGH_CONFIDENCE_SCORE = 7.0


def open_index():
    if not INDEX_DIR.exists() or not any(INDEX_DIR.iterdir()):
        raise FileNotFoundError(
            f"Index not found in {INDEX_DIR}. Run build_index.py first."
        )
    return index.open_dir(INDEX_DIR)


def search_claim(claim_text: str, topn: int = 5):
    ix = open_index()

    parser = MultifieldParser(
        ["claim", "summary"],
        schema=ix.schema,
        group=OrGroup,
    )

    query = parser.parse(claim_text)

    with ix.searcher() as searcher:
        results = searcher.search(query, limit=topn)

        output = []
        for result in results:
            output.append(
                {
                    "id": result.get("id", ""),
                    "claim": result.get("claim", ""),
                    "verdict": result.get("verdict", ""),
                    "source": result.get("source", ""),
                    "summary": result.get("summary", ""),
                    "score": float(result.score),
                }
            )

        return output


def evaluate_claim(claim_text: str):
    try:
        matches = search_claim(claim_text, topn=1)
    except Exception:
        return {
            "status": "no_match",
            "confidence": 0.0,
            "match": None,
        }

    if not matches:
        return {
            "status": "no_match",
            "confidence": 0.0,
            "match": None,
        }

    best_match = matches[0]
    score = float(best_match.get("score", 0.0))

    if score < NO_MATCH_SCORE:
        return {
            "status": "no_match",
            "confidence": 0.0,
            "match": best_match,
        }

    confidence = min(score / HIGH_CONFIDENCE_SCORE, 1.0)

    verdict = str(best_match.get("verdict", "")).strip().lower()

    if verdict == "false":
        status = "contradicted"
    elif verdict == "true":
        status = "matched"
    else:
        status = "matched"

    return {
        "status": status,
        "confidence": round(confidence, 3),
        "match": best_match,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Search the fact-check index for a claim."
    )

    parser.add_argument(
        "--claim",
        required=True,
        help="Claim text to search",
    )

    parser.add_argument(
        "--topn",
        type=int,
        default=5,
        help="Number of top matches to return",
    )

    args = parser.parse_args()

    try:
        matches = search_claim(args.claim, topn=args.topn)
    except FileNotFoundError as exc:
        raise SystemExit(exc)

    if not matches:
        print("No matches found.")
        return

    evaluation = evaluate_claim(args.claim)

    print(f"Decision: {evaluation['status']}")
    print(f"Confidence: {evaluation['confidence']:.3f}")
    print()

    for i, match in enumerate(matches, start=1):
        print(f"Match {i}:")
        print(f"  ID: {match['id']}")
        print(f"  Score: {match['score']:.3f}")
        print(f"  Claim: {match['claim']}")
        print(f"  Verdict: {match['verdict']}")
        print(f"  Source: {match['source']}")
        print(f"  Summary: {match['summary']}")
        print()


if __name__ == "__main__":
    main()