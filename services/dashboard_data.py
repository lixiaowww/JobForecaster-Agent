"""Dashboard data access via services layer (no Streamlit)."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import evolution as ev
import job_radar
from paths import PROJECT_ROOT
from registry import Registry
from schemas import Prediction
from services.config_loader import load_config
from services.isco_crosswalk import load_soc_to_isco08
from services.read_model import get_ood_assessment, get_scoreboard, search_jobs
from services.track_record import (
    partition_by_origin,
    scoreboard_subset,
    seed_prediction_ids,
    upcoming_resolutions,
)


def get_scoreboard_data() -> dict[str, Any]:
    return get_scoreboard()


def get_predictions() -> list[Prediction]:
    return Registry().load()


def get_track_record_views() -> dict[str, Any]:
    """Predictions partitioned by origin with per-origin scoreboards."""
    preds = get_predictions()
    seed_ids = seed_prediction_ids()
    seed_preds, live_preds = partition_by_origin(preds, seed_ids)
    return {
        "seed_ids": seed_ids,
        "seed_preds": seed_preds,
        "live_preds": live_preds,
        "seed_scoreboard": scoreboard_subset(seed_preds),
        "live_scoreboard": scoreboard_subset(live_preds),
        "upcoming_live": upcoming_resolutions(live_preds),
    }


def build_evolution_prior(scenario: dict[str, Any], *, n_bootstrap: int | None = None) -> ev.EvolutionPrior:
    cfg = load_config()
    boot = n_bootstrap if n_bootstrap is not None else int(cfg.get("evolution", {}).get("n_bootstrap", 50))
    return ev.build_prior(current_scenario=scenario, n_bootstrap=boot)


def get_ood_for_scenario(scenario: dict[str, Any], *, n_bootstrap: int = 10) -> dict[str, Any]:
    return get_ood_assessment(scenario, n_bootstrap=n_bootstrap)


def hybrid_job_search(
    query: str,
    industry: str,
    scenario: dict[str, Any],
    *,
    limit: int = 50,
) -> list[dict]:
    cfg = load_config()
    jr = cfg.get("job_radar", {})
    kb_path = jr.get("kb_path", "data/jobs_kb.json")
    jobs = search_jobs(
        query=query,
        industry=industry,
        scenario_params=scenario,
        alpha=float(jr.get("alpha", 0.6)),
        beta=float(jr.get("beta", 0.4)),
        kb_path=kb_path,
        embedder=job_radar._default_embedder(),
    )
    jobs.sort(key=lambda j: j.get("hybrid_score", 0.0), reverse=True)
    return jobs[:limit]


def get_autonomy_summary() -> dict[str, Any]:
    """Summarize live autonomous loop, PatchClaim calibration & KB grounding."""
    cfg = load_config()
    live_path = PROJECT_ROOT / "data" / "predictions_live.jsonl"
    live_count = 0
    live_open_count = 0
    live_resolved_count = 0
    live_ambiguous_count = 0
    latest_live_date = None
    if live_path.is_file():
        for line in live_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            live_count += 1
            try:
                row = json.loads(line)
                st_val = str(row.get("status") or "")
                if st_val in ("resolved_true", "resolved_false"):
                    live_resolved_count += 1
                elif st_val == "ambiguous":
                    live_ambiguous_count += 1
                else:
                    live_open_count += 1
                created = str(row.get("created_at") or "")[:10]
                if created and (latest_live_date is None or created > latest_live_date):
                    latest_live_date = created
            except Exception:
                continue

    kb_path = Path(cfg.get("job_radar", {}).get("kb_path", "data/jobs_kb.json"))
    if not kb_path.is_absolute():
        kb_path = PROJECT_ROOT / kb_path
    jobs = job_radar.load_knowledge_base(str(kb_path), apply_calibration=False)
    crosswalk = load_soc_to_isco08()
    soc_anchored = sum(1 for j in jobs if j.get("soc_code"))
    isco_mapped = sum(1 for j in jobs if (j.get("soc_code") or "")[:7] in crosswalk)

    prov_path = Path(cfg.get("job_query_agent", {}).get("provenance_path", "data/provenance_log.jsonl"))
    if not prov_path.is_absolute():
        prov_path = PROJECT_ROOT / prov_path
    provenance_count = 0
    if prov_path.is_file():
        provenance_count = sum(1 for ln in prov_path.read_text(encoding="utf-8").splitlines() if ln.strip())

    claims_summary: dict[str, Any] = {"total": 0, "open": 0, "resolved": 0, "mean_brier": None}
    recent_claims: list[dict[str, Any]] = []
    try:
        from services.job_query_agent.claims import ClaimStore, claim_scoreboard

        store = ClaimStore()
        all_claims = store.load()
        if all_claims:
            claims_summary = claim_scoreboard(all_claims)
            for c in sorted(all_claims, key=lambda x: str(x.created_at), reverse=True)[:10]:
                recent_claims.append({
                    "id": c.id,
                    "patch_type": c.patch_type,
                    "claim": c.claim,
                    "confidence": c.confidence,
                    "status": c.status.value if hasattr(c.status, "value") else str(c.status),
                    "resolution_date": str(c.resolution_date),
                    "brier": c.brier,
                })
    except Exception:
        pass

    return {
        "live_predictions_count": live_count,
        "live_open_count": live_open_count,
        "live_resolved_count": live_resolved_count,
        "live_ambiguous_count": live_ambiguous_count,
        "latest_live_date": latest_live_date or "N/A",
        "cadence_hours": round(float(cfg.get("interval_seconds", 86400)) / 3600, 1),
        "require_review": bool(cfg.get("require_review", True)),
        "claims_gate_enabled": bool(cfg.get("job_query_agent", {}).get("claims", {}).get("gate", {}).get("enabled", True)),
        "claims_summary": claims_summary,
        "recent_claims": recent_claims,
        "provenance_count": provenance_count,
        "kb_total_roles": len(jobs),
        "soc_anchored_roles": soc_anchored,
        "isco_mapped_roles": isco_mapped,
        "emerging_unmapped_roles": max(0, len(jobs) - isco_mapped),
    }
