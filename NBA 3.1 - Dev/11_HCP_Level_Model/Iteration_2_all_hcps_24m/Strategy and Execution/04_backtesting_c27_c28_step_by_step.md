# NBA 3.1 - From feature selection to the c27-c28 backtest, step by step

Status: done on 2026-12-03 for the iteration 2 model.

This file explains the whole chain in order:
1. Feature selection picks and ranks the features.
2. The model data keeps the top 1,000 features.
3. The iteration 2 model is tuned and trained.
4. The model is checked once on c25-c26.
5. The backtest notebook forecasts c27-c28 and measures how much real prescribing the top lists capture.

All numbers below are read from the saved output files.

---

## 1. The months and what each one is used for

One record = one HCP in one month (cohort). There are 294,726 HCPs in every month.

| Months | Records | Used for |
| --- | --- | --- |
| c1-c22 | 6,483,972 | Tuning: train each try |
| c23-c24 | 589,452 | Tuning: score each try |
| c1-c24 | 7,073,424 | Final model training |
| c25-c26 | 589,452 | One check of the final model |
| c27-c28 | 589,452 | Backtest (this file) |

* c27-c28 were never loaded by feature selection, tuning or training. They are a clean test.
* Each month has a one-month gap between the doctor's history and the prediction month:

| Cohort | History ends | Gap month | Prediction month |
| --- | --- | --- | --- |
| c27 | July 2026 | August 2026 | September 2026 |
| c28 | August 2026 | September 2026 | October 2026 |

---

## 2. Step 1: feature selection (12 months)

* Notebook: `10_Feature_Selection/Iteration_3_all_HCPs/03c_nba_3_1_model_based_selection_v3_fast`
* Job run: 1083058467721880 (job 1021609739898059)
* Output: `.../feature_selection/_sample_all_hcps_12_train_months/model_based_full_rows_c2/all/feature_importance_tweedie.csv`

What it did:
1. Took every HCP with 12 training months each.
2. Added 500 noise features (shuffled copies of real ones).
3. Trained 5 LightGBM models, each on 4 of 5 groups of doctors, and measured each feature's importance on the fifth group.
4. Marked a feature as **selected** if it beat the strongest noise feature in at least 3 of the 5 models.
5. Ranked all candidates by their average importance.

| Item | Value |
| --- | --- |
| Training records | 3,536,712 |
| Candidate features | 11,114 |
| Noise features | 500 |
| Model setting value (Tweedie power) | 1.3 |
| Features selected (beat noise in 3 of 5) | 251 |
| Run time (minutes) | 73 |
| Peak memory (GB) | 238 |

---

## 3. Step 2: model data, top 1,000 features

* Notebook: `11_HCP_Level_Model/Iteration_2_all_hcps_24m/01_nba_3_1_all_hcps_model_data`
* Outputs in `.../modelling/all_hcps_top1000_from_all_hcps_12_train_months/`:
  * `top1000_features_shap.csv` (the feature list)
  * `kerendia_nba_3_1_hcp_model_data` (the model table)

What it did:
1. Sorted the 11,114 features by average importance from step 1.
2. Kept the top 1,000. All 251 selected features are inside them.
3. Built the model table: every HCP, every month c1-c26, the 1,000 features, the target and the writer flag. Nothing sampled or removed; no empty values.

| Item | Value |
| --- | --- |
| Features kept | 1,000 |
| Selected features included | 251 of 251 |
| Share of total importance in the top 1,000 | 81.8% |
| Records in the model table (c1-c26) | 7,662,876 |

The top 1,000 by category:

| Category | Features | Of which selected | Share of importance |
| --- | --- | --- | --- |
| Claims | 522 | 102 | 38.5% |
| Rx market | 218 | 62 | 15.1% |
| Patient events | 133 | 22 | 5.6% |
| Static HCP | 57 | 33 | 9.9% |
| Promotional - personal | 34 | 20 | 8.2% |
| Promotional - non-personal | 29 | 8 | 2.9% |
| Veeva Link | 4 | 3 | 1.4% |
| Derived in combine | 3 | 1 | 0.2% |

The 10 most important features:

