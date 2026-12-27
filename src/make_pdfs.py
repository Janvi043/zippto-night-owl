"""Builds report/report.pdf and report/cfo_memo.pdf. Run from repo root after run.py and analysis.py."""
import pathlib, duckdb, pandas as pd
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

con = duckdb.connect(); con.execute(pathlib.Path("sql/01_clean.sql").read_text())
ss = getSampleStyleSheet()
ss["BodyText"].fontSize, ss["BodyText"].leading = 9.5, 12.5
H = lambda t: Paragraph(t, ss["Heading2"]); P = lambda t: Paragraph(t, ss["BodyText"]); B = lambda t: Paragraph("• " + t, ss["BodyText"])
def T(rows):
    t = Table([[str(c) for c in r] for r in rows], repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("FONTSIZE", (0,0), (-1,-1), 8), ("GRID", (0,0), (-1,-1), .4, colors.grey), ("BACKGROUND", (0,0), (-1,0), colors.lightgrey)]))
    return t
def Q(sql):
    d = con.execute(sql).df(); return T([list(d.columns)] + d.values.tolist())
def csv(name):
    d = pd.read_csv(f"outputs/{name}.csv")
    if "p" in d: d["p"] = d.p.map(lambda v: "-" if pd.isna(v) else "<0.001" if v < .001 else f"{v:.3f}")
    if "week" in d: d["week"] = d.week.astype(int)
    d = d.round(3).fillna("-")
    return T([list(d.columns)] + d.values.tolist())
def build(path, story): SimpleDocTemplate(path, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=30, bottomMargin=30).build(story)

report = [Paragraph("Zippto Night Owl: analysis report", ss["Title"]),
 P("Verdict: night orders lose Rs 21.52 each since launch. They earn Rs 48.71 before night store cost, which is Rs 70.23 per order. Data: 3 Aug to 22 Nov 2026."),
 H("1. Data quality (M1)"), T([["Issue", "Rows", "Fix", "Rows after"],
  ["Raw file", "340,249", "-", "340,249"],
  ["UTC timestamps (legacy_pos, trailing Z)", "102,224", "+5:30 to IST", "340,249"],
  ["Non-standard city spellings", "102,359", "Mapped to 4 cities", "340,249"],
  ["Duplicate (order_id, status)", "3,702", "Keep one", "336,547"],
  ["Test orders (917 raw; 17 were duplicates)", "900", "Removed", "335,647"],
  ["Refunds as negative rows", "10,005", "Netted onto the order", "-"],
  ["Cancelled orders", "8,661", "Excluded", "316,981 delivered"]]),
 P("Of the 3,702 duplicates, 1,133 are identical as typed; the other 2,569 differ only in city spelling or timestamp format and match exactly once standardised. Refund ids carry an -R suffix and are stamped 6 hours after the order, so each refund takes the order's time. Otherwise refunds of evening orders look like night activity."),
 H("2. Unit economics (M2)"), P("Margin = 22% x (GMV - discount) + delivery fee - rider - Rs 7 packaging - night store cost. Store cost is Rs 2,300 for each of 16 stores x 56 nights, split across that store-night's orders. All 896 store-nights had orders."),
 Q("SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END period, count(*) orders, round(avg(gmv),2) gmv, round(avg(discount),2) discount, round(avg(net_revenue),2) net_rev, round(avg(rider_cost),2) rider, 7 packaging, round(avg(store_cost),2) store, round(avg(cm),2) margin FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC"),
 Spacer(1,6), P("Margin per order by hour band and city, since launch (Rs):"),
 Q("PIVOT (SELECT hour_band, city, cm FROM econ WHERE since_launch) ON city USING round(avg(cm),2) GROUP BY hour_band ORDER BY hour_band"),
 P("Refund sensitivity: the cost sheet's definition leaves refunds out. Deducting 22% of refunded GMV gives night Rs -24.36 (day 94.88); deducting the full refund gives night Rs -34.44 (day 86.76). The conclusion holds either way."),
 H("3. The 12 questions (M3)"), T([["#", "Answer"],
  [1, "316,981 delivered orders"], [2, "Bengaluru 32,123,772; Mumbai 29,164,027; Gurugram 17,017,373; Hyderabad 16,815,853 (Rs)"],
  [3, "16.89%"], [4, "Night Rs 475.08; day Rs 575.30"], [5, "Night 80.31%; day 66.58%"], [6, "Night Rs -21.52; day Rs 97.17"],
  [7, "Hyderabad (Rs -52.14)"], [8, "85.72% of 8,968 night customers"], [9, "Night 2.72%; day 1.81%"], [10, "3,702"], [11, "102,224"],
  [12, "Free 0.7467 vs control 0.6501; lift 14.85%"]]),
 P("Queries: sql/02_questions.sql; results with queries: outputs/answers.md."),
 H("4. Experiment (M4)"), P("Intent-to-treat on all assigned users, 95% intervals. Sample ratio (p = 0.34), city mix (p = 0.49) and prior orders (p = 0.83) are balanced. Signup tenure differs by 3 days (p = 0.009), so effects are also regression-adjusted."),
 csv("effects"), Spacer(1,5), csv("ratio"), Spacer(1,5), csv("adjusted"),
 P("Night AOV is the night_gmv row; errors are clustered by customer. AOV and margin per order compare people who chose to order, so read them as descriptive. Conversion did not move; frequency rose; margin per user fell."),
 P("Novelty: lift in night orders per user by week (%)."), csv("novelty"),
 P("The lift falls about 4.3 points a week (p = 0.002) and was zero in week 8. The 14.85% average overstates the lasting effect."),
 P("Ways the result could be wrong: only 8 weeks; users may share households or hear about the offer (contamination); stores and riders are shared between groups; many metrics were tested, so marginal p-values (all-hours margin) deserve caution."),
 H("5. Options"), P("Behaviour of the control group (fee charged), scaled to all users. Closing stores assumes their demand moves to the remaining ones; this is untested."),
 csv("scenarios"), Spacer(1,5), csv("city"),
 H("6. Bonus: habit and forecast"), P("Free delivery did not change day orders (+0.03 per user, p = 0.28). Night adopters' day orders went from 3.45 to 3.44 (8 weeks before and after) while non-adopters went from 3.40 to 3.44. This comparison is observational, but neither test shows a day-time habit."),
 csv("forecast"), P("Linear trend plus weekday. 14-day holdout error 4.6%, slightly worse than a seasonal-naive 3.9%, so treat it as 'flat to gently falling'."),
 H("7. AI judgment (M7)"),
 B("Where AI helped: Claude (an AI) wrote the cleaning SQL, the analysis code, the dashboard and the first draft of this report."),
 B("Checks: row counts reconcile from raw to delivered; duplicate groups agree after standardising; dashboard night AOV, margin and repeat rate match the SQL."),
 B("Where it was wrong: an early profiling pass reported 1,473 night orders before launch. These were refund rows stamped 6 hours after evening orders. Checking delivered orders alone showed none, and refunds were then tied to the order's time."),
 B("My checks: I ran the pipeline and dashboard on my own computer, and the Ask the data page returned the correct night margin for all four cities."),
 B("The Ask the data page uses Google's Gemini to turn a question into SQL, and shows the query so it can be checked."),
 B("Also: the first analysis script reused the name C, which clashed with the model formula's C() and crashed; it was renamed and rerun.")]

