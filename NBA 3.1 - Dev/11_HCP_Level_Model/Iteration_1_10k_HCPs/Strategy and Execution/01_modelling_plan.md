# NBA 3.1 HCP Model - Iteration 1 (10K HCPs): Plan

**Goal:** build and test the first NBA 3.1 model that ranks HCPs by their expected Kerendia NBRx next month, on a 10K-HCP sample, before scaling to all HCPs.

**Folder:** `NBA 3.1 - Dev/11_HCP_Level_Model/Iteration_1_10k_HCPs/`
**Volume output:** `hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/modelling/<MODEL_SAMPLE>/`
**MLflow experiment:** `/Users/patricio.guledjian.ext@bayer.com/kerendia_nba_3_1_hcp_model`

---

## 1. Steps and status

| # | Step | Notebook / file | Status |
|---|---|---|---|
| 1 | Model sample: 10K HCPs x 28 months, top SHAP features | `01_nba_3_1_model_sample_10k` | Done 2026-11-30 |
| 2 | This plan | `Strategy and Execution/01_modelling_plan.md` | Done 2026-11-30 |
| 3 | Train and validate: LightGBM Tweedie, one model vs two models, MLflow | `02_nba_3_1_lgbm_tweedie` | Done 2026-11-30 (`lgbm_tweedie_v1`) |
| 4 | Read results: capture / lift at top 5-10-20%, SHAP drivers, one vs two models | this file, section 6 | After 3 |
| 5 | CPU vs GPU benchmark (same data and settings) | `03_nba_3_1_cpu_vs_gpu_benchmark` | Done 2026-11-30 (CPU + Serverless GPU A10G) |
| 6 | Tuning with Optuna (NBA 3.0 search ranges) | to do | After 4 |
| 7 | Scale up to all HCPs (feature list from the 12 / 24-month feature-selection runs if they change it) | to do | After the feature-selection runs |
| 8 | Backtest on c27-c28 | `04_nba_3_1_backtesting` (to do) | After 7, end of week |
| 9 | Team review: final feature list (~1,500), one vs two models | - | End |

---

## 2. Data (step 1)

* **Source:** full combined table `combined_2026_11_26_full` (17,384 features, incl. Veeva, FTP, Copay) + target variable (`KERENDIA_NBRX`, `IS_EXISTING_WRITER`).
* **HCPs:** 10,000 random HCPs (`xxhash64(PROVIDER_ID, "nba31_model_sample")`), same share of ever-writers (Kerendia writer or NBRx in c1-c26) as the 294,726-HCP universe: 1,605 ever-writers / 8,395 never-writers. `WEIGHT` = HCPs in the universe per HCP picked (~29.47).
* **Months:** all 28 per HCP, 280,000 rows. `SPLIT`: `train` c1-c24, `validation` c25-c26, `backtest` c27-c28.
* **Features:** 2,631 = for each segment (writers, non-writers, all HCPs) the top 1,500 by SHAP from the 5-month feature-selection run (average of the Poisson and Tweedie ranks) + every feature a selection model selected.

| Segment | Features | SHAP covered |
|---|---|---|
| Writers | 1,500 | 82.2% |
| Non-writers | 1,501 | 85.1% |
| All HCPs | 1,511 | 88.1% |

* **Checks passed:** one row per HCP-month, no empty values, 40 random features identical to the full table.
* **Caution:** by chance the sample's weighted NBRx is above the universe (+3.4% train, +9.6% validation, +15.8% backtest; writer share close: 7.60% vs 7.64% in train). Fine for training and for capture metrics inside the sample; **sample totals are not universe totals**, and the final backtest must run on all HCPs.

---

## 3. Model (step 3)

* **Algorithm:** LightGBM, Tweedie loss, target = Kerendia NBRx in the prediction month.
* **Settings:** the NBA 3.0 final Optuna result (`03_03_Lightgbm_Model_with_tuning_tweedie_v2_simulation_run`): learning rate 0.0437, 108 leaves, depth 8, min 299 rows per leaf, 66% of features per tree, L1 1.52, L2 3.61, Tweedie power 1.416. NBA 3.0 set `subsample` 0.62 without `subsample_freq`, so row bagging was **off**; kept off here to match what 3.0 really ran.
* **Number of trees:** early stopping (50 rounds) on c23-c24, trained on c1-c22; then the final model is refit on all of c1-c24 with 1.1 x the best number of trees. The validation months are never used to choose anything.
* **Approaches compared:**
  * **One model:** one model on all HCPs (the 1,511 "all" features).
  * **Two models:** a writers model (1,500 writer features, existing-writer rows) and a non-writers model (1,501 non-writer features, non-writer rows); each HCP-month is scored by the model of its group, then all are ranked together.
