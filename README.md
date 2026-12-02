# Provider Policy RAG Assistant

A retrieval-augmented generation (RAG) assistant that answers staff questions about provider data policies, **with citations, PHI redaction, refusal when unsure, and a measured evaluation.**

It has two implementations over the same knowledge base and guardrails:

| | Offline baseline | LangChain + LLM |
|---|---|---|
| Chunking | Markdown sections | `MarkdownHeaderTextSplitter` + `RecursiveCharacterTextSplitter` |
| Retrieval | TF-IDF + cosine similarity | Dense embeddings (`all-MiniLM-L6-v2`) in a FAISS vector store |
| Answering | Extractive: quotes the best source sentences | LLM (Claude or OpenAI) via an LCEL chain, grounded in retrieved context |
| Runs with | Python + scikit-learn, no API key | `requirements-llm.txt` + an API key |

> ⚠️ **All documents are fictional** ("Westbrook Health"). No employer policies, data or PHI are included.

## Why this project

Policy and data-definition questions ("How fast must we deactivate a terminated provider in billing?", "Is an NPI PHI?") take up analysts' and stewards' time, and answers vary by who you ask. A RAG assistant can answer from the **approved** documents only, cite the exact section, and say "I don't know" instead of guessing. In healthcare, those guardrails matter more than fluency.

## Architecture

```
question
  │
  ├─ 1. Guardrail: redact identifiers (MRN, DOB, SSN, email, phone)   src/rag/guardrails.py
  ├─ 2. Retrieve top-k chunks with section citations                   src/rag/retriever.py | langchain_pipeline.py
  ├─ 3. Guardrail: refuse if top relevance score < threshold
  └─ 4. Answer only from retrieved context, with [Document § Section] citations
```

## Evaluation

A golden set of 26 questions ([`eval/golden_set.jsonl`](eval/golden_set.jsonl)): 20 answerable, 4 out of scope, and 2 containing identifiers that must be redacted.

**Offline baseline results** (`python eval/run_eval.py`):

| Metric | Result |
|---|---|
| Retrieval hit@1 | 91% (20/22) |
| Retrieval hit@3 | 100% (22/22) |
| Retrieval MRR | 0.95 |
| Answer key-fact accuracy | 90% (18/20) |
| Answered when in scope | 100% (22/22) |
| Refused when out of scope | 100% (4/4) |
| Identifiers redacted | 100% (2/2) |

**What the misses show:** retrieval always found the right document, but the extractive answerer twice picked a true sentence from the right section that wasn't the one the question needed. Extractive answers can only quote one sentence, while an LLM can combine several sentences from the section. That's the gap the LangChain version is built to close. Run `python eval/run_eval.py --mode langchain` to compare on the same questions.

## Run it

```bash
pip install -r requirements.txt
python app.py "How fast must a terminated provider be deactivated in billing?"
python eval/run_eval.py
pytest
```

LangChain + LLM version:

```bash
pip install -r requirements-llm.txt
export ANTHROPIC_API_KEY=your-key          # or: export LLM_PROVIDER=openai OPENAI_API_KEY=your-key
python app.py --mode langchain "Can I paste patient data into a public AI tool?"
python eval/run_eval.py --mode langchain
```

The model is set with `LLM_MODEL`. Embeddings run locally, so only the LLM call needs a key.

## Design decisions

- **Citations at section level.** Chunks follow the documents' own `##` sections, so every answer points to a specific policy section a reviewer can check.
- **Refuse rather than guess.** A relevance threshold blocks answers when nothing in the knowledge base matches, and the eval measures this as carefully as accuracy.
- **Redact before anything else.** Identifiers are removed before the question is retrieved on, logged or sent to a model, following the (fictional) organization's AI policy.
- **Keep a baseline.** The TF-IDF version costs nothing and runs anywhere, so it shows whether embeddings and an LLM are worth their cost on this task.
- **Evaluate retrieval and answers separately.** It tells you whether a miss is a search problem or a generation problem.

## Next steps

- Add an LLM-as-judge faithfulness check alongside the key-fact metric
- Hybrid retrieval (BM25 + embeddings) with re-ranking
- Grow the golden set from real user questions, with steward-approved answers
- Log questions and feedback to find gaps in the policy documents themselves

## Project structure

```
knowledge_base/          6 fictional policy documents
src/rag/                 offline pipeline: chunking, retriever, guardrails, answerer
src/langchain_pipeline.py  LangChain + FAISS + LLM pipeline
eval/                    golden set + evaluation harness
results/                 evaluation outputs
tests/                   pytest
app.py                   command-line interface
```

---
Built by **Gauri Khare**, Data Product Manager · Related: [healthcare-provider-data-product](https://github.com/YOUR-USERNAME/healthcare-provider-data-product)
