"""Single source of truth for the basket + a runnable SAMPLE dataset.

Emits three files into data/raw/:
  basket.csv           - the fixed reference basket (what to price)
  prices_template.csv  - blank long-format template to fill from the apps
  prices.csv           - a LABELLED SAMPLE (data_source=SAMPLE) so the whole
                         pipeline runs before you have collected anything.

When you collect real prices, fill prices_template.csv, set data_source to
COLLECTED, save it as prices.csv, and re-run the pipeline. The sample's job is
only to prove the code works end-to-end; its numbers are illustrative, not real.

Usage:  python src/make_sample.py
"""
import csv
from pathlib import Path

import numpy as np

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(11)

PLATFORMS = ["Blinkit", "Zepto", "Instamart", "Flipkart Minutes", "Amazon Now"]

# (category, brand, product, pack_value, pack_unit, base_mrp_inr)
BASKET = [
    ("Dairy",         "Amul",        "Toned Milk",              500, "ml", 30),
    ("Dairy",         "Amul",        "Butter",                  100, "g",  62),
    ("Dairy",         "Mother Dairy","Curd",                    400, "g",  50),
    ("Dairy",         "Amul",        "Cheese Slices",           200, "g", 145),
    ("Dairy",         "Nestle",      "Paneer",                  200, "g",  95),
    ("Dairy",         "Fresh",       "Eggs 6-pack",               6, "unit", 48),
    ("Staples",       "Britannia",   "Whole Wheat Bread",       450, "g",  55),
    ("Staples",       "Aashirvaad",  "Atta Whole Wheat",       5000, "g", 285),
    ("Staples",       "India Gate",  "Basmati Rice",           1000, "g", 165),
    ("Staples",       "Fortune",     "Sunflower Oil",          1000, "ml",150),
    ("Staples",       "Tata",        "Salt",                   1000, "g",  28),
    ("Staples",       "Tata Sampann","Toor Dal",               1000, "g", 175),
    ("Staples",       "Madhur",      "Sugar",                  1000, "g",  55),
    ("Snacks",        "Lay's",       "Classic Salted Chips",    90,  "g",  50),
    ("Snacks",        "Haldiram's",  "Aloo Bhujia",            200,  "g",  62),
    ("Snacks",        "Britannia",   "Good Day Cookies",       200,  "g",  45),
    ("Snacks",        "Parle",       "Parle-G Biscuits",       800,  "g",  90),
    ("Snacks",        "Cadbury",     "Dairy Milk",             110,  "g", 100),
    ("Snacks",        "Maggi",       "2-Minute Noodles 12pk",  840,  "g", 168),
    ("Beverages",     "Coca-Cola",   "Coke 750ml",             750,  "ml", 40),
    ("Beverages",     "Tata Tea",    "Premium Tea",            500,  "g", 275),
    ("Beverages",     "Nescafe",     "Classic Coffee",         100,  "g", 330),
    ("Beverages",     "Real",        "Mixed Fruit Juice",     1000,  "ml",120),
    ("Beverages",     "Bisleri",     "Water 1L",              1000,  "ml", 20),
    ("Personal Care", "Colgate",     "Toothpaste",             200,  "g", 115),
    ("Personal Care", "Dove",        "Soap 3-pack",            375,  "g", 165),
    ("Personal Care", "Head&Shoulders","Shampoo",              340,  "ml",340),
    ("Personal Care", "Gillette",    "Razor Cartridges 4s",      4,  "unit",399),
    ("Personal Care", "Nivea",       "Body Lotion",            400,  "ml",299),
    ("Household",     "Surf Excel",  "Detergent Powder",      1000,  "g", 140),
    ("Household",     "Vim",         "Dishwash Bar 3s",        600,  "g",  60),
    ("Household",     "Harpic",      "Toilet Cleaner",         1000,  "ml",192),
    ("Household",     "Lizol",       "Floor Cleaner",          975,  "ml",210),
    ("Household",     "Good Knight", "Mosquito Refill",         45,  "ml", 80),
    ("Household",     "Origami",     "Kitchen Towel 2-roll",     2,  "unit",99),
    ("Fruits & Veg",  "Fresh",       "Banana",                1000,  "g",  60),
    ("Fruits & Veg",  "Fresh",       "Onion",                 1000,  "g",  45),
    ("Fruits & Veg",  "Fresh",       "Tomato",                1000,  "g",  40),
    ("Fruits & Veg",  "Fresh",       "Potato",                1000,  "g",  38),
    ("Fruits & Veg",  "Fresh",       "Apple Shimla",          1000,  "g", 180),
    ("Baby & Misc",   "Pampers",     "Diapers M 8s",             8,  "unit",199),
    ("Baby & Misc",   "Cerelac",     "Baby Cereal",            300,  "g", 250),
]

# platform pricing behaviour (SAMPLE only): typical discount depth + spread.
# Reflects rough market lore: Zepto/Blinkit discount aggressively, BigBasket-
# style deep on staples, challengers variable. NOT real measured values.
PLAT = {
    "Blinkit":          dict(disc=0.14, spread=0.08, avail=0.97),
    "Zepto":            dict(disc=0.16, spread=0.09, avail=0.95),
    "Instamart":        dict(disc=0.12, spread=0.08, avail=0.94),
    "Flipkart Minutes": dict(disc=0.15, spread=0.11, avail=0.88),
    "Amazon Now":       dict(disc=0.11, spread=0.10, avail=0.85),
}


def write_basket():
    with open(RAW / "basket.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["product_id", "category", "brand", "product_name",
                    "pack_size_value", "pack_size_unit", "reference_mrp_inr"])
        for i, (cat, br, pr, pv, pu, mrp) in enumerate(BASKET, 1):
            w.writerow([f"P{i:03d}", cat, br, pr, pv, pu, mrp])


def rows(sample: bool):
    out = []
    for i, (cat, br, pr, pv, pu, base_mrp) in enumerate(BASKET, 1):
        pid = f"P{i:03d}"
        # MRP wobbles slightly across platforms in reality; keep one MRP here
        mrp = base_mrp
        for plat in PLATFORMS:
            if sample:
                cfg = PLAT[plat]
                disc = max(0, rng.normal(cfg["disc"], cfg["spread"]))
                disc = min(disc, 0.55)
                price = round(mrp * (1 - disc))
                avail = int(rng.random() < cfg["avail"])
                if not avail:
                    price = ""  # out of stock -> no price
                out.append([pid, cat, br, pr, pv, pu, plat, mrp, price, avail,
                            "SAMPLE"])
            else:
                out.append([pid, cat, br, pr, pv, pu, plat, mrp, "", "",
                            "COLLECTED"])
    return out


def write_prices(fname, sample):
    header = ["product_id", "category", "brand", "product_name",
              "pack_size_value", "pack_size_unit", "platform",
              "mrp_inr", "selling_price_inr", "available", "data_source"]
    with open(RAW / fname, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows(sample))


if __name__ == "__main__":
    write_basket()
    write_prices("prices_template.csv", sample=False)  # blank, to fill
    write_prices("prices.csv", sample=True)            # runnable SAMPLE
    n = len(BASKET) * len(PLATFORMS)
    print(f"Wrote basket ({len(BASKET)} products), blank template, and a "
          f"SAMPLE prices.csv ({n} rows across {len(PLATFORMS)} platforms).")
    print("Replace prices.csv with your filled template (data_source=COLLECTED) "
          "when ready.")
