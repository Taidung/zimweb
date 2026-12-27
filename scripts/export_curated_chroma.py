"""Export canonical curated IELTS ChromaDB collection (384d ONNX) to a reproducible gzip JSONL artifact.

Preserves exact collection identity, metadata, chunk IDs, documents, metadatas, and 384d embeddings.
Excludes legacy v1/v2/empty collections and never includes operational logs.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import sys
from pathlib import Path
import chromadb

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIR = ROOT / "data" / "chroma"
COLLECTION_NAME = "zimweb_ielts_knowledge_local"
OUTPUT_PATH = ROOT / "data" / "curated_ielts_knowledge_local_384d.jsonl.gz"


def main() -> int:
    if not SOURCE_DIR.exists():
        print(f"ERROR: Source ChromaDB directory not found: {SOURCE_DIR}", file=sys.stderr)
        return 1

    client = chromadb.PersistentClient(path=str(SOURCE_DIR))
    col = client.get_collection(COLLECTION_NAME)
    total = col.count()
    if total == 0:
        print(f"ERROR: Collection '{COLLECTION_NAME}' is empty.", file=sys.stderr)
        return 1

    data = col.get(include=["documents", "metadatas", "embeddings"])
    ids = data["ids"]
    docs = data["documents"]
    metas = data["metadatas"]
    embs = data["embeddings"]

    header = {
        "_type": "collection_header",
        "collection_name": COLLECTION_NAME,
        "count": len(ids),
        "dimension": len(embs[0]) if len(embs) > 0 else 0,
        "metadata": col.metadata or {
            "provider": "local_onnx",
            "dimension": 384,
            "hnsw:space": "cosine",
            "model": "all-MiniLM-L6-v2",
        },
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(OUTPUT_PATH, "wt", encoding="utf-8", compresslevel=9) as fh:
        fh.write(json.dumps(header, ensure_ascii=False) + "\n")
        for cid, doc, meta, emb in zip(ids, docs, metas, embs):
            emb_list = [round(float(x), 6) for x in emb]
            fh.write(
                json.dumps(
                    {"id": cid, "document": doc, "metadata": meta, "embedding": emb_list},
                    ensure_ascii=False,
                )
                + "\n"
            )

    size_mb = round(OUTPUT_PATH.stat().st_size / (1024 * 1024), 2)
    sha = hashlib.sha256(OUTPUT_PATH.read_bytes()).hexdigest()[:16]
    print(json.dumps({"exported": len(ids), "dimension": header["dimension"], "size_mb": size_mb, "sha256_prefix": sha, "output": str(OUTPUT_PATH)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
