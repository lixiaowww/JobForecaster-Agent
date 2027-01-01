"""The reasoning core: turn evidence + track record into falsifiable predictions,
and judge whether past predictions came true.

LLM backend is selected at runtime:
  1. GROQ_API_KEY present  → Groq chat-completions (free tier, OpenAI-compatible)
  2. ANTHROPIC_API_KEY present → Anthropic Messages API
  3. Neither               → RuntimeError with setup instructions

The forecasting system prompt (forecast_system.md) grounds the model in the same
economic theory used elsewhere: Autor's augmentation/automation framework,
Schumpeterian creative destruction, Baumol's cost disease, Jevons' paradox,
comparative advantage, the O-ring theory.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from datetime import date, datetime
from pathlib import Path
from typing import Optional

try:
    from .schemas import Prediction, Signal
except ImportError:
    from schemas import Prediction, Signal

PROMPT_PATH = Path(__file__).resolve().parent / "forecast_system.md"

# ---------------------------------------------------------------------------
# Provider-routing LLM helper (harness seam: pure HTTP, no hidden SDK state)
# ---------------------------------------------------------------------------

_GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"
_GROQ_DEFAULT_MODEL = "openai/gpt-oss-120b"
_GEMINI_ENDPOINT_TMPL = (
    "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
)
_GEMINI_DEFAULT_MODEL = "gemini-3.5-flash-lite"
_ANTHROPIC_DEFAULT_MODEL = "claude-sonnet-4-6"
_GROQ_RETRY_IN_RE = re.compile(r"try again in\s+([0-9]+(?:\.[0-9]+)?)\s*(ms|s)\b", re.IGNORECASE)
_GROQ_TPM_RE = re.compile(r"Limit\s+(\d+),\s*Used\s+(\d+),\s*Requested\s+(\d+)", re.IGNORECASE)
_MOCK_MODE = False


def set_mock_mode(enabled: bool) -> None:
    """Enable deterministic LLM stub (for `run.py once --mock` and offline harness)."""
    global _MOCK_MODE
    _MOCK_MODE = enabled


def mock_mode_enabled() -> bool:
    if _MOCK_MODE:
        return True
    flag = os.environ.get("FORECASTER_MOCK_LLM", "").strip().lower()
    return flag in ("1", "true", "yes", "on")


def _resolve_groq_model(model: Optional[str]) -> str:
    """Use config model only if it looks Groq-compatible; else default."""
    if model and not model.startswith(("claude-", "gemini-")):
        return model
    return _GROQ_DEFAULT_MODEL


def _resolve_gemini_model(model: Optional[str]) -> str:
    """Use GEMINI_MODEL env var or gemini-* config model; else default."""
    env_model = os.environ.get("GEMINI_MODEL", "").strip()
    if env_model:
        return env_model
    if model and model.startswith("gemini-"):
        return model
    return _GEMINI_DEFAULT_MODEL


def call_llm(
    system: str,
    user: str,
    *,
    max_tokens: int = 3200,
    model: Optional[str] = None,
    json_mode: bool = False,
) -> str:
    """Route an LLM call to mock, Groq, Gemini, or Anthropic (first available)."""
    if mock_mode_enabled():
        from services.mock_llm import mock_llm_response
        return mock_llm_response(system, user)

    groq_key = os.environ.get("GROQ_API_KEY", "")
    gemini_key = os.environ.get("GEMINI_API_KEY", "") or os.environ.get("GOOGLE_API_KEY", "")
    anthropic_key = os.environ.get("ANTHROPIC_API_KEY", "")

    if groq_key:
        return _call_groq(system, user, max_tokens=max_tokens,
                          model=_resolve_groq_model(model), api_key=groq_key,
                          json_mode=json_mode)
    if gemini_key:
        return _call_gemini(system, user, max_tokens=max_tokens,
                            model=_resolve_gemini_model(model), api_key=gemini_key,
                            json_mode=json_mode)
    if anthropic_key:
        return _call_anthropic(system, user, max_tokens=max_tokens,
                               model=model or _ANTHROPIC_DEFAULT_MODEL)
    raise RuntimeError(
        "No LLM API key found. Set GROQ_API_KEY (free: https://console.groq.com), "
        "GEMINI_API_KEY (https://aistudio.google.com/apikey), "
        "or ANTHROPIC_API_KEY in your environment or .env file."
    )


def _parse_groq_retry_wait(resp, attempt: int) -> int:
    """Compute a safe retry delay (seconds) from Groq 429 headers and body text."""
    header_raw = resp.headers.get("Retry-After")
    header_present = header_raw is not None and str(header_raw).strip() != ""
    header_wait = 0.0
    if header_present:
        try:
            header_wait = max(0.0, float(str(header_raw).strip()))
        except ValueError:
            header_present = False

    body_wait = 0.0
    body_present = False
    text = getattr(resp, "text", "") or ""
    m = _GROQ_RETRY_IN_RE.search(text)
    if m:
        val = float(m.group(1))
        unit = m.group(2).lower()
        body_wait = val / 1000.0 if unit == "ms" else val
        body_present = True

    raw = max(header_wait, body_wait)
    if not header_present and not body_present:
        return min(15 * attempt, 60)
    if raw == 0.0 and header_present and not body_present:
        return 0
    return min(math.ceil(raw) + 2, 65)


def _call_groq(
    system: str,
    user: str,
    *,
    max_tokens: int,
    model: str,
    api_key: str,
    max_attempts: int = 4,
    json_mode: bool = False,
) -> str:
    """Call Groq's OpenAI-compatible chat completions endpoint.

    Retries on HTTP 429 (rate-limit) up to ``max_attempts`` times, honouring
    both the ``Retry-After`` header and Groq's JSON body wait duration, and
    shrinking ``max_tokens`` if a single request exceeds the model's TPM cap.
    When ``json_mode=True``, requests ``response_format: {"type": "json_object"}``
    and falls back cleanly if Groq returns HTTP 400 ``response_format`` /
    ``json_validate_failed``. Subsequent failures propagate as RuntimeError.
    """
    import requests  # already in requirements.txt

    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    if json_mode:
        payload["response_format"] = {"type": "json_object"}
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    for attempt in range(1, max_attempts + 1):
        resp = requests.post(_GROQ_ENDPOINT, json=payload, headers=headers, timeout=60)
        if resp.status_code == 429 and attempt < max_attempts:
            body_text = getattr(resp, "text", "") or ""
            tpm_match = _GROQ_TPM_RE.search(body_text)
            if tpm_match:
                limit = int(tpm_match.group(1))
                requested = int(tpm_match.group(3))
                if requested > limit:
                    new_max = max(800, payload["max_tokens"] - (requested - limit) - 256)
                    if new_max < payload["max_tokens"]:
                        print(
                            f"  Groq TPM overage (requested {requested} > limit {limit}); "
                            f"reducing max_tokens {payload['max_tokens']} -> {new_max}"
                        )
                        payload["max_tokens"] = new_max
            wait = _parse_groq_retry_wait(resp, attempt)
            print(
                f"  Groq rate-limited (429, attempt {attempt}/{max_attempts}); "
                f"retrying after {wait}s …"
            )
            time.sleep(wait)
            continue
        if (
            resp.status_code == 400
            and "response_format" in payload
            and attempt < max_attempts
        ):
            body_lower = (getattr(resp, "text", "") or "").lower()
            if "response_format" in body_lower or "json_validate_failed" in body_lower:
                print(
                    f"  Groq rejected response_format (400, attempt {attempt}/{max_attempts}); "
                    "retrying without strict json_object mode …"
                )
                payload.pop("response_format", None)
                continue
        try:
            resp.raise_for_status()
        except Exception as exc:
            raise RuntimeError(
                f"Groq API error (HTTP {resp.status_code}): {resp.text[:300]}"
            ) from exc
        return resp.json()["choices"][0]["message"]["content"]

    raise RuntimeError(f"Groq rate-limit not cleared after {max_attempts} attempts.")


def _call_gemini(
    system: str,
    user: str,
    *,
    max_tokens: int,
    model: str,
    api_key: str,
    max_attempts: int = 4,
    json_mode: bool = False,
) -> str:
    """Call Google Gemini REST API (zero extra SDK dependencies)."""
    import requests

    url = _GEMINI_ENDPOINT_TMPL.format(model=model)
    gen_cfg: dict[str, object] = {"maxOutputTokens": max_tokens}
    if json_mode:
        gen_cfg["responseMimeType"] = "application/json"

    payload: dict[str, object] = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": gen_cfg,
    }
    headers = {
        "x-goog-api-key": api_key,
        "Content-Type": "application/json",
    }

    for attempt in range(1, max_attempts + 1):
        resp = requests.post(url, json=payload, headers=headers, timeout=60)
        if resp.status_code in (429, 500, 502, 503, 504) and attempt < max_attempts:
            wait = min(3 * (2 ** (attempt - 1)), 20)
            print(
                f"  Gemini transient HTTP {resp.status_code} (attempt {attempt}/{max_attempts}); "
                f"retrying after {wait}s …"
            )
            time.sleep(wait)
            continue
        try:
            resp.raise_for_status()
        except Exception as exc:
            raise RuntimeError(
                f"Gemini API error (HTTP {resp.status_code}): {resp.text[:300]}"
            ) from exc
        data = resp.json()
        candidates = data.get("candidates") or []
        if not candidates:
            raise RuntimeError(f"Gemini API returned no candidates: {str(data)[:300]}")
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(p.get("text", "") for p in parts if isinstance(p, dict))
        if not text:
            raise RuntimeError(f"Gemini API returned empty text: {str(data)[:300]}")
        return text

    raise RuntimeError(f"Gemini rate-limit not cleared after {max_attempts} attempts.")


def _call_anthropic(system: str, user: str, *, max_tokens: int, model: str) -> str:
    """Call Anthropic Messages API (fallback when GROQ_API_KEY is absent)."""
    import anthropic  # optional dep; imported lazily

    client = anthropic.Anthropic()
    resp = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return "\n".join(b.text for b in resp.content if getattr(b, "type", "") == "text")


# ---------------------------------------------------------------------------
# Citation & horizon quality guards (HR-9)
# ---------------------------------------------------------------------------

_ARXIV_ID_RE = re.compile(r"arxiv\.org/abs/(\d{2})(\d{2})\.\d+", re.IGNORECASE)
_BAD_DOMAINS = {"example.com", "example.org", "placeholder.com", "placeholder.org"}


def _sanitize_sources(sources: object) -> list[str]:
    """Strip hallucinated or malformed URLs from LLM-generated sources.

    Rules (applied in order):
    1. Must be a non-empty string starting with http:// or https://.
    2. Domain must not be a known placeholder (example.com etc.).
    3. If an arXiv URL, the YYMM prefix must not be in the future.
    """
    if not isinstance(sources, list):
        return []
    today = date.today()
    good: list[str] = []
    for s in sources:
        if not isinstance(s, str) or not s.strip():
            continue
        s = s.strip()
        if not s.startswith(("http://", "https://")):
            continue
        # Reject placeholder domains
        try:
            domain = s.split("/")[2].lower().removeprefix("www.")
        except IndexError:
            continue
        if domain in _BAD_DOMAINS:
            continue
        # Reject hallucinated arXiv IDs (YYMM in the future)
        m = _ARXIV_ID_RE.search(s)
        if m:
            yy, mm = int(m.group(1)), int(m.group(2))
            pub_year, pub_month = 2000 + yy, mm
            if not 1 <= pub_month <= 12 or pub_year > today.year or (
                pub_year == today.year and pub_month > today.month
            ):
                print(f"  ! dropped hallucinated arXiv source: {s}")
                continue
        good.append(s)
    return good


def _normalize_horizon(h: object) -> str:
    """Coerce loose horizon strings to canonical YYYY-QN format.

    Mapping:
      "2027"      → "2027-Q4"   (bare year = year-end)
      "2027-H1"   → "2027-Q2"   (first half = Q2)
      "2027-H2"   → "2027-Q4"   (second half = Q4)
      "2027-Q3"   → "2027-Q3"   (already canonical, pass through)
    """
    h = str(h).strip() if h else ""
    if re.fullmatch(r"\d{4}", h):
        return f"{h}-Q4"
    m = re.fullmatch(r"(\d{4})-H([12])", h)
    if m:
        return f"{m.group(1)}-Q{'2' if m.group(2) == '1' else '4'}"
    return h


# ---------------------------------------------------------------------------
# JSON extraction helper
# ---------------------------------------------------------------------------

def _parse_json(text: str) -> dict:
    """Tolerant JSON extraction: strip code fences, take the outermost object."""
    t = text.strip()
    if "```" in t:
        t = t.split("```")[1]
        t = t[4:] if t.lstrip().startswith("json") else t
    start, end = t.find("{"), t.rfind("}")
    if start != -1 and end != -1:
        t = t[start:end + 1]
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        cleaned = re.sub(r",\s*([}\]])", r"\1", t)
        return json.loads(cleaned)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def _format_signals(
    signals: list[Signal],
    max_summary_chars: int = 240,
    empty_label: str = "(no fresh signals)",
) -> str:
    """Format signals compactly for LLM prompts while preserving title and URL."""
    if not signals:
        return empty_label
    lines: list[str] = []
    for s in signals:
        head = f"[{s.kind}] {s.title}"
        summary = (s.summary or "").strip()
        if len(summary) > max_summary_chars:
            summary = summary[:max_summary_chars].rstrip() + "…"
        body = f" — {summary}" if summary else ""
        src = f" ({s.url})" if s.url else ""
        lines.append(f"- {head}{body}{src}")
    return "\n".join(lines)


def generate_predictions(
    signals: list[Signal],
    track_record: str,
    *,
    model: Optional[str] = None,
    max_predictions: int = 6,
    evolution_prior: Optional[str] = None,
    max_tokens: int = 3200,
    harness_dir: Optional[Path] = None,
) -> list[Prediction]:
    """Generate up to *max_predictions* new falsifiable predictions.

    Uses call_llm() for provider routing. External evidence should be pre-ingested
    as Signal objects via ingest.py. When *evolution_prior* is provided (from
    evolution.build_prior().to_prompt_context()), the model widens confidence when
    the current AI scenario is out-of-distribution vs historical transitions.
    """
    from services.harness.loader import load_forecast_system_prompt

    system = load_forecast_system_prompt(harness_dir)
    today = date.today().isoformat()
    evidence = _format_signals(signals, max_summary_chars=240, empty_label="(no fresh signals)")
    prior_block = evolution_prior or "(no evolution prior supplied)"

    user = f"""Today is {today}.

