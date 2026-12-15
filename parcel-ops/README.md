# ParcelOps: When a Delivery-Risk Model Fails the Time Test

**An end-to-end e-commerce operations analytics case study: model, validate, diagnose drift, and make a no-go decision**  
**Status:** reproducible historical research prototype — not production validated  
**Language:** English | **Data:** real, anonymized historical Olist transactions (Brazil, 2016–2018)

> **Executive decision question.** At the moment an order is placed, which completed orders are more likely to arrive at least one full calendar day after the promised date, so an operations team can prioritize a *human-reviewed* exception queue? This repository estimates historical risk. It does not prove that interventions prevent lateness or improve customer outcomes.

## Why this is a serious business case

Late deliveries can consume support capacity and undermine promise credibility. The business hypothesis was that a purchase-time risk ranking could help operations prioritize a human-reviewed exception queue. The measured model did not support that use: its later-period ranking was no better than prevalence and its score was poorly calibrated. The project therefore ends with a documented **no-go**, plus a protocol for what evidence a real pilot would require.

**Intended users:** marketplace operations, seller-success, last-mile planning, analytics engineering, and decision science teams. US and Gulf employers can assess the transferable workflow (event-grain modeling, temporal validation, leakage control, calibration, economics, governance); the Brazilian dataset is **not evidence** of performance in the US, UAE, or Saudi Arabia. Revalidation with local data, carrier definitions, holidays, privacy rules, and currency is mandatory.

## Dataset and licensing — read before use

