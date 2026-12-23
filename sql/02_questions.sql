-- Q1
SELECT count(*) AS delivered_orders FROM d;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM d WHERE since_launch GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg(night::INT),2) AS night_share_pct FROM d WHERE since_launch;
-- Q4
SELECT night, round(avg(gmv),2) AS aov FROM d WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q5
SELECT night, round(100*avg(on_time::INT),2) AS on_time_pct FROM d WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q6
SELECT night, round((sum(variable_margin) - CASE WHEN night THEN (SELECT sum(store_cost) FROM store_nights) ELSE 0 END)/count(*),2) AS cm_per_order
FROM d WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q7
SELECT o.city, round((o.vm-s.sc)/o.n,2) AS night_cm_per_order FROM
 (SELECT city, sum(variable_margin) vm, count(*) n FROM d WHERE since_launch AND night GROUP BY 1) o
 JOIN (SELECT city, sum(store_cost) sc FROM store_nights GROUP BY 1) s USING(city) ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::INT),2) AS night_repeat_pct FROM
 (SELECT customer_id, count(*) n FROM d WHERE since_launch AND night GROUP BY 1);
-- Q9
SELECT night, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM d WHERE since_launch GROUP BY 1 ORDER BY 1;
-- Q10
SELECT (SELECT count(*) FROM std) - (SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS raw_utc_rows FROM raw WHERE created_at LIKE '%Z';
-- Q12
SELECT e.experiment_group, count(DISTINCT e.customer_id) AS assigned, count(d.order_id) AS night_orders,
 round(count(d.order_id)::DOUBLE/count(DISTINCT e.customer_id),4) AS per_user
FROM exp e LEFT JOIN d ON d.customer_id=e.customer_id AND d.night AND d.since_launch GROUP BY 1 ORDER BY 1;
