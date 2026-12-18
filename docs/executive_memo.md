# Executive Memo: Fixing Blinkit's 10-Minute SLA Breakdown

**To:** Regional Operations Director, Mumbai & Bengaluru  
**From:** Operations Analytics  
**Date:** December 16, 2026  

## The Problem
Across `8,734` cleaned orders (`4,349` Mumbai, `4,385` Bengaluru) over `28` days, overall 10-minute on-time delivery is `77.9025%` (`65.0905%` strict `< 10` minutes), but the promise breaks in three bottlenecks (`1,323` orders): `Andheri | Evening` (`8.2627%`), `Koramangala | Evening` (`30.5785%`), and `Whitefield | Lunch` (`51.4986%`). Operations must prioritize fixes without overspending INR budget or cutting order volume.

## The Challenge
Raw logs had `60` duplicate rows, `266` blank delivery times, `23` impossible delivery times, `42` impossible distances, and inconsistent cluster/category spellings (`17` to `6` clusters; `10` to `5` categories) that had to be cleaned first. Statistically, `riders_per_open_order` correlates at `-0.9607` with `evening_peak`, distorting rider impact (`+0.2662` min) when included. Furthermore, OLS regression (`R^2 = 0.6790`) shows observational correlation rather than causal proof, and `Andheri` carries an unexplained mean residual of `+0.9345` minutes—**cause unknown** from order logs alone.

## The Resolution
Prioritize **`evening_peak_capacity`** (`7017.7456` estimated minutes saved; `+2.5454` min evening penalty) first, **`fruits_veg_picking`** (`2960.5123` minutes saved across `1,891` orders; `+1.5656` min penalty) second, and hold **`shorter_radius_0_5km`** (`9028.5037` minutes saved) as a targeted fallback so we fix failing peak cells before shrinking zone coverage.

* **Caveat:** If a controlled experiment shows evening delays stem mainly from road gridlock or store staging rather than rider supply, adding riders alone will recover less than `2.5454` minutes per order and require dark-store layout changes first.
* **Next Step & Owner:** **Cluster Operations Lead (Mumbai & Bengaluru)** will start a four-week store-shift A/B test for `evening_peak_capacity` in Andheri and Koramangala alongside an Andheri dark-store audit by **January 15, 2027**.