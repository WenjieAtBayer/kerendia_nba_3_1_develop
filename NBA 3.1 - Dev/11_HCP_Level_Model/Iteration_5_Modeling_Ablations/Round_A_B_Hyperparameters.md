# NBA 3.1 HCP-Level Model — Iteration 5: Round A & Round B Hyperparameters

**Experiment:** `kerendia_nba_3_1_hcp_model_iteration_5` (ID `2732438901047875`)
**Source:** MLflow run parameters logged by each run (job `384766230747849`), extracted 2026-12-16.
**Scope:** every active run tagged `round = A` or `round = B`. Round C runs are excluded.

---

## 1. Round definitions

| Round | How hyperparameters were set | Tuning trials (`n_trials_round_b`) |
| --- | --- | --- |
| **A** | Fixed defaults from *Appendix A* (`settings_source = Appendix A (LGB_ROUND_A)` on the hurdle run). No search. | 0 |
| **B** | A search per model, starting from Appendix A: *"stratified 20% of HCPs on c1-c22, scored on all HCPs c23-c24"*. The hurdle model searched each stage separately (*"own Round B search per stage (Modeling Plan B.6), shared budget, from Appendix A"*). | 40 |

> In both rounds `learning_rate` / `eta` stays at **0.05** and the number of trees is chosen by early stopping. It is **not** a tuned hyperparameter (see §2).

---

## 2. Shared training setup (same in every Round A and B model run)

| Setting | Value |
| --- | --- |
| Features | 2262 (list: `combo_2238_features.csv`) |
| HCPs | 294,726 |
| Train months | c1-c24 (7,073,424 rows) |
| Fit months (early-stopping fit) | c1-c22 (6,483,972 rows) |
| Early-stopping months | c23-c24 (589,452 rows) |
| Test months | c25-c26 (589,452 rows) |
| Backtest / scoring months | c27-c28 (1,178,904 rows) |
| `max_rounds` | 5000 |
| `early_stop_rounds` | 100 |
| `refit_factor` | 1.1 (final trees ≈ best iteration on c1-c22 × 1.1, then refit on c1-c24) |
| `row_weight` | 1.0 |
| `NON_NBRX_SHARE_EXISTING` / `NON_NBRX_SHARE_NON_WRITERS` | 1.0 / 1.0 |
| Global `seed` | 42 |
| Data path | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/modelling/iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data` |
| Feature list | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/modelling/feature_lists/combo_2238_features.csv` |

---

## 3. Run index

