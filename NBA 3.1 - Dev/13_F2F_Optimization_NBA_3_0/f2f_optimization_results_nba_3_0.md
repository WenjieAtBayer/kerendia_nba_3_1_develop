# F2F call plan backtest with actual NBRx from the target variable, NBA 3.0 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.0 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 5,000). Each version uses its own model. The NBA 3.1 counterpart is `12_Optimization_Shared/f2f_optimization_results.md` (run 1065961688305288). The previous version of this file (NBA 3.0 rules, run 315114115209586) is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 705649357121991, run 584604444776833 (18 Dec 2026, 10:43-11:13 UTC, all 18 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_tv, `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_TERR_CALL_LIMIT` 40, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000 (existing-writer budget 15,000 from `CHANNEL_RULES`), `SAMPLE` nba_3_0, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.0 target variable `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/target_variable_nba_3_0.parquet` (notebook `HCP_Target_Variable_NBA_3_0`), filtered on `cohort_id`. Total in the target: 10,050 (C27), 11,124 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,328 (C28) doctors; 26,953 / 27,676 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 call each) | 5,000 rows (4,796 BH_IDs) | 5,000 rows (4,797 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,676 |
| Recommended calls, existing writers | 23,502 | 23,520 |
| Recommended calls, new writers | 5,137 (5,067 BH_IDs) | 5,137 (5,064 BH_IDs) |
| Max optimizer calls per territory, existing writers (excl. fixed top) | 40 | 40 |
| Max new-writer calls per territory | 11 | 11 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,576 = 7,576 | 8,522 = 8,522 |

Optimizer calls for existing writers outside the fixed top: 18,502 (C27) / 18,520 (C28), at most 40 / 40 per territory (limit: 40). New writers: top 11 per territory, budget 15,000 (not reached; the 11-per-territory limit binds). The fixed top rows all have exactly 1 call. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,843 | 204 | 246 | 0.133 | 11.07% |
| NOT CALLED | 8,272 | 412 | 468 | 0.057 | 4.98% |
| **Total** | **10,115** | **616** | **714** | **0.071** | **6.09%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,567 | 2,240 | 4,186 | 0.637 | 34.11% |
| NOT CALLED | 10,271 | 1,794 | 2,676 | 0.261 | 17.47% |
| **Total** | **16,838** | **4,034** | **6,862** | **0.408** | **23.96%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,695 | 1,472 | 3,089 | 1.146 | 54.62% |
| Fixed top | NOT CALLED | 2,101 | 901 | 1,575 | 0.750 | 42.88% |
| Optimizer | CALLED | 3,872 | 768 | 1,097 | 0.283 | 19.83% |
| Optimizer | NOT CALLED | 8,170 | 893 | 1,101 | 0.135 | 10.93% |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,192 | 287 | 358 | 0.163 | 13.09% |
| NOT CALLED | 8,651 | 449 | 509 | 0.059 | 5.19% |
| **Total** | **10,843** | **736** | **867** | **0.080** | **6.79%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,923 | 2,424 | 4,666 | 0.674 | 35.01% |
| NOT CALLED | 9,910 | 1,939 | 2,989 | 0.302 | 19.57% |
| **Total** | **16,833** | **4,363** | **7,655** | **0.455** | **25.92%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | CALLED | 2,803 | 1,603 | 3,569 | 1.273 | 57.19% |
| Fixed top | NOT CALLED | 1,994 | 942 | 1,729 | 0.867 | 47.24% |
| Optimizer | CALLED | 4,120 | 821 | 1,097 | 0.266 | 19.93% |
| Optimizer | NOT CALLED | 7,916 | 997 | 1,260 | 0.159 | 12.59% |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 4,270 | 210 | 266 | 0.062 | 4.92% |
| All new writers | NOT CALLED | 45,726 | 556 | 618 | 0.014 | 1.22% |
| **All new writers** | **Total** | **49,996** | **766** | **884** | **0.018** | **1.53%** |
| Reactivated | CALLED | 2,069 | 112 | 137 | 0.066 | 5.41% |
| Reactivated | NOT CALLED | 19,423 | 316 | 348 | 0.018 | 1.63% |
| **Reactivated** | **Total** | **21,492** | **428** | **485** | **0.023** | **1.99%** |
| Brand new | CALLED | 2,201 | 98 | 129 | 0.059 | 4.45% |
| Brand new | NOT CALLED | 26,303 | 240 | 270 | 0.010 | 0.91% |
| **Brand new** | **Total** | **28,504** | **338** | **399** | **0.014** | **1.19%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,265 | 115 | 133 | 0.105 | 9.09% |
| All new writers | NOT CALLED | 3,802 | 189 | 217 | 0.057 | 4.97% |
| **All new writers** | **Total** | **5,067** | **304** | **350** | **0.069** | **6.00%** |
| Reactivated | CALLED | 1,029 | 97 | 112 | 0.109 | 9.43% |
| Reactivated | NOT CALLED | 2,642 | 155 | 179 | 0.068 | 5.87% |
| **Reactivated** | **Total** | **3,671** | **252** | **291** | **0.079** | **6.86%** |
| Brand new | CALLED | 236 | 18 | 21 | 0.089 | 7.63% |
| Brand new | NOT CALLED | 1,160 | 34 | 38 | 0.033 | 2.93% |
| **Brand new** | **Total** | **1,396** | **52** | **59** | **0.042** | **3.72%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 4,363 | 195 | 256 | 0.059 | 4.47% |
| All new writers | NOT CALLED | 42,603 | 510 | 577 | 0.014 | 1.20% |
| **All new writers** | **Total** | **46,966** | **705** | **833** | **0.018** | **1.50%** |
| Reactivated | CALLED | 2,189 | 99 | 119 | 0.054 | 4.52% |
| Reactivated | NOT CALLED | 18,891 | 301 | 338 | 0.018 | 1.59% |
| **Reactivated** | **Total** | **21,080** | **400** | **457** | **0.022** | **1.90%** |
| Brand new | CALLED | 2,174 | 96 | 137 | 0.063 | 4.42% |
| Brand new | NOT CALLED | 23,712 | 209 | 239 | 0.010 | 0.88% |
| **Brand new** | **Total** | **25,886** | **305** | **376** | **0.015** | **1.18%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 1,226 | 130 | 160 | 0.131 | 10.60% |
| All new writers | NOT CALLED | 3,838 | 207 | 240 | 0.063 | 5.39% |
| **All new writers** | **Total** | **5,064** | **337** | **400** | **0.079** | **6.65%** |
| Reactivated | CALLED | 999 | 110 | 127 | 0.127 | 11.01% |
| Reactivated | NOT CALLED | 2,674 | 166 | 193 | 0.072 | 6.21% |
| **Reactivated** | **Total** | **3,673** | **276** | **320** | **0.087** | **7.51%** |
| Brand new | CALLED | 227 | 20 | 33 | 0.145 | 8.81% |
| Brand new | NOT CALLED | 1,164 | 41 | 47 | 0.040 | 3.52% |
| **Brand new** | **Total** | **1,391** | **61** | **80** | **0.058** | **4.39%** |

