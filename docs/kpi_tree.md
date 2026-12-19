# KPI Tree — On-Time Delivery Rate Calculated

* **North Star:** `on_time_pct` (`delivery_min <= 10`, expressed as percentage) = **77.9025%** | **Owner:** Head of Last-Mile Operations
  * **Influencing Metrics**
    * **Evening peak order share** (`evening_peak_orders / rows_clean` = `2757 / 8734` = **0.3157** / 31.57%) | **Owner:** Demand & Capacity Planner
      * A higher share of evening peak orders increases rider contention during busy hours and lowers `on_time_pct`.
    * **Fruits & vegetables order share** (`fruits_veg_orders / rows_clean` = `1891 / 8734` = **0.2165** / 21.65%) | **Owner:** Dark Store Picking Lead
      * A higher share of fruits and vegetables orders adds extra store picking time, which increases delivery duration and pulls `on_time_pct` down.
    * **Mean delivery time** (`mean_delivery_min` = **8.7362** minutes) | **Owner:** Fleet Operations Manager
      * Lowering mean delivery time shifts more orders under the 10-minute SLA cutoff and raises `on_time_pct`.
    * **Daily order volume** (`rows_clean / distinct_order_dates` = `8734 / 28` = **311.9286** orders/day) | **Owner:** Store Operations Lead
      * Higher daily order volume increases store packing and dispatch queues, which reduces `on_time_pct` when rider capacity does not scale with demand.
  * **Guardrails**
    * **Strict on-time delivery rate** (`on_time_pct_strict`, `delivery_min < 10` = **65.0905%**) | **Owner:** Customer Experience Lead
      * Pushing `on_time_pct` (`<= 10`) could bunch deliveries right on the 10.0-minute boundary, leaving strict `< 10` performance unimproved or worse.
    * **Median delivery time** (`median_delivery_min` = **9.0000** minutes) | **Owner:** Fleet Operations Manager
      * Prioritising easy or nearby orders to boost `on_time_pct` could let harder or longer orders take longer, raising the median delivery time.
    * **Blank delivery-time share** (`blank_delivery_min / rows_after_dedupe` = `266 / 9000` = **0.0296** / 2.96%) | **Owner:** Data & Telemetry Lead
      * Rushing dispatch or altering completion logging to improve SLA metrics could increase missing (`blank`) delivery-time records.

This KPI tree is descriptive-showing what happened in the current baseline-while Part C adds prescriptive recommendations on what actions should be taken.