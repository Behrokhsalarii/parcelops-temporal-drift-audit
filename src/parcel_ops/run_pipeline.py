import json
from pathlib import Path

import pandas as pd

from .diagnostics import write_diagnostics
from .features import eligible_orders, load_order_frame
from .model import run, temporal_split
from .quality import validate_source, write_manifest

if __name__ == "__main__":
    raw = load_order_frame()
    df = eligible_orders(raw)
    out = Path("reports/generated")
    out.mkdir(parents=True, exist_ok=True)
    orders_src = pd.read_csv("data/raw/olist_orders_dataset.csv")
    items_src = pd.read_csv("data/raw/olist_order_items_dataset.csv")
    customers_src = pd.read_csv("data/raw/olist_customers_dataset.csv")
    source_checks = validate_source(Path("data/raw"), orders_src, items_src, customers_src)
    qa = {
        "source_checks": source_checks,
        "raw_orders": len(raw),
        "purchase_before_delivery_rows": int(
            (raw.order_delivered_customer_date < raw.order_purchase_timestamp).fillna(False).sum()
        ),
        "purchase_before_carrier_rows": int(
            (
                pd.to_datetime(raw.order_delivered_carrier_date, errors="coerce")
                < raw.order_purchase_timestamp
            )
            .fillna(False)
            .sum()
        ),
        "duplicate_order_ids": int(raw.order_id.duplicated().sum()),
        "status_counts": {
            str(k): int(v) for k, v in raw.order_status.value_counts(dropna=False).items()
        },
        "missing_purchase_timestamp": int(raw.order_purchase_timestamp.isna().sum()),
        "missing_actual_delivery": int(raw.order_delivered_customer_date.isna().sum()),
        "missing_estimated_delivery": int(raw.order_estimated_delivery_date.isna().sum()),
        "missing_item_aggregate": int(raw.item_count.isna().sum()),
        "eligible_delivered_orders": len(df),
        "eligible_late_rate": float(df.is_late.mean()) if len(df) else None,
        "exclusions_by_status": {
            str(k): int(v)
            for k, v in raw.loc[~raw.index.isin(df.index), "order_status"]
            .value_counts(dropna=False)
            .items()
        },
        "feature_null_rates": {
            c: float(raw[c].isna().mean())
            for c in [
                "customer_state",
                "item_count",
                "item_value",
                "freight_value",
                "seller_count",
                "product_count",
            ]
        },
    }
    (out / "data_quality.json").write_text(json.dumps(qa, indent=2), encoding="utf-8")
    write_manifest(out, Path("data/raw"), {"orders": len(raw), "eligible_delivered": len(df)})
    metrics = run(df, out)
    train, valid, test = temporal_split(df)
    scored = pd.read_csv(out / "holdout_scores.csv", parse_dates=["order_purchase_timestamp"])
    diagnostics = write_diagnostics(df, scored, train, valid, test, out)
    print("Temporal diagnostics:", json.dumps(diagnostics, indent=2))
    # Descriptive operational views, not causal effects.
    summary = (
        df.groupby("customer_state", dropna=False)
        .agg(orders=("order_id", "nunique"), late_rate=("is_late", "mean"))
        .sort_values("orders", ascending=False)
    )
    summary.to_csv(out / "state_delivery_summary.csv")
    print(json.dumps(metrics, indent=2))
