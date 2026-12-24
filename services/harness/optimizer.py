"""Offline Propose-Probe-Compose harness optimizer (Harness²-inspired).

Key safety & cost invariants:
- Only edits `harness/system/*.md` and `harness/skills/*.md` (`is_editable_relpath`).
- `harness/guardrails/` is strictly immutable (SHA-256 verified before and after).
- Bounded budget (`k=1` by default, max 2 tracks) to protect API / Groq TPM quotas.
- Never overwrites production `harness/` directly (HR-5): winning candidates land
  in `pending/harness_proposals/<proposal_id>/` with a unified diff for human
  approval via `python run.py harness apply <proposal_id>`.
- Full `--mock` deterministic mode (HR-1) for offline testing & CI.
"""
from __future__ import annotations

import difflib
import json
import shutil
import tempfile
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import forecast as fc
from registry import Registry
from services.harness.eval_runner import evaluate_harness
from services.harness.loader import (
    DEFAULT_HARNESS_DIR,
    LEGACY_FORECAST_PROMPT,
    append_improvement_lesson,
    guardrails_digest,
    is_editable_relpath,
    load_improvement_library,
    resolve_harness_dir,
    validate_harness,
)

DEFAULT_PENDING_DIR = Path("pending/harness_proposals")


@dataclass
class CandidateEdit:
    track: str              # "invariant" | "domain"
    target_file: str        # relative to harness/, e.g. "system/forecast_system.md"
    rationale: str
    lesson: str
    new_content: str


@dataclass
class ProbeOutcome:
    track: str
    target_file: str
    rationale: str
    lesson: str
    valid: bool
    validation_errors: list[str]
    composite_score: float
    delta_score: float
    hard_gate_passed: bool
    diff: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _unified_diff(old_text: str, new_text: str, relpath: str) -> str:
    return "".join(
        difflib.unified_diff(
            old_text.splitlines(keepends=True),
            new_text.splitlines(keepends=True),
            fromfile=f"a/harness/{relpath}",
            tofile=f"b/harness/{relpath}",
        )
    )


def _propose_mock(
    track: str,
    harness_dir: Path,
    baseline: dict[str, Any],
) -> CandidateEdit:
    """Deterministic offline candidate generator for `--mock` verification."""
    if track == "invariant":
        target = "system/forecast_system.md"
        old = (harness_dir / target).read_text(encoding="utf-8")
        marker = "- **Citation discipline check:**"
        addition = (
            "\n- **Citation discipline check:** Every `sources` URL must come directly "
            "from the ingested evidence batch; drop any placeholder or unverified link.\n"
        )
        new_content = old if marker in old else old.rstrip() + "\n" + addition
        return CandidateEdit(
            track=track,
            target_file=target,
            rationale="Tighten citation grounding rule to prevent HR-9 source drops.",
            lesson="Explicitly remind the forecaster to copy verified URLs only from ingested signals.",
            new_content=new_content,
        )

    target = "skills/us_bls_jolts.md"
    old = (harness_dir / target).read_text(encoding="utf-8")
    marker = "- **Short-horizon anchor:**"
    addition = (
        "\n- **Short-horizon anchor:** Pair at least one 30–60 day prediction with "
        "the next scheduled BLS JOLTS monthly release date.\n"
    )
    new_content = old if marker in old else old.rstrip() + "\n" + addition
    return CandidateEdit(
        track=track,
        target_file=target,
        rationale="Add explicit short-horizon JOLTS release anchoring for faster Brier feedback.",
        lesson="Anchoring 30-60d labor forecasts to scheduled JOLTS releases accelerates calibration.",
        new_content=new_content,
    )