## 3. Change vs the previous version

Previous = previous NBA 3.0 best_v1 run 969437772140496 (fixed top 10,000, 28 per territory, NW budget 10,000; output folder `lgb_tweedie_f583_best_v1/`, kept; described in `f2f_optimization_results_nba_3_0_best_v1_rules.md`), with NBRx and existing writers from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 27,123 | 26,953 | -170 (-0.6%) |
| Existing-writer actual NBRx (all) | C27 | 6,878 | 7,576 | +698 (+10.1%) |
| Group 2 existing writers (HCPs) | C27 | 18,061 | 16,838 | -1,223 (-6.8%) |
| Group 2 HCPs who wrote | C27 | 3,974 | 4,034 | +60 (+1.5%) |
| **Group 2 actual NBRx** | C27 | 6,460 | 6,862 | **+402 (+6.2%)** |
| Group 2 conversion rate | C27 | 22.00% | 23.96% | +1.95 pts |
| New writers with 1+ calls (HCPs / wrote / NBRx) | C27 | 5,067 / 278 / 315 | 5,067 / 304 / 350 | NBRx +35 (+11.1%) |
| Existing writers in the plan | C28 | 27,619 | 27,676 | +57 (+0.2%) |
| Existing-writer actual NBRx (all) | C28 | 9,596 | 8,522 | -1,074 (-11.2%) |
| Group 2 existing writers (HCPs) | C28 | 18,039 | 16,833 | -1,206 (-6.7%) |
| Group 2 HCPs who wrote | C28 | 4,962 | 4,363 | -599 (-12.1%) |
| **Group 2 actual NBRx** | C28 | 8,953 | 7,655 | **-1,298 (-14.5%)** |
| Group 2 conversion rate | C28 | 27.51% | 25.92% | -1.59 pts |
| New writers with 1+ calls (HCPs / wrote / NBRx) | C28 | 5,063 / 383 / 460 | 5,064 / 337 / 400 | NBRx -60 (-13.0%) |

