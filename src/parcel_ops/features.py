"""Order-level feature construction; all predictors must exist at purchase time."""

from pathlib import Path

import pandas as pd

RAW = Path("data/raw")
DATE_COLS = [
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
]


def load_order_frame(raw_dir: Path = RAW) -> pd.DataFrame:
    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv", parse_dates=DATE_COLS)
    customers = pd.read_csv(
        raw_dir / "olist_customers_dataset.csv", dtype={"customer_zip_code_prefix": "string"}
    )
    items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    # One row/order; never join raw item rows directly to order-level outcomes.
    item_agg = items.groupby("order_id", as_index=False).agg(
        item_count=("order_item_id", "count"),
        item_value=("price", "sum"),
        freight_value=("freight_value", "sum"),
        seller_count=("seller_id", "nunique"),
        product_count=("product_id", "nunique"),
    )
    df = orders.merge(
        customers[["customer_id", "customer_state"]],
        on="customer_id",
        how="left",
        validate="one_to_one",
    )
    df = df.merge(item_agg, on="order_id", how="left", validate="one_to_one")
    df["order_purchase_timestamp"] = pd.to_datetime(df["order_purchase_timestamp"], errors="coerce")
    df["order_delivered_customer_date"] = pd.to_datetime(
        df["order_delivered_customer_date"], errors="coerce"
    )
    df["order_estimated_delivery_date"] = pd.to_datetime(
        df["order_estimated_delivery_date"], errors="coerce"
    )
    # Label is defined only for delivered orders with both timestamps. Late is >= 1 full calendar day.
    df["delay_days"] = (
        df["order_delivered_customer_date"].dt.normalize()
        - df["order_estimated_delivery_date"].dt.normalize()
    ).dt.days
    # Preserve unknown labels: a missing actual delivery date is not evidence of on-time delivery.
    late_flag = df["delay_days"].ge(1)
    df["is_late"] = late_flag.where(df["delay_days"].notna()).astype("Int64")
    df["purchase_month"] = df["order_purchase_timestamp"].dt.month.astype("Int64")
    df["purchase_weekday"] = df["order_purchase_timestamp"].dt.dayofweek.astype("Int64")
    df["purchase_hour"] = df["order_purchase_timestamp"].dt.hour.astype("Int64")
    df["purchase_year_month"] = df["order_purchase_timestamp"].dt.to_period("M").astype(str)
    return df


def eligible_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Completed deliveries only: estimates conditional risk, not all-order failure risk."""
    return df.loc[
        df.order_status.eq("delivered")
        & df.is_late.notna()
        & df.order_purchase_timestamp.notna()
        & df.order_estimated_delivery_date.notna()
        & df.item_count.notna()
    ].copy()