| Rank | Feature | Category |
| --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal |
| 2 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims |
| 3 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market |
| 4 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH | Claims |
| 5 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims |
| 6 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims |
| 7 | FLD_INT_TOTAL_3M | Promotional - personal |
| 8 | TERR_SDOH_HISPANIC | Static HCP |
| 9 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH | Claims |
| 10 | TERR_SDOH_WHITE | Static HCP |

---

## 4. Step 3: the iteration 2 model (tuning and training)

* Notebook: `11_HCP_Level_Model/Iteration_2_all_hcps_24m/02_nba_3_1_all_hcps_xgb_optuna`
* Job: 663256284644687, run 1061922827925639 (GPU machine)
* Outputs in `.../xgb_tweedie_optuna_v1/`: `model.ubj`, `feature_name_map.csv`, `best_params.json`, `optuna_trials.csv`, `metrics_train_validation.csv`, `validation_predictions.parquet`
* MLflow model: `models:/m-57d1f26bf9ac4648af38c3f0e2c18f31`

What it did:
1. **Tuning:** tried 60 combinations of settings (Optuna). Each try trained on c1-c22 and was scored on c23-c24. Weak tries were stopped early.
2. **Pick the best try:** the one with the lowest error on c23-c24.
3. **Final model:** the best settings trained on c1-c24, with 10% more trees than the best try needed.
4. **One check on c25-c26:** nothing was chosen with these months.

| Item | Value |
| --- | --- |
| Tries | 60 |
| Tries finished | 35 |
| Tries stopped early | 25 |
| Best try | 52 |
| Best try error on c23-c24 (Poisson deviance) | 0.1121 |
| Trees in the best try | 1,576 |
| Trees in the final model | 1,734 |
| Tuning time (minutes) | 34.5 |
| Final training time (minutes) | 5.9 |

Best settings found:

| Setting | Value |
| --- | --- |
| Learning rate (eta) | 0.0182 |
| Maximum depth | 10 |
| Maximum leaves | 160 |
| Minimum child weight | 185.9 |
| Rows per tree (subsample) | 0.675 |
| Features per tree (colsample_bytree) | 0.774 |
| L1 penalty (reg_alpha) | 0.0338 |
| L2 penalty (reg_lambda) | 0.1204 |
| Tweedie power | 1.115 |

---

## 5. Step 4: how good the model was on c25-c26

| Group | Records | Actual NBRx | Forecast NBRx | NBRx captured, top 10% | NBRx captured, top 20% | New writers captured, top 10% | New writers captured, top 20% |
| --- | --- | --- | --- | --- | --- | --- | --- |
| All HCPs | 589,452 | 19,684 | 19,387 | 84.5% | 92.1% | 34.2% | 62.7% |
| Existing writers | 56,817 | 15,375 | 15,684 | 50.3% | 67.1% | - | - |
| Non-writers | 532,635 | 4,309 | 3,703 | 60.0% | 75.7% | 57.4% | 73.9% |

**Key takeaway**
* "Captured, top 10%" = share of the actual total that sits in the 10% of HCPs with the highest forecast. A random 10% would capture about 10%.
* The model ranks well: its top 10% of HCPs wrote 84.5% of all NBRx, and its top 10% of non-writers holds 57.4% of the new writers.
* Its totals are close: within 2% overall and for existing writers, 14% low for non-writers.

---

## 6. Step 5: the backtest notebook, cell by cell

Notebook: `11_HCP_Level_Model/Iteration_2_all_hcps_24m/03_nba_3_1_forecasting_and_backtesting`

### 6.1 Settings (cells 0-1)
* Which model, which feature list, which months (c27, c28), which list sizes.
* Change these to run the same backtest for another model (XGBoost or LightGBM).

### 6.2 Load the model and its features (cell 2)
* Loads `model.ubj` (1,734 trees) and `feature_name_map.csv` (1,000 features).
* Checks that the list is in exactly the training order; stops if not.
* A newly selected feature list is never put into this model.

### 6.3 Build the input for a month (cell 3)
* Reads the 1,000 features from the full combined table (the only table with c27-c28).
* Adds the actual NBRx and the writer flag from the target table.
* Starts from the feature table, so no HCP drops out. Stops if a target or a feature value is empty.

### 6.4 Safety check on c25-c26 (cell 4)
* Rebuilds c25-c26 the same way, forecasts them and compares with the predictions saved by the model notebook.
* The only differences are rounding: the saved predictions were made on GPU, these on CPU.

