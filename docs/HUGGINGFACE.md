# Interactive Dashboard Deployment Guide (Streamlit Cloud & Hugging Face Spaces)

Deploy the **JobForecaster Agent** interactive Streamlit dashboard (`dashboard.py` / `app.py`) using free hosting.

> **Important:** Hugging Face deprecated its native Streamlit SDK on 2025-04-30 ([Spaces changelog](https://huggingface.co/docs/hub/spaces-changelog)) and requires a PRO plan to create/update Docker Spaces on `cpu-basic`. Primary free interactive hosting runs on **Streamlit Community Cloud** (auto-deploying directly from `main`), while this repository retains full **Docker HF Space** compatibility via `Dockerfile` (`app_port: 8501`).

| Surface | Role |
|---|---|
| [GitHub Pages](https://lixiaowww.github.io/JobForecaster-Agent/) | Daily automated forecast reports & static feed |
| **[Streamlit Community Cloud](https://jobforecaster-agent.streamlit.app)** | Primary free interactive dashboard (auto-deploys from `main`) |
| **Hugging Face Spaces (Docker)** | Optional containerized mirror (`Dockerfile`, port `8501`) |

---

## Option A: Streamlit Community Cloud (Primary Free Hosting)

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. Select repository `lixiaowww/JobForecaster-Agent`, branch `main`, main file `dashboard.py`.
3. Add optional `GROQ_API_KEY` in App Settings → Secrets (without it, all offline analytics, Policy Briefs, ISCO-08/MOHRE views, and cached semantic search work normally; only live unknown-title LLM generation is disabled).
4. `requirements.txt` pins the CPU-only PyTorch wheel first so memory stays within the 1 GB Community Cloud limit, and `job_radar.py` gracefully falls back to offline hashing embeddings if memory pressure occurs.

---

## Option B: Hugging Face Spaces (Docker SDK)

### 1. Create a Docker Space

1. Open [huggingface.co/new-space](https://huggingface.co/new-space).
2. Configure:
   - **Space name:** `JobForecaster-Agent`
   - **SDK:** `Docker` (not Streamlit)
   - **Hardware:** `CPU basic` (or upgraded tier if required)
   - **Port:** `8501`

### 2. GitHub Actions Manual Sync (`.github/workflows/sync-hf-space.yml`)

1. Create a **Write** access token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens).
2. Add it to GitHub repo `lixiaowww/JobForecaster-Agent` → **Settings → Secrets and variables → Actions** as `HF_TOKEN`.
3. Trigger manually via **Actions → Sync to Hugging Face Space → Run workflow**, or push from a local CLI:

```bash
huggingface-cli login
git remote add hf https://huggingface.co/spaces/lixiaowww/JobForecaster-Agent
git push hf main --force
```

### 3. Repository Files for Docker Spaces

| File | Purpose |
|---|---|
| `Dockerfile` | Python 3.12 + CPU PyTorch + pre-cached MiniLM weights + Streamlit on port `8501` |
| `app.py` | Local `streamlit run app.py` compatibility wrapper (`import dashboard`) |
| `.dockerignore` | Excludes `.venv/`, `.env`, caches |
| `requirements.txt` | Core + `-r requirements-dashboard.txt` |

---

## Secrets Reference

| Secret | Where Created | Where Configured | Purpose |
|---|---|---|---|
| `HF_TOKEN` | Hugging Face Settings | GitHub Actions Secrets | Sync code to HF Space |
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com) | Streamlit Cloud / HF Space / GitHub Secrets | Live LLM forecasting & unknown-role expansion (`openai/gpt-oss-120b`) |

---

## Local Preview & Verification

```bash
# Local Streamlit (identical UI)
streamlit run app.py

# Local Docker verification (optional)
docker build -t jobforecaster .
docker run -p 8501:8501 jobforecaster
```

### Search Log Telemetry Ingestion (Query Agent)

Radar searches append anonymized, PII-redacted telemetry (`services/privacy.py:redact_pii`) to `data/radar_search_log.jsonl`. To merge exported logs back into the repository:

```bash
python run.py query-agent ingest-logs /path/to/export.jsonl
git add data/radar_search_log.jsonl && git commit -m "chore: merge redacted search log"
```

---

## Related Documentation

- [docs/DEPLOY.md](DEPLOY.md) — GitHub Pages daily automation
- [docs/PRIVACY.md](PRIVACY.md) — PII redaction & governance controls
- [Docker Spaces Documentation](https://huggingface.co/docs/hub/spaces-sdks-docker)