memo = [Paragraph("To: CFO | Night delivery decision | 27 December 2026", ss["Title"]),
 H("Decision"), P("Keep night delivery, but stop waiving the night fee now. Trial 2 night stores instead of 4 in Gurugram and Hyderabad for 6 weeks. Do not expand until night margin per order is positive."),
 H("Where we are"), P("Since 28 September, nights are 16.9% of orders and lose Rs 21.52 each, about Rs 3.4 lakh a month. Day orders earn Rs 97.17. Each night order covers its rider and packaging (+Rs 48.71) but not the store (Rs 70.23)."),
 H("Three pieces of evidence"),
 B("<b>The waiver costs more than it brings.</b> It raised night orders per user 14.9%, but night margin per user before store cost fell Rs 12.48 (95% CI 10.80 to 14.16). The order lift faded from 37% in week 1 to zero in week 8."),
 B("<b>The loss is about store density.</b> Gurugram and Hyderabad stores average 22 to 24 orders a night and lose about Rs 50 per order; Bengaluru averages about 45 and loses Rs 1.77."),
 B("<b>No day-time habit is visible.</b> Night customers do return (85.7% ordered twice or more), but neither the experiment nor the before/after comparison shows extra day orders."),
 H("Expected effect (estimate)"), P("With no waiver and today's stores: about Rs -2.0 lakh a month. With the 2-store trial also working: about Rs +0.8 lakh a month (Bengaluru +0.39, Mumbai -0.05, Gurugram +0.19, Hyderabad +0.26)."),
 H("Risks"),
 B("The 2-store figures assume no lost demand. Break-even only allows about a 13 to 14% loss in those cities."),
 B("Longer delivery distances could hurt on-time performance (now 80.3% at night) and rider cost."),
 B("Removing a waiver users already had may cause more drop-off than the control group suggests. The test ran only 8 weeks."),
 H("Trial gates (week 6)"), P("Keep 2 stores if night margin per order is at least zero, orders are at least 87% of baseline and on-time is at least 75%. Otherwise close night delivery in that city. Review Mumbai, which is near break-even, at the same time.")]
build("report/cfo_memo.pdf", list(memo))
# The submission form wants the memo inside the report, so it is page 1
build("report/report.pdf", memo + [PageBreak()] + report)