The rules also changed (fixed top 10,000 and 28 per territory -> fixed top 5,000 and 40 per territory, NW budget 10,000 -> 15,000), so the plan sizes differ. The existing-writer population now comes from the 3.0 target flag (26,953 / 27,676 in the plan vs 27,123 / 27,619 with the V7 lookback rule), and actual NBRx comes from the 3.0 target variable: 7,576 vs 6,878 in C27 and 8,522 vs 9,596 in C28 for existing writers. The previous version of this file below used different rules again (new writers by the optimizer, 6 per territory, budget 3,000).

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# F2F call plan backtest with actual NBRx, existing writers uncapped (C27 and C28): NBA 3.0 model with the NBA 3.0 rules

*Written:* 17 Dec 2026. **NBA 3.0 F2F results with the NBA 3.0 rules** (the fixed top 5K, 40 optimizer calls per territory for existing writers, and the optimizer with 6 calls per territory for new writers). Sections 1-4 follow the layout of the 3.1 file `12_Optimization_Shared/F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped.md`. Section 5 compares with NBA 3.1 best_v1 (full comparison: `f2f_optimization_comparison_nba_3_0_vs_3_1.md`, this folder). *Moved and renamed on 17 Dec 2026 from `12_Optimization_Shared/F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped_3_0.md`.*

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 705649357121991 (`NBA 3.0 F2F optimization c27 c28 best_v1 (parallel)`), run 315114115209586 (17 Dec 2026, 15:01-15:45 UTC, all 18 tasks SUCCESS). Per cohort: `13_F2F_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the 3.1 notebooks `12_Optimization_Shared/03_01`-`04_04`, unchanged (names as of 17 Dec 2026 rename; at run time `..._c27_c28` and `12_F2F_Optimization`) |
| Job parameters | `RUN_NAME` = combined_2026_12_11_new38_prod, `SAMPLE` = nba_3_0, `SMOKE_HCPS` = 0, `LRX_TABLE` = V7, `CHANNEL` = f2f, `OPT_SUFFIX` = round_B, `TOP_FIXED_EXISTING_WRITERS` = 5000, `EW_TERR_CALL_LIMIT` = 40, `NW_SELECTION` = optimizer, `NW_TERR_CALL_LIMIT` = 6, `NW_CALL_BUDGET` = 3000. The existing-writer `CALL_BUDGET` was left empty, which means the F2F default of 15,000 per territory bucket |
| How the settings were matched | 3.1 run 888022452853836 (job 76904572586914) passed only `TOP_FIXED_EXISTING_WRITERS` = 5000, so it used the F2F defaults in `00_settings` (`CHANNEL_RULES["f2f"]`: existing writers 40 per territory / 15,000; new writers 6 per territory / 3,000) and `NW_SELECTION` = optimizer (04_02 default). This run sets the same values explicitly |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and the runtime's scikit-learn 1.7.2; the model was logged with 1.3.0) |
| HCP universe | NBA 3.0 selected-features snapshot per cohort, exact duplicates removed: 230,127 HCPs (C27), 231,412 (C28). Existing writer = Kerendia NBRx in the V7 Rx table in the 12 lookback months |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`). Shown as `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/lgb_tweedie_f583_round_B/<c27/c28>/` ("OUT"). Grids: `OUT/<cohort>/call_metric_backtest_existing_writers` and `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. The earlier best_v1 outputs (`lgb_tweedie_f583_best_v1/`) are unchanged |

**Grid columns and levels** are the same as in the 3.1 file: one row per `PRESCRIBER_CATEGORY` (High = fixed top 5K, Medium = optimizer) x `TOTAL_F2F` (0 / 1 / 2 recommended calls) x `CALL_FLAG`. HCP level = BH_ID. An HCP in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls, which includes the fixed top 5K (1 call each).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,867 | 190 | 230 | 0.123 | 10.18% |
| NOT CALLED | 8,386 | 375 | 418 | 0.050 | 4.47% |
| **Total** | **10,253** | **565** | **648** | **0.063** | **5.51%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,572 | 2,113 | 3,804 | 0.579 | 32.15% |
| NOT CALLED | 10,298 | 1,671 | 2,425 | 0.235 | 16.23% |
| **Total** | **16,870** | **3,784** | **6,229** | **0.369** | **22.43%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,171 | 302 | 392 | 0.181 | 13.91% |
| NOT CALLED | 8,621 | 496 | 578 | 0.067 | 5.75% |
| **Total** | **10,792** | **798** | **970** | **0.090** | **7.39%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,917 | 2,584 | 5,248 | 0.759 | 37.36% |
| NOT CALLED | 9,910 | 2,119 | 3,374 | 0.340 | 21.38% |
| **Total** | **16,827** | **4,703** | **8,622** | **0.512** | **27.95%** |

### A note on Group 2

Group 2 includes the **fixed top 5K** HCPs (4,796 BH_IDs in C27, 4,797 in C28; 5,000 HCP x territory rows each), because they all have 1 recommended call. They convert at 46.83% (C27) and 56.49% (C28), far above the optimizer HCPs. Group 2 for **optimizer HCPs only** (fixed top 5K removed):

**How the HCP counts below are worked out.** We take the Group 2 HCPs and take away the fixed top 5K HCPs, separately for called and not called. For example, in C27 there are 6,572 called HCPs in Group 2; 2,695 of them are fixed top 5K, which leaves 3,877 optimizer HCPs. Likewise 10,298 - 2,101 = 8,197 not called. In C28: 6,917 - 2,803 = 4,114 called and 9,910 - 1,994 = 7,916 not called. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | CALLED | 3,877 | 716 | 996 | 0.257 | 18.47% |
| C27 | NOT CALLED | 8,197 | 822 | 998 | 0.122 | 10.03% |
| C28 | CALLED | 4,114 | 895 | 1,241 | 0.302 | 21.75% |
| C28 | NOT CALLED | 7,916 | 1,098 | 1,406 | 0.178 | 13.87% |

**Writer-type columns for existing writers.** In the 3.0 data the existing-writer flag itself comes from V7 NBRx in the lookback, so every existing writer has Rx-table NBRx in the lookback. `PREDICTED_NEW_WRITER` = 0 in both cohorts, and the new / reactivated / brand-new rates are empty (null). (In 3.1 C28, 100 target-table existing writers had no Rx-table NBRx in the lookback.)

### A note on call fill (why 3.0 uses more calls than 3.1 with the same settings)

`EW_TERR_CALL_LIMIT` = 40 is an **upper limit, not a target**. The optimizer (`00_optimizer_library`, `run_f2f_optimization`) picks one scenario (0, 1 or 2 calls) per HCP to **maximise total predicted NBRx** (`PRED_VALUE`). So an HCP only gets a call when the model predicts that call adds NBRx. The 15,000 budget is applied per territory bucket (one or two territories each), so it never limits anything. The only limits that matter are 40 calls per territory and 2 calls per HCP. How far the territories fill therefore depends on the model.

Source: `OUT/<cohort>/other_counterfactual_hcp_df_only_existing_writers` (the optimizer input, one row per HCP x territory x scenario) and `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, for this run and for the 3.1 round_B run.

