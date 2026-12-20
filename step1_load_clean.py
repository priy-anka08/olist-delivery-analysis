"""Step 1: load and clean the Olist CSVs into a SQLite database (olist.db).

Folder layout:
    project/
      step1_load_clean.py
      data/   <- unzipped Kaggle CSV files
Run:
    pip install pandas
    python step1_load_clean.py
"""
import sqlite3
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"


def read(name, **kwargs):
    path = DATA / name
    if not path.exists():
        raise SystemExit(f"Missing file: {path}")
    return pd.read_csv(path, **kwargs)


orders = read(
    "olist_orders_dataset.csv",
    parse_dates=[
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
)
items = read("olist_order_items_dataset.csv")
reviews = read("olist_order_reviews_dataset.csv")
customers = read("olist_customers_dataset.csv")
products = read("olist_products_dataset.csv")
translation = read("product_category_name_translation.csv", encoding="utf-8-sig")

# One row per order
order_value = items.groupby("order_id", as_index=False)[["price", "freight_value"]].sum()
review_score = reviews.groupby("order_id", as_index=False)["review_score"].mean()

fact = (
    orders.merge(customers[["customer_id", "customer_unique_id", "customer_state"]],
                 on="customer_id", how="left")
    .merge(order_value, on="order_id", how="left")
    .merge(review_score, on="order_id", how="left")
)

delivered = fact["order_delivered_customer_date"]
fact["order_month"] = fact["order_purchase_timestamp"].dt.strftime("%Y-%m")
fact["delivery_days"] = (delivered - fact["order_purchase_timestamp"]).dt.days
# 1 = late, 0 = on time, empty = not delivered yet
fact["is_late"] = (
    delivered.dt.normalize() > fact["order_estimated_delivery_date"].dt.normalize()
).astype("Int64").mask(delivered.isna())

# One row per item, with English category names
item_fact = (
    items.merge(products[["product_id", "product_category_name"]], on="product_id", how="left")
    .merge(translation, on="product_category_name", how="left")
)
item_fact["category"] = (
    item_fact["product_category_name_english"]
    .fillna(item_fact["product_category_name"])
    .fillna("unknown")
)
item_fact = item_fact[["order_id", "order_item_id", "product_id", "category",
                       "price", "freight_value"]]

with sqlite3.connect(BASE / "olist.db") as conn:
    fact.to_sql("orders", conn, if_exists="replace", index=False)
    item_fact.to_sql("order_items", conn, if_exists="replace", index=False)

fact.to_csv(BASE / "orders_clean.csv", index=False)
item_fact.to_csv(BASE / "order_items_clean.csv", index=False)

print(f"Orders: {len(fact):,}")
print(f"Order items: {len(item_fact):,}")
print(f"Delivered orders: {delivered.notna().sum():,}")
print(f"Late delivery rate: {fact['is_late'].mean():.1%}")
print("\nMissing values:")
print(fact.isna().sum()[lambda s: s > 0])
