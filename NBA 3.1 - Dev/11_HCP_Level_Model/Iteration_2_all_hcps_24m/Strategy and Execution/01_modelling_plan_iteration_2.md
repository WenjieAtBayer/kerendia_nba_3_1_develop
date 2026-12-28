# NBA 3.1 HCP model - Iteration 2: all HCPs, XGBoost Tweedie, Optuna

## Goal
One model for **all HCPs** (writers and non-writers), trained on **every row**: no HCP sampling, no row removal (`NON_NBRX_SHARE = 1` for both groups). Tuned with Optuna on GPU, best model refit, logged to MLflow, results stored in the volume.

## Features
* Top **1,000 features by mean |SHAP|** from the 12-month 5-model feature-selection run (`_sample_all_hcps_12_train_months/model_based_full_rows_c2/all/feature_importance_tweedie.csv`, 11,114 candidates, all-HCPs model, Tweedie 1.3).
* Ranked by `MEAN_ABS_SHAP` (the file's `RANK` puts the 251 selected features first). All 1,000 exist in the full combined table.
* Saved as `top1000_features_shap.csv` with category, sub-category, SHAP, folds beating shadows, selected and NBA 3.0 protected flags.

## Rows
* Full combined table `{DEV}combined_2026_11_26_full/hcp_combined/kerendia_nba_3_1_hcp_selected_features_data`: 294,726 HCPs x 28 months = 8,252,328 rows.
* Train **c1-c24** (7,073,424 rows), validation **c25-c26** (589,452 rows). Backtest c27-c28 never loaded.
* Target `KERENDIA_NBRX` and `IS_EXISTING_WRITER` from the target table. Weight 1 for every row (all rows kept). `IS_EXISTING_WRITER` only splits the reporting.

## Tuning protocol
* XGBoost `reg:tweedie`, `hist`, GPU. 60 Optuna TPE trials (seed 42), median pruner (8 start-up trials, 100 warm-up rounds).
* Each trial: fit on **c1-c22**, early stopping (100 rounds, max 3,000) and trial score on **c23-c24**. Score = Poisson deviance (comparable across Tweedie powers). c25-c26 are not used for any choice.
* Search space: eta 0.01-0.1 (log), max_depth 4-10, max_leaves 31-255 (lossguide), min_child_weight 1-200 (log), subsample 0.5-1, colsample_bytree 0.3-1, reg_alpha and reg_lambda 1e-3-10 (log), tweedie_variance_power 1.1-1.9, max_bin 256.
* One trial per GPU at a time (4 x L40S on g6e.12xlarge).

## Final model
* Refit on **c1-c24** with the best parameters and 1.1 x the best number of trees; score **c25-c26** once.

## Metrics (train and validation)
| Metric | Why |
| --- | --- |
| Poisson deviance | Tuning score; proper score for counts, comparable across Tweedie powers |
| Tweedie deviance (trial power) | The training loss |
| MAE, RMSE | Error size in NBRx |
| R2 | Share of variance explained |
| Calibration (sum predicted / sum actual) | Over/under prediction overall |
| Spearman | Rank agreement |
| Gini (normalised) | Ranking quality for NBRx |
| NBRx capture top 5/10/20% (per cohort) | Business use: targeting lists |
| New-writer capture top 5/10/20% (final model) | Non-writers who start writing |

In trials: "train" = c1-c22, "tune" = c23-c24. Final model: "train" = c1-c24, "validation" = c25-c26, also split by existing writers / non-writers, plus 10- and 20-group gains tables.

## Compute
Job cluster, policy `sats-databricks-prod-cluster-policy-usdsaaprd-us`: driver g6e.12xlarge (4 x L40S, 384 GB), 1 fixed i4i.4xlarge worker, 18 LTS ML (GPU), spot workers with on-demand driver.

## Notebooks
* `01_nba_3_1_all_hcps_model_data`: feature CSV + model table.
* `02_nba_3_1_all_hcps_xgb_optuna`: tuning, final model, metrics, SHAP, MLflow, outputs.

Outputs: `{DEV}combined_2026_11_26_full/modelling/all_hcps_top1000_from_all_hcps_12_train_months/` (smoke test: `..._smoke`).
