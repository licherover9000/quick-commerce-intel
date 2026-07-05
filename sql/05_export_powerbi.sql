-- ============================================================
-- 05_export_powerbi.sql — export marts for Power BI (Parquet)
-- ============================================================

COPY (SELECT * FROM staging.prices)               TO 'data/processed/fact_prices.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.platform_winrate)        TO 'data/processed/platform_winrate.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.basket_cost)             TO 'data/processed/basket_cost.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.discount_by_platform)    TO 'data/processed/discount_by_platform.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.discount_by_cat_platform)TO 'data/processed/discount_by_cat_platform.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.assortment)              TO 'data/processed/assortment.parquet' (FORMAT PARQUET);
COPY (SELECT * FROM mart.category_leaders)        TO 'data/processed/category_leaders.parquet' (FORMAT PARQUET);

COPY (SELECT * FROM mart.basket_cost)          TO 'data/processed/basket_cost.csv' (HEADER);
COPY (SELECT * FROM mart.discount_by_platform) TO 'data/processed/discount_by_platform.csv' (HEADER);
