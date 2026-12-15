# Data card — Olist Brazilian E-Commerce

## Provenance and permitted use
- **Source:** Olist, *Brazilian E-Commerce Public Dataset*, hosted on Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
- **Publisher description:** real, anonymized marketplace orders from Brazil, 2016–2018. It is historical commercial data, not a current operational feed.
- **License shown by source:** CC BY-NC-SA 4.0. This repository is a non-commercial educational portfolio. Do not use the dataset or derived materials commercially without verifying the license and obtaining appropriate permissions. The code's MIT license does not override data terms.
- **Acquisition:** `python -m parcel_ops.download_data`; archive SHA-256 and software environment are recorded in the generated run manifest. Raw archive/CSVs are git-ignored.

## Coverage in this run
- Orders source: 99,441; item rows: 112,650; customer table rows: 99,441.
- Delivered status: 96,478; analyzable delivered orders after excluding unknown actual-delivery outcomes: 96,470.
- The 8 delivered records with missing actual delivery timestamps remain in raw data and are excluded from outcome modeling, not labeled as on-time.
- Source key checks: zero duplicate `order_id` values, zero duplicate customer keys, zero duplicate `(order_id, order_item_id)` pairs, zero orphan item rows, zero unmatched order-to-customer keys.
- 166 rows have a carrier timestamp before purchase timestamp. They are flagged for investigation, not silently repaired.
- Data spans sparse 2016 months through 2018; the supervised analysis uses fixed periods described in the research protocol.

## Unit and joins
One analytical record is one order. Items are aggregated by `order_id` before the order join, preventing line-item multiplication of the outcome. Customer state is joined one-to-one. Customer IDs should not be interpreted as verified real-world people; the source has specific ID construction semantics.

## Label and exclusions
Late means actual calendar delivery date is at least one full day after estimated calendar date. Same-day/early is on-time. Missing actual delivery is unknown. The modeled population is **delivered orders with observable actual/estimated dates and required basket features**. Canceled, unavailable, in-process and otherwise undelivered orders are not treated as on-time; this conditional population cannot answer all-order fulfillment failure risk.

## Known limitations and biases
- Non-random, anonymized marketplace sample and historical Brazil-only process.
- Delivery completion and timestamp availability may be informative (selection/censoring).
- No route, carrier identity/service level, weather, holiday, operational intervention, cost, margin or seller contract data in this model.
- Geography is coarse (state); no household-level or sensitive attribute inference is appropriate.
- Label/promise semantics are source-specific and may not transfer to other firms/countries.
- Public source license is non-commercial and share-alike; verify obligations for derivatives and redistribution.

## Safeguards
Raw data and order-level scores are excluded from version control. The repository does not attempt re-identification. Use only aggregated summaries in public reporting and review current source/license terms before redistributing findings.