## Your own track record so far (use it to calibrate your confidence)
{track_record}

{prior_block}

## Fresh evidence ingested in this cycle
{evidence}

## Task
Produce up to {max_predictions} NEW, concrete, falsifiable predictions about how AI
technology and the economy will co-evolve. Each must be judgeable as clearly
true or false by a specific date. Avoid vague or unfalsifiable claims.

Return ONLY a JSON object of this exact shape, nothing else:
{{
  "predictions": [
    {{
      "statement": "specific falsifiable claim with a number/threshold where possible",
      "rationale": "1-3 sentences grounding it in economic theory + the evidence above",
      "category": "labor | compute | macro | capital | policy | adoption",
      "confidence": 0.0-1.0,
      "horizon": "e.g. 2026-Q4",
      "resolution_date": "YYYY-MM-DD",
      "resolution_criteria": "exactly how to decide true/false, naming the data source",
      "sources": ["url", "url"]
    }}
  ]
}}

Before writing each prediction, scan the WRONG entries above for ROOT_CAUSE: tags
and apply the failure-mode checklist from your system instructions. If the domain
you are about to predict in matches a past ROOT_CAUSE (e.g. wrong_granularity on
developer employment), explicitly state in the rationale which segment/metric/horizon
you chose and why it avoids that failure mode.

