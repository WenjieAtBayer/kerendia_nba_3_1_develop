# NBA 3.1 (lgb_tweedie, round B) vs NBA 3.0 on the HCP universe overlap - C27 and C28

* NBA 3.1: MLflow run 3f2934e4eefc4170b4844db39e97d010 (experiment 2732438901047875), predictions/predictions_c25_c28.parquet: PRED_NBRX, TARGET_NBRX (actual NBRx, used for both models), IS_EXISTING_WRITER (used for both models).
* NBA 3.0: model runs:/f583bcbc9d56477fae983d44c16f8c70/model (LightGBM Tweedie, 752 features) scored on ops_pipeline_snapshots/selected_features_data 2026_08_27 (C27) and 2026_09_25 (C28); exact duplicate rows dropped; data prep as in the NBA 3.0 training notebook (only DIGITAL_BANNER_EXPOSURE_IN_LAST_1_MONTH filled with 0).
* Overlap with ph-com-ai-us-prod-catalog-2553213839599380.kerendia_nba_3_1.input_hcp_universe (placeholder PROVIDER_ID 0 excluded): C27 217,618 HCPs, C28 218,498 HCPs.
* NBA 3.0 forecast totals are well below actual NBRx (see overlap_summary.csv); compare the two models on ranking (top-K, lift, gain), not on forecast totals.
* Files: 01_overlap_and_nba30_predictions -> overlap_predictions_c27_c28.csv, overlap_summary.csv; 02_topk_backtest_nba31_vs_nba30 -> backtest_topk_long_c27_c28.csv, backtest_topk_nba31_vs_nba30_c27_c28.csv; 03_lift_gain_40_nba31_vs_nba30 -> lift_gain_40_nba31_vs_nba30_c27_c28.csv, lift_gain_40_c{27,28}_{existing_writers,non_writers,all_hcps}.png.

## Predicted vs actual lift and gain (per model)
* Subfolders `nba_3_1/` and `nba_3_0/`: for C27 and C28 and for all HCPs, existing writers and non-writers, on the universe overlap only (217,618 / 218,498 HCPs), 40-group tables of predicted vs actual NBRx lift and cumulative gain (6 CSVs), plus predicted vs actual lift plots (6 PNGs) and gain plots (6 PNGs). Predicted lift is normalised by the model's own average predicted NBRx per HCP. See each subfolder's README.md.
