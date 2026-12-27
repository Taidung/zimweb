# BACKUP AND RECOVERY PROCEDURES — ZIM WEB

**Project:** ZIM WEB  
**Scope:** Core IELTS Library, ChromaDB Vector Store, Database DDL, and Ingestion Metadata  
**Author:** DevOps & Database Lead  
**Date:** 2026-11-22  

---

## 1. BACKUP PROTOCOL & INTEGRITY PRINCIPLES

1. **Zero Secret Leakage:** Never copy `.env`, `.env.local`, or any credentials into backup archives.
2. **Cryptographic Verification:** Every backup must produce a SHA-256 checksum manifest (`MANIFEST.sha256` and `MANIFEST.json`).
3. **Data Preservation:** The six original IELTS PDFs in `IELTS 8.5/` and the pre-existing ChromaDB persistence files in `data/chroma/` are immutable source-of-truth records and must never be deleted or overwritten in place.
4. **Isolated Storage:** Local backups reside under `backups/`, which is excluded from Git tracking in `.gitignore`.

---

## 2. BASELINE BACKUP RECORD (`baseline_v1.0`)

A complete, cryptographically verified baseline backup was created on **2026-11-22** at:
`D:\quang_nguyen_ptit\zimwweb\backups\baseline_v1.0`

### Verified Backup Manifest (16 Files Total)

| File Path in Backup | Size (Bytes) | SHA-256 Hash | Integrity Verified? |
|---|---|---|---|
| `IELTS 8.5/ielts speaking master plan.pdf` | 691,420 | `a92fbb2f6e35acb92bfd1796027edd70024b09be3044ef328109a2250f7228fa` | **YES** |
| `IELTS 8.5/IELTS Vocabulary Masterclass 8.5. Book 1. Roche Marc. 2018, 210p.pdf` | 4,559,868 | `ce1986f1988b1704b57a25c50da74e2073490adfcda438e057a1d5016b4a3f0a` | **YES** |
| `IELTS 8.5/IELTS_Collocations_Masterclass.pdf` | 1,522,452 | `93fb56111b30a1328ba8ecf8fb5d9fa5cf01ec66b56fd1f9b78252dae49f8577` | **YES** |
| `IELTS 8.5/IELTS_Grammar_Masterclass_8.5 (1).pdf` | 1,668,213 | `8fef7816bc7064b2e74dc1b1d85c42f25a7f2c63bbaf21b2b06ba275622e0c3a` | **YES** |
| `IELTS 8.5/ielts_vocabulary_masterclass_85_book_ielts_listen.pdf` | 2,072,575 | `ef06ca54c5dd3c9e7c7ee0d85beff1af32ef5493316e09d42f45c128250e4825` | **YES** |
| `IELTS 8.5/IELTS_Writing_Masterclass_8_5.pdf` | 5,094,140 | `53733ef5225704ef5e6108f8b6cd0c91999c1f06b2a2f7fed7cf0f2c605bf21d` | **YES** |
| `data/chroma/chroma.sqlite3` | 22,384,640 | `30ff4ac6ce03ef418d197607730eec49e49755d5bb8f4a1ceeb0c51cfc03a566` | **YES** |
| `data/chroma/d4c615a2-.../data_level0.bin` | 11,297,052 | `db32e0fb279832488820cfebf0d463d12aa5bc828da0183050a416d860e0dbe9` | **YES** |
| `data/chroma/d4c615a2-.../header.bin` | 100 | `da76567a76c21b24bf288e2c076f7f2b1d38221804f8fc1ebfc5333ce6fb196e` | **YES** |
| `data/chroma/d4c615a2-.../index_metadata.pickle` | 72,848 | `5cb60188175e241c09ae5433a822008bc27bc79165b4c4fae9f5068aa143948c` | **YES** |
| `data/chroma/d4c615a2-.../length.bin` | 3,636 | `f4ee682a328b69b72b834fc07b539b7d522501a3034ceca6bf4d6f831ae3f2b4` | **YES** |
| `data/chroma/d4c615a2-.../link_lists.bin` | 7,920 | `ef98efdca15cb093ff9a6071ef635698e60475877f15b497b77051c504aaee46` | **YES** |
| `data/document_manifest.json` | 14,716 | `524c6e666388a979cefc946e31b672740445d31fb84a0d8f07973719914b4e28` | **YES** |
| `data/extraction_report.json` | 975,129 | `a1892b6b014ee57ea4d8c7ea32958742b7858cfa407c92b2d6ca069dff43003b` | **YES** |
| `supabase/migrations/202611220001_zim_learning_foundation.sql` | 10,231 | `1f3067c463e42fd3f8a4cbca7569a3cf13426503c27da2e272a27ff8ff843a08` | **YES** |
| `.env.example` | 446 | `e1feecbea010f3af577fb797c5cb19e83ae41094ce74c3e414c51480f2d4e8bb` | **YES** |

---

## 3. RESTORATION RUNBOOKS

### Runbook A: Restoring ChromaDB Vector Store
If `data/chroma/` becomes corrupted, deleted, or inconsistent:
1. Stop the FastAPI service (`services/ai_knowledge/app.py`).
2. Remove any corrupted files in `data/chroma/`:
   ```powershell
   Remove-Item -Recurse -Force data\chroma\*
   ```
3. Copy all files from the backup directory:
   ```powershell
   Copy-Item -Recurse -Force backups\baseline_v1.0\data\chroma\* data\chroma\
   ```
4. Verify checksum of `data/chroma/chroma.sqlite3`:
   ```powershell
   Get-FileHash data\chroma\chroma.sqlite3 -Algorithm SHA256
   ```
   Must match `30ff4ac6ce03ef418d197607730eec49e49755d5bb8f4a1ceeb0c51cfc03a566`.
5. Run unit tests to verify persistence restart:
   ```powershell
   python services\ai_knowledge\test_knowledge_service.py
   ```

### Runbook B: Restoring Source IELTS PDFs
If any of the 6 PDFs in `IELTS 8.5/` are damaged or deleted:
1. Re-copy the affected PDF from `backups/baseline_v1.0/IELTS 8.5/`:
   ```powershell
   Copy-Item -Force "backups\baseline_v1.0\IELTS 8.5\*" "IELTS 8.5\"
   ```
2. Verify integrity against `backups/baseline_v1.0/MANIFEST.sha256`.

### Runbook C: Restoring Database DDL & Extraction Reports
```powershell
Copy-Item -Force backups\baseline_v1.0\data\*.json data\
Copy-Item -Force backups\baseline_v1.0\supabase\migrations\* supabase\migrations\
```

---

*Disaster recovery runbook approved by DevOps & Database Lead.*
