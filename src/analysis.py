"""Experiment, scenarios, habit (bonus) and forecast. Run from repo root after run.py."""
import pathlib, duckdb, numpy as np, pandas as pd
from scipy import stats
import statsmodels.formula.api as smf

con = duckdb.connect(); con.execute(pathlib.Path("sql/01_clean.sql").read_text())
o = con.execute("SELECT * FROM econ").df()
a = con.execute("SELECT customer_id, experiment_group grp, city, date_diff('day', signup_date, DATE '2026-09-28') tenure FROM assign JOIN customers USING (customer_id)").df()
o["var_cm"] = o.net_revenue - o.rider_cost - 7.0          # excludes fixed store cost
post, pre = o[o.since_launch], o[~o.since_launch]
night = post[post.is_night]

def per_user(df, name, col=None):
    g = df.groupby("customer_id")
    s = g.size() if col is None else g[col].sum()
    a[name] = a.customer_id.map(s).fillna(0)

per_user(pre, "pre_orders"); per_user(pre, "pre_gmv", "gmv")
per_user(night, "night_orders"); per_user(night, "night_var_cm", "var_cm")
per_user(post, "all_orders"); per_user(post, "all_var_cm", "var_cm"); per_user(post, "net_cm_after_refund", "var_cm")
per_user(post[~post.is_night], "day_orders"); per_user(post, "refund", "refund")
a["net_cm_after_refund"] -= 0.22 * a.refund
a["converted"] = (a.night_orders > 0).astype(float)
TR, CT = a[a.grp == "free_delivery"], a[a.grp == "control"]

def show(title, df):
    print(f"\n### {title}\n{df.to_string(index=False)}")
    text.append(f"## {title}\n\n```\n{df.to_string(index=False)}\n```\n")
    df.to_csv(f"outputs/{title.split()[0].lower()}.csv", index=False)

def diff(col):
    t, c = TR[col], CT[col]; d = t.mean() - c.mean()
    se = np.sqrt(t.var()/len(t) + c.var()/len(c))
    return dict(metric=col, control=c.mean(), free=t.mean(), diff=d, ci_low=d-1.96*se, ci_high=d+1.96*se,
                lift_pct=100*d/c.mean() if c.mean() else np.nan, p=2*stats.norm.sf(abs(d/se)))
text = ["# Analysis outputs\n"]

srm = stats.chisquare([len(TR), len(CT)]).pvalue
city = stats.chi2_contingency(pd.crosstab(a.city, a.grp))[1]
bal = pd.DataFrame([diff(c) for c in ["tenure", "pre_orders", "pre_gmv"]]).round(4)
bal.loc[len(bal)] = ["sample_ratio_mismatch", len(CT), len(TR), len(TR)-len(CT), np.nan, np.nan, np.nan, round(srm, 4)]
bal.loc[len(bal)] = ["city_mix_chi2", np.nan, np.nan, np.nan, np.nan, np.nan, np.nan, round(city, 4)]
show("Balance checks", bal)

show("Effects per assigned user", pd.DataFrame([diff(c) for c in ["converted", "night_orders", "day_orders", "all_orders",
     "night_var_cm", "all_var_cm", "net_cm_after_refund"]]).round(4))

# AOV and margin per night order: ratio metrics, so cluster standard errors by customer
n = night.assign(free=(night.grp == "free_delivery").astype(int))
rows = []
for col in ["gmv", "var_cm", "cm"]:
    m = smf.ols(f"{col} ~ free", n).fit(cov_type="cluster", cov_kwds={"groups": pd.factorize(n.customer_id)[0]})
    lo, hi = m.conf_int().loc["free"]
    rows.append(dict(metric=f"night_{col}_per_order", control=m.params.Intercept, free=m.params.Intercept+m.params.free,
                     diff=m.params.free, ci_low=lo, ci_high=hi, p=m.pvalues.free))
show("Ratio metrics per night order", pd.DataFrame(rows).round(4))

# CUPED: use pre-period orders to tighten the frequency estimate
theta = np.cov(a.night_orders, a.pre_orders)[0, 1] / a.pre_orders.var()
a["night_orders_cuped"] = a.night_orders - theta*(a.pre_orders - a.pre_orders.mean())
TR, CT = a[a.grp == "free_delivery"], a[a.grp == "control"]
show("CUPED night orders per user", pd.DataFrame([diff("night_orders_cuped")]).round(4))

# Novelty: lift by week since launch
weeks = sorted(night.week.unique()); rows = []
for i, w in enumerate(weeks, 1):
    k = night[night.week == w].groupby("customer_id").size()
    a["wk"] = a.customer_id.map(k).fillna(0)
    TR, CT = a[a.grp == "free_delivery"], a[a.grp == "control"]
    r = diff("wk"); rows.append(dict(week=i, control=r["control"], free=r["free"], lift_pct=r["lift_pct"],
        lift_ci_low=100*r["ci_low"]/r["control"], lift_ci_high=100*r["ci_high"]/r["control"]))
