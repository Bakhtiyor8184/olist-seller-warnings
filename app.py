"""Streamlit dashboard: which Olist sellers need a warning?"""
import sys
import sqlite3
sys.path.append("script")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import streamlit as st
from cleaning import seller_orders, big_sellers
from plots import (plot_delay_levels, plot_score_box, plot_monthly_trend, plot_days_late,
                   plot_review_by_delay, plot_state_late_rate, plot_correlation)
from auth import require_login

st.set_page_config(page_title="Olist seller warnings", page_icon="📦", layout="wide")
sns.set_theme(style="whitegrid")
require_login()


def show(fig):
    """Draw a chart and free its memory."""
    st.pyplot(fig)
    plt.close(fig)


# Data
info = pd.read_csv("data/olist_sellers_dataset.csv")
full = seller_orders.merge(info, on="seller_id")
full["date"] = pd.to_datetime(full["order_purchase_timestamp"]).dt.date

# Filters
st.sidebar.header("Filters")
states = st.sidebar.multiselect("Seller state (empty = all)", sorted(full["seller_state"].unique()))
period = st.sidebar.date_input("Order period", value=(full["date"].min(), full["date"].max()),
                               min_value=full["date"].min(), max_value=full["date"].max(), format="DD/MM/YYYY")

if len(period) != 2:
    st.info("Choose a start date and an end date.")
    st.stop()

selected = full[full["date"].between(period[0], period[1])]
if states:
    selected = selected[selected["seller_state"].isin(states)]

if selected.empty:
    st.warning("No orders for these filters.")
    st.stop()

orders_only = selected.drop_duplicates("order_id")

# Headline numbers
st.title("📦 Olist: which sellers need a warning?")
late = orders_only["is_late"].mean() * 100
overall = full.drop_duplicates("order_id")["is_late"].mean() * 100

col1, col2, col3, col4 = st.columns(4)
col1.metric("Orders", f"{len(orders_only):,}")
delta = f"{late - overall:+.2f} vs all" if round(late - overall, 2) != 0 else None
col2.metric("Late rate", f"{late:.2f}%", delta, delta_color="inverse")
col3.metric("Average review", f"{orders_only['review_score'].mean():.2f} / 5")
col4.metric("Sales (BRL)", f"{selected['price'].sum():,.0f}")

tab1, tab2, tab3 = st.tabs(["Deliveries", "Reviews and trend", "Seller warnings"])

with tab1:
    left, right = st.columns(2)
    with left:
        show(plot_delay_levels(orders_only))
    with right:
        show(plot_days_late(orders_only))

    # SQL on the filtered data
    st.subheader("Late rate by seller state (calculated with SQL)")
    connection = sqlite3.connect(":memory:")
    selected[["order_id", "seller_state", "is_late"]].to_sql("filtered", connection, index=False)
    query = """
    SELECT seller_state,
           COUNT(DISTINCT order_id) AS orders,
           COUNT(DISTINCT CASE WHEN is_late = 1 THEN order_id END) AS late_orders,
           ROUND(100.0 * COUNT(DISTINCT CASE WHEN is_late = 1 THEN order_id END)
                 / COUNT(DISTINCT order_id), 2) AS late_rate
    FROM filtered
    GROUP BY seller_state
    ORDER BY orders DESC
    """
    st.dataframe(pd.read_sql_query(query, connection), hide_index=True)
    connection.close()

with tab2:
    left, right = st.columns(2)
    with left:
        show(plot_score_box(orders_only))
    with right:
        near = orders_only[orders_only["days_late"].between(0, 14)]
        show(plot_review_by_delay(near.groupby("days_late")["review_score"].mean()))

    months = pd.to_datetime(orders_only["order_purchase_timestamp"]).dt.strftime("%Y-%m")
    if months.value_counts().max() >= 500:
        show(plot_monthly_trend(orders_only))
    else:
        st.info("Too few orders per month to show a reliable trend.")

with tab3:
    st.caption("Sellers with 100+ orders. Warnings use all dates, so the date filter does not change them.")

    # Add each seller's state and apply the state filter
    table = big_sellers.join(info.set_index("seller_id")["seller_state"])
    if states:
        table = table[table["seller_state"].isin(states)]

    # Let the user choose warning levels
    levels = st.multiselect("Warning level", ["urgent", "watch", "ok"], default=["urgent", "watch"])
    table = table[table["warning"].isin(levels)].sort_values("sales", ascending=False).round(2)

    # Show urgent first, then watch, then ok (biggest sales first inside each group)
    priority = {"urgent": 0, "watch": 1, "ok": 2}
    table = table.sort_values("warning", key=lambda column: column.map(priority), kind="stable")

    st.dataframe(table)
    st.download_button("Download this list (CSV)", table.to_csv(), "seller_warnings.csv")

    # Two extra charts that always use all the data
    st.subheader("Late rate by state and seller correlations (all dates, all states)")
    left, right = st.columns(2)
    with left:
        show(plot_state_late_rate(seller_orders))
    with right:
        show(plot_correlation(big_sellers))