"""Checks for cleaning, RFM scoring and the value model. Run with:  pytest -q"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from segkit.clean import clean, is_non_product, invoices, load_raw  # noqa: E402
from segkit.rfm import rfm_table, score, SEGMENT_RULES  # noqa: E402
from segkit.model import summary, fit_bgnbd, expected_aov, score_customers  # noqa: E402


def toy():
    rows = [  # invoice, stock, qty, date, price, customer
        ("1001", "85123A", 2, "2011-01-05", 3.0, 1), ("1001", "POST", 1, "2011-01-05", 18.0, 1),
        ("1002", "22423", 1, "2011-03-01", 12.0, 1), ("C1003", "22423", -1, "2011-03-05", 12.0, 1),
        ("1004", "84879", 10, "2011-02-01", 1.5, 2), ("1004", "84879", 10, "2011-02-01", 1.5, 2),  # duplicate line
        ("1005", "21232", 3, "2011-02-10", 1.0, None), ("A1006", "B", 1, "2011-02-11", 100.0, None),
        ("1007", "GIFT_0001_20", 1, "2011-02-12", 20.0, 3), ("1008", "21232", 0, "2011-02-12", 1.0, 3),
    ]
    df = pd.DataFrame(rows, columns=["invoice", "stock_code", "quantity", "invoice_date", "price", "customer_id"])
    df["invoice_date"] = pd.to_datetime(df.invoice_date)
    df["customer_id"] = df.customer_id.astype("Int64")
    df["description"], df["country"] = "x", "United Kingdom"
    return df


def test_cleaning_rules():
    sales, returns, audit = clean(toy())
    assert set(sales.invoice) == {"1001", "1002", "1004"}
    assert not sales.stock_code.isin(["POST"]).any()
    assert len(sales[sales.invoice == "1004"]) == 1              # duplicate removed
    assert returns.line_value.tolist() == [12.0]                  # return kept as positive value
    assert audit.rows_removed.sum() == len(toy()) - len(sales)


def test_non_product_codes():
    assert is_non_product(pd.Series(["POST", "gift_0001_10", "BANK CHARGES", "85123A"])).tolist() == [True, True, True, False]


def test_rfm_and_segments():
    sales, returns, _ = clean(toy())
    t = rfm_table(sales, pd.Timestamp("2011-04-01"), returns)
    assert t.loc[1, "frequency"] == 2 and t.loc[1, "monetary"] == pytest.approx(6.0)  # 6 + 12 - 12 returned
    assert t.loc[2, "recency_days"] == 59
    big = pd.DataFrame({"recency_days": np.arange(100), "frequency": np.arange(100, 0, -1),
                        "monetary": np.arange(100, 0, -1) * 10.0})
    s = score(big)
    assert s[["R", "F", "M"]].isin(range(1, 6)).all().all()
    assert (s.segment != "Unassigned").all()
    assert s.loc[0, "segment"] == "Champions" and s.loc[99, "segment"] == "Hibernating / lost"


def test_bgnbd_on_real_data_is_sane():
    sales, _, _ = clean(load_raw())
    inv = invoices(sales)
    cut = pd.Timestamp("2011-06-12")
    s = summary(inv, cut)
    assert (s["recency"] <= s["T"]).all()
    sc = score_customers(fit_bgnbd(s), s, expected_aov(inv, cut), 180)
    assert (sc.expected_orders >= 0).all() and sc.predicted_value.notna().all()
    assert 5000 < sc.expected_orders.sum() < 12000