Calibrate honestly: if your past resolved predictions show over-confidence, lower
your confidence accordingly. If the job-evolution prior shows OUTSIDE HISTORY, widen
confidence intervals and avoid precise point estimates. Reserve high confidence (>0.8)
for near-certainties."""

    retry_note = (
        "\n\nYour previous reply was truncated or invalid JSON. Return ONLY a "
        "strictly valid, compact JSON object matching the schema with no markdown fences."
    )
    data = None
    for attempt in range(1, 3):
        prompt_user = user if attempt == 1 else user + retry_note
        text = call_llm(system, prompt_user, max_tokens=max_tokens, model=model, json_mode=True)
        try:
            data = _parse_json(text)
            break
        except (json.JSONDecodeError, ValueError) as exc:
            if attempt == 2:
                raise
            print(f"  ! invalid JSON from forecast LLM (attempt {attempt}/2): {exc}; retrying …")

    today_date = date.today()
    preds: list[Prediction] = []
    for item in data.get("predictions", []):
        try:
            item["sources"] = _sanitize_sources(item.get("sources", []))
            item["horizon"] = _normalize_horizon(item.get("horizon", ""))
            pred = Prediction.model_validate(item).assign_id()
            if pred.resolution_date <= today_date:
                print(
                    f"  ! skipped past/today resolution_date ({pred.resolution_date}): "
                    f"{pred.statement[:80]}"
                )
                continue
            preds.append(pred)
        except Exception as e:
            print(f"  ! skipped malformed prediction: {e}")
    return preds


def judge_prediction(
    pred: Prediction,
    signals: list[Signal],
    *,
    model: Optional[str] = None,
    max_tokens: int = 1200,
    harness_dir: Optional[Path] = None,
) -> tuple[bool | None, str]:
    """Decide whether a due prediction came true. Returns (outcome, rationale).
    outcome is True/False, or None when genuinely undecidable.
    """
    from services.harness.loader import load_judge_system_prompt

    system = load_judge_system_prompt(harness_dir)
    evidence = _format_signals(signals, max_summary_chars=200, empty_label="(none)")
    user = f"""Prediction: {pred.statement}
Made on: {pred.created_at.date()}  |  Resolution date: {pred.resolution_date}
Resolution criteria: {pred.resolution_criteria}

Fresh evidence available:
{evidence}

Return ONLY JSON: {{"verdict": "TRUE|FALSE|AMBIGUOUS", "rationale": "facts you relied on"}}"""

    retry_note = (
        "\n\nYour previous reply was truncated or invalid JSON. Return ONLY a "
        "strictly valid, compact JSON object matching the schema with no markdown fences."
    )
    data = None
    for attempt in range(1, 3):
        prompt_user = user if attempt == 1 else user + retry_note
        text = call_llm(system, prompt_user, max_tokens=max_tokens, model=model, json_mode=True)
        try:
            data = _parse_json(text)
            break
        except (json.JSONDecodeError, ValueError) as exc:
            if attempt == 2:
                raise
            print(f"  ! invalid JSON from judge LLM (attempt {attempt}/2): {exc}; retrying …")
    verdict = data.get("verdict", "AMBIGUOUS").upper()
    rationale = data.get("rationale", "")
    outcome = {"TRUE": True, "FALSE": False}.get(verdict, None)
    return outcome, rationale