The project uses the **Brazilian E-Commerce Public Dataset by Olist**, roughly 100,000 orders across Brazilian marketplaces, with order lifecycle timestamps, items, sellers, customer states, payments and reviews. The publisher describes the records as real commercial data, anonymized, and spanning 2016–2018. Source: [Kaggle dataset page](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

The dataset page states **CC BY-NC-SA 4.0**. This is a non-commercial license with attribution and share-alike obligations. A public GitHub portfolio/educational analysis is not permission for commercial deployment, resale, or unrestricted redistribution. Check the source page and full license before use; raw files are intentionally excluded from this repository. Do not upload raw data or personal/re-identification attempts. This project is not legal advice.

## Scope, estimand, and limitations

- **Unit:** one order (`order_id`), not one line item. Item-level aggregates are collapsed before joining to avoid multiplying outcomes.
- **Target:** among orders with `order_status == delivered` and both actual and estimated delivery dates, `late = 1` when the actual delivery *calendar date* is at least one full day after the estimated date. Same-day and early delivery are 0. Orders with missing outcome dates and non-delivered orders are excluded from this conditional target and counted only in data-quality reporting.
- **Decision time:** order purchase. Predictors are limited to purchase timestamp, customer state, item count, item/freight values, seller count and distinct product count. Delivery, carrier, review and post-purchase information are prohibited predictors.
- **Estimand:** predictive ranking/score quality for historically delivered orders in the holdout period. It is **not** the probability of failure for every order, nor a causal effect.
- **Temporal evaluation:** train through March 2018; validation April–May 2018; designated holdout June–August 2018. The holdout was examined during quality iteration, so it is exploratory—not a pristine confirmatory test. Results are historical and may be affected by time drift, sample selection, and incomplete observation.
- **Operating threshold:** fixed 0.50 for transparent baseline reporting, not optimized for a business cost. Do not send alerts from this threshold without capacity and cost analysis.
- **No profitability claim:** item price and freight are not profit, seller penalties, or preventable-loss estimates. Dataset has no intervention cost, carrier capacity, or reliable margin/contract data.

## Reproduce locally

Python 3.10+ is required. The source files are downloaded from Kaggle; review its license first.

```bash
git clone <your-repository-url>
cd parcel-ops
python -m venv .venv
# macOS/Linux: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e '.[dev]'
python -m parcel_ops.download_data
pytest -q
python -m parcel_ops.run_pipeline
```

The download helper uses Kaggle's public download endpoint. If Kaggle changes access, download the archive through the dataset page and extract the nine CSVs into `data/raw/`. The pipeline requires the orders, items, and customers CSVs. Raw data stays local and is git-ignored. Outputs appear in `reports/generated/` and are also git-ignored until reviewed; this prevents publishing unverified metrics by accident.

Each pipeline run writes `run_manifest.json` with the source archive SHA-256, byte size, run timestamp, Python/pandas/scikit-learn versions, seed, and row counts. Dependency ranges are declared in `pyproject.toml` but are not yet a fully pinned cross-platform lockfile; exact regeneration therefore requires preserving the run environment as well as the archive.

## Repository map

```text
src/parcel_ops/         installable package: data loading, features, evaluation, CLI
sql/                 warehouse-friendly order-level target/feature example
tests/               focused logic tests (not a substitute for data-level validation)
docs/                research protocol, decision memo, production-readiness checklist
data/raw/            local-only source CSVs (not committed)
reports/generated/   run outputs (not committed by default)
```

## Measured result: no-go, not a success claim

The corrected pipeline analyzed **96,470** delivered orders with observable delivery outcomes. On the later exploratory holdout (n=18,603), ROC-AUC was **0.452**, average precision **0.0353** against a 3.61% prevalence baseline, and Brier score **0.2210** versus **0.0367** for the prior-only baseline. At the illustrative 0.50 threshold, 29.12% of orders were flagged with 3.65% precision. These results do not support operational use. The model was stronger in validation (AUC 0.642) but did not maintain performance later. See the full estimates, bootstrap intervals and interpretation in [`docs/DATA_FINDINGS.md`](docs/DATA_FINDINGS.md).

**Monthly late rate (delivered orders only):**

![Monthly late-rate diagnostic with Wilson intervals](docs/assets/monthly_late_rate.png)

**Within-holdout ranking changes across months:**

![Monthly ROC-AUC across the exploratory holdout](docs/assets/monthly_holdout_auc.png)

**Raw score is not calibrated:**

![Reliability curve on the exploratory holdout](docs/assets/holdout_reliability.png)

These charts are descriptive; the source data are Olist under CC BY-NC-SA 4.0. The monthly AUC plot and generated tables must not be used to tune to the exposed holdout.

## Methods and evaluation

A regularized logistic-regression pipeline with median/mode imputation, missingness indicators for numeric fields, scaling and one-hot encoding is compared with a prior-probability dummy baseline. The class-weighted model's score is not calibrated and, in the measured later-period holdout, did not beat the prior-only baseline on ranking. It is not useful for operational deployment in its current form. We report ROC-AUC, average precision, Brier score, precision/recall at the documented threshold, sample size and prevalence. Average precision is interpreted relative to the holdout prevalence. No random row split is used because it would leak temporal structure.

The current run includes purchase-week block-bootstrap intervals and top-capacity summaries, but it does **not** include calibration correction, subgroup inference, or a prospective experiment. The designated temporal holdout was inspected during quality iteration and is explicitly exploratory, not confirmatory. The measured result is a stop signal: the model does not generalize to the later period and should not be deployed. See `docs/DATA_FINDINGS.md` and `docs/RESEARCH_PROTOCOL.md`.

## Decision economics before deployment

Before a pilot, an operations owner must supply: (1) daily queue capacity; (2) cost of reviewing an alert; (3) cost and efficacy of the proposed intervention; (4) false-negative/false-positive consequences; and (5) an approved customer-contact policy. Select a threshold on validation data only, then freeze it before the test/pilot. Use a randomized or stepped-wedge controlled pilot where operationally and ethically appropriate. Compare incremental on-time delivery, customer contacts, refunds, and total cost—not model AUC alone. Report uncertainty and pre-register guardrails.

## What is deliberately not claimed

The pipeline has now been executed against the downloaded Olist archive. Measured metrics and the negative decision are documented in `docs/DATA_FINDINGS.md`; they are exploratory because the holdout was examined during iterative quality review. No ROI, causal impact, US/GCC generalization, or production readiness is asserted. The score of a project is not objectively 100/100; the self-assessment and remaining limitations are in `docs/QUALITY_SCORECARD.md` and `docs/INDEPENDENT_REVIEW_FA.md`.

## Responsible use

Use scores only to prioritize internal investigation. Do not automatically cancel orders, penalize sellers, change customer promises, or deny service. Evaluate performance and error rates across states, sellers, order values and accessibility-relevant groups where lawful and statistically supportable. Minimize data, restrict access, log actions, monitor drift, allow human override, and define rollback criteria. The dataset is historical and jurisdiction-specific; obtain privacy, legal, security, and operational review before any live use.

## Sources

1. Olist, *Brazilian E-Commerce Public Dataset* (Kaggle), dataset description and license: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. Creative Commons, *Attribution-NonCommercial-ShareAlike 4.0 International*: https://creativecommons.org/licenses/by-nc-sa/4.0/
3. scikit-learn documentation: https://scikit-learn.org/stable/ (implementation reference; see environment for installed version)

## License

The **code** in this repository is MIT-licensed (see `LICENSE`). This code license does not change the third-party dataset's CC BY-NC-SA terms. Dataset-derived outputs may be subject to the dataset terms; verify before publishing them. Attribution: “Data provided by Olist; Brazilian E-Commerce Public Dataset, Kaggle.”