def _propose_live(
    track: str,
    harness_dir: Path,
    baseline: dict[str, Any],
    track_record: str,
    lessons: list[dict[str, Any]],
    *,
    model: str | None,
) -> CandidateEdit | None:
    """Call LLM editor to propose one targeted, minimal harness edit."""
    fb_score = float(baseline.get("forecast_backtest", {}).get("score", 1.0))
    jc_score = float(baseline.get("judge_consistency", {}).get("score", 1.0))

    if track == "invariant":
        # Target whichever core system prompt has the larger headroom
        if jc_score < fb_score:
            target = "system/judge_system.md"
            focus = (
                "strict forecasting judge discipline: answer AMBIGUOUS whenever evidence "
                "lacks the exact source/metric/horizon named in resolution_criteria; never "
                "conflate segment/postings data with aggregate headcount; resist false certainty."
            )
        else:
            target = "system/forecast_system.md"
            focus = (
                "general forecasting discipline: falsifiability, honest confidence widening "
                "when the evolution prior signals OUTSIDE HISTORY, strict URL grounding "
                "(only cite real URLs from ingested signals; never use placeholders or "
                "future arXiv IDs), short-horizon calibration inclusion, and avoiding "
                "ROOT_CAUSE failure modes."
            )
    else:
        target = "skills/us_bls_jolts.md"
        focus = (
            "domain-specific labor economics grounding: BLS/JOLTS granularity, "
            "SOC segmentation, and verifiable public series."
        )

    target_path = harness_dir / target
    if not target_path.is_file():
        return None
    current_content = target_path.read_text(encoding="utf-8")
    lessons_text = "\n".join(
        f"- [{item.get('category', 'note')}] {item.get('lesson', '')}"
        for item in lessons[-6:]
    ) or "(none yet)"

    system = (
        "You are a disciplined harness editor (Harness² style). Propose ONE minimal, "
        "surgical improvement to the given markdown file. Never weaken falsifiability, "
        "confidence calibration, or citation rules. Return ONLY valid JSON."
    )
    user = f"""Editor track: {track}
Focus: {focus}
Target file: {target}

## Baseline Evaluation Scorecard
{json.dumps({
    "composite_score": baseline.get("composite_score"),
    "forecast_backtest": baseline.get("forecast_backtest"),
    "judge_consistency": baseline.get("judge_consistency"),
}, indent=2)}

## Recent Track Record Context
{track_record[:1200]}

## Prior Improvement Library Lessons
{lessons_text}

## Current File Content ({target})
{current_content}

Return ONLY JSON:
{{
  "rationale": "1-2 sentences explaining the targeted improvement",
  "lesson": "1-sentence reusable lesson for the improvement library",
  "new_content": "full updated markdown content of {target}"
}}"""

    raw = fc.call_llm(system, user, max_tokens=2200, model=model, json_mode=True)
    data = fc._parse_json(raw)
    new_content = str(data.get("new_content") or "").strip()
    if not new_content:
        return None
    return CandidateEdit(
        track=track,
        target_file=target,
        rationale=str(data.get("rationale") or "").strip() or f"{track} edit",
        lesson=str(data.get("lesson") or "").strip() or f"{track} harness refinement",
        new_content=new_content + "\n",
    )


def _probe_candidate(
    cfg: dict[str, Any],
    base_dir: Path,
    candidate: CandidateEdit,
    baseline: dict[str, Any],
    *,
    base_guardrails_sha: str,
    mock: bool,
    split: str = "train",
) -> tuple[ProbeOutcome, dict[str, Any] | None]:
    """Copy harness to an isolated temp dir, apply edit, validate, and evaluate."""
    if not is_editable_relpath(candidate.target_file):
        return (
            ProbeOutcome(
                track=candidate.track,
                target_file=candidate.target_file,
                rationale=candidate.rationale,
                lesson=candidate.lesson,
                valid=False,
                validation_errors=[
                    f"Target path is not editable (guardrails are read-only): {candidate.target_file}"
                ],
                composite_score=0.0,
                delta_score=-float(baseline.get("composite_score", 0.0)),
                hard_gate_passed=False,
                diff="",
            ),
            None,
        )

    old_path = base_dir / candidate.target_file
    old_text = old_path.read_text(encoding="utf-8") if old_path.is_file() else ""
    diff_text = _unified_diff(old_text, candidate.new_content, candidate.target_file)

    with tempfile.TemporaryDirectory(prefix="harness_probe_") as tmp:
        tmp_harness = Path(tmp) / "harness"
        shutil.copytree(base_dir, tmp_harness)
        dest = tmp_harness / candidate.target_file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(candidate.new_content, encoding="utf-8")

        val = validate_harness(
            tmp_harness, expected_guardrails_sha256=base_guardrails_sha,
        )
        if not val.ok:
            return (
                ProbeOutcome(
                    track=candidate.track,
                    target_file=candidate.target_file,
                    rationale=candidate.rationale,
                    lesson=candidate.lesson,
                    valid=False,
                    validation_errors=val.errors,
                    composite_score=0.0,
                    delta_score=-float(baseline.get("composite_score", 0.0)),
                    hard_gate_passed=False,
                    diff=diff_text,
                ),
                None,
            )

        res = evaluate_harness(
            cfg,
            tmp_harness,
            mock=mock,
            run_query_audit=False,  # unchanged by prompt edits; verified on baseline
            split=split,
            expected_guardrails_sha256=base_guardrails_sha,
        )
        base_score = float(baseline.get("composite_score", 0.0))
        cand_score = float(res.get("composite_score", 0.0))
        delta = round(cand_score - base_score, 4)
        return (
            ProbeOutcome(
                track=candidate.track,
                target_file=candidate.target_file,
                rationale=candidate.rationale,
                lesson=candidate.lesson,
                valid=True,
                validation_errors=[],
                composite_score=cand_score,
                delta_score=delta,
                hard_gate_passed=bool(res.get("hard_gate_passed")),
                diff=diff_text,
            ),
            res,
        )


