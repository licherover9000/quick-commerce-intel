# Data Dictionary

## `data/raw/prices.csv` (the collected dataset — long format, one row per product × platform)

| Column | Type | Notes |
|---|---|---|
| `product_id` | text | Stable id from the basket (P001…P040). |
| `category` | text | Dairy, Staples, Snacks, Beverages, Personal Care, Household, Fruits & Veg, Baby & Misc. |
| `brand`, `product_name` | text | Fixed by the basket. |
| `pack_size_value` | number | Quantity in the pack. **Update this if you priced a different pack size** — the pipeline normalises on it. |
| `pack_size_unit` | text | `g` / `ml` / `kg` / `L` / `unit`. |
| `platform` | text | Blinkit, Zepto, Instamart, Flipkart Minutes, Amazon Now. |
| `mrp_inr` | number | Maximum retail price (struck-through). |
| `selling_price_inr` | number | Actual price. Blank = out of stock. |
| `available` | 0/1 | In stock? |
| `data_source` | text | `SAMPLE` (placeholder) or `COLLECTED` (real). The honesty flag. |

## Derived in `sql/01_staging.sql`

| Field | Meaning |
|---|---|
| `discount_pct` | `(mrp − selling_price) / mrp × 100`. Discount depth. |
| `norm_qty` | Pack size in standard units (per 100 g / 100 ml / per unit). |
| `unit_price` | `selling_price / norm_qty` — **the fair-comparison price**. All "who's cheapest" logic uses this, never raw price. |

## Why unit price matters (the one concept to explain)

A ₹60 500 g pack (₹12 per 100 g) is dearer than a ₹99 1 kg pack (₹9.90 per 100 g), even though ₹60 < ₹99. Comparing raw prices across pack sizes is the classic beginner error. Normalising to a unit price is what makes the comparison honest — and it's the "I think about data grain" signal in this project.
