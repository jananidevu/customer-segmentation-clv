# Data dictionary

## Raw (`data/raw/online_retail_ii.csv.gz`)
Both sheets of the UCI Excel file combined. The 9-day overlap between sheets (1–9 Dec 2010) was removed; columns
renamed to snake_case.

| Column | Description |
|---|---|
| invoice | 6-digit invoice number; starts with `C` for a cancellation/return, `A` for a bad-debt adjustment |
| stock_code | 5-digit product code (plus optional letter); non-product codes include POST, DOT, M, BANK CHARGES, AMAZONFEE, gift vouchers |
| description | Product name |
| quantity | Units per line (negative on cancellations) |
| invoice_date | Date and time of the invoice |
| price | Unit price in £ |
| customer_id | 5-digit customer number (missing for guest checkouts) |
| country | Customer's country |

## Processed (`data/processed/`)

| File | Grain | Key columns |
|---|---|---|
| `sales_lines.parquet` | Clean purchase line | invoice, stock_code, quantity, invoice_date, price, customer_id, country, line_value |
| `return_lines.parquet` | Return line (customer-linked) | as above; line_value positive = value returned |
| `invoices.parquet` | Order | invoice, customer_id, invoice_date, country, value, lines |
| `cleaning_audit.csv` | Cleaning step | step, rows_removed, value_removed |
| `customer_rfm_segments.csv` | Customer | first/last purchase, frequency, gross_spend, returns, monetary, recency_days, tenure_days, avg_order_value, R, F, M, FM, segment, cluster_name |
| `customer_scores.csv` | Customer | all RFM columns + expected_orders, p_alive, expected_aov, predicted_value (next 180 days), hist_6m_value, value_at_risk, priority |

### Priority groups (`customer_scores.csv`)
| Priority | Rule |
|---|---|
| 1 · Win back now | Top 20% by past spend, no order for 90+ days, predicted value < 50% of past 6-month rate |
| 2 · Protect | Other top-20% spenders |
| 3 · Grow | Predicted value in the top 40% (not already in 1–2) |
| 4 · Low-cost only | Everyone else |
