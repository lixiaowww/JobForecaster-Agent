# Data Protection, Privacy & Governance

This document describes how **JobForecaster Agent** handles user inputs, search telemetry, community contributions, and automated publishing to protect personal, confidential, and organizational data.

## 1. Search Query Telemetry & Code-Level PII Redaction

Interactive searches in the **Societal Job Radar** tab append lightweight retrieval telemetry to `data/radar_search_log.jsonl` so the self-calibrating Query Agent (`services/job_query_agent/`) can identify missing occupation profiles and weak search matches.

Before any query is persisted (`record_search_log`) or merged (`merge_search_logs`), it passes through `services/privacy.py:redact_pii()`:

- **Email addresses** are replaced with `[EMAIL]`.
- **Emirates IDs** (`784-YYYY-NNNNNNN-C`) and **US SSNs** are replaced with `[ID]`.
- **Phone numbers** (8+ digits, including UAE `+971` and international formats) are replaced with `[PHONE]`.
- **URLs** (`http://` / `https://`) are replaced with `[URL]`.
- **Length cap:** Queries are truncated to 120 characters to prevent accidental storage of pasted resumes or confidential documents.

No user IP addresses, session cookies, or browser fingerprints are logged in `radar_search_log.jsonl`.

## 2. Community Bot & Crowd Contributor Anonymization

When users interact with the Telegram (`bots/telegram_bot.py`) or Discord (`bots/discord_bot.py`) crowd forecasting bots:

- Platform user IDs are **never stored in cleartext**.
- Every incoming `user_id` / `author.id` is hashed via `services/privacy.py:anonymize_contributor_id()` using **salted HMAC-SHA256** (`FORECASTER_PRIVACY_SALT` environment variable) before being passed to `services/crowd_service.py` or persisted in SQLite.

## 3. Career Survey & Optional Follow-Up

- The career calibration survey (`ui/tabs/radar.py`) stores occupational status, industry, experience tier, and confidence in local SQLite.
- Organization name and follow-up email are strictly optional and used only for 6-month transition outcome verification. Neither field is displayed in public dashboards or exported in Policy Briefs.

## 4. Publishing Safety Guardrails

- `require_review: true` is the enforced default in `config.yaml`. Automated forecasts are queued in `./pending/` for human sign-off rather than auto-published unconditionally.
- **No Fabrication Policy:** Unmapped emerging AI roles and uncovered industries (`Agriculture` in US JOLTS, unanchored roles in O\*NET) are explicitly flagged as `unmapped_emerging` / `not_covered` / `not_modelled` rather than imputed.
- **Commercial & Policy Disclaimer:** All forecasts and Policy Briefs are analytical scenario simulations — not financial, legal, career, or official government policy advice.
