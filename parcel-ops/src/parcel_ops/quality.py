"""Explicit source and join quality checks; fail loudly on broken grain."""

import hashlib
import json
import platform
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
import sklearn

REQUIRED = {
    "olist_orders_dataset.csv": {
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    },
    "olist_customers_dataset.csv": {"customer_id", "customer_state"},
    "olist_order_items_dataset.csv": {
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "price",
        "freight_value",
    },
}


def validate_source(
    raw_dir: Path, orders: pd.DataFrame, items: pd.DataFrame, customers: pd.DataFrame
) -> dict:
    for filename, required in REQUIRED.items():
        path = raw_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing required source: {path}")
        actual = set(pd.read_csv(path, nrows=0).columns)
        missing = required - actual
        if missing:
            raise ValueError(f"{filename} missing required columns: {sorted(missing)}")
    duplicates = {
        "orders_order_id": int(orders.order_id.duplicated().sum()),
        "customers_customer_id": int(customers.customer_id.duplicated().sum()),
        "item_order_item_id": int(items.duplicated(["order_id", "order_item_id"]).sum()),
    }
    if (
        duplicates["orders_order_id"]
        or duplicates["customers_customer_id"]
        or duplicates["item_order_item_id"]
    ):
        raise ValueError(f"Primary-key uniqueness violation: {duplicates}")
    orphan_items = int((~items.order_id.isin(orders.order_id)).sum())
    orphan_customers = int((~orders.customer_id.isin(customers.customer_id)).sum())
    if orphan_items:
        raise ValueError(f"Found {orphan_items} item rows without an order")
    return {
        "primary_key_duplicates": duplicates,
        "orphan_item_rows": orphan_items,
        "orders_without_customer_match": orphan_customers,
        "item_rows": len(items),
        "order_rows": len(orders),
        "customer_rows": len(customers),
    }


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def write_manifest(out: Path, raw_dir: Path, row_counts: dict, run_seed: int = 42) -> dict:
    archives = sorted(raw_dir.glob("*.zip"))
    manifest = {
        "run_date_utc": pd.Timestamp.now(tz="UTC").isoformat(),
        "python_version": platform.python_version(),
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "scikit_learn_version": sklearn.__version__,
        "matplotlib_version": matplotlib.__version__,
        "seed": run_seed,
        "input_archives": [
            {"file": p.name, "sha256": sha256(p), "bytes": p.stat().st_size} for p in archives
        ],
        "row_counts": row_counts,
    }
    (out / "run_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
