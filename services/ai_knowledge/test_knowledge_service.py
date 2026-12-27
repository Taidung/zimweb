import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))

import knowledge_service as ks


class KnowledgeExtractionTests(unittest.TestCase):
    def test_all_six_pdfs_discovered(self):
        pdfs = ks.discover_pdfs()
        self.assertEqual(len(pdfs), 6)

    def test_page_counts_and_text_pages(self):
        pdfs = ks.discover_pdfs()
        for pdf in pdfs:
            document = ks.extract_pdf(pdf)
            self.assertGreater(document["page_count"], 0)
            self.assertGreaterEqual(document["extracted_page_count"], 0)

    def test_stable_chunks(self):
        pdfs = ks.discover_pdfs()
        chunks = []
        for pdf in pdfs:
            document = ks.extract_pdf(pdf)
            first = ks.semantic_chunks(document)
            second = ks.semantic_chunks(document)
            self.assertEqual([c["chunk_id"] for c in first], [c["chunk_id"] for c in second])
            chunks.extend(first)
        self.assertGreater(len(chunks), 0)
        self.assertEqual(len({c["chunk_id"] for c in chunks}), len(chunks))

    def test_duplicate_ingestion_is_idempotent_when_key_is_present(self):
        if not (ks.os.getenv("GEMINI_API_KEY") or ks.os.getenv("GOOGLE_API_KEY")):
            self.skipTest("GEMINI_API_KEY is not configured")
        collection = ks.chroma_client().get_or_create_collection(name=ks.DEFAULT_COLLECTION)
        pdf_count = sum(1 for _ in ks.discover_pdfs())
        self.assertEqual(pdf_count, 6)
        before = collection.count()
        records = collection.get(include=[]).get("ids", [])
        self.assertEqual(before, len(set(records)))
        all_chunks = []
        for pdf in ks.discover_pdfs():
            all_chunks.extend(ks.semantic_chunks(ks.extract_pdf(pdf)))
        missing = len(set(c["id"] for c in all_chunks) - set(records))
        if missing:
            self.skipTest("Remaining embedding quota is exhausted")
        first = ks.ingest_all()
        second = ks.ingest_all()
        self.assertEqual(first["ingested_count"], second["ingested_count"])

    def test_chroma_persistence_restart(self):
        client1 = ks.chroma_client()
        collections1 = {item.name for item in client1.list_collections()}
        client2 = ks.chroma_client()
        collections2 = {item.name for item in client2.list_collections()}
        self.assertEqual(collections1, collections2)

    def test_chroma_skill_filter_with_real_vectors(self):
        collection = ks.chroma_client().get_or_create_collection(name=ks.DEFAULT_COLLECTION)
        records = collection.get(include=["embeddings", "metadatas"])
        self.assertGreater(collection.count(), 0)
        response = collection.query(
            query_embeddings=[records["embeddings"][0]],
            n_results=min(20, collection.count()),
            include=["documents", "metadatas", "distances"],
            where={"skill": "IELTS_SPEAKING"},
        )
        self.assertGreater(len(response["documents"][0]), 0)
        self.assertTrue(
            all(metadata["skill"] == "IELTS_SPEAKING" for metadata in response["metadatas"][0])
        )

    def test_rag_context_and_citation_verification(self):
        result = {
            "filename": "IELTS_Writing_Masterclass_8_5.pdf",
            "page_start": 42,
            "page_end": 42,
            "source_text": "Task 2 essay structure.",
        }
        context = ks.build_rag_context([result])
        self.assertIn("IELTS_Writing_Masterclass_8_5.pdf", context)
        self.assertIn("trang 42", context)
        answer = "Use a four-paragraph structure (IELTS_Writing_Masterclass_8_5.pdf, trang 42)."
        citations = ks.verify_citations(answer, [result])
        self.assertEqual(len(citations["verified"]), 1)
        self.assertEqual(citations["uncited_retrievals"], [])

    def test_retrieval_quality_reports_unique_sources(self):
        results = [
            {"filename": "A.pdf", "page_start": 1, "distance": 0.2},
            {"filename": "A.pdf", "page_start": 2, "distance": 0.4},
            {"filename": "B.pdf", "page_start": 3, "distance": 1.1},
        ]
        quality = ks.evaluate_retrieval_quality(results)
        self.assertEqual(quality["result_count"], 3)
        self.assertEqual(quality["unique_source_count"], 3)
        self.assertEqual(quality["within_threshold_count"], 2)

    def test_speaking_master_plan_clean_recovery(self):
        pdf = ks.PDF_ROOT / "ielts speaking master plan.pdf"
        doc = ks.extract_pdf(pdf)
        self.assertEqual(doc["page_count"], 166)
        page3 = doc["pages"][2]["text"]
        self.assertIn("IELTS Speaking 8.5 Master", page3)
        self.assertIn("Master Speaking Strategies", page3)
        self.assertNotIn(",(/76", page3)
        self.assertNotIn("6SHDNLQJ", page3)
        page50 = doc["pages"][49]["text"]
        self.assertIn("residence with an 8.5", page50)
        self.assertIn("doesn't", page50)

    def test_chroma_v2_collection_integrity(self):
        client = ks.chroma_client()
        collections = {c.name for c in client.list_collections()}
        self.assertIn("zimweb_ielts_knowledge_v2", collections)
        coll_v2 = client.get_collection("zimweb_ielts_knowledge_v2")
        self.assertGreaterEqual(coll_v2.count(), 980)
        records = coll_v2.get(include=["metadatas", "embeddings"])
        self.assertEqual(len(records["ids"]), len(set(records["ids"])))
        self.assertEqual(len(records["embeddings"][0]), 3072)

    def test_speaking_clean_retrieval_v2(self):
        client = ks.chroma_client()
        coll_v2 = client.get_collection("zimweb_ielts_knowledge_v2")
        records = coll_v2.get(
            where={"filename": "ielts speaking master plan.pdf"},
            limit=1,
            include=["embeddings", "documents", "metadatas"],
        )
        self.assertGreater(len(records["documents"]), 0)
        vec = records["embeddings"][0]
        res = coll_v2.query(
            query_embeddings=[vec],
            n_results=3,
            include=["documents", "metadatas"],
        )
        self.assertGreater(len(res["documents"][0]), 0)
        for doc_text in res["documents"][0]:
            self.assertNotIn(",(/76", doc_text)
            self.assertNotIn("6SHDNLQJ", doc_text)


