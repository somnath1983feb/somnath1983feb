import os
import sys
from pathlib import Path
import pandas as pd

# Ensure the parent `capstone` folder is on sys.path so `helpers.py` can be imported
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from helpers import (
    load_csv,
    drop_exact_duplicates,
    count_distinct,
    fmt,
    welch_test,
)

os.makedirs(PROJECT_ROOT / "outputs", exist_ok=True)


def get_clean_orders():
    """Rebuild the exact cleaned order table from Part A."""
    # 1. Load & drop exact duplicates (keep first occurrence)
    df_raw = load_csv(PROJECT_ROOT / "data" / "orders_raw.csv")
    df = drop_exact_duplicates(df_raw).copy()

    # Compute valid medians BEFORE replacing impossible values
    valid_delivery_median = float(
        df.loc[df["delivery_min"].notna() & (df["delivery_min"] <= 90), "delivery_min"].median()
    )
    valid_distance_median = float(
        df.loc[df["distance_km"].notna() & (df["distance_km"] <= 10), "distance_km"].median()
    )

    # 3. Standardise cluster and category text with .map() and plain def functions
    cluster_map = {
        "andheri": "Andheri",
        "andheri w": "Andheri",
        "powai": "Powai",
        "thane": "Thane",
        "koramangala": "Koramangala",
        "kormangala": "Koramangala",
        "whitefield": "Whitefield",
        "white field": "Whitefield",
        "hsr": "HSR Layout",
        "hsr layout": "HSR Layout",
    }

    def clean_cluster(val):
        if pd.isna(val):
            return val
        return cluster_map.get(str(val).strip().lower(), str(val).strip())

    def clean_category(val):
        if pd.isna(val):
            return val
        cleaned = " ".join(str(val).strip().lower().split())
        cleaned = cleaned.replace(" and ", " & ")
        return cleaned.title()

    df["cluster"] = df["cluster"].map(clean_cluster)
    df["category"] = df["category"].map(clean_category)

    # 4. Replace impossible values (> 90 min delivery, > 10 km distance) with pre-computed medians
    def fix_delivery(row):
        val = row["delivery_min"]
        if pd.notna(val) and val > 90:
            return valid_delivery_median
        return val

    def fix_distance(row):
        val = row["distance_km"]
        if pd.notna(val) and val > 10:
            return valid_distance_median
        return val

    df["delivery_min"] = df.apply(fix_delivery, axis=1)
    df["distance_km"] = df.apply(fix_distance, axis=1)

    # 5. Drop rows with blank delivery_min
    df_clean = df.dropna(subset=["delivery_min"]).copy()

    # 6. Derived columns from Part A + `cell` for Part B
    def extract_hour(ts):
        return int(str(ts)[11:13])

    def assign_band(hr):
        if 6 <= hr <= 10:
            return "Morning"
        if 11 <= hr <= 14:
            return "Lunch"
        if 15 <= hr <= 18:
            return "Afternoon"
        return "Evening"

    def is_on_time(val):
        return 1 if val <= 10 else 0

    def is_on_time_strict(val):
        return 1 if val < 10 else 0

    def is_fruits_veg(cat):
        return 1 if cat == "Fruits & Vegetables" else 0

    def is_evening_peak(band):
        return 1 if band == "Evening" else 0

    df_clean["order_date"] = pd.to_datetime(df_clean["order_ts"]).dt.normalize()
    df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
    df_clean["band"] = df_clean["order_hour"].map(assign_band)
    df_clean["on_time"] = df_clean["delivery_min"].map(is_on_time)
    df_clean["on_time_strict"] = df_clean["delivery_min"].map(is_on_time_strict)
    df_clean["fruits_veg"] = df_clean["category"].map(is_fruits_veg)
    df_clean["evening_peak"] = df_clean["band"].map(is_evening_peak)

    # Derived combined key required by Part B.1
    df_clean["cell"] = df_clean["cluster"] + " | " + df_clean["band"]

    return df_clean


df_clean = get_clean_orders()
# --- Step 3: Reusable single-key groupby table builder ---
def build_breakdown_table(df, key_col):
    orders = df.groupby(key_col)["order_id"].count()
    on_time_pct = df.groupby(key_col)["on_time"].mean() * 100.0
    mean_delivery_min = df.groupby(key_col)["delivery_min"].mean()

    table = pd.DataFrame({
        "orders": orders,
        "on_time_pct": on_time_pct,
        "mean_delivery_min": mean_delivery_min,
    })
    return table.sort_values(by="on_time_pct", ascending=True)


# --- Step 4: Build all four tables and export to CSV ---
cell_table_all = build_breakdown_table(df_clean, "cell")
cell_table = cell_table_all[cell_table_all["orders"] >= 150].copy()

band_table = build_breakdown_table(df_clean, "band")
category_table = build_breakdown_table(df_clean, "category")
cluster_table = build_breakdown_table(df_clean, "cluster")

