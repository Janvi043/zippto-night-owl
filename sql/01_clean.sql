CREATE OR REPLACE TABLE raw AS SELECT * FROM read_csv('data/orders.csv.gz', all_varchar=true);
CREATE OR REPLACE TABLE stores AS SELECT * FROM read_csv('data/stores.csv');
CREATE OR REPLACE TABLE assign AS SELECT * FROM read_csv('data/experiment_assignment.csv');
CREATE OR REPLACE TABLE customers AS SELECT * FROM read_csv('data/customers.csv');
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv('data/cost_rider_by_hour.csv');

-- 1. Standardise time zone (trailing Z = UTC, +05:30 to IST) and city spelling
CREATE OR REPLACE TABLE typed AS
SELECT order_id, regexp_replace(order_id,'-R$','') AS base_id, customer_id, store_id, rider_id, status,
  CASE WHEN created_at LIKE '%Z' THEN rtrim(created_at,'Z')::TIMESTAMP + INTERVAL 330 MINUTE
       ELSE created_at::TIMESTAMP END AS ts_ist,
  CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
       WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
       WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
       WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
  gmv::DOUBLE AS gmv, discount::DOUBLE AS discount, delivery_fee::DOUBLE AS delivery_fee,
  promised_minutes::DOUBLE AS promised_minutes, delivered_minutes::DOUBLE AS delivered_minutes,
  upper(is_test)='TRUE' AS is_test
FROM raw;

-- 2. Remove duplicates: one row per (order_id, status)
CREATE OR REPLACE TABLE dedup AS
SELECT * FROM typed QUALIFY row_number() OVER (PARTITION BY order_id, status ORDER BY ts_ist)=1;

-- 3. Remove test orders
CREATE OR REPLACE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;

-- 4. One row per delivered order. Refund rows are stamped 6h later than the order,
--    so refunds are joined by order id and take the ORDER's time, never their own.
CREATE OR REPLACE TABLE orders AS
WITH ref AS (SELECT base_id, -sum(gmv) AS refund FROM clean WHERE status='REFUNDED' GROUP BY 1)
SELECT c.order_id, c.customer_id, c.store_id, c.city, c.ts_ist,
  hour(c.ts_ist) AS hr, hour(c.ts_ist)<4 AS is_night,
  c.ts_ist>=TIMESTAMP '2026-09-28' AS since_launch,
  CASE WHEN hour(c.ts_ist)<4 THEN '00-04 Night' WHEN hour(c.ts_ist)<6 THEN '04-06 Dawn'
       WHEN hour(c.ts_ist)<11 THEN '06-11 Morning' WHEN hour(c.ts_ist)<17 THEN '11-17 Afternoon'
       WHEN hour(c.ts_ist)<22 THEN '17-22 Evening' ELSE '22-24 Late' END AS hour_band,
  date_trunc('week', c.ts_ist)::DATE AS week, a.experiment_group AS grp,
  c.gmv, c.discount, c.delivery_fee, coalesce(ref.refund,0) AS refund,
  (c.delivered_minutes<=c.promised_minutes)::INT AS on_time, r.rider_cost_per_order AS rider_cost
FROM clean c
JOIN rider_cost r ON r.hour=hour(c.ts_ist)
LEFT JOIN ref ON ref.base_id=c.order_id
LEFT JOIN assign a USING (customer_id)
WHERE c.status='DELIVERED';

-- 5. Night store cost: every night-enabled store, every night since launch, spread over its orders
CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, d::DATE AS night, 2300.0 AS store_cost
FROM stores s, range(TIMESTAMP '2026-09-28', TIMESTAMP '2026-11-23', INTERVAL 1 DAY) t(d)
WHERE s.night_enabled;

CREATE OR REPLACE TABLE econ AS
WITH n AS (SELECT store_id, ts_ist::DATE AS night, count(*) k FROM orders
           WHERE is_night AND since_launch GROUP BY 1,2),
idle AS (SELECT city, sum(store_cost) FILTER (WHERE n.k IS NULL) AS idle_cost
         FROM store_nights s LEFT JOIN n USING (store_id,night) GROUP BY 1),
city_n AS (SELECT city, sum(k) k FROM n JOIN stores USING (store_id) GROUP BY 1)
-- busy store-nights: cost split over that night's orders; idle store-nights: spread over the city's night orders
SELECT o.*,
  CASE WHEN o.is_night AND o.since_launch
       THEN 2300.0/n.k + coalesce(idle.idle_cost,0)/city_n.k ELSE 0 END AS store_cost,
  0.22*(o.gmv-o.discount)+o.delivery_fee AS net_revenue
FROM orders o
LEFT JOIN n ON n.store_id=o.store_id AND n.night=o.ts_ist::DATE
LEFT JOIN idle ON idle.city=o.city
LEFT JOIN city_n ON city_n.city=o.city;

ALTER TABLE econ ADD COLUMN cm DOUBLE;
UPDATE econ SET cm = net_revenue - rider_cost - 7.0 - store_cost;
