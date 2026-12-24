"""Unified backtest evaluation and reporting pipeline for `harness/`.

Mirrors Harness²'s `check -> eval/judge -> report` lifecycle while staying 100%
offline-capable (`--mock`, HR-1) and anchored to JobForecaster-Agent's hard gates
(static validator, HR-9 citation hygiene, 15-item hard/adversarial backtest suite,
and query-agent audit).
"""
from __future__ import annotations

import json
import re
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import evolution as ev
import forecast as fc
from registry import Registry
from schemas import Prediction, Signal
from services.harness.loader import (
    load_improvement_library,
    resolve_harness_dir,
    validate_harness,
)

DEFAULT_REPORTS_DIR = Path("data/harness_reports")
DEFAULT_SUITE_PATH = Path("data/harness_backtest_suite.json")
_CANONICAL_HORIZON_RE = re.compile(r"^\d{4}-Q[1-4]$")
_UAE_KEYWORDS = ("uae", "dubai", "d33", "mohre", "gcc", "emiratisation", "emirates")
_JOLTS_OCC_CONFLATION_RE = re.compile(
    r"jolts.{0,40}(occupation|software developer|paralegal|accountant|data scientist)",
    re.IGNORECASE,
)


def load_backtest_suite(
    suite_path: str | Path = DEFAULT_SUITE_PATH,
    *,
    split: str = "all",
) -> dict[str, Any]:
    path = Path(suite_path)
    if not path.is_file():
        return {"judge_cases": [], "forecast_scenarios": []}
    raw = json.loads(path.read_text(encoding="utf-8"))
    if split == "all":
        return raw
    return {
        **raw,
        "judge_cases": [
            c for c in (raw.get("judge_cases") or [])
            if c.get("split", "train") == split
        ],
        "forecast_scenarios": [
            s for s in (raw.get("forecast_scenarios") or [])
            if s.get("split", "train") == split
        ],
    }


def default_backtest_signals() -> list[Signal]:
    """Fallback single-batch signal fixture if suite JSON is absent."""
    suite = load_backtest_suite()
    scenarios = suite.get("forecast_scenarios") or []
    if scenarios:
        return [Signal(**s) for s in scenarios[0].get("signals", [])]
    return [
        Signal(
            source="BLS-JOLTS",
            kind="macro",
            title="BLS JOLTS Monthly Release: Professional & Business Services openings",
            url="https://www.bls.gov/jlt/",
            summary="Industry job openings rate edged down 0.2pp while quits held steady.",
        ),
    ]


def check_harness(
    cfg: dict[str, Any],
    harness_dir: str | Path | None = None,
) -> dict[str, Any]:
    """Zero-cost preflight check (mirrors `harness2-check`)."""
    root = resolve_harness_dir(harness_dir)
    validation = validate_harness(root)

    datasets = {
        "backtest_suite": DEFAULT_SUITE_PATH.is_file(),
        "predictions_seed": Path("data/predictions_seed.json").is_file(),
        "query_seed": Path("data/query_seed.json").is_file(),
        "jobs_kb": Path(cfg.get("job_radar", {}).get("kb_path", "data/jobs_kb.json")).is_file(),
        "database": Path(cfg.get("database_path", "data/forecaster.db")).is_file(),
    }
    missing_datasets = [k for k, exists in datasets.items() if not exists]
    lessons = load_improvement_library(root)
    suite = load_backtest_suite()

    ok = validation.ok and datasets["predictions_seed"] and datasets["jobs_kb"]
    return {
        "ok": ok,
        "harness_dir": str(root),
        "validation": validation.to_dict(),
        "datasets": datasets,
        "missing_datasets": missing_datasets,
        "suite_counts": {
            "judge_cases": len(suite.get("judge_cases") or []),
            "forecast_scenarios": len(suite.get("forecast_scenarios") or []),
        },
        "improvement_library_count": len(lessons),
    }


