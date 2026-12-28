# Speaker program plan backtest with actual NBRx from the target variable, NBA 3.0 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.0 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 10,000). Each version uses its own model. The NBA 3.1 counterpart is `12_Optimization_Shared/speaker_programs_optimization_results.md` (run 1018381227174448). The previous version of this file is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 576894356004848, run 383901451022715 (18 Dec 2026, 10:43-11:09 UTC, all 18 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_tv, `CHANNEL` speaker, `TOP_FIXED_EXISTING_WRITERS` 10000, `NW_SELECTION` optimizer, territory limits and budgets empty (national budget int(0.2 x doctors) for the other existing writers and for new writers), `SAMPLE` nba_3_0, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.0 target variable `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/target_variable_nba_3_0.parquet` (notebook `HCP_Target_Variable_NBA_3_0`), filtered on `cohort_id`. Total in the target: 10,050 (C27), 11,124 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,328 (C28) doctors; 26,953 / 27,676 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Attended | Attended a Kerendia speaker program in the prediction month (`CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM`), `CALL_FLAG` = Called (attended) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 invitation each) | 10,000 rows (9,622 BH_IDs) | 10,000 rows (9,601 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,676 |
| Recommended invitations, existing writers | 13,466 | 13,615 |
| Recommended invitations, new writers | 3,294 (3,294 BH_IDs) | 3,113 (3,113 BH_IDs) |
| Max optimizer invitations per territory, existing writers (excl. fixed top) | 26 | 33 |
| Max new-writer invitations per territory | 34 | 31 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,576 = 7,576 | 8,522 = 8,522 |

Optimizer invitations for existing writers outside the fixed top: 3,466 (C27) / 3,615 (C28), at most 26 / 33 per territory (no territory limit; national budget). New writers: national 20% of candidates, no territory limit. The NBA 3.0 new-writer candidate pool is much smaller than in NBA 3.1 (16,474 / 15,565 BH_IDs vs 66,256 / 69,078), so 3,294 / 3,113 new writers are invited vs 13,252 / 13,816 in NBA 3.1; this was the same in the previous 3.0 run. The fixed top rows all have exactly 1 invitation. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended invitations; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 4 | 1 | 1 | 0.250 | 25.00% |
| NOT ATTENDED | 13,861 | 887 | 1,090 | 0.079 | 6.40% |
| **Total** | **13,865** | **888** | **1,091** | **0.079** | **6.40%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 25 | 15 | 50 | 2.000 | 60.00% |
| NOT ATTENDED | 13,063 | 3,747 | 6,435 | 0.493 | 28.68% |
| **Total** | **13,088** | **3,762** | **6,485** | **0.495** | **28.74%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | ATTENDED | 18 | 11 | 45 | 2.500 | 61.11% |
| Fixed top | NOT ATTENDED | 9,604 | 3,434 | 6,041 | 0.629 | 35.76% |
| Optimizer | ATTENDED | 7 | 4 | 5 | 0.714 | 57.14% |
| Optimizer | NOT ATTENDED | 3,459 | 313 | 394 | 0.114 | 9.05% |

### C28

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 32 | 2 | 2 | 0.062 | 6.25% |
| NOT ATTENDED | 14,428 | 962 | 1,135 | 0.079 | 6.67% |
| **Total** | **14,460** | **964** | **1,137** | **0.079** | **6.67%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 62 | 25 | 43 | 0.694 | 40.32% |
| NOT ATTENDED | 13,154 | 4,110 | 7,342 | 0.558 | 31.25% |
| **Total** | **13,216** | **4,135** | **7,385** | **0.559** | **31.29%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | ATTENDED | 47 | 21 | 39 | 0.830 | 44.68% |
| Fixed top | NOT ATTENDED | 9,554 | 3,710 | 6,836 | 0.716 | 38.83% |
| Optimizer | ATTENDED | 15 | 4 | 4 | 0.267 | 26.67% |
| Optimizer | NOT ATTENDED | 3,600 | 400 | 506 | 0.141 | 11.11% |

