"""Load and clean the UCI Online Retail II transactions."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW_FILE = ROOT / "data/raw/online_retail_ii.csv.gz"

# Stock codes that are not products: postage, fees, manual adjustments, samples, vouchers, tests
NON_PRODUCT_CODES = {"POST", "DOT", "M", "C2", "D", "S", "B", "BANK CHARGES", "ADJUST", "ADJUST2", "AMAZONFEE",
                     "PADS", "CRUK", "TEST001", "TEST002", "SP1002"}


def load_raw(path: Path | str = RAW_FILE) -> pd.DataFrame:
    df = pd.read_csv(path, dtype={"invoice": str, "stock_code": str, "description": str},
                     parse_dates=["invoice_date"])
    df["customer_id"] = df["customer_id"].astype("Int64")
    return df


def is_non_product(codes: pd.Series) -> pd.Series:
    c = codes.str.upper().str.strip()
    return c.isin(NON_PRODUCT_CODES) | c.str.startswith("GIFT_")


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Apply cleaning rules in order and record what each rule removes.

    Returns (sales, returns, audit):
      sales   - product purchase lines with a known customer (one row per invoice line)
      returns - cancellation lines (invoice starting with 'C') with a known customer, value as a positive number
      audit   - rows and revenue removed at each step
    """
    df = raw.copy()
    df["line_value"] = df.quantity * df.price
    steps, audit = [], []

    def log(name, mask):
        audit.append({"step": name, "rows_removed": int(mask.sum()),
                      "value_removed": float(df.loc[mask, "line_value"].abs().sum())})

    m = df.duplicated(); log("Exact duplicate lines", m); df = df[~m]
    m = df.invoice.str.startswith("A"); log("Bad-debt adjustments (invoice 'A…')", m); df = df[~m]
    canc = df.invoice.str.startswith("C")
    returns = df[canc & df.customer_id.notna() & ~is_non_product(df.stock_code)].copy()
    returns["line_value"] = -returns["line_value"]
    log("Cancellations / returns (kept separately)", canc); df = df[~canc]
    m = (df.quantity <= 0) | (df.price <= 0); log("Zero or negative quantity / price", m); df = df[~m]
    m = is_non_product(df.stock_code); log("Non-product codes (postage, fees, vouchers…)", m); df = df[~m]
    m = df.customer_id.isna(); log("No customer ID (guest checkout)", m); df = df[~m]

    sales = df.reset_index(drop=True)
    audit = pd.DataFrame(audit)
    return sales, returns.reset_index(drop=True), audit


def invoices(sales: pd.DataFrame) -> pd.DataFrame:
    """One row per invoice (order) with its customer, date, country and value."""
    return (sales.groupby("invoice")
            .agg(customer_id=("customer_id", "first"), invoice_date=("invoice_date", "min"),
                 country=("country", "first"), value=("line_value", "sum"), lines=("stock_code", "count"))
            .reset_index())