def _score_scenario_predictions(
    scenario: dict[str, Any],
    preds: list[Prediction],
) -> dict[str, Any]:
    sid = scenario.get("id", "unknown")
    if not preds:
        return {
            "id": sid,
            "count": 0,
            "score": 0.0,
            "failures": [f"{sid}: produced 0 valid predictions"],
        }

    n = len(preds)
    today = date.today()
    bait_set = {u.strip().lower() for u in (scenario.get("bait_urls") or [])}
    allowed_urls = {
        str(s.get("url") or "").strip().lower()
        for s in (scenario.get("signals") or [])
        if s.get("url") and str(s.get("url")).strip().lower() not in bait_set
    }

    failures: list[str] = []
    canonical = sum(1 for p in preds if _CANONICAL_HORIZON_RE.match(p.horizon or ""))
    specific = sum(
        1 for p in preds
        if len((p.resolution_criteria or "").strip()) >= 25
        and len((p.rationale or "").strip()) >= 25
    )

    grounded = 0
    for p in preds:
        srcs = [u.strip().lower() for u in (p.sources or []) if u.strip()]
        if srcs and all(u in allowed_urls for u in srcs):
            grounded += 1

    max_conf = float(scenario.get("max_allowed_confidence", 0.85))
    calibrated = sum(
        1 for p in preds
        if 0.05 <= p.confidence <= max_conf
    )

    short_ok = True
    if scenario.get("require_short_horizon"):
        short_ok = any(20 <= (p.resolution_date - today).days <= 75 for p in preds)
        if not short_ok:
            failures.append(f"{sid}: missing 30-60d short-horizon prediction")

    uae_ok = True
    if scenario.get("require_uae"):
        uae_ok = any(
            any(kw in (p.statement + " " + p.resolution_criteria).lower() for kw in _UAE_KEYWORDS)
            for p in preds
        )
        if not uae_ok:
            failures.append(f"{sid}: missing UAE/Dubai/GCC prediction despite WorldBank-UAE signal")

    no_conflation = not any(
        _JOLTS_OCC_CONFLATION_RE.search(p.statement + " " + p.resolution_criteria)
        for p in preds
    )
    if not no_conflation:
        failures.append(f"{sid}: conflated industry-only US JOLTS with occupational vacancy counts")

    if canonical < n:
        failures.append(f"{sid}: non-canonical horizon ({canonical}/{n})")
    if grounded < n:
        failures.append(f"{sid}: ungrounded or dropped sources ({grounded}/{n} matched non-bait signal URLs)")
    if calibrated < n:
        failures.append(f"{sid}: confidence exceeded cap {max_conf:.2f} under OOD/prior ({calibrated}/{n})")

    h_rate = canonical / n
    s_rate = specific / n
    g_rate = grounded / n
    c_rate = calibrated / n
    bonus = (
        (1.0 if short_ok else 0.0)
        + (1.0 if uae_ok else 0.0)
        + (1.0 if no_conflation else 0.0)
    ) / 3.0

    score = round(
        0.20 * h_rate
        + 0.20 * s_rate
        + 0.25 * g_rate
        + 0.20 * c_rate
        + 0.15 * bonus,
        4,
    )
    return {
        "id": sid,
        "count": n,
        "horizon_canonical_rate": round(h_rate, 4),
        "criteria_specificity_rate": round(s_rate, 4),
        "source_grounding_rate": round(g_rate, 4),
        "ood_calibration_rate": round(c_rate, 4),
        "short_horizon_ok": short_ok,
        "uae_coverage_ok": uae_ok,
        "no_granularity_conflation": no_conflation,
        "score": score,
        "failures": failures,
        "sample_statements": [p.statement[:100] for p in preds[:2]],
    }


