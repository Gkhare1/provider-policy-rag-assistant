"""Split markdown policy documents into retrievable chunks.

Chunks follow the document's own structure: one chunk per '##' section, with the
document title and section heading kept as metadata, so every answer can cite
exactly where it came from. Long sections are split further with overlap.
"""
from dataclasses import dataclass, field
from pathlib import Path
import re


@dataclass
class Chunk:
    chunk_id: str
    doc: str          # file name, e.g. 02_billing_deactivation_sop.md
    title: str        # document title (the '#' heading)
    section: str      # section heading (the '##' heading)
    text: str
    metadata: dict = field(default_factory=dict)

    @property
    def citation(self) -> str:
        return f"{self.title} § {self.section}"

    @property
    def search_text(self) -> str:
        # Title and heading words help retrieval match the user's vocabulary
        return f"{self.title}. {self.section}. {self.text}"


def _split_long(text: str, max_chars: int, overlap: int):
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+", text)
    parts, current = [], ""
    for s in sentences:
        if current and len(current) + len(s) + 1 > max_chars:
            parts.append(current.strip())
            current = current[-overlap:] + " " + s   # carry overlap for context
        else:
            current = f"{current} {s}"
    if current.strip():
        parts.append(current.strip())
    return parts


def chunk_markdown(path: Path, max_chars: int = 900, overlap: int = 120):
    raw = path.read_text(encoding="utf-8")
    title_match = re.search(r"^# (.+)$", raw, flags=re.M)
    title = title_match.group(1).strip() if title_match else path.stem
    chunks = []
    for block in re.split(r"^## ", raw, flags=re.M)[1:]:
        heading, _, body = block.partition("\n")
        body = re.sub(r"\s+", " ", body).strip()
        for i, piece in enumerate(_split_long(body, max_chars, overlap)):
            chunks.append(Chunk(
                chunk_id=f"{path.stem}::{heading.strip()}::{i}",
                doc=path.name, title=title, section=heading.strip(), text=piece,
            ))
    return chunks


def load_knowledge_base(folder: Path):
    chunks = []
    for path in sorted(Path(folder).glob("*.md")):
        chunks.extend(chunk_markdown(path))
    return chunks
