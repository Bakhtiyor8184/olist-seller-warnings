"""Chart functions for the delay and seller analysis."""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from cleaning import clean, review_by_delay, merged, big_sellers, seller_orders


def plot_delay_levels(data):
    """Bar chart: number of orders in each delay level."""
    fig, ax = plt.subplots()
    sns.countplot(data=data, x="delay_level",
                  order=["on time", "small delay", "serious delay"], ax=ax)
    ax.set_title("Orders by delay level")
    ax.set_xlabel("Delay level")
    ax.set_ylabel("Number of orders")
    return fig


def plot_days_late(data):
    """Histogram: how early or late orders arrive."""
    fig, ax = plt.subplots()
    sns.histplot(data=data, x="days_late", binrange=(-30, 30), binwidth=1, ax=ax)
    ax.set_title("Delivery date compared with the estimate")
    ax.set_xlabel("Days late (negative = early)")
    ax.set_ylabel("Number of orders")
    return fig


def plot_monthly_trend(data):
    """Line chart: late rate by month."""
    month = pd.to_datetime(data["order_purchase_timestamp"]).dt.strftime("%Y-%m")
    monthly = data.groupby(month)["is_late"].agg(["mean", "count"])
    monthly = monthly[monthly["count"] >= 500]
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(monthly.index, monthly["mean"] * 100, marker="o")
    ax.tick_params(axis="x", rotation=45)
    ax.set_title("Late delivery rate by month")
    ax.set_ylabel("Late orders (%)")
    fig.tight_layout()
    return fig


def plot_review_by_delay(scores):
    """Line chart: average review score by days late."""
    fig, ax = plt.subplots()
    ax.plot(scores.index, scores.values, marker="o")
    ax.axvline(3, color="red", linestyle="--")   # serious delay starts
    ax.set_title("Longer delays go with lower review scores")
    ax.set_xlabel("Days late")
    ax.set_ylabel("Average review score")
    return fig


def plot_state_late_rate(data):
    """Bar chart: late rate by seller state (at least 100 orders)."""
    info = pd.read_csv("data/olist_sellers_dataset.csv")
    full = data.merge(info, on="seller_id").drop_duplicates(["order_id", "seller_state"])
    states = full.groupby("seller_state")["is_late"].agg(["mean", "count"])
    states = states[states["count"] >= 100].sort_values("mean", ascending=False)
    fig, ax = plt.subplots()
    sns.barplot(x=states.index, y=states["mean"] * 100, ax=ax)
    ax.set_title("Late rate by seller state")
    ax.set_xlabel("Seller state")
    ax.set_ylabel("Late orders (%)")
    return fig


def plot_score_box(data):
    """Box plot: review scores for each delay level."""
    fig, ax = plt.subplots()
    sns.boxplot(data=data, x="delay_level", y="review_score",
                order=["on time", "small delay", "serious delay"], ax=ax)
    ax.set_title("Review scores by delay level")
    ax.set_xlabel("Delay level")
    ax.set_ylabel("Review score")
    return fig


def plot_correlation(data):
    """Heatmap: how the seller measures move together."""
    matrix = data[["orders", "late_rate", "avg_scores", "sales"]].corr()
    fig, ax = plt.subplots()
    sns.heatmap(matrix, annot=True, cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Correlation between seller measures")
    fig.tight_layout()
    return fig


if __name__ == "__main__":
    plot_delay_levels(clean)
    plot_days_late(clean)
    plot_monthly_trend(clean)
    plot_review_by_delay(review_by_delay)
    plot_state_late_rate(seller_orders)
    plot_score_box(merged)
    plot_correlation(big_sellers)
    plt.show()