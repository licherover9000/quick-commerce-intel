-- ============================================================
-- 02_leaderboard.sql — who is cheapest?
--   1. cheapest platform per product (by unit_price)  -> win-rate
--   2. total matched-basket cost per platform
-- Window functions: RANK() OVER (PARTITION BY product ORDER BY unit_price).
-- ============================================================

CREATE SCHEMA IF NOT EXISTS mart;

-- ---------- cheapest platform per available product ----------
CREATE OR REPLACE TABLE mart.cheapest_per_product AS
SELECT
    product_id, category, product_name, platform, unit_price, selling_price,
    RANK() OVER (PARTITION BY product_id ORDER BY unit_price ASC) AS price_rank,
    MIN(unit_price) OVER (PARTITION BY product_id)               AS best_unit_price,
    ROUND(100.0 * (unit_price - MIN(unit_price) OVER (PARTITION BY product_id))
          / NULLIF(MIN(unit_price) OVER (PARTITION BY product_id), 0), 1)
                                                                 AS pct_above_cheapest
FROM staging.prices
WHERE available = 1 AND unit_price IS NOT NULL;

-- ---------- platform win-rate (share of products where it is cheapest) ----------
CREATE OR REPLACE TABLE mart.platform_winrate AS
WITH winners AS (
    SELECT platform, COUNT(*) AS wins
    FROM mart.cheapest_per_product
    WHERE price_rank = 1
    GROUP BY platform
),
contested AS (  -- products stocked by >=2 platforms, so "cheapest" is meaningful
    SELECT COUNT(*) AS n_contested FROM (
        SELECT product_id FROM mart.cheapest_per_product
        GROUP BY product_id HAVING COUNT(*) >= 2
    )
)
SELECT
    p.platform,
    COALESCE(w.wins, 0)                                          AS times_cheapest,
    (SELECT n_contested FROM contested)                          AS contested_products,
    ROUND(100.0 * COALESCE(w.wins, 0)
          / NULLIF((SELECT n_contested FROM contested), 0), 1)   AS win_rate_pct
FROM (SELECT DISTINCT platform FROM staging.prices) p
LEFT JOIN winners w USING (platform)
ORDER BY win_rate_pct DESC NULLS LAST;

-- ---------- total basket cost per platform (only items the platform stocks) ----------
CREATE OR REPLACE TABLE mart.basket_cost AS
SELECT
    platform,
    COUNT(*)                                          AS items_available,
    ROUND(SUM(selling_price), 0)                       AS basket_cost_inr,
    ROUND(AVG(discount_pct), 1)                         AS avg_discount_pct,
    ROUND(SUM(mrp - selling_price), 0)                 AS total_savings_vs_mrp
FROM staging.prices
WHERE available = 1 AND selling_price IS NOT NULL
GROUP BY platform
ORDER BY basket_cost_inr ASC;

SELECT * FROM mart.platform_winrate;
