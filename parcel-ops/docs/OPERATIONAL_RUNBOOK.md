# Operational runbook — currently NO-GO

## Current state
**NO-GO: research only.** The historical model did not beat the prevalence baseline on ranking in the later period; the score is poorly calibrated; and no intervention/cost effect has been measured. This runbook is a future gate checklist, not a deployment claim.

## Local reproducibility
1. Review the Olist CC BY-NC-SA 4.0 terms.
2. Create a clean Python 3.10+ environment and install `.[dev]`.
3. Download the source archive using the package CLI; keep raw data local.
4. Run `pytest -q`, `ruff check src tests`, `ruff format --check src tests`, then `python -m parcel_ops.run_pipeline`.
5. Inspect `reports/generated/data_quality.json`, `run_manifest.json`, `metrics.json`, monthly diagnostics and PNGs. Do not publish row-level holdout scores.
6. Preserve archive SHA, code commit, dependency environment, run timestamp and approved outputs.

## Gate checklist before any shadow use
- [ ] Legal confirms data rights and local-law basis; security/privacy approve purpose, access, retention and deletion.
- [ ] Operational owner validates actual decision time and that all features are available then.
- [ ] Define the complete outcome population, maturity window, censoring policy, and handling of undelivered/canceled orders.
- [ ] Obtain a genuinely independent current-market temporal dataset; pre-register split and metrics before opening holdout.
- [ ] Compare against simple operational rules and baseline; assess calibration, uncertainty, subgroup errors and capacity at top-K.
- [ ] Cost and efficacy inputs are sourced, signed, and sensitivity-tested; no proxy revenue is mislabeled as profit.
- [ ] Prospective controlled pilot protocol approved with primary outcome, guardrails, stopping rules and rollback.

## If a future pilot is approved
Run shadow mode first (no action based on model). Validate daily data freshness, schema and score distribution; human reviewer records whether each alert was actionable. Pilot only under approved randomization/rollout design. Monitor late rate, workload, customer complaints/refunds, seller/state disparities and intervention costs. Stop on data integrity failure, unacceptable subgroup harm, service deterioration, unapproved use, or capacity overrun. Retraining is not automatic; require new validation and sign-off.

## Incident / rollback
Disable scoring and return to current operations if input schema changes, source timestamps fail QA, score distributions drift materially, outcome data are delayed, or any guardrail is breached. Preserve audit logs without retaining unnecessary customer-level data. Name the operational and technical owners before any real rollout; none are assigned in this portfolio exercise.
