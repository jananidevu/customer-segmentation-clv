"""RFM features, scoring and named segments."""
from __future__ import annotations

import numpy as np
import pandas as pd

# Classic RFM segment map on recency score (R) and a combined frequency/monetary score (FM), each 1-5.
# Order matters: the first matching rule wins.
SEGMENT_RULES = [
    ("Champions",          lambda r, fm: (r >= 4) & (fm >= 4)),
    ("Loyal customers",    lambda r, fm: (r >= 3) & (fm >= 4)),
    ("Can't lose them",    lambda r, fm: (r <= 2) & (fm >= 4)),
    ("Potential loyalists", lambda r, fm: (r >= 4) & (fm >= 2)),
    ("Needs attention",    lambda r, fm: (r == 3) & (fm >= 2)),
    ("At risk",            lambda r, fm: (r <= 2) & (fm >= 2)),
    ("New customers",      lambda r, fm: (r >= 4) & (fm == 1)),
    ("About to sleep",     lambda r, fm: (r == 3) & (fm == 1)),
    ("Hibernating / lost", lambda r, fm: (r <= 2) & (fm == 1)),
]

SEGMENT_ACTIONS = {
    "Champions": "Reward and retain: VIP perks, early access, referral asks. Don't over-discount.",
    "Loyal customers": "Upsell and cross-sell; loyalty program; ask for reviews.",
    "Can't lose them": "High value but lapsing: personal win-back outreach now, strongest offer.",
    "Potential loyalists": "Nurture to the second and third order: membership offer, recommendations.",
    "Needs attention": "Time-limited, personalised offer before they slip further.",
    "At risk": "Win-back campaign with reminders of past favourites; moderate incentive.",
    "New customers": "Onboarding series; make the second purchase easy.",
    "About to sleep": "Low-cost reactivation (newsletter, bestsellers); don't spend heavily.",
    "Hibernating / lost": "Lowest priority: include only in cheap broad campaigns.",
}


def rfm_table(sales: pd.DataFrame, as_of: pd.Timestamp, returns: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per-customer recency (days since last purchase), frequency (distinct invoices), monetary (net spend)."""
    g = sales[sales.invoice_date < as_of].groupby("customer_id")
    t = pd.DataFrame({
        "first_purchase": g.invoice_date.min(),
        "last_purchase": g.invoice_date.max(),
        "frequency": g.invoice.nunique(),
        "gross_spend": g.line_value.sum(),
        "country": g.country.agg(lambda s: s.mode().iat[0]),
    })
    if returns is not None:
        r = returns[returns.invoice_date < as_of].groupby("customer_id").line_value.sum()
        t["returns"] = r.reindex(t.index).fillna(0.0)
    else:
        t["returns"] = 0.0
    t["monetary"] = (t.gross_spend - t.returns).clip(lower=0)
    t["recency_days"] = (as_of - t.last_purchase).dt.days
    t["tenure_days"] = (as_of - t.first_purchase).dt.days
    t["avg_order_value"] = t.gross_spend / t.frequency
    return t


def score(t: pd.DataFrame) -> pd.DataFrame:
    """Quintile scores 1-5 (5 = best). Ranks first so ties don't break the quintiles."""
    out = t.copy()
    out["R"] = pd.qcut(out.recency_days.rank(method="first", ascending=False), 5, labels=range(1, 6)).astype(int)
    out["F"] = pd.qcut(out.frequency.rank(method="first"), 5, labels=range(1, 6)).astype(int)
    out["M"] = pd.qcut(out.monetary.rank(method="first"), 5, labels=range(1, 6)).astype(int)
    out["FM"] = np.ceil((out.F + out.M) / 2).astype(int)
    out["segment"] = "Unassigned"
    assigned = pd.Series(False, index=out.index)
    for name, rule in SEGMENT_RULES:
        m = rule(out.R, out.FM) & ~assigned
        out.loc[m, "segment"] = name
        assigned |= m
    return out


def segment_summary(scored: pd.DataFrame) -> pd.DataFrame:
    order = [s for s, _ in SEGMENT_RULES]
    g = scored.groupby("segment")
    s = pd.DataFrame({
        "customers": g.size(), "revenue": g.monetary.sum(),
        "avg_recency_days": g.recency_days.mean(), "avg_orders": g.frequency.mean(),
        "avg_spend": g.monetary.mean(),
    }).reindex(order).dropna(how="all")
    s["share_customers"] = s.customers / s.customers.sum()
    s["share_revenue"] = s.revenue / s.revenue.sum()
    s["action"] = s.index.map(SEGMENT_ACTIONS)
    return s
