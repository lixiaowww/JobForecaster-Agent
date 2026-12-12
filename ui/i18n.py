"""Dashboard i18n — English default, Arabic (العربية) secondary, optional 中文."""
from __future__ import annotations

import os

LANG_KEY = "dashboard_lang"
DEFAULT_LANG = "en"

_STRINGS: dict[str, dict[str, str]] = {
    # ── chrome ──────────────────────────────────────────────────────────────
    "lang_label": {"en": "Language", "ar": "اللغة", "zh": "语言"},
    "lang_en": {"en": "English", "ar": "English", "zh": "English"},
    "lang_ar": {"en": "العربية", "ar": "العربية", "zh": "العربية"},
    "lang_zh": {"en": "中文", "ar": "中文", "zh": "中文"},
    "page_subtitle": {
        "en": "Autonomous Societal Workforce Resilience & AI-Economy Forecasting Agent (Dubai D33 × UAE MOHRE)",
        "ar": "وكيل التنبؤ الذاتي بمرونة القوى العاملة واقتصاد الذكاء الاصطناعي (أجندة دبي D33 × تصنيف MOHRE)",
        "zh": "自主 AI 社会劳动力韧性与经济预测智能体（迪拜 D33 × 阿联酋 MOHRE）",
    },
    "tab_radar": {"en": "Job Impact Radar", "ar": "رادار الوظائف المجتمعي", "zh": "岗位影响雷达"},
    "tab_accuracy": {"en": "Track Record", "ar": "سجل الدقة", "zh": "预测战绩"},
    "tab_benchmarks": {"en": "History: How AI Changed Jobs", "ar": "التاريخ: كيف غيّر الذكاء الاصطناعي الوظائف", "zh": "历史：AI 如何改变就业"},
    "tab_guard": {"en": "Scenario Advisor", "ar": "مستشار السيناريوهات", "zh": "情景顾问"},
    "tab_autonomy": {"en": "Agent Autonomy & Governance", "ar": "استقلالية الوكيل والحوكمة", "zh": "智能体自主性与治理"},
    "filter_all": {"en": "All", "ar": "الكل", "zh": "全部"},
    "filter_none": {"en": "None", "ar": "لا شيء", "zh": "无"},
    "gmm_spinner": {"en": "Computing GMM clustering…", "ar": "جارٍ حساب تجميع GMM…", "zh": "正在计算 GMM 聚类…"},

    # ── live proof strip ────────────────────────────────────────────────────
    "proof_live_preds": {"en": "Live Autonomous Forecasts", "ar": "التنبؤات الحية الذاتية", "zh": "实时自主预测数"},
    "proof_latest_cycle": {"en": "Latest Autonomous Cycle", "ar": "أحدث دورة ذاتية", "zh": "最新自主周期"},
    "proof_isco_coverage": {"en": "ISCO-08 / SOC Anchored", "ar": "مهن مرتبطة بـ ISCO-08", "zh": "ISCO-08 / SOC 锚定"},
    "proof_guardrail": {"en": "Human Review Gate", "ar": "بوابة المراجعة البشرية", "zh": "人工审核门控"},
    "proof_guardrail_on": {"en": "ON (Safety First)", "ar": "مفعّلة (الأمان أولاً)", "zh": "开启（安全优先）"},
    "proof_guardrail_off": {"en": "AUTO", "ar": "تلقائي", "zh": "自动"},

    # ── welcome banner ───────────────────────────────────────────────────────
    "welcome_banner": {
        "en": (
            "**Welcome to JobForecaster Agent** — an autonomous societal AI foresight system that "
            "issues falsifiable AI × workforce predictions, scores itself via Brier calibration, "
            "and maps occupational risk to **ILO ISCO-08**, **UAE MOHRE skill tiers**, and **Dubai D33 sectors**. "
            "**Start here:** adjust macro scenarios in the sidebar, explore sector exposure or export a "
            "**Societal Policy Brief** below."
        ),
        "ar": (
            "**مرحباً بكم في وكيل JobForecaster** — نظام استشراف مجتمعي ذاتي للذكاء الاصطناعي وسوق العمل، "
            "يُصدر تنبؤات قابلة للتفنيد، ويقيّم دقته ذاتياً عبر مقياس Brier، ويربط المخاطر المهنية بتصنيف "
            "**ISCO-08 الدولي** ومستويات مهارات **وزارة الموارد البشرية والتوطين (MOHRE)** وقطاعات **أجندة دبي D33**. "
            "**ابدأ من هنا:** اضبط السيناريو في الشريط الجانبي واستكشف تعرض القطاعات أو صدّر **موجز السياسات** أدناه."
        ),
        "zh": (
            "**欢迎使用 JobForecaster Agent** — 一个面向社会劳动力韧性的自主 AI 预测系统，"
            "生成可证伪预测并通过 Brier 分数诚实自评，同时将职业风险对齐至 **ILO ISCO-08**、**阿联酋 MOHRE 技能等级** 与 **迪拜 D33 重点产业**。"
        ),
    },
    "welcome_dismiss": {"en": "Got it, close this banner", "ar": "فهمت، إغلاق التنبيه", "zh": "已了解，关闭此提示"},

    # ── sidebar ─────────────────────────────────────────────────────────────
    "sidebar_framework": {"en": "Theoretical framework", "ar": "الإطار النظري", "zh": "理论框架"},
    "sidebar_framework_body": {
        "en": """**Economic theories**
* **Autor task model** — augmentation vs substitution
* **Jevons paradox** — demand elasticity
* **O-Ring theory** — task complementarity
* **Baumol cost disease** — absorbing sectors

**Math & AI**
* Bayesian GMM clustering · PCA · Mahalanobis OOD · LLM prompting""",
        "ar": """**النظريات الاقتصادية**
* **نموذج Autor للمهام** — التعزيز مقابل الاستبدال
* **مفارقة جيفونز** — مرونة الطلب
* **نظرية O-Ring** — تكامل المهام
* **مرض تكلفة باومول** — القطاعات المستوعبة للعمالة

**الرياضيات والذكاء الاصطناعي**
* تجميع GMM البايزي · تحليل PCA · كشف OOD بمسافة ماهالانوبيس""",
        "zh": """**经济理论**
* **Autor 任务模型** — 增强 vs 替代
* **杰文斯悖论** — 需求弹性
* **O-Ring 理论** — 任务互补性
* **鲍莫尔成本病** — 吸收型部门

**数学与 AI**
* 贝叶斯 GMM 聚类 · PCA · 马氏距离 OOD · LLM 结构化推理""",
    },
    "sidebar_presets": {"en": "AI scenario presets", "ar": "سيناريوهات الذكاء الاصطناعي", "zh": "AI 情景预设"},
    "sidebar_presets_help": {
        "en": "How will AI shape the future economy? Pick a preset or tune advanced variables below.",
        "ar": "كيف سيشكّل الذكاء الاصطناعي اقتصاد المستقبل؟ اختر سيناريو جاهزاً أو عدّل المتغيرات أدناه.",
        "zh": "AI 将如何重塑未来经济？选择预设情景，或在下方微调高级变量。",
    },
    "sidebar_preset_label": {"en": "Macro-economic scenario", "ar": "السيناريو الاقتصادي الكلي", "zh": "宏观经济情景"},
    "preset_baseline": {"en": "Baseline AI evolution", "ar": "التطور الأساسي للذكاء الاصطناعي", "zh": "基准 AI 演进"},
    "preset_agi": {"en": "AGI rapid emergence", "ar": "ظهور سريع للذكاء العام (AGI)", "zh": "AGI 快速涌现"},
    "preset_robotics": {"en": "Physical robotics era", "ar": "عصر الروبوتات المادية", "zh": "实体机器人时代"},
    "preset_winter": {"en": "AI winter / slow adoption", "ar": "تباطؤ تبني الذكاء الاصطناعي", "zh": "AI 寒冬 / 缓慢普及"},
    "preset_custom": {"en": "Custom configuration", "ar": "إعداد مخصص", "zh": "自定义配置"},
    "sidebar_advanced": {"en": "Advanced economic variables", "ar": "متغيرات اقتصادية متقدمة", "zh": "高级经济变量"},
    "sidebar_advanced_help": {"en": "Fine-tune underlying economic drivers.", "ar": "ضبط دقيق للمحركات الاقتصادية الأساسية.", "zh": "微调底层经济驱动因子。"},
    "sidebar_harness": {
        "en": """**Governance & calibration**
* Offline-first deterministic PCA/GMM
* Self-calibrating PatchClaim Brier gate
* Code-level PII redaction & audit log""",
        "ar": """**الحوكمة والمعايرة**
* خوارزميات PCA/GMM حتمية تعمل دون اتصال
* بوابة PatchClaim ذاتية المعايرة بـ Brier
* تنقية البيانات الشخصية وسجل تدقيق""",
        "zh": """**Harness 合规**
* 离线优先确定性 GMM/PCA
* PatchClaim Brier 自校准门控
* 代码级 PII 脱敏与审计日志""",
    },
    "sidebar_donation": {"en": "Support & donation", "ar": "الدعم", "zh": "支持项目"},
    "sidebar_donation_body": {
        "en": "If this dashboard is useful, consider supporting our work!",
        "ar": "إذا كانت هذه اللوحة مفيدة لك، يسعدنا دعمك!",
        "zh": "如果这个仪表盘对你有帮助，欢迎支持我们的工作！",
    },
    "sidebar_profile": {"en": "Reskilling planner lens", "ar": "عدسة تخطيط إعادة التأهيل", "zh": "再培训规划视角"},
    "sidebar_profile_help": {
        "en": "Tunes transition path ranking & retraining horizon tolerance (session only).",
        "ar": "يضبط ترتيب مسارات التحول والمدة القصوى لإعادة التأهيل (للجلسة الحالية فقط).",
        "zh": "个性化转型路径排序与可接受再培训时长（仅本会话）。",
    },
    "radar_profile_experience": {"en": "Workforce seniority tier", "ar": "مستوى الخبرة الوظيفية", "zh": "资历档位"},
    "radar_profile_retrain_cap": {
        "en": "Max retrain horizon (months)",
        "ar": "الحد الأقصى لإعادة التأهيل (أشهر)",
        "zh": "可接受的最长再培训（月）",
    },
    "exp_level_junior": {"en": "Early-career (0–3 years)", "ar": "مبتدئ (0–3 سنوات)", "zh": "初级（在岗 0–3 年）"},
    "exp_level_mid": {"en": "Mid-career (3–8 years)", "ar": "متوسط الخبرة (3–8 سنوات)", "zh": "中级（3–8 年）"},
    "exp_level_senior": {"en": "Senior (8+ years)", "ar": "خبير (8+ سنوات)", "zh": "高级（8 年以上）"},

    # ── economic variables ───────────────────────────────────────────────────
    "var_augmentation_ratio_label": {"en": "Augmentation ratio", "ar": "نسبة التعزيز البشري", "zh": "增强比例"},
    "var_augmentation_ratio_help": {
        "en": "How much AI assists workers (1.0) vs replaces them (0.0).",
        "ar": "مدى مساعدة الذكاء الاصطناعي للعاملين (1.0) مقابل استبدالهم (0.0).",
        "zh": "AI 辅助人类（1.0）还是替代人类（0.0）的程度。",
    },
    "var_demand_elasticity_label": {"en": "Demand elasticity", "ar": "مرونة الطلب", "zh": "需求弹性"},
    "var_demand_elasticity_help": {
        "en": "How much lower costs raise total demand (1.0 = strong Jevons effect).",
        "ar": "مدى زيادة الطلب الكلي عند انخفاض التكاليف (1.0 = أثر جيفونز قوي).",
        "zh": "成本下降带来需求增长的程度（1.0 = 强杰文斯效应）。",
    },
    "var_oring_leverage_label": {"en": "O-Ring leverage", "ar": "رافعة O-Ring", "zh": "O-Ring 杠杆"},
    "var_oring_leverage_help": {
        "en": "How costly a single human error is (1.0 = forces automation).",
        "ar": "تكلفة الخطأ البشري الواحد (1.0 = يدفع نحو الأتمتة الكاملة).",
        "zh": "单点人为失误的代价（1.0 = 倒逼自动化）。",
    },
    "var_skill_distance_label": {"en": "Skill distance", "ar": "المسافة المهارية", "zh": "技能距离"},
    "var_skill_distance_help": {
        "en": "Difficulty of retraining (1.0 = total reskilling).",
        "ar": "صعوبة إعادة التأهيل (1.0 = تحول مهاري كامل).",
        "zh": "再培训难度（1.0 = 几乎完全转岗）。",
    },
    "var_diffusion_years_label": {"en": "Diffusion years", "ar": "سنوات الانتشار", "zh": "扩散年限"},
    "var_diffusion_years_help": {
        "en": "Years until full industry adoption.",
        "ar": "عدد السنوات اللازمة للتبني الكامل في القطاع.",
        "zh": "技术在全行业普及所需年数。",
    },
    "var_absorbing_sector_label": {"en": "Absorbing sector", "ar": "قطاع مستوعب", "zh": "吸收型部门"},
    "var_absorbing_sector_help": {
        "en": "Can displaced workers move into service sectors?",
        "ar": "هل يمكن للعمالة المتأثرة الانتقال إلى قطاعات الخدمات؟",
        "zh": "失业劳动力能否转入服务业等部门？",
    },
    "var_productivity_capture_label": {"en": "Productivity capture", "ar": "حصة رأس المال من الإنتاجية", "zh": "生产率捕获"},
    "var_productivity_capture_help": {
        "en": "Share of gains kept by capital (1.0) vs labour (0.0).",
        "ar": "نسبة مكاسب الإنتاجية التي يحتفظ بها رأس المال (1.0) مقابل العمل (0.0).",
        "zh": "生产率收益归资本（1.0）还是劳动者（0.0）的比例。",
    },
    "var_task_frontier_open_label": {"en": "Task frontier open", "ar": "انفتاح مهام جديدة", "zh": "新任务前沿"},
    "var_task_frontier_open_help": {
        "en": "Does the technology create brand-new human tasks?",
        "ar": "هل تخلق التقنية مهاماً بشرية جديدة كلياً؟",
        "zh": "技术是否会创造全新的人类任务？",
    },

    # ── guard tab ───────────────────────────────────────────────────────────
    "guard_title": {"en": "Scenario Advisor", "ar": "مستشار السيناريوهات", "zh": "情景顾问"},
    "guard_intro": {
        "en": """**Is my scenario realistic?**
This page compares your sidebar settings against 19 documented historical transitions to tell you whether you are in familiar territory or extrapolating into the unknown.

* **Within historical range (blue):** similar transitions happened before — forecasts can draw on concrete analogies.
* **Outside historical range (red):** unprecedented territory — the system automatically widens its uncertainty intervals and warns you.""",
        "ar": """**هل السيناريو واقعي؟**
تقارن هذه الصفحة إعدادات الشريط الجانبي مع 19 تحولاً تقنياً تاريخياً موثقاً لمعرفة ما إذا كنا ضمن النطاق التاريخي أم نستقرئ المجهول.

* **ضمن النطاق التاريخي (أزرق):** حدثت تحولات مماثلة سابقاً ويمكن الاستناد إلى أمثلة تاريخية.
* **خارج النطاق التاريخي (أحمر):** مجال غير مسبوق — يوسّع النظام تلقائياً نطاقات عدم اليقين ويطلق تحذيراً.""",
        "zh": """**我的情景现实吗？**
本页将你的侧边栏设置与 19 个有文献记载的历史技术转型对比，判断你是否处于有据可查的范围内。

* **历史范围内（蓝色）：** 类似转型曾经发生过——预测可以参照具体历史案例。
* **历史范围外（红色）：** 前所未有的领域——系统会自动放宽不确定性区间并给出警告。""",
    },
    "guard_divergence": {"en": "Divergence index", "ar": "مؤشر الانحراف", "zh": "偏离指数"},
    "guard_threshold": {"en": "Safety threshold", "ar": "عتبة الأمان", "zh": "安全阈值"},
    "guard_gauge_title": {
        "en": "Scenario divergence (Mahalanobis distance)",
        "ar": "انحراف السيناريو (مسافة ماهالانوبيس)",
        "zh": "情景偏离（马氏距离）",
    },
    "guard_actions": {"en": "Safety correction actions", "ar": "إجراءات التصحيح الوقائية", "zh": "安全校正措施"},
    "guard_ood_status": {
        "en": "**Status: unprecedented scenario**\n\nIndex {d:.2f} exceeds safe threshold ({t:.2f}).",
        "ar": "**الحالة: سيناريو غير مسبوق**\n\nالمؤشر {d:.2f} يتجاوز عتبة الأمان ({t:.2f}).",
        "zh": "**状态：史无前例情景**\n\n指数 {d:.2f} 超过安全阈值（{t:.2f}）。",
    },
    "guard_ood_actions": {
        "en": """**Safety corrections activated:**
* Widen confidence intervals
* Reduce weight on historical analogies
* Flag forecasts as high-uncertainty""",
        "ar": """**تم تفعيل التصحيحات الوقائية:**
* توسيع فترات الثقة
* تقليل وزن القياسات التاريخية
* وسم التنبؤات كعالية عدم اليقين""",
        "zh": """**已启用安全校正：**
* 放宽置信区间
* 降低历史类比权重
* 标记为高不确定性预测""",
    },
    "guard_ok_status": {
        "en": "**Status: historically plausible**\n\nIndex {d:.2f} within safe envelope (limit {t:.2f}).",
        "ar": "**الحالة: معقول تاريخياً**\n\nالمؤشر {d:.2f} ضمن النطاق الآمن (الحد {t:.2f}).",
        "zh": "**状态：历史范围内合理**\n\n指数 {d:.2f} 处于安全包络内（上限 {t:.2f}）。",
    },
    "guard_ok_actions": {
        "en": """**Baseline settings applied:**
* Anchor on **{regime}** transition pattern
* Job multiplier **{mult:.2f}x**, lag **{lag:.1f} years**""",
        "ar": """**تم تطبيق إعدادات خط الأساس:**
* الارتكاز على نمط التحول **{regime}**
* مضاعف الوظائف **{mult:.2f}x**، وفترة التأخير **{lag:.1f} سنة**""",
        "zh": """**已应用基线设置：**
* 锚定 **{regime}** 转型模式
* 就业倍数 **{mult:.2f}x**，滞后 **{lag:.1f} 年**""",
    },
    "guard_emerging": {"en": "Simulated AI impact: emerging occupations", "ar": "محاكاة أثر الذكاء الاصطناعي: المهن الناشئة", "zh": "模拟 AI 影响：新兴职业"},
    "guard_emerging_info": {
        "en": "Occupation analysis lives on the **Societal Job Radar** tab.",
        "ar": "تحليل المهن ومسارات التحول متاح في تبويب **رادار الوظائف المجتمعي**.",
        "zh": "岗位分析与转型路径请见 **岗位预测雷达** 标签页。",
    },
    "guard_rules": {"en": "Case library conditional rules", "ar": "القواعد الشرطية لمكتبة الحالات", "zh": "案例库条件规则"},
    "guard_vector": {"en": "Scenario vector", "ar": "متجه السيناريو", "zh": "情景向量"},
    "guard_vector_help": {
        "en": "Adjust sidebar variables to see live vector updates.",
        "ar": "عدّل متغيرات الشريط الجانبي لتحديث المتجه فورياً.",
        "zh": "调整侧边栏变量可实时更新向量。",
    },

    # ── benchmarks tab ───────────────────────────────────────────────────────
    "bench_title": {"en": "Historical analogy & transition regimes", "ar": "القياس التاريخي وأنماط التحول", "zh": "历史类比与转型范式"},
    "bench_intro": {
        "en": """**What is this?**
Compare your AI scenario with **15+ historical tech transitions**.

* **Chart:** cases in PCA space; your scenario is the **red diamond**.
* **Axes:** complementarity (PCA1) · friction (PCA2) · demand expansion (PCA3)""",
        "ar": """**ما هذا؟**
قارن سيناريو الذكاء الاصطناعي الحالي مع **أكثر من 15 تحولاً تقنياً تاريخياً**.

* **المخطط:** الحالات التاريخية في فضاء PCA؛ ويمثل السيناريو الخاص بك **المعين الأحمر**.
* **المحاور:** التكاملية (PCA1) · الاحتكاك (PCA2) · توسع الطلب (PCA3)""",
        "zh": """**这是什么？**
将 AI 情景与 **15+ 次历史技术转型** 对比。

* **图表：** 案例分布于 PCA 空间；你的情景为 **红色菱形**。
* **三轴：** 互补性（PCA1）· 摩擦（PCA2）· 需求扩张（PCA3）""",
    },
    "bench_plot_label": {"en": "Visualization", "ar": "العرض المرئي", "zh": "可视化"},
    "bench_plot_3d": {"en": "3D PCA space", "ar": "فضاء PCA ثلاثي الأبعاد", "zh": "三维 PCA"},
    "bench_plot_2d": {"en": "2D projection (PCA1 vs PCA2)", "ar": "إسقاط ثنائي الأبعاد (PCA1 مقابل PCA2)", "zh": "二维投影（PCA1 vs PCA2）"},
    "bench_highlight": {"en": "Highlight historical case", "ar": "تمييز حالة تاريخية", "zh": "高亮历史案例"},
    "bench_sim_scenario": {"en": "Simulated AI scenario", "ar": "السيناريو المحاكى للذكاء الاصطناعي", "zh": "模拟 AI 情景"},
    "bench_regimes": {"en": "Job transition regimes", "ar": "أنماط تحول الوظائف", "zh": "就业转型范式"},
    "bench_confidence": {
        "en": "**Pattern match confidence:** `{p:.1f}%` *(target > 70%)*",
        "ar": "**ثقة مطابقة النمط:** `{p:.1f}%` *(الهدف > 70%)*",
        "zh": "**模式匹配置信度：** `{p:.1f}%` *（目标 > 70%）*",
    },
    "bench_regimes_tip": {
        "en": "Clusters group historical cases; table shows mean job multiplier and lag per pattern.",
        "ar": "تجمع العناقيد الحالات التاريخية؛ ويعرض الجدول متوسط مضاعف الوظائف وفترة التأخير لكل نمط.",
        "zh": "聚类将历史案例分组；表格展示各范式的平均就业倍数与转型滞后。",
    },
    "bench_library": {"en": "Historical cases library (N=15)", "ar": "مكتبة الحالات التاريخية (N=15)", "zh": "历史案例库（N=15）"},
    "bench_highlight_details": {"en": "Highlighted case details", "ar": "تفاصيل الحالة المميزة", "zh": "高亮案例详情"},

    # ── accuracy tab ─────────────────────────────────────────────────────────
    "acc_title": {"en": "Forecast accuracy tracker", "ar": "متتبع دقة التنبؤات", "zh": "预测准确度追踪"},
    "acc_intro": {
        "en": "Tracks AI forecasts vs real outcomes. **Curated benchmark** rows are verifiable historical demos; **Live LLM** rows come from the daily forecasting cron.",
        "ar": "يتتبع تنبؤات الذكاء الاصطناعي مقارنة بالنتائج الفعلية. تمثل **المعايير المرجعية** أمثلة تاريخية موثقة، بينما تأتي صفوف **Live LLM** من الدورة اليومية الذاتية.",
        "zh": "追踪 AI 预测与现实结果。**精选基准** 为可核查的历史演示；**Live LLM** 来自每日预测 cron。",
    },
    "acc_origin_note": {
        "en": "Two track records are shown separately so you can judge real agent performance without confusing it with curated demos.",
        "ar": "يتم عرض السجلين بشكل منفصل لتقييم الأداء الحقيقي للوكيل دون خلطه بالبيانات المرجعية.",
        "zh": "两类战绩分开展示，避免将真实 LLM 表现与精选演示数据混淆。",
    },
    "acc_seed_panel": {"en": "📚 Curated benchmark (seed)", "ar": "📚 المعايير المرجعية المنتقاة", "zh": "📚 精选基准（seed）"},
    "acc_live_panel": {"en": "🤖 Live LLM predictions", "ar": "🤖 تنبؤات الوكيل الحية", "zh": "🤖 Live LLM 预测"},
    "acc_seed_explain": {
        "en": "Hand-picked, source-backed predictions with known outcomes — used to demonstrate calibration honesty (includes deliberate misses).",
        "ar": "تنبؤات مدعومة بمصادر ذات نتائج معروفة — تُستخدم لإظهار نزاهة المعايرة.",
        "zh": "人工精选、有来源背书、结果已知的预测——用于展示诚实的校准能力（含故意 MISS）。",
    },
    "acc_live_explain": {
        "en": "Generated daily by autonomous LLM loop; outcomes resolve automatically when `resolution_date` passes. This is the agent's real public scoreboard.",
        "ar": "تُنشأ يومياً بواسطة حلقة التنبؤ الذاتية؛ وتُحسم النتائج تلقائياً عند حلول تاريخ التحقق.",
        "zh": "由自主 LLM 循环每日生成；到达 `resolution_date` 后自动判定。这是代理的真实公开战绩。",
    },
    "acc_upcoming_title": {"en": "Upcoming live resolutions", "ar": "التحققات القادمة للتنبؤات الحية", "zh": "即将判定的 Live 预测"},
    "acc_upcoming_intro": {
        "en": "These live predictions will be judged automatically on their resolution date — watch this list shrink as the loop closes.",
        "ar": "سيتم التحقق من هذه التنبؤات الحية تلقائياً في تاريخ الحسم المحدد مع إغلاق الحلقة.",
        "zh": "以下 Live 预测将在解析日自动判定——随着闭环运转，此列表会逐渐缩短。",
    },
    "acc_no_upcoming": {"en": "No open live predictions scheduled.", "ar": "لا توجد تنبؤات حية مجدولة حالياً.", "zh": "暂无待判定的 Live 预测。"},
    "col_origin": {"en": "Origin", "ar": "المصدر", "zh": "来源"},
    "col_days_left": {"en": "Days left", "ar": "الأيام المتبقية", "zh": "剩余天数"},
    "origin_seed": {"en": "Benchmark", "ar": "مرجعي", "zh": "基准"},
    "origin_live": {"en": "Live LLM", "ar": "حي (LLM)", "zh": "Live LLM"},
    "acc_total": {"en": "Total predictions", "ar": "إجمالي التنبؤات", "zh": "预测总数"},
    "acc_open": {"en": "Active / open", "ar": "نشط / مفتوح", "zh": "进行中"},
    "acc_resolved": {"en": "Resolved", "ar": "تم الحسم", "zh": "已解析"},
    "acc_brier": {"en": "Brier score", "ar": "درجة Brier", "zh": "Brier 分数"},
    "acc_brier_note": {
        "en": "Brier score: 0.0000 = perfect; 0.2500 ≈ random guessing at 50%.",
        "ar": "درجة Brier: 0.0000 = دقة تامة؛ 0.2500 ≈ تخمين عشوائي بنسبة 50%.",
        "zh": "Brier 分数：0.0000 = 完美；0.2500 ≈ 50% 随机猜测。",
    },
    "acc_brier_explain_title": {
        "en": "📖 What is a Brier score? (click to learn)",
        "ar": "📖 ما هي درجة Brier؟ (انقر للشرح)",
        "zh": "📖 什么是 Brier 分数？（点击了解）",
    },
    "acc_brier_explain_body": {
        "en": """A **Brier score** measures how accurate probability forecasts are — lower is better.

| Score | What it means |
|-------|---------------|
| **0.00** | Perfect: said 100% confident and was always right |
| **0.05** | Excellent: sharp and well-calibrated |
| **0.15** | Good: beats most human forecasters |
| **0.25** | Baseline: equivalent to always saying "50/50" |
| **1.00** | Worst possible: said 100% confident and was always wrong |

**Formula:** (confidence − outcome)² averaged over all resolved predictions.
The agent's goal is to stay well below 0.25 — the "coin-flip" baseline.""",
        "ar": """تقيس **درجة Brier** دقة التنبؤات الاحتمالية — والأقل هو الأفضل.

| الدرجة | الدلالة |
|-------|---------|
| **0.00** | مثالي: ثقة 100% وإصابة دائمة |
| **0.05** | ممتاز: حاد ومعايرة عالية |
| **0.15** | جيد: يتفوق على معظم المتنبئين البشر |
| **0.25** | خط الأساس: يعادل التخمين العشوائي 50/50 |
| **1.00** | الأسوأ: ثقة 100% وخطأ دائم |

**المعادلة:** متوسط (الثقة − النتيجة الفعلية)² لجميع التنبؤات المحسومة.""",
        "zh": """**Brier 分数** 衡量概率预测的准确性——越低越好。

| 分数 | 含义 |
|------|------|
| **0.00** | 完美：声称 100% 把握且每次都对 |
| **0.05** | 优秀：精准且校准良好 |
| **0.15** | 良好：超越大多数人类预测者 |
| **0.25** | 基准线：等同于永远说"各占 50%" |
| **1.00** | 最差：声称 100% 把握但每次都错 |

**公式：** 所有已解析预测的 (置信度 − 结果)² 均值。
目标是远低于 0.25（"硬币翻转"基准线）。""",
    },
    "acc_no_cal": {
        "en": "No calibration data yet. Resolved predictions are required.",
        "ar": "لا توجد بيانات معايرة بعد. يلزم وجود تنبؤات محسومة.",
        "zh": "暂无校准数据，需要已解析的预测。",
    },
    "acc_explore": {"en": "Explore predictions", "ar": "استكشاف التنبؤات", "zh": "浏览预测"},
    "acc_filter_cat": {"en": "Filter by category", "ar": "تصفية حسب الفئة", "zh": "按类别筛选"},
    "acc_active": {"en": "Active predictions ({n})", "ar": "التنبؤات النشطة ({n})", "zh": "进行中预测（{n}）"},
    "acc_resolved_list": {"en": "Resolved predictions ({n})", "ar": "التنبؤات المحسومة ({n})", "zh": "已解析预测（{n}）"},
    "acc_no_active": {"en": "No active predictions in this category.", "ar": "لا توجد تنبؤات نشطة في هذه الفئة.", "zh": "该类别无进行中预测。"},
    "acc_no_resolved": {"en": "No resolved predictions in this category.", "ar": "لا توجد تنبؤات محسومة في هذه الفئة.", "zh": "该类别无已解析预测。"},
    "acc_no_preds": {"en": "No predictions in the registry.", "ar": "لا توجد تنبؤات في السجل.", "zh": "注册表中无预测记录。"},
    "acc_download_title": {"en": "📥 Open data: prediction track record", "ar": "📥 بيانات مفتوحة: سجل التنبؤات", "zh": "📥 开放数据：预测战绩"},
    "acc_download_intro": {
        "en": "Download the full resolved-predictions dataset as CSV for independent analysis or replication.",
        "ar": "حمّل مجموعة بيانات التنبؤات المحسومة بصيغة CSV للتحليل المستقل والتحقق.",
        "zh": "以 CSV 格式下载全部已解析预测数据，供独立分析或复现使用。",
    },
    "acc_download_btn": {"en": "⬇ Download track_record.csv", "ar": "⬇ تحميل track_record.csv", "zh": "⬇ 下载 track_record.csv"},
    "acc_market_title": {"en": "Crowd consensus & prediction market", "ar": "إجماع الجمهور وسوق التنبؤات", "zh": "群体共识与预测市场"},
    "acc_market_intro": {
        "en": "Stake virtual points on open predictions. Leaderboard settles when outcomes resolve.",
        "ar": "راهن بنقاط افتراضية على التنبؤات المفتوحة وتتم التسوية عند ظهور النتائج.",
        "zh": "对开放预测下注虚拟积分；结果揭晓后结算排行榜。",
    },
    "acc_vote_title": {"en": "Submit your forecast vote", "ar": "أرسل تصويتك التنبؤي", "zh": "提交你的预测投票"},
    "acc_bettor": {"en": "Your forecaster name", "ar": "اسم المتنبئ", "zh": "你的预测昵称"},
    "acc_bettor_help": {"en": "Used for the leaderboard; can be anonymous.", "ar": "يُستخدم للوحة الصدارة ويمكن أن يكون مجهولاً.", "zh": "用于排行榜，可匿名。"},
    "acc_choose_pred": {"en": "Choose a forecast", "ar": "اختر تنبؤاً", "zh": "选择预测条目"},
    "acc_consensus": {"en": "Market consensus ({n} votes)", "ar": "إجماع السوق ({n} أصوات)", "zh": "市场共识（{n} 票）"},
    "acc_prob": {"en": "Your probability this happens", "ar": "احتمالية حدوث ذلك برأيك", "zh": "你认为发生的概率"},
    "acc_stake": {"en": "Stake (virtual points)", "ar": "النقاط المراهَن بها", "zh": "下注（虚拟积分）"},
    "acc_submit": {"en": "Submit vote", "ar": "إرسال التصويت", "zh": "提交投票"},
    "acc_vote_ok": {
        "en": "Vote submitted: {p:.0f}% probability, {s} points staked.",
        "ar": "تم إرسال التصويت: احتمال {p:.0f}%، {s} نقطة.",
        "zh": "投票已提交：概率 {p:.0f}%，下注 {s} 积分。",
    },
    "acc_leaderboard": {"en": "Leaderboard", "ar": "لوحة الصدارة", "zh": "排行榜"},
    "acc_lb_empty": {"en": "No settled predictions yet.", "ar": "لا توجد تنبؤات مسوّاة بعد.", "zh": "尚无已结算预测。"},
    "acc_no_bets": {"en": "No open predictions for betting.", "ar": "لا توجد تنبؤات مفتوحة حالياً.", "zh": "暂无可下注的开放预测。"},
    "acc_registry_err": {"en": "Error loading registry: {e}", "ar": "خطأ في تحميل السجل: {e}", "zh": "加载注册表失败：{e}"},
    "acc_market_err": {"en": "Market error: {e}", "ar": "خطأ في وحدة السوق: {e}", "zh": "市场模块错误：{e}"},

    # ── societal radar additions ─────────────────────────────────────────────
    "soc_panel_title": {
        "en": "Dubai D33 & UAE MOHRE Workforce Resilience Overview",
        "ar": "نظرة عامة على مرونة القوى العاملة (أجندة دبي D33 × تصنيف MOHRE)",
        "zh": "迪拜 D33 与阿联酋 MOHRE 劳动力韧性总览",
    },
    "soc_panel_caption": {
        "en": (
            "Aligns 92 occupations to **ILO ISCO-08**, **UAE MOHRE 9-level skill tiers**, and **Dubai D33 sectors**, "
            "paired with **World Bank / ILOSTAT (ARE)** macro indicators. Displacement & market tightness benchmarks "
            "are calibrated on **US BLS / O*NET** ground truth and labeled explicitly."
        ),
        "ar": (
            "يربط 92 مهنة بتصنيف **ISCO-08 الدولي** ومستويات المهارة التسعة لـ **MOHRE الإمارات** وقطاعات **دبي D33**، "
            "مع مؤشرات **البنك الدولي / ILOSTAT (ARE)**. معايير المخاطر والتزاحم معايرة على بيانات **BLS / O*NET الأمريكية** وموضحة بوضوح."
        ),
        "zh": "将 92 个职业对齐至 ILO ISCO-08、阿联酋 MOHRE 九级技能体系与迪拜 D33 重点产业，结合 World Bank ARE 宏观基线与 US BLS/O*NET 校准基准。",
    },
    "soc_kpi_at_risk": {"en": "High-Risk Roles", "ar": "مهن عالية المخاطر", "zh": "高风险职业数"},
    "soc_kpi_skilled_risk": {"en": "MOHRE Skilled Exposed (L1–L5)", "ar": "مهن مهارية متأثرة (MOHRE L1-L5)", "zh": "MOHRE 技能层受冲击（L1–L5）"},
    "soc_kpi_avg_retrain": {"en": "Avg Min Retrain (mo)", "ar": "متوسط مدة التأهيل (أشهر)", "zh": "平均最短再培训（月）"},
    "soc_kpi_isco_anchored": {"en": "ISCO-08 Anchored (+Emerging)", "ar": "مهن ISCO-08 (+أدوار ناشئة)", "zh": "ISCO-08 锚定（+新兴）"},
    "soc_d33_chart_title": {
        "en": "Average AI Displacement Risk by Dubai D33 Strategic Sector",
        "ar": "متوسط مخاطر الاستبدال بالذكاء الاصطناعي حسب قطاعات دبي D33",
        "zh": "按迪拜 D33 战略产业划分的平均 AI 替代风险",
    },
    "soc_export_md": {"en": "📄 Download Policy Brief (.md)", "ar": "📄 تحميل موجز السياسات (.md)", "zh": "📄 下载政策简报 (.md)"},
    "soc_export_csv": {"en": "📊 Download ISCO-08 Matrix (.csv)", "ar": "📊 تحميل مصفوفة ISCO-08 (.csv)", "zh": "📊 下载 ISCO-08 矩阵 (.csv)"},
    "soc_uae_macro_line": {
        "en": "**UAE Macro Baseline (World Bank / ILOSTAT `ARE`):** Real GDP Growth `{gdp}%` ({gdp_yr}) · Unemployment `{unemp}%` ({unemp_yr}) · Labor Participation `{lfp}%` ({lfp_yr}) · Services Employment `{srv}%` ({srv_yr})",
        "ar": "**خط الأساس للاقتصاد الإماراتي (البنك الدولي / ILOSTAT `ARE`):** نمو الناتج الحقيقي `{gdp}%` ({gdp_yr}) · البطالة `{unemp}%` ({unemp_yr}) · المشاركة `{lfp}%` ({lfp_yr}) · التوظيف بالخدمات `{srv}%` ({srv_yr})",
        "zh": "**阿联酋宏观基线（World Bank / ILOSTAT `ARE`）：** 实际 GDP 增速 `{gdp}%`（{gdp_yr}）· 失业率 `{unemp}%`（{unemp_yr}）· 劳动参与率 `{lfp}%`（{lfp_yr}）· 服务业就业占比 `{srv}%`（{srv_yr}）",
    },
    "soc_role_isco_lbl": {"en": "ISCO-08 & UAE MOHRE", "ar": "تصنيف ISCO-08 و MOHRE", "zh": "ISCO-08 与阿联酋 MOHRE"},
    "soc_role_unmapped": {"en": "Emerging AI Role (No ISCO-08 / SOC code yet)", "ar": "دور ذكاء اصطناعي ناشئ (غير مصنف بعد في ISCO-08)", "zh": "新兴 AI 职业（尚无 ISCO-08/SOC 编码）"},
    "soc_role_tightness_lbl": {"en": "Industry Tightness (US JOLTS Benchmark)", "ar": "ضيق السوق القطاعي (معيار JOLTS الأمريكي)", "zh": "行业紧俏度（美国 JOLTS 基准）"},
    "soc_role_competition_lbl": {"en": "Entry Competition (US O*NET Benchmark)", "ar": "منافسة الدخول المهني (معيار O*NET الأمريكي)", "zh": "入行竞争度（美国 O*NET 基准）"},

    # ── autonomy tab ─────────────────────────────────────────────────────────
    "auto_title": {"en": "Agent Autonomy, Self-Calibration & Governance", "ar": "استقلالية الوكيل والمعايرة الذاتية والحوكمة", "zh": "智能体自主性、自校准与治理"},
    "auto_intro": {
        "en": (
            "Live architectural proof that **JobForecaster Agent** is an autonomous closed-loop system — "
            "not a static dashboard. Every forecast and every self-authored KB mutation is dated, falsifiable, "
            "and graded against external reality."
        ),
        "ar": (
            "إثبات معماري حي على أن **JobForecaster Agent** وكيل ذكي مستقل ذو حلقة مغلقة وليس لوحة عرض ثابتة. "
            "كل تنبؤ وكل تعديل ذاتي على قاعدة المعرفة مؤرخ وقابل للتفنيد ويُقيّم مقابل الواقع الخارجي."
        ),
        "zh": "展示 JobForecaster Agent 作为闭环自主智能体的实时工程证据：每条预测与知识库自迭代补丁均带时间戳、可证伪，并接受外部事实的 Brier 评分。",
    },
    "auto_sec_loop": {"en": "1. Closed-Loop Autonomous Forecasting", "ar": "1. حلقة التنبؤ الذاتية المغلقة", "zh": "1. 闭环自主预测"},
    "auto_sec_claims": {"en": "2. Self-Mutating KB & Anti-Tautology PatchClaim Gate", "ar": "2. التحديث الذاتي لقاعدة المعرفة وبوابة PatchClaim", "zh": "2. 知识库自演化与 PatchClaim 门控"},
    "auto_sec_grounding": {"en": "3. Data Grounding & Dubai/UAE Localization Matrix", "ar": "3. مصفوفة البيانات والتوطين لدبي والإمارات", "zh": "3. 数据基线与迪拜/阿联酋本地化矩阵"},
    "auto_sec_interop": {"en": "4. Interoperability (MCP / REST API) & Privacy Guardrails", "ar": "4. قابلية التشغيل البيني (MCP / REST API) وضوابط الخصوصية", "zh": "4. 跨系统互操作（MCP / REST API）与隐私护栏"},
    "auto_provenance_lbl": {"en": "Provenance Ledger Writes", "ar": "سجلات التدقيق الموثقة", "zh": "溯源账本写入数"},
    "auto_claims_total_lbl": {"en": "PatchClaims Staked", "ar": "مطالبات PatchClaim المودعة", "zh": "PatchClaim 质押数"},
    "auto_claims_brier_lbl": {"en": "PatchClaim Mean Brier", "ar": "متوسط Brier للتعديلات", "zh": "PatchClaim 平均 Brier"},
    "auto_live_breakdown": {
        "en": "Live ledger status: {open} open · {resolved} resolved · {ambiguous} ambiguous",
        "ar": "حالة السجل الحي: {open} مفتوح · {resolved} محسوم · {ambiguous} غامض",
        "zh": "实时账本状态：{open} 进行中 · {resolved} 已判定 · {ambiguous} 存疑",
    },
    "auto_gate_status_lbl": {"en": "PatchClaim Gate", "ar": "بوابة PatchClaim", "zh": "PatchClaim 门控"},
    "auto_gate_active": {"en": "Active (Daily CI)", "ar": "مفعّلة (يومياً في CI)", "zh": "已启用（每日 CI）"},
    "auto_gate_paused": {"en": "Disabled", "ar": "معطّلة", "zh": "已关闭"},
    "auto_interop_body": {
        "en": (
            "- **MCP Server (`mcp_server.py`):** 5 read-only tools (`get_calibration_scoreboard`, "
            "`get_ood_assessment`, `search_jobs`, `list_open_predictions`, `get_uae_societal_overview`)\n"
            "- **REST API (`api_server.py`):** OpenAPI `/docs`, `/v1/scoreboard`, `/v1/ood`, "
            "`/v1/jobs/search`, `/v1/predictions/open`, `/v1/societal/uae`\n"
            "- **Privacy & PII Guardrails (`services/privacy.py`):** Automatic redaction of emails, "
            "Emirates IDs, SSNs, phone numbers, and URLs in `radar_search_log.jsonl`; salted HMAC-SHA256 "
            "anonymization for Telegram/Discord contributor IDs (`docs/PRIVACY.md`)."
        ),
        "ar": (
            "- **خادم MCP (`mcp_server.py`):** 5 أدوات للقراءة فقط (`get_calibration_scoreboard`، "
            "`get_ood_assessment`، `search_jobs`، `list_open_predictions`، `get_uae_societal_overview`)\n"
            "- **واجهة REST API (`api_server.py`):** توثيق OpenAPI في `/docs` ومسارات `/v1/scoreboard`، `/v1/ood`، "
            "`/v1/jobs/search`، `/v1/predictions/open`، `/v1/societal/uae`\n"
            "- **ضوابط الخصوصية وحماية البيانات (`services/privacy.py`):** تنقية تلقائية للبريد الإلكتروني، "
            "الهوية الإماراتية، أرقام الهواتف والروابط في `radar_search_log.jsonl`، وتعمية معرّفات المساهمين "
            "بـ HMAC-SHA256 (`docs/PRIVACY.md`)."
        ),
        "zh": (
            "- **MCP Server (`mcp_server.py`)：** 5 个只读工具（`get_calibration_scoreboard`、"
            "`get_ood_assessment`、`search_jobs`、`list_open_predictions`、`get_uae_societal_overview`）\n"
            "- **REST API (`api_server.py`)：** OpenAPI `/docs`，以及 `/v1/scoreboard`、`/v1/ood`、"
            "`/v1/jobs/search`、`/v1/predictions/open`、`/v1/societal/uae`\n"
            "- **隐私与 PII 护栏（`services/privacy.py`）：** 在 `radar_search_log.jsonl` 中自动脱敏邮箱、"
            "阿联酋身份证、SSN、电话与 URL；Telegram/Discord 贡献者 ID 经加盐 HMAC-SHA256 匿名化（`docs/PRIVACY.md`）。"
        ),
    },
    "auto_no_claims_yet": {
        "en": "No `PatchClaim` SQLite rows in this ephemeral runtime yet — the gate is active in `config.yaml` and scores live patches during daily CI cycles.",
        "ar": "لا توجد صفوف `PatchClaim` في هذه الجلسة المؤقتة بعد — البوابة مفعّلة في `config.yaml` وتقيّم التعديلات في الدورات اليومية.",
        "zh": "当前临时运行环境中尚无 `PatchClaim` 记录——门控已在 `config.yaml` 启用并随每日 CI 周期评分。",
    },

    # ── radar tab ────────────────────────────────────────────────────────────
    "radar_title": {"en": "Societal Job Impact Radar", "ar": "رادار التأثير الوظيفي المجتمعي", "zh": "岗位影响雷达"},
    "radar_usage_hint": {
        "en": "💡 **How to use:** Review the Dubai D33 / UAE MOHRE exposure overview above, search any occupation below, or export a Policy Brief. All transition paths are derived from 8-D skill vectors.",
        "ar": "💡 **طريقة الاستخدام:** استعرض نظرة دبي D33 و MOHRE أعلاه، أو ابحث عن أي مهنة أدناه، أو صدّر موجز السياسات. تُستنتج مسارات التحول من متجهات المهارات.",
        "zh": "💡 **使用方法：** 上方查看迪拜 D33 / 阿联酋 MOHRE 风险总览或导出政策简报，下方搜索岗位查看基于 8 维技能向量的转型路径。",
    },
    "radar_intro": {
        "en": """**Explore occupational resilience!** Search any job title to inspect ISCO-08 / MOHRE alignment, displacement risk, and reskilling pathways.

*Example: Credit Analyst, Software Engineer, Paralegal.*

*Technical: Hybrid RAG (structural economic filters + multilingual semantic embeddings).*""",
        "ar": """**استكشف مرونة المهن!** ابحث عن أي مسمى وظيفي لعرض تصنيف ISCO-08 و MOHRE ومخاطر الاستبدال ومسارات إعادة التأهيل.

*أمثلة: Credit Analyst، Software Engineer، Paralegal.*

*تقنياً: بحث هجين RAG (مرشحات اقتصادية مهيكلة + تضمينات دلالية متعددة اللغات).*""",
        "zh": """**欢迎！** 搜索岗位名称，查看替代风险、技能变化与转型路径。

*例如：金融分析师、软件工程师、报税员。*

*技术说明：轻量混合 RAG（结构化因果过滤 + 语义检索）。*""",
    },
    "radar_kb_missing": {
        "en": "Job knowledge base not loaded. Ensure `data/jobs_kb.json` exists.",
        "ar": "تعذر تحميل قاعدة بيانات المهن. تأكد من وجود `data/jobs_kb.json`.",
        "zh": "岗位知识库未加载，请确认 `data/jobs_kb.json` 存在。",
    },
    "radar_search": {"en": "Search jobs or skills", "ar": "ابحث عن وظيفة أو مهارة", "zh": "搜索岗位或技能"},
    "radar_search_ph": {"en": "e.g. financial analyst or compliance", "ar": "مثال: financial analyst أو compliance", "zh": "例如：财务流程优化"},
    "radar_industry": {"en": "Filter by industry", "ar": "تصفية حسب القطاع", "zh": "按行业筛选"},
    "radar_llm_spin": {"en": "Generating AI profile for '{q}'…", "ar": "جارٍ إنشاء ملف ذكاء اصطناعي لـ «{q}»…", "zh": "正在为「{q}」生成 AI 岗位画像…"},
    "radar_llm_ok": {"en": "New profile added: **{title}**", "ar": "تمت إضافة ملف جديد: **{title}**", "zh": "已添加新画像：**{title}**"},
    "radar_llm_fail": {"en": "Could not generate profile. Set `GROQ_API_KEY` or `ANTHROPIC_API_KEY`.", "ar": "تعذر إنشاء الملف. يرجى ضبط `GROQ_API_KEY` أو `ANTHROPIC_API_KEY`.", "zh": "无法生成画像，请配置 `GROQ_API_KEY` 或 `ANTHROPIC_API_KEY`。"},
    "radar_search_hit": {
        "en": "Strong match for «{q}»: **{title}** (relevance {sim:.2f}). Text-search match only — not a career recommendation.",
        "ar": "تطابق قوي لـ «{q}»: **{title}** (الصلة {sim:.2f}). مطابقة نصية فقط وليست توصية مهنية.",
        "zh": "与「{q}」高度匹配：**{title}**（相关度 {sim:.2f}）。仅为文本检索匹配，并非职业推荐。",
    },
    "radar_search_weak": {
        "en": "Weak match for «{q}» (relevance {sim:.2f} → **{title}**). Only part of your query matched the knowledge base.",
        "ar": "تطابق ضعيف لـ «{q}» (الصلة {sim:.2f} ← **{title}**). طابق جزء فقط من الاستعلام قاعدة المعرفة.",
        "zh": "与「{q}」弱匹配（相关度 {sim:.2f} → **{title}**）。查询仅部分命中知识库——下方结果为近似排序。",
    },
    "radar_match_tier_none": {
        "en": "No confident match for «{q}» (relevance {sim:.2f}). Trying AI profile generation or browse the matrix below.",
        "ar": "لا يوجد تطابق موثوق لـ «{q}» (الصلة {sim:.2f}). جارٍ محاولة التوليد الذكي أو تصفح المصفوفة أدناه.",
        "zh": "与「{q}」无可靠匹配（相关度 {sim:.2f}）。将尝试 AI 生成画像，或浏览下方岗位矩阵。",
    },
    "radar_llm_anchor_ok": {
        "en": "No KB match for «{q}» (relevance {sim:.2f}). Using AI-estimated anchor role **{title}** — opportunities below are ranked by **transition fit**, not text search.",
        "ar": "لا يوجد تطابق لـ «{q}» (الصلة {sim:.2f}). تم استخدام الدور المقدّر **{title}** — الفرص أدناه مرتبة حسب **ملاءمة التحول**.",
        "zh": "知识库无「{q}」可靠匹配（相关度 {sim:.2f}）。已用 AI 估算锚定岗位 **{title}**——下方机会列表按**转型契合度**排序，非文本搜索。",
    },
    "radar_matrix_at_risk_skipped": {
        "en": "At-risk column hidden for AI-estimated roles — KB search relevance would be misleading. See transition paths below.",
        "ar": "تم إخفاء عمود المخاطر للأدوار المقدّرة بالذكاء الاصطناعي — راجع مسارات التحول أدناه.",
        "zh": "AI 估算岗位不展示高风险列——知识库搜索相关度无意义。请查看下方转型路径。",
    },
    "radar_matrix_at_risk_anchor_skip": {
        "en": "At-risk column hidden — unrelated roles would appear here due to low text scores. See **Transition Paths** below.",
        "ar": "تم إخفاء عمود المخاطر لمنع ظهور أدوار غير مرتبطة. راجع **مسارات التحول** أدناه.",
        "zh": "已隐藏高风险列——文本相关度低的无关岗位会误导显示。请查看下方**转型路径**。",
    },
    "radar_your_role": {"en": "Selected anchor role", "ar": "الدور المرجعي المحدد", "zh": "您搜索的职位"},
    "radar_impact_score": {"en": "AI impact", "ar": "أثر الذكاء الاصطناعي", "zh": "AI 影响"},
    "radar_match_tier_weak": {
        "en": "Weak text match for «{q}»: **{title}** (relevance {sim:.2f}). Anchor role set below — career paths ranked by transition fit, not search text.",
        "ar": "تطابق نصي ضعيف لـ «{q}»: **{title}** (الصلة {sim:.2f}). تم تحديد الدور المرجعي أدناه وفق ملاءمة التحول.",
        "zh": "与「{q}」弱文本匹配：**{title}**（相关度 {sim:.2f}）。下方已设锚定岗位——职业路径按转型契合度排序，非搜索文本。",
    },
    "radar_match_tier_strong": {
        "en": "Strong text match for «{q}»: **{title}** (relevance {sim:.2f}). Text retrieval only — transition recommendations use skill fit below.",
        "ar": "تطابق نصي قوي لـ «{q}»: **{title}** (الصلة {sim:.2f}). توصيات التحول أدناه تعتمد على التوافق المهاري.",
        "zh": "与「{q}」强文本匹配：**{title}**（相关度 {sim:.2f}）。仅为文本检索——转型推荐见下方技能契合度排序。",
    },
    "radar_search_retrieval_note": {
        "en": "Opportunity list sorted by **transition fit** from the anchor role.",
        "ar": "قائمة الفرص مرتبة حسب **ملاءمة التحول** من الدور المرجعي.",
        "zh": "机会列表按锚定岗位的**转型契合度**排序。",
    },
    "radar_embedder_fallback": {
        "en": "Semantic search unavailable ({reason}) — using offline hashing embedder. Relevance scores will be lower.",
        "ar": "البحث الدلالي غير متاح ({reason}) — تم التبديل إلى التضمين المحلي دون اتصال.",
        "zh": "语义搜索不可用（{reason}）——已回退到离线 hashing 嵌入，相关度会偏低（例如 ~0.71 而非 ~0.85）。请重建 Space 镜像或安装 sentence-transformers。",
    },
    "radar_anchor_auto": {
        "en": "Search anchor: **{title}** — change via dropdown in Transition Paths.",
        "ar": "الدور المرجعي: **{title}** — يمكن تغييره من القائمة أدناه.",
        "zh": "搜索锚定：**{title}** — 可在「转型路径」下拉框中修改。",
    },
    "badge_ai": {"en": "AI-native", "ar": "متخصص بالذكاء الاصطناعي", "zh": "AI 原生"},
    "badge_non_ai": {"en": "Non-AI", "ar": "غير تقني بالذكاء الاصطناعي", "zh": "非 AI"},
    "lbl_skill_overlap": {"en": "Skill overlap", "ar": "تداخل المهارات", "zh": "技能重叠度"},
    "lbl_risk_change": {"en": "Displacement risk", "ar": "مخاطر الاستبدال", "zh": "替代风险"},
    "lbl_rationale": {"en": "Why this path", "ar": "سبب المسار", "zh": "推理依据"},
    "rationale_low_risk": {
        "en": "lower automation risk ({frm:.0f}%→{to:.0f}%)",
        "ar": "مخاطر أتمتة أقل ({frm:.0f}%←{to:.0f}%)",
        "zh": "自动化风险更低（{frm:.0f}%→{to:.0f}%）",
    },
    "rationale_skills": {"en": "{n} shared skill(s)", "ar": "{n} مهارات مشتركة", "zh": "{n} 项可迁移技能"},
    "rationale_theory": {
        "en": "Autor task model: redeploys human-complementary tasks",
        "ar": "نموذج Autor للمهام: إعادة توجيه نحو المهام المكملة للبشر",
        "zh": "Autor 任务模型：迁移至人类互补型任务",
    },
    "rationale_skill_match": {"en": "{pct:.0f}% skill-vector proximity", "ar": "تقارب متجه المهارات {pct:.0f}%", "zh": "技能向量贴近度 {pct:.0f}%"},
    "lbl_demand_outlook": {"en": "Demand outlook", "ar": "آفاق الطلب", "zh": "需求前景"},
    "lbl_match_score": {"en": "Match", "ar": "التوافق", "zh": "匹配度"},
    "radar_trans_method": {
        "en": "Paths are derived live from 8-D skill-vector distance, automation-risk reduction, and scenario demand — not a fixed list.",
        "ar": "تُشتق المسارات مباشرة من مسافة متجهات المهارات ثمانية الأبعاد وتقليل مخاطر الأتمتة والطلب في السيناريو.",
        "zh": "转型路径由 8 维技能向量距离、自动化风险下降与情景需求**实时推导**，并非固定清单。",
    },
    "radar_field_calibrated": {
        "en": "📊 Risk calibrated by {n} real field responses: {base:.0f}% → {cal:.0f}% (sample-size–weighted, bounded).",
        "ar": "📊 تمت معايرة المخاطر عبر {n} استجابة ميدانية: {base:.0f}% ← {cal:.0f}%.",
        "zh": "📊 风险已由 {n} 条真实现场反馈校准：{base:.0f}% → {cal:.0f}%（按样本量加权，且有上限约束）。",
    },
    "radar_field_calibrated_badge": {
        "en": "📊 {n} occupation(s) calibrated from real user feedback ({total} survey response(s)).",
        "ar": "📊 تمت معايرة {n} مهنة من التغذية الراجعة الفعلية ({total} استجابات).",
        "zh": "📊 {n} 个职业已根据真实用户反馈校准（共 {total} 条调研回复）。",
    },
    "radar_ai_badge": {"en": " (AI estimate)", "ar": " (تقدير ذكي)", "zh": "（AI 估算）"},
    "radar_matrix": {"en": "Occupation impact matrix", "ar": "مصفوفة الأثر المهني", "zh": "职业影响矩阵"},
    "radar_at_risk": {"en": "At-risk & transforming roles", "ar": "الأدوار المعرضة للمخاطر والمتحولة", "zh": "高风险与转型中岗位"},
    "radar_opportunity": {"en": "Emerging & high-opportunity roles", "ar": "الأدوار الناشئة وعالية الفرص", "zh": "新兴与高机会岗位"},
    "radar_no_at_risk": {"en": "No at-risk roles match filters.", "ar": "لا توجد أدوار معرضة للمخاطر تطابق التصفية.", "zh": "无符合筛选的高风险岗位。"},
    "radar_no_opp": {"en": "No opportunity roles match filters.", "ar": "لا توجد أدوار فرص تطابق التصفية.", "zh": "无符合筛选的机会型岗位。"},
    "radar_more_at_risk": {"en": "View {n} more at-risk roles", "ar": "عرض {n} أدوار إضافية عالية المخاطر", "zh": "查看更多 {n} 个高风险岗位"},
    "radar_more_opp": {"en": "View {n} more opportunity roles", "ar": "عرض {n} أدوار فرص إضافية", "zh": "查看更多 {n} 个机会型岗位"},
    "risk_high": {"en": "High risk", "ar": "مخاطر عالية", "zh": "高风险"},
    "risk_moderate": {"en": "Moderate risk", "ar": "مخاطر متوسطة", "zh": "中等风险"},
    "opp_growth": {"en": "Growth opp", "ar": "فرصة نمو", "zh": "增长机会"},
    "opp_transform": {"en": "Transforming", "ar": "قيد التحول", "zh": "转型中"},
    "lbl_displacement": {"en": "Displacement risk", "ar": "مخاطر الاستبدال", "zh": "替代风险"},
    "lbl_skills": {"en": "Key skills", "ar": "المهارات الرئيسية", "zh": "关键技能"},
    "lbl_category": {"en": "Role category", "ar": "فئة الدور", "zh": "岗位类别"},
    "radar_transition": {"en": "Reskilling & transition path explorer", "ar": "مستكشف مسارات إعادة التأهيل والتحول", "zh": "职业转型路径探索"},
    "radar_transition_help": {
        "en": "Pick an occupation to inspect its ISCO-08 / MOHRE tier, market benchmarks, and low-retraining transition paths.",
        "ar": "اختر مهنة لاستعراض تصنيف ISCO-08 و MOHRE ومعايير السوق ومسارات إعادة التأهيل منخفضة التكلفة.",
        "zh": "选择当前岗位，查看 ISCO-08/MOHRE 等级、市场基准与再培训成本较低的转型路径。",
    },
    "radar_select_role": {"en": "Select occupation to inspect", "ar": "اختر المهنة للفحص", "zh": "选择你当前的岗位"},
    "radar_role_class": {"en": "Role classification", "ar": "تصنيف الدور", "zh": "岗位分类"},
    "radar_baseline_growth": {"en": "Baseline growth", "ar": "النمو الأساسي", "zh": "基线需求趋势"},
    "radar_role_desc": {"en": "Role description", "ar": "وصف الدور", "zh": "岗位描述"},
    "radar_skill_tags": {"en": "Key skill tags", "ar": "وسوم المهارات", "zh": "技能标签"},
    "status_high_disp": {"en": "High displacement risk", "ar": "مخاطر استبدال عالية", "zh": "高替代风险"},
    "status_transforming": {"en": "Transforming", "ar": "قيد التحول", "zh": "转型中"},
    "status_emerging": {"en": "Emerging opportunity", "ar": "فرصة ناشئة", "zh": "新兴机会"},
    "radar_empirical": {"en": "Empirical crowd feedback (N = {n})", "ar": "التغذية الراجعة الميدانية (N = {n})", "zh": "群体实证反馈（N = {n}）"},
    "radar_emp_disp": {"en": "Empirical displacement", "ar": "الاستبدال الميداني", "zh": "实证替代率"},
    "radar_theo_disp": {"en": "Theoretical displacement", "ar": "الاستبدال النظري", "zh": "理论替代风险"},
    "radar_emp_conf": {"en": "Average worker confidence", "ar": "متوسط ثقة العاملين", "zh": "劳动者平均信心"},
    "radar_emp_targets": {"en": "Top crowd-reported targets", "ar": "أبرز المسارات المبلغ عنها", "zh": "群体报告的热门转型目标"},
    "radar_emp_none": {"en": "None reported yet", "ar": "لا توجد تقارير بعد", "zh": "暂无报告"},
    "radar_trans_paths": {"en": "Recommended transition paths", "ar": "مسارات التحول الموصى بها", "zh": "推荐转型路径"},
    "lbl_skill_bridge": {"en": "Skill bridge", "ar": "جسر المهارات", "zh": "技能桥梁"},
    "lbl_retrain": {"en": "Est. retraining", "ar": "إعادة التأهيل المقدرة", "zh": "预计再培训"},
    "lbl_months": {"en": "months", "ar": "أشهر", "zh": "个月"},
    "lbl_salary": {"en": "Salary", "ar": "الراتب", "zh": "薪资"},
    "radar_timeline": {"en": "Emerging occupations timeline", "ar": "الجدول الزمني للمهن الناشئة", "zh": "新兴职业时间线"},
    "radar_timeline_help": {"en": "Emergence years scale with sidebar **Diffusion years**.", "ar": "تتدرج سنوات الظهور مع **سنوات الانتشار** في الشريط الجانبي.", "zh": "涌现年份随侧边栏 **扩散年限** 动态缩放。"},
    "radar_timeline_empty": {"en": "No emerging roles for timeline.", "ar": "لا توجد أدوار ناشئة للجدول الزمني.", "zh": "暂无可用于时间线的新兴岗位。"},
    "radar_timeline_note": {"en": "Baseline diffusion = 10 years. Lower **Diffusion years** pulls emergence forward.", "ar": "خط الأساس للانتشار = 10 سنوات. تقليل السنوات يسرّع الظهور.", "zh": "基线扩散 10 年。降低 **扩散年限** 会提前涌现年份。"},
    "radar_survey": {"en": "Crowd-sourced workforce calibration survey", "ar": "استبيان معايرة القوى العاملة المجتمعي", "zh": "群体职业转型问卷"},
    "radar_survey_help": {"en": "Share anonymous status and transition goals to calibrate models. Optional 6-month follow-up.", "ar": "شارك الحالة المهنية وأهداف التحول بشكل مجهول لمعايرة النماذج.", "zh": "分享就业状态与转型目标以校准模型。可选 6 个月邮件回访。"},
    "radar_fb_job": {"en": "Occupation", "ar": "المهنة", "zh": "当前或最近岗位"},
    "radar_fb_industry": {"en": "Industry", "ar": "القطاع", "zh": "行业"},
    "radar_fb_company": {"en": "Organization (optional)", "ar": "المؤسسة (اختياري)", "zh": "公司（可选）"},
    "radar_fb_email": {"en": "Email for 6-month follow-up (optional)", "ar": "البريد الإلكتروني للمتابعة بعد 6 أشهر (اختياري)", "zh": "回访邮箱（可选）"},
    "radar_fb_email_help": {"en": "Used only to check transition outcome after 6 months. Never shared or sold.", "ar": "يُستخدم فقط للمتابعة بعد 6 أشهر ولا يُشارك أو يُباع.", "zh": "6 个月后询问转型结果，不会出售或共享。"},
    "radar_fb_status": {"en": "Employment status", "ar": "الحالة الوظيفية", "zh": "就业状态"},
    "radar_fb_experience": {"en": "Experience level", "ar": "مستوى الخبرة", "zh": "当前岗位从业资历"},
    "radar_fb_confidence": {"en": "Job security confidence (0–100)", "ar": "الثقة في الأمان الوظيفي (0–100)", "zh": "工作安全感（0–100）"},
    "radar_fb_target": {"en": "Target role if transitioning", "ar": "الدور المستهدف عند التحول", "zh": "转型目标岗位"},
    "radar_fb_submit": {"en": "Submit survey", "ar": "إرسال الاستبيان", "zh": "提交问卷"},
    "radar_fb_ok": {"en": "Thank you! Response recorded.", "ar": "شكراً لك! تم تسجيل الاستجابة.", "zh": "感谢提交！已记录你的反馈。"},
    "radar_fb_ok_email": {"en": "Thank you! We will follow up in 6 months.", "ar": "شكراً لك! سنتابع معك بعد 6 أشهر.", "zh": "感谢提交！我们将在 6 个月后回访。"},
    "radar_sources": {"en": "Data sources & citations", "ar": "مصادر البيانات والاستشهادات", "zh": "数据来源与引用（HR-7）"},
    "radar_sources_intro": {"en": "Occupation profiles reference authoritative labour-market research.", "ar": "تستند ملفات المهن إلى أبحاث سوق العمل المعتمدة.", "zh": "岗位画像引用权威劳动力市场研究来源。"},

    # ── industries ────────────────────────────────────────────────────────────
    "industry_agriculture": {"en": "Agriculture", "ar": "الزراعة والأمن الغذائي", "zh": "农业"},
    "industry_construction": {"en": "Construction", "ar": "البناء والبنية التحتية", "zh": "建筑业"},
    "industry_education": {"en": "Education", "ar": "التعليم وتنمية المهارات", "zh": "教育"},
    "industry_finance": {"en": "Finance", "ar": "المالية والتكنولوجيا المالية", "zh": "金融"},
    "industry_government": {"en": "Government", "ar": "الحكومة والقطاع العام", "zh": "政府/公共部门"},
    "industry_healthcare": {"en": "Healthcare", "ar": "الرعاية الصحية", "zh": "医疗健康"},
    "industry_hospitality": {"en": "Hospitality", "ar": "الضيافة والسياحة", "zh": "酒店餐饮/旅游"},
    "industry_legal": {"en": "Legal", "ar": "القانون والامتثال", "zh": "法律"},
    "industry_logistics": {"en": "Logistics", "ar": "اللوجستيات والتجارة", "zh": "物流"},
    "industry_manufacturing": {"en": "Manufacturing", "ar": "التصنيع المتقدم", "zh": "制造业"},
    "industry_media": {"en": "Media", "ar": "الإعلام والاقتصاد الإبداعي", "zh": "媒体"},
    "industry_retail": {"en": "Retail", "ar": "التجزئة والتجارة", "zh": "零售"},
    "industry_tech": {"en": "Tech", "ar": "التقنية والذكاء الاصطناعي", "zh": "科技"},

    # ── employment status ─────────────────────────────────────────────────────
    "emp_status_employed": {"en": "Employed", "ar": "على رأس العمل", "zh": "在职"},
    "emp_status_unemployed": {"en": "Unemployed", "ar": "باحث عن عمل", "zh": "失业"},
    "emp_status_transitioning": {"en": "Transitioning", "ar": "في مسار تحول مهني", "zh": "转型中"},

    # ── job role categories (KB) ──────────────────────────────────────────────
    "cat_at_risk": {"en": "At risk", "ar": "عالي المخاطر", "zh": "高风险"},
    "cat_emerging": {"en": "Emerging", "ar": "ناشئ", "zh": "新兴"},
    "cat_transforming": {"en": "Transforming", "ar": "قيد التحول", "zh": "转型中"},

    # ── prediction categories (registry) ────────────────────────────────────
    "pred_labor": {"en": "Labor", "ar": "العمل", "zh": "劳动力"},
    "pred_compute": {"en": "Compute", "ar": "الحوسبة", "zh": "算力"},
    "pred_macro": {"en": "Macro", "ar": "الاقتصاد الكلي", "zh": "宏观经济"},
    "pred_capital": {"en": "Capital", "ar": "رأس المال", "zh": "资本"},
    "pred_policy": {"en": "Policy", "ar": "السياسات", "zh": "政策"},
    "pred_general": {"en": "General", "ar": "عام", "zh": "综合"},

    # ── accuracy table columns ────────────────────────────────────────────────
    "col_id": {"en": "ID", "ar": "المعرّف", "zh": "ID"},
    "col_statement": {"en": "Statement", "ar": "نص التنبؤ", "zh": "预测陈述"},
    "col_category": {"en": "Category", "ar": "الفئة", "zh": "类别"},
    "col_confidence": {"en": "Confidence", "ar": "الثقة", "zh": "置信度"},
    "col_horizon": {"en": "Horizon", "ar": "الأفق الزمني", "zh": "时间窗口"},
    "col_resolution": {"en": "Resolution date", "ar": "تاريخ الحسم", "zh": "解析日期"},
    "col_outcome": {"en": "Outcome", "ar": "النتيجة", "zh": "结果"},
    "col_brier": {"en": "Brier", "ar": "Brier", "zh": "Brier"},
    "col_rationale": {"en": "Rationale", "ar": "مبرر الحكم", "zh": "判定理由"},
    "col_sources": {"en": "Source", "ar": "المصدر", "zh": "来源"},
    "col_sources_label": {"en": "View", "ar": "عرض", "zh": "查看"},
    "outcome_true": {"en": "TRUE", "ar": "صحيح", "zh": "成立"},
    "outcome_false": {"en": "FALSE", "ar": "غير صحيح", "zh": "不成立"},
}

