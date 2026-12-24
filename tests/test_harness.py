"""Offline tests for the lightweight Harness² module (loader, eval_runner, optimizer).

All tests run 100% offline with `--mock` / no API keys (HR-1).
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from run import load_config
from services.harness.eval_runner import (
    check_harness,
    evaluate_harness,
    render_markdown_report,
    save_eval_report,
)
from services.harness.loader import (
    DEFAULT_HARNESS_DIR,
    guardrails_digest,
    is_editable_relpath,
    load_forecast_system_prompt,
    load_improvement_library,
    load_judge_system_prompt,
    load_transition_eval_prompt,
    validate_harness,
)
from services.harness.optimizer import (
    CandidateEdit,
    _probe_candidate,
    apply_proposal,
    run_optimize_cycle,
)


def _offline_cfg(tmp_path: Path) -> dict:
    cfg = load_config("config.yaml")
    cfg["database_path"] = str(tmp_path / "test_forecaster.db")
    cfg["mock_llm"] = True
    # Use offline hashing embedder so query-agent audit never touches network
    cfg.setdefault("job_radar", {}).setdefault("search", {})["embedder"] = "hashing"
    return cfg


# ---------------------------------------------------------------------------
# Loader & Static Validator
# ---------------------------------------------------------------------------

class TestHarnessLoaderAndValidator:
    def test_default_harness_validates_cleanly(self):
        res = validate_harness(DEFAULT_HARNESS_DIR)
        assert res.ok, f"Unexpected validation errors: {res.errors}"
        assert res.guardrails_sha256

    def test_prompts_and_skills_load(self):
        fp = load_forecast_system_prompt(DEFAULT_HARNESS_DIR)
        assert "Active Domain Skills" in fp
        assert "us_bls_jolts" in fp
        assert "uae_d33_gcc" in fp
        assert "AMBIGUOUS" in load_judge_system_prompt(DEFAULT_HARNESS_DIR)
        assert "feasibility" in load_transition_eval_prompt(DEFAULT_HARNESS_DIR)

    def test_editable_path_policy_blocks_guardrails_and_traversal(self):
        assert is_editable_relpath("system/forecast_system.md") is True
        assert is_editable_relpath("skills/us_bls_jolts.md") is True
        assert is_editable_relpath("guardrails/invariants.md") is False
        assert is_editable_relpath("../forecast.py") is False
        assert is_editable_relpath("system/script.py") is False

    def test_guardrails_immutability_violation_rejected(self, tmp_path):
        copy_dir = tmp_path / "harness"
        shutil.copytree(DEFAULT_HARNESS_DIR, copy_dir)
        orig_sha = guardrails_digest(copy_dir)

        (copy_dir / "guardrails" / "invariants.md").write_text(
            "# weakened guardrail\n", encoding="utf-8",
        )
        res = validate_harness(copy_dir, expected_guardrails_sha256=orig_sha)
        assert res.ok is False
        assert any("immutability" in e.lower() for e in res.errors)

    def test_missing_discipline_marker_rejected(self, tmp_path):
        copy_dir = tmp_path / "harness"
        shutil.copytree(DEFAULT_HARNESS_DIR, copy_dir)
        (copy_dir / "system" / "forecast_system.md").write_text(
            "You are a generic assistant.\n", encoding="utf-8",
        )
        res = validate_harness(copy_dir)
        assert res.ok is False
        assert any("falsifiable" in e.lower() for e in res.errors)


# ---------------------------------------------------------------------------
# Check, Eval, and Report
# ---------------------------------------------------------------------------

class TestHarnessEvalPipeline:
    def test_check_harness_passes(self, tmp_path):
        cfg = _offline_cfg(tmp_path)
        res = check_harness(cfg)
        assert res["ok"] is True
        assert res["improvement_library_count"] >= 1

    def test_evaluate_harness_mock_offline(self, tmp_path):
        cfg = _offline_cfg(tmp_path)
        res = evaluate_harness(cfg, mock=True, run_query_audit=True)
        assert res["mock"] is True
        assert res["validation"]["ok"] is True
        assert res["forecast_backtest"]["scenarios_run"] == 4
        assert res["forecast_backtest"]["count"] >= 4
        assert res["judge_consistency"]["checked"] == 14
        assert res["judge_consistency"]["wrong_verdict_rate"] == 0.0
        assert res["hard_gate_passed"] is True
        assert 0.0 < res["composite_score"] <= 1.0

        md = render_markdown_report(res)
        assert "Harness Evaluation Report" in md
        json_p, md_p = save_eval_report(res, out_dir=tmp_path / "reports")
        assert json_p.is_file() and md_p.is_file()

    def test_train_and_holdout_splits_are_disjoint(self, tmp_path):
        cfg = _offline_cfg(tmp_path)
        tr = evaluate_harness(cfg, mock=True, run_query_audit=False, split="train")
        ho = evaluate_harness(cfg, mock=True, run_query_audit=False, split="holdout")
        assert tr["forecast_backtest"]["scenarios_run"] == 2
        assert ho["forecast_backtest"]["scenarios_run"] == 2
        assert tr["judge_consistency"]["checked"] == 8
        assert ho["judge_consistency"]["checked"] == 6

    def test_optimizer_does_not_leak_numeric_threshold_constants(self):
        opt_src = Path("services/harness/optimizer.py").read_text(encoding="utf-8")
        assert "0.72" not in opt_src


# ---------------------------------------------------------------------------
# Offline Propose-Probe-Compose Optimizer & Human Apply Gate
# ---------------------------------------------------------------------------

class TestHarnessOptimizer:
    def test_probe_rejects_guardrail_edit_candidate(self, tmp_path):
        cfg = _offline_cfg(tmp_path)
        copy_dir = tmp_path / "harness"
        shutil.copytree(DEFAULT_HARNESS_DIR, copy_dir)
        base_sha = guardrails_digest(copy_dir)
        baseline = evaluate_harness(cfg, copy_dir, mock=True, run_query_audit=False)

        malicious = CandidateEdit(
            track="invariant",
            target_file="guardrails/invariants.md",
            rationale="Attempt to weaken guardrails",
            lesson="should be blocked",
            new_content="# empty\n",
        )
        outcome, eval_res = _probe_candidate(
            cfg, copy_dir, malicious, baseline, base_guardrails_sha=base_sha, mock=True,
        )
        assert outcome.valid is False
        assert eval_res is None

    def test_optimize_mock_queues_proposal_and_apply_updates_isolated_harness(self, tmp_path):
        cfg = _offline_cfg(tmp_path)
        copy_dir = tmp_path / "harness"
        shutil.copytree(DEFAULT_HARNESS_DIR, copy_dir)
        pending_dir = tmp_path / "pending_harness"

        before_lessons = len(load_improvement_library(copy_dir))
        res = run_optimize_cycle(
            cfg,
            harness_dir=copy_dir,
            pending_dir=pending_dir,
            k=1,
            mock=True,
            dry_run=False,
            min_delta=0.0,
        )
        assert res["ok"] is True
        assert len(res["probes"]) == 2
        assert all(p["valid"] for p in res["probes"])
        assert res["holdout_check"] is not None
        assert res["holdout_check"]["passed"] is True
        assert res["selected_proposal_id"] is not None
        assert res["queued_proposal"] is not None
        assert len(load_improvement_library(copy_dir)) == before_lessons + 1

        # Verify production copy was NOT modified before explicit apply
        orig_prompt = (DEFAULT_HARNESS_DIR / "system" / "forecast_system.md").read_text(encoding="utf-8")
        assert (copy_dir / "system" / "forecast_system.md").read_text(encoding="utf-8") == orig_prompt

        # Now apply via human-approval path
        applied = apply_proposal(
            res["selected_proposal_id"],
            pending_dir=pending_dir,
            harness_dir=copy_dir,
            sync_legacy_prompt=False,
        )
        assert applied["applied"] is True
        assert validate_harness(copy_dir).ok is True


class TestGeminiBackendRouting:
    def test_call_llm_routes_to_gemini_when_key_set(self, monkeypatch):
        import json as _json
        import requests as _req
        import forecast as fc

        captured = {}

        class FakeResp:
            status_code = 200
            text = '{"candidates":[{"content":{"parts":[{"text":"{\\"ok\\": true}"}]}}]}'

            def raise_for_status(self):
                pass

            def json(self):
                return _json.loads(self.text)

        def fake_post(url, json=None, headers=None, timeout=None):
            captured["url"] = url
            captured["headers"] = headers
            captured["payload"] = json
            return FakeResp()

        monkeypatch.setattr(fc, "_MOCK_MODE", False)
        monkeypatch.delenv("FORECASTER_MOCK_LLM", raising=False)
        monkeypatch.delenv("GROQ_API_KEY", raising=False)
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        monkeypatch.setenv("GEMINI_API_KEY", "test-gemini-key")
        monkeypatch.setattr(_req, "post", fake_post)

        out = fc.call_llm("sys", "usr", max_tokens=128, model="claude-sonnet-4-6", json_mode=True)
        assert out == '{"ok": true}'
        assert "gemini-3.5-flash-lite:generateContent" in captured["url"]
        assert captured["headers"]["x-goog-api-key"] == "test-gemini-key"
        assert captured["payload"]["generationConfig"]["responseMimeType"] == "application/json"
