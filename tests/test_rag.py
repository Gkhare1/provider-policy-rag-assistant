import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from rag.chunking import load_knowledge_base           # noqa: E402
from rag.guardrails import redact                       # noqa: E402
from rag.pipeline import RAGAssistant                   # noqa: E402

bot = RAGAssistant()


def test_every_chunk_is_citable():
    chunks = load_knowledge_base(ROOT / "knowledge_base")
    assert len(chunks) > 20
    assert all(c.title and c.section and c.text for c in chunks)


def test_redacts_identifiers():
    text, found = redact("MRN 1234567, DOB 01/02/1990, SSN 123-45-6789, call 310-555-0199")
    assert set(found) == {"MRN", "DOB", "SSN", "PHONE"}
    assert "1234567" not in text and "123-45-6789" not in text


def test_answers_are_grounded_and_cited():
    r = bot.ask("How often are providers recredentialed?")
    assert not r.refused
    assert "24 months" in r.answer
    assert "[" in r.answer and "§" in r.answer          # every answer carries a citation


def test_refuses_out_of_scope():
    r = bot.ask("What is on the cafeteria menu this Friday?")
    assert r.refused


def test_identifiers_never_reach_retrieval():
    r = bot.ask("Patient MRN 4482913: can analysts see this?")
    assert "4482913" not in r.question
