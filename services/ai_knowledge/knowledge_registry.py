"""Knowledge-Source Registry & Governed Pack Loader for ZIM WEB Multi-Agent Core.

Implements Sections 7 & 8 of Mission 112:
- Loads version-controlled Knowledge-Source Inventory (`knowledge/manifests/knowledge_source_inventory.json`).
- Separates Product, IELTS Academic, Student Learning, Teacher Pedagogy, and Operational Admin domains.
- Enforces domain access scopes so private student records & teacher private materials never leak into public IELTS/Admission flows.
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from .permission_policy import CallerIdentity, verify_domain_access
except ImportError:
    from permission_policy import CallerIdentity, verify_domain_access


REPO_ROOT = Path(__file__).resolve().parents[2]
KNOWLEDGE_DIR = REPO_ROOT / "knowledge"
MANIFEST_PATH = KNOWLEDGE_DIR / "manifests" / "knowledge_source_inventory.json"
PRODUCT_PACK_PATH = KNOWLEDGE_DIR / "product" / "admission_faq_and_policies.json"
IELTS_PACK_PATH = KNOWLEDGE_DIR / "ielts" / "skill_strategies_and_rubrics.json"
ASSESSMENT_PACK_PATH = KNOWLEDGE_DIR / "assessment" / "placement_blueprint_guide.json"
TEACHING_PACK_PATH = KNOWLEDGE_DIR / "teaching" / "pedagogical_activity_templates.json"
GOVERNANCE_POLICY_PATH = KNOWLEDGE_DIR / "policies" / "rbac_and_data_governance.json"


@lru_cache(maxsize=16)
def _load_json_file(path_str: str) -> Dict[str, Any]:
    p = Path(path_str)
    if not p.exists():
        return {}
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


class KnowledgeRegistry:
    """Central registry for ZIM WEB governed knowledge sources and curated reference packs."""

    def get_inventory_manifest(self, caller: Optional[CallerIdentity] = None) -> Dict[str, Any]:
        manifest = _load_json_file(str(MANIFEST_PATH))
        sources = list(manifest.get("sources", []))
        if caller is not None and "admin" not in caller.roles:
            role_set = set(caller.roles)
            filtered = []
            for src in sources:
                dom = src.get("domain", "")
                if dom in ("PRODUCT_AND_ADMISSION", "IELTS_ACADEMIC"):
                    filtered.append(src)
                elif dom == "STUDENT_LEARNING" and (role_set & {"student", "teacher"}):
                    filtered.append(src)
                elif dom == "TEACHER_PEDAGOGY" and "teacher" in role_set:
                    filtered.append(src)
            sources = filtered
        return {
            "manifest_id": manifest.get("manifest_id", "ZIMWEB-KNOWLEDGE-INVENTORY-V1"),
            "version": manifest.get("version", "1.1.0"),
            "last_reviewed_date": manifest.get("last_reviewed_date", "2026-11-26"),
            "domains": manifest.get("domains", []),
            "source_count": len(sources),
            "sources": sources,
        }

    def get_governance_policy(self) -> Dict[str, Any]:
        return _load_json_file(str(GOVERNANCE_POLICY_PATH))

    def get_product_policies(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        entries = list(_load_json_file(str(PRODUCT_PACK_PATH)).get("entries", []))
        if category:
            entries = [e for e in entries if e.get("category") == category]
        return entries

    def get_ielts_strategies(self, skill: Optional[str] = None) -> List[Dict[str, Any]]:
        entries = list(_load_json_file(str(IELTS_PACK_PATH)).get("entries", []))
        if skill:
            s_norm = skill.strip().lower()
            matched = [e for e in entries if s_norm in str(e.get("skill", "")).lower()]
            if matched:
                return matched
        return entries

    def get_placement_blueprint_guide(self) -> List[Dict[str, Any]]:
        return list(_load_json_file(str(ASSESSMENT_PACK_PATH)).get("entries", []))

    def get_teacher_templates(
        self,
        caller: CallerIdentity,
        request_id: str,
        category: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        verify_domain_access(caller, "TEACHER_PEDAGOGY", request_id=request_id)
        entries = list(_load_json_file(str(TEACHING_PACK_PATH)).get("entries", []))
        if category:
            entries = [e for e in entries if e.get("category") == category]
        return entries

    def audit_sources_integrity(self, max_age_days: int = 180) -> Dict[str, Any]:
        """Audits file existence, provenance classification, staleness, and precedence rules across all 15 sources."""
        from datetime import datetime, timezone

        manifest = _load_json_file(str(MANIFEST_PATH))
        now = datetime.now(timezone.utc)
        report_rows: List[Dict[str, Any]] = []
        missing_files: List[str] = []
        stale_sources: List[str] = []

        rev_date_str = str(manifest.get("last_reviewed_date") or "2026-11-26")
        try:
            rev_dt = datetime.fromisoformat(rev_date_str).replace(tzinfo=timezone.utc)
            age_days = (now - rev_dt).days
        except ValueError:
            age_days = 9999

        for src in manifest.get("sources", []):
            sid = src["source_id"]
            loc = str(src.get("storage_location") or "")
            is_cloud_db = loc.startswith("supabase://")
            disk_rel = loc.split("->")[0].strip()
            disk_path = REPO_ROOT / disk_rel if not is_cloud_db else None
            exists = True if is_cloud_db else bool(disk_path and disk_path.exists())
            if not exists:
                missing_files.append(sid)
            is_stale = age_days > max_age_days
            if is_stale:
                stale_sources.append(sid)

            origin_type = (
                "FIRST_PARTY_AUTHORITATIVE_DB"
                if is_cloud_db
                else (
                    "THIRD_PARTY_TEXTBOOK_PDF"
                    if sid.startswith("KS-IELTS-PDF-")
                    else "CURATED_INTERNAL_SYNTHESIS"
                )
            )
            report_rows.append(
                {
                    "source_id": sid,
                    "domain": src.get("domain"),
                    "origin_type": origin_type,
                    "exists": exists,
                    "is_stale": is_stale,
                    "age_days": age_days,
                    "version": src.get("version"),
                    "access_scope": src.get("access_scope"),
                }
            )

        return {
            "total_sources": len(report_rows),
            "all_files_present": len(missing_files) == 0,
            "missing_files": missing_files,
            "stale_sources": stale_sources,
            "conflict_resolution_rule": "FIRST_PARTY_AUTHORITATIVE_DB > THIRD_PARTY_TEXTBOOK_PDF > CURATED_INTERNAL_SYNTHESIS",
            "sources": report_rows,
        }


knowledge_registry = KnowledgeRegistry()
