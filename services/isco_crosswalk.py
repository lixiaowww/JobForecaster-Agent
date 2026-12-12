"""ILO ISCO-08 & UAE MOHRE 9-level skill classification crosswalk.

Bridges the KB's 65 BLS SOC-anchored occupations to the International Standard
Classification of Occupations (ISCO-08) and the UAE Ministry of Human
Resources and Emiratisation (MOHRE) 9-level skill hierarchy.

Unanchored emerging AI-era roles (27 of 92) are reported honestly as
``unmapped_emerging`` rather than force-fitted to a residual code.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

from paths import PROJECT_ROOT

_CROSSWALK_PATH = PROJECT_ROOT / "data" / "soc_to_isco08.json"

MOHRE_LEVEL_NAMES_EN: dict[int, str] = {
    1: "Level 1 — Legislators, Managers & Executives",
    2: "Level 2 — Scientific, Technical & Human Professionals",
    3: "Level 3 — Technicians & Associate Professionals",
    4: "Level 4 — Clerical Support Workers",
    5: "Level 5 — Service & Sales Workers",
    6: "Level 6 — Skilled Agricultural, Forestry & Fishery Workers",
    7: "Level 7 — Craft & Related Trades Workers",
    8: "Level 8 — Plant & Machine Operators & Assemblers",
    9: "Level 9 — Elementary Occupations",
}

MOHRE_LEVEL_NAMES_AR: dict[int, str] = {
    1: "المستوى 1 — المشرعون والمديرون والتنفيذيون",
    2: "المستوى 2 — الأخصائيون في المجالات العلمية والتقنية والإنسانية",
    3: "المستوى 3 — الفنيون والمهنيون المساعدون",
    4: "المستوى 4 — موظفو الدعم الكتابي",
    5: "المستوى 5 — العاملون في الخدمات والمبيعات",
    6: "المستوى 6 — العاملون المهرة في الزراعة والغابات ومصائد الأسماك",
    7: "المستوى 7 — الحرفيون والمهن المرتبطة بها",
    8: "المستوى 8 — مشغلو الآلات والمعدات ومجمعوها",
    9: "المستوى 9 — المهن الأولية البسيطة",
}


@lru_cache(maxsize=4)
def _load_crosswalk_cached(path_str: str) -> dict[str, dict[str, Any]]:
    p = Path(path_str)
    if not p.is_file():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_soc_to_isco08(path: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Load the SOC -> ISCO-08 + MOHRE crosswalk mapping."""
    resolved = Path(path) if path is not None else _CROSSWALK_PATH
    if not resolved.is_absolute():
        resolved = PROJECT_ROOT / resolved
    return _load_crosswalk_cached(str(resolved))


def mohre_level_label(level: int | None, lang: str = "en") -> str:
    """Return a human-readable MOHRE skill-level label."""
    if level is None:
        return "دور ناشئ في الذكاء الاصطناعي (غير مصنف)" if lang == "ar" else "Emerging AI Role (Unmapped)"
    table = MOHRE_LEVEL_NAMES_AR if lang == "ar" else MOHRE_LEVEL_NAMES_EN
    return table.get(int(level), f"Level {level}")


_MOHRE_TIER_LABELS: dict[str, dict[str, str]] = {
    "skilled": {
        "en": "Skilled · Emiratisation-eligible (L1–L5)",
        "ar": "مهاري · مؤهل للتوطين (المستويات 1–5)",
    },
    "trades_and_operators": {
        "en": "Trades & Operators (L6–L8)",
        "ar": "المهن الحرفية والمشغّلون (المستويات 6–8)",
    },
    "elementary": {
        "en": "Elementary Tier (L9)",
        "ar": "المهن الأولية (المستوى 9)",
    },
    "unmapped_emerging": {
        "en": "Emerging AI Role (Unmapped)",
        "ar": "دور ذكاء اصطناعي ناشئ (غير مصنف)",
    },
}


