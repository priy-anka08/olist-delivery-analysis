"""Olist, step 2: SQL analysis of delivery performance and reviews.

Run from the 02-olist-delivery folder (after step 1):
    python step2_sql_analysis.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
RESULTS = BASE / "results"
RESULTS.mkdir(exist_ok=True)

QUERIES = {
    "1_overall_kpis": """
        SELECT COUNT(*) AS delivered_orders,
               ROUND(SUM(price), 0) AS revenue,
               ROUND(AVG(price), 2) AS avg_order_value,
               ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
               ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct,
               ROUND(AVG(review_score), 2) AS avg_review
        FROM orders
        WHERE is_late IS NOT NULL
    """,
    "2_late_vs_on_time": """
        SELECT CASE WHEN is_late = 1 THEN 'Late' ELSE 'On time' END AS delivery,
               COUNT(*) AS orders,
               ROUND(AVG(review_score), 2) AS avg_review,
               ROUND(100.0 * AVG(CASE WHEN review_score <= 2 THEN 1.0
                                      WHEN review_score IS NOT NULL THEN 0.0 END), 1)
                   AS low_review_pct
        FROM orders
        WHERE is_late IS NOT NULL
        GROUP BY is_late
    """,
    "3_monthly_trend": """
        WITH monthly AS (
            SELECT order_month,
                   COUNT(*) AS orders,
                   ROUND(SUM(price), 0) AS revenue,
                   ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct
            FROM orders
            WHERE is_late IS NOT NULL
            GROUP BY order_month
        )
        SELECT *,
               ROUND(100.0 * (revenue - LAG(revenue) OVER (ORDER BY order_month))
                     / LAG(revenue) OVER (ORDER BY order_month), 1) AS revenue_growth_pct
        FROM monthly
        ORDER BY order_month
    """,
    "4_state_performance": """
        SELECT customer_state,
               COUNT(*) AS orders,
               ROUND(AVG(delivery_days), 1) AS avg_delivery_days,
               ROUND(100.0 * AVG(is_late), 2) AS late_rate_pct,
               ROUND(AVG(review_score), 2) AS avg_review,
               SUM(is_late) AS late_orders
        FROM orders
        WHERE is_late IS NOT NULL
        GROUP BY customer_state
        HAVING COUNT(*) >= 500
        ORDER BY late_rate_pct DESC
    """,
    "5_category_performance": """
        WITH order_category AS (
            SELECT order_id, category, SUM(price) AS revenue
            FROM order_items
            GROUP BY order_id, category
        )
        SELECT c.category,
               COUNT(*) AS orders,
               ROUND(SUM(c.revenue), 0) AS revenue,
               ROUND(100.0 * AVG(o.is_late), 2) AS late_rate_pct,
               ROUND(AVG(o.review_score), 2) AS avg_review
        FROM order_category c
        JOIN orders o ON o.order_id = c.order_id
        WHERE o.is_late IS NOT NULL
        GROUP BY c.category
        ORDER BY revenue DESC
        LIMIT 10
    """,
}

db = BASE / "olist.db"
if not db.exists():
    raise SystemExit("olist.db not found. Run step1_load_clean.py first.")

conn = sqlite3.connect(db)
for name, query in QUERIES.items():
    result = pd.read_sql_query(query, conn)
    result.to_csv(RESULTS / f"{name}.csv", index=False)
    print(f"\n===== {name} =====")
    print(result.to_string(index=False))
conn.close()
print(f"\nSaved results in: {RESULTS}")
