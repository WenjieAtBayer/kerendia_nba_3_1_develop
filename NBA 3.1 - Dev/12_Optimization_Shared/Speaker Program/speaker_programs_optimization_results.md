# Speaker program plan backtest with actual NBRx from the target variable, NBA 3.1 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.1 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 10,000). Each version uses its own model. The previous version of this file is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 995194408809754, run 1018381227174448 (18 Dec 2026, 11:01-11:24 UTC, all 20 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1, `CHANNEL` speaker, `TOP_FIXED_EXISTING_WRITERS` 10000, `NW_SELECTION` optimizer, territory limits and budgets empty (national budget int(0.2 x doctors) for the other existing writers and for new writers), `SCENARIO_CALLS` 0,1, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable `kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable` (Delta), filtered on `HCP_COHORT_ID` ending in the cohort, `PROVIDER_ID` '0' removed. Total in the target: 10,495 (C27), 11,258 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,354 (C28) doctors; 26,953 / 27,695 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Attended | Attended a Kerendia speaker program in the prediction month (`CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM`), `CALL_FLAG` = Called (attended) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 invitation each) | 10,000 rows (9,579 BH_IDs) | 10,000 rows (9,564 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended invitations, existing writers | 13,474 | 13,626 |
| Recommended invitations, new writers | 13,252 (13,252 BH_IDs) | 13,816 (13,816 BH_IDs) |
| Max optimizer invitations per territory, existing writers (excl. fixed top) | 22 | 25 |
| Max new-writer invitations per territory | 82 | 81 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

Optimizer invitations for existing writers outside the fixed top: 3,474 (C27) / 3,626 (C28), at most 22 / 25 per territory (no territory limit; national budget). New writers: national 20% of candidates, no territory limit. The fixed top rows all have exactly 1 invitation. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended invitations; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 7 | 3 | 3 | 0.429 | 42.86% |
| NOT ATTENDED | 13,893 | 707 | 781 | 0.056 | 5.09% |
| **Total** | **13,900** | **710** | **784** | **0.056** | **5.11%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 22 | 13 | 48 | 2.182 | 59.09% |
| NOT ATTENDED | 13,031 | 3,927 | 6,739 | 0.517 | 30.14% |
| **Total** | **13,053** | **3,940** | **6,787** | **0.520** | **30.18%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | ATTENDED | 20 | 12 | 47 | 2.350 | 60.00% |
| Fixed top | NOT ATTENDED | 9,559 | 3,556 | 6,285 | 0.657 | 37.20% |
| Optimizer | ATTENDED | 2 | 1 | 1 | 0.500 | 50.00% |
| Optimizer | NOT ATTENDED | 3,472 | 371 | 454 | 0.131 | 10.69% |

### C28

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 31 | 1 | 2 | 0.065 | 3.23% |
| NOT ATTENDED | 14,474 | 795 | 910 | 0.063 | 5.49% |
| **Total** | **14,505** | **796** | **912** | **0.063** | **5.49%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 64 | 25 | 42 | 0.656 | 39.06% |
| NOT ATTENDED | 13,126 | 4,239 | 7,466 | 0.569 | 32.29% |
| **Total** | **13,190** | **4,264** | **7,508** | **0.569** | **32.33%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | ATTENDED | 48 | 19 | 35 | 0.729 | 39.58% |
| Fixed top | NOT ATTENDED | 9,516 | 3,781 | 6,940 | 0.729 | 39.73% |
| Optimizer | ATTENDED | 16 | 6 | 7 | 0.438 | 37.50% |
| Optimizer | NOT ATTENDED | 3,610 | 458 | 526 | 0.146 | 12.69% |

