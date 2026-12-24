"""Loader and static validator for plain-file `harness/` components."""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_HARNESS_DIR = PROJECT_ROOT / "harness"
LEGACY_FORECAST_PROMPT = PROJECT_ROOT / "forecast_system.md"

EDITABLE_SUBDIRS = ("system", "skills")
READONLY_SUBDIRS = ("guardrails",)

REQUIRED_FILES = (
    "system/forecast_system.md",
    "system/judge_system.md",
    "system/transition_eval_system.md",
    "guardrails/invariants.md",
)

# Prevent runaway prompt bloat during iterative edits
MAX_PROMPT_CHARS = 18_000
MAX_SKILL_CHARS = 4_000
MAX_TOTAL_SKILLS_CHARS = 10_000

_DEFAULT_JUDGE_SYSTEM = (
    "You are a strict, impartial forecasting judge. Decide whether the prediction "
    "resolved TRUE or FALSE based on real-world facts as of today. If the evidence "
    "is genuinely insufficient, answer AMBIGUOUS. Do not be charitable to the "
    "forecaster. Cite the facts you relied on."
)

_DEFAULT_TRANSITION_SYSTEM = """\
You are a career transition expert and labor economist.
Given two job roles, rate the feasibility of a person transitioning from the first to the second.

Scoring guide:
  0.85–1.0  Natural progression — same domain, most skills transfer, 0–6 months upskilling
  0.60–0.84 Adjacent move — related domain, key skills transfer, 6–18 months
  0.35–0.59 Deliberate pivot — adjacent industry or skills, 18–36 months
  0.10–0.34 Major reskill — different domain, substantial retraining
  0.00–0.09 Extreme leap — almost no skill overlap, very high effort

Return ONLY valid JSON, no markdown:
{"feasibility": float, "reasoning": "one sentence (max 20 words)", "recommended": bool}
"""


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    guardrails_sha256: str = ""
    file_sizes: dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "guardrails_sha256": self.guardrails_sha256,
            "file_sizes": dict(self.file_sizes),
        }


def resolve_harness_dir(harness_dir: str | Path | None = None) -> Path:
    return Path(harness_dir) if harness_dir is not None else DEFAULT_HARNESS_DIR


def guardrails_digest(harness_dir: str | Path | None = None) -> str:
    """Compute a deterministic SHA-256 digest over all files in `guardrails/`."""
    root = resolve_harness_dir(harness_dir)
    gdir = root / "guardrails"
    h = hashlib.sha256()
    if not gdir.is_dir():
        return ""
    for p in sorted(gdir.rglob("*")):
        if p.is_file():
            rel = p.relative_to(root).as_posix()
            h.update(rel.encode("utf-8"))
            h.update(b"\x00")
            h.update(p.read_bytes())
            h.update(b"\x00")
    return h.hexdigest()


def is_editable_relpath(relpath: str | Path) -> bool:
    """Return True iff *relpath* is inside an optimizer-editable subdirectory."""
    norm = Path(relpath).as_posix().lstrip("./")
    if ".." in Path(norm).parts:
        return False
    parts = Path(norm).parts
    if len(parts) < 2:
        return False
    return parts[0] in EDITABLE_SUBDIRS and norm.endswith(".md")


def load_skills(harness_dir: str | Path | None = None) -> dict[str, str]:
    """Load all markdown skills under `harness/skills/`."""
    root = resolve_harness_dir(harness_dir)
    sdir = root / "skills"
    if not sdir.is_dir():
        return {}
    out: dict[str, str] = {}
    for p in sorted(sdir.glob("*.md")):
        text = p.read_text(encoding="utf-8").strip()
        if text:
            out[p.stem] = text
    return out


def load_forecast_system_prompt(
    harness_dir: str | Path | None = None,
    *,
    include_skills: bool = True,
) -> str:
    """Load the forecasting system prompt, optionally appending active skills."""
    root = resolve_harness_dir(harness_dir)
    primary = root / "system" / "forecast_system.md"
    if primary.is_file():
        base = primary.read_text(encoding="utf-8").strip()
    elif LEGACY_FORECAST_PROMPT.is_file():
        base = LEGACY_FORECAST_PROMPT.read_text(encoding="utf-8").strip()
    else:
        raise FileNotFoundError(
            f"Forecast system prompt not found at {primary} or {LEGACY_FORECAST_PROMPT}"
        )

    if not include_skills:
        return base

    skills = load_skills(root)
    if not skills:
        return base

    blocks = [base, "\n\n## Active Domain Skills"]
    for name, body in skills.items():
        blocks.append(f"\n### [{name}]\n{body}")
    return "\n".join(blocks).strip() + "\n"


