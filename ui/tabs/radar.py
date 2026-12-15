"""Tab: radar."""
from __future__ import annotations

import streamlit as st
import pandas as pd
import plotly.express as px
import job_radar
import bls_verify
from datetime import datetime, timedelta, timezone
from schemas import JobFeedback
from ui.i18n import (
    EMPLOYMENT_STATUS_CODES,
    EXPERIENCE_LEVEL_CODES,
    INDUSTRY_CODES,
    employment_status_label,
    experience_level_label,
    filter_all_label,
    industry_label,
    job_category_label,
    job_description,
    job_title,
    lang,
    t,
)
from services.isco_crosswalk import (
    enrich_jobs_with_isco08,
    lookup_isco08,
    mohre_level_label,
    mohre_tier_label,
)
from services.policy_brief import (
    generate_policy_brief_csv,
    generate_policy_brief_markdown,
)
from services.uae_macro import load_uae_macro, summarize_by_d33_sector


def _risk_badge(imp_val: float) -> str:
    return t("risk_high") if imp_val < -0.3 else t("risk_moderate")


def _opp_badge(imp_val: float) -> str:
    return t("opp_growth") if imp_val >= 0.1 else t("opp_transform")


def _role_status(category: str) -> str:
    if category == "at_risk":
        return t("status_high_disp")
    if category == "transforming":
        return t("status_transforming")
    return t("status_emerging")


def _merge_transition_rows(paths: list[dict], job_by_id: dict[str, dict]) -> list[dict]:
    """Merge compute_transition_paths output with full KB rows for matrix cards."""
    merged: list[dict] = []
    for p in paths:
        base = job_by_id.get(p["id"], p)
        row = base.copy()
        row["transition_score"] = p.get("transition_score", 0.0)
        row["retrain_months"] = p.get("retrain_months", row.get("retrain_months", 0))
        merged.append(row)
    return merged


