# Project Scope: Customer Segmentation & Lifetime Value

**Author:** Janani Devu · **Version:** 1.0 (December 2026) · **Status:** Complete

---

## 1. Background and motivation

In my sales KPI project, only 3% of marketplace customers ever came back. That raised the natural next question:
**once a business has customers, how does it decide who to keep, who to grow and who to let go?** Marketing budgets are
limited. Sending the same discount to everyone wastes money on customers who would have bought anyway and misses the
valuable ones who are quietly leaving.

This project answers that for a real online gift retailer with two years of transactions. It goes from raw invoice
lines to **named customer segments**, a **validated forecast of each customer's next-6-month value**, and a **targeting
tool** a marketing team could use to build a campaign list.

## 2. Stakeholders and decisions

| | |
|---|---|
| **Primary stakeholder** | CRM / retention marketing manager |
| **Secondary** | Account managers (wholesale customers), finance (campaign budget), e-commerce lead |
| **Decisions supported** | Which customers to target with which message; how much to spend per customer; how to size the expected return of a win-back campaign |

## 3. Business questions

| # | Question | Where answered |
|---|---|---|
| Q1 | What is the clean, customer-level view of two years of transactions? | Notebook 01 |
| Q2 | Which customer segments exist, and how much revenue does each hold? | Notebook 02 |
| Q3 | What should marketing do with each segment? | Notebook 02 |
| Q4 | Do new customers come back, how quickly, and how concentrated is revenue? | Notebook 03 |
| Q5 | Which approach best predicts who will buy again and how much they'll spend? | Notebook 04 |
| Q6 | Which customers are high-value but fading, and what is a win-back campaign worth? | Notebook 04, app |

## 4. Scope

**In scope**
- All transactions 1 Dec 2009 – 9 Dec 2011 with a customer ID (5,852 customers, 36,594 orders)
- Returns netted against customer spend
- RFM scoring and segmentation, k-means cross-check, cohort retention, revenue concentration
- Predictive modelling with a time-based validation: recency rule vs gradient boosting vs BG/NBD
- Customer-level scores, priority groups, campaign ROI scenarios and an interactive targeting tool

**Out of scope**
- Guest-checkout transactions (no customer ID, 22% of lines)
- Product recommendations and market-basket analysis
- Margin (no cost data). All values are gross revenue in £
- Running a real campaign (recovery rates are scenarios to be tested)

## 5. Data

| Source | Content | Licence |
|---|---|---|
| UCI Machine Learning Repository, *Online Retail II* (Chen, 2019) | 1,067,371 invoice lines from a UK-based online giftware retailer, Dec 2009 – Dec 2011 | CC BY 4.0 |

## 6. Key definitions

| Term | Definition |
|---|---|
| Order | A distinct invoice number (excluding cancellations) |
| Monetary | Gross product spend minus returns, per customer (floored at 0) |
| Recency | Days from the customer's last order to 10 Dec 2011 |
| R / F / M scores | Quintiles 1–5 (5 = best); FM = rounded-up average of F and M |
| Predicted 6-month value | BG/NBD expected orders in 180 days × average order value (shrunk towards the median) |
| Value at risk | Past spend per 6 months − predicted value (if positive) |
| Win back now | Top-20% spender, no order for 90+ days, predicted value < 50% of past rate |

## 7. Success criteria

| Criterion | Target | Result |
|---|---|---|
| Transparent cleaning | Every rule logged with rows and revenue removed | ✅ Audit table and waterfall |
| Actionable segments | Named segments with a clear action each | ✅ 9 segments + playbook |
| Honest prediction | Beat simple baselines on unseen months | ✅ BG/NBD AUC 0.81 vs 0.77 (recency rule) |
| Targeting power | Top 20% by prediction captures most future revenue | ✅ 76% |
| Usable output | Self-serve audience builder with CSV export | ✅ Streamlit targeting tool |

## 8. Limitations

- BG/NBD assumes stable buying rates and misses seasonality, so the predictions are used for ranking and targeting, not
  as a revenue forecast.
- Many customers are wholesalers. Consumer retailers would show lower retention and smaller order values.
- The data is 2009–2011. The method transfers to any transaction log; the specific numbers do not.
