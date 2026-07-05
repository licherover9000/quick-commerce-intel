-- ============================================================
-- 03_discounts.sql — discount depth vs breadth, by category x platform
--   depth   = average discount % when a product IS discounted
--   breadth = share of stocked products that carry any discount
-- These two tell different stories: a platform can discount a few items very
-- deeply (loss-leaders) or many items shallowly (everyday-low-price).
-- ============================================================

CREATE SCHEMA IF NOT EXISTS mart;

CREATE OR REPLACE TABLE mart.discount_by_cat_platform AS
SELECT
    platform,
    category,
    COUNT(*)                                                    AS items,
    ROUND(AVG(discount_pct), 1)                                 AS avg_discount_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE discount_pct > 0)
          / COUNT(*), 1)                                        AS pct_items_discounted,
    ROUND(AVG(discount_pct) FILTER (WHERE discount_pct > 0), 1) AS avg_depth_when_discounted,
    MAX(discount_pct)                                           AS max_discount_pct
FROM staging.prices
WHERE available = 1 AND discount_pct IS NOT NULL
GROUP BY platform, category
ORDER BY platform, category;

-- platform-level rollup (the headline discount table)
CREATE OR REPLACE TABLE mart.discount_by_platform AS
SELECT
    platform,
    COUNT(*)                                                    AS items,
    ROUND(AVG(discount_pct), 1)                                 AS avg_discount_pct,
    ROUND(100.0 * COUNT(*) FILTER (WHERE discount_pct > 0)
          / COUNT(*), 1)                                        AS breadth_pct,
    ROUND(AVG(discount_pct) FILTER (WHERE discount_pct > 0), 1) AS depth_pct
FROM staging.prices
WHERE available = 1 AND discount_pct IS NOT NULL
GROUP BY platform
ORDER BY avg_discount_pct DESC;

SELECT * FROM mart.discount_by_platform;
