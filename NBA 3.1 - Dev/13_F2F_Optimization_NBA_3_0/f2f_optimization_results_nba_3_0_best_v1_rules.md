# F2F call plan backtest: NBA 3.0 model with the NBA 3.1 best_v1 rules, compared with NBA 3.1 best_v1 (C27 and C28)

> **Note (18 Dec 2026):** this file describes the 17 Dec plan with fixed top 10,000, 28 per territory and actual NBRx from the V7 Rx table. Its outputs in `f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1/` were **not** overwritten and are still there. The NBA 3.1 best_v1 outputs it compares with were overwritten on 18 Dec 2026. The current NBA 3.0 F2F results (fixed top 5,000, 40 per territory, NBRx from the NBA 3.0 target variable, run 584604444776833, outputs in `lgb_tweedie_f583_best_v1_tv/`) are in `f2f_optimization_results_nba_3_0.md` (this folder).

*Written:* 17 Dec 2026. The NBA 3.0 model's predictions run through the same F2F selection rules, actual-NBRx table and call table as the NBA 3.1 **best_v1** plan (`f2f_optimization_results.md` in `12_Optimization_Shared`). Section 3 compares the two. Layout and definitions follow that file. *Extra test: it shows the 3.0 model under the new rules. The main 3.0 results (3.0 rules) are in `f2f_optimization_results_nba_3_0.md` and the main comparison in `f2f_optimization_comparison_nba_3_0_vs_3_1.md` (both in this folder). Renamed on 17 Dec 2026 from `f2f_optimization_results_nba_3_0.md`.*

## Run and definitions