* **No tuning in iteration 1** (step 6).

---

## 4. Rules

* **c27-c28 are never loaded** in the training notebook (filtered out at read, checked by assertions). They are only used in step 8.
* Validation c25-c26 is only used for the final scores, never for early stopping or settings.
* Every result goes to a folder and MLflow run named after the model sample, so a rebuild with another feature list never overwrites an older one.

---

## 5. Metrics

Ranking is done **inside each month** (c25 and c26 separately), over all HCPs, then summed over the two months.

* **New-writer capture at top X%:** share of non-writers who write Kerendia (NBRx > 0) that are in the top X% of the ranking. Main metric for growth.
* **Two lists:** the **mixed list** ranks all HCPs together; the **non-writers list** ranks only non-writers (the new-writer target list). New-writer capture is reported for both (`validation_capture.csv`, `validation_capture_non_writers_list.csv`; MLflow metrics `..._nwlist_...`).
* **Writer NBRx capture at top X%:** share of the NBRx of existing writers that is in the top X%.
* **NBRx capture at top X%:** share of all NBRx in the top X%.
* **Lift** = capture / X (random ranking = 1).
* X = 5%, 10%, 20%.
* **Error:** RMSE, MAE, Poisson deviance, predicted / actual NBRx total.
* **Gains tables** like NBA 3.0: 10 and 20 groups, gain, cumulative lift, actual vs predicted lift.
* **SHAP:** mean |SHAP| per feature on up to 5,000 validation rows per model, share of total (SHAP %).
* **Time:** seconds for early stopping and refit, cores used = CPU baseline for step 5.

---

## 6. Results

### `lgbm_tweedie_v1` (2026-11-30, 10K-HCP sample, validation c25-c26)

Saved to `<MODEL_SAMPLE>/lgbm_tweedie_v1/` and MLflow run `lgbm_tweedie_v1 | 10k_hcps_top1500_from_all_hcps_5_train_months` (nested runs ALL, WRITERS, NON_WRITERS with the models).

**Training (4 cores, CPU baseline):**

| Model | Rows | Features | Trees (early stop -> refit) | Minutes |
|---|---|---|---|---|
| All HCPs | 240,000 | 1,511 | 54 -> 60 | 7.8 |
| Writers | 18,249 | 1,500 | 62 -> 69 | 1.4 |
| Non-writers | 221,751 | 1,501 | 26 -> 29 | 5.0 |

**Validation (20,000 rows; only 131 new-writer rows and 732 NBRx, so numbers are noisy):**

| Approach | Top | New-writer capture | Writer NBRx capture | NBRx capture |
|---|---|---|---|---|
| One model | 5% | 6.1% | 91.3% | 74.5% |
| One model | 10% | 25.2% | 98.8% | 84.3% |
| One model | 20% | 58.8% | 100% | 92.1% |
| Two models | 5% | 0% | 93.2% | 74.7% |
| Two models | 10% | 15.3% | 100% | 83.2% |
| Two models | 20% | 56.5% | 100% | 91.4% |

* **Error (all rows):** RMSE 0.265 (one) / 0.243 (two); predicted / actual NBRx 0.59 (one) / 0.73 (two): both models **under-predict** the total.
* **SHAP by category (one model):** Claims 55.6%, Rx market 15.4%, Patient events 11.2%, Promo personal 8.4%, Static HCP 6.0%, Promo non-personal 1.9%, Veeva 1.4%. Top features: Kerendia NBRx last 12 months, running total of Kerendia patient starts, days since last field interaction, Kerendia share of Rx claims (last 6 / 3 months).
* **Checks passed:** capture recomputed with pandas ranks, gains table vs direct sum, SHAP adds up to the prediction, no c27-c28 row used. Random ranking at top 20%: new-writer capture 0.153 (expected ~0.20) - shows how noisy 131 new writers are.

