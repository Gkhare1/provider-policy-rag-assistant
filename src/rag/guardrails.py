"""Guardrails applied before and after retrieval.

1. Redact identifiers (PHI/PII) from the user's question before it is logged
   or sent to any model, following the organization's AI policy.
2. Refuse when retrieval confidence is too low, instead of guessing.
"""
import re

PATTERNS = {
    "SSN": r"\b\d{3}-\d{2}-\d{4}\b",
    "MRN": r"\bMRN[:#\s]*\d{5,10}\b",
    "DOB": r"\b(?:DOB|date of birth)[:\s]*\d{1,2}/\d{1,2}/\d{2,4}\b",
    "EMAIL": r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b",
    "PHONE": r"\b\(?\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b",
}


def redact(text: str) -> tuple[str, list[str]]:
    """Return the redacted text and the list of identifier types found."""
    found = []
    for label, pattern in PATTERNS.items():
        if re.search(pattern, text, flags=re.I):
            found.append(label)
            text = re.sub(pattern, f"[{label} REDACTED]", text, flags=re.I)
    return text, found


REFUSAL = ("I couldn't find this in the approved policy documents, so I won't guess. "
           "Please contact the Data Governance Council or the policy owner.")


def is_confident(top_score: float, threshold: float) -> bool:
    return top_score >= threshold
