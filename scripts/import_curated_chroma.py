"""Import curated IELTS knowledge artifact into a fresh ChromaDB directory during Docker build.

Fails with non-zero exit code if artifact is missing, corrupted, or empty.
"""

from __future__ import annotations

import argparse
import gzip
import json
import sys
from pathlib import Path
import chromadb

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ARTIFACT = ROOT / "data" / "curated_ielts_knowledge_local_384d.jsonl.gz"
DEFAULT_TARGET = ROOT / "data" / "chroma"


def import_artifact(artifact_path: Path, target_dir: Path) -> dict:
    if not artifact_path.exists():
        raise FileNotFoundError(f"Curated knowledge artifact not found: {artifact_path}")

    target_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(target_dir))

    with gzip.open(artifact_path, "rt", encoding="utf-8") as fh:
        header = json.loads(fh.readline())
        if header.get("_type") != "collection_header" or int(header.get("count", 0)) <= 0:
            raise ValueError("Invalid or empty curated knowledge artifact header.")

        col_name = header["collection_name"]
        col_meta = header.get("metadata") or {
            "provider": "local_onnx",
            "dimension": 384,
            "hnsw:space": "cosine",
            "model": "all-MiniLM-L6-v2",
        }

        try:
            client.delete_collection(col_name)
        except Exception:
            pass

        col = client.create_collection(name=col_name, metadata=col_meta)

        ids, docs, metas, embs = [], [], [], []
        batch_size = 200
        imported = 0
        for line in fh:
            if not line.strip():
                continue
            rec = json.loads(line)
            ids.append(rec["id"])
            docs.append(rec["document"])
            metas.append(rec["metadata"])
            embs.append(rec["embedding"])
            if len(ids) >= batch_size:
                col.add(ids=ids, documents=docs, metadatas=metas, embeddings=embs)
                imported += len(ids)
                ids, docs, metas, embs = [], [], [], []
        if ids:
            col.add(ids=ids, documents=docs, metadatas=metas, embeddings=embs)
            imported += len(ids)

    final_count = col.count()
    if final_count <= 0 or final_count != int(header["count"]):
        raise RuntimeError(f"Imported count mismatch: expected {header['count']}, got {final_count}")

    return {"collection": col_name, "count": final_count, "dimension": header["dimension"], "target": str(target_dir)}


def main() -> int:
    parser = argparse.ArgumentParser(description="Import curated IELTS ChromaDB artifact")
    parser.add_argument("--artifact", default=str(DEFAULT_ARTIFACT))
    parser.add_argument("--target", default=str(DEFAULT_TARGET))
    args = parser.parse_args()
    result = import_artifact(Path(args.artifact), Path(args.target))
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
