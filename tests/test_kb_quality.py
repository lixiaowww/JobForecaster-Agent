"""Knowledge-base transition sanity checks (offline, HR-1)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from paths import PROJECT_ROOT


def _load_kb() -> list[dict]:
    return json.loads((PROJECT_ROOT / "data" / "jobs_kb.json").read_text(encoding="utf-8"))


def test_all_transition_targets_exist_and_are_not_self():
    kb = _load_kb()
    by_id = {j["id"]: j for j in kb}
    for job in kb:
        for t in job.get("transition_targets", []):
            tid = t["target_id"]
            assert tid in by_id, f"{job['id']} references missing target {tid}"
            assert tid != job["id"], f"{job['id']} points to itself"


def test_no_non_agriculture_roles_recommend_farming():
    kb = _load_kb()
    for job in kb:
        if job.get("industry") == "Agriculture":
            continue
        targets = [t["target_id"] for t in job.get("transition_targets", [])]
        assert "agr_farmer" not in targets, f"{job['id']} ({job['industry']}) -> agr_farmer"
        assert "agr_agronomist" not in targets, f"{job['id']} ({job['industry']}) -> agr_agronomist"


def test_no_knowledge_work_roles_recommend_welding():
    kb = _load_kb()
    knowledge_industries = {"Finance", "Legal", "Tech", "Education", "Media", "Government", "Healthcare"}
    for job in kb:
        if job.get("industry") not in knowledge_industries:
            continue
        targets = [t["target_id"] for t in job.get("transition_targets", [])]
        assert "mfg_industrial_welder" not in targets, (
            f"{job['id']} ({job['industry']}) -> mfg_industrial_welder"
        )
