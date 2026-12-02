"""End-to-end RAG pipeline: redact -> retrieve -> confidence check -> answer."""
from dataclasses import dataclass, field
from pathlib import Path

from .chunking import load_knowledge_base
from .retriever import TfidfRetriever
from .guardrails import redact, is_confident, REFUSAL
from .answerer import extractive_answer

KB = Path(__file__).resolve().parents[2] / "knowledge_base"


@dataclass
class Response:
    question: str
    answer: str
    refused: bool
    redacted: list[str]
    sources: list[dict] = field(default_factory=list)


class RAGAssistant:
    def __init__(self, kb_folder: Path = KB, k: int = 3, threshold: float = 0.12):
        self.chunks = load_knowledge_base(kb_folder)
        self.retriever = TfidfRetriever(self.chunks)
        self.k, self.threshold = k, threshold

    def ask(self, question: str) -> Response:
        clean_q, found = redact(question)
        hits = self.retriever.search(clean_q, self.k)
        sources = [{"citation": h.chunk.citation, "doc": h.chunk.doc, "score": round(h.score, 3)} for h in hits]
        if not hits or not is_confident(hits[0].score, self.threshold):
            return Response(clean_q, REFUSAL, True, found, sources)
        answer = extractive_answer(clean_q, hits, self.retriever.vectorizer)
        return Response(clean_q, answer, False, found, sources)
