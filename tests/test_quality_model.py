import pandas as pd
import pytest

from parcel_ops.model import capacity_metrics, temporal_split
from parcel_ops.quality import validate_source


def test_capacity_metrics_report_queue_size_and_random_reference():
    result = capacity_metrics([1, 0, 0, 1], [0.9, 0.8, 0.2, 0.1], fractions=(0.5,))
    top = result["top_50pct"]
    assert top["orders_flagged"] == 2
    assert top["observed_late_rate_in_queue"] == 0.5
    assert top["random_queue_expected_late_rate"] == 0.5


def test_temporal_split_uses_defined_periods():
    d = pd.DataFrame(
        {
            "order_purchase_timestamp": pd.to_datetime(
                ["2018-03-31", "2018-04-01", "2018-05-30", "2018-06-01", "2018-09-01"]
            )
        }
    )
    train, valid, test = temporal_split(d)
    assert len(train) == 1 and len(valid) == 2 and len(test) == 1


def test_source_validation_fails_on_duplicate_order_key(tmp_path):
    (tmp_path / "olist_orders_dataset.csv").write_text(
        "order_id,customer_id,order_status,order_purchase_timestamp,order_delivered_customer_date,order_estimated_delivery_date\n",
        encoding="utf-8",
    )
    (tmp_path / "olist_customers_dataset.csv").write_text(
        "customer_id,customer_state\n", encoding="utf-8"
    )
    (tmp_path / "olist_order_items_dataset.csv").write_text(
        "order_id,order_item_id,product_id,seller_id,price,freight_value\n", encoding="utf-8"
    )
    orders = pd.DataFrame({"order_id": ["x", "x"], "customer_id": ["c", "c"]})
    customers = pd.DataFrame({"customer_id": ["c"], "customer_state": ["SP"]})
    items = pd.DataFrame(
        {
            "order_id": ["x"],
            "order_item_id": [1],
            "product_id": ["p"],
            "seller_id": ["s"],
            "price": [1],
            "freight_value": [1],
        }
    )
    with pytest.raises(ValueError, match="Primary-key"):
        validate_source(tmp_path, orders, items, customers)