| Item | Value |
| --- | --- |
| Run | Driver notebook `13_F2F_Optimization_NBA_3_0/00_run_nba_3_0` (named `00_run_c27_c28` at run time), run 969437772140496 (17 Dec 2026, 11:28-12:17 UTC, SUCCESS) on a job cluster (policy 00087C363DF8BC86, r6id.32xlarge driver). Per cohort, c27 then c28: `01_counterfactuals_scenario_creation_nba_3_0`, `02_fit_scenarios_nba_3_0`, then the 3.1 notebooks `12_Optimization_Shared/03_01`-`04_04`, unchanged |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and the runtime's scikit-learn 1.7.2; the model was logged with 1.3.0) |
| HCP universe | NBA 3.0 selected-features snapshot per cohort (`ops_pipeline_snapshots/selected_features_data/..._2026_08_27` for C27, `..._2026_09_25` for C28). Exact duplicate rows removed: 240,022 rows to 230,127 HCPs (C27), 240,806 to 231,412 (C28). Existing / new writer split from the 3.0 data |
| Call scenarios | 0, 1 or 2 F2F calls in the last month, 3.0 shift rules; patient count from the 3.0 lab and Dx outputs (last 6 months) |
| Selection rules (best_v1, same as 3.1) | `TOP_FIXED_EXISTING_WRITERS` = 10000, `EW_TERR_CALL_LIMIT` = 28, existing-writer `CALL_BUDGET` = 15000 per bucket, `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10000, capped list 35 per territory |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month (same as 3.1) |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called (same as 3.1) |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for calls and the funnel |

**Grid columns and levels** are the same as in the 3.1 file: one row per `PRESCRIBER_CATEGORY` (High = fixed top 10K, Medium = optimizer) x `TOTAL_F2F` x `CALL_FLAG`; HCP level = BH_ID, an HCP in several territories takes its highest recommendation. Recommended calls are counted per HCP x territory row of the optimizer output.

"Wrote" = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more, which includes the fixed top 10K (1 call each).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,460 | 120 | 133 | 0.091 | 8.22% |
| NOT CALLED | 7,602 | 256 | 285 | 0.037 | 3.37% |
| **Total** | **9,062** | **376** | **418** | **0.046** | **4.15%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,979 | 2,183 | 3,901 | 0.559 | 31.28% |
| NOT CALLED | 11,082 | 1,791 | 2,559 | 0.231 | 16.16% |
| **Total** | **18,061** | **3,974** | **6,460** | **0.358** | **22.00%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,680 | 183 | 236 | 0.140 | 10.89% |
| NOT CALLED | 7,900 | 357 | 407 | 0.052 | 4.52% |
| **Total** | **9,580** | **540** | **643** | **0.067** | **5.64%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,408 | 2,703 | 5,404 | 0.729 | 36.49% |
| NOT CALLED | 10,631 | 2,259 | 3,549 | 0.334 | 21.25% |
| **Total** | **18,039** | **4,962** | **8,953** | **0.496** | **27.51%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** (9,629 BH_IDs in C27, 9,606 in C28; 10,000 HCP x territory rows each). They convert at 33.77% (C27) and 41.63% (C28) and write 81% / 81% of all existing-writer NBRx (5,549 of 6,878; 7,774 of 9,596). Group 2 for **optimizer HCPs only** (Group 2 minus the fixed group, separately for called and not called):

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | CALLED | 2,387 | 324 | 452 | 0.189 | 13.57% |
| C27 | NOT CALLED | 6,045 | 398 | 459 | 0.076 | 6.58% |
| C28 | CALLED | 2,566 | 392 | 512 | 0.200 | 15.28% |
| C28 | NOT CALLED | 5,867 | 571 | 667 | 0.114 | 9.73% |

In the 3.0 data no existing writer is flagged as a predicted new writer (`PREDICTED_NEW_WRITER` = 0 in both cohorts).

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: 54,919 (C27) / 52,079 (C28) new-writer candidates (3.0 new writers with predicted NBRx > 0.01 in any scenario, aligned to a roster territory). One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never. Group 2 = the top 11 HCPs per territory by predicted NBRx (1 call each).

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 4,248 | 190 | 236 | 0.056 | 4.47% |
| All new writers | NOT CALLED | 45,604 | 497 | 549 | 0.012 | 1.09% |
| **All new writers** | **Total** | **49,852** | **687** | **785** | **0.016** | **1.38%** |
| Reactivated | CALLED | 2,051 | 100 | 120 | 0.059 | 4.88% |
| Reactivated | NOT CALLED | 19,311 | 278 | 304 | 0.016 | 1.44% |
| **Reactivated** | **Total** | **21,362** | **378** | **424** | **0.020** | **1.77%** |
| Brand new | CALLED | 2,197 | 90 | 116 | 0.053 | 4.10% |
| Brand new | NOT CALLED | 26,293 | 219 | 245 | 0.009 | 0.83% |
| **Brand new** | **Total** | **28,490** | **309** | **361** | **0.013** | **1.08%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,262 | 101 | 120 | 0.095 | 8.00% |
| All new writers | NOT CALLED | 3,805 | 177 | 195 | 0.051 | 4.65% |
| **All new writers** | **Total** | **5,067** | **278** | **315** | **0.062** | **5.49%** |
| Reactivated | CALLED | 1,022 | 84 | 99 | 0.097 | 8.22% |
| Reactivated | NOT CALLED | 2,634 | 142 | 157 | 0.060 | 5.39% |
| **Reactivated** | **Total** | **3,656** | **226** | **256** | **0.070** | **6.18%** |
| Brand new | CALLED | 240 | 17 | 21 | 0.087 | 7.08% |
| Brand new | NOT CALLED | 1,171 | 35 | 38 | 0.032 | 2.99% |
| **Brand new** | **Total** | **1,411** | **52** | **59** | **0.042** | **3.69%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 4,381 | 220 | 288 | 0.066 | 5.02% |
| All new writers | NOT CALLED | 42,635 | 585 | 668 | 0.016 | 1.37% |
| **All new writers** | **Total** | **47,016** | **805** | **956** | **0.020** | **1.71%** |
| Reactivated | CALLED | 2,206 | 118 | 140 | 0.063 | 5.35% |
| Reactivated | NOT CALLED | 18,916 | 348 | 396 | 0.021 | 1.84% |
| **Reactivated** | **Total** | **21,122** | **466** | **536** | **0.025** | **2.21%** |
| Brand new | CALLED | 2,175 | 102 | 148 | 0.068 | 4.69% |
| Brand new | NOT CALLED | 23,719 | 237 | 272 | 0.011 | 1.00% |
| **Brand new** | **Total** | **25,894** | **339** | **420** | **0.016** | **1.31%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,230 | 144 | 184 | 0.150 | 11.71% |
| All new writers | NOT CALLED | 3,833 | 239 | 276 | 0.072 | 6.24% |
| **All new writers** | **Total** | **5,063** | **383** | **460** | **0.091** | **7.56%** |
| Reactivated | CALLED | 1,004 | 124 | 149 | 0.148 | 12.35% |
| Reactivated | NOT CALLED | 2,675 | 193 | 223 | 0.083 | 7.21% |
| **Reactivated** | **Total** | **3,679** | **317** | **372** | **0.101** | **8.62%** |
| Brand new | CALLED | 226 | 20 | 35 | 0.155 | 8.85% |
| Brand new | NOT CALLED | 1,158 | 46 | 53 | 0.046 | 3.97% |
| **Brand new** | **Total** | **1,384** | **66** | **88** | **0.064** | **4.77%** |

## 3. Comparison: NBA 3.0 vs NBA 3.1 best_v1

NBA 3.1 best_v1 = `12_Optimization_Shared/f2f_optimization_results.md` (job 76904572586914, run 128041265908407, LightGBM Tweedie Round B). Both runs use the same selection rules, actual-NBRx table, call table, roster and territories. **They differ in the model and in the HCP universe**: 3.0 scores its own snapshot (230,127 / 231,412 HCPs, 3.0 writer split) and 3.1 scores the 3.1 model data (294,726 HCPs). Difference = NBA 3.0 - NBA 3.1 best_v1. C27 = September, C28 = October.

### 3.1 Existing writers

**a) Plan size and calls**

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| Existing writers in the grid (BH_ID) | C27 | 27,123 | 26,953 | +170 (+0.6%) |
|  | C28 | 27,619 | 27,695 | -76 (-0.3%) |
| Fixed at 1 call (BH_ID) | C27 | 9,629 | 9,589 | +40 (+0.4%) |
|  | C28 | 9,606 | 9,569 | +37 (+0.4%) |
| Recommended calls | C27 | 22,933 | 21,967 | +966 (+4.4%) |
|  | C28 | 22,950 | 22,048 | +902 (+4.1%) |
| HCPs with 1+ calls (Group 2) | C27 | 18,061 | 17,449 | +612 (+3.5%) |
|  | C28 | 18,039 | 17,518 | +521 (+3.0%) |
| HCPs with 2 calls | C27 | 4,307 | 3,950 | +357 (+9.0%) |
|  | C28 | 4,325 | 3,933 | +392 (+10.0%) |

**b) Results of the recommended HCPs (Group 2)**

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| HCPs who wrote | C27 | 3,974 | 3,805 | +169 (+4.4%) |
|  | C28 | 4,962 | 4,676 | +286 (+6.1%) |
| **Total Actual NBRx** | C27 | 6,460 | 6,255 | +205 (+3.3%) |
|  | C28 | 8,953 | 8,617 | +336 (+3.9%) |
| Conversion Rate | C27 | 22.00% | 21.81% | +0.20 pts |
|  | C28 | 27.51% | 26.69% | +0.81 pts |
| **NBRx per recommended call** | C27 | 0.282 | 0.285 | -0.003 |
|  | C28 | 0.390 | 0.391 | -0.001 |
| Fixed top 10K: conversion | C27 | 33.77% | 34.87% | -1.10 pts |
|  | C28 | 41.63% | 43.03% | -1.40 pts |
| Fixed top 10K: NBRx | C27 | 5,549 | 5,731 | -182 (-3.2%) |
|  | C28 | 7,774 | 7,976 | -202 (-2.5%) |
| Group 1 NBRx | C27 | 418 | 616 | -198 (-32.1%) |
|  | C28 | 643 | 988 | -345 (-34.9%) |
| Group 1 share of existing-writer NBRx | C27 | 6.08% | 8.97% | -2.89 pts |
|  | C28 | 6.70% | 10.29% | -3.59 pts |
| All existing-writer NBRx | C27 | 6,878 | 6,871 | +7 (+0.1%) |
|  | C28 | 9,596 | 9,605 | -9 (-0.1%) |

**c) The test: recommended vs called**

| Group | Cohort | HCPs (3.0 / 3.1) | Conversion (3.0 / 3.1) | NBRx per HCP (3.0 / 3.1) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 6,979 / 6,618 | 31.28% / 32.03% | 0.559 / 0.576 |
|  | C28 | 7,408 / 7,019 | 36.49% / 37.47% | 0.729 / 0.758 |
| Recommended, not called | C27 | 11,082 / 10,831 | 16.16% / 15.56% | 0.231 / 0.226 |
|  | C28 | 10,631 / 10,499 | 21.25% / 19.49% | 0.334 / 0.314 |
| Not recommended, called | C27 | 1,460 / 1,792 | 8.22% / 10.10% | 0.091 / 0.123 |
|  | C28 | 1,680 / 2,096 | 10.89% / 12.50% | 0.140 / 0.159 |
| Not recommended, not called | C27 | 7,602 / 7,712 | 3.37% / 4.63% | 0.037 / 0.051 |
|  | C28 | 7,900 / 8,081 | 4.52% / 7.07% | 0.052 / 0.081 |

| Test: recommended not called minus not recommended called | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +7.94 pts (passes) | +5.46 pts (passes) | +2.49 pts |
|  | C28 | +10.36 pts (passes) | +6.99 pts (passes) | +3.37 pts |

**d) Optimizer HCPs (fixed group removed) and capped list**

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| Optimizer HCPs with 1+ calls, called | C27 | 2,387 | 1,864 | +523 (+28.1%) |
|  | C28 | 2,566 | 2,027 | +539 (+26.6%) |
|   conversion | C27 | 13.57% | 9.50% | +4.08 pts |
|  | C28 | 15.28% | 10.26% | +5.02 pts |
| Optimizer HCPs with 1+ calls, not called | C27 | 6,045 | 5,996 | +49 (+0.8%) |
|  | C28 | 5,867 | 5,922 | -55 (-0.9%) |
|   conversion | C27 | 6.58% | 4.74% | +1.85 pts |
|  | C28 | 9.73% | 5.91% | +3.82 pts |
| Optimizer HCPs writing rate, 0 / 1 / 2 calls | C27 | 4.2% / 8.2% / 8.9% | 5.7% / 6.0% / 5.7% | |
|  | C28 | 5.6% / 10.5% / 12.2% | 8.2% / 7.3% / 6.7% | |
| Capped list (top 35 per territory): HCPs | C27 | 14,378 | 14,097 | +281 (+2.0%) |
|  | C28 | 14,297 | 14,061 | +236 (+1.7%) |
| Capped list: NBRx | C27 | 6,069 | 6,064 | +5 (+0.1%) |
|  | C28 | 8,442 | 8,334 | +108 (+1.3%) |

**What it means**

* **On existing writers the two models give almost the same result.** Both runs see nearly the same existing writers (27,123 vs 26,953; 27,619 vs 27,695) with the same total NBRx (6,878 vs 6,871; 9,596 vs 9,605). 3.0 gets +205 / +336 more Group 2 NBRx, but it also uses +966 / +902 more calls, so NBRx per recommended call is the same (0.282 vs 0.285; 0.390 vs 0.391).
* **3.1 ranks the fixed top 10K a little better** (34.87% vs 33.77%; 43.03% vs 41.63%; +182 / +202 NBRx).
* **3.0's optimizer HCPs are stronger and use the territory limit more fully.** Its optimizer gives 12,933 / 12,950 calls (3.1: 11,967 / 12,048; the limit is 28 x 467 = 13,076), and its optimizer HCPs convert better (called 13.57% vs 9.50%). Their writing rate rises with calls (4.2% / 8.2% / 8.9% in C27), which 3.1 does not show.
* **3.0 leaves less NBRx in Group 1** (418 / 643 vs 616 / 988), and passes the test by a wider margin (+7.94 / +10.36 vs +5.46 / +6.99 points).

### 3.2 New writers

**a) Plan size and results of the recommended HCPs (Group 2)**

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| New-writer candidates in the grid | C27 | 54,919 | 36,994 | +17,925 (+48.5%) |
|  | C28 | 52,079 | 37,979 | +14,100 (+37.1%) |
| Recommended calls | C27 / C28 | 5,137 | 5,137 | 0 |
| HCPs with 1+ calls (grid) | C27 | 5,067 | 5,026 | +41 (+0.8%) |
|  | C28 | 5,063 | 5,063 | +0 (+0.0%) |
| **HCPs who wrote** | C27 | 278 | 414 | -136 (-32.9%) |
|  | C28 | 383 | 493 | -110 (-22.3%) |
| Total Actual NBRx | C27 | 315 | 502 | -187 (-37.3%) |
|  | C28 | 460 | 611 | -151 (-24.7%) |
| Conversion Rate | C27 | 5.49% | 8.24% | -2.75 pts |
|  | C28 | 7.56% | 9.74% | -2.17 pts |
| NBRx per recommended call | C27 | 0.061 | 0.098 | -0.036 |
|  | C28 | 0.090 | 0.119 | -0.029 |
| All new-writer NBRx (candidates) | C27 | 1,100 | 1,299 | -199 (-15.3%) |
|  | C28 | 1,416 | 1,651 | -235 (-14.2%) |
| Group 2 share of new-writer NBRx | C27 | 28.64% | 38.65% | -10.01 pts |
|  | C28 | 32.49% | 37.01% | -4.52 pts |

**b) The test: recommended vs called**

| Group | Cohort | HCPs (3.0 / 3.1) | Conversion (3.0 / 3.1) | NBRx per HCP (3.0 / 3.1) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 1,262 / 1,800 | 8.00% / 9.39% | 0.095 / 0.121 |
|  | C28 | 1,230 / 1,807 | 11.71% / 11.40% | 0.150 / 0.153 |
| Recommended, not called | C27 | 3,805 / 3,226 | 4.65% / 7.59% | 0.051 / 0.088 |
|  | C28 | 3,833 / 3,256 | 6.24% / 8.81% | 0.072 / 0.103 |
| Not recommended, called | C27 | 4,248 / 6,359 | 4.47% / 3.35% | 0.056 / 0.039 |
|  | C28 | 4,381 / 6,725 | 5.02% / 4.01% | 0.066 / 0.051 |
| Not recommended, not called | C27 | 45,604 / 25,609 | 1.09% / 1.93% | 0.012 / 0.022 |
|  | C28 | 42,635 / 26,191 | 1.37% / 2.34% | 0.016 / 0.027 |

| Test: recommended not called minus not recommended called | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +0.18 pts (passes) | +4.24 pts (passes) | -4.07 pts |
|  | C28 | +1.21 pts (passes) | +4.80 pts (passes) | -3.59 pts |

**c) Writer type on the list (Group 2)**

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| Reactivated share (HCPs) | C27 | 72.15% | 64.96% | +7.19 pts |
|  | C28 | 72.66% | 66.60% | +6.06 pts |
| Conversion, reactivated | C27 | 6.18% | 8.12% | -1.93 pts |
|  | C28 | 8.62% | 9.88% | -1.26 pts |
| Conversion, brand new | C27 | 3.69% | 8.46% | -4.78 pts |
|  | C28 | 4.77% | 9.46% | -4.69 pts |

**What it means**

* **3.1 picks clearly better new writers.** With the same 5,137 calls and about the same list size, 3.1 finds 414 / 493 new prescribers against 278 / 383 for 3.0, and 502 / 611 NBRx against 315 / 460. The gap (187 / 151 NBRx) is well above a simple Poisson noise band (2 x the square root of the 3.1 count, about 45-50 NBRx; this rule is ours, not from the 3.1 file).
* **3.0's new-writer list only just passes the test** (+0.18 / +1.21 points, against +4.24 / +4.80 for 3.1).
* **The 3.0 candidate pool is larger and weaker.** 3.0 predicts > 0.01 NBRx for 63,102 / 60,019 new writers (3.1: 41,509 / 42,411), and its not-recommended, not-called HCPs convert at 1.09% / 1.37% (3.1: 1.93% / 2.34%).
* **3.0 leans more on reactivated HCPs** (72% of the list vs 65-67%), and its brand-new picks convert poorly (3.69% / 4.77% vs 8.46% / 9.46%).

### 3.3 Full plan (existing + new writers, Group 2)

| Metric | Cohort | NBA 3.0 | NBA 3.1 best_v1 | Difference |
| --- | --- | --- | --- | --- |
| HCPs on the plan | C27 | 23,128 | 22,475 | +653 (+2.9%) |
|  | C28 | 23,102 | 22,581 | +521 (+2.3%) |
| Recommended calls | C27 | 28,070 | 27,104 | +966 (+3.6%) |
|  | C28 | 28,087 | 27,185 | +902 (+3.3%) |
| HCPs on the plan who wrote | C27 | 4,252 | 4,219 | +33 (+0.8%) |
|  | C28 | 5,345 | 5,169 | +176 (+3.4%) |
| NBRx of HCPs on the plan | C27 | 6,775 | 6,757 | +18 (+0.3%) |
|  | C28 | 9,413 | 9,228 | +185 (+2.0%) |
| NBRx per recommended call | C27 | 0.241 | 0.249 | -0.008 |
|  | C28 | 0.335 | 0.339 | -0.004 |

The 3.0 plan reaches about the same NBRx (+18 / +185) with 966 / 902 more calls, all of them on existing writers, so NBRx per call is slightly lower (0.241 vs 0.249; 0.335 vs 0.339). The existing-writer gain from 3.0 is about cancelled by the new-writer gain from 3.1.

## 4. HCP funnel, start to end

Counts are distinct HCPs (PROVIDER_ID) unless marked BH_ID. NBA 3.1 best_v1 values from section 4 of the 3.1 file, rechecked from its tables.

| # | Stage (notebook) | NBA 3.0 C27 | NBA 3.0 C28 | NBA 3.1 C27 | NBA 3.1 C28 | Dropped here and why (3.0) |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Universe: 3.0 snapshot (deduped) / 3.1 model data | 230,127 | 231,412 | 294,726 | 294,726 | Snapshot rows 240,022 / 240,806; exact duplicate rows removed |
| 2-3 | Call scenarios (01) and predicted NBRx + HCP value (02) | 230,127 | 231,412 | 294,726 | 294,726 | 0 |
| 4 | Existing writers / new writers | 29,667 / 200,460 | 30,284 / 201,128 | 29,471 / 265,255 | 30,354 / 264,372 | Split, no drop |
| **Existing writers** | | | | | | |
| E1 | Territory alignment (03_01) | 29,347 | 29,892 | 29,162 | 29,975 | 320 / 392 dropped: no territory |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID) | 27,620 (27,619 BH_ID) | 26,954 (26,953 BH_ID) | 27,696 (27,695 BH_ID) | 2,223 / 2,272 dropped: all territories off roster; 467 territories |
| E3 | **Fixed top 10K at 1 call** (BH_ID; 10,000 rows) | 9,629 | 9,606 | 9,589 | 9,569 | Split |
| E4 | Optimizer input (rest, BH_ID) | 17,494 | 18,013 | 17,364 | 18,126 | Split, E3 + E4 = E2 BH_ID |
| E5 | After the optimizer (03_02), BH_ID with 0 / 1 / 2 calls | 9,062 / 13,754 / 4,307 | 9,580 / 13,714 / 4,325 | 9,504 / 13,499 / 3,950 | 10,177 / 13,585 / 3,933 | 0; at most 28 optimizer calls per territory |
| E5 | Recommended calls (rows) | 22,933 | 22,950 | 21,967 | 22,048 |  |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 27,123 | 27,619 | 26,953 | 27,695 | 0 |
| E6' | For reference: capped list, BH_ID (rows) | 14,378 (14,623) | 14,297 (14,541) | 14,097 (14,340) | 14,061 (14,304) | Not used here |
| **New writers** | | | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 63,102 | 60,019 | 41,509 | 42,411 | Business rule |
| N2 | Territory alignment (04_01) | 60,886 | 57,791 | 40,980 | 41,881 | 2,216 / 2,228 dropped: no territory |
| N3 | Core pharma roster (04_01) | 54,922 (54,919 BH_ID) | 52,084 (52,079 BH_ID) | 37,127 (37,122 BH_ID) | 37,992 (37,987 BH_ID) | 5,964 / 5,707 dropped: all territories off roster; 467 territories |
| N4 | **Top 11 per territory by predicted NBRx** (04_02), BH_ID with 1 call | 5,067 | 5,064 | 5,065 | 5,065 | 5,137 calls, exactly 11 in each of 467 territories |
| N6 | New-writer grid, 1+ calls | 5,067 | 5,063 | 5,026 | 5,063 | C28: 1 HCP fewer than N4 |
| N6' | New-writer grid, 0 calls | 49,852 | 47,016 | 31,968 | 32,916 |  |

In 3.1 the new-writer grid has fewer HCPs than the optimizer output (Group 2: 39 / 2 fewer than N4; all: 36,994 / 37,979 vs 37,122 / 37,987 BH_IDs); the cause was not checked here. In 3.0 the grid keeps every candidate (54,919 / 52,079 = N3 BH_IDs).

## 5. Insights

* **The 3.1 model is not better on existing writers, but it is clearly better on new writers.** With the best_v1 rules, both models give the same NBRx per recommended existing-writer call (0.282 vs 0.285; 0.390 vs 0.391). On new writers, 3.1 finds 49% (C27) / 29% (C28) more new prescribers with the same calls.
* **Most existing-writer NBRx comes from the fixed top 10K in both models** (3.0: 81% in both months; 3.1: 83%). Here 3.1 ranks slightly better.
* **3.0's existing-writer gain comes from its optimizer HCPs.** Their Group 2 NBRx is 911 / 1,179 against 524 / 641 for 3.1 (+387 / +538), while the fixed top 10K lose 182 / 202, which nets to +205 / +336. 3.0 also gives more 2-call visits (4,307 / 4,325 vs 3,950 / 3,933 HCPs), for +966 / +902 calls.
* **The new-writer universes differ a lot.** 3.0 has 54,919 / 52,079 candidates (3.1: 36,994 / 37,979) because its writer split, its HCP snapshot and its predictions differ. 3.0's list is 72% reactivated, and its brand-new picks write at about half the 3.1 rate.
* **C28 is higher than C27 in almost every cell for both models**, as in the 3.1 file.
* **Caution, as before:** the results show that the doctors on the plan are the ones who write, not that the visits caused it. Reps choose whom to visit. The two runs also score different HCP universes, so part of the difference comes from the populations, not only from the model. The 3.0 model ran with scikit-learn 1.7.2 instead of the 1.3.0 it was logged with; predictions were not compared against the original environment.

## 6. Checks run

* The run succeeded (49.7 min). Each 3.0 output table has one Delta version, written 11:37-12:17 UTC, inside the run window (11:28-12:17:55 UTC), in the `nba_3_0/lgb_tweedie_f583_best_v1` folder. The 3.1 `iteration_5_2238` folder was not changed (no file newer than its last 3.1 write, no Delta commits on 17 Dec). The 3.0 ops outputs were checked unchanged after the smoke run, not again after the full run.
* Step 01: 3 scenarios per HCP; the snapshot's exact duplicate rows were removed first. Step 02: no missing predictions (checked on the smoke run, 15,000 rows); all columns that 03_01 needs are present.
* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs in the optimizer output (27,123 / 27,619).
* High Prescriber rows only have `TOTAL_F2F` = 1, and their HCPs = the fixed group (9,629 / 9,606 BH_IDs, 10,000 rows each). Fixed + optimizer input = all BH_IDs (9,629 + 17,494 = 27,123; 9,606 + 18,013 = 27,619).
* Optimizer calls per territory never exceed 28; new-writer calls are exactly 11 in each of the 467 territories (5,137, under the 10,000 budget).
* New-writer grid: reactivated + brand new = All for HCPs, writers and NBRx; Group 1 + Group 2 = all candidates (54,919 / 52,079). In C28 the grid has 5,063 Group 2 HCPs against 5,064 BH_IDs with 1 call in the optimizer output (1 HCP; not investigated).
* The NBA 3.1 numbers were recomputed from the 3.1 output tables with the same code and match `f2f_optimization_results.md` (Group 1 / Group 2 cells, calls 21,967 / 22,048, fixed group 9,589 / 9,569, capped list 14,097 / 6,064 and 14,061 / 8,334, new-writer cells).
