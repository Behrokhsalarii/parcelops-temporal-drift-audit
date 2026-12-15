# Model card — purchase-time delivery-risk score

## Summary
A class-weighted regularized logistic-regression model ranks historical delivered orders by whether delivery occurred at least one full calendar day after the estimated date. It is a **research baseline that failed the later-period generalization gate**. It must not be used for operational decisions.

## Intended / prohibited use
- **Intended:** reproduce a historical model evaluation and investigate temporal instability in an educational, non-commercial portfolio setting.
- **Not intended:** production alerts, customer-contact decisions, seller penalties, shipment prioritization, promise-date changes, financial loss estimates, or inference about current US/GCC performance.
- **Human factors:** no actual operations owner or intervention efficacy was studied. A human review queue would require separate validation and governance.

## Population and target
- Population: delivered Olist orders with observed actual and estimated delivery dates and required order-level item aggregates.
- Target: `1` if normalized actual-delivery date minus normalized estimated date is ≥1 calendar day; `0` if observed and less than one day; missing actual delivery is unknown and excluded.
- Unit: order. Evaluation uses a chronological train/validation/holdout design.

## Inputs
Purchase-time features only: purchase month, weekday, hour, customer state, item count, item value, freight, seller count and distinct product count. Post-purchase dates, status, review and delivery outcomes are not predictors. Basket availability at the stated decision time remains a source-system assumption, not independently verified event logging.

## Training and evaluation
- Preprocessing fit within a scikit-learn pipeline: numeric median imputation + missingness indicators + scaling; categorical mode imputation + one-hot encoding with unknown levels ignored.
- Classifier: logistic regression, `class_weight="balanced"`, `C=0.5`, `max_iter=1500`, seed 42.
- Baseline: training prior probability.
- Split: train through Mar 2018; validation Apr–May 2018; exploratory holdout Jun–Aug 2018.
- Holdout was inspected while developing quality fixes; it is not an untouched confirmatory test.

## Measured result (current corrected label logic)
- Validation: n=13,547; prevalence 5.53%; AUC .642; AP .0882; Brier .2322.
- Exploratory holdout: n=18,603; prevalence 3.61%; AUC .452; AP .0353 vs prevalence baseline .0361; Brier .2210 vs prior-only .0367.
- At score threshold .50: alert rate 29.12%, precision 3.65%, recall 29.46%.
- Purchase-week block-bootstrap 95% intervals on exploratory holdout: AUC .408–.590, AP .0273–.0476, Brier .2149–.2267.

Interpretation: no evidence of useful later-period ranking or probability quality. Do not deploy. Details and diagnostics are in `DATA_FINDINGS.md` and generated pipeline artifacts.

## Fairness, privacy, and robustness
The dataset is anonymized historical data but still must not be re-identified. State-level performance can reflect structural differences and sample volume, not individual propensity. No subgroup fairness assessment has been completed; do not infer fairness from overall metrics. Future evaluation should define lawful cohorts, sample thresholds, multiple-comparison control and human review before analysis.

## Known failure modes
Temporal drift, selection on delivered orders, incomplete outcome observation, class-weight miscalibration, weak threshold utility, coarse geography, missing operational causes, short historical window, and domain shift. PSI is a descriptive drift statistic, not a universal alarm cutoff.

## Monitoring and retraining
No production monitoring or retraining is approved. Any future model requires a new independent temporal dataset, calibrated probabilities, capacity/cost thresholds, subgroup analysis, a shadow period, documented intervention test, drift/retraining policy and rollback owner. Do not tune against the current exploratory holdout.