## 2. New writers (0 and 1+ recommended invitations, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 10 | 2 | 2 | 0.200 | 20.00% |
| All new writers | NOT ATTENDED | 13,170 | 459 | 528 | 0.040 | 3.49% |
| **All new writers** | **Total** | **13,180** | **461** | **530** | **0.040** | **3.50%** |
| Reactivated | ATTENDED | 9 | 2 | 2 | 0.222 | 22.22% |
| Reactivated | NOT ATTENDED | 9,732 | 348 | 405 | 0.042 | 3.58% |
| **Reactivated** | **Total** | **9,741** | **350** | **407** | **0.042** | **3.59%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,438 | 111 | 123 | 0.036 | 3.23% |
| **Brand new** | **Total** | **3,439** | **111** | **123** | **0.036** | **3.23%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 4 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,290 | 190 | 225 | 0.068 | 5.78% |
| **All new writers** | **Total** | **3,294** | **190** | **225** | **0.068** | **5.77%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,550 | 160 | 189 | 0.074 | 6.27% |
| **Reactivated** | **Total** | **2,553** | **160** | **189** | **0.074** | **6.27%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 740 | 30 | 36 | 0.049 | 4.05% |
| **Brand new** | **Total** | **741** | **30** | **36** | **0.049** | **4.05%** |

### C28

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 28 | 5 | 5 | 0.179 | 17.86% |
| All new writers | NOT ATTENDED | 12,424 | 454 | 533 | 0.043 | 3.65% |
| **All new writers** | **Total** | **12,452** | **459** | **538** | **0.043** | **3.69%** |
| Reactivated | ATTENDED | 22 | 5 | 5 | 0.227 | 22.73% |
| Reactivated | NOT ATTENDED | 9,303 | 364 | 421 | 0.045 | 3.91% |
| **Reactivated** | **Total** | **9,325** | **369** | **426** | **0.046** | **3.96%** |
| Brand new | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,121 | 90 | 112 | 0.036 | 2.88% |
| **Brand new** | **Total** | **3,127** | **90** | **112** | **0.036** | **2.88%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,107 | 182 | 224 | 0.072 | 5.86% |
| **All new writers** | **Total** | **3,113** | **182** | **224** | **0.072** | **5.85%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,400 | 134 | 157 | 0.065 | 5.58% |
| **Reactivated** | **Total** | **2,403** | **134** | **157** | **0.065** | **5.58%** |
| Brand new | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 707 | 48 | 67 | 0.095 | 6.79% |
| **Brand new** | **Total** | **710** | **48** | **67** | **0.094** | **6.76%** |

## 3. Change vs the previous version

Previous = previous NBA 3.0 best_v1 run 406932231317324 (same settings; output folder `lgb_tweedie_f583_best_v1/`, kept), with NBRx and existing writers from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 27,123 | 26,953 | -170 (-0.6%) |
| Existing-writer actual NBRx (all) | C27 | 6,877 | 7,576 | +699 (+10.2%) |
| Group 2 existing writers (HCPs) | C27 | 13,122 | 13,088 | -34 (-0.3%) |
| Group 2 HCPs who wrote | C27 | 3,539 | 3,762 | +223 (+6.3%) |
| **Group 2 actual NBRx** | C27 | 5,887 | 6,485 | **+598 (+10.2%)** |
| Group 2 conversion rate | C27 | 26.97% | 28.74% | +1.77 pts |
| New writers with 1+ invitations (HCPs / wrote / NBRx) | C27 | 3,274 / 172 / 201 | 3,294 / 190 / 225 | NBRx +24 (+11.9%) |
| Existing writers in the plan | C28 | 27,619 | 27,676 | +57 (+0.2%) |
| Existing-writer actual NBRx (all) | C28 | 9,592 | 8,522 | -1,070 (-11.2%) |
| Group 2 existing writers (HCPs) | C28 | 13,204 | 13,216 | +12 (+0.1%) |
| Group 2 HCPs who wrote | C28 | 4,434 | 4,135 | -299 (-6.7%) |
| **Group 2 actual NBRx** | C28 | 8,307 | 7,385 | **-922 (-11.1%)** |
| Group 2 conversion rate | C28 | 33.58% | 31.29% | -2.29 pts |
| New writers with 1+ invitations (HCPs / wrote / NBRx) | C28 | 3,121 / 214 / 263 | 3,113 / 182 / 224 | NBRx -39 (-14.8%) |