def render(scenario_input: dict, prior, job_radar_cfg: dict):
    st.subheader(t("radar_title"))
    st.markdown(t("radar_intro"))

    # First-visit usage hint
    if not st.session_state.get("_radar_hint_dismissed"):
        col_hint, col_btn = st.columns([10, 2])
        with col_hint:
            st.caption(t("radar_usage_hint"))
        with col_btn:
            if st.button("✕", key="radar_hint_close", help=t("welcome_dismiss")):
                st.session_state["_radar_hint_dismissed"] = True
                st.rerun()

    # Load and score jobs
    kb_path = job_radar_cfg.get("kb_path", "data/jobs_kb.json")
    search_cfg = job_radar.resolve_search_config(job_radar_cfg)
    if search_cfg.get("embedder") == "sentence_transformers":
        active = job_radar.resolve_embedder(search_cfg)
        if not isinstance(active, job_radar.SentenceEmbedder):
            st.warning(t(
                "radar_embedder_fallback",
                reason=job_radar.embedder_fallback_reason() or "unknown",
            ))
    user_experience = st.session_state.get("radar_experience_level", "mid")
    user_retrain_cap = st.session_state.get("radar_max_retrain_months")
    all_jobs = job_radar.load_knowledge_base(kb_path)

    # Field-feedback calibration: blend real user-submitted outcomes into
    # displacement risk before scoring. No-op when there is no real data yet.
    empirical_data: dict = {}
    try:
        from services.job_market import (
            compute_field_calibration,
            merge_field_calibration_into_jobs,
        )

        empirical_data = job_radar.get_empirical_metrics(
            user_experience,
            job_radar_cfg=job_radar_cfg,
        )
        _field_recs = compute_field_calibration(all_jobs, empirical_data)
        if _field_recs:
            all_jobs = merge_field_calibration_into_jobs(all_jobs, _field_recs)
            total_responses = sum(
                empirical_data.get(jid, {}).get("n_responses", 0)
                for jid in _field_recs
            )
            st.info(
                t(
                    "radar_field_calibrated_badge",
                    n=len(_field_recs),
                    total=total_responses,
                )
            )
        else:
            _field_recs = {}
    except Exception:
        empirical_data = {}
        _field_recs = {}

    if not all_jobs:
        st.warning(t("radar_kb_missing"))
    else:
        # Score jobs based on scenario inputs
        scored_jobs = job_radar.compute_impact_scores(all_jobs, scenario_input)

        # ── Societal Workforce Resilience Overview (Dubai D33 × UAE MOHRE) ──
        cur_lang = lang()
        _align = "right" if cur_lang == "ar" else "left"
        uae_macro = load_uae_macro(refresh=False)
        enriched_scored = enrich_jobs_with_isco08(scored_jobs)
        d33_rows = summarize_by_d33_sector(scored_jobs, lang=cur_lang)
        at_risk_total = sum(1 for j in enriched_scored if j.get("category") == "at_risk")
        skilled_risk_total = sum(
            1 for j in enriched_scored
            if j.get("category") == "at_risk" and j.get("mohre_tier") == "skilled"
        )
        isco_mapped_total = sum(1 for j in enriched_scored if j.get("isco08_status") == "mapped")
        retrains_all = [
            min(float(tr["retrain_months"]) for tr in (j.get("transition_targets") or []) if tr.get("retrain_months") is not None)
            for j in enriched_scored
            if any(tr.get("retrain_months") is not None for tr in (j.get("transition_targets") or []))
        ]
        avg_retrain_all = f"{sum(retrains_all) / len(retrains_all):.1f}" if retrains_all else "—"

        with st.expander(f"🇦🇪 {t('soc_panel_title')}", expanded=True):
            st.caption(t("soc_panel_caption"))
            ind_map = uae_macro.get("indicators") or {}
            if ind_map:
                gdp = ind_map.get("NY.GDP.MKTP.KD.ZG", {})
                unemp = ind_map.get("SL.UEM.TOTL.ZS", {})
                lfp = ind_map.get("SL.TLF.CACT.ZS", {})
                srv = ind_map.get("SL.SRV.EMPL.ZS", {})
                st.markdown(t(
                    "soc_uae_macro_line",
                    gdp=gdp.get("value", "—"), gdp_yr=gdp.get("year", ""),
                    unemp=unemp.get("value", "—"), unemp_yr=unemp.get("year", ""),
                    lfp=lfp.get("value", "—"), lfp_yr=lfp.get("year", ""),
                    srv=srv.get("value", "—"), srv_yr=srv.get("year", ""),
                ))

            k1, k2, k3, k4 = st.columns(4)
            with k1:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-value">{at_risk_total}</div>'
                    f'<div class="metric-label">{t("soc_kpi_at_risk")}</div></div>',
                    unsafe_allow_html=True,
                )
            with k2:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-value">{skilled_risk_total}</div>'
                    f'<div class="metric-label">{t("soc_kpi_skilled_risk")}</div></div>',
                    unsafe_allow_html=True,
                )
            with k3:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-value">{avg_retrain_all}</div>'
                    f'<div class="metric-label">{t("soc_kpi_avg_retrain")}</div></div>',
                    unsafe_allow_html=True,
                )
            with k4:
                st.markdown(
                    f'<div class="metric-card"><div class="metric-value">{isco_mapped_total}/{len(enriched_scored)}</div>'
                    f'<div class="metric-label">{t("soc_kpi_isco_anchored")}</div></div>',
                    unsafe_allow_html=True,
                )

            if d33_rows:
                df_d33 = pd.DataFrame([{
                    "D33 Sector": r["d33_pillar"],
                    "Avg Displacement Risk (%)": round(r["avg_displacement_risk"] * 100, 1),
                    "Avg Impact": r["avg_impact_score"],
                    "Roles": r["occupation_count"],
                    "At-Risk": r["at_risk_count"],
                } for r in d33_rows])
                fig_d33 = px.bar(
                    df_d33.sort_values("Avg Displacement Risk (%)", ascending=True),
                    x="Avg Displacement Risk (%)",
                    y="D33 Sector",
                    orientation="h",
                    color="Avg Displacement Risk (%)",
                    title=t("soc_d33_chart_title"),
                    hover_data=["Roles", "At-Risk", "Avg Impact"],
                )
                fig_d33.update_layout(
                    yaxis=dict(title="", automargin=True),
                    xaxis=dict(automargin=True),
                    coloraxis_showscale=False,
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    font=dict(color="#c9d1d9"),
                    height=400,
                    margin=dict(l=10, r=20, t=45, b=20),
                )
                st.plotly_chart(fig_d33, width="stretch")

            dl1, dl2 = st.columns(2)
            with dl1:
                brief_md = generate_policy_brief_markdown(
                    scored_jobs, scenario_input, prior, uae_macro=uae_macro, lang=cur_lang,
                )
                st.download_button(
                    t("soc_export_md"),
                    data=brief_md,
                    file_name="dubai_uae_workforce_policy_brief.md",
                    mime="text/markdown",
                    key="download_policy_brief_md",
                )
            with dl2:
                brief_csv = generate_policy_brief_csv(scored_jobs)
                st.download_button(
                    t("soc_export_csv"),
                    data=brief_csv,
                    file_name="dubai_uae_isco08_workforce_matrix.csv",
                    mime="text/csv",
                    key="download_policy_brief_csv",
                )
        
        # Search & Filter Controls
        col_ctrl1, col_ctrl2 = st.columns([2, 1])
        with col_ctrl1:
            search_query = st.text_input(
                t("radar_search"),
                placeholder=t("radar_search_ph"),
            )

        with col_ctrl2:
            industry_options = ["All"] + sorted(list(set(j.get("industry") for j in all_jobs if j.get("industry"))))
            selected_industry = st.selectbox(
                t("radar_industry"),
                industry_options,
                format_func=lambda x: filter_all_label() if x == "All" else industry_label(x),
            )
            
        # Get hybrid score
        alpha = job_radar_cfg.get("alpha", 0.6)
        beta = job_radar_cfg.get("beta", 0.4)
        
        filtered_jobs = job_radar.filter_by_industry(scored_jobs, selected_industry)
        final_jobs = job_radar.get_hybrid_scores(
            filtered_jobs, search_query, alpha, beta, search_cfg=search_cfg,
        )

        anchor_job = None
        anchor_from_llm = False
        llm_generated_profile = None
        if search_query:
            best_sim, best_job = job_radar.find_best_match(
                search_query, final_jobs, search_cfg=search_cfg,
            )
            tier = job_radar.search_match_tier(best_sim, search_cfg)
            try:
                from services.job_query_agent.search_log import record_search_log

                record_search_log(
                    search_query,
                    tier=tier,
                    best_id=best_job.get("id") if best_job else None,
                    sim=best_sim,
                    industry=selected_industry if selected_industry != "All" else None,
                    source="radar",
                )
            except Exception:
                pass
            if tier == "none":
                with st.spinner(t("radar_llm_spin", q=search_query)):
                    llm_generated_profile = job_radar.generate_job_profile_via_llm(search_query)
                    if llm_generated_profile:
                        new_scored = job_radar.compute_impact_scores(
                            [llm_generated_profile], scenario_input,
                        )
                        new_hybrid = job_radar.get_hybrid_scores(
                            new_scored, search_query, alpha, beta, search_cfg=search_cfg,
                        )
                        if (
                            selected_industry == "All"
                            or llm_generated_profile.get("industry") == selected_industry
                        ):
                            final_jobs = new_hybrid + final_jobs
                        llm_generated_profile["title"] += " 🤖" + t("radar_ai_badge")
                        all_jobs.append(llm_generated_profile)
                        anchor_job = llm_generated_profile
                        anchor_from_llm = True
                        st.info(t(
                            "radar_llm_anchor_ok",
                            title=job_title(llm_generated_profile),
                            sim=best_sim,
                            q=search_query,
                        ))
                    else:
                        st.warning(t("radar_llm_fail"))
                        st.warning(t(
                            "radar_match_tier_none",
                            q=search_query,
                            sim=best_sim,
                        ))
            elif tier == "weak":
                anchor_job = best_job
                st.warning(t(
                    "radar_match_tier_weak",
                    title=job_title(best_job),
                    sim=best_sim,
                    q=search_query,
                ))
            else:
                anchor_job = best_job
                st.success(t(
                    "radar_match_tier_strong",
                    title=job_title(best_job),
                    sim=best_sim,
                    q=search_query,
                ))
            final_jobs.sort(
                key=lambda x: (
                    x.get("combined_similarity", 0.0),
                    x.get("hybrid_score", 0.0),
                ),
                reverse=True,
            )
        # 1. Split into At-Risk and Emerging Opportunities
        at_risk_list = [j for j in final_jobs if j.get("category") == "at_risk"]
        opportunity_list = [j for j in final_jobs if j.get("category") in ("emerging", "transforming")]
        
        # Sort lists: retrieval for at-risk; transition fit for opportunities when anchored (HR-12)
        job_by_id_all = {j["id"]: j for j in all_jobs}
        for j in final_jobs:
            job_by_id_all[j["id"]] = j
        if search_query:
            if anchor_job:
                st.caption(t("radar_search_retrieval_note"))
                st.caption(t("radar_anchor_auto", title=job_title(anchor_job)))
                transition_paths = job_radar.compute_transition_paths(
                    anchor_job,
                    all_jobs,
                    scenario_input,
                    top_k=5,
                    experience_level=user_experience,
                    max_retrain_months=user_retrain_cap,
                    job_radar_cfg=job_radar_cfg,
                )
                opportunity_list = _merge_transition_rows(transition_paths, job_by_id_all)
                # HR-12: at-risk sorted by weak text scores misleads (e.g. engineer → logistics).
                at_risk_list = []
            else:
                at_risk_list.sort(
                    key=lambda x: (
                        x.get("combined_similarity", 0.0),
                        x.get("hybrid_score", 0.0),
                    ),
                    reverse=True,
                )
                opportunity_list.sort(
                    key=lambda x: (
                        x.get("combined_similarity", 0.0),
                        x.get("hybrid_score", 0.0),
                    ),
                    reverse=True,
                )
        else:
            # Sort by absolute impact severity
            at_risk_list.sort(key=lambda x: x.get("impact_score", 0.0)) # most negative first
            opportunity_list.sort(key=lambda x: x.get("impact_score", 0.0), reverse=True) # most positive first

        # P2.1 — BLS verification badges (network-optional; returns {} if offline)
        bls_data = bls_verify.compare_kb_to_bls(all_jobs)

        st.markdown("---")
        st.subheader(t("radar_matrix"))

        col_risk, col_opp = st.columns(2)

        with col_risk:
            st.markdown(f"#### {t('radar_at_risk')}")
            if anchor_job and search_query:
                # Show the anchor job's own risk card so the user understands their role's status.
                aj = anchor_job
                aj_imp = aj.get("impact_score", 0.0)
                aj_cat = aj.get("category", "transforming")
                if aj_cat == "at_risk":
                    cat_color, cat_label = "#ff5555", t("status_high_disp")
                elif aj_cat == "transforming":
                    cat_color, cat_label = "#ffaa55", t("status_transforming")
                else:
                    cat_color, cat_label = "#55ff55", t("status_emerging")
                st.markdown(f"""
                <div class="metric-card" style="text-align: {_align}; margin-bottom: 0.8rem; border-color: #333a44; background: rgba(22,27,34,0.6);">
                    <div style="font-size:0.7rem;color:#8b949e !important;margin-bottom:0.3rem;">{t('radar_your_role')}</div>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h4 style="margin: 0; font-size: 1.1rem; color: #c9d1d9 !important;">{job_title(aj)}</h4>
                        <span style="font-weight: bold; color: {cat_color};">{cat_label}</span>
                    </div>
                    <p style="font-size: 0.9rem; margin: 0.4rem 0; color: #8b949e !important; line-height: 1.4;">{job_description(aj)}</p>
                    <div style="font-size: 0.8rem; color: #8b949e !important; padding-top: 0.3rem; border-top: 1px solid #30363d;">
                        <strong>{t('lbl_displacement')}:</strong> {aj.get('displacement_risk', 0.0) * 100:.0f}%
                        &nbsp;·&nbsp; <strong>{t('radar_impact_score')}:</strong> {aj_imp:+.2f}
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.caption(t("radar_matrix_at_risk_anchor_skip"))
            elif anchor_from_llm and search_query:
                st.caption(t("radar_matrix_at_risk_skipped"))
            elif not at_risk_list:
                st.write(t("radar_no_at_risk"))
            else:
                for j in at_risk_list[:5]:
                    imp_val = j["impact_score"]
                    color_style = "color: #ff5555;" if imp_val < -0.3 else "color: #ffaa55;"
                    rating_badge = _risk_badge(imp_val)
                    bls_info = bls_data.get(j.get("id", ""), {})
                    bls_badge = bls_info.get("badge", "")
                    bls_badge_html = f'<span style="font-size:0.75rem;margin-left:8px;">{bls_badge}</span>' if bls_badge else ""
                    title = job_title(j)
                    desc = job_description(j)
                    st.markdown(f"""
                    <div class="metric-card" style="text-align: {_align}; margin-bottom: 0.8rem; border-color: #442222; background: rgba(30, 15, 15, 0.4);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h4 style="margin: 0; font-size: 1.1rem; color: #ff8888 !important;">{title} <span style="font-size: 0.85rem; color: #8b949e !important;">({industry_label(j["industry"])})</span>{bls_badge_html}</h4>
                            <span style="font-weight: bold; {color_style}">{rating_badge} ({imp_val:.2f})</span>
                        </div>
                        <p style="font-size: 0.9rem; margin: 0.4rem 0; color: #c9d1d9 !important; line-height: 1.4;">{desc}</p>
                        <div style="font-size: 0.8rem; color: #8b949e !important; padding-top: 0.3rem; border-top: 1px solid #332222;">
                            <strong>{t("lbl_displacement")}:</strong> {j["displacement_risk"] * 100:.0f}%<br>
                            <strong>{t("lbl_skills")}:</strong> {", ".join(j["required_skills"])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                if len(at_risk_list) > 5:
                    with st.expander(t("radar_more_at_risk", n=len(at_risk_list) - 5)):
                        for j in at_risk_list[5:]:
                            imp_val = j["impact_score"]
                            color_style = "color: #ff5555;" if imp_val < -0.3 else "color: #ffaa55;"
                            rating_badge = _risk_badge(imp_val)
                            st.markdown(f"""
                            <div class="metric-card" style="text-align: {_align}; margin-bottom: 0.8rem; border-color: #30363d;">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <h5 style="margin: 0; color: #ff8888 !important;">{job_title(j)} ({industry_label(j["industry"])})</h5>
                                    <span style="font-weight: bold; {color_style}">{rating_badge} ({imp_val:.2f})</span>
                                </div>
                                <p style="font-size: 0.85rem; margin: 0.3rem 0; color: #c9d1d9 !important;">{job_description(j)}</p>
                            </div>
                            """, unsafe_allow_html=True)

        with col_opp:
            st.markdown(f"#### {t('radar_opportunity')}")
            if not opportunity_list:
                st.write(t("radar_no_opp"))
            else:
                for j in opportunity_list[:5]:
                    imp_val = j["impact_score"]
                    color_style = "color: #55ff55;" if imp_val > 0.5 else "color: #58a6ff;"
                    rating_badge = _opp_badge(imp_val)
                    is_ai = job_radar.is_ai_role(j)
                    ai_badge = t("badge_ai") if is_ai else t("badge_non_ai")
                    ai_color = "#bc8cff" if is_ai else "#3fb950"
                    ai_tag_html = f'<span style="font-size:0.65rem; border:1px solid {ai_color}; color:{ai_color} !important; padding:1px 6px; border-radius:10px; margin-left:6px;">{ai_badge}</span>'
                    st.markdown(f"""
                    <div class="metric-card" style="text-align: {_align}; margin-bottom: 0.8rem; border-color: #224422; background: rgba(15, 30, 15, 0.4);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <h4 style="margin: 0; font-size: 1.1rem; color: #88ff88 !important;">{job_title(j)} <span style="font-size: 0.85rem; color: #8b949e !important;">({industry_label(j["industry"])})</span>{ai_tag_html}</h4>
                            <span style="font-weight: bold; {color_style}">{rating_badge} ({'+' if imp_val >= 0 else ''}{imp_val:.2f})</span>
                        </div>
                        <p style="font-size: 0.9rem; margin: 0.4rem 0; color: #c9d1d9 !important; line-height: 1.4;">{job_description(j)}</p>
                        <div style="font-size: 0.8rem; color: #8b949e !important; padding-top: 0.3rem; border-top: 1px solid #223322;">
                            <strong>{t("lbl_category")}:</strong> {job_category_label(j["category"])}<br>
                            <strong>{t("lbl_skills")}:</strong> {", ".join(j["required_skills"])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                if len(opportunity_list) > 5:
                    with st.expander(t("radar_more_opp", n=len(opportunity_list) - 5)):
                        for j in opportunity_list[5:]:
                            imp_val = j["impact_score"]
                            color_style = "color: #55ff55;" if imp_val > 0.5 else "color: #58a6ff;"
                            rating_badge = _opp_badge(imp_val)
                            st.markdown(f"""
                            <div class="metric-card" style="text-align: {_align}; margin-bottom: 0.8rem; border-color: #30363d;">
                                <div style="display: flex; justify-content: space-between; align-items: center;">
                                    <h5 style="margin: 0; color: #88ff88 !important;">{job_title(j)} ({industry_label(j["industry"])})</h5>
                                    <span style="font-weight: bold; {color_style}">{rating_badge} ({'+' if imp_val >= 0 else ''}{imp_val:.2f})</span>
                                </div>
                                <p style="font-size: 0.85rem; margin: 0.3rem 0; color: #c9d1d9 !important;">{job_description(j)}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
        st.markdown("---")
        st.subheader(t("radar_transition"))
        st.markdown(t("radar_transition_help"))

        dropdown_jobs = sorted(all_jobs, key=lambda x: job_title(x))
        job_by_id = {j["id"]: j for j in dropdown_jobs}
        job_ids = [j["id"] for j in dropdown_jobs]

        default_idx = 0
        if anchor_job and anchor_job.get("id") in job_by_id:
            default_idx = job_ids.index(anchor_job["id"])

        selected_job_id = st.selectbox(
            t("radar_select_role"),
            job_ids,
            index=default_idx,
            format_func=lambda jid: job_title(job_by_id[jid])
            + " ("
            + industry_label(job_by_id[jid]["industry"])
            + ")",
        )

        current_job_id = selected_job_id
        current_job_obj = job_by_id[selected_job_id]

        if current_job_obj:
            # Display current job stats
            col_curr_lbl, col_curr_desc = st.columns([1, 3])
            with col_curr_lbl:
                status_color = "#ff5555" if current_job_obj["category"] == "at_risk" else ("#ffaa55" if current_job_obj["category"] == "transforming" else "#55ff55")
                status_label = _role_status(current_job_obj["category"])
                st.markdown(f"""
                <div style="background: rgba(22, 27, 34, 0.8); border: 1px solid #30363d; border-radius: 8px; padding: 1rem; text-align: center;">
                    <span style="font-size: 0.8rem; color: #8b949e !important;">{t("radar_role_class")}</span>
                    <h4 style="margin: 0.2rem 0; color: {status_color} !important;">{status_label}</h4>
                    <span style="font-size: 0.8rem; color: #8b949e !important;">{t("radar_baseline_growth")}: {current_job_obj.get("base_demand_trend", 0.0)*100:+.1f}%</span>
                </div>
                """, unsafe_allow_html=True)
            with col_curr_desc:
                st.markdown(f"**{t('radar_role_desc')}:** {job_description(current_job_obj)}")
                st.markdown(f"**{t('radar_skill_tags')}:** " + " ".join([f"`{s}`" for s in current_job_obj["required_skills"]]))

                isco_meta = lookup_isco08(current_job_obj.get("soc_code"))
                if isco_meta["isco08_status"] == "mapped":
                    lvl = isco_meta["mohre_skill_level"]
                    lvl_txt = mohre_level_label(lvl, lang=cur_lang)
                    tier_txt = mohre_tier_label(isco_meta["mohre_tier"], lang=cur_lang)
                    st.markdown(
                        f"**{t('soc_role_isco_lbl')}:** `ISCO-08 {isco_meta['isco08_code']}` "
                        f"({isco_meta['isco08_title']}) · {lvl_txt} · {tier_txt}"
                    )
                else:
                    st.markdown(f"**{t('soc_role_isco_lbl')}:** `{t('soc_role_unmapped')}`")

                try:
                    from services.labor_tightness import fetch_jolts, industry_tightness
                    from services.occupation_graph import entry_competition

                    tightness_by_ind = industry_tightness(fetch_jolts(allow_live=False))
                    ind_t = tightness_by_ind.get(current_job_obj.get("industry", ""))
                    if ind_t and ind_t.covered:
                        st.caption(
                            f"**{t('soc_role_tightness_lbl')}:** `{ind_t.verdict}` "
                            f"(openings {ind_t.openings_rate:.1f}%, quits {ind_t.quits_rate:.1f}%, "
                            f"JOLTS {ind_t.jolts_label})"
                        )
                    elif ind_t:
                        st.caption(f"**{t('soc_role_tightness_lbl')}:** `{ind_t.verdict}` ({ind_t.jolts_label})")

                    comp_rows = entry_competition(all_jobs, tightness=tightness_by_ind)
                    comp = next((c for c in comp_rows if c.job_id == current_job_obj["id"]), None)
                    if comp:
                        if comp.verdict == "not_modelled":
                            st.caption(f"**{t('soc_role_competition_lbl')}:** `not_modelled` ({comp.reason})")
                        else:
                            st.caption(
                                f"**{t('soc_role_competition_lbl')}:** `{comp.verdict}` "
                                f"(ratio {comp.competition_ratio:.1f} adjacent workers/opening across {comp.feeder_count} O*NET feeders)"
                            )
                except Exception:
                    pass
                
            # Transition paths derived live from skill-vector distance,
            # risk reduction and scenario demand (not a static KB list).
            transitions = job_radar.compute_transition_paths(
                current_job_obj,
                all_jobs,
                scenario_input,
                top_k=3,
                experience_level=user_experience,
                max_retrain_months=user_retrain_cap,
                job_radar_cfg=job_radar_cfg,
            )
            
            # Empirical metrics for the selected job (reuse the calibration query)
            job_emp = empirical_data.get(current_job_obj["title"])
            
            if job_emp:
                targets = ', '.join([f"<code>{x}</code>" for x in job_emp['top_empirical_targets']]) or t("radar_emp_none")
                st.markdown(f"""
                <div style="background: rgba(188, 140, 255, 0.05); border-left: 4px solid #bc8cff; padding: 12px; margin: 1.2rem 0; border-radius: 4px;">
                    <h5 style="margin: 0; color: #bc8cff !important; font-size: 1.05rem;">{t("radar_empirical", n=job_emp['total_responses'])}</h5>
                    <p style="margin: 6px 0 0 0; font-size: 0.9rem; color: #c9d1d9 !important; line-height: 1.5;">
                        <strong>{t("radar_emp_disp")}:</strong> <span style="color: #ff5555; font-weight: bold;">{job_emp['empirical_displacement_rate']*100:.1f}%</span>
                        ({t("radar_theo_disp")}: {current_job_obj['displacement_risk']*100:.0f}%) <br>
                        <strong>{t("radar_emp_conf")}:</strong> <span style="color: #58a6ff; font-weight: bold;">{job_emp['average_confidence']*100:.1f}%</span> <br>
                        <strong>{t("radar_emp_targets")}:</strong> {targets}
                    </p>
                </div>
                """, unsafe_allow_html=True)

            # Transparency: show when field feedback actually moved the risk number.
            fc = current_job_obj.get("field_calibration")
            if fc:
                st.caption(t(
                    "radar_field_calibrated",
                    n=fc["n_responses"],
                    base=fc["displacement_risk_base"] * 100,
                    cal=fc["displacement_risk_calibrated"] * 100,
                ))

            st.markdown(f"<br><b>{t('radar_trans_paths')}:</b>", unsafe_allow_html=True)
            st.caption(t("radar_trans_method"))

            col_trans_cards = st.columns(3)
            for idx, tr in enumerate(transitions[:3]):
                with col_trans_cards[idx]:
                    demand = tr.get("demand_outlook", 0.0)
                    demand_color = "#55ff55" if demand > 0 else "#ff5555"
                    cat_badge = t("status_emerging") if tr["category"] == "emerging" else t("status_transforming")
                    ai_badge = t("badge_ai") if tr.get("is_ai") else t("badge_non_ai")
                    ai_color = "#bc8cff" if tr.get("is_ai") else "#3fb950"
                    tr_title = job_title(tr)
                    tr_desc = job_description(tr)

                    # Reasoning signals — all model-derived
                    cur_risk = (tr.get("current_displacement_risk") or 0.0) * 100
                    tgt_risk = (tr.get("target_displacement_risk") or 0.0) * 100
                    proximity = tr.get("skill_proximity", 0.0) * 100
                    rationale_bits = [t("rationale_skill_match", pct=proximity)]
                    if tgt_risk < cur_risk:
                        rationale_bits.append(t("rationale_low_risk", frm=cur_risk, to=tgt_risk))
                    rationale_bits.append(t("rationale_theory"))
                    rationale_html = "; ".join(rationale_bits)

                    bridge_skills = tr.get("skill_bridge_skills") or tr.get("required_skills_preview", [])
                    bridge_html = ", ".join(bridge_skills) if bridge_skills else "—"
                    match_pct = tr.get("transition_score", 0.0) * 100

                    risk_arrow = f"{cur_risk:.0f}% → {tgt_risk:.0f}%"
                    risk_arrow_color = "#3fb950" if tgt_risk < cur_risk else "#ffaa55"
                    st.markdown(f"""
                    <div class="metric-card" style="text-align: {_align}; height: 100%; border-color: #30363d;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                            <span style="font-size: 0.75rem; background: #1f2328; padding: 2px 6px; border-radius: 4px; color: #8b949e !important;">{cat_badge} · {industry_label(tr["industry"])}</span>
                            <span style="font-size: 0.85rem; font-weight: bold; color: #58a6ff !important;">{t("lbl_match_score")}: {match_pct:.0f}%</span>
                        </div>
                        <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 0.5rem;">
                            <span style="font-size: 0.7rem; background: rgba(255,255,255,0.05); border: 1px solid {ai_color}; color: {ai_color} !important; padding: 1px 6px; border-radius: 10px;">{ai_badge}</span>
                            <span style="font-size: 0.78rem; color: {risk_arrow_color} !important; font-weight: 600;">⚡ {t("lbl_displacement")}: {risk_arrow}</span>
                            <span style="font-size: 0.78rem; color: #bc8cff !important;">⏱ {tr["retrain_months"]} {t("lbl_months")}</span>
                        </div>
                        <h4 style="margin-top: 0; color: #58a6ff !important; font-size: 1.1rem;">{tr_title}</h4>
                        <p style="font-size: 0.85rem; color: #c9d1d9 !important; line-height: 1.4; min-height: 40px;">{tr_desc}</p>
                        <div style="background: rgba(88, 166, 255, 0.05); border-left: 3px solid #58a6ff; padding: 8px 10px; margin-bottom: 0.6rem; font-size: 0.82rem; color: #f0f6fc !important; line-height: 1.5;">
                            <strong>{t("lbl_skill_bridge")}:</strong> {bridge_html}
                        </div>
                        <div style="font-size: 0.78rem; color: #8b949e !important; border-top: 1px solid #21262d; padding-top: 0.4rem;">
                            <span>{t("lbl_demand_outlook")}: <strong style="color: {demand_color};">{demand:+.2f}</strong></span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")
        st.subheader(t("radar_timeline"))
        st.markdown(t("radar_timeline_help"))

        timeline_data = job_radar.compute_timeline(scored_jobs, scenario_input.get("diffusion_years", 10.0))

        if timeline_data:
            df_timeline = pd.DataFrame([{
                "Job Title": job_title(row),
                "Projected Emergence Year": row["projected_emergence_year"],
                "Opportunity Score": max(0.01, row["impact_score"]),
                "Industry": industry_label(row["industry"]),
            } for row in timeline_data])
            
            # Scatter plot for timeline
            fig_timeline = px.scatter(
                df_timeline,
                x="Projected Emergence Year",
                y="Job Title",
                color="Industry",
                size="Opportunity Score",
                title=t("radar_timeline"),
                hover_data=["Projected Emergence Year", "Opportunity Score"],
                color_discrete_sequence=px.colors.qualitative.Safe
            )
            
            fig_timeline.update_layout(
                xaxis=dict(
                    title='Projected Emergence Year',
                    gridcolor='#21262d',
                    dtick=1,
                    tickformat="d"
                ),
                yaxis=dict(title='', gridcolor='#21262d'),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(color='#c9d1d9'),
                height=450,
                margin=dict(l=40, r=40, t=60, b=40)
            )
            st.plotly_chart(fig_timeline, width="stretch")
            
            st.caption(t("radar_timeline_note"))
        else:
            st.write(t("radar_timeline_empty"))

        st.markdown("---")
        st.subheader(t("radar_survey"))
        st.markdown(t("radar_survey_help"))

        none_lbl = t("filter_none")
        with st.form("job_feedback_form", clear_on_submit=True):
            col_f1, col_f2 = st.columns(2)
            # Map localized labels back to canonical English titles so saved
            # feedback keys match get_empirical_metrics() (which groups by title).
            title_by_label = {}
            for j in all_jobs:
                title_by_label.setdefault(job_title(j), j.get("title", job_title(j)))
            sorted_labels = sorted(title_by_label.keys())
            with col_f1:
                fb_job_label = st.selectbox(
                    t("radar_fb_job"),
                    sorted_labels,
                )
                fb_job = title_by_label[fb_job_label]
                fb_industry = st.selectbox(
                    t("radar_fb_industry"),
                    list(INDUSTRY_CODES),
                    format_func=industry_label,
                )
                fb_company = st.text_input(t("radar_fb_company"))
                fb_email = st.text_input(
                    t("radar_fb_email"),
                    placeholder="you@example.com",
                    help=t("radar_fb_email_help"),
                )
            with col_f2:
                fb_status = st.selectbox(
                    t("radar_fb_status"),
                    list(EMPLOYMENT_STATUS_CODES),
                    format_func=employment_status_label,
                )
                fb_experience = st.selectbox(
                    t("radar_fb_experience"),
                    list(EXPERIENCE_LEVEL_CODES),
                    format_func=experience_level_label,
                )
                fb_confidence = st.slider(
                    t("radar_fb_confidence"), min_value=0, max_value=100, value=50,
                ) / 100.0
                fb_target_label = st.selectbox(
                    t("radar_fb_target"),
                    [none_lbl] + sorted_labels,
                )
                fb_target = (
                    none_lbl if fb_target_label == none_lbl
                    else title_by_label[fb_target_label]
                )

            submit_btn = st.form_submit_button(t("radar_fb_submit"))
            if submit_btn:
                from datetime import timedelta
                import re
                email_val = fb_email.strip() if fb_email and re.match(r"[^@]+@[^@]+\.[^@]+", fb_email) else None
                feedback_obj = JobFeedback(
                    job_title=fb_job,
                    industry=fb_industry,
                    company=fb_company if fb_company else None,
                    status=fb_status,
                    confidence=fb_confidence,
                    experience_level=fb_experience,
                    transition_target=fb_target if fb_target != none_lbl else None,
                    email=email_val,
                    follow_up_due_at=datetime.now(timezone.utc) + timedelta(days=180) if email_val else None,
                )
                job_radar.save_job_feedback(feedback_obj)
                if email_val:
                    st.success(t("radar_fb_ok_email"))
                else:
                    st.success(t("radar_fb_ok"))

        st.markdown("---")
        with st.expander(t("radar_sources")):
            st.markdown(t("radar_sources_intro"))
            for j in all_jobs:
                st.markdown(f"**{job_title(j)} ({industry_label(j['industry'])}):**")
                for s in j.get("sources", []):
                    st.markdown(f"- {s}")
