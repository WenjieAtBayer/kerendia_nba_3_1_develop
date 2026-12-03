# Full XGBoost single-model SHAP run (03e) on the big CPU cluster: 24 cohorts, SHAP on c25-c26

Run the full feature-selection notebook `03e_nba_3_1_single_model_shap_test_months_xgboost` (notebook 2337357616057633) as task `xgb_single_model_shap_24m` in the feature selection job `Kerendia NBA 3.1 - Model-based feature selection on Serverless GPU` (job 1021609739898059), on configuration 2 (the big CPU cluster) instead of serverless. 03e:
1. Trains one XGBoost Tweedie model (power 1.3) on all 294,726 HCPs over the 24 training cohorts (7.07M rows, every row, `NON_NBRX_SHARE = 1`), using 11,111 statistical candidates plus 500 noise "shadow" features.
2. Logs the model to MLflow and reloads it to check it.
3. Computes SHAP on every c25-c26 row.
4. Puts each feature in a tier (Strong, Moderate, Weak or Noise) against the shadow noise bar, with 200 doctor bootstraps.

The serverless smoke test passed (run 764582627594673): reload differences were 0 and no shadow feature reached Strong.

The modelling iteration 2 job (job 663256284644687, run 1061922827925639) runs on its own cluster and is not affected.

**Full run triggered: run 482871909802552** (2026-12-03).

## Compute
* **Cluster:** configuration 2 is already in the job as job cluster `big_cpu_64c_512gb`:
  * Driver: r6id.32xlarge (128 vCPU, 1,024 GB).
  * Workers: i4i.8xlarge, on spot with an on-demand driver.
  * Runtime: 18 LTS ML.
  * It has 1 fixed worker, not the 2-6 autoscaling in the configuration 2 screenshot (see open decision).
* **Change:** the task is moved from serverless to this job cluster. The notebook, its parameters and the other tasks stay the same.
* **Run parameters:**
  * `SAMPLE_NAME = all_hcps_24_train_months`
  * `OUT_TAG = _xgb_single_24m` (full run, not smoke)
  * `DEVICE = cpu`
  * `NON_NBRX_SHARE = 1.0`
  * Task defaults: `TWEEDIE_POWER = 1.3`, `THREADS = physical` (64 XGBoost threads), `LOAD_CHUNK = 2000`, `N_BOOT = 200`, `SHAP_CHUNK = 20000`
* **Memory (estimate):** the compact training table peaked at 238 GB for 12 months, so about 450-500 GB for 24 months, plus about 80 GB for XGBoost's binned matrix. That fits within 1,024 GB.
* **Time (estimate, not measured):**
  * loading about 2 h (twice the 12-month run's 59 min);
  * XGBoost training on 64 CPU threads about 30-60 min (early-stopping fit plus refit);
  * SHAP on 589K rows about 15-45 min;
  * about 3-4 h in total.
* **Cost (estimate):** about 42.75 DBU/h with 1 worker (31.5 driver + 11.25 worker, from the configuration 2 quote), so about 130-170 DBU. With 2-6 autoscaling workers it would be 54-99 DBU/h, about 160-400 DBU.

## Outputs
Saved in `.../feature_selection/_sample_all_hcps_24_train_months/model_based_xgb_single_24m/all/`:
* `shap_importance_test.parquet` / `.csv`
* `shadow_bar.csv`, `tier_counts.csv`, `test_metrics.csv`
* `test_predictions.parquet`
* `memory.csv`, `run_summary.json`
* `model.ubj`

The model and the CSVs are also logged to MLflow.

## Open decisions
- **Worker count**: keep the job cluster's 1 fixed i4i.8xlarge worker instead of 2-6 autoscaling workers. Training and SHAP run on the driver, so extra workers would mostly sit idle and add 11-56 DBU/h.

## To-dos
- **Move task xgb_single_model_shap_24m to job cluster big_cpu_64c_512gb**: Update only that task in job 1021609739898059 (job_cluster_key big_cpu_64c_512gb, same notebook and base parameters); confirm with jobs/get that the task now uses the r6id.32xlarge cluster. *(Done)*
- **Trigger the full 03e run**: run-now with only=[xgb_single_model_shap_24m], SAMPLE_NAME=all_hcps_24_train_months, OUT_TAG=_xgb_single_24m, DEVICE=cpu, NON_NBRX_SHARE=1.0; no other active run on the job (checked: none); record the run ID. *(Done: run 482871909802552)*
- **Monitor the run to completion and fix failures**: Check cluster start, loading progress and memory; on failure read the error, fix the notebook and re-run only this task.
- **Verify the full run outputs**: run_summary.json: 11,111 candidates + 500 shadows, 7,073,424 train rows, test rows 589,452 (c25, c26), load checks 0, no shadow Strong; recompute the noise bar and tier counts from shap_importance_test.parquet; reload model.ubj and match saved predictions.
- **Report results**: Tier counts by category, top features, overlap with the 12-month 251 selected features, test metrics, run time, peak memory and estimated DBU cost.
