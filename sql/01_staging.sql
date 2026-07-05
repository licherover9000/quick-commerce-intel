-- ============================================================
-- 01_staging.sql — clean prices, compute discount & normalised unit price
-- Engine: DuckDB (Postgres-compatible dialect).
--
-- The key move: unit-price normalisation. A 500 g pack at Rs 60 and a 1 kg
-- pack at Rs 99 can't be compared directly, so every price becomes a price
-- per standard unit (per 100 g / 100 ml / per unit). All fair comparison
-- downstream keys off unit_price, never raw selling_price.
-- ============================================================

CREATE SCHEMA IF NOT EXISTS staging;

CREATE OR REPLACE TABLE staging.prices AS
WITH raw AS (
    SELECT * FROM read_csv_auto('data/raw/prices.csv', header=true,
                                nullstr='')          -- blank price -> NULL
)
SELECT
    product_id,
    category,
    brand,
    product_name,
    pack_size_value::DOUBLE                          AS pack_size_value,
    pack_size_unit,
    platform,
    mrp_inr::DOUBLE                                  AS mrp,
    selling_price_inr::DOUBLE                        AS selling_price,
    COALESCE(available::INT, 0)                      AS available,
    data_source,

    -- discount depth
    CASE WHEN selling_price_inr IS NOT NULL AND mrp_inr > 0
         THEN ROUND(100.0 * (mrp_inr - selling_price_inr) / mrp_inr, 1)
         END                                         AS discount_pct,

    -- normalised quantity in standard units:
    --   g  -> per 100 g,  ml -> per 100 ml,  unit -> per single unit
    CASE pack_size_unit
        WHEN 'g'    THEN pack_size_value / 100.0
        WHEN 'ml'   THEN pack_size_value / 100.0
        WHEN 'kg'   THEN pack_size_value * 10.0        -- 1 kg = 10 * 100 g
        WHEN 'L'    THEN pack_size_value * 10.0
        WHEN 'unit' THEN pack_size_value
    END                                              AS norm_qty
FROM raw
WHERE selling_price_inr IS NULL OR selling_price_inr > 0;

-- add unit price (price per standard unit) in a second pass
CREATE OR REPLACE TABLE staging.prices AS
SELECT
    *,
    CASE WHEN selling_price IS NOT NULL AND norm_qty > 0
         THEN ROUND(selling_price / norm_qty, 2) END AS unit_price
FROM staging.prices;

-- sanity summary
SELECT
    data_source,
    COUNT(DISTINCT product_id)                       AS products,
    COUNT(DISTINCT platform)                          AS platforms,
    COUNT(*)                                          AS rows,
    ROUND(AVG(available) * 100, 1)                    AS avail_pct,
    ROUND(AVG(discount_pct), 1)                       AS avg_discount_pct
FROM staging.prices
GROUP BY data_source;