def _queue_proposal(
    proposal_id: str,
    candidate: CandidateEdit,
    outcome: ProbeOutcome,
    baseline: dict[str, Any],
    candidate_eval: dict[str, Any],
    pending_dir: Path,
) -> Path:
    """Persist winning proposal to `pending/harness_proposals/<id>/` (HR-5)."""
    pdir = pending_dir / proposal_id
    pdir.mkdir(parents=True, exist_ok=True)

    meta = {
        "proposal_id": proposal_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "pending",
        "track": candidate.track,
        "target_file": candidate.target_file,
        "rationale": candidate.rationale,
        "lesson": candidate.lesson,
        "baseline_score": baseline.get("composite_score"),
        "candidate_score": outcome.composite_score,
        "delta_score": outcome.delta_score,
        "hard_gate_passed": outcome.hard_gate_passed,
        "candidate_eval": candidate_eval,
    }
    (pdir / "proposal.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    (pdir / "patch.diff").write_text(outcome.diff, encoding="utf-8")

    staged = pdir / "proposed" / candidate.target_file
    staged.parent.mkdir(parents=True, exist_ok=True)
    staged.write_text(candidate.new_content, encoding="utf-8")
    return pdir


def run_optimize_cycle(
    cfg: dict[str, Any],
    *,
    harness_dir: str | Path | None = None,
    pending_dir: str | Path = DEFAULT_PENDING_DIR,
    k: int = 1,
    mock: bool = False,
    dry_run: bool = False,
    min_delta: float = 0.0,
) -> dict[str, Any]:
    """Run offline Propose-Probe-Compose optimization over `harness/`.

    Returns a transparent summary dict including baseline, all probed candidates,
    and whether a proposal was queued for human review.
    """
    root = resolve_harness_dir(harness_dir)
    base_sha = guardrails_digest(root)
    # Match probe conditions (`run_query_audit=False`, `split='train'`) so baseline
    # vs candidate delta_score is strictly apples-to-apples and never leaks holdout.
    baseline = evaluate_harness(
        cfg, root, mock=mock, run_query_audit=False, split="train",
        expected_guardrails_sha256=base_sha,
    )
    if not baseline.get("validation", {}).get("ok"):
        return {
            "ok": False,
            "reason": "baseline_validation_failed",
            "baseline": baseline,
            "probes": [],
            "queued_proposal": None,
        }

    reg = Registry(cfg.get("database_path"))
    track_record = reg.track_record_summary()
    lessons = load_improvement_library(root)
    model = cfg.get("model")

    tracks = ("invariant", "domain") if k >= 1 else ()
    candidates: list[CandidateEdit] = []
    for track in tracks[: max(1, min(k * 2, 2))]:
        if mock or fc.mock_mode_enabled():
            candidates.append(_propose_mock(track, root, baseline))
        else:
            cand = _propose_live(
                track, root, baseline, track_record, lessons, model=model,
            )
            if cand is not None:
                candidates.append(cand)

    probes: list[dict[str, Any]] = []
    best_pair: tuple[CandidateEdit, ProbeOutcome, dict[str, Any]] | None = None

    for cand in candidates:
        outcome, eval_res = _probe_candidate(
            cfg, root, cand, baseline, base_guardrails_sha=base_sha, mock=mock, split="train",
        )
        probes.append(outcome.to_dict())
        if not outcome.valid or not outcome.hard_gate_passed or eval_res is None:
            continue
        if not outcome.diff.strip():
            continue
        if outcome.delta_score < min_delta:
            continue
        if best_pair is None or outcome.composite_score > best_pair[1].composite_score:
            best_pair = (cand, outcome, eval_res)

    queued_path: str | None = None
    proposal_id: str | None = None
    holdout_check: dict[str, Any] | None = None
    if best_pair is not None:
        cand, outcome, eval_res = best_pair
        # Blind holdout generalization gate (prevents overfitting to train split)
        holdout_base = evaluate_harness(
            cfg, root, mock=mock, run_query_audit=False, split="holdout",
            expected_guardrails_sha256=base_sha,
        )
        holdout_probe, _ = _probe_candidate(
            cfg, root, cand, holdout_base, base_guardrails_sha=base_sha,
            mock=mock, split="holdout",
        )
        holdout_passed = holdout_probe.valid and holdout_probe.hard_gate_passed and holdout_probe.delta_score >= -0.02
        holdout_check = {
            "baseline_score": holdout_base.get("composite_score"),
            "candidate_score": holdout_probe.composite_score,
            "delta_score": holdout_probe.delta_score,
            "passed": holdout_passed,
        }
        if holdout_passed:
            ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            proposal_id = f"harness_{ts}_{cand.track}"
            if not dry_run:
                pdir = _queue_proposal(
                    proposal_id, cand, outcome, baseline, eval_res, Path(pending_dir),
                )
                queued_path = str(pdir)
                append_improvement_lesson(
                    {
                        "id": proposal_id,
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                        "category": cand.track,
                        "target_file": cand.target_file,
                        "lesson": cand.lesson,
                        "evidence": (
                            f"train_delta={outcome.delta_score:+.4f}, "
                            f"holdout_delta={holdout_probe.delta_score:+.4f}"
                        ),
                        "delta_score": outcome.delta_score,
                        "holdout_delta": holdout_probe.delta_score,
                    },
                    harness_dir=root,
                )

    return {
        "ok": True,
        "mock": mock or fc.mock_mode_enabled(),
        "dry_run": dry_run,
        "baseline_score": baseline.get("composite_score"),
        "baseline_hard_gate": baseline.get("hard_gate_passed"),
        "probes": probes,
        "holdout_check": holdout_check,
        "selected_proposal_id": proposal_id,
        "queued_proposal": queued_path,
    }


def apply_proposal(
    proposal_id: str,
    *,
    pending_dir: str | Path = DEFAULT_PENDING_DIR,
    harness_dir: str | Path | None = None,
    sync_legacy_prompt: bool = True,
) -> dict[str, Any]:
    """Human-approved apply of a queued harness proposal (HR-5)."""
    root = resolve_harness_dir(harness_dir)
    pdir = Path(pending_dir) / proposal_id
    meta_path = pdir / "proposal.json"
    if not meta_path.is_file():
        raise FileNotFoundError(f"Harness proposal not found: {meta_path}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    target_file = str(meta["target_file"])
    if not is_editable_relpath(target_file):
        raise ValueError(f"Refusing to apply non-editable target: {target_file}")

    staged = pdir / "proposed" / target_file
    if not staged.is_file():
        raise FileNotFoundError(f"Staged file missing: {staged}")
    new_content = staged.read_text(encoding="utf-8")

    # Validate in an isolated copy before touching production harness/
    base_sha = guardrails_digest(root)
    with tempfile.TemporaryDirectory(prefix="harness_apply_") as tmp:
        tmp_harness = Path(tmp) / "harness"
        shutil.copytree(root, tmp_harness)
        dest = tmp_harness / target_file
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(new_content, encoding="utf-8")
        val = validate_harness(tmp_harness, expected_guardrails_sha256=base_sha)
        if not val.ok:
            raise ValueError(f"Proposal failed static validation: {val.errors}")

    prod_dest = root / target_file
    prod_dest.parent.mkdir(parents=True, exist_ok=True)
    prod_dest.write_text(new_content, encoding="utf-8")

    # Keep legacy root forecast_system.md synced if default harness_dir was updated
    if (
        sync_legacy_prompt
        and root.resolve() == DEFAULT_HARNESS_DIR.resolve()
        and target_file == "system/forecast_system.md"
        and LEGACY_FORECAST_PROMPT.is_file()
    ):
        LEGACY_FORECAST_PROMPT.write_text(new_content, encoding="utf-8")

    meta["status"] = "applied"
    meta["applied_at"] = datetime.now(timezone.utc).isoformat()
    meta_path.write_text(
        json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8",
    )
    return {
        "applied": True,
        "proposal_id": proposal_id,
        "target_file": target_file,
        "dest": str(prod_dest),
    }
