-- ============================================================
-- E-commerce Sales & Customer Churn Analysis
-- MySQL 8 / PostgreSQL compatible SQL
-- Dataset: UCI Online Retail (cleaned transactions)
-- ============================================================

-- ---------- Schema ----------
CREATE TABLE transactions (
    invoice_no   VARCHAR(20)   NOT NULL,
    stock_code   VARCHAR(20)   NOT NULL,
    description  VARCHAR(255),
    quantity     INT           NOT NULL,
    invoice_date TIMESTAMP     NOT NULL,
    unit_price   DECIMAL(10,2) NOT NULL,
    customer_id  INT           NOT NULL,
    country      VARCHAR(100),
    revenue      DECIMAL(12,2) NOT NULL
);

CREATE INDEX idx_txn_date     ON transactions (invoice_date);
CREATE INDEX idx_txn_customer ON transactions (customer_id);
CREATE INDEX idx_txn_invoice  ON transactions (invoice_no);

-- ---------- 1. Monthly revenue trend ----------
SELECT
    DATE_TRUNC('month', invoice_date)        AS month,  -- MySQL: DATE_FORMAT(invoice_date,'%Y-%m-01')
    ROUND(SUM(revenue), 2)                   AS revenue,
    COUNT(DISTINCT invoice_no)               AS orders,
    COUNT(DISTINCT customer_id)              AS active_customers,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
FROM transactions
GROUP BY DATE_TRUNC('month', invoice_date)
ORDER BY month;

-- ---------- 2. Top 20 products by revenue ----------
SELECT
    stock_code,
    description,
    ROUND(SUM(revenue), 2)      AS revenue,
    SUM(quantity)               AS units_sold,
    COUNT(DISTINCT invoice_no)  AS orders
FROM transactions
GROUP BY stock_code, description
ORDER BY revenue DESC
LIMIT 20;

-- ---------- 3. Revenue by country ----------
SELECT
    country,
    ROUND(SUM(revenue), 2)      AS revenue,
    COUNT(DISTINCT invoice_no)  AS orders,
    COUNT(DISTINCT customer_id) AS customers,
    ROUND(100.0 * SUM(revenue) / SUM(SUM(revenue)) OVER (), 2) AS revenue_share_pct
FROM transactions
GROUP BY country
ORDER BY revenue DESC;

-- ---------- 4. Repeat customer rate ----------
WITH customer_orders AS (
    SELECT customer_id, COUNT(DISTINCT invoice_no) AS order_count,
           SUM(revenue) AS lifetime_revenue
    FROM transactions
    GROUP BY customer_id
)
SELECT
    COUNT(*)                                                   AS total_customers,
    SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)           AS repeat_customers,
    ROUND(100.0 * SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)
          / COUNT(*), 2)                                       AS repeat_rate_pct,
    ROUND(100.0 * SUM(CASE WHEN order_count > 1 THEN lifetime_revenue ELSE 0 END)
          / SUM(lifetime_revenue), 2)                          AS repeat_revenue_share_pct
FROM customer_orders;

-- ---------- 5. RFM inputs per customer ----------
SELECT
    customer_id,
    MAX(invoice_date)                       AS last_purchase,
    COUNT(DISTINCT invoice_no)              AS frequency,
    ROUND(SUM(revenue), 2)                  AS monetary,
    ROUND(SUM(revenue) / COUNT(DISTINCT invoice_no), 2) AS avg_order_value
FROM transactions
GROUP BY customer_id
ORDER BY monetary DESC;

-- ---------- 6. Monthly cohort retention ----------
WITH first_purchase AS (
    SELECT customer_id,
           DATE_TRUNC('month', MIN(invoice_date)) AS cohort_month
    FROM transactions
    GROUP BY customer_id
),
activity AS (
    SELECT DISTINCT t.customer_id,
           f.cohort_month,
           DATE_TRUNC('month', t.invoice_date) AS activity_month
    FROM transactions t
    JOIN first_purchase f ON f.customer_id = t.customer_id
)
SELECT
    cohort_month,
    activity_month,
    COUNT(DISTINCT customer_id) AS active_customers
FROM activity
GROUP BY cohort_month, activity_month
ORDER BY cohort_month, activity_month;

-- ---------- 7. At-risk customers (no purchase in 90+ days, 3+ past orders) ----------
SELECT
    customer_id,
    MAX(invoice_date)          AS last_purchase,
    COUNT(DISTINCT invoice_no) AS orders,
    ROUND(SUM(revenue), 2)     AS lifetime_revenue
FROM transactions
GROUP BY customer_id
HAVING COUNT(DISTINCT invoice_no) >= 3
   AND MAX(invoice_date) < (SELECT MAX(invoice_date) FROM transactions)
                           - INTERVAL '90 days'  -- MySQL: - INTERVAL 90 DAY
ORDER BY lifetime_revenue DESC;
