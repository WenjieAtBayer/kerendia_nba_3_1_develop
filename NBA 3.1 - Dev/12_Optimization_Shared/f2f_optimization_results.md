# F2F call plan backtest with actual NBRx from the target variable, NBA 3.1 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.1 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 5,000). Each version uses its own model. The previous version of this file is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 1065961688305288 (18 Dec 2026, 11:01-11:29 UTC, all 20 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_TERR_CALL_LIMIT` 40, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000 (existing-writer budget 15,000 from `CHANNEL_RULES`), `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable `kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable` (Delta), filtered on `HCP_COHORT_ID` ending in the cohort, `PROVIDER_ID` '0' removed. Total in the target: 10,495 (C27), 11,258 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,354 (C28) doctors; 26,953 / 27,695 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended calls, existing writers | 21,932 | 22,046 |
| Recommended calls, new writers | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Max optimizer calls per territory, existing writers (excl. fixed top) | 40 | 40 |
| Max new-writer calls per territory | 11 | 11 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

Optimizer calls for existing writers outside the fixed top: 16,932 (C27) / 17,046 (C28), at most 40 / 40 per territory (limit: 40). New writers: top 11 per territory, budget 15,000 (not reached; the 11-per-territory limit binds). The fixed top rows all have exactly 1 call. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,800 | 495 | 654 | 0.234 | 17.68% |
| NOT CALLED | 8,374 | 744 | 875 | 0.104 | 8.88% |
| **Total** | **11,174** | **1,239** | **1,529** | **0.137** | **11.09%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,610 | 1,949 | 3,774 | 0.673 | 34.74% |
| NOT CALLED | 10,169 | 1,462 | 2,268 | 0.223 | 14.38% |
| **Total** | **15,779** | **3,411** | **6,042** | **0.383** | **21.62%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| Fixed top | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| Optimizer | CALLED | 2,868 | 409 | 539 | 0.188 | 14.26% |
| Optimizer | NOT CALLED | 8,137 | 552 | 659 | 0.081 | 6.78% |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 3,208 | 597 | 757 | 0.236 | 18.61% |
| NOT CALLED | 8,621 | 876 | 1,054 | 0.122 | 10.16% |
| **Total** | **11,829** | **1,473** | **1,811** | **0.153** | **12.45%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,907 | 2,093 | 4,211 | 0.713 | 35.43% |
| NOT CALLED | 9,959 | 1,494 | 2,398 | 0.241 | 15.00% |
| **Total** | **15,866** | **3,587** | **6,609** | **0.417** | **22.61%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| Fixed top | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| Optimizer | CALLED | 3,041 | 432 | 540 | 0.178 | 14.21% |
| Optimizer | NOT CALLED | 8,056 | 562 | 669 | 0.083 | 6.98% |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,374 | 237 | 275 | 0.043 | 3.72% |
| All new writers | NOT CALLED | 25,683 | 539 | 608 | 0.024 | 2.10% |
| **All new writers** | **Total** | **32,057** | **776** | **883** | **0.028** | **2.42%** |
| Reactivated | CALLED | 2,146 | 95 | 106 | 0.049 | 4.43% |
| Reactivated | NOT CALLED | 12,919 | 279 | 313 | 0.024 | 2.16% |
| **Reactivated** | **Total** | **15,065** | **374** | **419** | **0.028** | **2.48%** |
| Brand new | CALLED | 4,228 | 142 | 169 | 0.040 | 3.36% |
| Brand new | NOT CALLED | 12,764 | 260 | 295 | 0.023 | 2.04% |
| **Brand new** | **Total** | **16,992** | **402** | **464** | **0.027** | **2.37%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,810 | 189 | 243 | 0.134 | 10.44% |
| All new writers | NOT CALLED | 3,255 | 258 | 312 | 0.096 | 7.93% |
| **All new writers** | **Total** | **5,065** | **447** | **555** | **0.110** | **8.83%** |
| Reactivated | CALLED | 1,100 | 120 | 149 | 0.135 | 10.91% |
| Reactivated | NOT CALLED | 2,204 | 168 | 194 | 0.088 | 7.62% |
| **Reactivated** | **Total** | **3,304** | **288** | **343** | **0.104** | **8.72%** |
| Brand new | CALLED | 710 | 69 | 94 | 0.132 | 9.72% |
| Brand new | NOT CALLED | 1,051 | 90 | 118 | 0.112 | 8.56% |
| **Brand new** | **Total** | **1,761** | **159** | **212** | **0.120** | **9.03%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,725 | 241 | 308 | 0.046 | 3.58% |
| All new writers | NOT CALLED | 26,197 | 527 | 597 | 0.023 | 2.01% |
| **All new writers** | **Total** | **32,922** | **768** | **905** | **0.027** | **2.33%** |
| Reactivated | CALLED | 2,269 | 97 | 117 | 0.052 | 4.28% |
| Reactivated | NOT CALLED | 13,242 | 288 | 322 | 0.024 | 2.17% |
| **Reactivated** | **Total** | **15,511** | **385** | **439** | **0.028** | **2.48%** |
| Brand new | CALLED | 4,456 | 144 | 191 | 0.043 | 3.23% |
| Brand new | NOT CALLED | 12,955 | 239 | 275 | 0.021 | 1.84% |
| **Brand new** | **Total** | **17,411** | **383** | **466** | **0.027** | **2.20%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,808 | 183 | 248 | 0.137 | 10.12% |
| All new writers | NOT CALLED | 3,257 | 241 | 280 | 0.086 | 7.40% |
| **All new writers** | **Total** | **5,065** | **424** | **528** | **0.104** | **8.37%** |
| Reactivated | CALLED | 1,117 | 114 | 135 | 0.121 | 10.21% |
| Reactivated | NOT CALLED | 2,257 | 172 | 200 | 0.089 | 7.62% |
| **Reactivated** | **Total** | **3,374** | **286** | **335** | **0.099** | **8.48%** |
| Brand new | CALLED | 691 | 69 | 113 | 0.164 | 9.99% |
| Brand new | NOT CALLED | 1,000 | 69 | 80 | 0.080 | 6.90% |
| **Brand new** | **Total** | **1,691** | **138** | **193** | **0.114** | **8.16%** |