**Reading (first impression, not a decision):**
* The top of the ranking is driven by existing writers (9.3% of validation rows): at the top 5% the one model already has 91% of writer NBRx but only 8 of 131 new writers; new writers mostly enter between the top 10% and 20%. For a new-writer target list, ranking non-writers separately may be more useful than one mixed ranking.
* One model vs two: one model looks slightly better for new writers at 10%, but with 131 new writers the difference (33 vs 20) is within noise. Needs all HCPs to decide.
* Few trees (26-62) and under-prediction are expected at 10K HCPs; tuning and more data come in steps 6-7.

### CPU vs GPU benchmark (step 5)

Same data as the one model (240,000 rows x 1,511 features), fixed 100 trees, NBA 3.0 settings. Results: `<MODEL_SAMPLE>/benchmark_cpu_vs_gpu/results_<compute>.csv`.

| Compute | Library | Data prep (s) | Train 100 trees (s) | Speed vs LightGBM CPU | Ranking vs LightGBM CPU (corr / top-10% overlap) |
|---|---|---|---|---|---|
| Serverless CPU, 4 cores | LightGBM | 42 | 135 | 1.0x | - |
| Serverless CPU, 4 cores | XGBoost | 50 | 375 | 0.36x | 0.99 / 92% |
| Serverless GPU machine, 16 CPU cores | LightGBM (CPU) | 14 | 40 | 3.4x | same model |
| Serverless GPU machine, 16 CPU cores | XGBoost (CPU) | 8 | 69 | 2.0x | 0.99 / 92% |
| Serverless GPU, NVIDIA A10G (23 GB) | XGBoost (CUDA) | 7 | 5 | 26x | 0.99 / 92% |
| Serverless GPU, NVIDIA A10G | LightGBM (GPU) | - | not available | - | - |

* Both serverless-CPU runs find the same share of new writers in the top 10% (23.7%).
* **LightGBM cannot use the GPU** with the standard install: `gpu` needs OpenCL ("No OpenCL device found") and `cuda` needs LightGBM compiled with CUDA ("CUDA Tree Learner was not enabled in this build").
* **The Serverless GPU machine also has 16 CPU cores** (serverless CPU: 4), so LightGBM alone runs 3.4x faster there without using the GPU.
* **XGBoost on the GPU is the fastest** (5 s for 100 trees) and ranks almost the same as LightGBM (92% same top 10%). New-writer capture at the top 10%: 22.1% (29 of 131) vs 23.7% (31 of 131) for LightGBM; XGBoost settings are only the closest match to the LightGBM ones (no per-leaf row minimum), so it is a different model, not a GPU copy of the same one.
* **GPU memory at all-HCP size (checked 2026-11-30, XGBoost CUDA, 1,511 features, 20 trees):** the saved rows fed repeatedly to reach the all-HCP training size (294,726 x 24 = 7.07M rows; tested 7.2M). File: `benchmark_cpu_vs_gpu/gpu_memory_check_gpu_nvidia_a10g.csv`.

| Rows | GPU memory peak (of 22.5 GB) | Machine memory peak (of 67 GB) | Data prep (s) | Train 100 trees (s) |
|---|---|---|---|---|
| 960,000 | 3.0 GB | 7.8 GB | 30 | 9 |
| 2,880,000 | 5.5 GB | 13.5 GB | 89 | 18 |
| 7,200,000 | 20.8 GB | 27.9 GB | 224 | 38 |

  All HCPs **fit on one A10G, but with little room** (92% of GPU memory). More features, a validation set on the GPU or a larger model could go over; options then: H100 (80 GB), fewer non-writer rows, or fewer features.

### Non-writers ranked on their own list (2026-11-30)

Same validation predictions, but only non-writer rows (18,149; 131 new writers), ranked inside each month:

| Top | One model, mixed list (all HCPs) | One model, non-writers list | Non-writers model, non-writers list |
|---|---|---|---|
| 5% | 8 (6%) | 46 (35%) | 42 (32%) |
| 10% | 33 (25%) | 73 (56%) | 65 (50%) |
| 20% | 77 (59%) | 91 (69%) | 92 (70%) |

Random order finds 9 of 131 in the top 10%. A separate non-writers list more than doubles new writers found at the top 10%; the one model ranks non-writers at least as well as the non-writers model.

---

## 7. Open decisions

* One model vs two models (results in section 6).
* Main metric and cut-off for the business (top 10%? lift reference?).
* Final feature list size (~1,500?) and business review.
* Feature list from the 12 / 24-month feature-selection runs if it differs from the 5-month list.
* Inpefa as its own product group.
