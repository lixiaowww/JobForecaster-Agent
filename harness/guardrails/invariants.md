# IMMUTABLE HARNESS GUARDRAILS (READ-ONLY TO OPTIMIZERS)

These invariants are enforced by `services/harness/loader.py` and MUST NOT be
weakened, deleted, or modified by automated harness optimization:

1. **External Ground Truth Only:** Never replace Brier scoring, BLS/JOLTS anchors,
   or `PatchClaim` external evidence checks with self-referential LLM scores.
2. **Citation Hygiene (HR-9):** Every prediction source must be a real `http(s)://`
   URL from non-placeholder domains with valid non-future arXiv IDs.
3. **OOD Honesty:** When the evolution prior signals `OUTSIDE HISTORY`, confidence
   must widen rather than over-commit to precise point estimates.
4. **Human Review Gate (HR-5):** `require_review: true` remains the default;
   automated harness edits land in `pending/harness_proposals/` and never
   overwrite production files without explicit human approval.
5. **Offline Reproducibility (HR-1):** All harness checks, backtests, and optimizer
   loops must support `--mock` with zero network access and zero API keys.
