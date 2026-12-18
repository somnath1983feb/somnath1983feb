# Verification Log — Baseline vs. Guided Assistant Runs

## 1. Claim-by-Claim Audit of Guided Reply (`agent/run_1.md`)

| # | Claim in Guided Reply (`agent/run_1.md`) | Source File & Verified Value | Verdict |
|---|---|---|---|
| 1 | "Across the 8,734 cleaned orders (4,349 in Mumbai and 4,385 in Bengaluru across 28 order dates)" | `outputs/part_a_results.txt`: `rows_clean = 8734`, `orders_mumbai = 4349`, `orders_bengaluru = 4385`, `distinct_order_dates = 28` | Supported |
| 2 | "overall inclusive on-time delivery (<= 10 minutes) is 77.9025% (strict < 10 minutes is 65.0905%...)" | `outputs/part_a_results.txt`: `on_time_pct = 77.9025`, `on_time_pct_strict = 65.0905` | Supported |
| 3 | "Andheri | Evening (Mumbai): 8.2627% on-time ... Koramangala | Evening (Bengaluru): 30.5785% on-time ... Whitefield | Lunch (Bengaluru): 51.4986% on-time" | `outputs/part_b_results.txt`: `bottleneck_1 = Andheri | Evening` (`8.2627`), `bottleneck_2 = Koramangala | Evening` (`30.5785`), `bottleneck_3 = Whitefield | Lunch` (`51.4986`) | Supported |
| 4 | "Test 1 ... means of 8.1374 min vs. 12.0907 min ... p = 0.0000 < 0.05. We reject H0" and "Test 2 ... means of 8.2602 min vs. 8.3104 min ... p = 0.2697 >= 0.05. We fail to reject H0" | `outputs/part_b_results.txt`: `test1_mean_a = 8.1374`, `test1_mean_b = 12.0907`, `test1_p_one_tail = 0.0000`, `test1_reject_h0 = yes`; `test2_mean_a = 8.2602`, `test2_mean_b = 8.3104`, `test2_p_one_tail = 0.2697`, `test2_reject_h0 = no` | Supported |
| 5 | "In the final 4-predictor OLS model (n = 8,734, R^2 = 0.6790, intercept = 2.4396 min ... evening_peak: +2.5454 min ... distance_km: +2.0674 min per km ... fruits_veg: +1.5656 min ... items: +0.3472 min per item)" | `outputs/part_c_results.txt`: `model_n = 8734`, `model_r2 = 0.6790`, `coef_intercept = 2.4396`, `coef_evening_peak = 2.5454`, `coef_distance_km = 2.0674`, `coef_fruits_veg = 1.5656`, `coef_items = 0.3472` | Supported |
| 6 | "shorter_radius_0_5km ... 9,028.5037 min ... evening_peak_capacity ... 7,017.7456 min ... fruits_veg_picking ... 2,960.5123 min" | `outputs/part_c_results.txt`: `fix_rank_1 = shorter_radius_0_5km` (`9028.5037`), `fix_rank_2 = evening_peak_capacity` (`7017.7456`), `fix_rank_3 = fruits_veg_picking` (`2960.5123`) | Supported |
| 7 | "Andheri is the only cluster flagged with a mean residual exceeding +0.5 minutes, at +0.9345 minutes." | `outputs/part_c_results.txt`: `clusters_flagged_residual_gt_0_5 = Andheri`, `top_residual_cluster = Andheri`, `top_residual_cluster_mean = 0.9345` | Supported |

---

## 2. Defects Found Across Baseline and Guided Replies

1. **Defect 1 (Baseline Run — Ungrounded Facts, Unverified Locations, and Missing Dataset Metrics):** In `agent/baseline_run.md`, without the grounding pack, the assistant relied on general quick-commerce assumptions and named an unverified locality ("Bellandur") not present in our six clusters (`Andheri`, `Powai`, `Thane`, `Koramangala`, `Whitefield`, `HSR Layout`), while providing zero numbers from `outputs/part_a_results.txt`, `outputs/part_b_results.txt`, or `outputs/part_c_results.txt`.
2. **Defect 2 (Baseline Run — Recommendations Not Grounded in Tested Fixes or Minute-Savings Estimates):** In `agent/baseline_run.md`, the assistant proposed interventions (such as MyGate/NoBrokerHood integrations, two-wheeler micro-parking bays, and monsoon replenishment runs) that were not evaluated in Part C and lacked any minute-savings sizing from our regression model, rather than focusing on `evening_peak_capacity`, `fruits_veg_picking`, and `shorter_radius_0_5km`.
3. **Guided Run Check (`agent/run_1.md`):** Every quoted number, hypothesis test, regression coefficient, fix minute-savings estimate, and residual value in `agent/run_1.md` was checked against `outputs/part_a_results.txt`, `outputs/part_b_results.txt`, and `outputs/part_c_results.txt`, and all subtraction/multiplication arithmetic was verified—confirming zero factual or numerical errors in the guided reply itself (though it did include a brief external note on Blinkit's marketing claim outside the grounding pack).

---

## 3. Baseline-vs.-Guided Comparison (Three Sentences)
Adding the agent specification and grounding pack replaced generic industry guesses with exact, verifiable figures from our 8,734-order dataset, pinpointing `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), and `Whitefield | Lunch` (`51.4986%`) and accurately sizing all three candidate fixes. It also enforced structured analytical reasoning—separating raw minutes-saved rank (`shorter_radius_0_5km` at `9028.5037` minutes) from operational priority (`evening_peak_capacity` and `fruits_veg_picking` first) while flagging `Andheri`'s `+0.9345`-minute residual and observational limits. However, the grounding pack did not supply live operational telemetry or causal proof from a randomised A/B test, so human verification and controlled experimentation remain essential before full rollout.