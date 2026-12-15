# Research protocol

## Question and decision owner
**Question:** At purchase time, can a model rank delivered orders by risk of arriving at least one full calendar day after the promised date, sufficiently well to support a capacity-constrained manual exception queue?  
**Proposed owner:** Marketplace Operations Director (assumption; no stakeholder interview has occurred).  
**Decision:** Whether to run a monitored, controlled operational pilot. No deployment decision is made by this analysis.

## Hypotheses
- H1 (predictive): the model's locked temporal holdout average precision exceeds the prevalence-only baseline and yields useful precision/recall at the queue capacity chosen by Operations.
- H2 (business): a pilot's risk-based intervention lowers late-delivery rate versus current practice without breaching cost, workload, or fairness guardrails.
H1 is tested by historical holdout metrics. H2 cannot be tested using this observational dataset and requires a prospective intervention study.

## Data contract and grain
Source archive: Olist public dataset, Kaggle, CC BY-NC-SA 4.0 per source page. Required tables: orders, items, customers. Primary key `order_id`; order-to-items is one-to-many and must be aggregated before joining. `customer_id` in the orders table links to the customer row; do not treat customer IDs as stable people across repeat purchases without verifying source semantics.

| Field group | Source columns | Use | Leakage rule |
|---|---|---|---|
| Outcome | order status, actual delivery timestamp, estimated delivery timestamp | define eligible delivered-order lateness | Never a predictor |
| Purchase context | purchase timestamp, customer state | calendar and coarse geography | Available at decision time |
| Basket aggregate | item count, sum price/freight, seller count, distinct products | order-level predictors | Aggregate from order items, no line-level duplication |
| Excluded | carrier delivery date, review, payment completion timestamps | potentially useful diagnostic data | Excluded from purchase-time model to prevent leakage |

## Data quality checks to perform at run time
1. Required columns and files exist; parse timestamps explicitly.
2. `order_id` is unique in orders, and joins preserve one row per order.
3. Report null rates, status counts, non-positive/negative durations, duplicate IDs, and actual delivery before purchase.
4. Keep missing outcomes out of the label; do not silently convert them to on-time.
5. Report exclusions and data coverage by month/state. A shift in exclusions can bias conditional results.
6. Preserve source files unchanged; hash the archive and record environment details.

## Model and experiment design
Fixed split: train ≤ 2018-03; validation 2018-04 to 2018-05; test 2018-06 to 2018-08. These dates are chosen based on the source observation window, not random splitting. Model: class-weighted logistic regression, C=0.5, max_iter=1500, seed=42. Baseline: DummyClassifier(strategy="prior"). Preprocessing is fit only inside the training pipeline. Validation is for future threshold/calibration choices; test is for one final estimate.

Metrics: ROC-AUC (ranking), average precision (positive-class retrieval; compare with prevalence), Brier score (probabilistic error; class weights can impair calibration), precision and recall at 0.50 (illustrative fixed point). A single threshold is not a launch recommendation. At low prevalence, include PR curves and workload capture at fixed daily capacity.

## Uncertainty and inference plan
Implemented: percentile intervals for ROC-AUC, average precision and Brier using a purchase-week block bootstrap (300 replicates, seed 42), reported in the generated metrics. This captures sampling variability conditional on the historical dataset and model; it does not address drift, model selection or external validity. Not yet implemented: subgroup intervals, multiplicity correction, calibration plots/slope/intercept, and alternate-label sensitivity analysis. Predefine subgroup comparisons and minimum sample sizes before running them; avoid causal language.

## Business experiment
After a shadow-mode period and operational sign-off, randomize eligible orders or operational units where interference is controlled. Pre-register primary endpoint (late rate), guardrails (cancellations, complaints/refunds, seller disparity, queue load), treatment, analysis window, minimum detectable effect, power, stopping rules, and costs. If randomization is infeasible, use a defensible quasi-experimental design and state assumptions. Retain a holdout/current-practice group. No pilot results exist yet.

## Limitations
Historical 2016–2018 Brazilian data; incomplete and anonymized; no carrier-level service commitments, interventions, cost, route, weather, holiday calendar, or reliable margin; conditional outcome among delivered orders only; selection/censoring; one geography-specific promise policy; possible temporal drift; coarse state geography; class-weighted score may be miscalibrated. Generalization to US/Gulf markets is untested.
