CREATE VIEW customer_summary AS
SELECT c.customer_id,
       c.gender,
       c.age,
       c.city,
       c.state,
       c.acquisition_channel,
       COUNT(DISTINCT o.order_id) AS orders_count,
       ROUND(SUM(CASE WHEN o.order_status = 'Delivered' THEN o.total_amount ELSE 0 END), 2) AS total_revenue,
       ROUND(AVG(CASE WHEN o.order_status = 'Delivered' THEN o.total_amount END), 2) AS avg_order_value
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.gender, c.age, c.city, c.state, c.acquisition_channel;

CREATE VIEW product_performance AS
SELECT p.product_id,
       p.product_name,
       p.category,
       p.subcategory,
       p.brand,
       COUNT(DISTINCT o.order_id) AS order_lines,
       SUM(o.quantity) AS units_sold,
       ROUND(SUM(o.total_amount), 2) AS revenue
FROM products p
LEFT JOIN orders o ON p.product_id = o.product_id
GROUP BY p.product_id, p.product_name, p.category, p.subcategory, p.brand;

CREATE VIEW funnel_summary AS
SELECT COUNT(*) AS sessions,
       SUM(added_to_cart) AS carts_created,
       SUM(purchased) AS purchases,
       ROUND(AVG(purchased), 4) AS session_conversion_rate,
       ROUND(
           1.0 * SUM(CASE WHEN added_to_cart = 1 AND purchased = 0 THEN 1 ELSE 0 END) /
           NULLIF(SUM(CASE WHEN added_to_cart = 1 THEN 1 ELSE 0 END), 0),
           4
       ) AS cart_abandonment_rate
FROM sessions;

CREATE VIEW repeat_customer_analysis AS
SELECT customer_id,
       CASE WHEN COUNT(DISTINCT order_id) > 1 THEN 'Repeat' ELSE 'New' END AS customer_type,
       COUNT(DISTINCT order_id) AS order_count,
       ROUND(SUM(total_amount), 2) AS total_spent,
       MIN(order_date) AS first_order_date,
       MAX(order_date) AS last_order_date
FROM orders
WHERE order_status = 'Delivered'
GROUP BY customer_id;
