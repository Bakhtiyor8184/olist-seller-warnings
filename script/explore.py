"""First look at the orders data and its missing values."""
import pandas as pd


orders = pd.read_csv("data/olist_orders_dataset.csv")
print(orders.head())
orders.info()

missing = orders[orders["order_delivered_customer_date"].isna()]
print(missing["order_status"].value_counts())

delivered = orders[orders["order_status"] == "delivered"]
print(len(delivered))

has_date = orders[orders["order_delivered_customer_date"].notna()]
print(has_date["order_status"].value_counts())

items = pd.read_csv("data/olist_order_items_dataset.csv")
reviews = pd.read_csv("data/olist_order_reviews_dataset.csv")
sellers = pd.read_csv("data/olist_sellers_dataset.csv")

# Check every table: size, duplicates and missing values
tables = {"orders": orders, "items": items, "reviews": reviews, "sellers": sellers}
for name, table in tables.items():
    print(f"\n{name}: {table.shape}, duplicate rows: {table.duplicated().sum()}")
    empty = table.isna().sum()
    print(empty[empty > 0])

# Summary statistics
print(items[["price", "freight_value"]].describe().round(2))
print(reviews["review_score"].value_counts().sort_index())

# Outliers: prices far above the usual range (IQR rule)
q1, q3 = items["price"].quantile([0.25, 0.75])
limit = q3 + 1.5 * (q3 - q1)
print(f"Price outliers above {limit:.2f}: {(items['price'] > limit).sum()}")