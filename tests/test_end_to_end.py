import pandas as pd

from parcel_ops.diagnostics import wilson_interval
from parcel_ops.features import eligible_orders, load_order_frame


def test_wilson_interval_contains_observed_rate():
    lo, hi = wilson_interval(5, 10)
    assert lo < 0.5 < hi
    assert wilson_interval(0, 0) == (float("nan"), float("nan")) or pd.isna(
        wilson_interval(0, 0)[0]
    )


def test_order_feature_builder_preserves_order_grain(tmp_path):
    pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3"],
            "customer_id": ["c1", "c2", "c3"],
            "order_status": ["delivered", "delivered", "delivered"],
            "order_purchase_timestamp": [
                "2018-01-01 10:00:00",
                "2018-01-02 11:00:00",
                "2018-01-03 12:00:00",
            ],
            "order_approved_at": [
                "2018-01-01 10:10:00",
                "2018-01-02 11:10:00",
                "2018-01-03 12:10:00",
            ],
            "order_delivered_carrier_date": [
                "2018-01-02 10:00:00",
                "2018-01-03 11:00:00",
                "2018-01-04 12:00:00",
            ],
            "order_delivered_customer_date": ["2018-01-05 10:00:00", "2018-01-05 11:00:00", None],
            "order_estimated_delivery_date": [
                "2018-01-04 00:00:00",
                "2018-01-04 00:00:00",
                "2018-01-05 00:00:00",
            ],
        }
    ).to_csv(tmp_path / "olist_orders_dataset.csv", index=False)
    pd.DataFrame(
        {
            "customer_id": ["c1", "c2", "c3"],
            "customer_state": ["SP", "RJ", "MG"],
            "customer_zip_code_prefix": ["01000", "20000", "30000"],
        }
    ).to_csv(tmp_path / "olist_customers_dataset.csv", index=False)
    pd.DataFrame(
        {
            "order_id": ["o1", "o1", "o2", "o3"],
            "order_item_id": [1, 2, 1, 1],
            "product_id": ["p1", "p2", "p3", "p4"],
            "seller_id": ["s1", "s2", "s1", "s3"],
            "price": [10.0, 20.0, 5.0, 8.0],
            "freight_value": [2.0, 3.0, 1.0, 1.5],
        }
    ).to_csv(tmp_path / "olist_order_items_dataset.csv", index=False)
    result = load_order_frame(tmp_path)
    assert len(result) == 3
    o1 = result.set_index("order_id").loc["o1"]
    assert o1.item_count == 2
    assert o1.item_value == 30.0
    assert o1.seller_count == 2
    assert int(o1.is_late) == 1
    o3 = result.set_index("order_id").loc["o3"]
    assert pd.isna(o3.is_late), "Unknown delivery date must not be silently labeled on-time"
    assert len(eligible_orders(result)) == 2
