"""Customer Targeting Tool: build a campaign audience from RFM segments and predicted value.

Run from the repository root:
    streamlit run app/targeting_tool.py
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Customer Targeting Tool", page_icon="🎯", layout="wide")
SEG_ORDER = ["Champions", "Loyal customers", "Can't lose them", "Potential loyalists", "Needs attention", "At risk",
             "New customers", "About to sleep", "Hibernating / lost"]


@st.cache_data
def load():
    c = pd.read_csv(ROOT / "data/processed/customer_scores.csv", index_col=0)
    c.index.name = "customer_id"
    return c


cust = load()

st.title("🎯 Customer Targeting Tool")
st.caption("Build a campaign audience for an online gift retailer (UCI Online Retail II, 5,852 identified customers). "
           "Segments come from RFM scoring; predicted 6-month value comes from a BG/NBD repeat-purchase model "
           "(see notebooks 02 and 04). Scored as at 10 Dec 2011. Values in £.")

# ------------------------------------------------------------------ sidebar
st.sidebar.header("Audience")
priorities = sorted(cust.priority.unique())
pick_p = st.sidebar.multiselect("Priority group", priorities, default=[priorities[0]])
segs = [s for s in SEG_ORDER if s in set(cust.segment)]
pick_s = st.sidebar.multiselect("RFM segment", segs, placeholder="All segments")
countries = cust.country.value_counts().index.tolist()
pick_c = st.sidebar.multiselect("Country", countries, placeholder="All countries")
min_value = st.sidebar.slider("Minimum past spend (£)", 0, 20000, 0, 250)

st.sidebar.header("Campaign economics")
cost = st.sidebar.number_input("Cost per customer contacted (£)", 0.0, 200.0, 20.0, 1.0)
recovery = st.sidebar.slider("Expected share of value-at-risk recovered", 0.0, 0.5, 0.10, 0.01, format="%.2f")
uplift = st.sidebar.slider("Expected uplift on predicted value (active customers)", 0.0, 0.3, 0.05, 0.01, format="%.2f")

aud = cust.copy()
if pick_p:
    aud = aud[aud.priority.isin(pick_p)]
if pick_s:
    aud = aud[aud.segment.isin(pick_s)]
if pick_c:
    aud = aud[aud.country.isin(pick_c)]
aud = aud[aud.monetary >= min_value]

if aud.empty:
    st.warning("No customers match these filters."); st.stop()

# ------------------------------------------------------------------ KPIs
gain = aud.value_at_risk.sum() * recovery + aud.predicted_value.sum() * uplift
spend = cost * len(aud)
c = st.columns(5)
c[0].metric("Customers in audience", f"{len(aud):,}", f"{len(aud) / len(cust):.0%} of base", delta_color="off")
c[1].metric("Past revenue (24 months)", f"£{aud.monetary.sum():,.0f}", f"{aud.monetary.sum() / cust.monetary.sum():.0%} of total", delta_color="off")
c[2].metric("Predicted value, next 6 months", f"£{aud.predicted_value.sum():,.0f}")
c[3].metric("6-month value at risk", f"£{aud.value_at_risk.sum():,.0f}")
c[4].metric("Campaign return", f"{gain / spend:.1f}×" if spend else "n/a",
            f"£{gain - spend:,.0f} net", delta_color="normal" if gain >= spend else "inverse")

# ------------------------------------------------------------------ charts
left, right = st.columns([1, 1.2])
with left:
    st.subheader("Audience by RFM segment")
    by = aud.groupby("segment").agg(customers=("R", "size"), past_revenue=("monetary", "sum")).reset_index()
    st.altair_chart(alt.Chart(by).mark_bar(color="#257de0", cornerRadiusEnd=2).encode(
        y=alt.Y("segment:N", sort=SEG_ORDER, title=None), x=alt.X("past_revenue:Q", title="Past revenue (£)", axis=alt.Axis(format="~s")),
        tooltip=["segment", alt.Tooltip("customers:Q", format=","), alt.Tooltip("past_revenue:Q", format=",.0f")]
    ).properties(height=300), width="stretch")
with right:
    st.subheader("Past vs predicted value")
    pts = aud.reset_index().assign(past6=lambda d: d.hist_6m_value.clip(lower=10), pred=lambda d: d.predicted_value.clip(lower=10))
    st.altair_chart(alt.Chart(pts.head(3000)).mark_circle(size=28, opacity=0.6).encode(
        x=alt.X("past6:Q", scale=alt.Scale(type="log"), title="Past spend per 6 months (£, log)"),
        y=alt.Y("pred:Q", scale=alt.Scale(type="log"), title="Predicted next 6 months (£, log)"),
        color=alt.Color("segment:N", sort=SEG_ORDER, legend=alt.Legend(orient="bottom", columns=3, title=None)),
        tooltip=["customer_id", "segment", "country", alt.Tooltip("monetary:Q", format=",.0f", title="past spend"),
                 alt.Tooltip("predicted_value:Q", format=",.0f", title="predicted 6m"), alt.Tooltip("recency_days:Q", title="days since last order")]
    ).properties(height=300), width="stretch")

# ------------------------------------------------------------------ table + download
st.subheader("Audience list (sorted by value at risk)")
cols = {"segment": "Segment", "priority": "Priority", "country": "Country", "recency_days": "Days since last order",
        "frequency": "Orders", "monetary": "Past spend £", "predicted_value": "Predicted 6m £", "value_at_risk": "Value at risk £"}
table = aud.sort_values(["value_at_risk", "monetary"], ascending=False)[list(cols)].rename(columns=cols)
st.dataframe(table.head(500).style.format({"Past spend £": "{:,.0f}", "Predicted 6m £": "{:,.0f}", "Value at risk £": "{:,.0f}"}),
             width="stretch", height=320)
st.download_button("Download audience (CSV)", table.to_csv().encode(), "campaign_audience.csv", "text/csv")

with st.expander("How the numbers are calculated"):
    st.markdown("""
* **Segments:** RFM quintile scores (recency, frequency, monetary) mapped to nine named segments.
* **Predicted 6-month value:** BG/NBD expected orders in the next 180 days × the customer's average order value,
  shrunk towards the median for customers with few orders.
* **Value at risk:** past spend per 6 months minus predicted value (if positive).
* **Campaign return:** (value at risk × recovery % + predicted value × uplift %) ÷ (cost × customers). These are
  scenario inputs; validate with a randomised hold-out group before scaling.
""")