_VARIABLES = (
    "augmentation_ratio",
    "demand_elasticity",
    "oring_leverage",
    "skill_distance",
    "diffusion_years",
    "absorbing_sector",
    "productivity_capture",
    "task_frontier_open",
)

INDUSTRY_CODES: tuple[str, ...] = (
    "Agriculture", "Construction", "Education", "Finance", "Government",
    "Healthcare", "Hospitality", "Legal", "Logistics", "Manufacturing",
    "Media", "Retail", "Tech",
)

EMPLOYMENT_STATUS_CODES: tuple[str, ...] = (
    "employed", "unemployed", "transitioning",
)

EXPERIENCE_LEVEL_CODES: tuple[str, ...] = ("junior", "mid", "senior")


def lang() -> str:
    import streamlit as st
    return st.session_state.get(LANG_KEY, DEFAULT_LANG)


def t(key: str, **kwargs) -> str:
    return _translate(lang(), key, **kwargs)


def _translate(code: str, key: str, **kwargs) -> str:
    entry = _STRINGS.get(key, {})
    text = entry.get(code, entry.get("en", key))
    return text.format(**kwargs) if kwargs else text


def init_language() -> None:
    import streamlit as st
    if LANG_KEY not in st.session_state:
        st.session_state[LANG_KEY] = DEFAULT_LANG


