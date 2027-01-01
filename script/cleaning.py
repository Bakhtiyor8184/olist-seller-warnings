"""Clean the Olist data, measure delivery delays and rank sellers."""
import pandas as pd


def delay_level(days_late):
    """Classify how serious a delivery delay is."""
    if days_late <= 0:
        return "on time"
    elif days_late <= 2:
        return "small delay"
    else:
        return "serious delay"


def warning_level(late_rate, missed_rate, score):
    """Warn if lateness comes with missed deadlines, or if the score is below 3."""
    seller_problem = late_rate > 8 and missed_rate > 10
    if seller_problem and late_rate > 15 and score < 3.0:
        return "urgent"
    elif seller_problem or score < 3.0:
        return "watch"
    else:
        return "ok"


def load_data():
    """Read the three CSV files."""
    orders = pd.read_csv("data/olist_orders_dataset.csv")
    items = pd.read_csv("data/olist_order_items_dataset.csv")
    reviews = pd.read_csv("data/olist_order_reviews_dataset.csv")
    return orders, items, reviews


def clean_orders(orders):
    """Keep delivered orders with a delivery date and measure delays."""
    clean = orders[
        (orders["order_status"] == "delivered") &
        (orders["order_delivered_customer_date"].notna())
    ].copy()

    # Turn text into dates
    for column in ["order_delivered_customer_date", "order_estimated_delivery_date"]:
        clean[column] = pd.to_datetime(clean[column])

    # Measure delays (compare days only, not the time)
    clean["days_late"] = (clean["order_delivered_customer_date"].dt.normalize()
                          - clean["order_estimated_delivery_date"]).dt.days
    clean["is_late"] = clean["days_late"] > 0
    clean["delay_level"] = clean["days_late"].apply(delay_level)
    return clean


def join_tables(clean, items, scores):
    """Make one row per order and seller, with its review score."""
    seller_items = items.groupby(["order_id", "seller_id"], as_index=False).agg(
        price=("price", "sum"),
        shipping_limit_date=("shipping_limit_date", "min"),
    )
    seller_orders = clean.merge(seller_items, on="order_id")
    seller_orders = seller_orders.merge(scores, on="order_id", how="left")

    # Did the seller hand over the parcel after the deadline?
    seller_orders["missed_deadline"] = (
        pd.to_datetime(seller_orders["order_delivered_carrier_date"])
        > pd.to_datetime(seller_orders["shipping_limit_date"])
    )
    return seller_orders


def rank_sellers(seller_orders):
    """Make a report card and a warning level for sellers with 100+ orders."""
    sellers = seller_orders.groupby("seller_id").agg(
        orders=("order_id", "count"),
        late_orders=("is_late", "sum"),
        sales=("price", "sum"),
        avg_score=("review_score", "mean"),
        missed_rate=("missed_deadline", "mean"),
    )
    sellers["late_rate"] = sellers["late_orders"] / sellers["orders"] * 100
    sellers["missed_rate"] = sellers["missed_rate"] * 100

    big_sellers = sellers[sellers["orders"] >= 100].copy()
    levels = []
    for row in big_sellers.itertuples():
        levels.append(warning_level(row.late_rate, row.missed_rate, row.avg_score))
    big_sellers["warning"] = levels
    return big_sellers


orders, items, reviews = load_data()
clean = clean_orders(orders)
scores = reviews.groupby("order_id", as_index=False)["review_score"].mean()
seller_orders = join_tables(clean, items, scores)
big_sellers = rank_sellers(seller_orders)

merged = clean.merge(scores, on="order_id")
review_by_delay = merged[merged["days_late"].between(0, 14)].groupby("days_late")["review_score"].mean()

if __name__ == "__main__":
    print("Clean orders:", len(clean))
    print("Late orders:", clean["is_late"].sum())
    print(big_sellers["warning"].value_counts())
    missed_by_result = seller_orders.groupby("is_late")["missed_deadline"].mean() * 100
    print("Seller missed deadline (%), on-time vs late orders:")
    print(missed_by_result.round(1))
    top = big_sellers.sort_values("late_rate", ascending=False).head(10)
    print(top[["late_rate", "missed_rate", "avg_score", "warning"]].round(2))