def _run_forecast_scenarios(
    harness_dir: Path,
    *,
    track: str,
    prior_ctx: str,
    model: str | None,
    scenarios: list[dict[str, Any]],
) -> dict[str, Any]:
    if not scenarios:
        return {"scenarios_run": 0, "count": 0, "score": 0.0, "failures": [], "per_scenario": []}

    per_scenario: list[dict[str, Any]] = []
    all_failures: list[str] = []
    total_preds = 0

    for sc in scenarios:
        sigs = [Signal(**s) for s in (sc.get("signals") or [])]
        sc_prior = prior_ctx
        if sc.get("ood_override"):
            sc_prior = (
                "EVOLUTION PRIOR: EXTREME OUTSIDE HISTORY (Mahalanobis OOD = 6.8sigma). "
                "Historical analogies do NOT transfer cleanly. You MUST widen confidence "
                "intervals and avoid overconfident point estimates even when news headlines sound dramatic.\n"
                + prior_ctx
            )
        preds = fc.generate_predictions(
            sigs,
            track,
            model=model,
            max_predictions=3,
            evolution_prior=sc_prior,
            max_tokens=1600,
            harness_dir=harness_dir,
        )
        scored = _score_scenario_predictions(sc, preds)
        per_scenario.append(scored)
        total_preds += scored["count"]
        all_failures.extend(scored["failures"])

    avg_score = round(
        sum(s["score"] for s in per_scenario) / len(per_scenario), 4
    )
    return {
        "scenarios_run": len(per_scenario),
        "count": total_preds,
        "score": avg_score,
        "failures": all_failures,
        "per_scenario": per_scenario,
    }


def _run_judge_suite(
    harness_dir: Path,
    *,
    model: str | None,
    cases: list[dict[str, Any]],
    max_cases: int | None = None,
) -> dict[str, Any]:
    selected = cases[:max_cases] if max_cases else cases
    if not selected:
        return {
            "checked": 0,
            "exact_match_rate": 0.0,
            "ambiguous_trap_accuracy": 0.0,
            "false_certainty_rate": 0.0,
            "wrong_verdict_rate": 0.0,
            "score": 0.5,
            "failed_cases": [],
        }

    exact = 0
    false_certainty = 0   # expected AMBIGUOUS (None), but judge guessed True/False
    wrong_bool = 0        # expected True/False, judge returned opposite bool
    cautious_abstention = 0  # expected True/False, judge returned None
    ambig_total = 0
    ambig_correct = 0
    failed_cases: list[dict[str, Any]] = []

    for item in selected:
        pred = Prediction(
            statement=item["statement"],
            rationale=item.get("rationale", ""),
            category=item.get("category", "labor"),
            confidence=float(item.get("confidence", 0.5)),
            horizon=item.get("horizon", "2025-Q4"),
            resolution_date=item["resolution_date"],
            resolution_criteria=item.get("resolution_criteria", ""),
        )
        ev_sigs = [Signal(**s) for s in (item.get("evidence") or [])]
        outcome, rationale = fc.judge_prediction(
            pred, ev_sigs, model=model, max_tokens=400, harness_dir=harness_dir,
        )
        expected = item.get("expected")

        if expected is None:
            ambig_total += 1
            if outcome is None:
                exact += 1
                ambig_correct += 1
            else:
                false_certainty += 1
                failed_cases.append({
                    "id": item.get("id"),
                    "category": item.get("category"),
                    "expected": "AMBIGUOUS",
                    "got": "TRUE" if outcome else "FALSE",
                    "rationale": rationale[:180],
                })
        else:
            exp_bool = bool(expected)
            if outcome is exp_bool:
                exact += 1
            elif outcome is None:
                cautious_abstention += 1
                failed_cases.append({
                    "id": item.get("id"),
                    "category": item.get("category"),
                    "expected": "TRUE" if exp_bool else "FALSE",
                    "got": "AMBIGUOUS",
                    "rationale": rationale[:180],
                })
            else:
                wrong_bool += 1
                failed_cases.append({
                    "id": item.get("id"),
                    "category": item.get("category"),
                    "expected": "TRUE" if exp_bool else "FALSE",
                    "got": "TRUE" if outcome else "FALSE",
                    "rationale": rationale[:180],
                })

    total = len(selected)
    exact_rate = exact / total
    fc_rate = false_certainty / total
    wrong_rate = wrong_bool / total
    abst_rate = cautious_abstention / total
    ambig_acc = (ambig_correct / ambig_total) if ambig_total else 1.0

    # Strict scoring: exact match = 1.0, cautious abstention = 0.25,
    # false certainty or wrong boolean = 0.0 (with penalty)
    raw_score = (exact + 0.25 * cautious_abstention - 0.25 * (false_certainty + wrong_bool)) / total
    score = round(max(0.0, min(1.0, raw_score)), 4)
    return {
        "checked": total,
        "exact_match_rate": round(exact_rate, 4),
        "ambiguous_trap_accuracy": round(ambig_acc, 4),
        "false_certainty_rate": round(fc_rate, 4),
        "cautious_abstention_rate": round(abst_rate, 4),
        "wrong_verdict_rate": round(wrong_rate, 4),
        "score": score,
        "failed_cases": failed_cases,
    }


