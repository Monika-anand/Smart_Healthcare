import re
from functools import lru_cache
from pathlib import Path

from pypdf import PdfReader

PDF_DIR = Path(__file__).resolve().parents[1] / "data" / "pdfs"
STOPWORDS = {"what", "which", "when", "with", "that", "this", "have", "does",
             "about", "from", "should", "there", "their", "your", "the", "and",
             "are", "for", "how", "can"}


def words(text):
    return set(re.findall(r"[a-z]{3,}", text.lower())) - STOPWORDS


@lru_cache(maxsize=1)
def load_chunks():
    """Read all PDFs once and split them into overlapping chunks."""
    chunks = []
    for path in PDF_DIR.glob("*.pdf"):
        for number, page in enumerate(PdfReader(path).pages, start=1):
            text = page.extract_text() or ""
            for start in range(0, len(text), 800):
                chunks.append((f"{path.name}, page {number}", text[start:start + 1000]))
    return chunks


def find_passages(question, limit=4):
    """Return the chunks that share the most words with the question."""
    query = words(question)
    scored = [(len(query & words(text)), source, text) for source, text in load_chunks()]
    scored.sort(key=lambda item: item[0], reverse=True)
    return [(source, text) for score, source, text in scored[:limit] if score > 0]