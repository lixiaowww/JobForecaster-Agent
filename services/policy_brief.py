"""Societal Workforce Policy Brief & CSV matrix exporter (offline, pure)."""
from __future__ import annotations

import csv
import io
from datetime import datetime, timezone
from typing import Any

from services.isco_crosswalk import (
    enrich_jobs_with_isco08,
    mohre_level_label,
    summarize_by_mohre_level,
)
from services.uae_macro import (
    d33_pillar_for_industry,
    load_d33_sectors,
    load_uae_macro,
    summarize_by_d33_sector,
)


def _top_transition_summary(job: dict[str, Any]) -> tuple[str, int | str]:
    targets = [t for t in (job.get("transition_targets") or []) if isinstance(t, dict) and t.get("target_id")]
    if not targets:
        return ("—", "—")
    best = min(targets, key=lambda t: int(t.get("retrain_months") or 999))
    return (str(best["target_id"]), best.get("retrain_months", "—"))


def generate_policy_brief_markdown(
    scored_jobs: list[dict[str, Any]],
    scenario_input: dict[str, Any],
    prior: Any = None,
    *,
    uae_macro: dict[str, Any] | None = None,
    lang: str = "en",
) -> str:
    """Generate a structured Markdown policy brief for workforce & economic planners."""
    enriched = enrich_jobs_with_isco08(scored_jobs)
    macro = uae_macro or load_uae_macro(refresh=False)
    d33_sectors = load_d33_sectors()
    mohre_rows = summarize_by_mohre_level(enriched, lang=lang)
    d33_rows = summarize_by_d33_sector(enriched, lang=lang, sectors=d33_sectors)

    at_risk = [j for j in enriched if j.get("category") == "at_risk"]
    emerging = [j for j in enriched if j.get("category") == "emerging"]
    skilled_at_risk = [j for j in at_risk if j.get("mohre_tier") == "skilled"]
    mapped_count = sum(1 for j in enriched if j.get("isco08_status") == "mapped")
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    ood = getattr(prior, "current_scenario_ood", None) or {}
    nc = getattr(prior, "nearest_cluster", None)
    ood_line = "N/A"
    if ood:
        d = float(ood.get("min_mahalanobis", 0.0))
        thr = float(ood.get("threshold", 0.0))
        status = "OUTSIDE HISTORICAL ENVELOPE (High Uncertainty)" if ood.get("is_ood") else "Within Historical Envelope"
        regime = getattr(nc, "name", "N/A") if nc else "N/A"
        ood_line = f"{status} — Mahalanobis distance {d:.2f} vs threshold {thr:.2f}; nearest regime: {regime}"

    lines: list[str] = []
    if lang == "ar":
        lines.extend([
            "# موجز سياسات مرونة القوى العاملة في دبي والإمارات (JobForecaster Agent)",
            f"**تاريخ الإنشاء:** {ts}",
            "**المسار:** أفضل وكيل ذكاء اصطناعي مجتمعي (Best Societal AI Agent)",
            "",
            "## 1. الملخص التنفيذي وفحص معقولية السيناريو",
            f"- **إجمالي المهن المقيّمة:** {len(enriched)} ({mapped_count} مصنفة وفق ISCO-08 / MOHRE، و{len(enriched) - mapped_count} أدوار ذكاء اصطناعي ناشئة)",
            f"- **المهن عالية المخاطر:** {len(at_risk)} (منها {len(skilled_at_risk)} ضمن المستويات المهارية 1–5 في وزارة الموارد البشرية والتوطين)",
            f"- **الفرص والمهن الناشئة:** {len(emerging)}",
            f"- **حارس المعقولية (OOD):** {ood_line}",
            "",
            "## 2. خط الأساس للاقتصاد الكلي في الإمارات (البنك الدولي / ILOSTAT ARE)",
        ])
    else:
        lines.extend([
            "# Societal Workforce Resilience Policy Brief — Dubai & UAE Alignment",
            f"**Generated:** {ts}",
            "**Track:** Best Societal AI Agent (Workforce Policy & Reskilling Foresight)",
            "",
            "## 1. Executive Summary & Scenario Plausibility",
            f"- **Occupations evaluated:** {len(enriched)} ({mapped_count} anchored to ILO ISCO-08 & UAE MOHRE; {len(enriched) - mapped_count} unmapped emerging AI roles)",
            f"- **High displacement-risk occupations:** {len(at_risk)} ({len(skilled_at_risk)} in MOHRE Skilled Tiers Levels 1–5)",
            f"- **Emerging opportunity roles:** {len(emerging)}",
            f"- **Plausibility Guard (Mahalanobis OOD):** {ood_line}",
            f"- **Scenario inputs:** augmentation={scenario_input.get('augmentation_ratio', 0.5):.2f}, "
            f"demand_elasticity={scenario_input.get('demand_elasticity', 0.5):.2f}, "
            f"diffusion_years={scenario_input.get('diffusion_years', 10.0):.1f}",
            "",
            "## 2. UAE Macroeconomic Baseline (World Bank / ILOSTAT `ARE`)",
        ])

    for code, meta in (macro.get("indicators") or {}).items():
        lbl = meta.get("label_ar" if lang == "ar" else "label_en", code)
        lines.append(f"- **{lbl} (`{code}`):** {meta.get('value')}{meta.get('unit', '')} ({meta.get('year')})")

    lines.extend([
        "",
        "## 3. Exposure by UAE MOHRE Skill Level (ISCO-08 Aligned)"
        if lang != "ar"
        else "## 3. التعرض حسب مستويات المهارة لوزارة الموارد البشرية والتوطين (MOHRE / ISCO-08)",
        "",
        "| MOHRE Skill Level | Tier | Roles | At-Risk | Avg Risk | Avg Impact | Avg Min Retrain (mo) |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for row in mohre_rows:
        rt = row["avg_min_retrain_months"] if row["avg_min_retrain_months"] is not None else "—"
        lines.append(
            f"| {row['label']} | {row['mohre_tier']} | {row['occupation_count']} | "
            f"{row['at_risk_count']} | {row['avg_displacement_risk']*100:.0f}% | "
            f"{row['avg_impact_score']:+.2f} | {rt} |"
        )

    lines.extend([
        "",
        "## 4. Exposure by Dubai D33 Strategic Sector"
        if lang != "ar"
        else "## 4. التعرض حسب القطاعات الاستراتيجية لأجندة دبي الاقتصادية D33",
        "",
        "| D33 Strategic Pillar | Industry | Roles | At-Risk | MOHRE Skilled | Avg Risk | Avg Impact |",
        "|---|---|---:|---:|---:|---:|---:|",
    ])
    for row in d33_rows:
        lines.append(
            f"| {row['d33_pillar']} | {row['industry']} | {row['occupation_count']} | "
            f"{row['at_risk_count']} | {row['mohre_skilled_count']} | "
            f"{row['avg_displacement_risk']*100:.0f}% | {row['avg_impact_score']:+.2f} |"
        )

    top_risk = sorted(at_risk, key=lambda j: float(j.get("displacement_risk") or 0.0), reverse=True)[:10]
    lines.extend([
        "",
        "## 5. Priority Occupations for Workforce Reskilling"
        if lang != "ar"
        else "## 5. المهن ذات الأولوية لإعادة التأهيل المهني",
        "",
        "| Role | Industry | ISCO-08 | MOHRE Level | Displacement Risk | Top Curated Reskilling Target |",
        "|---|---|---|---|---:|---|",
    ])
    for j in top_risk:
        top_tgt, months = _top_transition_summary(j)
        isco = j.get("isco08_code") or "Emerging"
        lvl = f"L{j['mohre_skill_level']}" if j.get("mohre_skill_level") else "Unmapped"
        lines.append(
            f"| {j.get('title')} | {j.get('industry')} | {isco} | {lvl} | "
            f"{float(j.get('displacement_risk') or 0.0)*100:.0f}% | {top_tgt} ({months} mo) |"
        )

    lines.extend([
        "",
        "## 6. Methodology & Data Provenance Disclosure"
        if lang != "ar"
        else "## 6. الإفصاح عن المنهجية ومصادر البيانات",
        "- **Taxonomy & Regional Alignment:** Mapped to ILO ISCO-08 and UAE MOHRE 9-level skill classification, grouped by Dubai D33 strategic sectors.",
        "- **Macroeconomic Baseline:** World Bank Indicators API v2 / ILOSTAT (`ARE`, national annual granularity).",
        "- **Calibration Benchmark:** Displacement risk, JOLTS labor tightness, and O*NET entry competition are calibrated against US BLS OES/JOLTS & O*NET ground truth and explicitly labeled as US benchmarks rather than local Dubai vacancy counts.",
        "- **Disclaimer:** Speculative scenario modeling for policy and educational exploration — not official government policy or career advice.",
        "",
    ])
    return "\n".join(lines)


def generate_policy_brief_csv(scored_jobs: list[dict[str, Any]]) -> str:
    """Export scored KB occupations enriched with ISCO-08, MOHRE, and D33 columns."""
    enriched = enrich_jobs_with_isco08(scored_jobs)
    d33_sectors = load_d33_sectors()
    buf = io.StringIO()
    fieldnames = [
        "id",
        "title",
        "industry",
        "d33_pillar",
        "soc_code",
        "isco08_code",
        "isco08_title",
        "mohre_skill_level",
        "mohre_tier",
        "emiratisation_eligible",
        "category",
        "impact_score",
        "displacement_risk",
        "top_transition_target",
        "min_retrain_months",
    ]
    writer = csv.DictWriter(buf, fieldnames=fieldnames)
    writer.writeheader()
    for j in sorted(enriched, key=lambda x: float(x.get("displacement_risk") or 0.0), reverse=True):
        top_tgt, months = _top_transition_summary(j)
        writer.writerow({
            "id": j.get("id", ""),
            "title": j.get("title", ""),
            "industry": j.get("industry", ""),
            "d33_pillar": d33_pillar_for_industry(j.get("industry", ""), sectors=d33_sectors),
            "soc_code": j.get("soc_code") or "",
            "isco08_code": j.get("isco08_code") or "",
            "isco08_title": j.get("isco08_title") or "",
            "mohre_skill_level": j.get("mohre_skill_level") if j.get("mohre_skill_level") is not None else "",
            "mohre_tier": j.get("mohre_tier", ""),
            "emiratisation_eligible": j.get("emiratisation_eligible") if j.get("emiratisation_eligible") is not None else "",
            "category": j.get("category", ""),
            "impact_score": j.get("impact_score", ""),
            "displacement_risk": j.get("displacement_risk", ""),
            "top_transition_target": top_tgt,
            "min_retrain_months": months,
        })
    return buf.getvalue()
