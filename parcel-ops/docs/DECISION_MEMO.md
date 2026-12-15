# Decision memo — historical model did not pass the value gate

**To:** Marketplace Operations leadership  
**Subject:** Whether to use a purchase-time delivery-risk queue  
**Status:** No-go for model deployment; prospective intervention not tested

## Executive recommendation
Do not deploy the current risk score or launch an intervention from this analysis. It failed to generalize to the later historical period and did not beat the prevalence-only ranking baseline. The correct next step is not to tune against the already inspected holdout: investigate temporal/promise-process changes, confirm the operational question with a real owner, and obtain a new independent period or design a prospective experiment. This historical analysis demonstrates an end-to-end evaluation and a defensible stop decision, not operational impact.

## Evidence
Source: Olist Brazilian E-Commerce Public Dataset, Kaggle; anonymized Brazilian marketplace orders from 2016–2018. The run manifest records the exact archive SHA-256 and environment. Raw data and order-level scored files are excluded from the repository.

| Evidence | Result | Interpretation |
|---|---:|---|
| Eligible delivered-order set | 96,470 of 96,478 delivered | Eight delivered rows had no actual delivery date and are correctly excluded as unknown—not labeled on-time. |
| Eligible late prevalence | 6.77% | Descriptive under the one-full-calendar-day label. |
| Validation, Apr–May 2018 | n=13,547; AUC=.642; AP=.0882; prevalence=5.53% | Better ranking in this period; not evidence of future operating value. |
| Exploratory later holdout, Jun–Aug 2018 | n=18,603; AUC=.452; AP=.0353; prevalence=3.61% | AP is 0.98× prevalence; no useful generalization demonstrated. |
| Prior-only baseline on holdout | AP=.0361; Brier=.0367 | No ranking skill, but substantially better probability error than model Brier=.2210. |
| Model at fixed .50 threshold | 29.12% alert rate; 3.65% precision; 29.46% recall | Unsupported without cost/capacity evidence; score is uncalibrated. |
| Holdout uncertainty | Weekly-block 95% intervals: AUC .408–.590; AP .0273–.0476 | Sampling uncertainty only; holdout was viewed during quality iteration. |

The month-level holdout AUCs were 0.685 (June), 0.561 (July) and 0.416 (August), descriptive only. The validation-to-holdout late-rate difference interval includes zero; avoid claiming statistically established prevalence drift. Feature PSI is provided as a descriptive diagnostic, not a universal alert threshold.

## Risks and controls
- **Selection / censoring:** conditional delivered-only result cannot stand for all placed orders. Define treatment of late, canceled, still-open and missing-label orders.
- **Temporal drift / model failure:** do not launch based on validation performance. Obtain event/policy context and a new independent evaluation.
- **Probability misuse:** raw weighted-model scores are not calibrated. Do not present as true probabilities.
- **Economics missing:** no intervention cost/effect, carrier capacity, support cost or margin; no ROI estimate is possible.
- **External validity:** Brazil 2016–2018 is not evidence for US or GCC delivery performance. Re-estimate on local data and governance.
- **License:** source page states CC BY-NC-SA 4.0. Portfolio/educational analysis only; verify terms before commercial use or redistribution.

## Required next approvals
1. Operations owner confirms the business problem and a plausible intervention mechanism.
2. Define outcome population, maturity window, operational queue capacity and cost inputs.
3. Obtain genuinely independent later data or pre-register a prospective controlled pilot.
4. Approve privacy, license, access, retention, subgroup evaluation and stop rules.

## Gate status
**Rejected for deployment.** The model did not outperform prevalence-only ranking in the later period, its score is poorly calibrated, and intervention value is unknown. Reopen a future research gate only with independent evaluation and a signed operational protocol.