| Optimizer HCPs (HCP x territory) | NBA 3.0 C27 | NBA 3.0 C28 | NBA 3.1 C27 | NBA 3.1 C28 |
| --- | --- | --- | --- | --- |
| HCP x territory rows | 22,916 | 23,415 | 22,744 | 23,497 |
| 1st call raises predicted NBRx | 22,538 (98%) | 23,018 (98%) | 8,240 (36%) | 8,492 (36%) |
| 1st call changes nothing (prediction identical) | 0 | 0 | 9,287 (41%) | 9,738 (41%) |
| 1st call lowers predicted NBRx | 378 (2%) | 397 (2%) | 5,217 (23%) | 5,267 (22%) |
| 2nd call raises predicted NBRx | 22,283 (97%) | 22,695 (97%) | 5,096 (22%) | 5,218 (22%) |
| Average gain of a 1st call, where positive | 0.020 NBRx | 0.020 NBRx | 0.0014 NBRx | 0.0014 NBRx |
| Optimizer calls given (maximum 467 x 40 = 18,680) | 18,503 | 18,516 | 16,932 | 17,046 |
| Territories at the limit of 40 / below it | 448 / 19 | 449 / 18 | 301 / 166 | 310 / 157 |
| Calls short of the limit | 177 | 164 | 1,748 | 1,634 |
| Calls given to HCPs whose 1st call has zero gain | 0 | 0 | 6,212 | 6,110 |

* **The 3.0 model almost always sees a gain from calls.** For 98% of optimizer HCPs a 1st call raises predicted NBRx, and for 97% a 2nd call does too, with no ties. The optimizer therefore fills nearly every territory to 40. The 18-19 territories below the limit are small: in C27, 18 of the 19 have fewer than 20 optimizer HCPs, so at 2 calls each they cannot reach 40.
* **The 3.1 Round B model is often insensitive to calls.** It predicts the same NBRx for 0 and 1 call for about 41% of HCPs, and the positive gains are about 14x smaller. Many territories stay below 40. Zero-gain calls neither help nor hurt the objective, so GLPK places about 6,100-6,200 calls on such HCPs (36-37% of its optimizer calls) more or less arbitrarily.
* **Consequence.** The fixed top 5K get 5,000 calls in both runs, so the whole gap of about 1,500 calls (18,503 vs 16,932; 18,516 vs 17,046) comes from the optimizer and reflects the model, not the parameters. Compare the two models on NBRx per call, not on total calls. The same note is in the 3.1 file.

