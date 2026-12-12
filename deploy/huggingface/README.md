---
title: JobForecaster Agent
emoji: 🔮
colorFrom: blue
colorTo: purple
sdk: docker
app_port: 8501
pinned: false
license: other
short_description: Societal AI workforce resilience & Dubai D33 / ISCO-08 forecasting dashboard
---

# JobForecaster Agent — Interactive Dashboard

Streamlit UI for **Societal Job Impact Radar** (Dubai D33 × UAE MOHRE × ILO ISCO-08), evolution benchmarks, calibration scoreboard, and agent autonomy proof.

> Static daily reports live on [GitHub Pages](https://lixiaowww.github.io/JobForecaster-Agent/).
> Primary free interactive hosting runs on Streamlit Community Cloud; this Space mirrors the Dockerized frontend.

## Tabs

- **Job Impact Radar** — Dubai D33 / UAE MOHRE resilience overview, hybrid RAG search, Policy Brief export
- **Track Record** — Brier scoreboard & calibration curve (seed vs 500+ live autonomous predictions)
- **History: How AI Changed Jobs** — evolution case library & PCA regimes
- **Scenario Advisor** — OOD / Mahalanobis plausibility guard
- **Agent Autonomy & Governance** — closed-loop proof, `PatchClaim` gate, data grounding & privacy controls

## Secrets (optional)

| Secret | Purpose |
|--------|---------|
| `GROQ_API_KEY` | LLM for unknown job title expansion (`openai/gpt-oss-120b`) |

Without `GROQ_API_KEY`, Radar, Policy Briefs, ISCO-08 mapping, and scenario sliders work fully offline.

## Disclaimer

Speculative forecasts — not financial, career, or official government policy advice. BUSL-1.1.
