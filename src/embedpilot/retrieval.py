from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class KnowledgeHit:
    source: str
    excerpt: str
    score: int


class DirectoryKnowledgeBase:
    """Development-only retrieval adapter; replace with a versioned vector store."""

    def __init__(self, root: Path) -> None:
        self.root = root

    def search(self, query: str, limit: int = 5) -> list[KnowledgeHit]:
        if not self.root.exists():
            return []
        terms = {term.lower() for term in query.split() if len(term) > 1}
        hits: list[KnowledgeHit] = []
        for path in self.root.rglob("*"):
            if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".log"}:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            score = sum(text.lower().count(term) for term in terms)
            if score:
                hits.append(KnowledgeHit(str(path), text[:2500], score))
        return sorted(hits, key=lambda hit: hit.score, reverse=True)[:limit]
