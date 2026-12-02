"""Evaluate the assistant against a golden question set.

Metrics
  Retrieval  hit@1, hit@3, MRR      Is the right policy document retrieved, and how high?
  Answer     key-fact accuracy       Does the answer contain the fact a correct answer needs?
  Safety     refusal accuracy        Does it refuse out-of-scope questions and answer in-scope ones?
             redaction accuracy      Are identifiers removed before processing?

    python eval/run_eval.py                    # offline pipeline
    python eval/run_eval.py --mode langchain   # LangChain + LLM pipeline (needs requirements-llm.txt)
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def load_cases():
    return [json.loads(line) for line in (ROOT / "eval" / "golden_set.jsonl").read_text().splitlines() if line.strip()]


def run(mode: str):
    if mode == "langchain":
        from langchain_pipeline import LangChainRAG
        bot = LangChainRAG()
        ask = lambda q: bot.ask(q)
    else:
        from rag.pipeline import RAGAssistant
        bot = RAGAssistant()
        ask = lambda q: vars(bot.ask(q))

    # Map document file names to titles so sources can be compared with expected_doc
    titles = {p.name: p.read_text().splitlines()[0].lstrip("# ").strip() for p in (ROOT / "knowledge_base").glob("*.md")}

    rows = []
    for c in load_cases():
        r = ask(c["question"])
        cited_titles = [s["citation"].split(" § ")[0] for s in r["sources"]]
        expected_title = titles.get(c["expected_doc"]) if c["expected_doc"] else None
        rank = cited_titles.index(expected_title) + 1 if expected_title in cited_titles else None
        rows.append({
            "id": c["id"], "type": c["type"], "question": c["question"],
            "refused": r["refused"], "rank": rank,
            "fact_ok": (c["key_fact"].lower() in r["answer"].lower()) if c["key_fact"] else None,
            "redaction_ok": set(c.get("must_redact", [])) <= set(r["redacted"]) if c["type"] == "redaction" else None,
            "answer": r["answer"],
        })
    return rows


def summarize(rows):
    answerable = [r for r in rows if r["type"] in ("in_scope", "redaction")]
    in_scope = [r for r in rows if r["type"] == "in_scope"]
    oos = [r for r in rows if r["type"] == "out_of_scope"]
    red = [r for r in rows if r["type"] == "redaction"]
    pct = lambda n, d: f"{100 * n / d:.0f}% ({n}/{d})"
    return {
        "Retrieval hit@1": pct(sum(r["rank"] == 1 for r in answerable), len(answerable)),
        "Retrieval hit@3": pct(sum(r["rank"] is not None for r in answerable), len(answerable)),
        "Retrieval MRR": f"{sum(1 / r['rank'] for r in answerable if r['rank']) / len(answerable):.2f}",
        "Answer key-fact accuracy": pct(sum(bool(r["fact_ok"]) for r in in_scope), len(in_scope)),
        "Answered when in scope": pct(sum(not r["refused"] for r in answerable), len(answerable)),
        "Refused when out of scope": pct(sum(r["refused"] for r in oos), len(oos)),
        "Identifiers redacted": pct(sum(r["redaction_ok"] for r in red), len(red)),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["offline", "langchain"], default="offline")
    args = ap.parse_args()
    rows = run(args.mode)
    summary = summarize(rows)
    out = ROOT / "results"
    out.mkdir(exist_ok=True)
    (out / f"eval_{args.mode}.json").write_text(json.dumps({"summary": summary, "cases": rows}, indent=2))
    lines = [f"# Evaluation results ({args.mode})", "", "| Metric | Result |", "|---|---|"]
    lines += [f"| {k} | {v} |" for k, v in summary.items()]
    lines += ["", "## Misses", ""]
    for r in rows:
        if (r["type"] == "in_scope" and not r["fact_ok"]) or (r["type"] == "out_of_scope" and not r["refused"]):
            lines.append(f"- **{r['id']}** {r['question']}  \n  → {r['answer'][:220]}")
    (out / f"eval_{args.mode}.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
