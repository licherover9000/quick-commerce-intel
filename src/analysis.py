"""Turn the warehouse into the analyst's answers.

  1. Matched-basket cost ranking (who is cheapest to fill the same cart).
  2. Is the leader SIGNIFICANTLY cheaper, or is it noise? A Wilcoxon
     signed-rank test on matched unit-prices vs the runner-up (paired,
     non-parametric — right for skewed price data and same-item pairs).
  3. A simple value index blending price + discount + availability.

Usage:  python src/analysis.py   (after run_pipeline.py)
Outputs: reports/analysis.txt
"""
from pathlib import Path

import duckdb
import pandas as pd
from scipy.stats import wilcoxon

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
pd.options.display.float_format = "{:.2f}".format


def main() -> None:
    REPORTS.mkdir(exist_ok=True)
    con = duckdb.connect(str(ROOT / "warehouse.duckdb"), read_only=True)
    lines = []
    def out(s=""): lines.append(str(s)); print(s)

    src = con.execute("SELECT DISTINCT data_source FROM staging.prices").fetchall()
    out(f"Data source: {', '.join(r[0] for r in src)}"
        + ("   <-- illustrative, replace with COLLECTED" if any(r[0] == 'SAMPLE' for r in src) else ""))

    # ---- 1. basket cost ranking ----
    bc = con.execute("SELECT * FROM mart.basket_cost").fetchdf()
    out("\n=== Matched-basket cost (only items each platform stocks) ===")
    out(bc.to_string(index=False))

    wr = con.execute("SELECT * FROM mart.platform_winrate").fetchdf()
    out("\n=== Cheapest-platform win rate ===")
    out(wr.to_string(index=False))

    # ---- 2. significance: leader vs runner-up on matched unit prices ----
    order = con.execute("""
        SELECT platform FROM mart.platform_winrate
        WHERE win_rate_pct IS NOT NULL ORDER BY win_rate_pct DESC
    """).fetchdf()["platform"].tolist()
    if len(order) >= 2:
        a, b = order[0], order[1]
        paired = con.execute(f"""
            SELECT pa.unit_price AS ua, pb.unit_price AS ub
            FROM staging.prices pa
            JOIN staging.prices pb USING (product_id)
            WHERE pa.platform = '{a}' AND pb.platform = '{b}'
              AND pa.available = 1 AND pb.available = 1
              AND pa.unit_price IS NOT NULL AND pb.unit_price IS NOT NULL
        """).fetchdf()
        out(f"\n=== Is {a} significantly cheaper than {b}? ===")
        out(f"Matched products both stock: {len(paired)}")
        if len(paired) >= 10 and (paired["ua"] != paired["ub"]).any():
            stat, p = wilcoxon(paired["ua"], paired["ub"])
            med_diff = (paired["ua"] - paired["ub"]).median()
            cheaper = (paired["ua"] < paired["ub"]).mean() * 100
            out(f"{a} cheaper on {cheaper:.0f}% of matched items; "
                f"median unit-price gap Rs {med_diff:+.2f}")
            out(f"Wilcoxon signed-rank: statistic={stat:.0f}, p={p:.4f}  "
                f"-> {'SIGNIFICANT' if p < 0.05 else 'not significant'} at 5%")
        else:
            out("Not enough matched pairs for a stable test on this data.")

    # ---- 3. value index (price rank + discount + availability) ----
    vi = con.execute("""
        WITH b AS (SELECT platform, basket_cost_inr,
                          RANK() OVER (ORDER BY basket_cost_inr) AS cost_rank
                   FROM mart.basket_cost),
             d AS (SELECT platform, avg_discount_pct FROM mart.discount_by_platform),
             a AS (SELECT platform, in_stock_pct FROM mart.assortment)
        SELECT b.platform,
               b.basket_cost_inr, d.avg_discount_pct, a.in_stock_pct,
               ROUND(0.5*(6 - b.cost_rank) + 0.3*(d.avg_discount_pct/5.0)
                     + 0.2*(a.in_stock_pct/10.0), 2) AS value_index
        FROM b JOIN d USING (platform) JOIN a USING (platform)
        ORDER BY value_index DESC
    """).fetchdf()
    out("\n=== Value index (cheaper basket + deeper discounts + better stock) ===")
    out(vi.to_string(index=False))

    con.close()
    (REPORTS / "analysis.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"\nWritten -> {REPORTS / 'analysis.txt'}")


if __name__ == "__main__":
    main()
