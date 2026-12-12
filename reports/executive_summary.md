# Executive summary: Who to keep, who to grow, who to win back

*For: CRM / retention marketing manager · Prepared by: Janani Devu · Data: UK online gift retailer, Dec 2009 – Dec 2011*

## Bottom line
**A quarter of customers produce almost three-quarters of revenue, and about 100 of the most valuable have gone quiet.**
A targeted win-back for that group, timed before the September–November gift season, is the highest-return action
available.

## The customer base (5,852 identified customers, £17.1m gross sales)
| Segment | Customers | Share of revenue | What to do |
|---|---|---|---|
| **Champions** | 1,561 (27%) | **72%** | Reward and retain: VIP perks, early access. Don't over-discount |
| **Loyal customers** | 578 (10%) | 11% | Upsell, cross-sell, loyalty program |
| **Can't lose them** | 443 (8%) | 8% (£1.24m) | **Personal win-back now.** Big past spenders, last order ~1 year ago |
| Potential loyalists | 686 (12%) | 3% | Nurture to the 2nd–3rd order |
| Needs attention | 495 (8%) | 2% | Time-limited personalised offer |
| **At risk** | 1,417 (24%) | 4% | Automated win-back with moderate incentive |
| New / About to sleep / Hibernating | 672 (11%) | <1% | Low-cost broad campaigns only |

## Behaviour
- **Strong repeat buying**, since many customers are wholesalers: 77% of customers ordered again, and ~17–20% of each
  monthly cohort buys in any later month.
- **The 2nd order comes quickly:** median 56 days. Onboarding should focus on the first two months.
- **Extreme concentration:** the top 1% of customers generate 32% of revenue and the top 20% generate 77%.
- **Seasonality:** September–November is the gift peak.

## Prediction (tested on 6 unseen months)
| Model | Finds who buys again (AUC) | Ranks future spend (ρ) |
|---|---|---|
| Recency rule | 0.77 | 0.52 |
| Gradient boosting (13 features) | 0.78 | 0.58 |
| **BG/NBD repeat-purchase model** | **0.81** | **0.63** |

The BG/NBD model predicted **7,611 purchases vs 7,735 actual** (−1.6%). Targeting the top 20% by predicted value
reaches **76% of next-period revenue**.

## The win-back opportunity
- **96 customers** in the top 20% by spend have **not ordered for 90+ days**, and their predicted value is under half
  their past rate. Most are "Can't lose them". Together: **£761k past revenue, ~£217k of 6-month value at risk.**
- **Business case:** at £20 per customer for personal outreach, recovering **5%** of the at-risk value returns
  **~5.6×** the cost, and 10% returns ~11×.

## Recommendations
1. **Account-manager win-back for the 96 "Win back now" customers**, in August–September.
2. **Protect the 1,075 high-value active customers** with service and early access, not discounts.
3. **Automated win-back journey for "At risk"** customers, with a modest incentive.
4. **Refresh scores monthly** with the BG/NBD model, and keep a **random hold-out group** in every campaign to measure
   real uplift.

*Interactive audience builder: [`app/targeting_tool.py`](../app/targeting_tool.py).*