## 2. New writers (0 and 1+ recommended calls, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer, 54,919 HCPs in C27 and 52,079 in C28 (3.0 new writers with predicted NBRx > 0.01 in any scenario, aligned to a roster territory). One row per BH_ID; an HCP in several territories is counted once. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never. Reactivated + brand new = All in every row. "HCPs who Wrote Kerendia" = started writing (NBRx > 0 in the prediction month).

### C27

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 5,013 | 244 | 302 | 0.060 | 4.87% |
| All new writers | NOT CALLED | 47,535 | 591 | 649 | 0.014 | 1.24% |
| **All new writers** | **Total** | **52,548** | **835** | **951** | **0.018** | **1.59%** |
| Reactivated | CALLED | 2,753 | 149 | 177 | 0.064 | 5.41% |
| Reactivated | NOT CALLED | 21,048 | 369 | 402 | 0.019 | 1.75% |
| **Reactivated** | **Total** | **23,801** | **518** | **579** | **0.024** | **2.18%** |
| Brand new | CALLED | 2,260 | 95 | 125 | 0.055 | 4.20% |
| Brand new | NOT CALLED | 26,487 | 222 | 247 | 0.009 | 0.84% |
| **Brand new** | **Total** | **28,747** | **317** | **372** | **0.013** | **1.10%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 497 | 47 | 54 | 0.109 | 9.46% |
| All new writers | NOT CALLED | 1,874 | 83 | 95 | 0.051 | 4.43% |
| **All new writers** | **Total** | **2,371** | **130** | **149** | **0.063** | **5.48%** |
| Reactivated | CALLED | 321 | 35 | 42 | 0.131 | 10.90% |
| Reactivated | NOT CALLED | 897 | 51 | 59 | 0.066 | 5.69% |
| **Reactivated** | **Total** | **1,218** | **86** | **101** | **0.083** | **7.06%** |
| Brand new | CALLED | 176 | 12 | 12 | 0.068 | 6.82% |
| Brand new | NOT CALLED | 977 | 32 | 36 | 0.037 | 3.28% |
| **Brand new** | **Total** | **1,153** | **44** | **48** | **0.042** | **3.82%** |

### C28

**Group 1: Recommended Calls = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 5,114 | 296 | 379 | 0.074 | 5.79% |
| All new writers | NOT CALLED | 44,587 | 719 | 821 | 0.018 | 1.61% |
| **All new writers** | **Total** | **49,701** | **1,015** | **1,200** | **0.024** | **2.04%** |
| Reactivated | CALLED | 2,881 | 192 | 227 | 0.079 | 6.66% |
| Reactivated | NOT CALLED | 20,687 | 467 | 532 | 0.026 | 2.26% |
| **Reactivated** | **Total** | **23,568** | **659** | **759** | **0.032** | **2.80%** |
| Brand new | CALLED | 2,233 | 104 | 152 | 0.068 | 4.66% |
| Brand new | NOT CALLED | 23,900 | 252 | 289 | 0.012 | 1.05% |
| **Brand new** | **Total** | **26,133** | **356** | **441** | **0.017** | **1.36%** |

**Group 2: Recommended Calls > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | CALLED | 497 | 68 | 93 | 0.187 | 13.68% |
| All new writers | NOT CALLED | 1,881 | 105 | 123 | 0.065 | 5.58% |
| **All new writers** | **Total** | **2,378** | **173** | **216** | **0.091** | **7.28%** |
| Reactivated | CALLED | 329 | 50 | 62 | 0.188 | 15.20% |
| Reactivated | NOT CALLED | 905 | 74 | 87 | 0.096 | 8.18% |
| **Reactivated** | **Total** | **1,234** | **124** | **149** | **0.121** | **10.05%** |
| Brand new | CALLED | 168 | 18 | 31 | 0.185 | 10.71% |
| Brand new | NOT CALLED | 976 | 31 | 36 | 0.037 | 3.18% |
| **Brand new** | **Total** | **1,144** | **49** | **67** | **0.059** | **4.28%** |

**Notes on the new-writer tables**

* Called vs not called: in Group 2, called HCPs convert about 2.1x better in C27 (9.46% vs 4.43%) and 2.5x in C28 (13.68% vs 5.58%). In Group 1 the gap is about 3.9x (4.87% vs 1.24%) and 3.6x (5.79% vs 1.61%).
* No candidate is left out for lookback NBRx: in 3.0 the new-writer flag itself means no V7 NBRx in the lookback, so Group 1 + Group 2 = all candidates after the optimizer (52,548 + 2,371 = 54,919; 49,701 + 2,378 = 52,079). In 3.1, 128 / 8 target-table non-writers were dropped for this reason.

## 3. HCP funnel, start to end

