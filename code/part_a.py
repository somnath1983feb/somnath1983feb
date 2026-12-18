import os
import sys
from pathlib import Path
import pandas as pd

ROOT_DIR = str(Path(__file__).resolve().parent.parent)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from helpers import (
    load_csv,
    drop_exact_duplicates,
    count_distinct,
    fmt,
)

os.makedirs("outputs", exist_ok=True)

# 1. Load & Duplicates (count before dropping, keep first occurrence)
df_raw = load_csv("data/orders_raw.csv")
raw_rows = len(df_raw)
df_dedup = drop_exact_duplicates(df_raw)
rows_after_dedupe = len(df_dedup)
duplicate_rows = raw_rows - rows_after_dedupe

# 2. Count defects on deduplicated table BEFORE any replacement
blank_delivery_min = int(df_dedup["delivery_min"].isna().sum())
impossible_delivery = int((df_dedup["delivery_min"] > 90).sum())
impossible_distance = int((df_dedup["distance_km"] > 10).sum())
distinct_cluster_spellings_before = count_distinct(df_dedup["cluster"])
distinct_category_spellings_before = count_distinct(df_dedup["category"])

# Compute medians of valid values on deduplicated table BEFORE replacing anything
valid_delivery_series = df_dedup.loc[
    df_dedup["delivery_min"].notna() & (df_dedup["delivery_min"] <= 90),
    "delivery_min",
]
valid_distance_series = df_dedup.loc[
    df_dedup["distance_km"].notna() & (df_dedup["distance_km"] <= 10),
    "distance_km",
]
median_valid_delivery = float(valid_delivery_series.median())
median_valid_distance = float(valid_distance_series.median())

df = df_dedup.copy()

# 3. Standardise text with df['col'].map(function) and plain def functions
CLUSTER_MAP = {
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


def standardise_cluster(val):
    if pd.isna(val):
        return val
    key = str(val).strip().lower()
    return CLUSTER_MAP.get(key, str(val).strip())


def standardise_category(val):
    if pd.isna(val):
        return val
    cleaned = " ".join(str(val).strip().lower().split())
    cleaned = cleaned.replace(" and ", " & ")
    return cleaned.title()


df["cluster"] = df["cluster"].map(standardise_cluster)
df["category"] = df["category"].map(standardise_category)

distinct_cluster_after = count_distinct(df["cluster"])
distinct_category_after = count_distinct(df["category"])

# 4. Replace impossible values with medians computed in step 2
def fix_impossible_delivery(row):
    val = row["delivery_min"]
    if pd.notna(val) and val > 90:
        return median_valid_delivery
    return val


def fix_impossible_distance(row):
    val = row["distance_km"]
    if pd.notna(val) and val > 10:
        return median_valid_distance
    return val


df["delivery_min"] = df.apply(fix_impossible_delivery, axis=1)
df["distance_km"] = df.apply(fix_impossible_distance, axis=1)

# 5. Drop rows with blank delivery_min
df_clean = df.dropna(subset=["delivery_min"]).copy()
rows_clean = len(df_clean)

# 6. Derived columns
def extract_hour(ts_str):
    return int(str(ts_str)[11:13])


def assign_band(hour):
    if 6 <= hour <= 10:
        return "Morning"
    if 11 <= hour <= 14:
        return "Lunch"
    if 15 <= hour <= 18:
        return "Afternoon"
    return "Evening"


def calc_on_time(val):
    return 1 if val <= 10 else 0


def calc_on_time_strict(val):
    return 1 if val < 10 else 0


def calc_fruits_veg(cat):
    return 1 if cat == "Fruits & Vegetables" else 0


def calc_evening_peak(band):
    return 1 if band == "Evening" else 0


df_clean["order_date"] = pd.to_datetime(df_clean["order_ts"]).dt.normalize()
df_clean["order_hour"] = df_clean["order_ts"].map(extract_hour)
df_clean["band"] = df_clean["order_hour"].map(assign_band)
df_clean["on_time"] = df_clean["delivery_min"].map(calc_on_time)
df_clean["on_time_strict"] = df_clean["delivery_min"].map(calc_on_time_strict)
df_clean["fruits_veg"] = df_clean["category"].map(calc_fruits_veg)
df_clean["evening_peak"] = df_clean["band"].map(calc_evening_peak)

distinct_order_dates = count_distinct(df_clean["order_date"])
orders_mumbai = int((df_clean["city"] == "Mumbai").sum())
orders_bengaluru = int((df_clean["city"] == "Bengaluru").sum())
on_time_pct = float(df_clean["on_time"].mean() * 100)
on_time_pct_strict = float(df_clean["on_time_strict"].mean() * 100)
mean_delivery_min = float(df_clean["delivery_min"].mean())
median_delivery_min = float(df_clean["delivery_min"].median())
fruits_veg_orders = int(df_clean["fruits_veg"].sum())
evening_peak_orders = int(df_clean["evening_peak"].sum())

# Save cleaned table for later parts if helpful
df_clean.to_csv("outputs/orders_clean.csv", index=False, float_format="%.4f")

results = [
    ("raw_rows", raw_rows),
    ("duplicate_rows", duplicate_rows),
    ("rows_after_dedupe", rows_after_dedupe),
    ("blank_delivery_min", blank_delivery_min),
    ("impossible_delivery", impossible_delivery),
    ("impossible_distance", impossible_distance),
    ("distinct_cluster_spellings_before", distinct_cluster_spellings_before),
    ("distinct_category_spellings_before", distinct_category_spellings_before),
    ("distinct_cluster_after", distinct_cluster_after),
    ("distinct_category_after", distinct_category_after),
    ("median_valid_delivery", median_valid_delivery),
    ("median_valid_distance", median_valid_distance),
    ("rows_clean", rows_clean),
    ("distinct_order_dates", distinct_order_dates),
    ("orders_mumbai", orders_mumbai),
    ("orders_bengaluru", orders_bengaluru),
    ("on_time_pct", on_time_pct),
    ("on_time_pct_strict", on_time_pct_strict),
    ("mean_delivery_min", mean_delivery_min),
    ("median_delivery_min", median_delivery_min),
    ("fruits_veg_orders", fruits_veg_orders),
    ("evening_peak_orders", evening_peak_orders),
]

with open("outputs/part_a_results.txt", "w", encoding="utf-8") as f:
    for key, val in results:
        f.write(f"{key} = {fmt(val)}\n")