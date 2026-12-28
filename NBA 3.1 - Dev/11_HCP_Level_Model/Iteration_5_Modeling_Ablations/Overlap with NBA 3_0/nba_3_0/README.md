# Predicted vs actual lift and gain on the universe overlap: NBA 3.0 (LightGBM Tweedie)

* Source: `../overlap_predictions_c27_c28.csv` (from notebook 01_overlap_and_nba30_predictions). Prediction column PRED_NBRX_30: NBA 3.0 LightGBM Tweedie model runs:/f583bcbc9d56477fae983d44c16f8c70/model, scored by 01_overlap_and_nba30_predictions on the NBA 3.0 feature snapshots 2026_08_27 (C27) and 2026_09_25 (C28).
* HCPs: only the HCPs present in both the NBA 3.1 HCP universe and the NBA 3.0 data: 217,618 in C27 and 218,498 in C28. Actual NBRx (TARGET_NBRX) and the existing-writer flag (NBA 3.1 IS_EXISTING_WRITER) are the same for both models.
* Groups: within each population (all HCPs, existing writers, non-writers), HCPs ranked by the model's prediction descending (ties by PROVIDER_ID ascending) and split into 40 equal groups (2.5% each) by rank position, the same method as `lift_gain()` in 03_lift_gain_40_nba31_vs_nba30.
* ACTUAL_LIFT_NBRX = actual NBRx per HCP in the group / average actual NBRx per HCP in the population.
* PRED_LIFT_NBRX = predicted NBRx per HCP in the group / average predicted NBRx per HCP in the population (each curve normalised by its own average).
* ACTUAL_GAIN_NBRX / PRED_GAIN_NBRX = cumulative share of total actual / total predicted NBRx from group 1 down to the group.
* FORECAST_OVER_ACTUAL = predicted NBRx / actual NBRx in the group (blank if the group has 0 actual NBRx).
* The actual columns and FORECAST_NBRX match `../lift_gain_40_nba31_vs_nba30_c27_c28.csv`.

## Files
* `pred_vs_actual_lift_gain_40_c{27,28}_{all_hcps,existing_writers,non_writers}.csv`: 40 rows each. Columns COHORT, GROUP, GROUP_N, HCPS, CUM_HCP_SHARE, FORECAST_NBRX, ACTUAL_NBRX, FORECAST_OVER_ACTUAL, PRED_LIFT_NBRX, ACTUAL_LIFT_NBRX, PRED_GAIN_NBRX, ACTUAL_GAIN_NBRX.
* `pred_vs_actual_lift_c{27,28}_{pop}.png`: predicted vs actual lift, all 40 groups.
* `pred_vs_actual_gain_c{27,28}_{pop}.png`: predicted vs actual cumulative gain, with random diagonal and top-20% inset.
