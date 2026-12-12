"""Offline tests for ILO ISCO-08 / UAE MOHRE crosswalk & UAE macro / D33 layer."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import evolution as ev
import ingest as ing
import job_radar
from api_server import app
from paths import PROJECT_ROOT
from services.isco_crosswalk import (
    enrich_jobs_with_isco08,
    load_soc_to_isco08,
    lookup_isco08,
    summarize_by_mohre_level,
)
from services.mcp_handlers import handle_get_uae_societal_overview
from services.uae_macro import load_d33_sectors, load_uae_macro, summarize_by_d33_sector


def test_all_65_anchored_soc_codes_map_to_isco08_and_mohre():
    kb = json.loads((PROJECT_ROOT / "data" / "jobs_kb.json").read_text(encoding="utf-8"))
    crosswalk = load_soc_to_isco08()
    anchored = [j for j in kb if j.get("soc_code")]
    unanchored = [j for j in kb if not j.get("soc_code")]
    assert len(anchored) == 65
    assert len(unanchored) == 27

    for j in anchored:
        res = lookup_isco08(j["soc_code"], crosswalk=crosswalk)
        assert res["isco08_status"] == "mapped"
        assert res["isco08_code"] and len(res["isco08_code"]) == 4 and res["isco08_code"].isdigit()
        assert 1 <= int(res["mohre_skill_level"]) <= 9
        assert res["mohre_tier"] in ("skilled", "trades_and_operators", "elementary")

    assert lookup_isco08("13-2041", crosswalk=crosswalk)["mohre_tier"] == "skilled"
    assert lookup_isco08("47-2111", crosswalk=crosswalk)["mohre_tier"] == "trades_and_operators"
    assert lookup_isco08("37-2011", crosswalk=crosswalk)["mohre_tier"] == "elementary"

    for j in unanchored:
        res = lookup_isco08(j.get("soc_code"), crosswalk=crosswalk)
        assert res["isco08_status"] == "unmapped_emerging"
        assert res["mohre_tier"] == "unmapped_emerging"
        assert res["isco08_code"] is None


def test_summarize_by_mohre_and_d33_covers_all_industries():
    kb = job_radar.load_knowledge_base(str(PROJECT_ROOT / "data" / "jobs_kb.json"))
    scored = job_radar.compute_impact_scores(kb, ev.CURRENT_AI_SCENARIO)
    mohre_rows = summarize_by_mohre_level(scored, lang="en")
    assert sum(r["occupation_count"] for r in mohre_rows) == len(kb)
    assert any(r["mohre_tier"] == "unmapped_emerging" for r in mohre_rows)

    d33_map = load_d33_sectors()
    assert len(d33_map) == 13
    d33_rows = summarize_by_d33_sector(scored, lang="en")
    assert len(d33_rows) == 13
    assert sum(r["occupation_count"] for r in d33_rows) == len(kb)


def test_load_uae_macro_offline_seed():
    macro = load_uae_macro(refresh=False)
    assert macro["region"] == "UAE"
    assert macro["country_code"] == "ARE"
    assert macro["granularity"] == "national_annual"
    assert "NY.GDP.MKTP.KD.ZG" in macro["indicators"]
    assert "SL.UEM.TOTL.ZS" in macro["indicators"]


def test_world_bank_uae_source_fails_open(monkeypatch):
    import services.uae_macro as um

    monkeypatch.setattr(um, "fetch_world_bank_uae_macro", lambda **kw: (_ for _ in ()).throw(RuntimeError("offline")))
    src = ing.WorldBankUAESource()
    assert src.gather() == []
    assert any(isinstance(s, ing.WorldBankUAESource) for s in ing.default_sources())


def test_api_and_mcp_uae_societal_overview():
    mc = handle_get_uae_societal_overview(lang="en")
    assert mc["region"] == "Dubai / UAE"
    assert mc["benchmark_region"] == "US_BLS_ONET"
    assert len(mc["d33_summary"]) == 13

    client = TestClient(app)
    r = client.get("/v1/societal/uae", params={"lang": "ar"})
    assert r.status_code == 200
    data = r.json()
    assert data["region"] == "Dubai / UAE"
    assert "mohre_summary" in data