Counts are distinct HCPs (PROVIDER_ID) unless marked BH_ID. Every step reconciles exactly with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.0 universe (selected-features snapshot, duplicates removed) | 230,127 | 231,412 | |
| 2 | Call scenarios, 3 per HCP (01) | 230,127 (690,381 rows) | 231,412 (694,236 rows) | 0 |
| 3 | Predicted NBRx + HCP value (02) | 230,127 | 231,412 | 0. **Missing data, kept:** no lab/Dx patient in the last 6 months, so `LAST_6_MONTHS_PATIENT_COUNT` = 0 and `HCP_VALUE` = 0. That is 1,985 existing + 24,082 new in C27, and 2,013 + 22,929 in C28. Calls are allocated on `PRED_VALUE`, so these HCPs stay in the plan |
| 4 | Split by `WRITER_GROUP` (V7 Kerendia NBRx in the 12 lookback months) | Existing 29,667 / New 200,460 | Existing 30,284 / New 201,128 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,347 with a territory | 29,892 | **320 (C27) / 392 (C28) dropped: no territory.** Saved as `existing_writers_terr_alignment_not_found` |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID), 467 territories | 27,620 (27,619 BH_ID), 467 territories | **2,223 (C27) / 2,272 (C28) dropped: every one of their territories is missing from the roster.** Another 110 / 109 HCPs lose only an off-roster territory and stay. Saved as `existing_writers_not_found_in_roster` (2,334 / 2,383 HCP x territory pairs) |
| E3 | Fixed top 5K at 1 call (top 5,000 rows by predicted NBRx) | 4,796 BH_ID (5,000 rows) | 4,797 BH_ID (5,000 rows) | Split. Rows > HCPs because some HCPs have several territories |
| E4 | Optimizer input (rest) | 22,327 | 22,822 | Split, 4,796 + 22,327 = 27,123; 4,797 + 22,822 = 27,619 |
| E5 | After the optimizer (03_02), 40 calls per territory | 27,123 BH_ID: 0 calls 10,253, 1 call 10,719 (4,796 fixed + 5,923), 2 calls 6,151; 23,503 calls | 27,619: 0 calls 10,792, 1 call 10,617 (4,797 + 5,820), 2 calls 6,210; 23,516 calls | 0. Calls are counted per HCP x territory row (fixed 5,000 + optimizer 18,503 / 18,516); the optimizer gives at most 40 per territory |
| E6 | **Uncapped grid** (`call_metric_backtest_existing_writers`) | **27,123** | **27,619** | **0** |
| E6' | For reference: capped list (1+ calls, top 35 per territory) | 14,482 (14,723 rows) | 14,396 (14,631 rows) | 2,388 / 2,431 HCPs with 1+ calls removed by the cap (not used here) |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 63,102 | 60,019 | 137,358 / 141,109 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 60,886 | 57,791 | **2,216 / 2,228 dropped: no territory.** Saved as `new_writers_terr_alignment_not_found` |
| N3 | Core pharma roster (04_01) | 54,922 (54,919 BH_ID), 467 territories | 52,084 (52,079 BH_ID), 467 territories | **5,964 / 5,707 dropped: all territories off roster.** Saved as `new_writers_not_found_in_roster` (6,192 / 5,927 pairs) |
| N4 | After the optimizer (04_02), 6 calls per territory | 54,919 BH_ID: 0 calls 52,548, 1 call 1,977, 2 calls 394 (2,802 calls) | 52,079: 0 calls 49,701, 1 call 1,991, 2 calls 387 (2,802 calls) | 0. 2,802 calls = 6 x 467 territories |
| N6 | **New-writer grid, 1+ calls** (Group 2 of `call_metric_backtest_new_writers_by_calls`) | **2,371** | **2,378** | **0** |
| N6' | **New-writer grid, 0 calls** (Group 1) | **52,548** | **49,701** | **0** |

**Missing-data drops in total.** In C27, 2,543 existing writers (8.6%) and 8,180 new-writer candidates (13.0% of those above the threshold) never reach the optimizer: 320 + 2,223 and 2,216 + 5,964. In C28 the figures are 2,664 (8.8%) and 7,935 (13.2%). The off-roster rule causes about 75-76% of these drops. No HCP is dropped for missing features or missing actual NBRx.

## 4. Insights