## 2. New writers (0 and 1+ recommended invitations, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 46 | 2 | 2 | 0.043 | 4.35% |
| All new writers | NOT ATTENDED | 52,958 | 714 | 782 | 0.015 | 1.35% |
| **All new writers** | **Total** | **53,004** | **716** | **784** | **0.015** | **1.35%** |
| Reactivated | ATTENDED | 11 | 1 | 1 | 0.091 | 9.09% |
| Reactivated | NOT ATTENDED | 18,761 | 292 | 313 | 0.017 | 1.56% |
| **Reactivated** | **Total** | **18,772** | **293** | **314** | **0.017** | **1.56%** |
| Brand new | ATTENDED | 35 | 1 | 1 | 0.029 | 2.86% |
| Brand new | NOT ATTENDED | 34,197 | 422 | 469 | 0.014 | 1.23% |
| **Brand new** | **Total** | **34,232** | **423** | **470** | **0.014** | **1.24%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 21 | 6 | 11 | 0.524 | 28.57% |
| All new writers | NOT ATTENDED | 13,231 | 748 | 905 | 0.068 | 5.65% |
| **All new writers** | **Total** | **13,252** | **754** | **916** | **0.069** | **5.69%** |
| Reactivated | ATTENDED | 13 | 3 | 4 | 0.308 | 23.08% |
| Reactivated | NOT ATTENDED | 7,563 | 437 | 517 | 0.068 | 5.78% |
| **Reactivated** | **Total** | **7,576** | **440** | **521** | **0.069** | **5.81%** |
| Brand new | ATTENDED | 8 | 3 | 7 | 0.875 | 37.50% |
| Brand new | NOT ATTENDED | 5,668 | 311 | 388 | 0.068 | 5.49% |
| **Brand new** | **Total** | **5,676** | **314** | **395** | **0.070** | **5.53%** |

### C28

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 77 | 2 | 2 | 0.026 | 2.60% |
| All new writers | NOT ATTENDED | 55,185 | 658 | 731 | 0.013 | 1.19% |
| **All new writers** | **Total** | **55,262** | **660** | **733** | **0.013** | **1.19%** |
| Reactivated | ATTENDED | 19 | 1 | 1 | 0.053 | 5.26% |
| Reactivated | NOT ATTENDED | 19,172 | 257 | 280 | 0.015 | 1.34% |
| **Reactivated** | **Total** | **19,191** | **258** | **281** | **0.015** | **1.34%** |
| Brand new | ATTENDED | 58 | 1 | 1 | 0.017 | 1.72% |
| Brand new | NOT ATTENDED | 36,013 | 401 | 451 | 0.013 | 1.11% |
| **Brand new** | **Total** | **36,071** | **402** | **452** | **0.013** | **1.11%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 50 | 5 | 6 | 0.120 | 10.00% |
| All new writers | NOT ATTENDED | 13,766 | 731 | 907 | 0.066 | 5.31% |
| **All new writers** | **Total** | **13,816** | **736** | **913** | **0.066** | **5.33%** |
| Reactivated | ATTENDED | 22 | 4 | 4 | 0.182 | 18.18% |
| Reactivated | NOT ATTENDED | 7,983 | 454 | 535 | 0.067 | 5.69% |
| **Reactivated** | **Total** | **8,005** | **458** | **539** | **0.067** | **5.72%** |
| Brand new | ATTENDED | 28 | 1 | 2 | 0.071 | 3.57% |
| Brand new | NOT ATTENDED | 5,783 | 277 | 372 | 0.064 | 4.79% |
| **Brand new** | **Total** | **5,811** | **278** | **374** | **0.064** | **4.78%** |

## 3. Change vs the previous version

Previous = previous best_v1 run 143295590056987 (same settings; numbers from the previous version below, outputs overwritten), with NBRx from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C27 | 6,871 | 7,571 | +700 (+10.2%) |
| Group 2 existing writers (HCPs) | C27 | 13,053 | 13,053 | +0 (+0.0%) |
| Group 2 HCPs who wrote | C27 | 3,680 | 3,940 | +260 (+7.1%) |
| **Group 2 actual NBRx** | C27 | 6,145 | 6,787 | **+642 (+10.4%)** |
| Group 2 conversion rate | C27 | 28.19% | 30.18% | +1.99 pts |
| New writers with 1+ invitations (HCPs / wrote / NBRx) | C27 | see previous version | 13,252 / 754 / 916 | - |
| Existing writers in the plan | C28 | 27,695 | 27,695 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C28 | 9,605 | 8,420 | -1,185 (-12.3%) |
| Group 2 existing writers (HCPs) | C28 | 13,190 | 13,190 | +0 (+0.0%) |
| Group 2 HCPs who wrote | C28 | 4,612 | 4,264 | -348 (-7.5%) |
| **Group 2 actual NBRx** | C28 | 8,564 | 7,508 | **-1,056 (-12.3%)** |
| Group 2 conversion rate | C28 | 34.97% | 32.33% | -2.64 pts |
| New writers with 1+ invitations (HCPs / wrote / NBRx) | C28 | see previous version | 13,816 / 736 / 913 | - |

