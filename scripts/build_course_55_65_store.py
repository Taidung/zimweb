"""Build the IELTS Band 5.5-6.5 Course-Scoped Knowledge Store from the curated 8.5 store.

Reads `data/curated_ielts_knowledge_local_384d.jsonl.gz` (read-only; never modifies original PDFs
or the main 8.5 store) and writes `data/course_ielts_55_65_knowledge.jsonl.gz` containing
Band 5.5-6.5 appropriate chunks across Writing, Speaking, Reading, Listening, Grammar, and Vocabulary.
"""

from __future__ import annotations

import gzip
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE_PATH = ROOT / "data" / "curated_ielts_knowledge_local_384d.jsonl.gz"
TARGET_PATH = ROOT / "data" / "course_ielts_55_65_knowledge.jsonl.gz"

BAND_55_65_POSITIVE = re.compile(
    r"\b(5\.5|6\.0|6\.5|band\s*6|band\s*5|intermediate|upper[- ]intermediate|"
    r"task\s*1|task\s*2|introduction|thesis|topic\s+sentence|paragraph|cohesion|coherence|"
    r"linking|connector|however|although|whereas|because|therefore|"
    r"part\s*1|part\s*2|part\s*3|past|present|future|ppf|fluency|pronunciation|"
    r"true\s*/\s*false|not\s+given|gap[- ]fill|paraphras|synonym|collocation|"
    r"complex\s+sentence|relative\s+clause|conditional|passive\s+voice|tense|grammar|vocabulary)\b",
    re.IGNORECASE,
)

ADVANCED_ONLY_EXCLUDE = re.compile(
    r"\b(band\s*9\.0\s*only|band\s*8\.5\s*only|c2\s+proficiency\s+only|band\s*9\s+model\s+only)\b",
    re.IGNORECASE,
)


def build_store() -> dict:
    if not SOURCE_PATH.exists():
        raise FileNotFoundError(f"Source store not found: {SOURCE_PATH}")

    selected: list[dict] = []
    total_source = 0

    with gzip.open(SOURCE_PATH, "rt", encoding="utf-8") as fin:
        for line in fin:
            row = json.loads(line)
            if row.get("_type") == "collection_header":
                continue
            total_source += 1
            text = (row.get("document") or row.get("text") or "").strip()
            if len(text) < 80:
                continue
            if ADVANCED_ONLY_EXCLUDE.search(text):
                continue
            if not BAND_55_65_POSITIVE.search(text):
                continue

            meta = dict(row.get("metadata") or {})
            meta["course_scope"] = "IELTS-55-65"
            meta["band_range"] = "5.5-6.5"
            meta["source_collection"] = "zimweb_ielts_knowledge_local"

            selected.append(
                {
                    "id": f"c5565_{row.get('id', total_source)}",
                    "document": text,
                    "metadata": meta,
                }
            )

    header = {
        "_type": "collection_header",
        "collection_name": "zimweb_course_ielts_55_65",
        "course_scope": "IELTS-55-65",
        "band_range": "5.5-6.5",
        "source_collection": "zimweb_ielts_knowledge_local",
        "source_total_chunks": total_source,
        "count": len(selected),
    }

    TARGET_PATH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(TARGET_PATH, "wt", encoding="utf-8") as fout:
        fout.write(json.dumps(header, ensure_ascii=False) + "\n")
        for item in selected:
            fout.write(json.dumps(item, ensure_ascii=False) + "\n")

    return header


if __name__ == "__main__":
    summary = build_store()
    print(json.dumps(summary, ensure_ascii=False, indent=2))