| Model | Round | Run | Status | Library |
| --- | --- | --- | --- | --- |
| lgb_tweedie | A | [`bb2b8cd9`](#mlflow/experiments/2732438901047875/runs/bb2b8cd90dc34d50844f0581b7bb62c9) | FINISHED | LightGBM 4.7.0 |
| lgb_tweedie | B | [`3f2934e4`](#mlflow/experiments/2732438901047875/runs/3f2934e4eefc4170b4844db39e97d010) | FINISHED | LightGBM 4.7.0 |
| xgb_tweedie | A | [`7c84a4d2`](#mlflow/experiments/2732438901047875/runs/7c84a4d2a01143769c9f482b3ca3d85c) | FINISHED | XGBoost 3.4.1 |
| xgb_tweedie | B | [`74323f29`](#mlflow/experiments/2732438901047875/runs/74323f29bfcc44168a4b472794d4fc3f) | FINISHED | XGBoost 3.4.1 |
| catboost_tweedie | A | [`06a3bdbf`](#mlflow/experiments/2732438901047875/runs/06a3bdbf2e6b49e6bcdb9f3d0729bb68) | FINISHED | CatBoost 1.2.10 |
| hurdle_lgb | A | [`bd9da05a`](#mlflow/experiments/2732438901047875/runs/bd9da05a5146487c8b7402cf68c2d2c4) | FINISHED | LightGBM 4.7.0 |
| hurdle_lgb | B | [`1e0be89d`](#mlflow/experiments/2732438901047875/runs/1e0be89d8b2c4f44996546ba4eeaac34) | FINISHED | LightGBM 4.7.0 |
| avg_lgb_xgb | A | [`251d326b`](#mlflow/experiments/2732438901047875/runs/251d326b289a4eec8b60aeef8f4c14d4) | FINISHED | ensemble |
| avg_lgb_xgb | B | [`9d7b5fb0`](#mlflow/experiments/2732438901047875/runs/9d7b5fb0ed6f4cd288e9b29f3e11949c) | FINISHED | ensemble |
| scorecard | A | [`36c66b4e`](#mlflow/experiments/2732438901047875/runs/36c66b4e9b664a54af7cd3b7454ddbc0) | FINISHED | comparison |
| scorecard | B | [`53f04a61`](#mlflow/experiments/2732438901047875/runs/53f04a617fae4c88b319eabaae66562a) | FINISHED | comparison |

There are also two **FAILED** `xgb_tweedie | round A` attempts ([`8a95a2fb`](#mlflow/experiments/2732438901047875/runs/8a95a2fbb545451ca94a04e2eaff02a4), [`05caf700`](#mlflow/experiments/2732438901047875/runs/05caf70075184e06b1b2441e03884569)). They used the same Round A hyperparameters on 4 GPUs (`devices = cuda:0,cuda:1,cuda:2,cuda:3`). The finished Round A XGBoost run used `cuda:0`.

**CatBoost has no Round B run.** The Round B scorecard compares only lgb_tweedie, xgb_tweedie, avg_lgb_xgb and hurdle_lgb.

---

## 4. LightGBM Tweedie (`lgb_tweedie`)

| Hyperparameter | Round A | Round B | Changed |
| --- | --- | --- | --- |
| `objective` | tweedie | tweedie |  |
| `metric` | tweedie | tweedie |  |
| `tweedie_variance_power` | 1.3 | 1.168 | ✅ |
| `learning_rate` | 0.05 | 0.05 |  |
| `num_leaves` | 63 | 33 | ✅ |
| `max_depth` | 7 | -1 | ✅ |
| `min_data_in_leaf` | 100 | 1510 | ✅ |
| `feature_fraction` | 0.5 | 0.6966 | ✅ |
| `bagging_fraction` | 0.8 | 0.7932 | ✅ |
| `bagging_freq` | 1 | 1 |  |
| `lambda_l1` | 1.0 | 0.02906 | ✅ |
| `lambda_l2` | 1.0 | 6.529 | ✅ |
| `max_bin` | 255 | 255 |  |
| `device_type` | cpu | cpu |  |
| `num_threads` | 64 | 64 |  |
| `seed` | 42 | 42 |  |
| `verbosity` | -1 | -1 |  |

**Trees**

| Quantity | Round A | Round B |
| --- | --- | --- |
| Best iteration (fit c1-c22, early-stop c23-c24) | 375 | 807 |
| Final trees (refit c1-c24) | 413 | 888 |

---

## 5. XGBoost Tweedie (`xgb_tweedie`)

| Hyperparameter | Round A | Round B | Changed |
| --- | --- | --- | --- |
| `objective` | reg:tweedie | reg:tweedie |  |
| `eval_metric` | tweedie-nloglik@1.3 | tweedie-nloglik@1.1704047323210887 | ✅ |
| `tweedie_variance_power` | 1.3 | 1.17 | ✅ |
| `eta` | 0.05 | 0.05 |  |
| `grow_policy` | lossguide | lossguide |  |
| `max_leaves` | 63 | 35 | ✅ |
| `max_depth` | 7 | 0 | ✅ |
| `min_child_weight` | 1.0 | 0.9917 | ✅ |
| `colsample_bytree` | 0.5 | 0.343 | ✅ |
| `subsample` | 0.8 | 0.89 | ✅ |
| `alpha` | 1.0 | 0.5024 | ✅ |
| `reg_lambda` | 1.0 | 5.725 | ✅ |
| `max_bin` | 256 | 256 |  |
| `tree_method` | hist | hist |  |
| `seed` | 42 | 42 |  |
| `devices` | cuda:0 | cuda:0 |  |

> In Round B, `max_depth = 0` means no depth limit; tree size is controlled by `max_leaves` (lossguide growth).

**Trees**

| Quantity | Round A | Round B |
| --- | --- | --- |
| Best iteration (fit c1-c22, early-stop c23-c24) | 434 | 855 |
| Final trees (refit c1-c24) | 477 | 941 |

---

## 6. CatBoost Tweedie (`catboost_tweedie`) — Round A only

| Hyperparameter | Round A |
| --- | --- |
| `loss_function` | Tweedie:variance_power=1.3 |
| `eval_metric` | Tweedie:variance_power=1.3 |
| `learning_rate` | 0.05 |
| `depth` | 7 |
| `grow_policy` | SymmetricTree |
| `l2_leaf_reg` | 1.0 |
| `iterations` | 787 |
| `task_type` | GPU |
| `devices` | 0-3 |
| `thread_count` | 48 |
| `random_seed` | 42 |
| `allow_writing_files` | False |
| `verbose` | 100 |
| `rsm_applied` | False |
| Best iteration (c1-c22) | 715 |
| Final trees | 787 |

> `rsm_applied = False`: no feature subsampling (`rsm`) was applied in this run.

---

## 7. Hurdle LightGBM (`hurdle_lgb`) — two stages

* **Stage 1:** binary classifier (`objective = binary`), trained on the full row set.
* **Stage 2:** Tweedie regressor trained on a much smaller row subset (stage-2 rows: train 124,932 / fit 112,361 / early-stop 12,571).

**Settings source:** A = `Appendix A (LGB_ROUND_A)`; B = `own Round B search per stage (Modeling Plan B.6), shared budget, from Appendix A`.

### 7.1 Stage 1 — classifier (`s1_*`)

| Hyperparameter | Round A | Round B | Changed |
| --- | --- | --- | --- |
| `objective` | binary | binary |  |
| `metric` | binary_logloss | binary_logloss |  |
| `is_unbalance` | — | False | ✅ |
| `learning_rate` | 0.05 | 0.05 |  |
| `num_leaves` | 63 | 35 | ✅ |
| `max_depth` | 7 | -1 | ✅ |
| `min_data_in_leaf` | 100 | 3345 | ✅ |
| `feature_fraction` | 0.5 | 0.6006 | ✅ |
| `bagging_fraction` | 0.8 | 0.8124 | ✅ |
| `bagging_freq` | 1 | 1 |  |
| `lambda_l1` | 1.0 | 0.001209 | ✅ |
| `lambda_l2` | 1.0 | 7.579 | ✅ |
| `max_bin` | 255 | 255 |  |
| `device_type` | cpu | cpu |  |
| `num_threads` | 64 | 64 |  |
| `seed` | 42 | 42 |  |
| `verbosity` | -1 | -1 |  |

### 7.2 Stage 2 — Tweedie on positives (`s2_*`)

| Hyperparameter | Round A | Round B | Changed |
| --- | --- | --- | --- |
| `objective` | tweedie | tweedie |  |
| `metric` | tweedie | tweedie |  |
| `tweedie_variance_power` | 1.3 | 1.279 | ✅ |
| `learning_rate` | 0.05 | 0.05 |  |
| `num_leaves` | 63 | 38 | ✅ |
| `max_depth` | 7 | -1 | ✅ |
| `min_data_in_leaf` | 100 | 1181 | ✅ |
| `feature_fraction` | 0.5 | 0.3133 | ✅ |
| `bagging_fraction` | 0.8 | 0.8566 | ✅ |
| `bagging_freq` | 1 | 1 |  |
| `lambda_l1` | 1.0 | 0.2166 | ✅ |
| `lambda_l2` | 1.0 | 6.606 | ✅ |
| `max_bin` | 255 | 255 |  |
| `device_type` | cpu | cpu |  |
| `num_threads` | 64 | 64 |  |
| `seed` | 42 | 42 |  |
| `verbosity` | -1 | -1 |  |

**Trees**

| Quantity | Round A | Round B |
| --- | --- | --- |
| Stage 1 best iteration (c1-c22) | 1054 | 1561 |
| Stage 1 final trees | 1159 | 1717 |
| Stage 2 best iteration (c1-c22) | 275 | 266 |
| Stage 2 final trees | 302 | 293 |

> `s1_is_unbalance` was not logged in Round A (shown as —).

---

## 8. LGB + XGB average (`avg_lgb_xgb`)

The ensemble has no hyperparameters of its own. It combines the two base runs from the same round, and the `lgb_*` / `xgb_*` parameters it logs are the same as those runs' (§4 and §5).

| Setting | Round A | Round B |
| --- | --- | --- |
| `combine` | mean of log-scale margins | mean of log-scale margins |
| `weight_lgb` / `weight_xgb` | 0.5 / 0.5 | 0.5 / 0.5 |
| LGB source run | [`bb2b8cd9`](#mlflow/experiments/2732438901047875/runs/bb2b8cd90dc34d50844f0581b7bb62c9) | [`3f2934e4`](#mlflow/experiments/2732438901047875/runs/3f2934e4eefc4170b4844db39e97d010) |
| XGB source run | [`7c84a4d2`](#mlflow/experiments/2732438901047875/runs/7c84a4d2a01143769c9f482b3ca3d85c) | [`74323f29`](#mlflow/experiments/2732438901047875/runs/74323f29bfcc44168a4b472794d4fc3f) |
| Final trees LGB / XGB | 413 / 477 | 888 / 941 |

---

## 9. Scorecards

| Setting | Round A | Round B |
| --- | --- | --- |
| Approaches | lgb_tweedie,xgb_tweedie,catboost_tweedie,avg_lgb_xgb,hurdle_lgb | lgb_tweedie,xgb_tweedie,avg_lgb_xgb,hurdle_lgb |
| Baseline | lgb_tweedie | lgb_tweedie |
| Bootstrap reps | 200 | 200 |

---

## 10. What changed from Round A to Round B

* **The search consistently chose more regularised, smaller trees:**
  * Leaf counts dropped from 63 to the mid-30s: LGB 33, XGB 35, hurdle S1 35, hurdle S2 38.
  * The depth cap was removed (`-1` / `0`).
  * L2 regularisation rose from 1.0 to about 5.7–7.6.
* **Minimum leaf size rose sharply in LightGBM:** `min_data_in_leaf` went from 100 to 1510 (LGB), 3345 (hurdle S1) and 1181 (hurdle S2).
* **The Tweedie variance power moved down from 1.3:** about 1.168 (LGB) and 1.17 (XGB). Hurdle stage 2 stayed nearer 1.3, at 1.279.
* **Column sampling went in different directions:** up for LGB (0.6966) and hurdle S1 (0.6006); down for XGB (0.343) and hurdle S2 (0.3133).
* **Early stopping kept more trees in Round B:** LGB 413 → 888, XGB 477 → 941, hurdle S1 1159 → 1717. Hurdle S2 barely changed (302 → 293).
* **These stayed fixed in both rounds:** learning rate 0.05, `max_bin`, bagging frequency 1, and seed 42.
