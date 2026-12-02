"""Ask the assistant a question from the command line.

    python app.py "How often are providers recredentialed?"
    python app.py --mode langchain "How often are providers recredentialed?"
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))


def main():
    parser = argparse.ArgumentParser(description="Provider Policy RAG Assistant")
    parser.add_argument("question")
    parser.add_argument("--mode", choices=["offline", "langchain"], default="offline")
    args = parser.parse_args()

    if args.mode == "langchain":
        from langchain_pipeline import LangChainRAG
        r = LangChainRAG().ask(args.question)
        answer, refused, redacted, sources = r["answer"], r["refused"], r["redacted"], r["sources"]
    else:
        from rag.pipeline import RAGAssistant
        r = RAGAssistant().ask(args.question)
        answer, refused, redacted, sources = r.answer, r.refused, r.redacted, r.sources

    if redacted:
        print(f"(Redacted before processing: {', '.join(redacted)})")
    print(("REFUSED: " if refused else "") + answer)
    print("\nSources:")
    for s in sources:
        print(f"  {s['score']:.3f}  {s['citation']}")


if __name__ == "__main__":
    main()
