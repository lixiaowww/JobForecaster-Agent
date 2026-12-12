"""Tab: autonomy — Agent Autonomy, Self-Calibration & Governance."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from services.dashboard_data import get_autonomy_summary
from services.uae_macro import load_uae_macro
from ui.i18n import lang, t


def render(scenario_input: dict, prior, job_radar_cfg: dict):
    del scenario_input, prior, job_radar_cfg  # tab reflects live agent state & config
    st.subheader(t("auto_title"))
    st.markdown(t("auto_intro"))

    summary = get_autonomy_summary()
    claims_sb = summary.get("claims_summary") or {}
    macro = load_uae_macro(refresh=False)

    # ── 1. Closed-Loop Autonomous Forecasting ────────────────────────────────
    st.markdown(f"### {t('auto_sec_loop')}")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(
            f'<div class="metric-card"><div class="metric-value">{summary["live_predictions_count"]}</div>'
            f'<div class="metric-label">{t("proof_live_preds")}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="metric-card"><div class="metric-value">{summary["latest_live_date"]}</div>'
            f'<div class="metric-label">{t("proof_latest_cycle")}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="metric-card"><div class="metric-value">{summary["isco_mapped_roles"]}/{summary["kb_total_roles"]}</div>'
            f'<div class="metric-label">{t("proof_isco_coverage")}</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        gate_txt = t("proof_guardrail_on") if summary["require_review"] else t("proof_guardrail_off")
        st.markdown(
            f'<div class="metric-card"><div class="metric-value" style="font-size:1.3rem;">{gate_txt}</div>'
            f'<div class="metric-label">{t("proof_guardrail")}</div></div>',
            unsafe_allow_html=True,
        )

    st.caption(t(
        "auto_live_breakdown",
        open=summary.get("live_open_count", 0),
        resolved=summary.get("live_resolved_count", 0),
        ambiguous=summary.get("live_ambiguous_count", 0),
    ))

    st.markdown("---")

    # ── 2. Self-Mutating KB & Anti-Tautology PatchClaim Gate ────────────────
    st.markdown(f"### {t('auto_sec_claims')}")
    mc1, mc2, mc3 = st.columns(3)
    with mc1:
        gate_lbl = t("auto_gate_active") if summary.get("claims_gate_enabled") else t("auto_gate_paused")
        st.metric(t("auto_gate_status_lbl"), gate_lbl)
    with mc2:
        total_claims = claims_sb.get("total", 0)
        st.metric(
            t("auto_claims_total_lbl"),
            str(total_claims) if total_claims else "CI-managed",
        )
    with mc3:
        brier_val = claims_sb.get("mean_brier")
        st.metric(
            t("auto_claims_brier_lbl"),
            f"{brier_val:.4f}" if brier_val is not None else "Pending horizon",
        )

    recent_claims = summary.get("recent_claims") or []
    if recent_claims:
        st.dataframe(pd.DataFrame(recent_claims), use_container_width=True, hide_index=True)
    else:
        st.info(t("auto_no_claims_yet"))

    st.markdown("---")

    # ── 3. Data Grounding & Dubai/UAE Localization Matrix ───────────────────
    st.markdown(f"### {t('auto_sec_grounding')}")
    grounding_rows = [
        {
            "Layer": "UAE Macroeconomic Baseline",
            "Source": macro.get("source", "World Bank / ILOSTAT (ARE)"),
            "Granularity": macro.get("granularity", "national_annual"),
            "Coverage": f"{len(macro.get('indicators') or {})} ARE indicators",
        },
        {
            "Layer": "Occupational Taxonomy & Skill Tiers",
            "Source": "ILO ISCO-08 + UAE MOHRE 9-Level Classification",
            "Granularity": "occupation (4-digit ISCO-08)",
            "Coverage": f"{summary['isco_mapped_roles']} mapped + {summary['emerging_unmapped_roles']} emerging unmapped",
        },
        {
            "Layer": "Dubai Sector Strategy Alignment",
            "Source": "Dubai Economic Agenda (D33) & UAE AI 2031",
            "Granularity": "sector (13 KB industries)",
            "Coverage": "100% of KB industries mapped",
        },
        {
            "Layer": "Market Tightness Benchmark (US)",
            "Source": "US BLS JOLTS (V/U, openings, quits, hires)",
            "Granularity": "industry (US NAICS supersector benchmark)",
            "Coverage": "12 covered industries; Agriculture not_covered",
        },
        {
            "Layer": "Entry Competition Benchmark (US)",
            "Source": "O*NET Related Occupations + BLS OES Employment",
            "Granularity": "occupation (US SOC feeder benchmark)",
            "Coverage": "61/92 modelled; 31 honest not_modelled",
        },
    ]
    st.dataframe(pd.DataFrame(grounding_rows), use_container_width=True, hide_index=True)

    ind_rows = []
    cur_lang = lang()
    for code, meta in (macro.get("indicators") or {}).items():
        ind_rows.append({
            "Indicator": meta.get("label_ar" if cur_lang == "ar" else "label_en", code),
            "Code": code,
            "Year": meta.get("year"),
            "Value": f"{meta.get('value')}{meta.get('unit', '')}",
            "Prev": f"{meta.get('prev_value')}{meta.get('unit', '')}" if meta.get("prev_value") is not None else "—",
        })
    if ind_rows:
        st.dataframe(pd.DataFrame(ind_rows), use_container_width=True, hide_index=True)

    st.markdown("---")

    # ── 4. Interoperability & Privacy Guardrails ────────────────────────────
    st.markdown(f"### {t('auto_sec_interop')}")
    st.markdown(t("auto_interop_body"))