class Mission3RAGCoreTests(unittest.TestCase):
    def test_embedding_registry_completeness(self):
        self.assertIn("zimweb_ielts_knowledge_v2", ks.EMBEDDING_REGISTRY)
        self.assertIn("zimweb_ielts_knowledge_local", ks.EMBEDDING_REGISTRY)
        self.assertIn("zimweb_ielts_knowledge_v1", ks.EMBEDDING_REGISTRY)
        v2_meta = ks.EMBEDDING_REGISTRY["zimweb_ielts_knowledge_v2"]
        self.assertEqual(v2_meta["dimension"], 3072)
        self.assertEqual(v2_meta["model"], "gemini-embedding-2")
        loc_meta = ks.EMBEDDING_REGISTRY["zimweb_ielts_knowledge_local"]
        self.assertEqual(loc_meta["dimension"], 384)
        self.assertEqual(loc_meta["model"], "all-MiniLM-L6-v2")

    def test_embedding_compatibility_enforcement(self):
        # Compatible calls must succeed
        self.assertTrue(ks.validate_embedding_compatibility("zimweb_ielts_knowledge_v2", "gemini-embedding-2", 3072))
        self.assertTrue(ks.validate_embedding_compatibility("zimweb_ielts_knowledge_local", "all-MiniLM-L6-v2", 384))
        # Incompatible dimension must raise ValueError
        with self.assertRaises(ValueError):
            ks.validate_embedding_compatibility("zimweb_ielts_knowledge_v2", "gemini-embedding-2", 384)
        # Incompatible model must raise ValueError
        with self.assertRaises(ValueError):
            ks.validate_embedding_compatibility("zimweb_ielts_knowledge_v2", "all-MiniLM-L6-v2", 3072)

    def test_local_collection_full_corpus_integrity(self):
        client = ks.chroma_client()
        collections = {c.name for c in client.list_collections()}
        self.assertIn("zimweb_ielts_knowledge_local", collections)
        col_local = client.get_collection("zimweb_ielts_knowledge_local")
        self.assertEqual(col_local.count(), 1061)
        records = col_local.get(include=["metadatas", "embeddings"])
        self.assertEqual(len(records["ids"]), len(set(records["ids"])))
        self.assertEqual(len(records["embeddings"][0]), 384)

    def test_skill_detection_and_confidence(self):
        # Speaking
        spk = ks.detect_ielts_skill("What are the best strategies for IELTS speaking part 2 cue card description?")
        self.assertEqual(spk["skill"], "IELTS_SPEAKING")
        self.assertGreaterEqual(spk["confidence"], 0.6)
        # Writing
        wrt = ks.detect_ielts_skill("How to write a task 2 essay introduction and body paragraphs?")
        self.assertEqual(wrt["skill"], "IELTS_WRITING")
        self.assertGreaterEqual(wrt["confidence"], 0.6)
        # Ambiguous query should abstain safely to IELTS_GENERAL
        amb = ks.detect_ielts_skill("hello there")
        self.assertEqual(amb["skill"], "IELTS_GENERAL")
        self.assertEqual(amb["confidence"], 0.0)

    def test_citation_validation_logic(self):
        sample_sources = [
            {"filename": "IELTS_Writing_Masterclass_8_5.pdf", "page_start": 42, "page_end": 43},
            {"filename": "ielts speaking master plan.pdf", "page_start": 50, "page_end": 50},
        ]
        # Grounded answer with valid citations
        valid_answer = (
            "According to the guide, four paragraphs are recommended (IELTS_Writing_Masterclass_8_5.pdf, p. 42). "
            "For speaking, stay relaxed (ielts speaking master plan.pdf, trang 50)."
        )
        report = ks.validate_citations(valid_answer, sample_sources)
        self.assertTrue(report["is_grounded"])
        self.assertEqual(len(report["verified_citations"]), 2)
        self.assertEqual(len(report["hallucinated_citations"]), 0)

        # Answer with fabricated / hallucinated page
        hallucinated_answer = "Structure is found in (IELTS_Writing_Masterclass_8_5.pdf, p. 999)."
        bad_report = ks.validate_citations(hallucinated_answer, sample_sources)
        self.assertFalse(bad_report["is_grounded"])
        self.assertEqual(len(bad_report["hallucinated_citations"]), 1)
        self.assertEqual(bad_report["hallucinated_citations"][0]["page"], 999)

    def test_empty_retrieval_behavior(self):
        res = ks.retrieve_knowledge("Speaking test tips", page=99999)
        self.assertEqual(res["status"], "VERIFIED")
        self.assertEqual(len(res["results"]), 0)

    def test_local_retrieval_and_telemetry(self):
        res = ks.retrieve("How should you write an IELTS letter of complaint?", collection="zimweb_ielts_knowledge_local", top_k=3)
        self.assertEqual(res["status"], "VERIFIED")
        self.assertGreater(len(res["results"]), 0)
        telemetry = res["router_telemetry"]
        self.assertEqual(telemetry["collection_used"], "zimweb_ielts_knowledge_local")
        self.assertEqual(telemetry["embedding_provider"], "local_onnx")
        self.assertEqual(telemetry["embedding_model"], "all-MiniLM-L6-v2")

    def test_get_sources_helper(self):
        ret = ks.retrieve("Past present future method in speaking", collection="zimweb_ielts_knowledge_local", top_k=3)
        sources = ks.get_sources(ret)
        self.assertGreater(len(sources), 0)
        for s in sources:
            self.assertIn("filename", s)
            self.assertIn("page_start", s)
            self.assertIn("excerpt", s)

    def test_evaluate_answer_helper(self):
        sources = [{"filename": "ielts speaking master plan.pdf", "page_start": 43, "page_end": 43, "source_text": "Past present future"}]
        answer = "You should use the Past/Present/Future trick (ielts speaking master plan.pdf, trang 43)."
        eval_res = ks.evaluate_answer("What is the past present future trick?", answer, sources)
        self.assertTrue(eval_res["is_grounded"])
        self.assertEqual(eval_res["citation_count"], 1)
        self.assertEqual(eval_res["hallucinated_count"], 0)

    def test_hybrid_retrieval_mode(self):
        res = ks.retrieve_ielts_knowledge(
            "formal letter of application structure",
            collection_name="zimweb_ielts_knowledge_local",
            top_k=3,
            search_mode="hybrid"
        )
        self.assertEqual(res["status"], "VERIFIED")
        self.assertGreater(len(res["results"]), 0)
        self.assertEqual(res["router_telemetry"]["search_mode"], "hybrid")
        self.assertIn("rrf_score", res["results"][0])



if __name__ == "__main__":
    unittest.main()
