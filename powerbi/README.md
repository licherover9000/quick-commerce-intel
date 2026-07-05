# Power BI Dashboard — build spec

Data source: **Get Data → Parquet** → the files in `data/processed/`. `fact_prices` is the fact; the rest are pre-aggregated marts (no relationships needed — each feeds its own visuals).

## Page 1 — Price Leaderboard
- KPI cards: cheapest platform (basket cost), your pincode, # products, snapshot date.
- Bar: **basket cost by platform** (`basket_cost`) — lowest = cheapest cart.
- Bar: **cheapest-win rate by platform** (`platform_winrate`).
- Callout: is the winner *significantly* cheaper? (paste the Wilcoxon p-value from `reports/analysis.txt` as a text box — stats belong on the page).

## Page 2 — Discounts: depth vs breadth
- Matrix heatmap from `discount_by_cat_platform`: rows = category, columns = platform, values = `avg_discount_pct`, red→green conditional formatting.
- Scatter from `discount_by_platform`: x = `breadth_pct` (how many items on offer), y = `depth_pct` (how deep) — the four quadrants tell the discount *strategy* of each platform.

## Page 3 — Category Winners & Assortment
- Stacked bar from `category_leaders`: category × platform × `wins` — where each challenger actually wins.
- Bar from `assortment`: `in_stock_pct` by platform (availability = the other half of "best platform").

## Core DAX

```dax
Basket Cost = SUM(fact_prices[selling_price_inr])

Avg Discount % = AVERAGE(fact_prices[discount_pct])

In-Stock % =
DIVIDE(
    CALCULATE(COUNTROWS(fact_prices), fact_prices[available] = 1),
    COUNTROWS(fact_prices))

Avg Unit Price = AVERAGE(fact_prices[unit_price])
```

Add a **platform slicer** and a **category slicer** on every page. Screenshot the pages into `docs/img/` for the README (Publish-to-web is usually disabled on free tenants — screenshots + the committed `.pbix` are the portable deliverable).
