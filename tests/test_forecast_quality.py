"""Tests for forecast.py quality guards (HR-9): citation sanitiser & horizon normaliser.

All tests are offline — no API key required.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from forecast import _sanitize_sources, _normalize_horizon


# ---------------------------------------------------------------------------
# _sanitize_sources
# ---------------------------------------------------------------------------

class TestSanitizeSources:
    def test_empty_list_returns_empty(self):
        assert _sanitize_sources([]) == []

    def test_non_list_returns_empty(self):
        assert _sanitize_sources(None) == []
        assert _sanitize_sources("http://example.com") == []

    def test_valid_https_url_kept(self):
        urls = ["https://bls.gov/news.release/empsit.htm"]
        assert _sanitize_sources(urls) == urls

    def test_valid_http_url_kept(self):
        urls = ["http://fred.stlouisfed.org/series/UNRATE"]
        assert _sanitize_sources(urls) == urls

    def test_url_without_scheme_dropped(self):
        assert _sanitize_sources(["bls.gov/something"]) == []

    def test_example_domain_dropped(self):
        assert _sanitize_sources(["https://example.com/foo"]) == []
        assert _sanitize_sources(["http://example.org/bar"]) == []

    def test_placeholder_domain_dropped(self):
        assert _sanitize_sources(["https://placeholder.com/data"]) == []

    def test_empty_string_dropped(self):
        assert _sanitize_sources([""]) == []

    def test_non_string_items_dropped(self):
        assert _sanitize_sources([None, 42, ["nested"]]) == []

    def test_invalid_arxiv_month_dropped(self):
        bad = "https://arxiv.org/abs/2699.12345"
        assert _sanitize_sources([bad]) == []

    def test_future_arxiv_id_dropped(self):
        from datetime import date

        today = date.today()
        if today.month == 12:
            future_year, future_month = today.year + 1, 1
        else:
            future_year, future_month = today.year, today.month + 1
        arxiv_id = f"{future_year % 100:02d}{future_month:02d}.12345"
        assert _sanitize_sources([f"https://arxiv.org/abs/{arxiv_id}"]) == []

    def test_past_arxiv_id_kept(self):
        # 2301.00001 → January 2023, clearly in the past
        good = "https://arxiv.org/abs/2301.00001"
        assert _sanitize_sources([good]) == [good]

    def test_mixed_list_only_good_kept(self):
        sources = [
            "https://bls.gov/good",
            "https://example.com/bad",
            "https://arxiv.org/abs/2699.99999",  # invalid arXiv month
            "not-a-url",
            "https://arxiv.org/abs/2205.12345",  # past arXiv, May 2022
        ]
        result = _sanitize_sources(sources)
        assert result == ["https://bls.gov/good", "https://arxiv.org/abs/2205.12345"]

    def test_www_prefix_stripped_for_domain_check(self):
        assert _sanitize_sources(["https://www.example.com/foo"]) == []


# ---------------------------------------------------------------------------
# _normalize_horizon
# ---------------------------------------------------------------------------

class TestNormalizeHorizon:
    def test_bare_year_becomes_q4(self):
        assert _normalize_horizon("2027") == "2027-Q4"

    def test_h1_becomes_q2(self):
        assert _normalize_horizon("2027-H1") == "2027-Q2"

    def test_h2_becomes_q4(self):
        assert _normalize_horizon("2027-H2") == "2027-Q4"

    def test_canonical_q3_passthrough(self):
        assert _normalize_horizon("2027-Q3") == "2027-Q3"

    def test_canonical_q1_passthrough(self):
        assert _normalize_horizon("2026-Q1") == "2026-Q1"

    def test_none_returns_empty_string(self):
        assert _normalize_horizon(None) == ""

    def test_empty_string_passthrough(self):
        assert _normalize_horizon("") == ""

    def test_arbitrary_string_passthrough(self):
        assert _normalize_horizon("end of 2027") == "end of 2027"

    def test_strip_whitespace(self):
        assert _normalize_horizon("  2026  ") == "2026-Q4"


# ---------------------------------------------------------------------------
# Groq rate-limit retry (offline: mock requests)
# ---------------------------------------------------------------------------

class TestGroqRateLimit:
    def test_429_triggers_retry_and_succeeds(self, monkeypatch):
        """First call returns 429, second returns 200."""
        import forecast as fc
        import types

        call_count = {"n": 0}

        class FakeResp:
            def __init__(self, status_code, body):
                self.status_code = status_code
                self._body = body
                self.headers = {"Retry-After": "0"}
                self.text = body

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise Exception(f"HTTP {self.status_code}")

            def json(self):
                import json
                return json.loads(self._body)

        def fake_post(url, json=None, headers=None, timeout=None):
            call_count["n"] += 1
            if call_count["n"] == 1:
                return FakeResp(429, '{"error":"rate limited"}')
            return FakeResp(200, '{"choices":[{"message":{"content":"ok"}}]}')

        monkeypatch.setattr("forecast.time.sleep", lambda s: None)
        import requests as _req
        monkeypatch.setattr(_req, "post", fake_post)

        result = fc._call_groq("sys", "usr", max_tokens=10, model="llama", api_key="x")
        assert result == "ok"
        assert call_count["n"] == 2

    def test_429_twice_raises_runtime_error(self, monkeypatch):
        import forecast as fc
        import requests as _req

        class FakeResp:
            status_code = 429
            headers = {"Retry-After": "0"}
            text = "rate limited"

            def raise_for_status(self):
                raise Exception(f"HTTP {self.status_code}")

        monkeypatch.setattr("forecast.time.sleep", lambda s: None)
        monkeypatch.setattr(_req, "post", lambda *a, **kw: FakeResp())

        with pytest.raises(RuntimeError):
            fc._call_groq("sys", "usr", max_tokens=10, model="llama", api_key="x")

    def test_429_multi_retry_honours_body_wait_time(self, monkeypatch):
        """429 twice with Groq body 'Please try again in 11.2725s' then 200 on attempt 3."""
        import json as _json
        import requests as _req
        import forecast as fc

        sleeps = []
        calls = {"n": 0}
        body_429 = (
            '{"error":{"message":"Rate limit reached on tokens per minute (TPM): '
            'Limit 8000, Used 1577, Requested 7926. Please try again in 11.2725s."}}'
        )

        class FakeResp:
            def __init__(self, status_code, body, headers=None):
                self.status_code = status_code
                self.text = body
                self.headers = headers or {}

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise Exception(f"HTTP {self.status_code}")

            def json(self):
                return _json.loads(self.text)

        def fake_post(url, json=None, headers=None, timeout=None):
            calls["n"] += 1
            if calls["n"] <= 2:
                return FakeResp(429, body_429, headers={"Retry-After": "2"})
            return FakeResp(200, '{"choices":[{"message":{"content":"recovered"}}]}')

        monkeypatch.setattr("forecast.time.sleep", lambda s: sleeps.append(s))
        monkeypatch.setattr(_req, "post", fake_post)

        result = fc._call_groq(
            "sys", "usr", max_tokens=2400, model="openai/gpt-oss-120b", api_key="x"
        )
        assert result == "recovered"
        assert calls["n"] == 3
        assert sleeps == [14, 14]

    def test_429_tpm_overage_reduces_max_tokens(self, monkeypatch):
        """If Requested > Limit, retry shrinks payload max_tokens to fit TPM cap."""
        import json as _json
        import requests as _req
        import forecast as fc

        seen_max_tokens = []
        body_429 = (
            '{"error":{"message":"Rate limit reached: '
            'Limit 8000, Used 0, Requested 8600. Please try again in 1s."}}'
        )

        class FakeResp:
            def __init__(self, status_code, body):
                self.status_code = status_code
                self.text = body
                self.headers = {}

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise Exception(f"HTTP {self.status_code}")

            def json(self):
                return _json.loads(self.text)

        def fake_post(url, json=None, headers=None, timeout=None):
            seen_max_tokens.append(json["max_tokens"])
            if len(seen_max_tokens) == 1:
                return FakeResp(429, body_429)
            return FakeResp(200, '{"choices":[{"message":{"content":"ok"}}]}')

        monkeypatch.setattr("forecast.time.sleep", lambda s: None)
        monkeypatch.setattr(_req, "post", fake_post)

        result = fc._call_groq(
            "sys", "usr", max_tokens=4000, model="openai/gpt-oss-120b", api_key="x"
        )
        assert result == "ok"
        assert len(seen_max_tokens) == 2
        assert seen_max_tokens[0] == 4000
        assert 800 <= seen_max_tokens[1] < 4000


class TestFutureResolutionGuard:
    def test_generate_predictions_drops_past_and_today_dates(self, monkeypatch):
        import json as _json
        from datetime import date, timedelta
        import forecast as fc

        today = date.today()
        past_date = (today - timedelta(days=30)).isoformat()
        today_str = today.isoformat()
        future_date = (today + timedelta(days=45)).isoformat()

        payload = {
            "predictions": [
                {
                    "statement": "Past claim that should be rejected",
                    "rationale": "r",
                    "category": "labor",
                    "confidence": 0.5,
                    "horizon": "2026-Q1",
                    "resolution_date": past_date,
                    "resolution_criteria": "c",
                    "sources": [],
                },
                {
                    "statement": "Today claim that should be rejected",
                    "rationale": "r",
                    "category": "labor",
                    "confidence": 0.5,
                    "horizon": "2026-Q4",
                    "resolution_date": today_str,
                    "resolution_criteria": "c",
                    "sources": [],
                },
                {
                    "statement": "Valid future claim",
                    "rationale": "r",
                    "category": "labor",
                    "confidence": 0.6,
                    "horizon": "2027-Q1",
                    "resolution_date": future_date,
                    "resolution_criteria": "c",
                    "sources": [],
                },
            ]
        }
        monkeypatch.setattr(fc, "call_llm", lambda *a, **kw: _json.dumps(payload))
        preds = fc.generate_predictions([], "track", max_predictions=3)
        assert [p.statement for p in preds] == ["Valid future claim"]
        assert preds[0].resolution_date == date.fromisoformat(future_date)


class TestBalancedSignalGathering:
    def test_gather_signals_round_robins_and_dedups(self):
        import ingest as ing
        from schemas import Signal

        class DummySource:
            def __init__(self, name, items):
                self.name = name
                self._items = items

            def gather(self, limit=10):
                return self._items[:limit]

        arxiv = DummySource(
            "arxiv",
            [
                Signal(source="arxiv", title=f"Paper {i}", url=f"https://arxiv.org/abs/2601.{i:05d}")
                for i in range(20)
            ],
        )
        rss = DummySource(
            "rss",
            [
                Signal(source="rss", title="Gulf Biz UAE AI", url="https://gulfbusiness.com/uae-ai"),
                Signal(source="rss", title="Duplicate Paper 0", url="https://arxiv.org/abs/2601.00000"),
                Signal(source="rss", title="Fed Press Release", url="https://federalreserve.gov/pr1"),
            ],
        )
        uae = DummySource(
            "worldbank_uae",
            [
                Signal(source="WorldBank-UAE", title="UAE GDP Growth", url="https://data.worldbank.org/uae-gdp"),
            ],
        )

        out = ing.gather_signals([arxiv, rss, uae], max_total=6)
        assert len(out) == 6
        sources_seen = {s.source for s in out}
        assert sources_seen == {"arxiv", "rss", "WorldBank-UAE"}
        urls = [s.url for s in out]
        assert len(urls) == len(set(urls))


class TestCiTokenBudgetConfig:
    def test_config_ci_yaml_fits_groq_8k_tpm_ceiling(self):
        import yaml
        from paths import PROJECT_ROOT

        cfg = yaml.safe_load((PROJECT_ROOT / "config.ci.yaml").read_text(encoding="utf-8"))
        assert cfg["max_signals"] <= 20
        assert cfg["max_tokens"] <= 3400


class TestJsonModeAndRecovery:
    def test_call_groq_json_mode_falls_back_on_400(self, monkeypatch):
        import json as _json
        import requests as _req
        import forecast as fc

        seen_payloads = []

        class FakeResp:
            def __init__(self, status_code, body):
                self.status_code = status_code
                self.text = body
                self.headers = {}

            def raise_for_status(self):
                if self.status_code >= 400:
                    raise Exception(f"HTTP {self.status_code}")

            def json(self):
                return _json.loads(self.text)

        def fake_post(url, json=None, headers=None, timeout=None):
            seen_payloads.append(dict(json))
            if len(seen_payloads) == 1:
                return FakeResp(
                    400,
                    '{"error":{"message":"json_validate_failed: Failed to generate JSON"}}',
                )
            return FakeResp(200, '{"choices":[{"message":{"content":"{\\"ok\\":true}"}}]}')

        monkeypatch.setattr(_req, "post", fake_post)
        res = fc._call_groq(
            "sys", "usr", max_tokens=100, model="openai/gpt-oss-120b", api_key="x", json_mode=True
        )
        assert res == '{"ok":true}'
        assert seen_payloads[0].get("response_format") == {"type": "json_object"}
        assert "response_format" not in seen_payloads[1]

    def test_generate_predictions_retries_on_json_decode_error(self, monkeypatch):
        import json as _json
        from datetime import date, timedelta
        import forecast as fc

        future_date = (date.today() + timedelta(days=45)).isoformat()
        valid_payload = _json.dumps(
            {
                "predictions": [
                    {
                        "statement": "Valid claim on retry",
                        "rationale": "r",
                        "category": "labor",
                        "confidence": 0.6,
                        "horizon": "2027-Q1",
                        "resolution_date": future_date,
                        "resolution_criteria": "c",
                        "sources": [],
                    }
                ]
            }
        )
        calls = {"n": 0}

        def fake_call_llm(system, user, **kwargs):
            calls["n"] += 1
            assert kwargs.get("json_mode") is True
            if calls["n"] == 1:
                return '{"predictions": [{"statement": "truncated"'
            assert "previous reply was truncated" in user.lower()
            return valid_payload

        monkeypatch.setattr(fc, "call_llm", fake_call_llm)
        preds = fc.generate_predictions([], "track", max_predictions=2)
        assert calls["n"] == 2
        assert [p.statement for p in preds] == ["Valid claim on retry"]

    def test_parse_json_tolerates_trailing_commas(self):
        import forecast as fc

        raw = '{"predictions": [{"a": 1, "b": 2,},],}'
        assert fc._parse_json(raw) == {"predictions": [{"a": 1, "b": 2}]}
