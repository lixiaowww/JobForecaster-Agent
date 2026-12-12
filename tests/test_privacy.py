"""Offline tests for PII redaction and bot contributor anonymization."""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from services.job_query_agent.search_log import merge_search_logs, record_search_log
from services.privacy import anonymize_contributor_id, redact_pii


def test_redact_pii_strips_sensitive_tokens():
    raw = "Reach me at ali.hassan@dubai.gov.ae or +971 50 123 4567, ID 784-1990-1234567-1 https://cv.example.com/ali"
    out = redact_pii(raw)
    assert "ali.hassan@dubai.gov.ae" not in out
    assert "123 4567" not in out
    assert "784-1990-1234567-1" not in out
    assert "https://cv.example.com" not in out
    assert "[EMAIL]" in out
    assert "[PHONE]" in out
    assert "[ID]" in out
    assert "[URL]" in out


def test_redact_pii_preserves_normal_multilingual_queries():
    assert redact_pii("financial analyst") == "financial analyst"
    assert redact_pii("محلل مالي") == "محلل مالي"
    assert redact_pii("产品经理") == "产品经理"
    assert redact_pii("13-2041 Credit Analyst") == "13-2041 Credit Analyst"


def test_redact_pii_caps_length():
    long_text = "software engineer " * 20
    assert len(redact_pii(long_text, max_len=120)) <= 120


def test_record_and_merge_search_logs_redact_pii(tmp_path):
    log_path = tmp_path / "search.jsonl"
    record_search_log("contact john@acme.com for senior dev", path=log_path, tier="none")
    rows = [json.loads(line) for line in log_path.read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1
    assert "john@acme.com" not in rows[0]["query"]
    assert "[EMAIL]" in rows[0]["query"]

    src = tmp_path / "src.jsonl"
    src.write_text(
        json.dumps({"ts": "2026-07-01T00:00:00Z", "query": "SSN 123-45-6789 nurse"}) + "\n",
        encoding="utf-8",
    )
    dest = tmp_path / "dest.jsonl"
    added = merge_search_logs(src, dest)
    assert added == 1
    merged_text = dest.read_text(encoding="utf-8")
    assert "123-45-6789" not in merged_text
    assert "[ID]" in merged_text


def test_anonymize_contributor_id_is_salted_and_irreversible():
    a = anonymize_contributor_id("tg", 987654321, salt="salt-1")
    b = anonymize_contributor_id("tg", 987654321, salt="salt-1")
    c = anonymize_contributor_id("tg", 987654321, salt="salt-2")
    assert a == b
    assert a != c
    assert a.startswith("tg:")
    assert "987654321" not in a
    assert len(a.split(":")[1]) == 16
