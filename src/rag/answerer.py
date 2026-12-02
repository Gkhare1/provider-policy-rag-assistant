"""Offline answer generation: extractive, grounded, cited.

Without an LLM, the assistant answers by selecting the sentences from the
retrieved chunks that best match the question. Every answer can only contain
text that exists in the source documents, which makes it a useful, fully
grounded baseline to compare against LLM-generated answers.
"""
import re
from sklearn.metrics.pairwise import cosine_similarity

from .retriever import Hit


def extractive_answer(question: str, hits: list[Hit], vectorizer, max_sentences: int = 2) -> str:
    candidates = []
    for rank, hit in enumerate(hits):
        for sentence in re.split(r"(?<=[.!?])\s+|\s(?=\d\.\s)|\s\|\s", hit.chunk.text):
            sentence = sentence.strip(" |")
            if len(sentence) > 25:
                candidates.append((sentence, hit.chunk.citation, rank))
    if not candidates:
        return ""
    q = vectorizer.transform([question])
    s = vectorizer.transform([c[0] for c in candidates])
    scores = cosine_similarity(q, s).ravel()
    # Prefer sentences from higher-ranked chunks when scores are close
    ranked = sorted(zip(candidates, scores), key=lambda x: x[1] - 0.05 * x[0][2], reverse=True)
    best = ranked[0][1]
    picked, seen = [], set()
    for (sentence, citation, _), score in ranked:
        if picked and score < 0.6 * best:   # drop weakly related follow-on sentences
            break
        if sentence not in seen:
            picked.append(f"{sentence} [{citation}]")
            seen.add(sentence)
        if len(picked) == max_sentences:
            break
    return " ".join(picked)