The rules are the same as before. The existing-writer population now comes from the 3.0 target flag (26,953 / 27,676 in the plan vs 27,123 / 27,619 with the V7 lookback rule), and actual NBRx comes from the 3.0 target variable: 7,576 vs 6,877 in C27 and 8,522 vs 9,592 in C28 for existing writers.

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# Speaker program plan backtest with actual NBRx, existing writers uncapped (C27 and C28): NBA 3.0 model with the NBA 3.1 best_v1 settings

*Written:* 17 Dec 2026; **updated 18 Dec 2026 with the rerun on the NBA 3.1 best_v1 settings**. **NBA 3.0 Speaker program results with the best_v1 settings** (fixed top 10,000 rows, optimizer picks 20% of the other existing writers and 20% of new-writer candidates, national budget, no territory limit). These are the same settings as the 3.1 best_v1 run, so section 5 is a like-for-like model comparison. Sections 1-4 follow the layout of the 3.1 file `12_Optimization_Shared/speaker_programs_optimization_results.md`. Section 6 compares with the previous version of this file (NBA 3.0 rules, fixed top 5,000). The separate file `speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md` (this folder) still describes the 3.0-rules run.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 576894356004848 (`NBA 3.0 Speaker programs optimization c27 c28 (3.0 rules)`), run 406932231317324 (18 Dec 2026, 08:01-08:26 UTC, all 18 tasks SUCCESS), all parameters passed explicitly. Previous run with the 3.0 rules: 226955196383253 (17 Dec 2026) |
| Steps | Per cohort: `14_Speaker_Programs_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and scikit-learn 1.7.2; logged with 1.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` speaker, scenarios 0/1, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 10000, `NW_SELECTION` optimizer, territory limits and budgets empty (same as 3.1 best_v1 run 143295590056987); national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| HCP universe | NBA 3.0 selected-features snapshot per cohort, exact duplicates removed: 230,127 doctors (C27), 231,412 (C28). Existing writer = Kerendia NBRx in the V7 Rx table in the 12 lookback months |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Attended | Attended a Kerendia speaker program in the prediction month (`CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM`, ATND = ATTENDED; 475 doctors in Sep, 720 in Oct nationally). Shown as `CALL_FLAG` = Called (attended) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_best_v1/<c27/c28>/` ("OUT"; the 3.0-rules outputs stay in `lgb_tweedie_f583_rules_3_0/`). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 10K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended invitations: 0 / 1) x `CALL_FLAG` (Called = attended). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended invitations; Group 2 = 1 or more recommended invitations, which includes the fixed top 10K (1 invitation each).

### C27

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 4 | 1 | 1 | 0.250 | 25.00% |
| NOT ATTENDED | 13,997 | 809 | 989 | 0.071 | 5.78% |
| **Total** | **14,001** | **810** | **990** | **0.071** | **5.79%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 25 | 14 | 43 | 1.720 | 56.00% |
| NOT ATTENDED | 13,097 | 3,525 | 5,844 | 0.446 | 26.91% |
| **Total** | **13,122** | **3,539** | **5,887** | **0.449** | **26.97%** |

### C28

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 32 | 2 | 2 | 0.062 | 6.25% |
| NOT ATTENDED | 14,383 | 1,065 | 1,283 | 0.089 | 7.40% |
| **Total** | **14,415** | **1,067** | **1,285** | **0.089** | **7.40%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 62 | 27 | 46 | 0.742 | 43.55% |
| NOT ATTENDED | 13,142 | 4,407 | 8,261 | 0.629 | 33.53% |
| **Total** | **13,204** | **4,434** | **8,307** | **0.629** | **33.58%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** doctors (9,622 BH_IDs in C27, 9,601 in C28; 10,000 HCP x territory rows each). They convert at 33.67% (C27) and 41.59% (C28) and write 80% / 81% of all existing-writer NBRx (5,520 of 6,877; 7,744 of 9,592). Group 2 for **optimizer doctors only** (fixed top 10K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 10K, separately for attended and not attended. C27: 25 - 18 = 7 attended and 13,097 - 9,604 = 3,493 not attended. C28: 62 - 47 = 15 attended and 13,142 - 9,554 = 3,588 not attended. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | ATTENDED | 7 | 3 | 4 | 0.571 | 42.86% |
| C27 | NOT ATTENDED | 3,493 | 296 | 363 | 0.104 | 8.47% |
| C28 | ATTENDED | 15 | 4 | 4 | 0.267 | 26.67% |
| C28 | NOT ATTENDED | 3,588 | 437 | 559 | 0.156 | 12.18% |

**Writer-type columns for existing writers.** In the 3.0 data the existing-writer flag itself comes from V7 NBRx in the lookback, so `PREDICTED_NEW_WRITER` = 0 in both cohorts and the new / reactivated / brand-new rates are empty (null).

### A note on invitation fill (why 3.0 uses about as many invitations as 3.1 with the same settings)

Speaker programs use a national budget (20% of the other doctors, no territory limit), so the number of invitations is set by the rule, not by the model: with the best_v1 settings 3.0 recommends 13,500 / 13,603 existing-writer invitations (10,000 fixed + 3,500 / 3,603) and NBA 3.1 best_v1 13,474 / 13,626 (10,000 + 3,474 / 3,626). The small difference comes from the different number of optimizer doctors (3.0: 17,501 / 18,018; 3.1: 17,374 / 18,131). Compare the two models on NBRx per invitation.

Source: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `other_counterfactual_hcp_df_only_existing_writers` for this run and for the 3.1 best_v1 run (`speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/`).

## 2. New writers (0 and 1+ recommended invitations, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer, 16,372 (C27) / 15,606 (C28) (3.0 new writers with predicted NBRx > 0.01, aligned to a roster territory). Group 2 = the 20% picked by the optimizer. One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 10 | 2 | 2 | 0.200 | 20.00% |
| All new writers | NOT ATTENDED | 13,088 | 413 | 467 | 0.036 | 3.16% |
| **All new writers** | **Total** | **13,098** | **415** | **469** | **0.036** | **3.17%** |
| Reactivated | ATTENDED | 9 | 2 | 2 | 0.222 | 22.22% |
| Reactivated | NOT ATTENDED | 9,652 | 309 | 353 | 0.037 | 3.20% |
| **Reactivated** | **Total** | **9,661** | **311** | **355** | **0.037** | **3.22%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,436 | 104 | 114 | 0.033 | 3.03% |
| **Brand new** | **Total** | **3,437** | **104** | **114** | **0.033** | **3.03%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 4 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,270 | 172 | 201 | 0.061 | 5.26% |
| **All new writers** | **Total** | **3,274** | **172** | **201** | **0.061** | **5.25%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,528 | 144 | 169 | 0.067 | 5.70% |
| **Reactivated** | **Total** | **2,531** | **144** | **169** | **0.067** | **5.69%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 742 | 28 | 32 | 0.043 | 3.77% |
| **Brand new** | **Total** | **743** | **28** | **32** | **0.043** | **3.77%** |

### C28

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 28 | 5 | 5 | 0.179 | 17.86% |
| All new writers | NOT ATTENDED | 12,457 | 530 | 625 | 0.050 | 4.25% |
| **All new writers** | **Total** | **12,485** | **535** | **630** | **0.050** | **4.29%** |
| Reactivated | ATTENDED | 22 | 5 | 5 | 0.227 | 22.73% |
| Reactivated | NOT ATTENDED | 9,333 | 424 | 495 | 0.053 | 4.54% |
| **Reactivated** | **Total** | **9,355** | **429** | **500** | **0.053** | **4.59%** |
| Brand new | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,124 | 106 | 130 | 0.042 | 3.39% |
| **Brand new** | **Total** | **3,130** | **106** | **130** | **0.042** | **3.39%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,115 | 214 | 263 | 0.084 | 6.87% |
| **All new writers** | **Total** | **3,121** | **214** | **263** | **0.084** | **6.86%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,411 | 162 | 190 | 0.079 | 6.72% |
| **Reactivated** | **Total** | **2,414** | **162** | **190** | **0.079** | **6.71%** |
| Brand new | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 704 | 52 | 73 | 0.104 | 7.39% |
| **Brand new** | **Total** | **707** | **52** | **73** | **0.103** | **7.36%** |

**Notes on the new-writer tables**

* Attended vs not attended: in Group 2, attended doctors convert at 0.00% vs 5.26% in C27 and 0.00% vs 6.87% in C28. In Group 1: 20.00% vs 3.16% and 17.86% vs 4.25%.
* The new-writer tables are identical to the 3.0-rules run: the new-writer rule (optimizer, 20% national budget) is the same in both settings, and the result is deterministic.

## 3. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.0 universe (selected-features snapshot, duplicates removed) | 230,127 | 231,412 | |
| 2-3 | Speaker program scenarios, 2 per doctor (01), and predicted NBRx + HCP value (02) | 230,127 (460,254 rows) | 231,412 (462,824 rows) | 0 |
| 4 | Split by `WRITER_GROUP` (V7 Kerendia NBRx in the 12 lookback months) | Existing 29,667 / New 200,460 | Existing 30,284 / New 201,128 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,347 | 29,892 | 320 / 392 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID), 467 territories | 27,620 (27,619 BH_ID), 467 territories | 2,223 / 2,272 dropped: all territories off roster |
| E3 | **Fixed top 10K at 1 invitation** (top 10,000 rows by predicted NBRx) | **9,622 BH_ID (10,000 rows)** | **9,601 BH_ID (10,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 17,501 (17,916 rows) | 18,018 (18,416 rows) | Split, 9,622 + 17,501 = 27,123; 9,601 + 18,018 = 27,619 |
| E5 | After the optimizer (03_02), 20% picked | 27,123 BH_ID: 0 invitations 14,001, 1 invitation 13,122; 13,500 invitations | 27,619: 0 invitations 14,415, 1 invitation 13,204; 13,603 invitations | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 27,123 | 27,619 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 11,224 (11,452 rows, 5,530 NBRx) | 11,200 (11,428 rows, 7,746 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 18,545 | 17,705 | 181,915 / 183,423 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 18,113 | 17,263 | 432 / 442 dropped: no territory |
| N3 | Core pharma roster (04_01) | 16,372 (16,372 BH_ID), 467 territories | 15,608 (15,606 BH_ID), 467 territories | 1,741 / 1,655 dropped: all territories off roster |
| N4 | Optimizer picks 20% of candidates (national budget, no territory limit) (04_02) | 16,372 BH_ID: 0 invitations 13,098, 1 invitation 3,274 (3,274 invitations) | 15,606: 0 invitations 12,485, 1 invitation 3,121 (3,121 invitations) | 0 |
| N6 | New-writer grid, 1+ invitations | 3,274 | 3,121 | 0 / 0 dropped |
| N6' | New-writer grid, 0 invitations | 13,098 | 12,485 | 0 / 0 dropped |

## 4. Insights

* **The fixed top 10K drive the existing-writer result.** They are 35% / 35% of existing writers (9,622 of 27,123; 9,601 of 27,619) but write 80% / 81% of existing-writer NBRx (5,520 of 6,877; 7,744 of 9,592). Their conversion rate is 33.67% / 41.59%.
* **Optimizer doctors by recommended invitations (0 / 1):** writing rate 5.8% / 8.5% (C27) and 7.4% / 12.2% (C28).
* **Existing-writer test** (recommended not attended minus not recommended attended): +1.91 / +27.28 points. The attended groups are tiny (4 and 32 doctors in Group 1), so this test cannot be read for speaker programs.
* **0-invitation existing writers:** 810 / 1,067 of them wrote, 990 / 1,285 NBRx (14.4% / 13.4% of existing-writer NBRx).
* **New writers:** Group 2 converts at 5.25% / 6.86% against 3.17% / 4.29% for Group 1, and writes 30% / 29% of all new-writer NBRx. Test: -14.74 / -10.99 points (fails in both months).
* **Reactivated vs brand new on the list:** 5.69% vs 3.77% (C27), 6.71% vs 7.36% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the invitations caused it.

## 5. Comparison with NBA 3.1 best_v1

NBA 3.0 with the best_v1 settings (this file, run 406932231317324) against NBA 3.1 with the same best_v1 settings (`12_Optimization_Shared/speaker_programs_optimization_results.md`, run 143295590056987). **The settings are the same, so the difference is the model** (and its HCP universe: 230K / 231K doctors in 3.0, 295K in 3.1). Group 2 = doctors with 1+ recommended invitations; difference = 3.0 - 3.1:

| Metric | Cohort | NBA 3.0 (best_v1) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,887 | 6,145 | -258 (-4.2%) |
|  | C28 | 8,307 | 8,564 | -257 (-3.0%) |
| Existing writers: invitations | C27 | 13,500 | 13,474 | +26 (+0.2%) |
|  | C28 | 13,603 | 13,626 | -23 (-0.2%) |
| New writers: doctors who wrote | C27 | 172 | 696 | -524 |
|  | C28 | 214 | 852 | -638 |
| New writers: NBRx | C27 | 201 | 828 | -627 |
|  | C28 | 263 | 1,060 | -797 |
| New writers: invitations | C27 | 3,274 | 13,252 | -9,978 |
|  | C28 | 3,121 | 13,816 | -10,695 |
| **Full plan: NBRx of doctors on the plan** | C27 | 6,088 | 6,973 | -885 (-12.7%) |
|  | C28 | 8,570 | 9,624 | -1,054 (-11.0%) |
| Full plan: invitations | C27 | 16,774 | 26,726 | -9,952 (-37.2%) |
|  | C28 | 16,724 | 27,442 | -10,718 (-39.1%) |
| Existing writers: test (rec. not attended minus not rec. attended) | C27 | +1.91 pts (passes) | -0.43 pts (fails) | +2.34 pts |
|  | C28 | +27.28 pts (passes) | +31.70 pts (passes) | -4.42 pts |
| New writers: test | C27 | -14.74 pts (fails) | +0.90 pts (passes) | -15.64 pts |
|  | C28 | -10.99 pts (fails) | +3.56 pts (passes) | -14.55 pts |
| Full plan: NBRx per recommended invitation | C27 | 0.363 | 0.261 | +0.102 |
|  | C28 | 0.512 | 0.351 | +0.161 |

* **Existing writers: 3.1 is ahead by a small margin.** -258 / -257 NBRx (-4% / -3%) for 3.0 with the same invitations. The 1,080-1,440 gap in the earlier comparison (3.0 rules vs best_v1) came mostly from the fixed top 10K.
* **New writers: 3.1 is clearly better.** The same 20% rule gives a list 4x larger in 3.1 (13,252 / 13,816 vs 3,274 / 3,121 invitations), because 3.1 has many more candidates above the 0.01 threshold, and it catches 696 / 852 new prescribers vs 172 / 214.
* **Full plan:** 3.1 gets about 900-1,050 more NBRx but with about 60% more invitations; per invitation 3.0 is higher (0.363 vs 0.261; 0.512 vs 0.351), because 3.0 has a much shorter new-writer list.
* **The attendance tests cannot be read:** only a few dozen doctors attended in each group.

### For reference: both models with the 3.0 rules

This comparison uses the previous version of this file (NBA 3.0 with the 3.0 rules, run 226955196383253) and NBA 3.1 round_B with the same 3.0 rules (`12_Optimization_Shared/Speaker_programs_results_lgb_tweedie_round_B_c27_c28.md`, 16 Dec 2026), so it is also a model-only comparison, under the 3.0 rules.

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 round_B | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,065 | 5,479 | -414 (-7.6%) |
|  | C28 | 7,128 | 7,689 | -561 (-7.3%) |
| Existing writers: invitations | C27 | 9,465 | 9,438 | +27 (+0.3%) |
|  | C28 | 9,565 | 9,587 | -22 (-0.2%) |
| New writers: doctors who wrote | C27 | 172 | 696 | -524 |
|  | C28 | 214 | 852 | -638 |
| New writers: NBRx | C27 | 201 | 828 | -627 |
|  | C28 | 263 | 1,060 | -797 |
| New writers: invitations | C27 | 3,274 | 13,252 | -9,978 |
|  | C28 | 3,121 | 13,816 | -10,695 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,266 | 6,307 | -1,041 (-16.5%) |
|  | C28 | 7,391 | 8,749 | -1,358 (-15.5%) |
| Full plan: invitations | C27 | 12,739 | 22,690 | -9,951 (-43.9%) |
|  | C28 | 12,686 | 23,403 | -10,717 (-45.8%) |
| Existing writers: test (rec. not attended minus not rec. attended) | C27 | +11.10 pts (passes) | +0.90 pts (passes) | +10.20 pts |
|  | C28 | +21.97 pts (passes) | +28.86 pts (passes) | -6.89 pts |
| New writers: test | C27 | -14.74 pts (fails) | +0.90 pts (passes) | -15.64 pts |
|  | C28 | -10.99 pts (fails) | +3.56 pts (passes) | -14.54 pts |
| Full plan: NBRx per recommended invitation | C27 | 0.413 | 0.278 | +0.135 |
|  | C28 | 0.583 | 0.374 | +0.209 |

* **With the 3.0 rules, 3.1 gets +414 / +561 existing-writer NBRx for about the same invitations.**
* Under both settings the existing-writer gap is a few hundred NBRx; the new-writer gap comes from the size of the 3.1 candidate list.

## 6. Change vs the previous version of this file (NBA 3.0 rules)

Same NBA 3.0 model and universe; only the fixed group changes (top 5,000 rows in the 3.0 rules, top 10,000 in best_v1). Previous run 226955196383253, outputs in `lgb_tweedie_f583_rules_3_0/`.

| Metric | Cohort | 3.0 rules | best_v1 | Change |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,065 | 5,887 | +822 |
|  | C28 | 7,128 | 8,307 | +1,179 |
| Existing writers: invitations | C27 | 9,465 | 13,500 | +4,035 |
|  | C28 | 9,565 | 13,603 | +4,038 |
| New writers: doctors who wrote / NBRx / invitations | C27 | 172 / 201 / 3,274 | 172 / 201 / 3,274 | no change |
|  | C28 | 214 / 263 / 3,121 | 214 / 263 / 3,121 | no change |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,266 | 6,088 | +822 |
|  | C28 | 7,391 | 8,570 | +1,179 |
| Full plan: invitations | C27 | 12,739 | 16,774 | +4,035 |
|  | C28 | 12,686 | 16,724 | +4,038 |
| Full plan: NBRx per recommended invitation | C27 | 0.413 | 0.363 | -0.050 |
|  | C28 | 0.583 | 0.512 | -0.071 |

* The extra 5,000 fixed rows add about 4,000 invitations and 820-1,180 NBRx; the optimizer share drops from 4,465 / 4,565 to 3,500 / 3,603 picks, because 20% is taken of a smaller remainder.

## 7. Checks run

* Run 406932231317324 job_parameters = the settings above (all passed explicitly, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 10000).
* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (27,123 / 27,619); Group 1 + Group 2 = 14,001 + 13,122 and 14,415 + 13,204.
* High Prescriber rows only have 1 recommended invitation, and their doctors = the fixed group (9,622 / 9,601 BH_IDs, 10,000 rows each).
* E3 + E4 = E2 (9,622 + 17,501 = 27,123; 9,601 + 18,018 = 27,619).
* Optimizer picks = 20% of the other existing writers (3,500 of 17,501; 3,603 of 18,018) and of the new-writer candidates (3,274 of 16,372; 3,121 of 15,606); every doctor gets at most 1 invitation.
* The new-writer grid keeps every candidate (16,372 / 15,606 = optimizer output): in 3.0 the new-writer flag itself means no V7 NBRx in the lookback.
* New-writer grid: reactivated + brand new = All in every row.
* Existing-writer NBRx in total is unchanged from the 3.0-rules run (6,877 / 9,592), as expected.
* All tables in this file were recomputed from the best_v1 OUT tables on 18 Dec 2026.
