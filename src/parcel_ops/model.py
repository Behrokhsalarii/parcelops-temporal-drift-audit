"""Temporal evaluation and risk model; no post-purchase operational fields are predictors."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUM = [
    "purchase_month",
    "purchase_weekday",
    "purchase_hour",
    "item_count",
    "item_value",
    "freight_value",
    "seller_count",
    "product_count",
]
CAT = ["customer_state"]
FEATURES = NUM + CAT


def temporal_split(df: pd.DataFrame):
    """Train through 2018-03; validation Apr-May; holdout Jun-Aug (fixed historical split)."""
    month = df.order_purchase_timestamp.dt.to_period("M")
    train = df.loc[month <= "2018-03"].copy()
    month_text = month.astype(str)
    valid = df.loc[month_text.isin(["2018-04", "2018-05"])].copy()
    test = df.loc[month_text.isin(["2018-06", "2018-07", "2018-08"])].copy()
    return train, valid, test


def build_pipeline():
    prep = ColumnTransformer(
        [
            (
                "num",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="median", add_indicator=True)),
                        ("scale", StandardScaler()),
                    ]
                ),
                NUM,
            ),
            (
                "cat",
                Pipeline(
                    [
                        ("impute", SimpleImputer(strategy="most_frequent")),
                        ("onehot", OneHotEncoder(handle_unknown="ignore")),
                    ]
                ),
                CAT,
            ),
        ]
    )
    return Pipeline(
        [
            ("prep", prep),
            (
                "model",
                LogisticRegression(class_weight="balanced", max_iter=1500, C=0.5, random_state=42),
            ),
        ]
    )


def evaluate(y, prob, threshold=0.5):
    y = np.asarray(y, dtype=int)
    prob = np.asarray(prob, dtype=float)
    pred = (prob >= threshold).astype(int)
    return {
        "n": len(y),
        "late_rate": float(np.mean(y)),
        "alert_rate": float(np.mean(pred)),
        "average_precision_lift_over_prevalence": float(
            average_precision_score(y, prob) / np.mean(y)
        )
        if np.mean(y) > 0
        else None,
        "roc_auc": float(roc_auc_score(y, prob)) if len(np.unique(y)) > 1 else None,
        "average_precision": float(average_precision_score(y, prob)),
        "brier_score": float(brier_score_loss(y, prob)),
        "precision_at_threshold": float(precision_score(y, pred, zero_division=0)),
        "recall_at_threshold": float(recall_score(y, pred, zero_division=0)),
        "threshold": float(threshold),
    }


def weekly_block_intervals(y, prob, timestamps, reps=300, seed=42):
    """Percentile intervals from resampling whole purchase weeks; sampling uncertainty only."""
    y = np.asarray(y, dtype=int)
    prob = np.asarray(prob, dtype=float)
    week = pd.to_datetime(timestamps).dt.to_period("W").astype(str).to_numpy()
    groups = [np.flatnonzero(week == w) for w in np.unique(week)]
    rng = np.random.default_rng(seed)
    values = {k: [] for k in ["roc_auc", "average_precision", "brier_score"]}
    for _ in range(reps):
        chosen = rng.integers(0, len(groups), size=len(groups))
        idx = np.concatenate([groups[i] for i in chosen])
        if np.unique(y[idx]).size < 2:
            continue
        values["roc_auc"].append(roc_auc_score(y[idx], prob[idx]))
        values["average_precision"].append(average_precision_score(y[idx], prob[idx]))
        values["brier_score"].append(brier_score_loss(y[idx], prob[idx]))
    return {
        k: {
            "lower_2_5pct": float(np.quantile(v, 0.025)),
            "upper_97_5pct": float(np.quantile(v, 0.975)),
            "replicates": len(v),
            "method": "purchase-week cluster bootstrap; percentile interval",
        }
        for k, v in values.items()
    }


def capacity_metrics(y, prob, fractions=(0.01, 0.05, 0.10, 0.20)):
    y = np.asarray(y, dtype=int)
    prob = np.asarray(prob, dtype=float)
    order = np.argsort(-prob, kind="stable")
    total_positives = int(y.sum())
    result = {}
    for frac in fractions:
        n = max(1, int(np.ceil(len(y) * frac)))
        selected = order[:n]
        result[f"top_{int(frac * 100)}pct"] = {
            "orders_flagged": n,
            "observed_late_rate_in_queue": float(y[selected].mean()),
            "share_of_late_orders_captured": float(y[selected].sum() / total_positives)
            if total_positives
            else None,
            "random_queue_expected_late_rate": float(y.mean()),
        }
    return result


def run(df: pd.DataFrame, out: Path):
    train, valid, test = temporal_split(df)
    if min(len(train), len(valid), len(test)) == 0:
        raise ValueError("Temporal split is empty; verify dataset coverage and date parsing.")
    ycol = "is_late"
    baseline = DummyClassifier(strategy="prior").fit(train[FEATURES], train[ycol].astype(int))
    model = build_pipeline().fit(train[FEATURES], train[ycol].astype(int))
    # Validation used only to document threshold sensitivity; .50 is a fixed operating point, not optimized.
    val_prob = model.predict_proba(valid[FEATURES])[:, 1]
    test_prob = model.predict_proba(test[FEATURES])[:, 1]
    base_prob = baseline.predict_proba(test[FEATURES])[:, 1]
    metrics = {
        "study": "Olist historical delivered-order late-risk",
        "threshold_policy": "fixed 0.50; not cost-optimized",
        "train_period": f"{train.order_purchase_timestamp.min().date()}..{train.order_purchase_timestamp.max().date()}",
        "validation_n": len(valid),
        "validation_metrics": evaluate(valid[ycol].astype(int).to_numpy(), val_prob),
        "test_period": f"{test.order_purchase_timestamp.min().date()}..{test.order_purchase_timestamp.max().date()}",
        "test_model": evaluate(test[ycol].astype(int).to_numpy(), test_prob),
        "test_prior_baseline": evaluate(test[ycol].astype(int).to_numpy(), base_prob),
        "test_model_weekly_block_intervals": weekly_block_intervals(
            test[ycol].astype(int), test_prob, test.order_purchase_timestamp
        ),
        "test_top_capacity": capacity_metrics(test[ycol].astype(int), test_prob),
        "test_status": "exploratory_holdout_already_examined_during_quality_iteration; not an untouched confirmatory test",
        "features": FEATURES,
        "random_seed": 42,
    }
    out.mkdir(parents=True, exist_ok=True)
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    scored = test[["order_id", "order_purchase_timestamp", "customer_state", ycol]].copy()
    scored["risk_score"] = test_prob
    scored.to_csv(out / "holdout_scores.csv", index=False)
    return metrics
