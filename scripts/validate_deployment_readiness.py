"""ZIM WEB — Zero-Cost Deployment Readiness Validator (TSK-123).

Verifies local FastAPI /healthz, /readyz, 6-agent registry, 30-skill registry,
and required deployment artifacts without mutating live Supabase or printing secrets.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from fastapi.testclient import TestClient

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from services.ai_knowledge.app import app
from services.ai_knowledge.agent_core import AGENT_SPECIFICATIONS
from services.ai_knowledge.skill_registry import skill_registry


def main() -> int:
    client = TestClient(app)
    h = client.get("/healthz")
    r = client.get("/readyz")
    required_files = ["Dockerfile", "render.yaml", "fly.toml", "data/chroma", ".env.deployment.example"]
    missing = [f for f in required_files if not (ROOT / f).exists()]

    report = {
        "healthz_status": h.status_code,
        "healthz": h.json() if h.status_code == 200 else None,
        "readyz_status": r.status_code,
        "readyz": r.json() if r.status_code == 200 else None,
        "agents_registered": len(AGENT_SPECIFICATIONS),
        "skills_registered": len(skill_registry.list_specs()),
        "missing_artifacts": missing,
        "pass": (
            h.status_code == 200
            and r.status_code == 200
            and len(AGENT_SPECIFICATIONS) >= 6
            and len(skill_registry.list_specs()) >= 30
            and len(missing) == 0
        ),
    }
    print(json.dumps(report, indent=2))
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