| Check | Result |
| --- | --- |
| Records rebuilt | 589,452 |
| Records matched with the saved predictions | 589,452 |
| Targets that differ | 0 |
| Writer flags that differ | 0 |
| Largest forecast difference | 0.00019 |
| Largest relative difference | 0.005% |
| Rank correlation with the saved forecasts | 1.0000 |

### 6.5 Forecast c27 and c28 (cell 5)
* Each month forecast separately with the same model.

### 6.6 Historical NBRx and writer type (cell 5)
* **Historical NBRx (last 12 months):** `TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH`, from the V7 NBRx features. Kerendia only, the 12 months before the cohort, missing = 0.
* **Writer type:** `IS_EXISTING_WRITER` from the target table. Existing writer = at least one Kerendia NBRx in the 12 history months. The gap and prediction months are not used.
* The two agree for every HCP in c27 and for all but 2 HCPs in c28. The official flag is kept.

### 6.7 Actual NBRx, new writers and the difference (cells 3 and 5)
* **Actual NBRx:** Kerendia NBRx in the cohort's prediction month, from the target table.
* **New writer:** non-writer with actual NBRx > 0.
* **Difference:** forecast minus actual (positive = forecast too high).

Example rows (c27, existing writers ranked 1-3):

| HCP | Historical NBRx | Actual NBRx | Forecast | Difference | Rank |
| --- | --- | --- | --- | --- | --- |
| 11735757 | 258 | 24 | 17.1 | -6.9 | 1 |
| 7210199 | 150 | 5 | 14.0 | 9.0 | 2 |
| 10470404 | 163 | 1 | 13.8 | 12.8 | 3 |

Forecast vs actual by group:

| Cohort | Group | HCPs | HCPs with NBRx | New writers | Actual NBRx | Forecast NBRx | Difference | Forecast / actual |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c27 | Existing writers | 29,471 | 5,031 | 0 | 8,162 | 8,293 | +131 | 1.02 |
| c27 | Non-writers | 265,255 | 2,058 | 2,058 | 2,333 | 1,955 | -378 | 0.84 |
| c28 | Existing writers | 30,354 | 5,463 | 0 | 9,069 | 8,819 | -250 | 0.97 |
| c28 | Non-writers | 264,372 | 1,892 | 1,892 | 2,189 | 2,012 | -177 | 0.92 |

### 6.8 The four metrics (cell 6)

**The idea in one line:** give the field team a list of the K HCPs with the highest forecast, then look at what those HCPs really did.

**The same 3 steps for every metric**
1. Take one group in one month: existing writers, or non-writers.
2. Sort the group by the model's forecast, highest first.
3. Keep the top K and count what they really did (actual NBRx).

**A small example** (5 existing writers, already sorted by forecast, K = 2)

| Rank | Forecast | Actual NBRx |
| --- | --- | --- |
| 1 | 3.0 | 4 |
| 2 | 2.0 | 0 |
| 3 | 1.0 | 2 |
| 4 | 0.5 | 1 |
| 5 | 0.2 | 0 |

* The top 2 are ranks 1 and 2.
* **A (NBRx):** they wrote 4 + 0 = 4 of the group's 7 NBRx = 57%.
* **B (HCPs who wrote):** 1 of the 2 wrote at least one NBRx. The group has 3 such HCPs, so we found 1 of 3 = 33%.
* C and D are the same two counts, done on non-writers instead.

**The four metrics**

| Metric | Group | What we count in the top K |
| --- | --- | --- |
| A | Existing writers | Their actual NBRx |
| B | Existing writers | How many wrote at least one NBRx |
| C | Non-writers | Their actual NBRx |
| D | Non-writers | How many became new writers |

* **Share** = what the top K found, divided by the whole group's total. A random list of the same size would find about K / group size.
* List sizes K: 1,000, 2,500, 5,000, 10,000 and 20,000.

**Results.** Each cell = what the top K found (share of the group total).

**A. Existing writers: NBRx in the top K.** Group total: c27 8,162; c28 9,069.

