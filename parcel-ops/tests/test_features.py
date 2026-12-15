import pandas as pd

from parcel_ops.features import eligible_orders
from parcel_ops.model import evaluate, temporal_split


def test_eligibility_excludes_non_delivered_and_missing_label():
    x = pd.DataFrame(
        {
            "order_status": ["delivered", "canceled", "delivered"],
            "is_late": pd.array([0, 0, None], dtype="Int64"),
            "order_purchase_timestamp": pd.to_datetime(["2018-01-01", "2018-01-01", "2018-01-02"]),
            "order_estimated_delivery_date": pd.to_datetime(["2018-01-03"] * 3),
            "item_count": [1, 1, 1],
        }
    )
    assert len(eligible_orders(x)) == 1


def test_temporal_split_has_disjoint_time_windows():
    d = pd.DataFrame(
        {"order_purchase_timestamp": pd.to_datetime(["2018-03-01", "2018-04-01", "2018-06-01"])}
    )
    a, b, c = temporal_split(d)
    assert (len(a), len(b), len(c)) == (1, 1, 1)


def test_evaluate_returns_expected_fields():
    m = evaluate([0, 1, 0, 1], [0.1, 0.8, 0.4, 0.7])
    assert m["n"] == 4 and 0 <= m["brier_score"] <= 1
