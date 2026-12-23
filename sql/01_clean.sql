-- Raw rows. legacy_pos stamps are UTC (end in Z), app stamps are IST.
CREATE TABLE raw AS SELECT * FROM read_csv('raw/orders.csv', header=true, types={'created_at':'VARCHAR'});
CREATE TABLE std AS
SELECT order_id, customer_id, store_id, rider_id, status, gmv, discount, delivery_fee, promised_minutes, delivered_minutes, is_test,
 CASE lower(trim(city)) WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai'
   WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
   WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
   WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city,
 CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP)
   + CASE WHEN created_at LIKE '%Z' THEN INTERVAL 330 MINUTE ELSE INTERVAL 0 MINUTE END AS ts_ist
FROM raw;
CREATE TABLE dedup AS SELECT DISTINCT * FROM std;
CREATE TABLE clean AS SELECT * FROM dedup WHERE NOT is_test;
CREATE TABLE refunds AS
SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refund FROM clean WHERE status='REFUNDED' GROUP BY 1;
CREATE TABLE cost AS SELECT * FROM read_csv('raw/cost_rider_by_hour.csv');
CREATE TABLE stores AS SELECT * FROM read_csv('raw/stores.csv');
CREATE TABLE exp AS SELECT * FROM read_csv('raw/experiment_assignment.csv');
CREATE TABLE d AS
SELECT c.order_id, c.customer_id, c.store_id, c.city, c.ts_ist, hour(c.ts_ist)<4 AS night,
 c.ts_ist >= TIMESTAMP '2026-09-28' AS since_launch, c.gmv, c.discount, c.delivery_fee,
 coalesce(r.refund,0) AS refund, c.delivered_minutes <= c.promised_minutes AS on_time,
 0.22*(c.gmv-c.discount)+c.delivery_fee-k.rider_cost_per_order-7 AS variable_margin, e.experiment_group AS grp
FROM clean c LEFT JOIN refunds r USING(order_id)
JOIN cost k ON k.hour=hour(c.ts_ist) LEFT JOIN exp e USING(customer_id)
WHERE c.status='DELIVERED';
-- every night-enabled store, every night since launch (8 weeks), even with no orders
CREATE TABLE store_nights AS
SELECT store_id, city, CAST(n AS DATE) AS night_date, 2300.0 AS store_cost
FROM stores, generate_series(TIMESTAMP '2026-09-28', TIMESTAMP '2026-11-22', INTERVAL 1 DAY) g(n)
WHERE night_enabled;