## 3. Change vs the previous version

Previous = previous best_v1 run 128041265908407 (fixed top 10,000, 28 per territory, NW budget 10,000; numbers from the previous version below, outputs overwritten), with NBRx from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C27 | 6,871 | 7,571 | +700 (+10.2%) |
| Group 2 existing writers (HCPs) | C27 | 17,449 | 15,779 | -1,670 (-9.6%) |
| Group 2 HCPs who wrote | C27 | 3,805 | 3,411 | -394 (-10.4%) |
| **Group 2 actual NBRx** | C27 | 6,255 | 6,042 | **-213 (-3.4%)** |
| Group 2 conversion rate | C27 | 21.81% | 21.62% | -0.19 pts |
| New writers with 1+ calls (HCPs / wrote / NBRx) | C27 | 5,026 / 414 / 502 | 5,065 / 447 / 555 | NBRx +53 (+10.6%) |
| Existing writers in the plan | C28 | 27,695 | 27,695 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C28 | 9,605 | 8,420 | -1,185 (-12.3%) |
| Group 2 existing writers (HCPs) | C28 | 17,518 | 15,866 | -1,652 (-9.4%) |
| Group 2 HCPs who wrote | C28 | 4,676 | 3,587 | -1,089 (-23.3%) |
| **Group 2 actual NBRx** | C28 | 8,617 | 6,609 | **-2,008 (-23.3%)** |
| Group 2 conversion rate | C28 | 26.69% | 22.61% | -4.08 pts |
| New writers with 1+ calls (HCPs / wrote / NBRx) | C28 | 5,063 / 493 / 611 | 5,065 / 424 / 528 | NBRx -83 (-13.6%) |

The existing-writer population is the same as before; the plan changed because the rules changed (fixed top 10,000 and 28 per territory -> fixed top 5,000 and 40 per territory, NW budget 10,000 -> 15,000). The new existing-writer plan is the same as the earlier round_B plan (run 888022452853836: 15,779 / 15,866 Group 2 HCPs, 21,932 / 22,046 calls). The other differences come from the NBRx source: the target variable gives more existing-writer NBRx than V7 in C27 (7,571 vs 6,871) and fewer in C28 (8,420 vs 9,605).

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# F2F call plan backtest with actual NBRx, full new plan best_v1 (C27 and C28)

