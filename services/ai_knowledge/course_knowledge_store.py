"""Course-Scoped IELTS Knowledge Store Retriever (Band 5.5-6.5).

Provides fast, zero-cost, deterministic retrieval over `data/course_ielts_55_65_knowledge.jsonl.gz`
so the Student Support Agent queries the enrolled course's Band 5.5-6.5 materials FIRST.
"""

from __future__ import annotations

import gzip
import json
import re
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

ROOT = Path(__file__).resolve().parents[2]
COURSE_55_65_PATH = ROOT / "data" / "course_ielts_55_65_knowledge.jsonl.gz"

_CACHE: Optional[List[Dict[str, Any]]] = None

# Vietnamese -> English IELTS keyword expansion (accent-folded) for accurate cross-lingual retrieval
_VI_TO_EN_EXPANSION: Dict[str, str] = {
    "mo bai": "introduction thesis statement task 2",
    "ket bai": "conclusion summary task 2",
    "than bai": "body paragraph topic sentence",
    "viet": "writing essay task 1 task 2",
    "noi": "speaking part 1 part 2 part 3 fluency",
    "doc": "reading true false not given matching headings",
    "nghe": "listening gap fill section",
    "ngu phap": "grammar complex sentence relative clause tense",
    "tu vung": "vocabulary collocation synonym paraphrase",
    "cau phuc": "complex sentence subordinate clause although whereas",
    "lien ket": "cohesion coherence linking words connectors",
    "phat am": "pronunciation intonation stress",
    "bieu do": "task 1 chart graph trend increase decrease",
    "false": "true false not given contradiction",
    "not given": "true false not given unmentioned",
    "part 2": "speaking part 2 cue card long turn",
    "cue card": "speaking part 2 cue card story",
    "distractor": "listening distractor correction",
    "bay doi y": "listening distractor correction",
}


def _fold_vi(text: str) -> str:
    nfd = unicodedata.normalize("NFD", text or "")
    stripped = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", stripped.replace("đ", "d").replace("Đ", "D")).strip().lower()


def _load_55_65_chunks() -> List[Dict[str, Any]]:
    global _CACHE
    if _CACHE is not None:
        return _CACHE
    if not COURSE_55_65_PATH.exists():
        _CACHE = []
        return _CACHE
    chunks: List[Dict[str, Any]] = []
    with gzip.open(COURSE_55_65_PATH, "rt", encoding="utf-8") as fin:
        for line in fin:
            row = json.loads(line)
            if row.get("_type") == "collection_header":
                continue
            chunks.append(row)
    _CACHE = chunks
    return _CACHE


def retrieve_course_knowledge(
    query: str,
    course_scope: str = "IELTS-55-65",
    top_k: int = 3,
    skill_hint: Optional[str] = None,
) -> List[Dict[str, Any]]:
    """Retrieve top-k course-scoped chunks for IELTS 5.5-6.5 students with unified citation keys."""
    chunks = _load_55_65_chunks()
    q_folded = _fold_vi(query)
    expanded = q_folded
    for vi_term, en_terms in _VI_TO_EN_EXPANSION.items():
        if vi_term in q_folded:
            expanded += " " + en_terms

    tokens = [t for t in re.findall(r"[a-z0-9]{2,}", expanded) if t not in {"the", "and", "for", "with", "ielts"}]
    if not tokens:
        tokens = ["writing", "speaking", "band", "6.0"]

    token_set = set(tokens)
    target_skill_tag = f"IELTS_{skill_hint.upper()}" if skill_hint and skill_hint != "general" else None
    scored: List[tuple[float, Dict[str, Any]]] = []
    for item in chunks:
        doc_text = (item.get("document") or "").lower()
        score = sum(1.0 for tok in token_set if tok in doc_text)
        meta = item.get("metadata") or {}
        if target_skill_tag and (
            meta.get("skill") == target_skill_tag or target_skill_tag in str(meta.get("skills") or "")
        ):
            score += 2.0
        if score > 0:
            if "6.5" in doc_text or "6.0" in doc_text or "5.5" in doc_text:
                score += 0.5
            scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    results: List[Dict[str, Any]] = []
    for _, item in scored[:top_k]:
        meta = item.get("metadata") or {}
        fname = meta.get("filename") or "IELTS 5.5-6.5 Curriculum"
        page = meta.get("page_start") or 1
        snippet = (item.get("document") or "")[:450]
        results.append(
            {
                "source": fname,
                "filename": fname,
                "document": fname,
                "page": page,
                "page_start": page,
                "content": snippet,
                "text": snippet,
                "course_scope": meta.get("course_scope", course_scope),
                "band_range": meta.get("band_range", "5.5-6.5"),
            }
        )

    # Safe ChromaDB fallback if packaged course pack is empty or yielded 0 hits
    if not results:
        try:
            try:
                from .knowledge_service import retrieve_ielts_knowledge
            except ImportError:
                from knowledge_service import retrieve_ielts_knowledge
            chroma_res = retrieve_ielts_knowledge(
                query,
                skill=target_skill_tag,
                top_k=top_k,
                collection_name="zimweb_ielts_knowledge_local",
                search_mode="hybrid",
            )
            for row in (chroma_res or {}).get("results", [])[:top_k]:
                fname = row.get("filename") or row.get("source") or "IELTS Curriculum"
                page = row.get("page") or row.get("page_start") or 1
                snippet = str(row.get("content") or row.get("source_text") or row.get("text") or "")[:450]
                results.append(
                    {
                        "source": fname,
                        "filename": fname,
                        "document": fname,
                        "page": page,
                        "page_start": page,
                        "content": snippet,
                        "text": snippet,
                        "course_scope": course_scope,
                        "band_range": "5.5-6.5",
                    }
                )
        except Exception:
            pass
    return results
