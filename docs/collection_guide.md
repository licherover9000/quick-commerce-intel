# Data Collection Guide — how to price the basket

This is the step that turns the project from "ran a sample" into "collected a real dataset." It takes about **60–90 minutes once** and is the most valuable, most defensible part of the whole thing.

## What you're building

One price snapshot: the **same 40 products** (in `data/raw/basket.csv`) priced across **5 platforms** on the **same day** for the **same pincode**. That's 200 rows. Same items, same place, same time = a fair comparison.

## Before you start

- Pick **one delivery pincode** and note it (prices are location-specific — write it down; it goes in your README).
- Have all 5 apps installed / open with that pincode set: **Blinkit, Zepto, Swiggy Instamart, Flipkart Minutes, Amazon** (Now/Fresh).
- Open `data/raw/prices_template.csv` in Excel — it already has all 200 rows with product, brand, pack, and platform filled in. You only fill three columns.

## For each row, record three things

| Column | What to enter |
|---|---|
| `mrp_inr` | The struck-through MRP shown on the product (if none shown, use the selling price). |
| `selling_price_inr` | The actual price you'd pay. **Leave blank if the item is out of stock / not listed.** |
| `available` | `1` if in stock, `0` if out of stock or not carried. |

Leave `data_source` as **COLLECTED**. Don't change product/pack/platform columns — that's the fixed basket.

## Matching rules (keep it fair)

- **Match the pack size** to the basket where you can. If a platform only has a different pack (e.g., 450 g vs 500 g), record that pack's price and **update `pack_size_value`** for that one row — the pipeline normalises to unit price, so it stays comparable.
- If a brand is genuinely absent, mark `available = 0` and move on — don't substitute a different brand.
- Record the **base price**, not a first-order or coupon price — those aren't repeatable.

## When done

1. Save the filled file as `data/raw/prices.csv` (overwrite the sample).
2. Re-run: `python src/run_pipeline.py` then `python src/analysis.py`.
3. The `data_source` column now reads `COLLECTED` everywhere — the honesty flag flips automatically, and every headline number becomes real.

## Make it stronger (optional)

- **Repeat weekly** for 3–4 weeks → you get a price-trend / discount-volatility angle and can say "tracked over a month."
- **Two pincodes** (a metro core vs a suburb) → a coverage/price-by-location cut.
- Note each platform's **promised ETA** — a speed-vs-price scatter is a great extra visual.

> Honesty note: while `data_source = SAMPLE`, treat every output as a wiring test, not a finding. The moment you paste real prices in, it's a real study — and "I hand-collected a 200-point matched-basket dataset across 5 platforms" is a sentence that makes an interviewer lean in.
