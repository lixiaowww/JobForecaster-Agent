"""UAE macroeconomic baseline (World Bank / ILOSTAT ARE) & Dubai D33 sector mapping.

Offline-first: reads ``data/uae_macro_cache.json`` or ``data/uae_macro_seed.json``
by default so tests and air-gapped environments never touch the network.
When ``refresh=True``, fetches live JSON from the free, unauthenticated World
Bank Indicators API v2 (country=ARE) and fails open to the seed snapshot.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any

from paths import PROJECT_ROOT
from services.isco_crosswalk import enrich_jobs_with_isco08

_DEFAULT_SEED_PATH = PROJECT_ROOT / "data" / "uae_macro_seed.json"
_DEFAULT_CACHE_PATH = PROJECT_ROOT / "data" / "uae_macro_cache.json"
_DEFAULT_D33_PATH = PROJECT_ROOT / "data" / "uae_d33_sectors.json"

_WB_BASE = "https://api.worldbank.org/v2/country/ARE/indicator"
_INDICATORS: dict[str, tuple[str, str, str]] = {
    "NY.GDP.MKTP.KD.ZG": (
        "Real GDP growth (annual %)",
        "نمو الناتج المحلي الإجمالي الحقيقي (سنوي %)",
        "%",
    ),
    "SL.UEM.TOTL.ZS": (
        "Unemployment rate (% of labor force, ILO)",
        "معدل البطالة (% من القوى العاملة، تقدير منظمة العمل الدولية)",
        "%",
    ),
    "SL.TLF.CACT.ZS": (
        "Labor force participation rate (% ages 15+)",
        "معدل المشاركة في القوى العاملة (% 15 عاماً فأكثر)",
        "%",
    ),
    "SL.SRV.EMPL.ZS": (
        "Employment in services (% of total)",
        "التوظيف في قطاع الخدمات (% من الإجمالي)",
        "%",
    ),
    "SL.IND.EMPL.ZS": (
        "Employment in industry (% of total)",
        "التوظيف في قطاع الصناعة (% من الإجمالي)",
        "%",
    ),
}


def _resolve(path: str | Path) -> Path:
    p = Path(path)
    return p if p.is_absolute() else PROJECT_ROOT / p


def fetch_world_bank_uae_macro(*, timeout: int = 12) -> dict[str, Any] | None:
    """Fetch latest UAE (ARE) macro & labor indicators from World Bank API v2."""
    import requests

    codes = ";".join(_INDICATORS.keys())
    url = f"{_WB_BASE}/{codes}"
    try:
        resp = requests.get(
            url,
            params={"format": "json", "per_page": 100},
            timeout=timeout,
        )
        resp.raise_for_status()
        payload = resp.json()
        if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
            return None
    except Exception:
        return None

    by_code: dict[str, list[tuple[str, float]]] = {}
    for row in payload[1]:
        if not isinstance(row, dict):
            continue
        ind = (row.get("indicator") or {}).get("id")
        val = row.get("value")
        yr = row.get("date")
        if ind in _INDICATORS and val is not None and yr:
            by_code.setdefault(ind, []).append((str(yr), float(val)))

    if not by_code:
        return None

    indicators_out: dict[str, dict[str, Any]] = {}
    for code, (label_en, label_ar, unit) in _INDICATORS.items():
        pts = sorted(by_code.get(code, []), key=lambda x: x[0], reverse=True)
        if not pts:
            continue
        yr, val = pts[0]
        prev_yr, prev_val = pts[1] if len(pts) > 1 else (None, None)
        indicators_out[code] = {
            "label_en": label_en,
            "label_ar": label_ar,
            "unit": unit,
            "year": yr,
            "value": round(val, 2),
            "prev_year": prev_yr,
            "prev_value": round(prev_val, 2) if prev_val is not None else None,
        }

    if not indicators_out:
        return None

    return {
        "region": "UAE",
        "country_code": "ARE",
        "source": "World Bank Indicators API v2 / ILOSTAT (ARE)",
        "granularity": "national_annual",
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "indicators": indicators_out,
    }


def load_uae_macro(
    *,
    refresh: bool = False,
    cache_path: str | Path = _DEFAULT_CACHE_PATH,
    seed_path: str | Path = _DEFAULT_SEED_PATH,
) -> dict[str, Any]:
    """Load UAE macro indicators from cache/seed, optionally refreshing live."""
    cache_p = _resolve(cache_path)
    seed_p = _resolve(seed_path)

    if refresh:
        live = fetch_world_bank_uae_macro()
        if live:
            try:
                cache_p.parent.mkdir(parents=True, exist_ok=True)
                cache_p.write_text(json.dumps(live, indent=2, ensure_ascii=False), encoding="utf-8")
            except Exception:
                pass
            return live

    for candidate in (cache_p, seed_p):
        if candidate.is_file():
            try:
                data = json.loads(candidate.read_text(encoding="utf-8"))
                if isinstance(data, dict) and data.get("indicators"):
                    return data
            except Exception:
                continue

    return {
        "region": "UAE",
        "country_code": "ARE",
        "source": "World Bank Indicators API v2 / ILOSTAT (ARE)",
        "granularity": "national_annual",
        "indicators": {},
    }


@lru_cache(maxsize=4)
def _load_d33_cached(path_str: str) -> dict[str, dict[str, Any]]:
    p = Path(path_str)
    if not p.is_file():
        return {}
    data = json.loads(p.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


def load_d33_sectors(path: str | Path | None = None) -> dict[str, dict[str, Any]]:
    """Load Dubai Economic Agenda (D33) sector mappings."""
    resolved = _resolve(path) if path is not None else _DEFAULT_D33_PATH
    return _load_d33_cached(str(resolved))


def d33_pillar_for_industry(
    industry: str,
    *,
    lang: str = "en",
    sectors: dict[str, dict[str, Any]] | None = None,
) -> str:
    table = sectors if sectors is not None else load_d33_sectors()
    entry = table.get(industry, {})
    if lang == "ar":
        return entry.get("pillar_ar") or industry
    return entry.get("pillar_en") or industry


def summarize_by_d33_sector(
    scored_jobs: list[dict[str, Any]],
    *,
    lang: str = "en",
    sectors: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Aggregate scored occupations by Dubai D33 strategic sector."""
    sector_map = sectors if sectors is not None else load_d33_sectors()
    enriched = enrich_jobs_with_isco08(scored_jobs)
    by_ind: dict[str, list[dict[str, Any]]] = {}
    for j in enriched:
        by_ind.setdefault(j.get("industry", "Other"), []).append(j)

    rows: list[dict[str, Any]] = []
    for ind, group in by_ind.items():
        n = len(group)
        meta = sector_map.get(ind, {})
        avg_risk = sum(float(j.get("displacement_risk") or 0.0) for j in group) / n
        avg_imp = sum(float(j.get("impact_score") or 0.0) for j in group) / n
        at_risk_n = sum(1 for j in group if j.get("category") == "at_risk")
        skilled_n = sum(1 for j in group if j.get("mohre_tier") == "skilled")
        retrains = [
            min(float(t["retrain_months"]) for t in (j.get("transition_targets") or []) if t.get("retrain_months") is not None)
            for j in group
            if any(t.get("retrain_months") is not None for t in (j.get("transition_targets") or []))
        ]
        avg_retrain = round(sum(retrains) / len(retrains), 1) if retrains else None
        rows.append({
            "industry": ind,
            "pillar_id": meta.get("pillar_id", ind.lower()),
            "d33_pillar": meta.get("pillar_ar" if lang == "ar" else "pillar_en", ind),
            "d33_priority": meta.get("d33_priority", "enabling"),
            "dubai_anchor_entities": meta.get("dubai_anchor_entities", []),
            "occupation_count": n,
            "at_risk_count": at_risk_n,
            "mohre_skilled_count": skilled_n,
            "avg_displacement_risk": round(avg_risk, 3),
            "avg_impact_score": round(avg_imp, 3),
            "avg_min_retrain_months": avg_retrain,
        })

    rows.sort(key=lambda r: (r["avg_displacement_risk"], -r["avg_impact_score"]), reverse=True)
    return rows