def visible_language_codes() -> tuple[str, ...]:
    """Return UI language codes: English + Arabic by default, optional Chinese via env."""
    if os.getenv("SHOW_ZH_LANGUAGE", "").strip().lower() in ("1", "true", "yes"):
        return ("en", "ar", "zh")
    return ("en", "ar")


def render_language_selector() -> None:
    import streamlit as st
    init_language()
    options = visible_language_codes()
    labels = {code: t(f"lang_{code}") for code in options}
    inv = {labels[c]: c for c in options}
    cur = lang()
    current_label = labels.get(cur, labels["en"])
    choice = st.sidebar.selectbox(
        t("lang_label"),
        list(inv.keys()),
        index=list(inv.keys()).index(current_label),
        key="lang_selector",
    )
    selected = inv[choice]
    if selected != st.session_state[LANG_KEY]:
        st.session_state[LANG_KEY] = selected
        st.rerun()


def var_label(name: str) -> str:
    return t(f"var_{name}_label")


def var_help(name: str) -> str:
    return t(f"var_{name}_help")


def job_title(job: dict) -> str:
    return _job_title_for(lang(), job)


def job_description(job: dict) -> str:
    return _job_description_for(lang(), job)


def _job_title_for(code: str, job: dict) -> str:
    if code == "zh" and job.get("title_zh"):
        return job["title_zh"]
    if code == "ar" and job.get("title_ar"):
        return job["title_ar"]
    return job.get("title", "")


