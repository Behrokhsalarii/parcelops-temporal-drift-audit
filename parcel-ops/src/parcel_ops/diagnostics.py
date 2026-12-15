"""Post-fit diagnostics for temporal stability; descriptive, not a tuning loop."""

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path("reports/generated/.mplconfig").resolve()))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

NUMERIC_FEATURES = [
    "purchase_month",
    "purchase_weekday",
    "purchase_hour",
    "item_count",
    "item_value",
    "freight_value",
    "seller_count",
    "product_count",
]


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n <= 0:
        return (float("nan"), float("nan"))
    p = successes / n
    den = 1 + z * z / n
    center = (p + z * z / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(max(0, center - half)), float(min(1, center + half))


def prevalence_monthly(df: pd.DataFrame) -> pd.DataFrame:
    x = df.copy()
    x["month"] = x.order_purchase_timestamp.dt.to_period("M").astype(str)
    rows = []
    for month, group in x.groupby("month", sort=True):
        y = group.is_late.astype(int)
        lo, hi = wilson_interval(int(y.sum()), len(y))
        rows.append(
            {
                "month": month,
                "n": len(y),
                "late_orders": int(y.sum()),
                "late_rate": float(y.mean()),
                "wilson_95_low": lo,
                "wilson_95_high": hi,
            }
        )
    return pd.DataFrame(rows)


def month_metrics(scored: pd.DataFrame, min_n: int = 200) -> pd.DataFrame:
    x = scored.copy()
    x["month"] = pd.to_datetime(x.order_purchase_timestamp).dt.to_period("M").astype(str)
    rows = []
    for month, g in x.groupby("month", sort=True):
        y = g.is_late.astype(int).to_numpy()
        p = g.risk_score.to_numpy(float)
        if len(g) < min_n or np.unique(y).size < 2:
            continue
        rows.append(
            {
                "month": month,
                "n": len(g),
                "late_rate": float(y.mean()),
                "roc_auc": float(roc_auc_score(y, p)),
                "average_precision": float(average_precision_score(y, p)),
                "brier_score": float(brier_score_loss(y, p)),
            }
        )
    return pd.DataFrame(rows)


def feature_psi(train: pd.DataFrame, test: pd.DataFrame, bins: int = 10) -> pd.DataFrame:
    """Population stability index; descriptive heuristic, no universal cut-off implied."""
    rows = []
    eps = 1e-6
    for col in NUMERIC_FEATURES:
        tr = pd.to_numeric(train[col], errors="coerce").dropna()
        te = pd.to_numeric(test[col], errors="coerce").dropna()
        if tr.empty or te.empty:
            continue
        edges = np.unique(np.quantile(tr, np.linspace(0, 1, bins + 1)))
        if len(edges) < 3:
            continue
        edges[0], edges[-1] = -np.inf, np.inf
        tr_count = np.histogram(tr, bins=edges)[0].astype(float)
        te_count = np.histogram(te, bins=edges)[0].astype(float)
        p = np.clip(tr_count / max(tr_count.sum(), 1), eps, None)
        q = np.clip(te_count / max(te_count.sum(), 1), eps, None)
        psi = float(np.sum((q - p) * np.log(q / p)))
        rows.append(
            {
                "feature": col,
                "psi_train_vs_test": psi,
                "train_n": len(tr),
                "test_n": len(te),
                "interpretation": "descriptive drift statistic; investigate, not a pass/fail threshold",
            }
        )
    # Categorical state distribution with explicit unseen bucket.
    tr = train.customer_state.fillna("<MISSING>").astype(str)
    te = test.customer_state.fillna("<MISSING>").astype(str)
    cats = sorted(set(tr) | set(te))
    p = np.array([(tr == c).mean() for c in cats], dtype=float)
    q = np.array([(te == c).mean() for c in cats], dtype=float)
    p = np.clip(p, eps, None)
    q = np.clip(q, eps, None)
    rows.append(
        {
            "feature": "customer_state",
            "psi_train_vs_test": float(np.sum((q - p) * np.log(q / p))),
            "train_n": len(tr),
            "test_n": len(te),
            "interpretation": "descriptive drift statistic; investigate, not a pass/fail threshold",
        }
    )
    return pd.DataFrame(rows).sort_values("psi_train_vs_test", ascending=False)


def weekly_prevalence_difference(
    valid: pd.DataFrame, test: pd.DataFrame, reps: int = 1000, seed: int = 42
) -> dict:
    """Bootstrap difference (test minus validation) by purchase-week clusters."""
    rng = np.random.default_rng(seed)
    grouped = []
    for frame in [valid, test]:
        x = frame.copy()
        x["week"] = x.order_purchase_timestamp.dt.to_period("W").astype(str)
        grouped.append([g.is_late.astype(int).to_numpy() for _, g in x.groupby("week", sort=True)])
    if min(map(len, grouped)) < 2:
        raise ValueError("At least two purchase-week clusters are required in each period")
    diffs = []
    for _ in range(reps):
        means = []
        for blocks in grouped:
            selected = rng.integers(0, len(blocks), size=len(blocks))
            y = np.concatenate([blocks[i] for i in selected])
            means.append(float(y.mean()))
        diffs.append(means[1] - means[0])
    point = float(test.is_late.astype(int).mean() - valid.is_late.astype(int).mean())
    return {
        "difference_test_minus_validation": point,
        "ci_95_low": float(np.quantile(diffs, 0.025)),
        "ci_95_high": float(np.quantile(diffs, 0.975)),
        "replicates": reps,
        "seed": seed,
        "method": "independent within-period purchase-week cluster bootstrap; descriptive interval, not a causal test",
    }


def write_diagnostics(
    df: pd.DataFrame,
    scored: pd.DataFrame,
    train: pd.DataFrame,
    valid: pd.DataFrame,
    test: pd.DataFrame,
    out: Path,
) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    monthly = prevalence_monthly(df)
    by_month = month_metrics(scored)
    psi = feature_psi(train, test)
    delta = weekly_prevalence_difference(valid, test)
    monthly.to_csv(out / "monthly_prevalence.csv", index=False)
    by_month.to_csv(out / "holdout_month_metrics.csv", index=False)
    psi.to_csv(out / "feature_drift_psi.csv", index=False)
    result = {
        "validation_test_late_rate_difference": delta,
        "monthly_rows": len(monthly),
        "holdout_months_with_metrics": len(by_month),
        "psi_method": "numeric deciles from train; category proportions for state; descriptive only",
    }
    (out / "diagnostics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    fig, ax = plt.subplots(figsize=(10, 5.5))
    x = np.arange(len(monthly))
    ax.plot(x, monthly.late_rate * 100, color="#146c94", linewidth=2, marker="o", markersize=3)
    ax.fill_between(
        x,
        monthly.wilson_95_low * 100,
        monthly.wilson_95_high * 100,
        color="#19a7ce",
        alpha=0.18,
        label="95% Wilson interval (row-independent)",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(monthly.month, rotation=55, ha="right")
    ax.set_ylabel("Late deliveries (%)")
    ax.set_title("Historical monthly late rate — delivered orders only")
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(out / "monthly_late_rate.png", dpi=160)
    plt.close(fig)
    if not by_month.empty:
        fig, ax = plt.subplots(figsize=(8.5, 4.8))
        ax.plot(by_month.month, by_month.roc_auc, marker="o", label="ROC-AUC")
        ax.axhline(0.5, color="#777", linestyle="--", linewidth=1, label="No-ranking baseline")
        ax.set_ylim(0, 1)
        ax.set_ylabel("ROC-AUC")
        ax.set_title("Temporal holdout performance by month")
        ax.grid(axis="y", alpha=0.25)
        ax.legend(frameon=False)
        fig.tight_layout()
        fig.savefig(out / "monthly_holdout_auc.png", dpi=160)
        plt.close(fig)
    if not scored.empty:
        observed, predicted = calibration_curve(
            scored.is_late.astype(int), scored.risk_score, n_bins=10, strategy="uniform"
        )
        fig, ax = plt.subplots(figsize=(6.5, 6))
        ax.plot([0, 1], [0, 1], linestyle="--", color="#777", label="Ideal calibration")
        ax.plot(predicted, observed, marker="o", color="#c44536", label="Raw score reliability")
        ax.set(
            xlim=(0, 1),
            ylim=(0, 1),
            xlabel="Mean model score",
            ylabel="Observed late fraction",
            title="Exploratory holdout reliability (uncalibrated score)",
        )
        ax.grid(alpha=0.25)
        ax.legend(frameon=False)
        fig.tight_layout()
        fig.savefig(out / "holdout_reliability.png", dpi=160)
        plt.close(fig)
    if not psi.empty:
        view = psi.sort_values("psi_train_vs_test").tail(8)
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.barh(view.feature, view.psi_train_vs_test, color="#ee6c4d")
        ax.set_xlabel("PSI (descriptive; no universal cutoff)")
        ax.set_title("Train-to-holdout feature distribution shifts")
        ax.grid(axis="x", alpha=0.25)
        fig.tight_layout()
        fig.savefig(out / "feature_drift_psi.png", dpi=160)
        plt.close(fig)
    return result
