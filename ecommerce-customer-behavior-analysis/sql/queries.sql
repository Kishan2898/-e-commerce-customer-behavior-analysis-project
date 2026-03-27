-- Total revenue
SELECT ROUND(SUM(total_amount), 2) AS total_revenue
FROM orders
WHERE order_status = 'Delivered';

-- Average order value
SELECT ROUND(AVG(order_value), 2) AS average_order_value
FROM (
    SELECT order_id, SUM(total_amount) AS order_value
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY order_id
);

-- Monthly revenue trend
SELECT strftime('%Y-%m', order_date) AS order_month,
       ROUND(SUM(total_amount), 2) AS monthly_revenue
FROM orders
WHERE order_status = 'Delivered'
GROUP BY strftime('%Y-%m', order_date)
ORDER BY order_month;

-- Repeat customer rate
SELECT ROUND(
    1.0 * COUNT(CASE WHEN order_count > 1 THEN 1 END) / COUNT(*),
    4
) AS repeat_customer_rate
FROM (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
);

-- New vs repeat customer counts
SELECT CASE WHEN order_count = 1 THEN 'New' ELSE 'Repeat' END AS customer_type,
       COUNT(*) AS customer_count
FROM (
    SELECT customer_id, COUNT(DISTINCT order_id) AS order_count
    FROM orders
    WHERE order_status = 'Delivered'
    GROUP BY customer_id
)
GROUP BY customer_type;

-- Top 10 best-selling products
SELECT p.product_name,
       p.category,
       SUM(o.quantity) AS units_sold,
       ROUND(SUM(o.total_amount), 2) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.order_status = 'Delivered'
GROUP BY p.product_name, p.category
ORDER BY revenue DESC
LIMIT 10;

-- Top categories by revenue
SELECT p.category,
       ROUND(SUM(o.total_amount), 2) AS revenue
FROM orders o
JOIN products p ON o.product_id = p.product_id
WHERE o.order_status = 'Delivered'
GROUP BY p.category
ORDER BY revenue DESC;

-- Cart abandonment rate
SELECT ROUND(
    1.0 * SUM(CASE WHEN added_to_cart = 1 AND purchased = 0 THEN 1 ELSE 0 END) /
    NULLIF(SUM(CASE WHEN added_to_cart = 1 THEN 1 ELSE 0 END), 0),
    4
) AS cart_abandonment_rate
FROM sessions;

-- Conversion rate by traffic source
SELECT traffic_source,
       ROUND(AVG(purchased), 4) AS conversion_rate
FROM sessions
GROUP BY traffic_source
ORDER BY conversion_rate DESC;

-- Conversion rate by device type
SELECT device_type,
       ROUND(AVG(purchased), 4) AS conversion_rate
FROM sessions
GROUP BY device_type
ORDER BY conversion_rate DESC;

-- Revenue by city/state
SELECT c.state,
       c.city,
       ROUND(SUM(o.total_amount), 2) AS revenue
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_status = 'Delivered'
GROUP BY c.state, c.city
ORDER BY revenue DESC;

-- Customer lifetime value (basic)
SELECT customer_id,
       ROUND(SUM(total_amount), 2) AS customer_lifetime_value
FROM orders
WHERE order_status = 'Delivered'
GROUP BY customer_id
ORDER BY customer_lifetime_value DESC;

-- Customers with highest purchases
SELECT customer_id,
       COUNT(DISTINCT order_id) AS orders_count,
       ROUND(SUM(total_amount), 2) AS total_spent
FROM orders
WHERE order_status = 'Delivered'
GROUP BY customer_id
ORDER BY total_spent DESC
LIMIT 20;

-- Category-wise repeat purchase rate
SELECT p.category,
       ROUND(AVG(CASE WHEN customer_category_orders > 1 THEN 1.0 ELSE 0 END), 4) AS repeat_purchase_rate
FROM (
    SELECT o.customer_id,
           o.product_id,
           COUNT(DISTINCT o.order_id) AS customer_category_orders
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    WHERE o.order_status = 'Delivered'
    GROUP BY o.customer_id, p.category
) cc
JOIN products p ON cc.product_id = p.product_id
GROUP BY p.category
ORDER BY repeat_purchase_rate DESC;
