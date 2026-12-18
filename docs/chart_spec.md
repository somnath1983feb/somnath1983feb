# Chart Specification — Blinkit 10-Minute Delivery Bottleneck & Fix Dashboard

## Chart 1: Cluster–Time-Band On-Time SLA Performance
* **Question it answers:** Which cluster and time-band combinations break the 10-minute delivery promise most severely across Mumbai and Bengaluru?
* **Chart type and justification rule:** **Sorted horizontal bar chart** (across all 24 qualifying `cluster | band` cells with `>= 150` orders, sorted ascending by `on_time_pct` so the worst bottlenecks sit at the top) justified by the **comparison** rule: comparing discrete operational segments on a common percentage scale (`on_time_pct`) makes rank order and shortfall gaps immediately scannable.
* **Axes and units:** Horizontal axis (value axis): **On-Time Delivery Rate (`on_time_pct`, % of orders delivered in `<= 10` minutes)**, with a vertical reference line at the overall average (`77.9025%`); Vertical axis (category axis): **Cluster × Time Band (`cluster | band`)**.
* **Baseline and lie factor:** The horizontal percentage axis starts at **0%** (`0` baseline). Anchoring at `0%` preserves a lie factor of `1.0`—whereas starting the axis above `0%` would exaggerate the visual gap between `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), `Whitefield | Lunch` (`51.4986%`), and `Powai | Evening` (`70.1717%`), inflating the lie factor above `1`.
* **Colour encoding:** Uses a **colour-blind-safe palette** (Okabe-Ito-based, no rainbow): **hue** distinguishes bottleneck cells (`Andheri | Evening`, `Koramangala | Evening`, `Whitefield | Lunch` in high-contrast vermilion `#D55E00`) from non-bottleneck cells (cool slate blue `#0072B2`), while **sequential saturation** encodes ordered severity of SLA shortfall from lowest `on_time_pct` to highest.
* **Table of values (copied from `outputs/part_b_cell_table.csv`):**

| Cell (`cluster \| band`) | Orders | On-Time Rate (`on_time_pct`, %) | Mean Delivery Time (`mean_delivery_min`, min) |
|---|---|---|---|
| `Andheri \| Evening` | `472` | `8.2627` | `13.6377` |
| `Koramangala \| Evening` | `484` | `30.5785` | `11.8079` |
| `Whitefield \| Lunch` | `367` | `51.4986` | `10.4741` |
| `Powai \| Evening` | `466` | `70.1717` | `9.4871` |
| `HSR Layout \| Evening` | `458` | `72.0524` | `9.3166` |
| `Thane \| Evening` | `452` | `73.0088` | `9.2854` |
| `Whitefield \| Evening` | `425` | `75.5294` | `9.1506` |
| `HSR Layout \| Morning` | `306` | `89.5425` | `7.7614` |
| `Thane \| Morning` | `338` | `89.9408` | `7.7751` |
| `Thane \| Lunch` | `379` | `90.2375` | `7.8971` |
| `Powai \| Afternoon` | `278` | `90.2878` | `7.7266` |
| `Powai \| Lunch` | `378` | `90.4762` | `7.7169` |
| `Koramangala \| Lunch` | `397` | `90.9320` | `7.8942` |
| `Whitefield \| Afternoon` | `314` | `91.0828` | `7.7006` |
| `HSR Layout \| Lunch` | `374` | `91.4439` | `7.8824` |
| `Whitefield \| Morning` | `341` | `91.4956` | `7.7801` |
| `Thane \| Afternoon` | `280` | `91.7857` | `7.6821` |
| `Andheri \| Afternoon` | `317` | `91.7981` | `7.6877` |
| `HSR Layout \| Afternoon` | `318` | `91.8239` | `7.7327` |
| `Andheri \| Morning` | `297` | `91.9192` | `7.7576` |
| `Andheri \| Lunch` | `377` | `92.0424` | `7.7772` |
| `Powai \| Morning` | `315` | `92.0635` | `7.7968` |
| `Koramangala \| Morning` | `317` | `92.4290` | `7.6120` |
| `Koramangala \| Afternoon` | `284` | `92.6056` | `7.6268` |

---

