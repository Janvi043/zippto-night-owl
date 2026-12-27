-- Q1|Delivered orders after cleaning (16 weeks)
SELECT count(*) AS delivered_orders FROM econ;
-- Q2|Net GMV by city since launch, ranked
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM econ WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3|Night share of orders since launch (%)
SELECT round(100*avg(is_night::INT),2) AS night_share_pct FROM econ WHERE since_launch;
-- Q4|AOV (GMV), night vs day, since launch
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(avg(gmv),2) AS aov FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q5|On-time %, night vs day, since launch
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(100*avg(on_time),2) AS on_time_pct FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q6|Contribution margin per order, night vs day, since launch
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(avg(cm),2) AS cm_per_order FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q7|Night contribution margin per order by city (most negative first)
SELECT city, round(avg(cm),2) AS night_cm_per_order FROM econ WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
-- Q8|Night repeat rate (%)
SELECT round(100*avg((k>=2)::INT),2) AS repeat_pct, count(*) AS night_customers FROM (SELECT customer_id, count(*) k FROM econ WHERE since_launch AND is_night GROUP BY 1);
-- Q9|Refund rate (% of GMV), night vs day, since launch
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
-- Q10|Duplicate rows removed
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup) AS duplicate_rows;
-- Q11|Raw rows stamped in UTC
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12|Night orders per assigned user by group since launch, and % lift
WITH g AS (SELECT a.experiment_group AS grp, count(*) AS users, sum(coalesce(k,0)) AS night_orders, sum(coalesce(k,0))*1.0/count(*) AS per_user
  FROM assign a LEFT JOIN (SELECT customer_id, count(*) k FROM econ WHERE is_night AND since_launch GROUP BY 1) o USING (customer_id) GROUP BY 1)
SELECT grp, users, night_orders, round(per_user,4) AS night_orders_per_user,
  round(100*(per_user/max(per_user) FILTER (WHERE grp='control') OVER ()-1),2) AS lift_vs_control_pct FROM g ORDER BY grp;