* **The fixed top 5K drive most of the result.** They are 18% of existing writers but write 62% of the existing-writer NBRx: 4,235 of 6,877 in C27, 5,975 of 9,592 in C28. Their conversion rate is 47-56%, against 10-22% for optimizer HCPs.
* **Called vs not called is the clearest split in every group.** All existing writers: 27.29% vs 10.95% (C27), 31.76% vs 14.11% (C28), and NBRx per HCP is about 3x higher when called (0.478 vs 0.152; 0.621 vs 0.213). Reps choose whom to visit, though, so this does not show that the call caused the prescription.
* **Unlike 3.1, more recommended calls goes with a higher actual writing rate among optimizer HCPs.** C27: 5.51% (0 calls), 12.32% (1), 13.14% (2). C28: 7.39%, 15.81%, 17.28%. In 3.1 the order was the other way round (10.1% / 8.9% / 7.3% in C27). The 3.0 model's predicted gain from calls goes more with how likely the HCP is to write anyway.
* **0-call existing writers write less than in 3.1.** 565 (C27) and 798 (C28) HCPs the plan would not visit wrote Kerendia, 9.4% / 10.1% of the existing-writer NBRx (648 / 970), against about 20% in 3.1.
* **New writers with 0 recommended calls write most of the new-writer NBRx.** They convert at 1.59% (C27) and 2.04% (C28), against 5.48% / 7.28% for Group 2. There are about 22x more of them, so they write 86% (951 of 1,100) and 85% (1,200 of 1,416) of all new-writer NBRx.
* **Reactivated vs brand new.** On the new-writer list (Group 2), reactivated HCPs convert much better than brand-new ones (7.06% vs 3.82% in C27, 10.05% vs 4.28% in C28). In 3.1 brand-new HCPs matched or beat reactivated ones on the list. The Group 2 brand-new cells are small (168-977 HCPs, 12-32 writers), so read them with care.
* **C28 is higher than C27 in almost every cell**, as in 3.1, so part of the month-to-month change comes from the months themselves, not the plan.

## 5. Comparison with NBA 3.1 best_v1

The comparison we use is NBA 3.0 with the 3.0 rules (this file) against NBA 3.1 with the best_v1 rules (`12_Optimization_Shared/f2f_optimization_results.md`, run 128041265908407). All tables, the test and the details are in `f2f_optimization_comparison_nba_3_0_vs_3_1.md` (this folder). Key numbers (Group 2 = doctors with 1+ recommended calls; difference = 3.0 - 3.1):

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 6,229 | 6,255 | -26 (-0.4%) |
|  | C28 | 8,622 | 8,617 | +5 (+0.1%) |
| Existing writers: calls | C27 | 23,503 | 21,967 | +1,536 (+7.0%) |
|  | C28 | 23,516 | 22,048 | +1,468 (+6.7%) |
| Existing writers: test (rec. not called minus not rec. called) | C27 | +6.05 pts (passes) | +5.46 pts (passes) | +0.59 pts |
|  | C28 | +7.47 pts (passes) | +6.99 pts (passes) | +0.48 pts |
| New writers: HCPs who wrote / NBRx | C27 | 130 / 149 | 414 / 502 | -284 / -353 |
|  | C28 | 173 / 216 | 493 / 611 | -320 / -395 |
| New writers: calls | C27 / C28 | 2,802 | 5,137 | -2,335 |
| New writers: test | C27 | -0.44 pts (fails) | +4.24 pts (passes) | -4.68 pts |
|  | C28 | -0.21 pts (fails) | +4.80 pts (passes) | -5.01 pts |
| **Full plan: NBRx of HCPs on the plan** | C27 | 6,378 | 6,757 | -379 (-5.6%) |
|  | C28 | 8,838 | 9,228 | -390 (-4.2%) |
| Full plan: NBRx per recommended call | C27 | 0.242 | 0.249 | -0.007 |
|  | C28 | 0.336 | 0.339 | -0.004 |

* **Existing writers: level.** The same NBRx, but 3.1 needs about 1,500 fewer calls.
* **New writers: 3.1 is clearly better.** About 3x more new prescribers; 3.0's new-writer list fails the test in both months.
* **Full plan:** 3.1 catches about 380-390 more NBRx per month, all from new writers.

### For reference: NBA 3.1 with the same 3.0 rules

This earlier comparison keeps the rules the same in both runs, so it shows the effect of the model alone. NBA 3.1 round_B = `12_Optimization_Shared/F2F_results_lgb_tweedie_round_B_c27_c28_existing_uncapped.md` (job 76904572586914, run 888022452853836, LightGBM Tweedie Round B). Both runs use the same selection settings (fixed top 5K, 40 / 6 calls per territory, 15,000 / 3,000 budgets, optimizer for both groups), actual-NBRx table, call table, roster and territories. **They differ in the model and in the HCP universe**: 3.0 scores its own snapshot (230,127 / 231,412 HCPs, existing writer from V7) and 3.1 scores the 3.1 model data (294,726 HCPs, existing writer from the target table). Difference = NBA 3.0 - NBA 3.1.

