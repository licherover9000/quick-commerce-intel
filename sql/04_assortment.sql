-- ============================================================
-- 04_assortment.sql — availability & who wins each category
--   1. basket coverage + in-stock rate per platform
--   2. category leadership: which platform is cheapest most often per category
-- ============================================================

CREATE SCHEMA IF NOT EXISTS mart;

-- ---------- coverage & availability ----------
CREATE OR REPLACE TABLE mart.assortment AS
SELECT
    platform,
    COUNT(*)                                          AS basket_items_listed,
    SUM(available)                                     AS in_stock,
    ROUND(100.0 * SUM(available) / COUNT(*), 1)        AS in_stock_pct
FROM staging.prices
GROUP BY platform
ORDER BY in_stock_pct DESC;

-- ---------- category leadership map ----------
-- For each category, how many products each platform is cheapest on.
-- This surfaces where challengers (Flipkart Minutes, Amazon Now) actually win.
CREATE OR REPLACE TABLE mart.category_leaders AS
WITH wins AS (
    SELECT c.category, c.platform, COUNT(*) AS wins
    FROM mart.cheapest_per_product c
    WHERE c.price_rank = 1
    GROUP BY c.category, c.platform
)
SELECT
    category,
    platform,
    wins,
    ROUND(100.0 * wins / SUM(wins) OVER (PARTITION BY category), 1) AS share_of_category_wins,
    RANK() OVER (PARTITION BY category ORDER BY wins DESC)          AS category_rank
FROM wins
ORDER BY category, wins DESC;

SELECT * FROM mart.assortment;
