# 🎯 Customer Segmentation & Lifetime Value: Who to Keep, Grow and Win Back

**One million transactions from a UK online gift retailer → transparent cleaning → RFM segments with a marketing
playbook → cohort retention → a validated forecast of every customer's next-6-month value → an interactive
campaign-targeting tool.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?logo=scikitlearn&logoColor=white)
![lifetimes](https://img.shields.io/badge/BG%2FNBD-lifetimes-6a4ce2)
![Streamlit](https://img.shields.io/badge/Streamlit-app-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/tests-pytest%20passing-2ea44f)

---

## 1. Why I built this

In my [sales KPI project](https://github.com/jananidevu/olist-sales-kpi-dashboard), only 3% of customers ever came
back. That made me ask the next question every marketing team faces: **once you have customers, who do you spend money
keeping?** A blanket discount wastes budget on people who would buy anyway and misses valuable customers who are quietly
leaving.

This project builds what a CRM team actually needs: **segments they can act on, a forecast they can trust, and a
tool to turn both into a campaign list.**

## 2. The brief

| | |
|---|---|
| **Stakeholder** | CRM / retention marketing manager |
| **Questions** | Who are our customers? Who is worth the most? Who is about to leave? Which approach predicts this best? What is a win-back campaign worth? |
| **Data** | UCI *Online Retail II*: 1,067,371 invoice lines, Dec 2009 – Dec 2011 |

Full scope and definitions: **[docs/project_scope.md](docs/project_scope.md)**

## 3. Key findings

| | Finding |
|---|---|
| 👑 **Concentration** | **Champions (27% of customers) generate 72% of revenue.** The top 1% of customers alone generate 32%. |
| ⚠️ **Leakage** | **443 "Can't lose them" customers** (£1.24m past revenue) last ordered ~1 year ago. |
| 🔁 **Retention** | 77% of customers ordered again. The 2nd order usually comes within **~2 months** (median 56 days). |
| 🤖 **Prediction** | A probabilistic **BG/NBD model beat gradient boosting and a recency rule** on unseen months (AUC 0.81 vs 0.78 vs 0.77). It predicted **7,611 purchases vs 7,735 actual**. |
| 🎯 **Targeting** | The top 20% of customers by predicted value hold **76% of next-period revenue**. |
| 💷 **Win-back case** | **96 high-value customers have gone quiet: ~£217k of value at risk.** £20-per-customer outreach pays back ~5.6× at just 5% recovery. |

## 4. Key visuals

**Segments: share of customers vs share of revenue**

![Segments](images/02_segments_customers_vs_revenue.png)

**Monthly cohort retention**

![Cohorts](images/04_cohort_retention.png)

**BG/NBD calibration on unseen months (predicted vs actual purchases by decile)**

![Calibration](images/06_bgnbd_calibration.png)

**Targeting power: share of future revenue captured when ranking customers by predicted value**

![Value capture](images/07_value_capture.png)

**Who to act on: past value vs predicted value**

![Priority map](images/08_priority_map.png)

## 5. The targeting tool

The tool lets a marketer pick priority groups, segments, countries and a minimum spend, then set the campaign cost and
expected recovery. It shows audience size, value at risk and campaign ROI live, and exports the customer list as a CSV.

![Targeting tool](images/09_targeting_tool_app.png)

```bash
streamlit run app/targeting_tool.py
```

## 6. Approach

| Stage | Notebook | What I did |
|---|---|---|
| **1. Cleaning** | [01_cleaning](notebooks/01_cleaning.ipynb) | Removed the overlap between the two source sheets. Applied 6 logged rules (duplicates, bad-debt adjustments, returns kept separately, invalid lines, non-product codes, guest checkouts), with a waterfall of rows and revenue removed. |
| **2. RFM segmentation** | [02_rfm_segmentation](notebooks/02_rfm_segmentation.ipynb) | Quintile R/F/M scores mapped to 9 named segments, each with a marketing action. Cross-checked against **k-means** clusters on log-RFM. |
| **3. Cohorts** | [03_cohorts_and_repeat](notebooks/03_cohorts_and_repeat.ipynb) | Monthly cohort retention heatmap, time to second order, revenue concentration and seasonality. |
| **4. Predicting value** | [04_predicting_customer_value](notebooks/04_predicting_customer_value.ipynb) | **Time-split validation** of a recency rule, gradient boosting (13 features) and **BG/NBD**. Calibration and targeting curves, customer scoring, priority groups and campaign ROI scenarios. |

**Modelling choices I'd defend in an interview:**
- **No leakage.** Features come only from before the cut-off date, and the ML model is trained on an *earlier*
  window than it is tested on.
- **Compared against baselines.** A 13-feature ML model barely beat "days since last order", while the domain-specific
  BG/NBD model did best. More complex isn't automatically better.
- **Honest about limits.** BG/NBD under-predicts total spend in a Christmas-heavy window, so I use it for **ranking**,
  not as a revenue forecast.

Reusable package [`src/segkit/`](src/segkit) (cleaning, RFM, models) with `pytest` tests covering the cleaning rules,
RFM scoring and model sanity.

## 7. Recommendations

1. **Personal win-back for the 96 "Win back now" customers**, timed for August–September, before the gift peak.
2. **Protect the 1,075 high-value active customers** with service and early access, not discounts.
3. **Automated win-back journey for the 1,417 "At risk" customers.**
4. **Onboarding focused on the first 60 days**, when second orders happen.
5. **Refresh scores monthly**, and keep a random hold-out group in every campaign to measure true uplift.

One-page version: **[reports/executive_summary.md](reports/executive_summary.md)**

## 8. Data

Chen, D. (2019). *Online Retail II* [Dataset]. UCI Machine Learning Repository. Licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Transactions of a UK-based, registered non-store online
retailer of giftware (many customers are wholesalers), 1 Dec 2009 – 9 Dec 2011. Column definitions:
[docs/data_dictionary.md](docs/data_dictionary.md).

## 9. Limitations

- Guest checkouts (22% of lines) can't be attributed to customers.
- Gross revenue, not margin.
- BG/NBD ignores seasonality, so it is used for ranking rather than totals.
- Campaign recovery rates are scenarios. Validate them with an A/B hold-out before scaling.

## Repository structure

```
customer-segmentation-clv/
├── app/targeting_tool.py              # Streamlit audience builder
├── data/
│   ├── raw/online_retail_ii.csv.gz    # UCI Online Retail II (both sheets, overlap removed)
│   └── processed/                     # clean lines, invoices, RFM segments, customer scores
├── docs/                              # project scope, data dictionary
├── images/
├── notebooks/                         # 01 → 04
├── reports/executive_summary.md
├── src/segkit/                        # clean, rfm, model, plotting
└── tests/test_segkit.py
```

## How to run

```bash
git clone https://github.com/jananidevu/customer-segmentation-clv.git
cd customer-segmentation-clv
pip install -r requirements.txt
jupyter notebook notebooks/          # run 01 → 04 in order
streamlit run app/targeting_tool.py
pytest -q
```

---

**Janani Devu** · Master of Data Science, RMIT University ·
[LinkedIn](https://www.linkedin.com/in/janani-devu-861b84224) · jananidevu@gmail.com