## Chart 2: Candidate Fix Sizing — Estimated Minutes Saved vs. Operational Priority
* **Question it answers:** How many total delivery minutes does each of the three candidate fixes save across the 28-day period, and how does raw minutes saved compare with recommended operational priority?
* **Chart type and justification rule:** **Horizontal bar chart** justified by the **comparison** rule: comparing three discrete interventions (`shorter_radius_0_5km`, `evening_peak_capacity`, `fruits_veg_picking`) on total estimated minutes saved requires direct length comparison across categories.
* **Axes and units:** Horizontal axis (value axis): **Estimated Total Minutes Saved (`minutes`, across `model_n = 8734` clean orders over 28 days)**; Vertical axis (category axis): **Candidate Fix** (`shorter_radius_0_5km`, `evening_peak_capacity`, `fruits_veg_picking`), annotated with both raw minutes-saved rank (`#1`–`#3`) and recommended operational priority (`Priority 1`–`Priority 3`).
* **Baseline and lie factor:** The horizontal minutes-saved axis starts at **0 minutes** (`0` baseline). Starting at `0` keeps the lie factor at `1.0` so bar lengths accurately reflect proportional savings (`9028.5037` vs. `7017.7456` vs. `2960.5123`), avoiding visual exaggeration (`lie factor > 1`) that a truncated baseline would produce.
* **Colour encoding:** Uses a **colour-blind-safe palette** (no rainbow): **hue** separates direct bottleneck-targeted operational fixes (`evening_peak_capacity` and `fruits_veg_picking` in teal `#009E73`) from coverage-trade-off interventions (`shorter_radius_0_5km` in amber/ochre `#E69F00`), while **saturation** tracks ordered magnitude of minutes saved from highest to lowest.
* **Table of values (copied from `outputs/part_c_results.txt`):**

| Fix Key | Raw Savings Rank | Estimated Minutes Saved (`min`) |
|---|---|---|
| `shorter_radius_0_5km` | `1` (`fix_rank_1`) | `9028.5037` (`fix_rank_1_minutes_saved`) |
| `evening_peak_capacity` | `2` (`fix_rank_2`) | `7017.7456` (`fix_rank_2_minutes_saved`) |
| `fruits_veg_picking` | `3` (`fix_rank_3`) | `2960.5123` (`fix_rank_3_minutes_saved`) |

---

## Chart 3: Mean Regression Residual by Cluster (Unmodeled Local Delay)
* **Question it answers:** Which clusters still run slower than the four-predictor OLS model predicts (`model_r2 = 0.6790`), indicating unmodeled local bottlenecks?
* **Chart type and justification rule:** **Diverging horizontal bar chart** justified by the **comparison** rule (with a `+0.5` min alert threshold line): comparing signed mean residuals (`residual = delivery_min - prediction`) across all six clusters immediately separates `Andheri` (`0.9345` min, above `+0.5` min) from clusters with lower or negative mean residuals.
* **Axes and units:** Horizontal axis (value axis): **Mean Residual (`residual`, minutes)**, anchored at `0.0` minutes with a dashed vertical threshold line at `+0.5` minutes (`clusters_flagged_residual_gt_0_5`); Vertical axis (category axis): **Cluster** (`Andheri`, `Koramangala`, `Whitefield`, `Powai`, `HSR Layout`, `Thane`), sorted descending by mean residual.
* **Baseline and lie factor:** The residual axis is anchored at **0.0 minutes** (`0` baseline, extending symmetrically across negative and positive values). Anchoring at `0.0` preserves a lie factor of `1.0` so `Andheri`'s `+0.9345` minute residual is shown in true proportion relative to `Koramangala` (`0.3145`), `Whitefield` (`0.1895`), `Powai` (`-0.4657`), `HSR Layout` (`-0.4916`), and `Thane` (`-0.4986`).
* **Colour encoding:** Uses a **colour-blind-safe palette** (no rainbow): **hue** distinguishes clusters exceeding the `+0.5` min flag threshold (`Andheri` in vermilion `#D55E00`) from unflagged clusters (`< +0.5` min in cool blue `#56B4E9` / slate `#0072B2`), while **saturation** reflects ordered residual magnitude.
* **Table of values (copied from `outputs/part_c_residual_by_cluster.csv`):**

| Cluster | Mean Residual (`residual`, min) |
|---|---|
| `Andheri` | `0.9345` |
| `Koramangala` | `0.3145` |
| `Whitefield` | `0.1895` |
| `Powai` | `-0.4657` |
| `HSR Layout` | `-0.4916` |
| `Thane` | `-0.4986` |

---

## Dashboard Layout & Interactive Filtering
The three charts sit on a single **tiled** grid dashboard—with Chart 1 occupying the full left column so all 24 `cluster | band` bars remain legible without scrolling, and Chart 2 stacked above Chart 3 in the right column—preventing overlapping panels or clipping across screen sizes. **Chart 1 (Cluster–Time-Band On-Time SLA Performance)** acts as the primary interactive cross-filter for the dashboard: selecting any cluster or time band highlights the corresponding cluster residual bar in Chart 3 and filters the contextual order-volume annotations on Chart 2. At the top of the dashboard, the reader gets interactive global filter controls for **City** (`All`, `Mumbai`, `Bengaluru`), **Time Band** (`All`, `Morning`, `Afternoon`, `Lunch`, `Evening`), **Product Category** (`All`, `Fruits & Vegetables`, `Dairy & Bread`, etc.), and a **Flagged Residual (`> +0.5 min`)** toggle.