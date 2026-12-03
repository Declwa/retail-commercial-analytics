-- 1. Commercial performance by country

SELECT
    c.country,
    ROUND(SUM(t.revenue), 2) AS net_revenue,
    COUNT(DISTINCT CASE
        WHEN t.is_cancelled = 0 AND t.is_return = 0
        THEN t.invoice
    END) AS orders
FROM transactions AS t
JOIN countries AS c
    ON t.country_id = c.country_id
JOIN products AS p
    ON t.stockcode = p.stockcode
WHERE p.is_merchandise = 1
GROUP BY c.country
ORDER BY net_revenue DESC;


-- 2. Monthly revenue and growth using CTE and LAG

WITH monthly_sales AS (
    SELECT
        STRFTIME('%Y-%m', t.invoicedate) AS year_month,
        SUM(t.revenue) AS revenue
    FROM transactions AS t
    JOIN products AS p
        ON t.stockcode = p.stockcode
    WHERE p.is_merchandise = 1
    GROUP BY STRFTIME('%Y-%m', t.invoicedate)
),
monthly_comparison AS (
    SELECT
        year_month,
        revenue,
        LAG(revenue, 1) OVER (
            ORDER BY year_month
        ) AS previous_month,
        LAG(revenue, 12) OVER (
            ORDER BY year_month
        ) AS previous_year
    FROM monthly_sales
)
SELECT
    year_month,
    ROUND(revenue, 2) AS net_revenue,
    ROUND(
        100.0 * (revenue - previous_month)
        / NULLIF(previous_month, 0), 2
    ) AS mom_growth_pct,
    ROUND(
        100.0 * (revenue - previous_year)
        / NULLIF(previous_year, 0), 2
    ) AS yoy_growth_pct
FROM monthly_comparison
ORDER BY year_month;


-- 3. Product profitability ranking

WITH product_profit AS (
    SELECT
        p.stockcode,
        p.description,
        SUM(t.revenue) AS revenue,
        SUM(t.gross_profit) AS gross_profit
    FROM transactions AS t
    JOIN products AS p
        ON t.stockcode = p.stockcode
    WHERE p.is_merchandise = 1
        AND t.gross_profit IS NOT NULL
    GROUP BY p.stockcode, p.description
)
SELECT
    stockcode,
    description,
    ROUND(revenue, 2) AS net_revenue,
    ROUND(gross_profit, 2) AS simulated_profit,
    ROUND(
        100.0 * gross_profit / NULLIF(revenue, 0), 2
    ) AS simulated_margin_pct,
    DENSE_RANK() OVER (
        ORDER BY gross_profit DESC
    ) AS profit_rank
FROM product_profit
ORDER BY profit_rank
LIMIT 20;


-- 4. Customer segment performance

SELECT
    c.segment,
    COUNT(DISTINCT c.customer_id) AS customers,
    ROUND(SUM(t.revenue), 2) AS net_revenue,
    ROUND(
        SUM(t.revenue) / COUNT(DISTINCT c.customer_id), 2
    ) AS revenue_per_customer
FROM transactions AS t
JOIN customers AS c
    ON t.customer_id = c.customer_id
JOIN products AS p
    ON t.stockcode = p.stockcode
WHERE p.is_merchandise = 1
    AND c.segment IS NOT NULL
GROUP BY c.segment
ORDER BY net_revenue DESC;


-- 5. Customer revenue concentration

WITH customer_revenue AS (
    SELECT
        t.customer_id,
        SUM(t.revenue) AS revenue
    FROM transactions AS t
    JOIN products AS p
        ON t.stockcode = p.stockcode
    WHERE p.is_merchandise = 1
        AND t.customer_id IS NOT NULL
    GROUP BY t.customer_id
)
SELECT
    customer_id,
    ROUND(revenue, 2) AS net_revenue,
    ROUND(
        100.0 * revenue / NULLIF(SUM(revenue) OVER (), 0),
        2
    ) AS revenue_share_pct,
    ROUND(
        100.0 * SUM(revenue) OVER (
            ORDER BY revenue DESC, customer_id
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) / NULLIF(SUM(revenue) OVER (), 0),
        2
    ) AS cumulative_revenue_pct
FROM customer_revenue
ORDER BY revenue DESC, customer_id
LIMIT 20;