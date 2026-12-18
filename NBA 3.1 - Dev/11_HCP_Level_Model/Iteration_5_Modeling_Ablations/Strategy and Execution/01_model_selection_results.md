# NBA 3.1 - Iteration 5: model selection results

_Status 15 Dec 2026: Rounds A, B and C complete. Recommendation: tuned LightGBM (Round B) as the initial model; hurdle is the runner-up. Round C (200 tries, wider search) did not beat Round B beyond the noise (section 4)._

## Where to find things

| What | Where |
| --- | --- |
| Method (the plan we follow) | `Iteration_5_Modeling_Ablations/Modeling_Plan.md` and `Strategy and Execution/model_selection_methodology.html` |
| Notebooks | `Iteration_5_Modeling_Ablations/`: `00_shared_utils` (shared settings and scoring), `01_data_prep`, `02_lgb_tweedie`, `03_xgb_tweedie`, `04_catboost_tweedie`, `05_avg_lgb_xgb`, `06_hurdle_lgb`, `07_scorecard` |
| Job | "Kerendia NBA 3.1 - HCP model iteration 5 (five-approach comparison)", job id 384766230747849, setting `ROUND` = A, B or C |
| Runs | Round A: run 197762970360809. Round B: run 1033799767001789 (LightGBM, XGBoost) and run 803157153203352 (hurdle, average, scorecard). Round C: run 838133586752365 (LightGBM, hurdle, scorecard) |
| Results root (OUT) | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/modelling/iteration_5_2238/` |
| Per model | `OUT/<model>/round_<A, B or C>/` with `metrics/`, `predictions/`, `shap/`, `tuning/`, `model_files/` |
| Scorecard | `OUT/scorecard/round_<A, B or C>/metrics/scorecard_round_<A, B or C>.csv`, `decision_rules_round_<...>.csv`, `top5_overlap_with_baseline_round_<...>.csv`, `time_round_<...>.csv` (Round C compares hurdle with Round C LightGBM; Round C vs Round B is in section 4.2) |
| MLflow | experiment `kerendia_nba_3_1_hcp_model_iteration_5` in the notebooks folder, one run per model and round |

## 1. What we compared and how

**Data.** Every model uses the same table: all 294,726 doctors, months c1-c28, 2,262 features, 8,252,328 rows, no missing values, every month without a new prescription kept with equal weight (no sampling of doctors or months). Source: `OUT/model_data/model_data_summary.json`.

**Months.**

| Use | Months |
| --- | --- |
| Learn, with a check on c23-c24 to set the number of trees | c1-c22 |
| Final model | c1-c24 |
| Selection (choose a model) | c25-c26 |
| Confirmation (check the choice holds) | c27-c28 |

**Five models.**

| Model | Idea |
| --- | --- |
| LightGBM (model to beat) | The current approach |
| XGBoost | A second boosted-tree library, as a second opinion |
| CatBoost | A third library that builds trees very differently |
| Average of LightGBM and XGBoost | Both forecasts averaged, no extra training |
| Hurdle | Two LightGBM steps: will the doctor prescribe at all, and how much if yes |

**Decision rules** (Modeling Plan, section 7). A challenger replaces LightGBM only if (1) it finds more new prescriptions or new prescribers than LightGBM beyond normal month-to-month noise, in both months of the window, for non-writers; (2) its top-5% list overlaps LightGBM's by no more than 95%, so reps would see a different list; and (4) for the average and hurdle models, it also beats the best single model. Ties go to LightGBM. Calibration (forecast total vs actual) is secondary.

## 2. Round A: like-for-like, no tuning

Every model ran with comparable starting settings (learning rate 0.05, trees up to depth 7, Tweedie loss 1.3), with the number of trees set by early stopping on c23-c24. Source: `OUT/<model>/round_A/metrics/run_summary.json`.

### 2.1 Outcome

**LightGBM stays.** No challenger passed rule 1 in either window (selection c25-c26 or confirmation c27-c28). Source: `OUT/scorecard/round_A/metrics/decision_rules_round_A.csv`.

### 2.2 New prescribers found among non-writers (the group that matters most)

Non-writers who wrote a first Kerendia prescription, found in each model's top 20,000 non-writers. Source: `scorecard_round_A.csv`, measure "non-writers: new writers found, top 20,000".

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 939 | 973 | 983 | 970 |
| XGBoost | 951 | 986 | 998 | 968 |
| CatBoost | 678 | 700 | 717 | 685 |
| Average | 948 | 984 | 988 | 967 |
| Hurdle | 958 | 992 | 1,020 | 973 |

The same in the top 5,000 non-writers (measure "non-writers: new writers found, top 5,000"):

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 461 | 499 | 484 | 456 |
| XGBoost | 461 | 495 | 485 | 466 |
| CatBoost | 283 | 333 | 325 | 307 |
| Average | 457 | 506 | 483 | 468 |
| Hurdle | 461 | 492 | 470 | 452 |

### 2.3 New prescriptions found among existing writers

New prescriptions written by the top 5,000 existing writers of each model. Source: `scorecard_round_A.csv`, measure "existing writers: NBRx found, top 5,000".

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 5,001 | 4,864 | 5,094 | 5,759 |
| XGBoost | 4,976 | 4,844 | 5,147 | 5,756 |
| CatBoost | 4,762 | 4,597 | 4,927 | 5,526 |
| Average | 4,983 | 4,875 | 5,134 | 5,755 |
| Hurdle | 4,976 | 4,833 | 5,074 | 5,681 |

### 2.4 How different the top lists are

Share of each model's top 5% that is also in LightGBM's top 5% (rule 2 needs 95% or less). In c25 the top 5% is 13,335 non-writers and 1,402 existing writers. Source: `top5_overlap_with_baseline_round_A.csv`.

| Model | Non-writers c25 / c26 / c27 / c28 | Existing writers c25 / c26 / c27 / c28 |
| --- | --- | --- |
| XGBoost | 89% / 89% / 89% / 89% | 94% / 94% / 93% / 93% |
| CatBoost | 50% / 50% / 50% / 49% | 86% / 87% / 87% / 87% |
| Average | 95% / 94% / 94% / 94% | 97% / 97% / 96% / 96% |
| Hurdle | 85% / 85% / 85% / 84% | 90% / 90% / 89% / 89% |

### 2.5 Forecast totals vs actual

Forecast new prescriptions divided by actual (1.00 = exact). Source: `scorecard_round_A.csv`, measures "forecast / actual, non_writers" and "forecast / actual, existing".

| Model | Non-writers c25 / c26 / c27 / c28 | Existing writers c25 / c26 / c27 / c28 |
| --- | --- | --- |
| LightGBM | 0.87 / 0.81 / 0.79 / 0.84 | 1.01 / 1.05 / 0.99 / 0.92 |
| XGBoost | 0.85 / 0.76 / 0.74 / 0.78 | 1.01 / 0.99 / 0.95 / 0.87 |
| CatBoost | 2.67 / 2.44 / 2.37 / 2.51 | 0.59 / 0.61 / 0.59 / 0.54 |
| Average | 0.85 / 0.78 / 0.76 / 0.80 | 1.01 / 1.02 / 0.97 / 0.89 |
| Hurdle | 0.96 / 0.90 / 0.91 / 0.99 | 1.00 / 1.05 / 1.04 / 0.97 |

### 2.6 What each model shows

* **XGBoost** is practically tied with LightGBM: within about 2% on every count above, in all four months. Its forecast totals for non-writers are a little lower than LightGBM's. It changes about 11% of the top-5% non-writer list.
* **Average** is also tied, and its top list is about 95% the same as LightGBM's, so it adds little on its own.
* **Hurdle** is the most promising challenger. It finds 2-4% more new prescribers in the top 20,000 non-writers in c25-c27 (958 vs 939, 992 vs 973, 1,020 vs 983), but not in c28 (973 vs 970), so it does not clear the noise rule. Its forecast totals for non-writers are the closest to actual (0.90-0.99 vs 0.79-0.87 for LightGBM). It changes about 15% of the top-5% non-writer list.
* **CatBoost** is clearly behind: in c25 it finds 283 new prescribers in the top 5,000 non-writers vs 461 for LightGBM, and its top-5% non-writer list shares only half its doctors with LightGBM's. Its totals are far off in opposite directions (about 2.5 times actual for non-writers, about 0.6 for existing writers). It ran on GPU, where per-tree feature sampling is not available for this loss, so its setup differs most from the other models (source: `OUT/catboost_tweedie/round_A/metrics/run_summary.json`, `task` = GPU, no `rsm`). It is set aside for Round B (see open points).

### 2.7 Run time and size

Source: `time_round_A.csv` and each `run_summary.json`.

| Model | Minutes in total | Final model |
| --- | --- | --- |
| LightGBM | 30 | 413 trees, CPU |
| XGBoost | 19 | 477 trees, 1 GPU |
| CatBoost | 18 | 787 trees, GPU |
| Average | 5 | reuses LightGBM and XGBoost |
| Hurdle | 51 | 1,159 trees (step 1) + 302 trees (step 2), CPU |

About 10 of the minutes are loading the data, the same for every model.

### 2.8 Calendar features

None of the calendar features is in the top 50 of any model. `MONTHS_SINCE_KER_LAUNCH` ranks 115th for LightGBM (0.15% of the prediction). Test months 58-61 are above the training maximum 57, so they are scored like month 57. `CALENDAR_YEAR` carries nothing (constant 2026 from c22 on). Source: `OUT/scorecard/round_A/metrics/calendar_feature_check_round_A.csv`.

## 3. Round B: tuning with an equal budget

### 3.1 Which models

* Tuned: LightGBM (always, as the model to beat), XGBoost and hurdle. Hurdle's two steps share one budget, the same as a single model's (Modeling Plan B.6): 20 tries for step 1 (will the doctor prescribe) and 20 for step 2 (how much, if yes).
* Rebuilt from the tuned parts, with no extra tuning: the average (tuned LightGBM + tuned XGBoost).
* Set aside: CatBoost (clearly behind in Round A).

### 3.2 How tuning works (agreed with Saurabh, 14 Dec 2026)

This follows the plan's section 5 (tune on a sample of doctors, keep all of a doctor's months together, confirm on the full data), with these specifics:

1. **Tuning sample.** 20% of doctors, drawn separately within five groups so every group keeps its share: writer status in c22 x new prescriptions in c1-c22 (none, 1-2, 3 or more). The groups use c1-c22 only, never the scoring months. Fixed seed, so every model tunes on the same 58,945 doctors (1,296,790 rows). Source: `OUT/xgb_tweedie/round_B/tuning/tuning_sample_strata.csv` and `tuning_sample_hcps.csv`.

| Group (writer in c22, new prescriptions c1-c22) | Doctors | In sample | Share |
| --- | --- | --- | --- |
| Non-writer, none | 259,577 | 51,915 | 20.0% |
| Non-writer, 1-2 | 8,239 | 1,648 | 20.0% |
| Non-writer, 3 or more | 721 | 144 | 20.0% |
| Writer, 1-2 | 13,373 | 2,675 | 20.0% |
| Writer, 3 or more | 12,816 | 2,563 | 20.0% |

2. **Tuning tries.** 40 per model, the same for every model. Each try learns on the sample's c1-c22 and is scored on every doctor in c23-c24 (forecast error, Poisson deviance).
3. **Leaf size check, on all doctors.** The setting that limits how few doctors a tree leaf may hold was tuned on a sample 5 times smaller than the full data. With the best settings, both versions are run on all doctors (learn c1-c22, check c23-c24): the value as tuned and the value scaled up 5 times. The one with the lower error on c23-c24 is kept. Source: `OUT/<model>/round_B/tuning/leaf_size_check.csv`.
4. **Number of trees and final model.** The kept version's tree count from that check, x 1.1, is used for the final model on all doctors, c1-c24. Scoring is then identical to Round A.
5. **Hurdle specifics (Modeling Plan B.6).** Each step is tuned for its own job: step 1 on the chance of any new prescription (target: log loss on c23-c24), step 2 only on doctor-months with at least one new prescription (target: forecast error on those months in c23-c24). Step 2 trains on far fewer rows (about 112,000 doctor-months in c1-c22), so its leaf-size range is 20 to 500 instead of 50 to 1,000. The leaf-size check is done for each step against its own row count. The combined forecast (chance x amount) is then scored like every other model.

### 3.3 Results so far

**XGBoost (done).** 40 tries in 13 minutes, 39 minutes in total. The leaf size as tuned was kept (error 0.11218 vs 0.11223 when scaled). Final model 941 trees. Source: `OUT/xgb_tweedie/round_B/metrics/run_summary.json`, `tuning/leaf_size_check.csv`, `tuning/optuna_trials.csv`.

**LightGBM (done).** 40 tries in 52 minutes (about 1.3 minutes each, CPU), 103 minutes in total. The leaf size scaled to the full data was kept: at least 1,510 doctor-months per leaf instead of 302 as tuned (error on c23-c24 0.11219 vs 0.11237). Final model 888 trees with 33 leaves each. Source: `OUT/lgb_tweedie/round_B/metrics/run_summary.json`, `tuning/leaf_size_check.csv`, `tuning/optuna_trials.csv`.

**Hurdle (done).** 20 tries per step in 31 minutes, 115 minutes in total. For both steps the leaf size scaled to the full data was kept: step 1 at least 3,345 doctor-months per leaf (instead of 669 as tuned), step 2 at least 1,181 (instead of 237). Final model 1,717 trees with 35 leaves (step 1) and 293 trees with 38 leaves (step 2). Source: `OUT/hurdle_lgb/round_B/metrics/run_summary.json`, `tuning/leaf_size_check_stage1.csv`, `tuning/leaf_size_check_stage2.csv`.

**Average (done).** Rebuilt from tuned LightGBM and tuned XGBoost, equal weights. 5 minutes.

### 3.4 Round B outcome

**LightGBM stays.** No tuned challenger passed rule 1 in either window (selection c25-c26 or confirmation c27-c28). Source: `OUT/scorecard/round_B/metrics/decision_rules_round_B.csv`. All tables below: `OUT/scorecard/round_B/metrics/scorecard_round_B.csv` and `top5_overlap_with_baseline_round_B.csv`.

**New prescribers found in the top 20,000 non-writers** (measure "non-writers: new writers found, top 20,000"):

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 950 | 999 | 992 | 988 |
| XGBoost | 948 | 992 | 1,005 | 963 |
| Average | 951 | 989 | 1,002 | 973 |
| Hurdle | 966 | 995 | 984 | 982 |

**New prescribers found in the top 5,000 non-writers** (measure "non-writers: new writers found, top 5,000"):

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 459 | 506 | 489 | 462 |
| XGBoost | 460 | 499 | 502 | 478 |
| Average | 469 | 508 | 493 | 467 |
| Hurdle | 470 | 508 | 475 | 461 |

**New prescriptions found among the top 5,000 existing writers** (measure "existing writers: NBRx found, top 5,000"):

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM | 4,979 | 4,873 | 5,151 | 5,723 |
| XGBoost | 4,977 | 4,829 | 5,126 | 5,750 |
| Average | 4,988 | 4,853 | 5,132 | 5,750 |
| Hurdle | 4,972 | 4,815 | 5,095 | 5,717 |

**Share of the top 5% also in LightGBM's top 5%:**

| Model | Non-writers c25 / c26 / c27 / c28 | Existing writers c25 / c26 / c27 / c28 |
| --- | --- | --- |
| XGBoost | 89% / 89% / 89% / 89% | 93% / 93% / 93% / 91% |
| Average | 94% / 95% / 94% / 94% | 96% / 96% / 96% / 96% |
| Hurdle | 86% / 86% / 86% / 85% | 91% / 91% / 90% / 90% |

**Forecast totals vs actual** (1.00 = exact):

| Model | Non-writers c25 / c26 / c27 / c28 | Existing writers c25 / c26 / c27 / c28 |
| --- | --- | --- |
| LightGBM | 0.90 / 0.83 / 0.83 / 0.90 | 1.01 / 1.04 / 0.99 / 0.95 |
| XGBoost | 0.89 / 0.83 / 0.81 / 0.87 | 1.01 / 1.04 / 0.98 / 0.92 |
| Average | 0.89 / 0.82 / 0.81 / 0.88 | 1.01 / 1.04 / 0.98 / 0.93 |
| Hurdle | 0.96 / 0.90 / 0.90 / 0.99 | 1.00 / 1.05 / 1.00 / 0.95 |

**Run time (minutes in total, including tuning):** LightGBM 103, XGBoost 39, average 5, hurdle 115. Source: `time_round_B.csv`.

**Calendar features:** none in the top 50 of any model. Source: `calendar_feature_check_round_B.csv`.

### 3.5 What Round B shows

* **Tuning helped LightGBM.** Tuned LightGBM finds more new prescribers in the top 20,000 non-writers than untuned LightGBM in every month (950 vs 939, 999 vs 973, 992 vs 983, 988 vs 970), and its forecast totals for non-writers moved closer to actual (for example 0.90 vs 0.87 in c25).
* **All four tuned models are close.** Differences in new prescribers found are within about 3.5% of LightGBM and change direction from month to month, so none is clearly ahead.
* **Hurdle** is the strongest challenger in c25 (966 vs 950 new prescribers in the top 20,000) but behind LightGBM in c27 and c28. It again has the most accurate forecast totals for non-writers (0.90-0.99 vs 0.83-0.90 for LightGBM) and changes about 14% of the top-5% non-writer list. It is also the slowest to build.
* **XGBoost and the average** are tied with LightGBM; the average's list is about 94% the same as LightGBM's.

### 3.6 Recommendation

**Initial model: tuned LightGBM (Round B).** No challenger is clearly better beyond the noise, and ties go to LightGBM, which is the simplest model and already explained to the business. Hurdle is the runner-up: worth keeping in view if accurate forecast totals for non-writers become important.

Model files: `OUT/lgb_tweedie/round_B/model_files/` (MLflow run 3f2934e4eefc4170b4844db39e97d010).

## 4. Round C: 200 tries and a wider search

### 4.1 What we ran and why

To check whether more tuning would find a better model, we gave the two strongest approaches a much bigger search, with the same tuning sample, months, scoring and rules as Round B:

* **LightGBM:** 200 tries (Round B: 40) over a wider range of settings: tree size and depth, the minimum number of doctor-months per leaf, how many features each tree and each split may use, row sampling, penalties against overfitting, smoothing, "extra trees", and the Tweedie power.
* **Hurdle:** 100 tries per step (Round B: 20 per step) over the same wider ranges.

Run 838133586752365, 15 Dec 2026 14:31-19:34 (Buenos Aires). MLflow runs: LightGBM 9f4c2ce1086848f6a8e287d9fc9c9d17, hurdle 2635e37065eb46c295a01eeb74331f6e.

**LightGBM.** 200 tries in 235 minutes, 293 minutes in total. The leaf size scaled to the full data was kept: at least 4,460 doctor-months per leaf instead of 892 as tuned (error on c23-c24 0.11186 vs 0.11217). Final model 1,438 trees with 23 leaves each. Source: `OUT/lgb_tweedie/round_C/metrics/run_summary.json`, `tuning/leaf_size_check.csv`, `tuning/optuna_trials.csv`, `model_files/params.json`.

**Hurdle.** 100 tries per step in 172 minutes, 258 minutes in total. For both steps the leaf size as tuned was kept: step 1 at least 2,415 doctor-months per leaf (scaled: 12,075), step 2 at least 73 (scaled: 364). Final model 1,097 trees with 65 leaves (step 1) and 466 trees with 115 leaves (step 2). Source: `OUT/hurdle_lgb/round_C/metrics/run_summary.json`, `tuning/leaf_size_check_stage1.csv`, `tuning/leaf_size_check_stage2.csv`, `model_files/params.json`.

### 4.2 Round C vs Round B

Source: `OUT/scorecard/round_B/metrics/scorecard_long_round_B.csv` and `OUT/scorecard/round_C/metrics/scorecard_long_round_C.csv`.

**New prescribers found in the top 20,000 non-writers:**

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM Round B | 950 | 999 | 992 | 988 |
| LightGBM Round C | 949 | 989 | 1,006 | 984 |
| Hurdle Round B | 966 | 995 | 984 | 982 |
| Hurdle Round C | 959 | 1,011 | 1,016 | 983 |

**New prescribers found in the top 5,000 non-writers:**

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM Round B | 459 | 506 | 489 | 462 |
| LightGBM Round C | 468 | 506 | 495 | 472 |
| Hurdle Round B | 470 | 508 | 475 | 461 |
| Hurdle Round C | 469 | 509 | 490 | 475 |

**New prescriptions found among the top 5,000 existing writers:**

| Model | c25 | c26 | c27 | c28 |
| --- | --- | --- | --- | --- |
| LightGBM Round B | 4,979 | 4,873 | 5,151 | 5,723 |
| LightGBM Round C | 5,002 | 4,883 | 5,131 | 5,767 |
| Hurdle Round B | 4,972 | 4,815 | 5,095 | 5,717 |
| Hurdle Round C | 5,000 | 4,814 | 5,075 | 5,770 |

**Forecast totals vs actual for non-writers** (1.00 = exact): LightGBM Round B 0.90 / 0.83 / 0.83 / 0.90, Round C 0.91 / 0.84 / 0.81 / 0.89; hurdle Round B 0.96 / 0.90 / 0.90 / 0.99, Round C 0.96 / 0.89 / 0.87 / 0.96 (c25 / c26 / c27 / c28).

**Across all 128 top-K comparisons** (2 models x 4 months x 16 measures), the largest Round C vs Round B difference is 0.6 of the noise band (2 x the square root of the Round B count); **none is beyond the noise**. In the test months c27-c28, Round C is ahead among non-writers in 14 of 16 comparisons for LightGBM (-0.5% to +2.7%) and 15 of 16 for hurdle (-0.8% to +5.0%); among existing writers LightGBM is ahead in 6, equal in 1 and behind in 9, hurdle ahead in 12, equal in 1 and behind in 3.

**Round C scorecard (hurdle vs Round C LightGBM): LightGBM stays** in both windows (rule 1: not beyond the noise in both months). Hurdle's top-5% non-writer list is 86% the same as LightGBM's. Source: `OUT/scorecard/round_C/metrics/decision_rules_round_C.csv`, `top5_overlap_with_baseline_round_C.csv`.

### 4.3 What Round C shows

* **Round B was already well tuned.** Five times more tries give small gains, mostly among non-writers, that are well within what chance alone can produce.
* **It costs about 2.5-3 times the build time:** LightGBM 293 minutes (Round B: 103), hurdle 258 (Round B: 115). Source: `OUT/scorecard/round_C/metrics/time_round_C.csv`.
* **Months since Kerendia launch moved into the top 50 for Round C LightGBM** (rank 43; Round B: 459). The test months (58-61) are beyond the training range and are scored like month 57, so a model leaning more on this feature is a risk for future months (see section 5). It stays outside the top 50 for hurdle (rank 78 in step 1). Source: `OUT/scorecard/round_C/metrics/calendar_feature_check_round_C.csv`.

### 4.4 Recommendation

**Keep tuned LightGBM Round B** (`OUT/lgb_tweedie/round_B/model_files/`, MLflow run 3f2934e4eefc4170b4844db39e97d010) as the initial model. Round C is not better beyond the noise, takes about 3 times longer to build, and leans more on months since launch. The F2F call plan already uses Round B (`12_Optimization_Shared/F2F_results_lgb_tweedie_round_B_c27_c28.md`).

## 5. Open points

| Point | Background | Options | Effect |
| --- | --- | --- | --- |
| CatBoost setup | Far behind in Round A, with forecast totals off in opposite directions for writers and non-writers. It ran on GPU without per-tree feature sampling. | (a) Leave it out of this iteration. (b) Re-run Round A on CPU with feature sampling to see whether the gap is the setup or the library. | (a) No change to the decision. (b) Run time on CPU not estimated yet; only matters if the team wants CatBoost as an option. |
| Hurdle as runner-up | Best forecast totals for non-writers in both rounds; more new prescribers than LightGBM in some months, fewer in others, never beyond the noise in both months. | (a) Keep LightGBM. (b) Use hurdle only if accurate totals for non-writers matter for the business (for example volume planning). | (a) No change. (b) Slower to build (about 2 hours with tuning) and two explanations per doctor instead of one. |
| Hurdle step 2 leaf size | The leaf-size check kept 1,181 doctor-months per leaf for step 2, above the plan's tuning range (20-500), because the scaled value did better on c23-c24. | Accept (the check is the same rule used for every model), or test a value inside the range. | Small; hurdle is not the recommended model. |
| Months since launch | Test months 58-61 are beyond the training range and are scored like month 57. Low importance: rank 115 for LightGBM in Round A, 459 for tuned LightGBM; highest is tuned XGBoost at rank 51. Not in the top 50 of any model in Rounds A and B; rank 43 for Round C LightGBM (section 4.3). | Keep and monitor in the next model refresh; drop if it moves into the top 50 of the chosen model. | No effect today: the chosen model (Round B) ranks it 459. |