| Metric | Cohort | NBA 3.0 | NBA 3.1 round_B | Difference |
| --- | --- | --- | --- | --- |
| Existing writers in the grid (BH_ID) | C27 | 27,123 | 26,953 | +170 |
|  | C28 | 27,619 | 27,695 | -76 |
| Existing-writer calls | C27 | 23,503 | 21,932 | +1,571 (+7.2%) |
|  | C28 | 23,516 | 22,046 | +1,470 (+6.7%) |
| Group 2 HCPs (1+ calls) | C27 | 16,870 | 15,779 | +1,091 |
|  | C28 | 16,827 | 15,866 | +961 |
| **Group 2 NBRx** | C27 | 6,229 | 5,501 | +728 (+13.2%) |
|  | C28 | 8,622 | 7,520 | +1,102 (+14.7%) |
| Group 2 conversion | C27 | 22.43% | 20.41% | +2.02 pts |
|  | C28 | 27.95% | 24.40% | +3.55 pts |
| **NBRx per existing-writer call** | C27 | 0.265 | 0.251 | +0.014 |
|  | C28 | 0.367 | 0.341 | +0.026 |
| Fixed top 5K NBRx | C27 | 4,235 | 4,404 | -169 |
|  | C28 | 5,975 | 6,159 | -184 |
| Optimizer HCPs in Group 2: NBRx | C27 | 1,994 | 1,097 | +897 |
|  | C28 | 2,647 | 1,361 | +1,286 |
| Group 1 NBRx (0 calls) | C27 | 648 | 1,370 | -722 |
|  | C28 | 970 | 2,085 | -1,115 |
| All existing-writer NBRx | C27 | 6,877 | 6,871 | +6 |
|  | C28 | 9,592 | 9,605 | -13 |
| New writers, Group 2 HCPs | C27 | 2,371 | 2,295 | +76 |
|  | C28 | 2,378 | 2,299 | +79 |
| New writers, Group 2 writers / NBRx | C27 | 130 / 149 | 126 / 137 | +4 / +12 |
|  | C28 | 173 / 216 | 171 / 212 | +2 / +4 |
| New writers, Group 2 conversion | C27 | 5.48% | 5.49% | -0.01 pts |
|  | C28 | 7.28% | 7.44% | -0.16 pts |
| New-writer calls | C27 / C28 | 2,802 / 2,802 | 2,802 / 2,802 | 0 |

* **Existing writers: 3.0 does better with these settings.** The total existing-writer NBRx is almost the same (6,877 vs 6,871; 9,592 vs 9,605), but 3.0 puts much more of it into the recommended group: Group 2 NBRx +13-15%, and NBRx per call +0.014 / +0.026, even though 3.0 uses about 1,500 more calls. The gain comes from the optimizer HCPs (about double the NBRx), not from the fixed top 5K, which write slightly less in 3.0. The extra calls come from the optimizer filling more territories to 40, because the 3.0 model predicts a gain from almost every call (see "A note on call fill" in section 1). More 2-call HCPs (6,151 vs 5,707 in C27) are part of this.
* **New writers: about equal.** Same 2,802 calls, nearly the same writers and NBRx on the list (130 / 149 vs 126 / 137; 173 / 216 vs 171 / 212) and the same conversion. The mix differs: in C27 the 3.0 list's reactivated HCPs convert better than 3.1's (1,218 HCPs at 7.06% vs 1,293 at 5.26%) and its brand-new HCPs worse (1,153 at 3.82% vs 1,002 at 5.79%). C28 shows the same pattern (10.05% vs 7.63% reactivated; 4.28% vs 7.19% brand new).
* **Settings matter.** The 3.0 run with the best_v1 rules (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0_best_v1_rules.md`) used the best_v1 settings (top 10K, 28 per territory, new writers by top prediction, 11 per territory), so its numbers are not comparable with this file. With the round_B settings, 3.0 is ahead on existing writers and level on new writers.
* **Caveats.** The universes differ (3.0 has about 22% fewer HCPs, 230,127 vs 294,726 in C27; the new-writer candidate pool after the threshold is larger in 3.0: 54,919 vs 37,122 in C27). Existing / new writers are defined from different sources (V7 vs target table). The 3.0 model ran on scikit-learn 1.7.2, not the logged 1.3.0. The "called" split depends on reps' choices and is not a causal test.

## 6. Checks run

* All 11 job parameters of run 315114115209586 are as listed above.
* Fixed group: 5,000 rows in both cohorts; High Prescriber rows only have `TOTAL_F2F` = 1.
* Optimizer limits: at most 40 optimizer calls per territory for existing writers and at most 6 for new writers; 2,802 new-writer calls = 6 x 467 territories.
* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs in the optimizer output (27,123 / 27,619); Group 1 + Group 2 = grid total.
* New-writer grid: in every row reactivated + brand new = All; Group 1 + Group 2 = the BH_IDs after the optimizer (54,919 / 52,079) and match the optimizer's 0-call and 1+ call counts.
* Every funnel step reconciles with the step before it (section 3).
