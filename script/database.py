"""Load the data into SQLite and run SQL queries with JOINs and aggregations."""
import sqlite3
import pandas as pd
from cleaning import clean, items, reviews   


sellers = pd.read_csv("data/olist_sellers_dataset.csv")

connection = sqlite3.connect("data/olist.db")   

tables = {"orders": clean, "order_items": items, "reviews": reviews, "sellers": sellers}

for name, table in tables.items():
    table.to_sql(name, connection, if_exists="replace", index=False)
    print(name, len(table))

# Query 1: late rate by seller state
query = """
SELECT s.seller_state,
       COUNT(DISTINCT o.order_id) AS orders,
       COUNT(DISTINCT CASE WHEN o.is_late = 1 THEN o.order_id END) AS late_orders,
       100.0 * COUNT(DISTINCT CASE WHEN o.is_late = 1 THEN o.order_id END)
       / COUNT(DISTINCT o.order_id) AS late_rate
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
JOIN sellers s     ON i.seller_id = s.seller_id
GROUP BY s.seller_state
HAVING COUNT(DISTINCT o.order_id) >= 100
ORDER BY late_rate DESC
LIMIT 10
"""
print(pd.read_sql_query(query, connection))

# Query 2: late rate by month (trend)
query_month = """
SELECT strftime('%Y-%m', order_purchase_timestamp) AS month,
       COUNT(*) AS orders,
       100.0 * SUM(is_late) / COUNT(*) AS late_rate
FROM orders
GROUP BY month
HAVING COUNT(*) >= 500
ORDER BY month
"""
print(pd.read_sql_query(query_month, connection).to_string())

# Query 3: review score by delay level
query_delay = """
SELECT o.delay_level,
       COUNT(*) AS reviews,
       AVG(r.review_score) AS avg_score
FROM orders o
JOIN reviews r ON o.order_id = r.order_id
GROUP BY o.delay_level
ORDER BY avg_score DESC
"""
print(pd.read_sql_query(query_delay, connection))

# Query 4: which sellers are behind the MA late rate?
query_ma = """
SELECT i.seller_id,
       COUNT(DISTINCT o.order_id) AS orders,
       COUNT(DISTINCT CASE WHEN o.is_late = 1 THEN o.order_id END) AS late_orders
FROM orders o
JOIN order_items i ON o.order_id = i.order_id
JOIN sellers s     ON i.seller_id = s.seller_id
WHERE s.seller_state = 'MA'
GROUP BY i.seller_id
ORDER BY orders DESC
"""
print(pd.read_sql_query(query_ma, connection))

connection.close()