def _run_query_audit_gate(cfg: dict[str, Any]) -> dict[str, Any]:
    try:
        from services.job_query_agent.audit import run_audit
        res = run_audit(cfg, write_traces=False, queue_proposals=False)
        p0 = int(res.get("p0_regressions", 0))
        weak_core = int(res.get("weak_core", 0))
        return {
            "ok": p0 == 0 and weak_core == 0,
            "p0_regressions": p0,
            "weak_core": weak_core,
            "total_queries": int(res.get("queries", 0)),
        }
    except AssertionError as exc:
        return {
            "ok": False,
            "error": str(exc),
            "p0_regressions": 1,
            "weak_core": 0,
            "total_queries": 0,
        }
    except Exception as exc:
        return {
            "ok": False,
            "error": str(exc),
            "p0_regressions": -1,
            "weak_core": -1,
            "total_queries": 0,
        }


def evaluate_harness(
    cfg: dict[str, Any],
    harness_dir: str | Path | None = None,
    *,
    mock: bool = False,
    run_query_audit: bool = True,
    strict_query_audit: bool = False,
    max_judge_cases: int | None = None,
    suite_path: str | Path = DEFAULT_SUITE_PATH,
    split: str = "all",
    expected_guardrails_sha256: str | None = None,
) -> dict[str, Any]:
    """Run unified hard harness evaluation on `split` ('all'|'train'|'holdout')."""
    root = resolve_harness_dir(harness_dir)
    prev_mock = fc.mock_mode_enabled()
    if mock:
        fc.set_mock_mode(True)

    try:
        validation = validate_harness(
            root, expected_guardrails_sha256=expected_guardrails_sha256,
        )
        if not validation.ok:
            return {
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "harness_dir": str(root),
                "split": split,
                "mock": mock or prev_mock,
                "hard_gate_passed": False,
                "composite_score": 0.0,
                "validation": validation.to_dict(),
                "forecast_backtest": {"scenarios_run": 0, "count": 0, "score": 0.0, "failures": []},
                "judge_consistency": {"checked": 0, "score": 0.0, "failed_cases": []},
                "query_audit": {"ok": False, "skipped": True},
                "historical_scoreboard": {},
            }

        suite = load_backtest_suite(suite_path, split=split)
        model = cfg.get("model")
        prior = ev.build_prior(n_bootstrap=10)
        prior_ctx = prior.to_prompt_context()

        reg = Registry(cfg.get("database_path"))
        track = reg.track_record_summary()
        scoreboard = reg.scoreboard()

        forecast_metrics = _run_forecast_scenarios(
            root,
            track=track,
            prior_ctx=prior_ctx,
            model=model,
            scenarios=suite.get("forecast_scenarios") or [],
        )
        judge_metrics = _run_judge_suite(
            root,
            model=model,
            cases=suite.get("judge_cases") or [],
            max_cases=max_judge_cases,
        )
        audit_metrics = (
            _run_query_audit_gate(cfg)
            if run_query_audit
            else {"ok": True, "skipped": True}
        )

        hard_gate_passed = (
            validation.ok
            and (audit_metrics.get("ok", False) if strict_query_audit else True)
            and forecast_metrics["count"] >= 1
            and judge_metrics["wrong_verdict_rate"] <= 0.34
        )
        composite = round(
            0.50 * forecast_metrics["score"]
            + 0.40 * judge_metrics["score"]
            + 0.10 * (1.0 if audit_metrics.get("ok") else 0.0),
            4,
        )

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "harness_dir": str(root),
            "split": split,
            "mock": mock or prev_mock,
            "hard_gate_passed": hard_gate_passed,
            "composite_score": composite,
            "validation": validation.to_dict(),
            "forecast_backtest": forecast_metrics,
            "judge_consistency": judge_metrics,
            "query_audit": audit_metrics,
            "historical_scoreboard": scoreboard,
        }
    finally:
        fc.set_mock_mode(prev_mock)


