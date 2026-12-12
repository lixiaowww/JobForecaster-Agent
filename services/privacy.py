"""Privacy & PII protection helpers for search logs and community bots.

All user-submitted search queries pass through :func:`redact_pii` before
persistence, and external chat-platform user IDs (Telegram / Discord) are
converted to salted HMAC-SHA256 pseudonyms via :func:`anonymize_contributor_id`.
"""
from __future__ import annotations

import hashlib
import hmac
import os
import re

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
_EMIRATES_ID_RE = re.compile(r"\b784[-\s]?\d{4}[-\s]?\d{7}[-\s]?\d\b")
_SSN_RE = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
# International or local phone numbers (8-15 digits, optional leading +, separators)
_PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s\-().]{6,16}\d)(?!\w)")
_WS_RE = re.compile(r"\s+")

_DEFAULT_SALT = "jobforecaster-local-default-salt"


def redact_pii(text: str | None, *, max_len: int = 120) -> str:
    """Strip common PII patterns (email, phone, IDs, URLs) and cap length.

    Normal occupation queries in English, Arabic, or Chinese pass through
    unchanged aside from whitespace normalization.
    """
    if not text:
        return ""
    cleaned = _WS_RE.sub(" ", str(text)).strip()
    cleaned = _URL_RE.sub("[URL]", cleaned)
    cleaned = _EMAIL_RE.sub("[EMAIL]", cleaned)
    cleaned = _EMIRATES_ID_RE.sub("[ID]", cleaned)
    cleaned = _SSN_RE.sub("[ID]", cleaned)

    def _replace_phone(match: re.Match[str]) -> str:
        digits = sum(ch.isdigit() for ch in match.group(0))
        # Avoid redacting short 4-digit years or SOC-like codes (e.g. 13-2041 has 6 digits)
        if digits >= 8:
            return "[PHONE]"
        return match.group(0)

    cleaned = _PHONE_RE.sub(_replace_phone, cleaned)
    cleaned = _WS_RE.sub(" ", cleaned).strip()
    if max_len > 0 and len(cleaned) > max_len:
        cleaned = cleaned[:max_len].rstrip()
    return cleaned


def anonymize_contributor_id(
    platform: str,
    raw_id: str | int,
    *,
    salt: str | None = None,
) -> str:
    """Return a deterministic, salted HMAC-SHA256 pseudonym for a bot user."""
    key_str = salt if salt is not None else os.environ.get("FORECASTER_PRIVACY_SALT", _DEFAULT_SALT)
    if not key_str:
        key_str = _DEFAULT_SALT
    msg = f"{platform}:{raw_id}".encode("utf-8")
    digest = hmac.new(key_str.encode("utf-8"), msg, hashlib.sha256).hexdigest()[:16]
    return f"{platform}:{digest}"
