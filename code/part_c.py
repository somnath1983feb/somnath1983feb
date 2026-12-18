import os
import sys
from pathlib import Path
import numpy as np
import pandas as pd

# Ensure `capstone` root and `code/` are on sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CODE_DIR = Path(__file__).resolve().parent
for p in (str(PROJECT_ROOT), str(CODE_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from helpers import fmt, ols_report
from part_b import get_clean_orders

os.makedirs(PROJECT_ROOT / "outputs", exist_ok=True)

df_clean = get_clean_orders()


def unpack_ols(ols_out):
    """Return (table_df, n_int, r2_float) regardless of whether ols_report returns (tbl, n, r2) or (tbl, r2, n)."""
    tbl, second, third = ols_out
    if float(second) > 1.0 and float(third) <= 1.0:
        return tbl, int(round(float(second))), float(third)
    return tbl, int(round(float(third))), float(second)


# --- C.1.1: Multicollinearity check across all 5 candidate predictors ---
predictors = [
    "items",
    "distance_km",
    "evening_peak",
    "fruits_veg",
    "riders_per_open_order",
]
corr_matrix = df_clean[predictors].corr()

corr_riders_evening_peak = float(corr_matrix.loc["riders_per_open_order", "evening_peak"])
corr_items_distance = float(corr_matrix.loc["items", "distance_km"])

# --- C.1.2: Full OLS model (all 5 predictors) ---
full_tbl, full_n, full_model_r2 = unpack_ols(
    ols_report(df_clean[predictors], df_clean["delivery_min"])
)
full_model_coef_evening_peak = float(full_tbl.loc["evening_peak", "coef"])
full_model_coef_riders = float(full_tbl.loc["riders_per_open_order", "coef"])

# --- C.1.3: Final OLS model (4 predictors, dropping riders_per_open_order) ---
final_predictors = ["items", "distance_km", "evening_peak", "fruits_veg"]
final_tbl, model_n, model_r2 = unpack_ols(
    ols_report(df_clean[final_predictors], df_clean["delivery_min"])
)

ordered_terms = ["intercept", "items", "distance_km", "evening_peak", "fruits_veg"]
final_tbl = final_tbl.loc[ordered_terms]

final_tbl.to_csv(
    PROJECT_ROOT / "outputs" / "part_c_regression.csv",
    index_label="term",
    float_format="%.4f",
)

coef_intercept = float(final_tbl.loc["intercept", "coef"])
p_intercept = float(final_tbl.loc["intercept", "p_value"])

coef_items = float(final_tbl.loc["items", "coef"])
p_items = float(final_tbl.loc["items", "p_value"])

coef_distance_km = float(final_tbl.loc["distance_km", "coef"])
p_distance_km = float(final_tbl.loc["distance_km", "p_value"])

coef_evening_peak = float(final_tbl.loc["evening_peak", "coef"])
p_evening_peak = float(final_tbl.loc["evening_peak", "p_value"])

coef_fruits_veg = float(final_tbl.loc["fruits_veg", "coef"])
p_fruits_veg = float(final_tbl.loc["fruits_veg", "p_value"])


# --- C.2.1: Size and rank the three candidate fixes ---
evening_peak_orders = int(df_clean["evening_peak"].sum())
fruits_veg_orders = int(df_clean["fruits_veg"].sum())

fixes = [
    ("evening_peak_capacity", float(coef_evening_peak * evening_peak_orders)),
    ("fruits_veg_picking", float(coef_fruits_veg * fruits_veg_orders)),
    ("shorter_radius_0_5km", float(coef_distance_km * 0.5 * model_n)),
]
fixes_sorted = sorted(fixes, key=lambda item: item[1], reverse=True)

fix_rank_1, fix_rank_1_minutes_saved = fixes_sorted[0]
fix_rank_2, fix_rank_2_minutes_saved = fixes_sorted[1]
fix_rank_3, fix_rank_3_minutes_saved = fixes_sorted[2]


# --- C.2.2: Predictions, residuals, and cluster-level residual diagnostics ---
def predict_delivery(row):
    return (
        coef_intercept
        + coef_items * row["items"]
        + coef_distance_km * row["distance_km"]
        + coef_evening_peak * row["evening_peak"]
        + coef_fruits_veg * row["fruits_veg"]
    )


df_clean["prediction"] = df_clean.apply(predict_delivery, axis=1)
df_clean["residual"] = df_clean["delivery_min"] - df_clean["prediction"]

residual_by_cluster = (
    df_clean.groupby("cluster")["residual"]
    .mean()
    .sort_values(ascending=False)
)

residual_df = pd.DataFrame({"residual": residual_by_cluster})
residual_df.to_csv(
    PROJECT_ROOT / "outputs" / "part_c_residual_by_cluster.csv",
    index_label="cluster",
    float_format="%.4f",
)

flagged_clusters = sorted(
    [str(cluster_name) for cluster_name, mean_res in residual_by_cluster.items() if float(mean_res) > 0.5]
)
clusters_flagged_residual_gt_0_5 = "; ".join(flagged_clusters) if flagged_clusters else "none"

top_residual_cluster = str(residual_by_cluster.index[0])
top_residual_cluster_mean = float(residual_by_cluster.iloc[0])


# --- Write outputs/part_c_results.txt in exact key order (all 26 keys) ---
results = [
    ("corr_riders_evening_peak", corr_riders_evening_peak),
    ("corr_items_distance", corr_items_distance),
    ("full_model_r2", full_model_r2),
    ("full_model_coef_evening_peak", full_model_coef_evening_peak),
    ("full_model_coef_riders", full_model_coef_riders),
    ("model_n", model_n),
    ("model_r2", model_r2),
    ("coef_intercept", coef_intercept),
    ("p_intercept", p_intercept),
    ("coef_items", coef_items),
    ("p_items", p_items),
    ("coef_distance_km", coef_distance_km),
    ("p_distance_km", p_distance_km),
    ("coef_evening_peak", coef_evening_peak),
    ("p_evening_peak", p_evening_peak),
    ("coef_fruits_veg", coef_fruits_veg),
    ("p_fruits_veg", p_fruits_veg),
    ("fix_rank_1", fix_rank_1),
    ("fix_rank_1_minutes_saved", fix_rank_1_minutes_saved),
    ("fix_rank_2", fix_rank_2),
    ("fix_rank_2_minutes_saved", fix_rank_2_minutes_saved),
    ("fix_rank_3", fix_rank_3),
    ("fix_rank_3_minutes_saved", fix_rank_3_minutes_saved),
    ("clusters_flagged_residual_gt_0_5", clusters_flagged_residual_gt_0_5),
    ("top_residual_cluster", top_residual_cluster),
    ("top_residual_cluster_mean", top_residual_cluster_mean),
]

with open(PROJECT_ROOT / "outputs" / "part_c_results.txt", "w", encoding="utf-8") as f:
    for key, val in results:
        f.write(f"{key} = {fmt(val)}\n")