wk = pd.DataFrame(rows).round(4); show("Novelty by week", wk)
slope = stats.linregress(wk.week, wk.lift_pct)
print("lift slope pts/week", slope.slope, "p", slope.pvalue)
text.append(f"Lift slope: {slope.slope:.2f} points per week (p = {slope.pvalue:.4f}).\n")

# Break-even and trend
nights = 56; stores = 16
w = night.groupby("week").agg(orders=("gmv", "size"), var_cm=("var_cm", "sum"), cm=("cm", "sum")).reset_index()
w["per_store_night"] = w.orders/(stores*7); w["cm_per_order"] = w.cm/w.orders
w["week"] = w.week.dt.strftime("%Y-%m-%d")
show("Weekly night economics", w.round(2))
sc = []
for g in ["control", "free_delivery"]:
    x = night[night.grp == g]; share = (a.grp == g).mean()
    rate = len(x)/share/(stores*nights); unit = x.var_cm.mean()     # as if the whole base got this policy
    sc.append(dict(policy=g, orders_per_store_night=rate, var_cm_per_order=unit, breakeven_orders=2300/unit,
                   cm_per_order=unit-2300/rate, monthly_cm_lakh=(rate*unit-2300)*stores*30/1e5))
show("Scenarios if rolled out to everyone", pd.DataFrame(sc).round(2))

s = night.groupby(["city", "store_id"]).size().div(nights).rename("orders_per_night").reset_index()
s["cm_per_night"] = s.orders_per_night*night.var_cm.mean() - 2300
show("Store night economics", s.round(1))

# Robustness: regression adjusted for the small tenure imbalance
a["free"] = (a.grp == "free_delivery").astype(int)
rows = []
for col in ["night_orders", "converted", "all_var_cm"]:
    m = smf.ols(f"{col} ~ free + tenure + pre_orders + C(city)", a).fit(cov_type="HC1")
    lo, hi = m.conf_int().loc["free"]
    rows.append(dict(metric=col, adjusted_diff=m.params.free, ci_low=lo, ci_high=hi, p=m.pvalues.free))
show("Adjusted effects (tenure, prior orders, city)", pd.DataFrame(rows).round(4))

# City options at today's fee (control behaviour), with 4 or fewer night stores
ctl = night[night.grp == "control"]; share = (a.grp == "control").mean(); rows = []
for city, x in ctl.groupby("city"):
    daily, unit = len(x)/share/nights, x.var_cm.mean()
    for k in [4, 3, 2]:
        rows.append(dict(city=city, night_stores=k, orders_per_store=daily/k, cm_per_order=unit-2300*k/daily,
                         monthly_cm_lakh=(daily*unit-2300*k)*30/1e5))
show("City options (assumes no demand lost when stores close)", pd.DataFrame(rows).round(2))

# Bonus 1: habit. (a) causal: experiment effect on day orders is above. (b) adopters vs non-adopters, diff-in-diff
a["adopter"] = np.where(a.night_orders > 0, "night adopter", "non-adopter")
h = a.groupby("adopter").agg(users=("customer_id", "size"), pre_day=("pre_orders", "mean"), post_day=("day_orders", "mean")).reset_index()
h["change"] = h.post_day - h.pre_day
show("Habit diff-in-diff (8 weeks before vs after)", h.round(3))

# Bonus 2: 4-week forecast of daily night orders: linear trend + weekday, 14-day holdout
d = night.groupby(night.ts_ist.dt.normalize()).size().rename("y").reset_index()
d["t"] = np.arange(len(d)); d["dow"] = d.ts_ist.dt.dayofweek
bt = smf.ols("y ~ t + C(dow)", d.iloc[:-14]).fit().predict(d.iloc[-14:])
mape = float((abs(bt - d.y.iloc[-14:])/d.y.iloc[-14:]).mean()*100)
naive = float((abs(d.y.iloc[-21:-14].tolist()*2 - d.y.iloc[-14:])/d.y.iloc[-14:]).mean()*100)
fut = pd.DataFrame({"ts_ist": pd.date_range(d.ts_ist.max()+pd.Timedelta(days=1), periods=28)})
fut["t"] = np.arange(len(d), len(d)+28); fut["dow"] = fut.ts_ist.dt.dayofweek
p = smf.ols("y ~ t + C(dow)", d).fit().get_prediction(fut).summary_frame(alpha=0.2)
fut["forecast"], fut["low80"], fut["high80"] = p["mean"].values, p.obs_ci_lower.values, p.obs_ci_upper.values
fut[["ts_ist", "forecast", "low80", "high80"]].round({"forecast": 1, "low80": 1, "high80": 1}).to_csv("app/forecast.csv", index=False)
fw = fut.assign(week=np.repeat([1, 2, 3, 4], 7)).groupby("week")[["forecast"]].sum().reset_index()
show("Forecast night orders by week", fw.round(0))
note = f"Holdout MAPE {mape:.1f}% (seasonal-naive baseline {naive:.1f}%)."; print(note); text.append(note)
pathlib.Path("outputs/analysis.md").write_text("\n".join(text))
