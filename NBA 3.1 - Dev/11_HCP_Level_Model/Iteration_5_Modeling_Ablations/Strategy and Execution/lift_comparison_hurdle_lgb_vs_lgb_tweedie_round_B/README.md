# Lift comparison: hurdle_lgb vs lgb_tweedie (Iteration 5, round B)

* Runs (experiment 2732438901047875): hurdle_lgb | round B = 1e0be89d8b2c4f44996546ba4eeaac34; lgb_tweedie | round B = 3f2934e4eefc4170b4844db39e97d010.
* Source: each run's `lift_gain_50/` artifacts (recomputed from its predictions/predictions_c25_c28.parquet and matched exactly before plotting).
* Method: HCPs ranked by PRED_NBRX (ties by PROVIDER_ID), 50 equal-HCP groups (2% each), separately for existing writers, non-writers and all HCPs; c27 and c28.
* Lift = NBRx (or writers) per HCP in the group / population average (random = 1). Gain = cumulative share captured. Writers = HCPs with NBRx > 0 in the month.
* Charts `lift_compare_c{27,28}_{existing_writers,non_writers,all_hcps}.png`: top row NBRx, bottom row writers; left = lift by group, right = cumulative gain (inset: top 20% of HCPs).
* `lift_compare_hurdle_vs_lgb_round_B_c27_c28.csv`: 300 rows (2 cohorts x 3 populations x 50 groups), both models side by side plus HURDLE minus LGB differences.

## Predicted vs actual lift and gain (per model)
* Subfolders `hurdle_lgb/` and `lgb_tweedie/`: for C27 and C28 and for all HCPs, existing writers and non-writers, 50-group tables of predicted vs actual NBRx lift and cumulative gain (6 CSVs), plus predicted vs actual lift plots (6 PNGs) and gain plots (6 PNGs). Predicted lift is normalised by the average predicted NBRx per HCP. See each subfolder's README.md.