def load_judge_system_prompt(harness_dir: str | Path | None = None) -> str:
    root = resolve_harness_dir(harness_dir)
    path = root / "system" / "judge_system.md"
    if path.is_file():
        text = path.read_text(encoding="utf-8").strip()
        if text:
            return text
    return _DEFAULT_JUDGE_SYSTEM


def load_transition_eval_prompt(harness_dir: str | Path | None = None) -> str:
    root = resolve_harness_dir(harness_dir)
    path = root / "system" / "transition_eval_system.md"
    if path.is_file():
        text = path.read_text(encoding="utf-8").strip()
        if text:
            return text
    return _DEFAULT_TRANSITION_SYSTEM


def load_improvement_library(
    harness_dir: str | Path | None = None,
    *,
    limit: int | None = None,
) -> list[dict[str, Any]]:
    """Read persisted lessons from `harness/memory/improvement_library.jsonl`."""
    root = resolve_harness_dir(harness_dir)
    path = root / "memory" / "improvement_library.jsonl"
    if not path.is_file():
        return []
    items: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            items.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    if limit is not None and limit > 0:
        return items[-limit:]
    return items


def append_improvement_lesson(
    lesson: dict[str, Any],
    harness_dir: str | Path | None = None,
) -> Path:
    """Append one evidence-backed lesson record to the improvement library."""
    root = resolve_harness_dir(harness_dir)
    path = root / "memory" / "improvement_library.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(lesson, ensure_ascii=False) + "\n")
    return path


def validate_harness(
    harness_dir: str | Path | None = None,
    *,
    expected_guardrails_sha256: str | None = None,
) -> ValidationResult:
    """Static validator enforcing structure, size caps, and guardrail immutability."""
    root = resolve_harness_dir(harness_dir)
    errors: list[str] = []
    warnings: list[str] = []
    sizes: dict[str, int] = {}

    if not root.is_dir():
        return ValidationResult(ok=False, errors=[f"Harness directory missing: {root}"])

    for rel in REQUIRED_FILES:
        p = root / rel
        if not p.is_file():
            errors.append(f"Missing required harness file: {rel}")
            continue
        content = p.read_text(encoding="utf-8").strip()
        sizes[rel] = len(content)
        if not content:
            errors.append(f"Harness file is empty: {rel}")
        elif len(content) > MAX_PROMPT_CHARS:
            errors.append(
                f"Harness file exceeds size cap ({len(content)} > {MAX_PROMPT_CHARS}): {rel}"
            )

    # Structural checks on forecast_system.md
    f_path = root / "system" / "forecast_system.md"
    if f_path.is_file():
        f_text = f_path.read_text(encoding="utf-8").lower()
        for keyword in ("falsifiable", "confidence", "root_cause"):
            if keyword not in f_text:
                errors.append(
                    f"system/forecast_system.md missing required discipline marker: '{keyword}'"
                )

    # Structural check on judge_system.md
    j_path = root / "system" / "judge_system.md"
    if j_path.is_file():
        j_text = j_path.read_text(encoding="utf-8").upper()
        for verdict in ("TRUE", "FALSE", "AMBIGUOUS"):
            if verdict not in j_text:
                errors.append(
                    f"system/judge_system.md missing verdict keyword: '{verdict}'"
                )

    # Skills size checks
    skills = load_skills(root)
    total_skill_chars = 0
    for name, body in skills.items():
        rel = f"skills/{name}.md"
        sizes[rel] = len(body)
        total_skill_chars += len(body)
        if len(body) > MAX_SKILL_CHARS:
            errors.append(
                f"Skill exceeds size cap ({len(body)} > {MAX_SKILL_CHARS}): {rel}"
            )
    if total_skill_chars > MAX_TOTAL_SKILLS_CHARS:
        errors.append(
            f"Combined skills exceed budget ({total_skill_chars} > {MAX_TOTAL_SKILLS_CHARS})"
        )

    # Guardrails immutability check
    digest = guardrails_digest(root)
    if not digest:
        errors.append("Guardrails directory is empty or unreadable")
    elif expected_guardrails_sha256 and digest != expected_guardrails_sha256:
        errors.append(
            "Guardrails immutability violation: candidate modified read-only guardrails/"
        )

    if not skills:
        warnings.append("No active skills found under harness/skills/")

    return ValidationResult(
        ok=len(errors) == 0,
        errors=errors,
        warnings=warnings,
        guardrails_sha256=digest,
        file_sizes=sizes,
    )
