import os
import pandas as pd
from helpers import (
    load_csv,
    drop_exact_duplicates,
    count_distinct,
    fmt,
    welch_test,
    ols_report,
)

os.makedirs("outputs", exist_ok=True)
# 1. Load and deduplicate first (at the top of your main logic)
df_raw = load_csv("data/orders_raw.csv")
df = drop_exact_duplicates(df_raw)

# 2. Everything after this uses `df` (deduplicated) for counts, groupbys, and tests:
# e.g., count_distinct(df["cluster"]), df.groupby(...), welch_test(...), ols_report(...)
# 1. Inspect missing values and filter invalid/outlier rows
print("Missing counts:\n", df.isna().sum())

# Example boolean mask with parentheses around each condition
df_valid = df[(df["items"] > 0) & (df["distance_km"] > 0)].copy()

# Drop missing delivery_min for time-based metrics, or fill missing values where appropriate
df_timed = df_valid.dropna(subset=["delivery_min"]).copy()

# 2. Derived columns (arithmetic, string join, normalized date, .map, .apply)
df_timed["order_date"] = pd.to_datetime(df_timed["order_ts"]).dt.normalize()
df_timed["cluster_city"] = df_timed["cluster"] + " | " + df_timed["city"]
df_timed["cluster_category"] = df_timed["cluster"] + " | " + df_timed["category"]
df_timed["min_per_km"] = df_timed["delivery_min"] / df_timed["distance_km"]

def clean_label(val):
    if pd.isna(val):
        return val
    return str(val).strip()

def classify_speed(row):
    return "fast" if row["delivery_min"] <= 15 else "slow"

df_timed["cluster_clean"] = df_timed["cluster"].map(clean_label)
df_timed["speed_class"] = df_timed.apply(classify_speed, axis=1)
# 1. Groupby on a single column at a time (never .mean() on a whole DataFrame with text)
mean_deliv = df_timed.groupby("cluster_clean")["delivery_min"].mean()
med_deliv = df_timed.groupby("cluster_clean")["delivery_min"].median()
std_deliv = df_timed.groupby("cluster_clean")["delivery_min"].std()
total_orders = df_timed.groupby("cluster_clean")["order_id"].count()
total_items = df_timed.groupby("cluster_clean")["items"].sum()

# Put multiple groupby Series side by side (they share the group key as their index)
cluster_summary = pd.DataFrame({
    "mean_delivery_min": mean_deliv,
    "median_delivery_min": med_deliv,
    "std_delivery_min": std_deliv,
    "total_items": total_items,
    "order_count": total_orders,
})

# Two-column grouping via combined key column
by_cluster_cat = df_timed.groupby("cluster_category")["delivery_min"].mean()

# 2. Sort, check length, inspect top rows/cells
print("Distinct clusters:", count_distinct(df_timed["cluster_clean"]))
print("Summary row count:", len(cluster_summary))

sorted_summary = cluster_summary.sort_values(by="mean_delivery_min", ascending=False)
print(sorted_summary.head(3))

top_cluster = sorted_summary.index[0]
second_row = sorted_summary.iloc[1]
top_mean = sorted_summary.loc[top_cluster, "mean_delivery_min"]

# 3. Merge example (key becomes a regular column)
store_info = df[["store_id", "city"]].drop_duplicates()
store_counts = df_timed.groupby("store_id")["order_id"].count().reset_index(name="order_count")
merged_stores = pd.merge(store_counts, store_info, on="store_id", how="left")

# 4. Correlation matrix
corr_df = df_timed[["items", "distance_km", "riders_per_open_order", "delivery_min"]].corr()

# 5. Statistical helpers (when needed by your brief)
# welch_test(a, b) -> (mean_a, mean_b, t, df, p_one_tail) for H1: mean(a) < mean(b)
# ols_report(X, y) -> (table, r2, n) where X is numeric with no NaNs and y is a Series
# When the key is the DataFrame index:
sorted_summary.to_csv("outputs/cluster_summary.csv", index_label="cluster", float_format="%.4f")
corr_df.to_csv("outputs/correlations.csv", index_label="metric", float_format="%.4f")

# When the key is already an ordinary column:
merged_stores.to_csv("outputs/store_summary.csv", index=False, float_format="%.4f")