"""Run from the repo root: python src/run.py"""
import re, pathlib, duckdb
con = duckdb.connect()
con.execute(pathlib.Path("sql/01_clean.sql").read_text())
q = pathlib.Path("sql/02_questions.sql").read_text()
out = ["# Answer table\n"]
for label, sql in re.findall(r"-- (Q\d+\|.*)\n([\s\S]*?;)", q):
    n, title = label.split("|")
    df = con.execute(sql).df()
    print(n, title); print(df.to_string(index=False))
    out.append(f"## {n}. {title}\n\n```\n{df.to_string(index=False)}\n```\n\n```sql\n{sql}\n```\n")
pathlib.Path("outputs/answers.md").write_text("\n".join(out))
con.execute("COPY (SELECT order_id,customer_id,store_id,city,ts_ist,week,hr,hour_band,grp,is_night,since_launch,gmv,discount,delivery_fee,refund,on_time,net_revenue,rider_cost,store_cost,cm FROM econ) TO 'app/orders.parquet' (FORMAT parquet, COMPRESSION zstd)")