The existing-writer population and the plan are the same as before. The other differences come from the NBRx source: the target variable gives more existing-writer NBRx than V7 in C27 (7,571 vs 6,871) and fewer in C28 (8,420 vs 9,605).

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# Speaker program plan backtest with actual NBRx, full new plan best_v1 (C27 and C28)

*Written:* 17 Dec 2026, layout aligned with `f2f_optimization_results.md` on 18 Dec 2026. Results of the **full new plan** (`OPT_SUFFIX` = best_v1) for the Speaker program channel: fixed top 10,000 rows, optimizer picks 20% of the other existing writers and 20% of new-writer candidates, national budget, no territory limit. Section 3 compares with the 16 Dec plan (same model, NBA 3.0 rules). The comparison with NBA 3.0 is in `14_Speaker_Programs_Optimization_NBA_3_0/speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 995194408809754, run 143295590056987 (17 Dec 2026, 20:00-20:06 UTC, 14 tasks SUCCESS) |
| Steps | 03_01-04_04 only. The 02 output `counterfactuals_w_hcp_value` was copied from the 16 Dec run 402411861519820 (same 589,452 rows per cohort) |
| Model | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Settings | `CHANNEL` speaker, scenarios 0/1, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 10000; national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Attended | Attended a Kerendia speaker program in the prediction month (`CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM`, ATND = ATTENDED; 475 doctors in Sep, 720 in Oct nationally). Shown as `CALL_FLAG` = Called (attended) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 10K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended invitations: 0 / 1) x `CALL_FLAG` (Called = attended). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended invitations; Group 2 = 1 or more recommended invitations, which includes the fixed top 10K (1 invitation each).

### C27

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 7 | 2 | 2 | 0.286 | 28.57% |
| NOT ATTENDED | 13,893 | 661 | 724 | 0.052 | 4.76% |
| **Total** | **13,900** | **663** | **726** | **0.052** | **4.77%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 22 | 13 | 42 | 1.909 | 59.09% |
| NOT ATTENDED | 13,031 | 3,667 | 6,103 | 0.468 | 28.14% |
| **Total** | **13,053** | **3,680** | **6,145** | **0.471** | **28.19%** |

### C28

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 31 | 1 | 2 | 0.065 | 3.23% |
| NOT ATTENDED | 14,474 | 896 | 1,039 | 0.072 | 6.19% |
| **Total** | **14,505** | **897** | **1,041** | **0.072** | **6.18%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 64 | 28 | 46 | 0.719 | 43.75% |
| NOT ATTENDED | 13,126 | 4,584 | 8,518 | 0.649 | 34.92% |
| **Total** | **13,190** | **4,612** | **8,564** | **0.649** | **34.97%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** doctors (9,579 BH_IDs in C27, 9,564 in C28; 10,000 HCP x territory rows each). They convert at 34.92% (C27) and 42.89% (C28) and write 84% / 83% of all existing-writer NBRx (5,743 of 6,871; 7,963 of 9,605). Group 2 for **optimizer doctors only** (fixed top 10K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 10K, separately for attended and not attended. C27: 22 - 20 = 2 attended and 13,031 - 9,559 = 3,472 not attended. C28: 64 - 48 = 16 attended and 13,126 - 9,516 = 3,610 not attended. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | ATTENDED | 2 | 1 | 1 | 0.500 | 50.00% |
| C27 | NOT ATTENDED | 3,472 | 334 | 401 | 0.115 | 9.62% |
| C28 | ATTENDED | 16 | 7 | 8 | 0.500 | 43.75% |
| C28 | NOT ATTENDED | 3,610 | 503 | 593 | 0.164 | 13.93% |

**Writer-type columns for existing writers.** In C27 `PREDICTED_NEW_WRITER` = 0 everywhere; in C28 the same 100 doctors flagged as existing writers by the target table have no Rx-table NBRx in the lookback and count as predicted (reactivated) new writers, 9 of whom wrote (as in F2F).

## 2. New writers (0 and 1+ recommended invitations, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer minus those with Rx-table NBRx in the lookback: 66,107 (C27) / 69,067 (C28). Group 2 = the 20% picked by the optimizer (1 invitation each). One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 46 | 2 | 2 | 0.043 | 4.35% |
| All new writers | NOT ATTENDED | 52,880 | 648 | 707 | 0.013 | 1.23% |
| **All new writers** | **Total** | **52,926** | **650** | **709** | **0.013** | **1.23%** |
| Reactivated | ATTENDED | 11 | 1 | 1 | 0.091 | 9.09% |
| Reactivated | NOT ATTENDED | 18,683 | 254 | 270 | 0.014 | 1.36% |
| **Reactivated** | **Total** | **18,694** | **255** | **271** | **0.014** | **1.36%** |
| Brand new | ATTENDED | 35 | 1 | 1 | 0.029 | 2.86% |
| Brand new | NOT ATTENDED | 34,197 | 394 | 437 | 0.013 | 1.15% |
| **Brand new** | **Total** | **34,232** | **395** | **438** | **0.013** | **1.15%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 21 | 5 | 9 | 0.429 | 23.81% |
| All new writers | NOT ATTENDED | 13,160 | 691 | 819 | 0.062 | 5.25% |
| **All new writers** | **Total** | **13,181** | **696** | **828** | **0.063** | **5.28%** |
| Reactivated | ATTENDED | 13 | 3 | 3 | 0.231 | 23.08% |
| Reactivated | NOT ATTENDED | 7,492 | 399 | 462 | 0.062 | 5.33% |
| **Reactivated** | **Total** | **7,505** | **402** | **465** | **0.062** | **5.36%** |
| Brand new | ATTENDED | 8 | 2 | 6 | 0.750 | 25.00% |
| Brand new | NOT ATTENDED | 5,668 | 292 | 357 | 0.063 | 5.15% |
| **Brand new** | **Total** | **5,676** | **294** | **363** | **0.064** | **5.18%** |

### C28

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 77 | 2 | 2 | 0.026 | 2.60% |
| All new writers | NOT ATTENDED | 55,179 | 748 | 829 | 0.015 | 1.36% |
| **All new writers** | **Total** | **55,256** | **750** | **831** | **0.015** | **1.36%** |
| Reactivated | ATTENDED | 19 | 1 | 1 | 0.053 | 5.26% |
| Reactivated | NOT ATTENDED | 19,166 | 301 | 328 | 0.017 | 1.57% |
| **Reactivated** | **Total** | **19,185** | **302** | **329** | **0.017** | **1.57%** |
| Brand new | ATTENDED | 58 | 1 | 1 | 0.017 | 1.72% |
| Brand new | NOT ATTENDED | 36,013 | 447 | 501 | 0.014 | 1.24% |
| **Brand new** | **Total** | **36,071** | **448** | **502** | **0.014** | **1.24%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 50 | 5 | 6 | 0.120 | 10.00% |
| All new writers | NOT ATTENDED | 13,761 | 847 | 1,054 | 0.077 | 6.16% |
| **All new writers** | **Total** | **13,811** | **852** | **1,060** | **0.077** | **6.17%** |
| Reactivated | ATTENDED | 22 | 4 | 4 | 0.182 | 18.18% |
| Reactivated | NOT ATTENDED | 7,978 | 527 | 625 | 0.078 | 6.61% |
| **Reactivated** | **Total** | **8,000** | **531** | **629** | **0.079** | **6.64%** |
| Brand new | ATTENDED | 28 | 1 | 2 | 0.071 | 3.57% |
| Brand new | NOT ATTENDED | 5,783 | 320 | 429 | 0.074 | 5.53% |
| **Brand new** | **Total** | **5,811** | **321** | **431** | **0.074** | **5.52%** |

**Notes on the new-writer tables**

* Attended vs not attended: in Group 2, attended doctors convert at 23.81% vs 5.25% in C27 and 10.00% vs 6.16% in C28. In Group 1: 4.35% vs 1.23% and 2.60% vs 1.36%.

## 3. Comparison with the earlier results (today's plan vs new plan best_v1)

Today's plan = the NBA 3.0 rules, run on the NBA 3.1 model on 16 Dec 2026. Earlier = `Speaker_programs_results_lgb_tweedie_round_B_c27_c28.md` (same NBA 3.1 model, NBA 3.0 rules: fixed top 5,000 rows, optimizer picks 20% of the other existing writers and 20% of new-writer candidates, national budget, no territory limit). Latest = this file (fixed top 10,000 rows, optimizer picks 20% of the other existing writers and 20% of new-writer candidates, national budget, no territory limit). Both use the same model, the same doctor populations and the same actual NBRx, so the differences come only from the selection rules. Change = latest - earlier. C27 = September, C28 = October.

### 3.1 Existing writers

**a) Plan size and invitations**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Fixed at 1 invitation (BH_ID) | C27 | 4,763 | 9,579 | +4,816 |
|  | C28 | 4,759 | 9,564 | +4,805 |
| Optimizer limit | C27 / C28 | 20% national | 20% national | |
| Recommended invitations | C27 | 9,438 | 13,474 | +4,036 (+42.8%) |
|  | C28 | 9,587 | 13,626 | +4,039 (+42.1%) |
| Doctors with 1+ invitations (Group 2) | C27 | 9,201 | 13,053 | +3,852 |
|  | C28 | 9,346 | 13,190 | +3,844 |

**b) Results of the recommended doctors (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Doctors who wrote | C27 | 3,155 | 3,680 | +525 (+16.6%) |
|  | C28 | 3,919 | 4,612 | +693 (+17.7%) |
| **Total Actual NBRx** | C27 | 5,479 | 6,145 | +666 (+12.2%) |
|  | C28 | 7,689 | 8,564 | +875 (+11.4%) |
| Conversion Rate | C27 | 34.29% | 28.19% | -6.10 pts |
|  | C28 | 41.93% | 34.97% | -6.97 pts |
| **NBRx per recommended invitation** | C27 | 0.581 | 0.456 | -0.124 |
|  | C28 | 0.802 | 0.629 | -0.174 |
| Group 1 NBRx (share of existing-writer NBRx) | C27 | 1,392 (20.3%) | 726 (10.6%) | -666 |
|  | C28 | 1,916 (19.9%) | 1,041 (10.8%) | -875 |

**c) The test: recommended vs attended**

| Group | Cohort | Doctors (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, attended | C27 | 20 / 22 | 60.00% / 59.09% | 2.050 / 1.909 |
|  | C28 | 49 / 64 | 46.94% / 43.75% | 0.837 / 0.719 |
| Recommended, not attended | C27 | 9,181 / 13,031 | 34.23% / 28.14% | 0.592 / 0.468 |
|  | C28 | 9,297 / 13,126 | 41.91% / 34.92% | 0.823 / 0.649 |
| Not recommended, attended | C27 | 9 / 7 | 33.33% / 28.57% | 0.333 / 0.286 |
|  | C28 | 46 / 31 | 13.04% / 3.23% | 0.152 / 0.065 |
| Not recommended, not attended | C27 | 17,743 / 13,893 | 6.68% / 4.76% | 0.078 / 0.052 |
|  | C28 | 18,303 / 14,474 | 8.65% / 6.19% | 0.104 / 0.072 |

| Test: recommended not attended minus not recommended attended | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +0.90 pts (passes) | -0.43 pts (fails) | -1.33 pts |
|  | C28 | +28.86 pts (passes) | +31.70 pts (passes) | +2.83 pts |

**d) Optimizer doctors (fixed group removed) and capped list**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Optimizer doctors with 1+ invitations, attended (conv.) | C27 | 8 (50.00%) | 2 (50.00%) | -6 |
|  | C28 | 18 (27.78%) | 16 (43.75%) | -2 |
| Optimizer doctors with 1+ invitations, not attended (conv.) | C27 | 4,430 (18.22%) | 3,472 (9.62%) | -958 |
|  | C28 | 4,569 (25.65%) | 3,610 (13.93%) | -959 |
| Optimizer doctors writing rate, 0 / 1 invitations | C27 | 6.7% / 18.3% | 4.8% / 9.6% | |
|  | C28 | 8.7% / 25.7% | 6.2% / 14.1% | |
| Capped list (top 35 per territory): doctors / NBRx | C27 | 8,335 / 5,286 | 10,887 / 5,738 | +2,552 / +452 |
|  | C28 | 8,424 / 7,358 | 10,936 / 7,949 | +2,512 / +591 |

**What it means**

* **Doubling the fixed group adds about 4,000 invitations (+42%) and +666 / +875 NBRx (+11-12%)**, but NBRx per invitation falls (0.581 to 0.456; 0.802 to 0.629), because the extra doctors write less than the first 5,000.
* **The NBRx gain equals the NBRx that left Group 1** (666 / 875).
* **The test cannot be read:** only 7-64 doctors in each attended group, so the result jumps between -0.43 and +31.70 points.
* **The optimizer doctors are now a weaker group** (9.6% / 14.1% writing rate, earlier 18.3% / 25.7%), because the strongest of them moved into the fixed group.

### 3.2 New writers

**a) Plan size and results of the recommended doctors (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Selection rule | C27 / C28 | Optimizer, 20% national | Optimizer, 20% national | |
| Recommended invitations | C27 | 13,252 | 13,252 | +0 (+0.0%) |
|  | C28 | 13,816 | 13,816 | +0 (+0.0%) |
| Doctors with 1+ invitations (grid) | C27 | 13,181 | 13,181 | +0 (+0.0%) |
|  | C28 | 13,811 | 13,811 | +0 (+0.0%) |
| **Doctors who wrote** | C27 | 696 | 696 | +0 (+0.0%) |
|  | C28 | 852 | 852 | +0 (+0.0%) |
| Total Actual NBRx | C27 | 828 | 828 | +0 (+0.0%) |
|  | C28 | 1,060 | 1,060 | +0 (+0.0%) |
| Conversion Rate | C27 | 5.28% | 5.28% | +0.00 pts |
|  | C28 | 6.17% | 6.17% | +0.00 pts |
| NBRx per recommended invitation | C27 | 0.062 | 0.062 | +0.000 |
|  | C28 | 0.077 | 0.077 | +0.000 |

**b) The test: recommended vs attended**

| Group | Cohort | Doctors (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, attended | C27 | 21 / 21 | 23.81% / 23.81% | 0.429 / 0.429 |
|  | C28 | 50 / 50 | 10.00% / 10.00% | 0.120 / 0.120 |
| Recommended, not attended | C27 | 13,160 / 13,160 | 5.25% / 5.25% | 0.062 / 0.062 |
|  | C28 | 13,761 / 13,761 | 6.16% / 6.16% | 0.077 / 0.077 |
| Not recommended, attended | C27 | 46 / 46 | 4.35% / 4.35% | 0.043 / 0.043 |
|  | C28 | 77 / 77 | 2.60% / 2.60% | 0.026 / 0.026 |
| Not recommended, not attended | C27 | 52,880 / 52,880 | 1.23% / 1.23% | 0.013 / 0.013 |
|  | C28 | 55,179 / 55,179 | 1.36% / 1.36% | 0.015 / 0.015 |

| Test: recommended not attended minus not recommended attended | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +0.90 pts (passes) | +0.90 pts (passes) | +0.00 pts |
|  | C28 | +3.56 pts (passes) | +3.56 pts (passes) | +0.00 pts |

**c) Writer type on the list (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Reactivated share (doctors) | C27 | 57% | 57% | +0 pts |
|  | C28 | 58% | 58% | +0 pts |
| Conversion, reactivated vs brand new | C27 | 5.36% vs 5.18% | 5.36% vs 5.18% | |
|  | C28 | 6.64% vs 5.52% | 6.64% vs 5.52% | |

**What it means**

* **No change:** the new-writer rule (optimizer, 20% national) is the same in both runs, so the list and every number are identical.
* On the list, doctors start writing about 4x as often as off it (5.28% vs 1.23% in C27; 6.17% vs 1.36% in C28).

### 3.3 Full plan (existing + new writers, Group 2)

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Doctors on the plan | C27 | 22,382 | 26,234 | +3,852 (+17.2%) |
|  | C28 | 23,157 | 27,001 | +3,844 (+16.6%) |
| Recommended invitations | C27 | 22,690 | 26,726 | +4,036 (+17.8%) |
|  | C28 | 23,403 | 27,442 | +4,039 (+17.3%) |
| Doctors on the plan who wrote | C27 | 3,851 | 4,376 | +525 (+13.6%) |
|  | C28 | 4,771 | 5,464 | +693 (+14.5%) |
| NBRx of doctors on the plan | C27 | 6,307 | 6,973 | +666 (+10.6%) |
|  | C28 | 8,749 | 9,624 | +875 (+10.0%) |

All extra invitations (+4,036 / +4,039) go to existing writers, because the new-writer list does not change. The extra NBRx (+666 / +875) all comes from existing writers.

## 4. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.1 universe, model data (`FEATURE_DATA`) | 294,726 | 294,726 | |
| 2-3 | Speaker program scenarios, 2 per doctor (01), and predicted NBRx + HCP value (02) | 294,726 (589,452 rows) | 294,726 (589,452 rows) | 0 |
| 4 | Split by `IS_EXISTING_WRITER` | Existing 29,471 / New 265,255 | Existing 30,354 / New 264,372 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,162 | 29,975 | 309 / 379 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 26,954 (26,953 BH_ID), 467 territories | 27,696 (27,695 BH_ID), 467 territories | 2,208 / 2,279 dropped: all territories off roster |
| E3 | **Fixed top 10K at 1 invitation** (top 10,000 rows by predicted NBRx) | **9,579 BH_ID (10,000 rows)** | **9,564 BH_ID (10,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 17,374 | 18,131 | Split, 9,579 + 17,374 = 26,953 |
| E5 | After the optimizer (03_02) | 26,953 BH_ID: 0 invitations 13,900, 1 invitation 13,053; 13,474 invitations | 27,695: 0 invitations 14,505, 1 invitation 13,190; 13,626 invitations | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 26,953 | 27,695 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 10,887 (11,114 rows, 5,738 NBRx) | 10,936 (11,161 rows, 7,949 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 74,309 | 77,332 | 190,946 / 187,040 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 73,075 | 76,100 | 1,234 / 1,232 dropped: no territory |
| N3 | Core pharma roster (04_01) | 66,264 (66,256 BH_ID), 467 territories | 69,084 (69,078 BH_ID), 467 territories | 6,811 / 7,016 dropped: all territories off roster |
| N4 | Optimizer picks 20% of candidates (national budget, no territory limit) (04_02) | 66,256 BH_ID: 0 invitations 53,004, 1 invitation 13,252 (13,252 invitations) | 69,078: 0 invitations 55,262, 1 invitation 13,816 (13,816 invitations) | 0 |
| N6 | New-writer grid, 1+ invitations | 13,181 | 13,811 | 71 / 5 dropped: Rx-table NBRx in the lookback |
| N6' | New-writer grid, 0 invitations | 52,926 | 55,256 | 78 / 6 dropped, same reason |

## 5. Insights (latest run)

* **The fixed top 10K drive the existing-writer result.** They are 36% / 35% of existing writers but write 84% / 83% of existing-writer NBRx (5,743 of 6,871; 7,963 of 9,605). Their conversion rate is 34.92% / 42.89%.
* **Optimizer doctors by recommended invitations (0 / 1):** writing rate 4.8% / 9.6% (C27) and 6.2% / 14.1% (C28).
* **Existing-writer test** (recommended not attended minus not recommended attended): -0.43 / +31.70 points. The attended groups are tiny (a few dozen doctors), so this test cannot be read for speaker programs.
* **0-invitation existing writers:** 663 / 897 of them wrote, 726 / 1,041 NBRx (10.6% / 10.8% of existing-writer NBRx).
* **New writers:** Group 2 converts at 5.28% / 6.17% against 1.23% / 1.36% for Group 1, and writes 54% / 56% of all new-writer NBRx. Test: +0.90 / +3.56 points (passes).
* **Reactivated vs brand new on the list:** 5.36% vs 5.18% (C27), 6.64% vs 5.52% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the invitations caused it.

## 6. Checks run

* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (26,953 / 27,695).
* High Prescriber rows only have 1 recommended invitation, and their doctors = the fixed group (9,579 / 9,564 BH_IDs, 10,000 rows each).
* E3 + E4 = E2 (9,579 + 17,374 = 26,953; 9,564 + 18,131 = 27,695).
* Optimizer picks = exactly 20% of the other existing writers (3,474 of 17,374; 3,626 of 18,131) and of the new-writer candidates (13,252 of 66,256; 13,816 of 69,078); every doctor gets at most 1 invitation.
* New-writer grid = optimizer output minus the 149 / 11 candidates with Rx-table NBRx in the lookback (66,256 - 149 = 66,107; 69,078 - 11 = 69,067), the same rule as in F2F.
* New-writer grid: reactivated + brand new = All in every row.
* All tables in this file were recomputed from the OUT tables on 18 Dec 2026.
