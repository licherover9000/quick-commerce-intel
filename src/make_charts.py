"""Charts for the README. Usage: python src/make_charts.py (after run_pipeline)."""
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IMG = ROOT / "docs" / "img"
IMG.mkdir(parents=True, exist_ok=True)
con = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True)
SAMPLE = con.execute("SELECT bool_or(data_source='SAMPLE') FROM staging.prices").fetchone()[0]
tag = "  (SAMPLE data — illustrative)" if SAMPLE else ""

# 1. basket cost by platform
bc = con.execute("SELECT * FROM mart.basket_cost ORDER BY basket_cost_inr").fetchdf()
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(bc["platform"][::-1], bc["basket_cost_inr"][::-1], color="#2E7D6B")
for b, v in zip(bars, bc["basket_cost_inr"][::-1]):
    ax.text(v, b.get_y()+b.get_height()/2, f" Rs {v:,.0f}", va="center", fontsize=10)
ax.set_title("Cost to fill the same basket, by platform" + tag)
ax.set_xlabel("Basket cost (INR)")
fig.tight_layout(); fig.savefig(IMG / "basket_cost.png", dpi=150)

# 2. discount depth vs breadth scatter
d = con.execute("SELECT * FROM mart.discount_by_platform").fetchdf()
fig, ax = plt.subplots(figsize=(8, 6))
ax.scatter(d["breadth_pct"], d["depth_pct"], s=140, color="#C0563B", zorder=3)
for _, r in d.iterrows():
    ax.annotate(r["platform"], (r["breadth_pct"], r["depth_pct"]),
                xytext=(6, 6), textcoords="offset points", fontsize=10)
ax.set_xlabel("Breadth — % of items discounted")
ax.set_ylabel("Depth — avg discount when discounted %")
ax.set_title("Discount strategy: depth vs breadth" + tag)
ax.grid(alpha=0.3); fig.tight_layout(); fig.savefig(IMG / "discount_strategy.png", dpi=150)

# 3. discount heatmap category x platform
h = con.execute("SELECT category, platform, avg_discount_pct FROM mart.discount_by_cat_platform").fetchdf()
piv = h.pivot(index="category", columns="platform", values="avg_discount_pct")
fig, ax = plt.subplots(figsize=(9, 6))
im = ax.imshow(piv, cmap="YlGn", aspect="auto")
ax.set_xticks(range(piv.shape[1]), piv.columns, rotation=30, ha="right")
ax.set_yticks(range(piv.shape[0]), piv.index)
for i in range(piv.shape[0]):
    for j in range(piv.shape[1]):
        v = piv.iloc[i, j]
        if not np.isnan(v):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=8)
ax.set_title("Avg discount % by category × platform" + tag)
fig.colorbar(im, label="avg discount %"); fig.tight_layout()
fig.savefig(IMG / "discount_heatmap.png", dpi=150)

# 4. win rate
w = con.execute("SELECT * FROM mart.platform_winrate WHERE win_rate_pct IS NOT NULL ORDER BY win_rate_pct").fetchdf()
fig, ax = plt.subplots(figsize=(9, 5))
ax.barh(w["platform"], w["win_rate_pct"], color="#3B6FC0")
for i, v in enumerate(w["win_rate_pct"]):
    ax.text(v, i, f" {v:.0f}%", va="center", fontsize=10)
ax.set_title("How often each platform is the cheapest" + tag)
ax.set_xlabel("% of matched products where cheapest")
fig.tight_layout(); fig.savefig(IMG / "win_rate.png", dpi=150)

con.close()
print(f"Charts written to {IMG}")
