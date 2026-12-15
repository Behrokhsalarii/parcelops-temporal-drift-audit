# Historical evaluation — measured results and no-go decision

**Run status:** pipeline executed against the downloaded Olist archive. Archive SHA-256: `967e41e04fc306fe604e2a693f488995a8b41e5047418f8a5c8e4abd6deca784` (44,717,580 bytes); Python 3.13.18, pandas 2.2.3, scikit-learn 1.6.1; 99,441 raw orders and 96,470 eligible delivered orders after excluding 8 delivered rows with unknown actual-delivery outcome. Full manifest is generated at `reports/generated/run_manifest.json`. Raw data and order-level scores are excluded from Git.

**Holdout status:** June–August 2018 has been inspected during quality iteration. It is exploratory, not an untouched confirmatory test. Do not tune to it or present it as an unbiased final estimate.

**License:** Olist's source page states CC BY-NC-SA 4.0. This is a non-commercial portfolio/education analysis. Verify terms before redistributing dataset-derived work or any commercial use.

## Decision
**Do not deploy the risk model.** It failed to generalize to the later historical period: ROC-AUC is below 0.5 and average precision is slightly below the prevalence-only ranking baseline. Its Brier score is far worse than the prior-only baseline, and at a 0.50 threshold it marks about 29% of eligible orders with very low precision. This is an empirical no-go finding, not a successful prediction claim.

## Primary results (corrected label logic)

| Partition | N | Late prevalence | ROC-AUC | Average precision | AP / prevalence | Brier | Alert rate @ .50 | Precision | Recall |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Validation (Apr–May 2018) | 13,547 | 5.53% | 0.642 | 0.0882 | 1.59× | 0.2322 | 33.41% | 9.21% | 55.67% |
| Exploratory holdout (Jun–Aug 2018) | 18,603 | 3.61% | 0.452 | 0.0353 | 0.98× | 0.2210 | 29.12% | 3.65% | 29.46% |
| Prior-only baseline, holdout | 18,603 | 3.61% | 0.500 (no ranking) | 0.0361 | 1.00× | 0.0367 | 0% at .50 | 0% | 0% |

Model holdout purchase-week block-bootstrap percentile intervals (300 replicates): AUC **0.408–0.590**, AP **0.0273–0.0476**, Brier **0.2149–0.2267**. They describe sampling variability within the observed period under this bootstrap scheme; they do not resolve temporal drift, selection, holdout exposure, or external validity.

## Temporal and operating diagnostics

The validation-minus-holdout late-rate point difference (holdout minus validation) is **−1.92 percentage points**, with an independent within-period purchase-week bootstrap interval **−4.60 to +0.53 points** (1,000 replicates). The interval includes zero, so these data do not establish a nonzero prevalence difference under this method. This test is descriptive, not causal.

Monthly exploratory holdout performance:

| Month | N | Late rate | ROC-AUC | AP | Brier |
|---|---:|---:|---:|---:|---:|
| Jun 2018 | 6,096 | 1.16% | 0.685 | 0.0244 | 0.2261 |
| Jul 2018 | 6,156 | 3.38% | 0.561 | 0.0461 | 0.2256 |
| Aug 2018 | 6,351 | 6.19% | 0.416 | 0.0513 | 0.2118 |

These per-month metrics are descriptive and were not separately optimized. The within-period score ranking worsens across the three months; no causal explanation is available.

At top 5% score capacity (931 of 18,603 orders), observed late rate is **4.30%** vs 3.61% overall and captures **5.95%** of late orders. At top 10%, the queue late rate is **3.39%** and captures **9.38%**—below the overall prevalence for the selected queue. This is not useful evidence for prioritization.

Feature-distribution PSI (train vs exploratory holdout) is highest for purchase month (**11.15**) and freight value (**0.309**); state PSI is 0.021. PSI is a descriptive heuristic with no universal threshold. Month differences are structurally expected from the chosen calendar windows and should not be interpreted as a standalone drift alarm. The high month PSI does, however, flag that the temporal feature distribution differs substantially by design.

## Data-quality findings and a corrected defect

The first execution exposed a material label bug: comparisons of missing delivery-date differences evaluated as false and were cast to “on-time.” The label builder now preserves unknown outcomes as nullable and excludes them from modeling. A regression test covers this edge case. After correction, 8 delivered rows with missing actual dates are excluded; eligible n is 96,470. Results above are from the corrected pipeline.

Further QA: no duplicate primary keys or orphan item rows in required source tables; 166 orders have carrier timestamp earlier than purchase and are flagged, not repaired or dropped. Raw missing actual-delivery timestamps total 2,965 across all statuses; only the eight delivered rows with missing outcomes affect this conditional model population.

## Interpretation and limits

- Weighted logistic scores are not calibrated probabilities; Brier performance is poor. Never describe the risk score as a true probability.
- The model is evaluated only for observed delivered orders. Canceled, unavailable, in-process and otherwise undelivered orders are not classified as on-time; the target is not all-order service failure.
- A strong validation result did not persist in later months. Do not tune against the exposed holdout to manufacture a better score.
- PSI and monthly differences are exploratory; no mechanism (promise policy, carrier, route, weather, or intervention) is available to explain them.
- Olist is historical Brazil data, not evidence for current Brazil, the US or Gulf markets. The dataset has no intervention cost, carrier capacity, margin or service-level contract; ROI cannot be estimated.

## Next valid study
Keep this holdout exploratory. Secure a later independent dataset or preregister a prospective study. Define outcome maturity and all-order treatment of undelivered/canceled cases; record policy and carrier context; predefine models, splits, metrics, queue capacity and guardrails. Validate calibration and subgroup performance without repeatedly opening the final evaluation period. Measure an actual intervention with a controlled design before claiming business impact.

Generated diagnostics: `reports/generated/monthly_late_rate.png`, `monthly_holdout_auc.png`, `holdout_reliability.png`, `feature_drift_psi.png`, plus their CSV/JSON source artifacts (ignored by Git by default).