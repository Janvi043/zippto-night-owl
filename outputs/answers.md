# Answer table

## Q1. Delivered orders after cleaning (16 weeks)

```
 delivered_orders
           316981
```

```sql
SELECT count(*) AS delivered_orders FROM econ;
```

## Q2. Net GMV by city since launch, ranked

```
     city     net_gmv
Bengaluru 32123771.74
   Mumbai 29164027.49
 Gurugram 17017372.66
Hyderabad 16815852.52
```

```sql
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM econ WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
```

## Q3. Night share of orders since launch (%)

```
 night_share_pct
           16.89
```

```sql
SELECT round(100*avg(is_night::INT),2) AS night_share_pct FROM econ WHERE since_launch;
```

## Q4. AOV (GMV), night vs day, since launch

```
period    aov
 night 475.08
   day 575.30
```

```sql
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(avg(gmv),2) AS aov FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q5. On-time %, night vs day, since launch

```
period  on_time_pct
 night        80.31
   day        66.58
```

```sql
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(100*avg(on_time),2) AS on_time_pct FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q6. Contribution margin per order, night vs day, since launch

```
period  cm_per_order
 night        -21.52
   day         97.17
```

```sql
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(avg(cm),2) AS cm_per_order FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q7. Night contribution margin per order by city (most negative first)

```
     city  night_cm_per_order
Hyderabad              -52.14
 Gurugram              -50.65
   Mumbai               -9.41
Bengaluru               -1.77
```

```sql
SELECT city, round(avg(cm),2) AS night_cm_per_order FROM econ WHERE since_launch AND is_night GROUP BY 1 ORDER BY 2;
```

## Q8. Night repeat rate (%)

```
 repeat_pct  night_customers
      85.72             8968
```

```sql
SELECT round(100*avg((k>=2)::INT),2) AS repeat_pct, count(*) AS night_customers FROM (SELECT customer_id, count(*) k FROM econ WHERE since_launch AND is_night GROUP BY 1);
```

## Q9. Refund rate (% of GMV), night vs day, since launch

```
period  refund_rate_pct
 night            2.719
   day            1.810
```

```sql
SELECT CASE WHEN is_night THEN 'night' ELSE 'day' END AS period, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM econ WHERE since_launch GROUP BY 1 ORDER BY 1 DESC;
```

## Q10. Duplicate rows removed

```
 duplicate_rows
           3702
```

```sql
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup) AS duplicate_rows;
```

## Q11. Raw rows stamped in UTC

```
 utc_rows
   102224
```

```sql
SELECT count(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z';
```

## Q12. Night orders per assigned user by group since launch, and % lift

```
          grp  users  night_orders  night_orders_per_user  lift_vs_control_pct
      control  20902       13589.0                 0.6501                 0.00
free_delivery  21098       15754.0                 0.7467                14.85
```

```sql
WITH g AS (SELECT a.experiment_group AS grp, count(*) AS users, sum(coalesce(k,0)) AS night_orders, sum(coalesce(k,0))*1.0/count(*) AS per_user
  FROM assign a LEFT JOIN (SELECT customer_id, count(*) k FROM econ WHERE is_night AND since_launch GROUP BY 1) o USING (customer_id) GROUP BY 1)
SELECT grp, users, night_orders, round(per_user,4) AS night_orders_per_user,
  round(100*(per_user/max(per_user) FILTER (WHERE grp='control') OVER ()-1),2) AS lift_vs_control_pct FROM g ORDER BY grp;
```
