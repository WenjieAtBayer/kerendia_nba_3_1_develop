# NBA 3.1 - Summary of efforts: feature selection and modelling runs

Status as of 2026-12-03: both full runs are in progress. Results will be added when each run finishes.

## 1. Feature selection: one XGBoost model on 24 cohorts, SHAP on c25-c26

**Goal:** rank all 11,111 candidate features with one model trained on all HCPs over 24 months.
* Each feature's mean |SHAP| on the later months c25-c26 is compared with 500 random "shadow" features, which act as a noise bar.
* Each feature is put in a tier: Strong, Moderate, Weak or Noise.
* 200 doctor bootstraps check how stable each result is.

**Data:** 294,726 HCPs; 7,073,424 training rows (every row of writers and non-writers, nothing sampled); 589,452 rows in c25-c26.

**What was built**
* Notebook `03d_nba_3_1_single_model_shap_test_months` (LightGBM, CPU) and notebook `03e_nba_3_1_single_model_shap_test_months_xgboost` (XGBoost, CPU/GPU), in `10_Feature_Selection/Iteration_3_all_HCPs`.
* One task for each in the feature selection job (job 1021609739898059): `single_model_shap_24m` and `xgb_single_model_shap_24m`.

**Checks built in**
* The model is logged to MLflow and reloaded both ways, with identical predictions and SHAP values.
* SHAP values must add up to each row's prediction (additivity).
* The logged 12-month model must reproduce its saved test predictions.

**Issues fixed**
* The model save failed on the UC volume. The model is now saved locally and then copied.
* A full GPU run needs more memory than one GPU has (about 80-230 GB). The full run therefore uses configuration 2: r6id.32xlarge driver (1,024 GB), 1 x i4i.8xlarge worker, 18 LTS ML.

**Smoke test (passed):** run 764582627594673 on serverless CPU, with 2,000 HCPs, 200 features and 50 shadows. All reload differences were 0 and no shadow feature reached Strong.

**Full run:** run 482871909802552, running on job cluster `big_cpu_64c_512gb`. Estimated about 3-4 h and about 130-170 DBU.

Plan: `10_Feature_Selection/Iteration_3_all_HCPs/Strategy and Execution/06_Plan_XGBoost_Single_Model_SHAP_24_Cohorts_c25_c26.md`.

## 2. Modelling iteration 2: one XGBoost Tweedie model for all HCPs, tuned with Optuna on GPU

**Goal:** a production-style model on the top 1,000 features by mean |SHAP| from the 12-month feature selection (5-model run `_full_rows_c2`), trained on all HCPs and every row (`NON_NBRX_SHARE = 1`).

**Design**
* **Tuning:** Optuna tunes 9 hyperparameters over 60 trials, 4 at a time (one per GPU).
* **Each trial:** trains on c1-c22 and is scored by Poisson deviance on c23-c24.
* **Final model:** the best settings are refit on c1-c24 and validated once on c25-c26. The validation months are not used for any choice.
* **Metrics:** Poisson and Tweedie deviance, MAE, RMSE, R2, calibration, Spearman, Gini, NBRx and new-writer capture in the top 5/10/20%. They are reported overall and by existing writers / non-writers, with 10- and 20-group gains tables.

**What was built**
* Folder `11_HCP_Level_Model/Iteration_2_all_hcps_24m`:
  * notebook `01_nba_3_1_all_hcps_model_data`: the top-1,000 feature CSV and the model table;
  * notebook `02_nba_3_1_all_hcps_xgb_optuna`: tuning, the final model, SHAP, MLflow logging and outputs.
* GPU job (job 663256284644687): g6e.12xlarge driver (4 x L40S), 1 x i4i.4xlarge worker, 18 LTS ML.
* Documents in `Strategy and Execution`: `01_modelling_plan_iteration_2.md` and `02_full_run_data_compute_report.md` (data splits, hyperparameters, cluster, latency, cost).

**Issues fixed**
* There was no g6e.12xlarge capacity in us-east-1a, so the cluster moved to us-east-1b.
* XGBoost requires each tuning matrix (c23-c24) to be linked to its own training matrix; this is now built per GPU.
* MLflow automatic logging is turned off; trials and the final model are logged explicitly.

**Smoke test (passed):** run 887498986887016, with 2,000 HCPs and 4 trials.
* The trials ran on all 4 GPUs.
* Reload differences were 0.
* The validation metrics matched when recomputed from the saved predictions.

**Full run:** run 1061922827925639.
* The model-data task finished in 17 minutes.
* Optuna tuning is running.
* Estimated about 2-3.5 h in total and about 31-89 DBU.

## 3. Data used by both runs

| Set | Cohorts | HCPs | Records |
| --- | --- | --- | --- |
| Tuning fit (modelling) | c1-c22 | 294,726 | 6,483,972 |
| Tuning score (modelling) | c23-c24 | 294,726 | 589,452 |
| Training (both runs) | c1-c24 | 294,726 | 7,073,424 |
| Validation / SHAP months (both runs) | c25-c26 | 294,726 | 589,452 |

## 4. Next steps

* Check both runs to completion, and verify the outputs against their built-in checks.
* Feature selection: report tier counts by category, top features, and the overlap with the 251 features selected by the 12-month run.
* Modelling: report the best hyperparameters, train vs validation metrics (overall and by writer group), gains tables, top SHAP drivers, and the actual run time and cost.
* Decide whether to extend the hyperparameter search (`max_delta_step`, `gamma`, `colsample_bynode`, `sampling_method`; about 80 trials), using this run as the baseline.