cell_table.to_csv(PROJECT_ROOT / "outputs" / "part_b_cell_table.csv", index_label="cell", float_format="%.4f")
band_table.to_csv(PROJECT_ROOT / "outputs" / "part_b_band_table.csv", index_label="band", float_format="%.4f")
category_table.to_csv(PROJECT_ROOT / "outputs" / "part_b_category_table.csv", index_label="category", float_format="%.4f")
cluster_table.to_csv(PROJECT_ROOT / "outputs" / "part_b_cluster_table.csv", index_label="cluster", float_format="%.4f")
# --- Step 5: Extract B.1 bottleneck and lowest-performing keys ---
cells_with_150_or_more = len(cell_table)

bottleneck_1 = cell_table.index[0]
bottleneck_1_on_time_pct = float(cell_table.loc[bottleneck_1, "on_time_pct"])

bottleneck_2 = cell_table.index[1]
bottleneck_2_on_time_pct = float(cell_table.loc[bottleneck_2, "on_time_pct"])

bottleneck_3 = cell_table.index[2]
bottleneck_3_on_time_pct = float(cell_table.loc[bottleneck_3, "on_time_pct"])

fourth_lowest_cell = cell_table.index[3]
fourth_lowest_on_time_pct = float(cell_table.loc[fourth_lowest_cell, "on_time_pct"])

lowest_band = band_table.index[0]
lowest_band_on_time_pct = float(band_table.loc[lowest_band, "on_time_pct"])

lowest_category = category_table.index[0]
lowest_category_on_time_pct = float(category_table.loc[lowest_category, "on_time_pct"])

lowest_cluster = cluster_table.index[0]
lowest_cluster_on_time_pct = float(cluster_table.loc[lowest_cluster, "on_time_pct"])

bottleneck_orders = int(
    df_clean[
        (df_clean["cell"] == bottleneck_1)
        | (df_clean["cell"] == bottleneck_2)
        | (df_clean["cell"] == bottleneck_3)
    ]["order_id"].count()
)
# --- B.2: Welch two-sample one-tailed t-tests (alpha = 0.05) ---
# Test 1: non-bottleneck orders (a) vs. bottleneck orders (b)
is_bottleneck = (
    (df_clean["cell"] == bottleneck_1)
    | (df_clean["cell"] == bottleneck_2)
    | (df_clean["cell"] == bottleneck_3)
)
test1_a = df_clean.loc[~is_bottleneck, "delivery_min"]
test1_b = df_clean.loc[is_bottleneck, "delivery_min"]
test1_mean_a, test1_mean_b, test1_t, test1_df, test1_p_one_tail = welch_test(test1_a, test1_b)
test1_reject_h0 = "yes" if test1_p_one_tail < 0.05 else "no"

# Test 2: Thane orders (a) vs. Powai orders (b)
test2_a = df_clean.loc[df_clean["cluster"] == "Thane", "delivery_min"]
test2_b = df_clean.loc[df_clean["cluster"] == "Powai", "delivery_min"]
test2_mean_a, test2_mean_b, test2_t, test2_df, test2_p_one_tail = welch_test(test2_a, test2_b)
test2_reject_h0 = "yes" if test2_p_one_tail < 0.05 else "no"
# --- Step 6: Write outputs/part_b_results.txt in exact key order(all 28 keys) ---
results = [
    ("cells_with_150_or_more", cells_with_150_or_more),
    ("bottleneck_1", bottleneck_1),
    ("bottleneck_1_on_time_pct", bottleneck_1_on_time_pct),
    ("bottleneck_2", bottleneck_2),
    ("bottleneck_2_on_time_pct", bottleneck_2_on_time_pct),
    ("bottleneck_3", bottleneck_3),
    ("bottleneck_3_on_time_pct", bottleneck_3_on_time_pct),
    ("fourth_lowest_cell", fourth_lowest_cell),
    ("fourth_lowest_on_time_pct", fourth_lowest_on_time_pct),
    ("lowest_band", lowest_band),
    ("lowest_band_on_time_pct", lowest_band_on_time_pct),
    ("lowest_category", lowest_category),
    ("lowest_category_on_time_pct", lowest_category_on_time_pct),
    ("lowest_cluster", lowest_cluster),
    ("lowest_cluster_on_time_pct", lowest_cluster_on_time_pct),
    ("bottleneck_orders", bottleneck_orders),
    ("test1_mean_a", float(test1_mean_a)),
    ("test1_mean_b", float(test1_mean_b)),
    ("test1_t", float(test1_t)),
    ("test1_df", float(test1_df)),
    ("test1_p_one_tail", float(test1_p_one_tail)),
    ("test1_reject_h0", test1_reject_h0),
    ("test2_mean_a", float(test2_mean_a)),
    ("test2_mean_b", float(test2_mean_b)),
    ("test2_t", float(test2_t)),
    ("test2_df", float(test2_df)),
    ("test2_p_one_tail", float(test2_p_one_tail)),
    ("test2_reject_h0", test2_reject_h0),
]

with open(PROJECT_ROOT / "outputs" / "part_b_results.txt", "w", encoding="utf-8") as f:
    for key, val in results:
        f.write(f"{key} = {fmt(val)}\n")