def _job_description_for(code: str, job: dict) -> str:
    if code == "zh" and job.get("description_zh"):
        return job["description_zh"]
    if code == "ar" and job.get("description_ar"):
        return job["description_ar"]
    return job.get("description", "")


def filter_all_label() -> str:
    return t("filter_all")


def industry_label(name: str) -> str:
    return _industry_label_for(lang(), name)


def employment_status_label(code: str) -> str:
    key = f"emp_status_{code.lower()}"
    if key in _STRINGS:
        return _translate(lang(), key)
    return code


def experience_level_label(code: str) -> str:
    key = f"exp_level_{code.lower()}"
    if key in _STRINGS:
        return _translate(lang(), key)
    return code


def job_category_label(category: str) -> str:
    return _job_category_label_for(lang(), category)


def _industry_label_for(code: str, name: str) -> str:
    key = f"industry_{name.lower()}"
    if key in _STRINGS:
        return _translate(code, key)
    return name


def _job_category_label_for(code: str, category: str) -> str:
    key = f"cat_{category}"
    if key in _STRINGS:
        return _translate(code, key)
    return category.replace("_", " ").title()


def prediction_category_label(category: str) -> str:
    key = f"pred_{category}"
    if key in _STRINGS:
        return _translate(lang(), key)
    return category.replace("_", " ").title()