| K | c27 | c28 |
| --- | --- | --- |
| 1,000 | 2,250 (28%) | 2,510 (28%) |
| 2,500 | 3,716 (46%) | 4,128 (46%) |
| 5,000 | 5,115 (63%) | 5,713 (63%) |
| 10,000 | 6,721 (82%) | 7,453 (82%) |
| 20,000 | 7,935 (97%) | 8,763 (97%) |

* Read: the 5,000 existing writers with the highest forecast in c27 wrote 5,115 of the 8,162 NBRx (63%).

**B. Existing writers: HCPs in the top K who wrote at least one NBRx.** Group total: c27 5,031; c28 5,463.

| K | c27 | c28 |
| --- | --- | --- |
| 1,000 | 798 (16%) | 814 (15%) |
| 2,500 | 1,648 (33%) | 1,687 (31%) |
| 5,000 | 2,584 (51%) | 2,746 (50%) |
| 10,000 | 3,792 (75%) | 4,060 (74%) |
| 20,000 | 4,819 (96%) | 5,182 (95%) |

* Read: of the top 1,000 in c27, 798 wrote at least one NBRx, so 8 in 10 HCPs on the list were active.

**C. Non-writers: NBRx in the top K.** Group total: c27 2,333; c28 2,189.

| K | c27 | c28 |
| --- | --- | --- |
| 1,000 | 185 (8%) | 199 (9%) |
| 2,500 | 371 (16%) | 398 (18%) |
| 5,000 | 591 (25%) | 579 (26%) |
| 10,000 | 861 (37%) | 842 (38%) |
| 20,000 | 1,193 (51%) | 1,166 (53%) |

* Read: the top 20,000 non-writers in c27 (8% of about 265,000) wrote 1,193 of the 2,333 first-time NBRx (51%).

**D. Non-writers: new writers in the top K.** Group total: c27 2,058; c28 1,892.

| K | c27 | c28 |
| --- | --- | --- |
| 1,000 | 151 (7%) | 142 (8%) |
| 2,500 | 300 (15%) | 295 (16%) |
| 5,000 | 478 (23%) | 462 (24%) |
| 10,000 | 708 (34%) | 678 (36%) |
| 20,000 | 990 (48%) | 957 (51%) |

* Read: the top 20,000 non-writers in c27 include 990 of the 2,058 new writers (48%). A random 20,000 would include about 155.

The hit rate (found divided by K) for every list size is in `backtest_metrics.csv`.

Independent check: A-D at K = 1,000, 5,000 and 20,000 were recomputed from the saved HCP file with a different method and matched.

### 6.9 Charts (cell 7)
* One chart per metric: the share captured as the list grows, for c27 and c28.
* Two reference lines: a random list and a perfect list.

### 6.10 Saved outputs (cell 8)

Folder: `.../modelling/all_hcps_top1000_from_all_hcps_12_train_months/xgb_tweedie_optuna_v1/backtest_c27_c28/`

* `hcp_level_forecasts.parquet`: one row per HCP and month: historical NBRx, actual NBRx, forecast, difference, type, new-writer flag, rank.
* `backtest_metrics.csv`: A-D for every month and list size.
* `forecast_vs_actual_by_group.csv`
* `backtest_capture_curves.png`
* `backtest_summary.md`
* `run_summary.json`

---

## 7. What the results say, in plain words

* **Existing writers:** the top 5,000 (about 17% of them) bring about 63% of their new prescriptions. Of the top 1,000, about 80% prescribed that month.
* **Non-writers:** the top 20,000 (about 8% of them) hold about half of all new writers and half of their prescriptions.
* **The two months agree closely**, so the result is not a one-month fluke.
* **Totals:** existing writers are forecast within about 3%. For non-writers the model forecasts 8-16% fewer prescriptions than happened.

---

## 8. Differences from the original plan

* **No new V7 query:** the existing V7-based 12-month column and the official writer flag give the same writer split.
* **No F1-F1000 columns in the HCP file:** the features stay in the full table, to keep the file small.
* **Added:** the c25-c26 safety check and the 1,000 / 2,500 list sizes.
* **Not done yet:** comparison with NBA 3.0 and lift (parked, as agreed with Saurabh).

## 9. Open points

* When the 24-month feature selection (03d) finishes, a new feature list means a new model (iteration 3). It can be backtested with the same notebook by changing the model settings.
* The new list will be chosen with c25-c26, so for iteration 3 those months are no longer a clean check. c27-c28 stay clean.
