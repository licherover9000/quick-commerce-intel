# Quick-Commerce Price & Discount Intelligence — India

Who is actually cheapest, who discounts hardest, and who is winning the 10-minute grocery war? A price-intelligence study across India's quick-commerce platforms — **Blinkit, Zepto, Swiggy Instamart, Flipkart Minutes, Amazon Now** — built on a **hand-collected, matched-basket price dataset**, analysed with **SQL → Python → Power BI**, and framed against the real market with cited public figures.

> The analytical spine is *primary data collection*: a fixed basket of ~40 products priced across every platform for the same pincode on the same day, so every comparison is apples-to-apples. The market-context layer uses real public GOV / market-share figures (sourced in [docs/market_context.md](docs/market_context.md)).

---

## The questions this answers

| Question | How |
|---|---|
| Which platform is cheapest, overall and by category? | Matched-basket unit-price comparison, cheapest-win rate |
| Who discounts hardest — depth vs breadth? | Discount % by category × platform, share of SKUs on offer |
| Is one platform *significantly* cheaper, or is it noise? | Wilcoxon signed-rank test on matched unit prices |
| Who has the widest assortment / best availability? | In-stock rate + basket coverage per platform |
| Where do challengers (Flipkart Minutes, Amazon) win? | Category-level leadership map |
| How big is this market and who leads it? | Cited public market data — [market_context.md](docs/market_context.md) |

## Architecture

```
data/raw/prices.csv        ← hand-collected matched-basket prices (long format)
data/raw/basket.csv        ← the fixed reference basket (what to price)
        │  (a labelled SAMPLE ships so the pipeline runs before you collect)
        ▼
DuckDB  (warehouse.duckdb) ── SQL, Postgres-compatible dialect
        │  sql/01_staging.sql        clean, discount %, unit-price normalisation
        │  sql/02_leaderboard.sql    cheapest platform per item, win-rate, basket cost
        │  sql/03_discounts.sql      discount depth & breadth by category × platform
        │  sql/04_assortment.sql     availability + basket coverage per platform
        │  sql/05_export_powerbi.sql star-schema exports → data/processed/*.parquet
        ▼
Python (src/analysis.py)   basket cost table, paired significance test, value index
        ▼
Power BI  price leaderboard · discount heatmap · basket-cost bars · category-winner map
        +
docs/market_context.md     real market size / share / growth, with sources
```

**The one analytical idea that makes it rigorous — unit-price normalisation.** You cannot compare a ₹60 500 g pack to a ₹99 1 kg pack directly. Every price is converted to a *price per 100 g / 100 ml / unit* so platforms are compared on true value, not pack size. This "define the grain before you compare" discipline is the backbone of the whole project.

## How to run

```powershell
# 1. Generate the reference basket, a blank collection template, and a
#    labelled SAMPLE dataset so the pipeline runs immediately:
.venv\Scripts\python src\make_sample.py

# 2. Build the warehouse + Power BI exports:
.venv\Scripts\python src\run_pipeline.py

# 3. Analysis (basket cost, significance test, value index):
.venv\Scripts\python src\analysis.py

# 4. Collect REAL data: fill data/raw/prices_template.csv from the apps for
#    your pincode (see docs/collection_guide.md), save it as data/raw/prices.csv
#    with data_source = COLLECTED, and re-run steps 2-3.
```

## Data honesty

Every row carries a `data_source` flag — `SAMPLE` (a calibrated placeholder that ships so the code runs) or `COLLECTED` (real prices you recorded). The headline numbers below are regenerated once real data is in. Nothing here is presented as a measured fact until it is one — see [docs/collection_guide.md](docs/collection_guide.md).

## What the analysis produces

*(charts below run on the **SAMPLE** — every title says so. They become real findings the moment you collect prices and re-run. The methodology is identical either way.)*

**Matched-basket cost — who fills the same cart cheapest:**
![Basket cost](docs/img/basket_cost.png)

**Discount strategy — depth (how deep) vs breadth (how many items):**
![Discount strategy](docs/img/discount_strategy.png)

**Discount heatmap — where each platform is aggressive:**
![Discount heatmap](docs/img/discount_heatmap.png)

**Is the price leader *significantly* cheaper?** `src/analysis.py` runs a **Wilcoxon signed-rank test** on matched unit prices between the top two platforms — because a higher win-rate doesn't prove a real price gap. On the sample it correctly reports *not significant*, which is the honest answer to a noisy comparison and a good reminder that a leaderboard isn't a hypothesis test.

> Collect the real data ([docs/collection_guide.md](docs/collection_guide.md)) and this section fills with measured findings — cheapest platform, discount leader, category winners — all in ₹ and %.
