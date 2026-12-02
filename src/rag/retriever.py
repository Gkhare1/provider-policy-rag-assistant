"""Offline lexical retriever (TF-IDF + cosine similarity).

This is the dependency-light baseline. The LangChain version in
src/langchain_pipeline.py swaps it for dense embeddings in a vector store.
Keeping a simple baseline makes it possible to measure whether embeddings
actually improve retrieval on the evaluation set.
"""
from dataclasses import dataclass
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .chunking import Chunk


@dataclass
class Hit:
    chunk: Chunk
    score: float


class TfidfRetriever:
    def __init__(self, chunks: list[Chunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
        self.matrix = self.vectorizer.fit_transform([c.search_text for c in chunks])

    def search(self, query: str, k: int = 3) -> list[Hit]:
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).ravel()
        top = np.argsort(scores)[::-1][:k]
        return [Hit(self.chunks[i], float(scores[i])) for i in top]