*Written:* 17 Dec 2026. Results of the **full new plan** (`OPT_SUFFIX` = best_v1): existing writers with the top 10,000 fixed at 1 call and 28 optimizer calls per territory; new writers with 1 call for the top 11 per territory by predicted NBRx. The layout follows `F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped.md` (the "earlier results": today's plan, run 888022452853836). Section 3 compares the two.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 128041265908407 (16 Dec 2026, 19:28-19:37 UTC, SUCCESS). Partial run: tasks 03_01-03_03 and 04_01-04_04 for both cohorts ran (14 tasks, all SUCCESS); 01, 02 and 05 were not selected. `counterfactuals_w_hcp_value` (the 02 output) is the same as in the earlier run. |
| Task runs | `c27_03_03` 489226271027391, `c28_03_03` 653185526535551, `c27_04_04` 534372040877156, `c28_04_04` 445156144892219 |
| Job parameters | `RUN_NAME` = combined_2026_12_11_new38_prod, `OPT_SUFFIX` = best_v1, `TOP_FIXED_EXISTING_WRITERS` = 10000, `EW_TERR_CALL_LIMIT` = 28, `NW_SELECTION` = top_pred, `NW_TERR_CALL_LIMIT` = 11, `NW_CALL_BUDGET` = 10000, `LRX_TABLE` = `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` |
| Model | LightGBM Tweedie, Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`), same as the earlier run |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`). Shown as `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the earlier results file (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 10K**, Medium = optimizer) x `TOTAL_F2F` (0 / 1 / 2 recommended calls) x `CALL_FLAG`. HCP level = BH_ID; an HCP in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls, which includes the fixed top 10K (1 call each).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,792 | 181 | 221 | 0.123 | 10.10% |
| NOT CALLED | 7,712 | 357 | 395 | 0.051 | 4.63% |
| **Total** | **9,504** | **538** | **616** | **0.065** | **5.66%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,618 | 2,120 | 3,811 | 0.576 | 32.03% |
| NOT CALLED | 10,831 | 1,685 | 2,444 | 0.226 | 15.56% |
| **Total** | **17,449** | **3,805** | **6,255** | **0.358** | **21.81%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,096 | 262 | 333 | 0.159 | 12.50% |
| NOT CALLED | 8,081 | 571 | 655 | 0.081 | 7.07% |
| **Total** | **10,177** | **833** | **988** | **0.097** | **8.19%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,019 | 2,630 | 5,317 | 0.758 | 37.47% |
| NOT CALLED | 10,499 | 2,046 | 3,300 | 0.314 | 19.49% |
| **Total** | **17,518** | **4,676** | **8,617** | **0.492** | **26.69%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** HCPs (9,589 BH_IDs in C27, 9,569 in C28; 10,000 HCP x territory rows). They convert at 34.9% (C27) and 43.0% (C28) and write 83% of all existing-writer NBRx (5,731 of 6,871; 7,976 of 9,605). Group 2 for **optimizer HCPs only** (fixed top 10K removed):

**How the HCP counts below are worked out.** Group 2 HCPs minus the fixed top 10K, separately for called and not called. C27: 6,618 - 4,754 = 1,864 called and 10,831 - 4,835 = 5,996 not called. C28: 7,019 - 4,992 = 2,027 called and 10,499 - 4,577 = 5,922 not called. The same totals come out by adding the optimizer's 1-call and 2-call HCPs (C27: 3,910 + 3,950 = 7,860 = 1,864 + 5,996). Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | CALLED | 1,864 | 177 | 205 | 0.110 | 9.50% |
| C27 | NOT CALLED | 5,996 | 284 | 319 | 0.053 | 4.74% |
| C28 | CALLED | 2,027 | 208 | 246 | 0.121 | 10.26% |
| C28 | NOT CALLED | 5,922 | 350 | 395 | 0.067 | 5.91% |

**Writer-type columns for existing writers.** Unchanged from the earlier run: in C27 `PREDICTED_NEW_WRITER` = 0 everywhere; in C28 the same 100 HCPs flagged as existing writers by the target table have no Rx-table NBRx in the lookback and count as predicted (reactivated) new writers, 9 of whom wrote.

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: the same 36,994 (C27) / 37,979 (C28) new-writer candidates as in the earlier run (no Kerendia NBRx in the lookback in the V7 Rx table). One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never. Group 2 = the top 11 HCPs per territory by predicted NBRx (1 call each).

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,359 | 213 | 246 | 0.039 | 3.35% |
| All new writers | NOT CALLED | 25,609 | 495 | 551 | 0.022 | 1.93% |
| **All new writers** | **Total** | **31,968** | **708** | **797** | **0.025** | **2.21%** |
| Reactivated | CALLED | 2,131 | 81 | 89 | 0.042 | 3.80% |
| Reactivated | NOT CALLED | 12,845 | 247 | 274 | 0.021 | 1.92% |
| **Reactivated** | **Total** | **14,976** | **328** | **363** | **0.024** | **2.19%** |
| Brand new | CALLED | 4,228 | 132 | 157 | 0.037 | 3.12% |
| Brand new | NOT CALLED | 12,764 | 248 | 277 | 0.022 | 1.94% |
| **Brand new** | **Total** | **16,992** | **380** | **434** | **0.026** | **2.24%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,800 | 169 | 217 | 0.121 | 9.39% |
| All new writers | NOT CALLED | 3,226 | 245 | 285 | 0.088 | 7.59% |
| **All new writers** | **Total** | **5,026** | **414** | **502** | **0.100** | **8.24%** |
| Reactivated | CALLED | 1,090 | 108 | 135 | 0.124 | 9.91% |
| Reactivated | NOT CALLED | 2,175 | 157 | 173 | 0.080 | 7.22% |
| **Reactivated** | **Total** | **3,265** | **265** | **308** | **0.094** | **8.12%** |
| Brand new | CALLED | 710 | 61 | 82 | 0.115 | 8.59% |
| Brand new | NOT CALLED | 1,051 | 88 | 112 | 0.107 | 8.37% |
| **Brand new** | **Total** | **1,761** | **149** | **194** | **0.110** | **8.46%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 6,725 | 270 | 343 | 0.051 | 4.01% |
| All new writers | NOT CALLED | 26,191 | 613 | 697 | 0.027 | 2.34% |
| **All new writers** | **Total** | **32,916** | **883** | **1,040** | **0.032** | **2.68%** |
| Reactivated | CALLED | 2,269 | 113 | 135 | 0.059 | 4.98% |
| Reactivated | NOT CALLED | 13,236 | 337 | 379 | 0.029 | 2.55% |
| **Reactivated** | **Total** | **15,505** | **450** | **514** | **0.033** | **2.90%** |
| Brand new | CALLED | 4,456 | 157 | 208 | 0.047 | 3.52% |
| Brand new | NOT CALLED | 12,955 | 276 | 318 | 0.025 | 2.13% |
| **Brand new** | **Total** | **17,411** | **433** | **526** | **0.030** | **2.49%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,807 | 206 | 277 | 0.153 | 11.40% |
| All new writers | NOT CALLED | 3,256 | 287 | 334 | 0.103 | 8.81% |
| **All new writers** | **Total** | **5,063** | **493** | **611** | **0.121** | **9.74%** |
| Reactivated | CALLED | 1,116 | 129 | 153 | 0.137 | 11.56% |
| Reactivated | NOT CALLED | 2,256 | 204 | 238 | 0.105 | 9.04% |
| **Reactivated** | **Total** | **3,372** | **333** | **391** | **0.116** | **9.88%** |
| Brand new | CALLED | 691 | 77 | 124 | 0.179 | 11.14% |
| Brand new | NOT CALLED | 1,000 | 83 | 96 | 0.096 | 8.30% |
| **Brand new** | **Total** | **1,691** | **160** | **220** | **0.130** | **9.46%** |

**Notes on the new-writer tables**

* Called vs not called: in Group 2, called HCPs convert about 1.2x better in C27 (9.39% vs 7.59%) and 1.3x in C28 (11.40% vs 8.81%). In Group 1 the gap is about 1.7x (3.35% vs 1.93%; 4.01% vs 2.34%).
* Group 2 HCPs and writers match the older `call_metric_backtest_new_writers` grid of this run exactly (5,026 / 5,063 HCPs, 414 / 493 writers). Its NBRx is higher (520 / 623 vs 502 / 611) because it counts twice the 72 HCPs that sit in two territories (5,137 HCP x territory rows for 5,065 BH_IDs).
* Population: 37,122 (C27) / 37,987 (C28) candidates after selection, minus 128 / 8 with Rx-table NBRx in the lookback (89 / 6 in Group 1, 39 / 2 in Group 2). The improvement log quotes 5,065 doctors and 419 / 493 new prescribers before this exclusion.

The base rate among all non-writers is 0.87% in both months (target table; see `F2F_results_lgb_tweedie_round_B_c27_c28.md`).

## 3. Comparison with the earlier results (today's plan vs new plan best_v1)

Earlier = `F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped.md` (run 888022452853836 with repairs; fixed top 5K, 40 optimizer calls per territory for existing writers; optimizer with 6 calls per territory for new writers). Latest = this file. Both use the same model, the same HCP populations (26,953 / 27,695 existing writers, 36,994 / 37,979 new-writer candidates) and the same actual NBRx, so the differences come only from the selection rules. Change = latest - earlier. C27 = September, C28 = October.

### 3.1 Existing writers

**a) Plan size and calls**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Fixed at 1 call (BH_ID) | C27 | 4,774 | 9,589 | +4,815 |
| | C28 | 4,769 | 9,569 | +4,800 |
| Optimizer calls per territory (max) | C27 / C28 | 40 | 28 | -12 |
| Recommended calls | C27 | 21,932 | 21,967 | +35 (+0.2%) |
| | C28 | 22,046 | 22,048 | +2 (0.0%) |
| HCPs with 1+ calls (Group 2) | C27 | 15,779 | 17,449 | +1,670 |
| | C28 | 15,866 | 17,518 | +1,652 |
| HCPs with 2 calls | C27 | 5,707 | 3,950 | -1,757 |
| | C28 | 5,719 | 3,933 | -1,786 |

**b) Results of the recommended HCPs (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| HCPs who wrote | C27 | 3,220 | 3,805 | +585 (+18.2%) |
| | C28 | 3,871 | 4,676 | +805 (+20.8%) |
| **Total Actual NBRx** | C27 | 5,501 | 6,255 | **+754 (+13.7%)** |
| | C28 | 7,520 | 8,617 | **+1,097 (+14.6%)** |
| Conversion Rate | C27 | 20.41% | 21.81% | +1.40 pts |
| | C28 | 24.40% | 26.69% | +2.29 pts |
| **NBRx per recommended call** | C27 | 0.251 | 0.285 | **+0.034** |
| | C28 | 0.341 | 0.391 | **+0.050** |
| Group 1 NBRx (share of existing-writer NBRx) | C27 | 1,370 (19.9%) | 616 (9.0%) | -754 |
| | C28 | 2,085 (21.7%) | 988 (10.3%) | -1,097 |

**c) The test: recommended vs called**

| Group | Cohort | HCPs (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 5,610 / 6,618 | 32.91% / 32.03% | 0.613 / 0.576 |
| | C28 | 5,907 / 7,019 | 37.87% / 37.47% | 0.809 / 0.758 |
| Recommended, not called | C27 | 10,169 / 10,831 | 13.51% / 15.56% | 0.203 / 0.226 |
| | C28 | 9,959 / 10,499 | 16.41% / 19.49% | 0.275 / 0.314 |
| Not recommended, called | C27 | 2,800 / 1,792 | 16.25% / 10.10% | 0.213 / 0.123 |
| | C28 | 3,208 / 2,096 | 20.42% / 12.50% | 0.271 / 0.159 |
| Not recommended, not called | C27 | 8,374 / 7,712 | 7.98% / 4.63% | 0.093 / 0.051 |
| | C28 | 8,621 / 8,081 | 11.40% / 7.07% | 0.141 / 0.081 |

| Test: recommended not called minus not recommended called | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | -2.74 pts (fails) | **+5.46 pts (passes)** | +8.20 pts |
| | C28 | -4.01 pts (fails) | **+6.99 pts (passes)** | +11.00 pts |

**d) Optimizer HCPs (fixed group removed) and capped list**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Optimizer HCPs with 1+ calls, called (conv.) | C27 | 2,868 (13.25%) | 1,864 (9.50%) | -1,004 |
| | C28 | 3,041 (15.78%) | 2,027 (10.26%) | -1,014 |
| Optimizer HCPs with 1+ calls, not called (conv.) | C27 | 8,137 (6.27%) | 5,996 (4.74%) | -2,141 |
| | C28 | 8,056 (7.75%) | 5,922 (5.91%) | -2,134 |
| Optimizer HCPs writing rate, 0 / 1 / 2 calls | C27 | 10.1% / 8.9% / 7.3% | 5.7% / 6.0% / 5.7% | |
| | C28 | 13.8% / 11.0% / 9.0% | 8.2% / 7.3% / 6.7% | |
| Capped list (top 35 per territory): HCPs / NBRx | C27 | 13,985 / 5,576 | 14,097 / 6,064 | +112 / +488 |
| | C28 | 14,016 / 7,602 | 14,061 / 8,334 | +45 / +732 |

**What it means**

* **For the same number of calls, the plan points to HCPs who write more:** +754 NBRx (+14%) in C27 and +1,097 (+15%) in C28, well above the noise rule (2 x the square root of the count, about 150-175 NBRx). NBRx per recommended call rises from 0.251 to 0.285 and from 0.341 to 0.391.
* **The NBRx gain equals the NBRx that left Group 1** (754 / 1,097): the 1,670 / 1,652 HCPs added to the plan come from the 0-call group and include many HCPs who write anyway.
* **The test flips from fail to pass in both months.** The recommended HCPs that reps did not call now write 1.5x more often than the HCPs reps called off-plan (earlier 0.8x).
* **Group 2's own conversion only rises a little** (+1.4 / +2.3 points), because the plan is bigger and the called group's rate is almost unchanged (32-37%). The gain is in coverage, not in a higher rate per HCP.
* The called / not-called totals over all existing writers do not change (C27 8,410 called, 27.4% vs 11.0%; C28 9,115 called, 31.7% vs 14.1%), as expected: only the recommendation changed, not what reps did.

### 3.2 New writers

**a) Plan size and results of the recommended HCPs (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Selection rule | C27 / C28 | Optimizer, 6 per territory | Top 11 per territory by predicted NBRx | |
| Recommended calls | C27 / C28 | 2,802 | 5,137 | +2,335 |
| HCPs with 1+ calls (grid) | C27 | 2,295 | 5,026 | +2,731 (2.2x) |
| | C28 | 2,299 | 5,063 | +2,764 (2.2x) |
| **HCPs who wrote** | C27 | 126 | 414 | **+288 (3.3x)** |
| | C28 | 171 | 493 | **+322 (2.9x)** |
| Total Actual NBRx | C27 | 137 | 502 | +365 (3.7x) |
| | C28 | 212 | 611 | +399 (2.9x) |
| Conversion Rate | C27 | 5.49% | 8.24% | +2.75 pts |
| | C28 | 7.44% | 9.74% | +2.30 pts |
| NBRx per recommended call | C27 | 0.049 | 0.098 | +0.049 (2.0x) |
| | C28 | 0.076 | 0.119 | +0.043 (1.6x) |
| Group 2 share of new-writer NBRx | C27 | 10.5% | 38.6% | +28.1 pts |
| | C28 | 12.8% | 37.0% | +24.2 pts |

**b) The test: recommended vs called**

| Group | Cohort | HCPs (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 753 / 1,800 | 6.51% / 9.39% | 0.072 / 0.121 |
| | C28 | 763 / 1,807 | 9.31% / 11.40% | 0.123 / 0.153 |
| Recommended, not called | C27 | 1,542 / 3,226 | 4.99% / 7.59% | 0.054 / 0.088 |
| | C28 | 1,536 / 3,256 | 6.51% / 8.81% | 0.077 / 0.103 |
| Not recommended, called | C27 | 7,406 / 6,359 | 4.50% / 3.35% | 0.055 / 0.039 |
| | C28 | 7,769 / 6,725 | 5.21% / 4.01% | 0.068 / 0.051 |
| Not recommended, not called | C27 | 27,293 / 25,609 | 2.43% / 1.93% | 0.028 / 0.022 |
| | C28 | 27,911 / 26,191 | 2.87% / 2.34% | 0.033 / 0.027 |

| Test: recommended not called minus not recommended called | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +0.49 pts (passes a little) | **+4.24 pts (passes clearly)** | +3.75 pts |
| | C28 | +1.30 pts | **+4.80 pts** | +3.50 pts |

**c) Writer type on the list (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Reactivated share (HCPs) | C27 | 56% | 65% | +9 pts |
| | C28 | 56% | 67% | +11 pts |
| Conversion, reactivated vs brand new | C27 | 5.26% vs 5.79% | 8.12% vs 8.46% | |
| | C28 | 7.63% vs 7.19% | 9.88% vs 9.46% | |

**What it means**

* **Ranking by predicted NBRx beats the optimizer for new writers.** Twice the calls give about 3x the new prescribers (414 vs 126; 493 vs 171), and NBRx per call doubles in C27 (0.049 to 0.098) and rises 1.6x in C28.
* **The test is now won clearly in both months** (+4.2 / +4.8 points, earlier +0.5 / +1.3).
* **The list reaches the size the team asked for** (about 5,000 HCPs, 11 calls in every territory).
* The list now picks more reactivated HCPs; both types convert about the same on the list.

### 3.3 Full plan (existing + new writers, Group 2)

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| HCPs on the plan | C27 | 18,074 | 22,475 | +4,401 (+24%) |
| | C28 | 18,165 | 22,581 | +4,416 (+24%) |
| Recommended calls | C27 | 24,734 | 27,104 | +2,370 (+9.6%) |
| | C28 | 24,848 | 27,185 | +2,337 (+9.4%) |
| HCPs on the plan who wrote | C27 | 3,346 | 4,219 | +873 (+26.1%) |
| | C28 | 4,042 | 5,169 | +1,127 (+27.9%) |
| NBRx of HCPs on the plan | C27 | 5,638 | 6,757 | +1,119 (+19.8%) |
| | C28 | 7,732 | 9,228 | +1,496 (+19.3%) |

Almost all extra calls (2,335 of 2,370 / 2,337) go to new writers; existing writers keep the same calls. These totals agree with section 5 of `F2F_improvement_plan_and_log.md` (17,449 / 17,518 existing HCPs, 3,805 / 4,676 writers, 6,255 / 8,617 NBRx); the new-writer counts here are after the lookback-NBRx exclusion (414 vs 419 in C27).

## 4. HCP funnel, start to end

Counts are distinct HCPs (PROVIDER_ID) unless marked BH_ID. Steps 1-4, E1-E2 and N1-N3 are unchanged from the earlier run (checked: 26,954 / 27,696 existing and 37,127 / 37,992 new-writer HCPs after the roster step, 467 territories). Only the selection steps differ.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.1 universe, model data (`FEATURE_DATA`) | 294,726 | 294,726 | |
| 2-3 | Call scenarios (01) and predicted NBRx + HCP value (02) | 294,726 | 294,726 | 0 (same 02 output as the earlier run) |
| 4 | Split by `IS_EXISTING_WRITER` | Existing 29,471 / New 265,255 | Existing 30,354 / New 264,372 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,162 | 29,975 | 309 / 379 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 26,954 (26,953 BH_ID), 467 territories | 27,696 (27,695 BH_ID), 467 territories | 2,208 / 2,279 dropped: all territories off roster |
| E3 | **Fixed top 10K at 1 call** (top 10,000 rows by predicted NBRx) | **9,589 BH_ID (10,000 rows)** | **9,569 BH_ID (10,000 rows)** | Split. Rows > HCPs because some HCPs have several territories |
| E4 | Optimizer input (rest) | 17,364 | 18,126 | Split, 9,589 + 17,364 = 26,953 |
| E5 | After the optimizer (03_02), **28 calls per territory** | 26,953 BH_ID: 0 calls 9,504, 1 call 13,499 (9,589 fixed + 3,910), 2 calls 3,950; 21,967 calls | 27,695: 0 calls 10,177, 1 call 13,585 (9,569 + 4,016), 2 calls 3,933; 22,048 calls | 0. Optimizer calls per territory: at most 28 (checked) |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 26,953 | 27,695 | 0 |
| E6' | For reference: capped list (1+ calls, NBRx in lookback, top 35 per territory) | 14,097 (14,340 rows, 6,064 NBRx) | 14,061 (14,304 rows, 8,334 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 41,509 | 42,411 | Business rule |
| N2 | Territory alignment (04_01) | 40,980 | 41,881 | 529 / 530 dropped: no territory |
| N3 | Core pharma roster (04_01) | 37,127 (37,122 BH_ID), 467 territories | 37,992 (37,987 BH_ID), 467 territories | 3,853 / 3,889 dropped: all territories off roster |
| N4 | **Top 11 per territory by predicted NBRx** (04_02, `NW_SELECTION` = top_pred) | 37,122 BH_ID: 0 calls 32,057, 1 call 5,065 (5,137 calls, exactly 11 in each of 467 territories) | 37,987: 0 calls 32,922, 1 call 5,065 (5,137 calls) | 0 |
| N5 | New-writer alerts (1+ calls) | 5,065 BH_ID (5,137 rows) | 5,065 (5,137 rows) | |
| N6 | New-writer grid, 1+ calls | 5,026 | 5,063 | 39 / 2 dropped: Rx-table NBRx in the lookback |
| N6' | New-writer grid, 0 calls | 31,968 | 32,916 | 89 / 6 dropped, same reason |

## 5. Insights (latest run)

* **The fixed top 10K drive the existing-writer result even more.** They are 35-36% of existing writers but write 83% of existing-writer NBRx. Their conversion rate (34.9% / 43.0%) is lower than the old top 5K (48.8% / 58.0%) because ranks 5,001-10,000 are added, but still 4-7x the optimizer HCPs.
* **The plan now passes the test for existing writers.** Recommended but not called: 15.56% (C27) / 19.49% (C28); called without a recommendation: 10.10% / 12.50%. The doctors reps visit off-plan are fewer (1,792 / 2,096) and weaker.
* **The optimizer HCPs are now a small, low-baseline group.** With only 28 calls per territory, they write at 5.7-6.0% (C27) and 6.7-8.2% (C28) across 0, 1 and 2 calls. The C27 pattern "more calls, lower writing rate" is gone (5.7% / 6.0% / 5.7%); in C28 it is still there but weaker (8.2% / 7.3% / 6.7%).
* **0-call existing writers write much less.** 538 / 833 writers and 616 / 988 NBRx, about 9-10% of existing-writer NBRx (earlier about 20-22%): most of the HCPs who write without a recommendation are now on the plan.
* **The new-writer list passes the test clearly.** Recommended, not called 7.59% / 8.81% vs called without a recommendation 3.35% / 4.01%. Group 2 converts at 8.24% / 9.74%, about 9.5x / 11x the 0.87% base rate, and writes 37-39% of all new-writer NBRx (earlier 11-13%).
* **Reactivated vs brand new.** Group 2 is now 65-67% reactivated (earlier 56%). Both types convert about the same (C27 8.12% vs 8.46%, C28 9.88% vs 9.46%). Called brand-new HCPs in C28 have the highest NBRx per HCP of any new-writer cell (0.179). In C27 a call makes almost no difference for brand-new HCPs on the list (8.59% vs 8.37%). These cells are small (691-2,256 HCPs, 61-204 writers).
* **C28 is higher than C27 in almost every cell**, partly because the Rx table gives more NBRx in October (see the earlier results file).
* **Caution, as before:** the results show that the doctors on the plan are the ones who write, not that the visits caused it. Reps choose whom to visit.

## 6. Checks run

* Output tables were written inside the run window (Delta history 16 Dec 2026, 19:33-19:37 UTC; run 19:28-19:37 UTC) in the `_best_v1` folder; the earlier `lgb_tweedie_round_B` folder was only read.
* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs in the optimizer output (26,953 / 27,695), the same as the earlier run.
* High Prescriber rows only have `TOTAL_F2F` = 1, and their HCPs = the fixed group (9,589 / 9,569 BH_IDs, 10,000 rows each).
* Optimizer calls per territory never exceed 28; new-writer calls are exactly 11 in each of the 467 territories (5,137).
* Called / not-called totals over all existing writers are identical to the earlier run (C27 8,410 / 18,543 HCPs, 2,301 / 2,042 writers; C28 9,115 / 18,580, 2,892 / 2,617).
* New-writer grid: reactivated + brand new = All in every row; Group 1 + Group 2 = 36,994 / 37,979, the same as the earlier run; total new-writer writers (1,122 / 1,376) and NBRx (1,299 / 1,651) are unchanged.
* Funnel steps up to the optimizer input reconcile with the earlier run, and E3 + E4 = E2 (9,589 + 17,364 = 26,953; 9,569 + 18,126 = 27,695).