def mohre_tier_label(tier: str, lang: str = "en") -> str:
    """Return a localized label for a MOHRE skill-tier category."""
    entry = _MOHRE_TIER_LABELS.get(tier, {})
    return entry.get("ar" if lang == "ar" else "en", tier)


def lookup_isco08(
    soc_code: str | None,
    *,
    crosswalk: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Look up ISCO-08 & UAE MOHRE metadata for a BLS SOC code."""
    code = (soc_code or "").strip()[:7]
    table = crosswalk if crosswalk is not None else load_soc_to_isco08()
    entry = table.get(code)
    if not entry:
        return {
            "isco08_code": None,
            "isco08_title": None,
            "isco08_major_group": None,
            "mohre_skill_level": None,
            "mohre_tier": "unmapped_emerging",
            "emiratisation_eligible": None,
            "isco08_status": "unmapped_emerging",
        }
    return {
        "isco08_code": entry.get("isco08_code"),
        "isco08_title": entry.get("isco08_title"),
        "isco08_major_group": entry.get("isco08_major_group"),
        "mohre_skill_level": entry.get("mohre_skill_level"),
        "mohre_tier": entry.get("mohre_tier", "skilled"),
        "emiratisation_eligible": entry.get("emiratisation_eligible"),
        "isco08_status": "mapped",
    }


def enrich_job_with_isco08(
    job: dict[str, Any],
    *,
    crosswalk: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Return a shallow copy of *job* enriched with ISCO-08 & MOHRE fields."""
    out = dict(job)
    out.update(lookup_isco08(job.get("soc_code"), crosswalk=crosswalk))
    return out


def enrich_jobs_with_isco08(
    jobs: list[dict[str, Any]],
    *,
    crosswalk: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Enrich a list of KB occupation records with ISCO-08 & MOHRE metadata."""
    table = crosswalk if crosswalk is not None else load_soc_to_isco08()
    return [enrich_job_with_isco08(j, crosswalk=table) for j in jobs]


def _min_retrain(job: dict[str, Any]) -> float | None:
    months = [
        float(t["retrain_months"])
        for t in (job.get("transition_targets") or [])
        if isinstance(t, dict) and t.get("retrain_months") is not None
    ]
    return min(months) if months else None


def summarize_by_mohre_level(
    scored_jobs: list[dict[str, Any]],
    *,
    lang: str = "en",
) -> list[dict[str, Any]]:
    """Aggregate occupation counts, risk, and reskilling horizon by MOHRE level."""
    enriched = enrich_jobs_with_isco08(scored_jobs)
    buckets: dict[int | None, list[dict[str, Any]]] = {}
    for j in enriched:
        buckets.setdefault(j.get("mohre_skill_level"), []).append(j)

    ordered_keys: list[int | None] = sorted([k for k in buckets if k is not None])
    if None in buckets:
        ordered_keys.append(None)

    rows: list[dict[str, Any]] = []
    for lvl in ordered_keys:
        group = buckets[lvl]
        n = len(group)
        avg_risk = sum(float(j.get("displacement_risk") or 0.0) for j in group) / n
        avg_imp = sum(float(j.get("impact_score") or 0.0) for j in group) / n
        retrains = [m for m in (_min_retrain(j) for j in group) if m is not None]
        avg_retrain = round(sum(retrains) / len(retrains), 1) if retrains else None
        high_risk_n = sum(1 for j in group if j.get("category") == "at_risk")
        tier = (
            "unmapped_emerging"
            if lvl is None
            else ("skilled" if lvl <= 5 else ("trades_and_operators" if lvl <= 8 else "elementary"))
        )
        rows.append({
            "mohre_skill_level": lvl,
            "label": mohre_level_label(lvl, lang=lang),
            "mohre_tier": tier,
            "emiratisation_eligible": (lvl <= 5) if lvl is not None else None,
            "occupation_count": n,
            "at_risk_count": high_risk_n,
            "avg_displacement_risk": round(avg_risk, 3),
            "avg_impact_score": round(avg_imp, 3),
            "avg_min_retrain_months": avg_retrain,
        })
    return rows
