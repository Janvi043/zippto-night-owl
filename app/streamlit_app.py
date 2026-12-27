import pathlib
import pandas as pd, plotly.express as px, streamlit as st

HERE = pathlib.Path(__file__).parent
st.set_page_config(page_title="Zippto Night Owl", layout="wide")

@st.cache_data
def load():
    d = pd.read_parquet(HERE / "orders.parquet")
    d["week"] = pd.to_datetime(d.week).dt.date
    d["date"] = d.ts_ist.dt.date
    return d

d = load()
st.title("Zippto Night Owl: are late-night orders making money?")
st.caption("Cleaned, delivered orders. Times in IST. Night = 00:00–04:00. Night delivery launched 28 Sep 2026.")

sb = st.sidebar
period = sb.radio("Period", ["Since launch", "Before launch", "All 16 weeks"])
if period != "All 16 weeks":
    d = d[d.since_launch == (period == "Since launch")]
for col, label in [("city", "City"), ("hour_band", "Hour band"), ("week", "Week starting"), ("grp", "Experiment group")]:
    pick = sb.multiselect(label, sorted(d[col].unique()), placeholder="All")
    if pick:
        d = d[d[col].isin(pick)]
if d.empty:
    st.info("No orders match these filters.")
    st.stop()

def metrics(x):
    per_cust = x.groupby("customer_id").size()
    return {"Orders": len(x), "GMV (₹)": x.gmv.sum(), "AOV (₹)": x.gmv.mean(),
            "Margin / order (₹)": x.cm.mean(), "Repeat rate (%)": 100 * (per_cust >= 2).mean(),
            "On-time (%)": 100 * x.on_time.mean()}

m = metrics(d)
for c, (k, v) in zip(st.columns(6), m.items()):
    c.metric(k, f"{v:,.0f}" if k in ("Orders", "GMV (₹)") else f"{v:,.2f}")
st.caption("Repeat rate = share of customers in the current selection with 2 or more orders.")

metric = st.selectbox("Chart metric", list(m), index=3)

def table(by):
    return pd.DataFrame([{by: k, **metrics(x)} for k, x in d.groupby(by)])

left, right = st.columns(2)
for col, by in [(left, "week"), (right, "hour_band")]:
    t = table(by)
    fig = px.line(t, x=by, y=metric, markers=True) if by == "week" else px.bar(t, x=by, y=metric)
    col.plotly_chart(fig)

st.subheader("Drill down: city → store → day → orders")
st.dataframe(table("city").round(2), hide_index=True)
city = st.selectbox("City", sorted(d.city.unique()))
d = d[d.city == city]
st.dataframe(table("store_id").round(2), hide_index=True)
store = st.selectbox("Store", sorted(d.store_id.unique()))
d = d[d.store_id == store]
st.dataframe(table("date").round(2), hide_index=True)
day = st.selectbox("Day", sorted(d.date.unique(), reverse=True))
st.dataframe(d[d.date == day][["order_id", "ts_ist", "grp", "gmv", "discount", "delivery_fee", "refund",
                               "rider_cost", "store_cost", "cm"]].sort_values("ts_ist").round(2), hide_index=True)

st.subheader("Night orders: 4-week forecast (80% interval)")
f = pd.read_csv(HERE / "forecast.csv")
st.plotly_chart(px.line(f, x="ts_ist", y=["forecast", "low80", "high80"]))
st.caption("All cities, not affected by the filters. A simple seasonal-naive baseline did slightly better on holdout.")