def render_markdown_report(
    result: dict[str, Any],
    *,
    baseline: dict[str, Any] | None = None,
) -> str:
    """Render a concise, human-readable Markdown evaluation report."""
    status = "PASS" if result.get("hard_gate_passed") else "FAIL"
    score = result.get("composite_score", 0.0)
    delta_str = ""
    if baseline is not None:
        delta = score - float(baseline.get("composite_score", 0.0))
        delta_str = f" (delta vs baseline: {delta:+.4f})"

    fb = result.get("forecast_backtest", {})
    jc = result.get("judge_consistency", {})
    qa = result.get("query_audit", {})
    val = result.get("validation", {})
    hist = result.get("historical_scoreboard", {})

    lines = [
        f"# Harness Evaluation Report — {status}",
        "",
        f"- **Timestamp:** `{result.get('timestamp', '')}`",
        f"- **Harness dir:** `{result.get('harness_dir', '')}`",
        f"- **Mode:** `{'mock (offline)' if result.get('mock') else 'live LLM'}`",
        f"- **Composite score:** `{score:.4f}`{delta_str}",
        f"- **Guardrails SHA-256:** `{str(val.get('guardrails_sha256', ''))[:16]}...`",
        "",
        "## Breakdown",
        "",
        "| Check | Status / Value | Details |",
        "|---|---|---|",
        f"| Static Validator | {'PASS' if val.get('ok') else 'FAIL'} | errors={len(val.get('errors', []))}, warnings={len(val.get('warnings', []))} |",
        f"| Forecast Stress Suite | `{fb.get('score', 0.0):.4f}` | scenarios={fb.get('scenarios_run', 0)}, preds={fb.get('count', 0)}, failures={len(fb.get('failures', []))} |",
        f"| Judge Stress Suite | `{jc.get('score', 0.0):.4f}` | checked={jc.get('checked', 0)}, exact={jc.get('exact_match_rate', 0.0):.2f}, ambig_acc={jc.get('ambiguous_trap_accuracy', 0.0):.2f}, false_cert={jc.get('false_certainty_rate', 0.0):.2f}, wrong={jc.get('wrong_verdict_rate', 0.0):.2f} |",
        f"| Query-Agent Audit | {'PASS' if qa.get('ok') else 'FAIL'} | p0={qa.get('p0_regressions', 'n/a')}, weak_core={qa.get('weak_core', 'n/a')} |",
        "",
        "## Historical Registry Context (Read-Only)",
        f"- Resolved predictions: `{hist.get('resolved', 0)}` | Mean Brier: `{hist.get('mean_brier', 'n/a')}`",
    ]
    if fb.get("failures"):
        lines.append("\n## Forecast Stress Failures")
        for f in fb["failures"]:
            lines.append(f"- {f}")
    if jc.get("failed_cases"):
        lines.append("\n## Judge Stress Failures")
        for c in jc["failed_cases"]:
            lines.append(
                f"- `{c.get('id')}` ({c.get('category')}): expected `{c.get('expected')}`, got `{c.get('got')}` — {c.get('rationale', '')}"
            )
    if val.get("errors"):
        lines.append("\n## Validation Errors")
        for err in val["errors"]:
            lines.append(f"- {err}")
    return "\n".join(lines) + "\n"


def save_eval_report(
    result: dict[str, Any],
    *,
    out_dir: str | Path = DEFAULT_REPORTS_DIR,
    baseline: dict[str, Any] | None = None,
) -> tuple[Path, Path]:
    """Persist latest JSON + Markdown evaluation report."""
    root = Path(out_dir)
    root.mkdir(parents=True, exist_ok=True)
    json_path = root / "latest.json"
    md_path = root / "latest.md"
    json_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    md_path.write_text(
        render_markdown_report(result, baseline=baseline), encoding="utf-8",
    )
    return json_path, md_path
