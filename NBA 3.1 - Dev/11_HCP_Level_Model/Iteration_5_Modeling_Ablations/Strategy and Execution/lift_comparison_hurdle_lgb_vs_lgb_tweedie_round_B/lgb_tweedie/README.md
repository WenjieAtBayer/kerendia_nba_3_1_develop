# Predicted vs actual lift and gain: LightGBM Tweedie (round B)

* Source: MLflow run `3f2934e4eefc4170b4844db39e97d010` (experiment 2732438901047875), artifact `predictions/predictions_c25_c28.parquet`; cohorts C27 and C28, 294,726 HCPs each.
* Groups: within each population (all HCPs, existing writers, non-writers), HCPs ranked by PRED_NBRX descending (ties by PROVIDER_ID ascending) and split into 50 equal groups (2% each) by rank position, the same method as `lift_gain_table_groups` in 00_shared_utils.
* ACTUAL_LIFT_NBRX = actual NBRx per HCP in the group / average actual NBRx per HCP in the population.
* PRED_LIFT_NBRX = predicted NBRx per HCP in the group / average predicted NBRx per HCP in the population (each curve normalised by its own average).
* ACTUAL_GAIN_NBRX / PRED_GAIN_NBRX = cumulative share of total actual / total predicted NBRx from group 1 down to the group.
* FORECAST_OVER_ACTUAL = predicted NBRx / actual NBRx in the group (blank if the group has 0 actual NBRx).
* Actual columns match `../lift_compare_hurdle_vs_lgb_round_B_c27_c28.csv` and FORECAST_NBRX matches the run's `lift_gain_50/` artifacts.

## Files
* `pred_vs_actual_lift_gain_50_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: 50 rows each. Columns COHORT, GROUP, GROUP_N, HCPS, CUM_HCP_SHARE, FORECAST_NBRX, ACTUAL_NBRX, FORECAST_OVER_ACTUAL, PRED_LIFT_NBRX, ACTUAL_LIFT_NBRX, PRED_GAIN_NBRX, ACTUAL_GAIN_NBRX.
* `pred_vs_actual_lift_c{27,28}_{pop}.png`: predicted vs actual lift, all 50 groups.
* `pred_vs_actual_gain_c{27,28}_{pop}.png`: predicted vs actual cumulative gain, with random diagonal and top-20% inset.
