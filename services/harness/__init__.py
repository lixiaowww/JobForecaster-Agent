"""Lightweight native Harness²-style execution harness, backtest evaluator, and offline optimizer.

Design principles (aligned with JobForecaster-Agent):
- Zero external framework dependencies (Python stdlib + existing repo deps).
- Plain-file, Git-diffable harness under `harness/` (system, skills, guardrails, memory).
- `harness/guardrails/` is strictly READ-ONLY to automated optimizers.
- External ground truth (Brier history, HR-9, query-agent audit) beats soft heuristics.
- Full `--mock` offline reproducibility (HR-1) and human review gate (HR-5).
"""
from services.harness.loader import (
    DEFAULT_HARNESS_DIR,
    EDITABLE_SUBDIRS,
    READONLY_SUBDIRS,
    ValidationResult,
    append_improvement_lesson,
    guardrails_digest,
    load_forecast_system_prompt,
    load_improvement_library,
    load_judge_system_prompt,
    load_skills,
    load_transition_eval_prompt,
    validate_harness,
)

__all__ = [
    "DEFAULT_HARNESS_DIR",
    "EDITABLE_SUBDIRS",
    "READONLY_SUBDIRS",
    "ValidationResult",
    "append_improvement_lesson",
    "guardrails_digest",
    "load_forecast_system_prompt",
    "load_improvement_library",
    "load_judge_system_prompt",
    "load_skills",
    "load_transition_eval_prompt",
    "validate_harness",
]
