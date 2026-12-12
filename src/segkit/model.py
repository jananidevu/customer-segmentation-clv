"""Predictive customer value: churn probability and next-period spend, validated on a time split.

Approach (no data leakage): build features from all activity *before* a cut-off date, and labels from the
following window (did the customer buy again? how much did they spend?). Train on one cut-off, test on a later
one, then apply the model to the final cut-off to score customers for the future.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.metrics import roc_auc_score, mean_absolute_error

from .rfm import rfm_table

FEATURES = ["recency_days", "frequency", "monetary", "tenure_days", "avg_order_value", "returns",
            "orders_last_90d", "spend_last_90d", "orders_last_180d", "spend_last_180d", "days_between_orders",
            "distinct_products", "is_uk"]


def features(sales: pd.DataFrame, returns: pd.DataFrame, as_of: pd.Timestamp) -> pd.DataFrame:
    t = rfm_table(sales, as_of, returns)
    past = sales[sales.invoice_date < as_of]
    for days in (90, 180):
        w = past[past.invoice_date >= as_of - pd.Timedelta(days=days)].groupby("customer_id")
        t[f"orders_last_{days}d"] = w.invoice.nunique().reindex(t.index).fillna(0)
        t[f"spend_last_{days}d"] = w.line_value.sum().reindex(t.index).fillna(0)
    t["days_between_orders"] = np.where(t.frequency > 1, (t.last_purchase - t.first_purchase).dt.days / (t.frequency - 1), np.nan)
    t["distinct_products"] = past.groupby("customer_id").stock_code.nunique().reindex(t.index)
    t["is_uk"] = (t.country == "United Kingdom").astype(int)
    return t


def labels(sales: pd.DataFrame, start: pd.Timestamp, days: int) -> pd.DataFrame:
    fut = sales[(sales.invoice_date >= start) & (sales.invoice_date < start + pd.Timedelta(days=days))]
    g = fut.groupby("customer_id")
    return pd.DataFrame({"future_orders": g.invoice.nunique(), "future_spend": g.line_value.sum()})


def dataset(sales, returns, as_of, horizon_days):
    X = features(sales, returns, as_of)
    y = labels(sales, as_of, horizon_days).reindex(X.index).fillna(0)
    X["churned"] = (y.future_orders == 0).astype(int)
    X["future_spend"] = y.future_spend
    return X


def fit_models(train: pd.DataFrame, seed: int = 0):
    clf = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, random_state=seed)
    clf.fit(train[FEATURES], train.churned)
    reg = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, max_leaf_nodes=15, loss="poisson",
                                        random_state=seed)
    reg.fit(train[FEATURES], train.future_spend)
    return clf, reg


def evaluate(clf, reg, test: pd.DataFrame) -> dict:
    p = clf.predict_proba(test[FEATURES])[:, 1]
    pred = np.clip(reg.predict(test[FEATURES]), 0, None)
    # benchmark: spend in the next window = spend in the same-length previous window (persistence)
    naive = test["spend_last_180d"]
    top = test.assign(pred=pred).nlargest(int(len(test) * 0.2), "pred")
    return {
        "churn AUC": roc_auc_score(test.churned, p),
        "churn AUC (recency only)": roc_auc_score(test.churned, test.recency_days),
        "spend MAE (model)": mean_absolute_error(test.future_spend, pred),
        "spend MAE (last 180d = next 180d)": mean_absolute_error(test.future_spend, naive),
        "top 20% predicted: share of actual future revenue": top.future_spend.sum() / test.future_spend.sum(),
    }


# ---------------------------------------------------------------------------------------------
# Probabilistic model: BG/NBD (Fader, Hardie & Lee, 2005) for repeat purchasing
# ---------------------------------------------------------------------------------------------
def summary(invoices: pd.DataFrame, end: pd.Timestamp) -> pd.DataFrame:
    """Per-customer BG/NBD inputs from invoices before `end` (daily resolution):
    frequency = repeat purchase days, recency = days between first and last purchase, T = customer age in days."""
    from lifetimes.utils import summary_data_from_transaction_data
    inv = invoices[invoices.invoice_date < end].assign(date=lambda d: d.invoice_date.dt.normalize())
    s = summary_data_from_transaction_data(inv, "customer_id", "date", monetary_value_col="value",
                                           observation_period_end=end - pd.Timedelta(days=1), freq="D")
    return s


def fit_bgnbd(s: pd.DataFrame, penalizer: float = 0.001):
    from lifetimes import BetaGeoFitter
    return BetaGeoFitter(penalizer_coef=penalizer).fit(s["frequency"], s["recency"], s["T"])


def expected_aov(invoices: pd.DataFrame, end: pd.Timestamp, k: float = 3) -> pd.Series:
    """Average order value per customer, shrunk towards the overall median for customers with few orders."""
    h = invoices[invoices.invoice_date < end].groupby("customer_id").value.agg(["mean", "count"])
    prior = invoices[invoices.invoice_date < end].value.median()
    return (h["mean"] * h["count"] + prior * k) / (h["count"] + k)


def score_customers(bgf, s: pd.DataFrame, aov: pd.Series, horizon_days: int) -> pd.DataFrame:
    out = pd.DataFrame(index=s.index)
    out["expected_orders"] = bgf.conditional_expected_number_of_purchases_up_to_time(horizon_days, s["frequency"], s["recency"], s["T"])
    out["p_alive"] = bgf.conditional_probability_alive(s["frequency"], s["recency"], s["T"])
    out["expected_aov"] = aov.reindex(s.index)
    out["predicted_value"] = out.expected_orders * out.expected_aov
    return out
