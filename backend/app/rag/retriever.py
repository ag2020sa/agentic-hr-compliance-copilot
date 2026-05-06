from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
from typing import List

from app.api.schemas import Citation


@dataclass
class KnowledgeChunk:
    source_key: str
    source_id: str
    title: str
    section: str
    text: str
    source_type: str
    source_version: str
    effective_date: str


class KeywordRetriever:
    """Simple starter retrieval. Replace with Qdrant + embeddings for production-like implementation."""

    MIN_RELEVANCE_SCORE = 2
    SOURCE_METADATA = {
        "saudi_labor_law_demo": {
            "source_version": "LAW-DEMO-2026.1",
            "effective_date": "2026-01-01",
        },
        "company_hr_policy_demo": {
            "source_version": "POLICY-DEMO-2026.1",
            "effective_date": "2026-01-01",
        },
    }
    TERM_EXPANSIONS = {
        "إجاز": {"leave", "vacation", "annual", "balance"},
        "رصيد": {"balance", "leave"},
        "راتب": {"salary", "payroll", "wage"},
        "تأخر": {"delay", "salary"},
        "مكافأة": {"eosb", "end", "service", "benefits"},
        "نهاية": {"eosb", "end", "service"},
        "الخدمة": {"service"},
        "إنهاء": {"termination", "contract", "disciplinary"},
        "فصل": {"termination", "dismissal"},
        "تعارض": {"conflict", "policy", "compliance"},
        "سياسة": {"policy"},
        "عقد": {"contract"},
        "الشركة": {"company"},
        "الداخلية": {"internal"},
        "مذكرات": {"memo", "memos"},
        "مذكرة": {"memo"},
        "الموارد": {"hr"},
        "البشرية": {"hr"},
    }

    def __init__(self, knowledge_dir: str | Path):
        self.knowledge_dir = Path(knowledge_dir)
        self.chunks = self._load_chunks()

    def _load_chunks(self) -> List[KnowledgeChunk]:
        chunks: List[KnowledgeChunk] = []
        for path in self.knowledge_dir.glob("*.md"):
            content = path.read_text(encoding="utf-8")
            title = path.stem.replace("_", " ").title()
            source_metadata = self._source_metadata_for_path(path)
            sections = content.split("## ")
            for idx, section in enumerate(sections):
                section_text = section.strip()
                if not section_text:
                    continue
                first_line = section_text.splitlines()[0][:80]
                chunks.append(
                    KnowledgeChunk(
                        source_key=path.stem,
                        source_id=f"{path.stem.upper()}-{idx:03d}",
                        title=title,
                        section=first_line,
                        text=section_text,
                        source_type=self._source_type_for_path(path),
                        source_version=source_metadata["source_version"],
                        effective_date=source_metadata["effective_date"],
                    )
                )
        return chunks

    def retrieve(self, query: str, top_k: int = 3, required_source_types: list[str] | None = None) -> List[Citation]:
        tokens = self._expand_query_tokens(query)
        required = set(required_source_types or [])
        scored = []
        for chunk in self.chunks:
            if required and chunk.source_type not in required:
                continue
            text_lower = chunk.text.lower()
            score = sum(1 for token in tokens if token in text_lower)
            # Arabic/HR keyword boosts
            for kw in ["leave", "إجاز", "salary", "راتب", "termination", "إنهاء", "contract", "عقد", "eosb", "مكافأة"]:
                if kw.lower() in query.lower() and kw.lower() in text_lower:
                    score += 2
            if score >= self.MIN_RELEVANCE_SCORE:
                scored.append((score, chunk))
        scored.sort(key=lambda x: x[0], reverse=True)
        citations = []
        for score, chunk in scored[:top_k]:
            citations.append(Citation(
                source_id=chunk.source_id,
                title=chunk.title,
                section=chunk.section,
                snippet=chunk.text[:350],
                source_version=chunk.source_version,
                effective_date=chunk.effective_date,
                confidence=min(score / 10, 1.0),
            ))
        return citations

    def list_sources(self) -> list[dict]:
        sources: dict[str, dict] = {}
        for chunk in self.chunks:
            source = sources.setdefault(chunk.source_key, {
                "source_key": chunk.source_key,
                "title": chunk.title,
                "source_type": chunk.source_type,
                "source_version": chunk.source_version,
                "effective_date": chunk.effective_date,
                "chunk_count": 0,
                "sections": [],
            })
            source["chunk_count"] += 1
            source["sections"].append(chunk.section)
        return sorted(sources.values(), key=lambda source: source["source_key"])

    @staticmethod
    def _source_type_for_path(path: Path) -> str:
        name = path.stem.lower()
        if "labor_law" in name or "law" in name:
            return "law"
        if "policy" in name or "hr_policy" in name:
            return "policy"
        return "general"

    def _source_metadata_for_path(self, path: Path) -> dict[str, str]:
        return self.SOURCE_METADATA.get(path.stem, {
            "source_version": "UNVERSIONED-DEMO",
            "effective_date": "1970-01-01",
        })

    def _expand_query_tokens(self, query: str) -> set[str]:
        tokens = {t.strip(".,،؟!:؛()[]{}").lower() for t in query.split() if len(t.strip(".,،؟!:؛()[]{}")) > 2}
        expanded = set(tokens)
        for token in tokens:
            for arabic_stem, english_terms in self.TERM_EXPANSIONS.items():
                if arabic_stem in token:
                    expanded.update(english_terms)
        return expanded
