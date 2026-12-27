"""Idempotent non-destructive migration from ChromaDB to Supabase rag_eval pgvector tables."""

import json
import os
from pathlib import Path
from dotenv import load_dotenv
from supabase import create_client
from services.ai_knowledge import knowledge_service as ks

load_dotenv(".env.local")
load_dotenv(".env")


def _build_rows(data: dict, expected_dim: int, model_name: str, ingestion_version: str) -> list[dict]:
    rows = []
    ids = data["ids"]
    docs = data["documents"]
    metas = data["metadatas"]
    embs = data["embeddings"]
    for i, cid in enumerate(ids):
        vec = list(embs[i])
        if len(vec) != expected_dim:
            raise ValueError(f"Dimension mismatch for {cid}: got {len(vec)}, expected {expected_dim}")
        meta = metas[i] or {}
        rows.append({
            "chunk_id": cid,
            "document_id": str(meta.get("document_id") or "doc-unknown"),
            "source_file": str(meta.get("source_file") or meta.get("title") or "unknown"),
            "page_number": int(meta.get("page_number") or 1),
            "skill_tag": str(meta.get("skill") or "IELTS_GENERAL"),
            "content": docs[i] or "",
            "metadata": meta,
            "embedding_model": model_name,
            "ingestion_version": ingestion_version,
            "embedding": "[" + ",".join(f"{float(x):.6f}" for x in vec) + "]",
        })
    return rows


def main():
    url = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    key = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SECRET_KEY")
    if not url or not key:
        raise RuntimeError("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY")

    sb = create_client(url, key)
    chroma = ks.chroma_client()

    # 1. Migrate 1,061 ONNX (384d)
    col_local = chroma.get_collection("zimweb_ielts_knowledge_local")
    dl = col_local.get(include=["embeddings", "documents", "metadatas"])
    rows_local = _build_rows(dl, 384, "all-MiniLM-L6-v2", "local-1.0")
    local_upserted = 0
    for start in range(0, len(rows_local), 50):
        batch = rows_local[start : start + 50]
        res = sb.rpc("rag_eval_upsert_local_384", {"rows": batch}).execute()
        local_upserted += int(res.data or 0)

    # 2. Migrate 981 Gemini (3072d)
    col_v2 = chroma.get_collection("zimweb_ielts_knowledge_v2")
    dv2 = col_v2.get(include=["embeddings", "documents", "metadatas"])
    rows_v2 = _build_rows(dv2, 3072, "gemini-embedding-2", "2.0")
    v2_upserted = 0
    for start in range(0, len(rows_v2), 20):
        batch = rows_v2[start : start + 20]
        res = sb.rpc("rag_eval_upsert_gemini_3072", {"rows": batch}).execute()
        v2_upserted += int(res.data or 0)

    # 3. Idempotency rerun check on first 10 rows of each
    sb.rpc("rag_eval_upsert_local_384", {"rows": rows_local[:10]}).execute()
    sb.rpc("rag_eval_upsert_gemini_3072", {"rows": rows_v2[:10]}).execute()

    summary = {
        "source_local_count": len(rows_local),
        "upserted_local_count": local_upserted,
        "source_v2_count": len(rows_v2),
        "upserted_v2_count": v2_upserted,
        "missing_in_v2": len(rows_local) - len(rows_v2),
    }
    Path("D:/.tmp").mkdir(parents=True, exist_ok=True)
    Path("D:/.tmp/pgvector_reconciliation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
