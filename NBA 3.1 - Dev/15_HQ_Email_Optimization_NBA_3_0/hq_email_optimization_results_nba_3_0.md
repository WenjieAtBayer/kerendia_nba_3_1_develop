# HQ email plan backtest with actual NBRx from the target variable, NBA 3.0 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.0 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 10,000). Each version uses its own model. The NBA 3.1 counterpart is `12_Optimization_Shared/hq_email_optimization_results.md` (run 873230397126555). The previous version of this file is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 880161805935260, run 601262821253265 (18 Dec 2026, 10:43-11:15 UTC, all 18 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_tv, `CHANNEL` hq_email, `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 (existing-writer budget 20,000 from `CHANNEL_RULES`), `SAMPLE` nba_3_0, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.0 target variable `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/target_variable_nba_3_0.parquet` (notebook `HCP_Target_Variable_NBA_3_0`), filtered on `cohort_id`. Total in the target: 10,050 (C27), 11,124 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,328 (C28) doctors; 26,953 / 27,676 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Emailed | Got at least one HQ email in the prediction month, `CALL_FLAG` = Called (emailed) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 email each) | 10,000 rows (9,627 BH_IDs) | 10,000 rows (9,605 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,676 |
| Recommended emails, existing writers | 22,553 | 22,576 |
| Recommended emails, new writers | 5,060 (4,988 BH_IDs) | 5,035 (4,964 BH_IDs) |
| Max optimizer emails per territory, existing writers (excl. fixed top) | 28 | 28 |
| Max new-writer emails per territory | 11 | 11 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,576 = 7,576 | 8,522 = 8,522 |

Optimizer emails for existing writers outside the fixed top: 12,553 (C27) / 12,576 (C28), at most 28 / 28 per territory (limit: 28). New writers: top 11 per territory, budget 10,000 (not reached; the 11-per-territory limit binds, and some territories have fewer than 11 candidates). The fixed top rows all have exactly 1 email. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended emails; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 4,503 | 356 | 435 | 0.097 | 7.91% |
| NOT EMAILED | 5,920 | 387 | 457 | 0.077 | 6.54% |
| **Total** | **10,423** | **743** | **892** | **0.086** | **7.13%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,161 | 1,999 | 3,434 | 0.421 | 24.49% |
| NOT EMAILED | 8,369 | 1,908 | 3,250 | 0.388 | 22.80% |
| **Total** | **16,530** | **3,907** | **6,684** | **0.404** | **23.64%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | EMAILED | 5,082 | 1,788 | 3,170 | 0.624 | 35.18% |
| Fixed top | NOT EMAILED | 4,545 | 1,665 | 2,926 | 0.644 | 36.63% |
| Optimizer | EMAILED | 3,079 | 211 | 264 | 0.086 | 6.85% |
| Optimizer | NOT EMAILED | 3,824 | 243 | 324 | 0.085 | 6.35% |

### C28

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 6,359 | 466 | 553 | 0.087 | 7.33% |
| NOT EMAILED | 4,692 | 346 | 432 | 0.092 | 7.37% |
| **Total** | **11,051** | **812** | **985** | **0.089** | **7.35%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 9,916 | 2,626 | 4,762 | 0.480 | 26.48% |
| NOT EMAILED | 6,709 | 1,661 | 2,775 | 0.414 | 24.76% |
| **Total** | **16,625** | **4,287** | **7,537** | **0.453** | **25.79%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | EMAILED | 5,924 | 2,324 | 4,408 | 0.744 | 39.23% |
| Fixed top | NOT EMAILED | 3,681 | 1,412 | 2,479 | 0.673 | 38.36% |
| Optimizer | EMAILED | 3,992 | 302 | 354 | 0.089 | 7.57% |
| Optimizer | NOT EMAILED | 3,028 | 249 | 296 | 0.098 | 8.22% |

## 2. New writers (0 and 1+ recommended emails, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 3,055 | 113 | 141 | 0.046 | 3.70% |
| All new writers | NOT EMAILED | 4,169 | 135 | 148 | 0.036 | 3.24% |
| **All new writers** | **Total** | **7,224** | **248** | **289** | **0.040** | **3.43%** |
| Reactivated | EMAILED | 2,344 | 84 | 105 | 0.045 | 3.58% |
| Reactivated | NOT EMAILED | 2,864 | 88 | 99 | 0.035 | 3.07% |
| **Reactivated** | **Total** | **5,208** | **172** | **204** | **0.039** | **3.30%** |
| Brand new | EMAILED | 711 | 29 | 36 | 0.051 | 4.08% |
| Brand new | NOT EMAILED | 1,305 | 47 | 49 | 0.038 | 3.60% |
| **Brand new** | **Total** | **2,016** | **76** | **85** | **0.042** | **3.77%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,210 | 146 | 169 | 0.076 | 6.61% |
| All new writers | NOT EMAILED | 2,778 | 177 | 211 | 0.076 | 6.37% |
| **All new writers** | **Total** | **4,988** | **323** | **380** | **0.076** | **6.48%** |
| Reactivated | EMAILED | 1,928 | 131 | 151 | 0.078 | 6.79% |
| Reactivated | NOT EMAILED | 2,152 | 155 | 184 | 0.086 | 7.20% |
| **Reactivated** | **Total** | **4,080** | **286** | **335** | **0.082** | **7.01%** |
| Brand new | EMAILED | 282 | 15 | 18 | 0.064 | 5.32% |
| Brand new | NOT EMAILED | 626 | 22 | 27 | 0.043 | 3.51% |
| **Brand new** | **Total** | **908** | **37** | **45** | **0.050** | **4.07%** |

### C28

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 3,289 | 97 | 127 | 0.039 | 2.95% |
| All new writers | NOT EMAILED | 3,201 | 97 | 117 | 0.037 | 3.03% |
| **All new writers** | **Total** | **6,490** | **194** | **244** | **0.038** | **2.99%** |
| Reactivated | EMAILED | 2,379 | 68 | 81 | 0.034 | 2.86% |
| Reactivated | NOT EMAILED | 2,308 | 70 | 87 | 0.038 | 3.03% |
| **Reactivated** | **Total** | **4,687** | **138** | **168** | **0.036** | **2.94%** |
| Brand new | EMAILED | 910 | 29 | 46 | 0.051 | 3.19% |
| Brand new | NOT EMAILED | 893 | 27 | 30 | 0.034 | 3.02% |
| **Brand new** | **Total** | **1,803** | **56** | **76** | **0.042** | **3.11%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,758 | 202 | 243 | 0.088 | 7.32% |
| All new writers | NOT EMAILED | 2,206 | 155 | 175 | 0.079 | 7.03% |
| **All new writers** | **Total** | **4,964** | **357** | **418** | **0.084** | **7.19%** |
| Reactivated | EMAILED | 2,319 | 175 | 202 | 0.087 | 7.55% |
| Reactivated | NOT EMAILED | 1,759 | 121 | 137 | 0.078 | 6.88% |
| **Reactivated** | **Total** | **4,078** | **296** | **339** | **0.083** | **7.26%** |
| Brand new | EMAILED | 439 | 27 | 41 | 0.093 | 6.15% |
| Brand new | NOT EMAILED | 447 | 34 | 38 | 0.085 | 7.61% |
| **Brand new** | **Total** | **886** | **61** | **79** | **0.089** | **6.88%** |

## 3. Change vs the previous version

Previous = previous NBA 3.0 best_v1 run 485942637892076 (same settings; output folder `lgb_tweedie_f583_best_v1/`, kept), with NBRx and existing writers from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 27,123 | 26,953 | -170 (-0.6%) |
| Existing-writer actual NBRx (all) | C27 | 6,877 | 7,576 | +699 (+10.2%) |
| Group 2 existing writers (HCPs) | C27 | 16,528 | 16,530 | +2 (+0.0%) |
| Group 2 HCPs who wrote | C27 | 3,655 | 3,907 | +252 (+6.9%) |
| **Group 2 actual NBRx** | C27 | 6,038 | 6,684 | **+646 (+10.7%)** |
| Group 2 conversion rate | C27 | 22.11% | 23.64% | +1.52 pts |
| New writers with 1+ emails (HCPs / wrote / NBRx) | C27 | 4,985 / 297 / 345 | 4,988 / 323 / 380 | NBRx +35 (+10.1%) |
| Existing writers in the plan | C28 | 27,619 | 27,676 | +57 (+0.2%) |
| Existing-writer actual NBRx (all) | C28 | 9,592 | 8,522 | -1,070 (-11.2%) |
| Group 2 existing writers (HCPs) | C28 | 16,627 | 16,625 | -2 (-0.0%) |
| Group 2 HCPs who wrote | C28 | 4,610 | 4,287 | -323 (-7.0%) |
| **Group 2 actual NBRx** | C28 | 8,500 | 7,537 | **-963 (-11.3%)** |
| Group 2 conversion rate | C28 | 27.73% | 25.79% | -1.94 pts |
| New writers with 1+ emails (HCPs / wrote / NBRx) | C28 | 4,964 / 407 / 481 | 4,964 / 357 / 418 | NBRx -63 (-13.1%) |

The rules are the same as before. The existing-writer population now comes from the 3.0 target flag (26,953 / 27,676 in the plan vs 27,123 / 27,619 with the V7 lookback rule), and actual NBRx comes from the 3.0 target variable: 7,576 vs 6,877 in C27 and 8,522 vs 9,592 in C28 for existing writers.

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# HQ email plan backtest with actual NBRx, existing writers uncapped (C27 and C28): NBA 3.0 model with the NBA 3.1 best_v1 settings

*Written:* 17 Dec 2026; **updated 18 Dec 2026 with the rerun on the NBA 3.1 best_v1 settings**. **NBA 3.0 HQ email results with the best_v1 settings** (fixed top 10,000 rows at 1 email, up to 28 optimizer emails per territory and 20,000 in total for the other existing writers; new writers = top 11 per territory by predicted NBRx, 1 email each, up to 10,000 in total). These are the same settings as the 3.1 best_v1 run, so section 5 is a like-for-like model comparison. Sections 1-4 follow the layout of the 3.1 file `12_Optimization_Shared/hq_email_optimization_results.md`. Section 6 compares with the previous version of this file (NBA 3.0 rules). The separate file `hq_email_optimization_comparison_nba_3_0_vs_3_1.md` (this folder) still describes the 3.0-rules run.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 880161805935260 (`NBA 3.0 HQ email optimization c27 c28 (3.0 rules)`), run 485942637892076 (18 Dec 2026, 08:00-08:33 UTC, all 18 tasks SUCCESS), all parameters passed explicitly. Previous run with the 3.0 rules: 220741525238506 (17 Dec 2026) |
| Steps | Per cohort: `15_HQ_Email_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and scikit-learn 1.7.2; logged with 1.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` hq_email, scenarios 0/1/3/6, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000; existing-writer budget 20,000 from `CHANNEL_RULES` in `00_settings`; new-writer threshold 0.01. Same as 3.1 best_v1 run 664565266035964 |
| HCP universe | NBA 3.0 selected-features snapshot per cohort, exact duplicates removed: 230,127 doctors (C27), 231,412 (C28). Existing writer = Kerendia NBRx in the V7 Rx table in the 12 lookback months |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Emailed | Got at least one HQ email in the prediction month (same source as `HQ_email_results_lgb_tweedie_round_B_c27_c28.md`; 72,197 emails sent in Sep, 76,970 in Oct). Shown as `CALL_FLAG` = Called (emailed) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/nba_3_0/lgb_tweedie_f583_best_v1/<c27/c28>/` ("OUT"; the 3.0-rules outputs stay in `lgb_tweedie_f583_rules_3_0/`). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 10K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended emails: 0 / 1 / 3 / 6) x `CALL_FLAG` (Called = emailed). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended emails; Group 2 = 1 or more recommended emails, which includes the fixed top 10K (1 email each).

### C27

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 4,578 | 343 | 424 | 0.093 | 7.49% |
| NOT EMAILED | 6,017 | 351 | 415 | 0.069 | 5.83% |
| **Total** | **10,595** | **694** | **839** | **0.079** | **6.55%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,159 | 1,875 | 3,113 | 0.382 | 22.98% |
| NOT EMAILED | 8,369 | 1,780 | 2,925 | 0.350 | 21.27% |
| **Total** | **16,528** | **3,655** | **6,038** | **0.365** | **22.11%** |

### C28

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 6,321 | 509 | 614 | 0.097 | 8.05% |
| NOT EMAILED | 4,671 | 382 | 478 | 0.102 | 8.18% |
| **Total** | **10,992** | **891** | **1,092** | **0.099** | **8.11%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 9,909 | 2,820 | 5,354 | 0.540 | 28.46% |
| NOT EMAILED | 6,718 | 1,790 | 3,146 | 0.468 | 26.64% |
| **Total** | **16,627** | **4,610** | **8,500** | **0.511** | **27.73%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** doctors (9,627 BH_IDs in C27, 9,605 in C28; 10,000 HCP x territory rows each). They convert at 33.76% (C27) and 41.67% (C28) and write 80% / 81% of all existing-writer NBRx (5,528 of 6,877; 7,760 of 9,592). Group 2 for **optimizer doctors only** (fixed top 10K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 10K, separately for emailed and not emailed. C27: 8,159 - 5,084 = 3,075 emailed and 8,369 - 4,543 = 3,826 not emailed. C28: 9,909 - 5,923 = 3,986 emailed and 6,718 - 3,682 = 3,036 not emailed. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | EMAILED | 3,075 | 183 | 227 | 0.074 | 5.95% |
| C27 | NOT EMAILED | 3,826 | 222 | 283 | 0.074 | 5.80% |
| C28 | EMAILED | 3,986 | 334 | 401 | 0.101 | 8.38% |
| C28 | NOT EMAILED | 3,036 | 274 | 339 | 0.112 | 9.03% |

**Writer-type columns for existing writers.** In the 3.0 data the existing-writer flag itself comes from V7 NBRx in the lookback, so `PREDICTED_NEW_WRITER` = 0 in both cohorts and the new / reactivated / brand-new rates are empty (null).

### A note on email fill (3.0 and 3.1 use about the same number of emails with the same settings)

The limits (28 optimizer emails per territory, 20,000 in total; 11 new-writer emails per territory, 10,000 in total) are **upper limits, not targets**.

| Item | C27: NBA 3.0 | C27: NBA 3.1 best_v1 | C28: NBA 3.0 | C28: NBA 3.1 best_v1 |
| --- | --- | --- | --- | --- |
| Existing writers: emails (fixed 10,000 + optimizer) | 22,564 (10,000 + 12,564) | 22,728 (10,000 + 12,728) | 22,567 (10,000 + 12,567) | 22,731 (10,000 + 12,731) |
| Territories at the 28 limit (of 467) | 182 | 255 | 171 | 269 |
| Optimizer rows (HCP x territory) | 17,915 | 17,744 | 18,416 | 18,497 |
| Predicted gain of a 1st email > 0 / = 0 / < 0 | 0.7% / 98.7% / 0.6% | 47.2% / 39.5% / 13.3% | 0.5% / 98.9% / 0.5% | 45.6% / 41.7% / 12.7% |
| New writers: emails / territories at the 11 limit | 5,057 / 439 | 5,137 / 467 | 5,035 / 431 | 5,137 / 467 |

* The two models use almost the same number of emails (about 0.7% fewer for 3.0 for existing writers and 2% fewer for new writers, where some 3.0 territories have fewer than 11 candidates).
* The 3.0 model predicts the same NBRx for 0 and 1 email for about 99% of optimizer rows, so where it places the optimizer emails is close to arbitrary. 3.1 sees a positive gain for 46-47% of rows.
* Compare the two models on NBRx per email, not on total emails.

Source: `OUT/<cohort>/other_counterfactual_hcp_df_only_existing_writers`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` and `..._only_new_writers` for this run and for the 3.1 best_v1 run (`hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/`).

## 2. New writers (0 and 1+ recommended emails, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer, 12,122 (C27) / 11,492 (C28) (3.0 new writers with predicted NBRx > 0.01, aligned to a roster territory). Group 2 = the top 11 per territory by predicted NBRx (`NW_SELECTION` top_pred), 1 email each. One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 3,019 | 103 | 124 | 0.041 | 3.41% |
| All new writers | NOT EMAILED | 4,118 | 112 | 120 | 0.029 | 2.72% |
| **All new writers** | **Total** | **7,137** | **215** | **244** | **0.034** | **3.01%** |
| Reactivated | EMAILED | 2,310 | 74 | 90 | 0.039 | 3.20% |
| Reactivated | NOT EMAILED | 2,820 | 74 | 81 | 0.029 | 2.62% |
| **Reactivated** | **Total** | **5,130** | **148** | **171** | **0.033** | **2.88%** |
| Brand new | EMAILED | 709 | 29 | 34 | 0.048 | 4.09% |
| Brand new | NOT EMAILED | 1,298 | 38 | 39 | 0.030 | 2.93% |
| **Brand new** | **Total** | **2,007** | **67** | **73** | **0.036** | **3.34%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,205 | 132 | 151 | 0.068 | 5.99% |
| All new writers | NOT EMAILED | 2,780 | 165 | 194 | 0.070 | 5.94% |
| **All new writers** | **Total** | **4,985** | **297** | **345** | **0.069** | **5.96%** |
| Reactivated | EMAILED | 1,921 | 116 | 133 | 0.069 | 6.04% |
| Reactivated | NOT EMAILED | 2,147 | 142 | 166 | 0.077 | 6.61% |
| **Reactivated** | **Total** | **4,068** | **258** | **299** | **0.074** | **6.34%** |
| Brand new | EMAILED | 284 | 16 | 18 | 0.063 | 5.63% |
| Brand new | NOT EMAILED | 633 | 23 | 28 | 0.044 | 3.63% |
| **Brand new** | **Total** | **917** | **39** | **46** | **0.050** | **4.25%** |

### C28

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 3,321 | 119 | 154 | 0.046 | 3.58% |
| All new writers | NOT EMAILED | 3,207 | 119 | 142 | 0.044 | 3.71% |
| **All new writers** | **Total** | **6,528** | **238** | **296** | **0.045** | **3.65%** |
| Reactivated | EMAILED | 2,406 | 82 | 99 | 0.041 | 3.41% |
| Reactivated | NOT EMAILED | 2,311 | 87 | 107 | 0.046 | 3.76% |
| **Reactivated** | **Total** | **4,717** | **169** | **206** | **0.044** | **3.58%** |
| Brand new | EMAILED | 915 | 37 | 55 | 0.060 | 4.04% |
| Brand new | NOT EMAILED | 896 | 32 | 35 | 0.039 | 3.57% |
| **Brand new** | **Total** | **1,811** | **69** | **90** | **0.050** | **3.81%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,759 | 230 | 279 | 0.101 | 8.34% |
| All new writers | NOT EMAILED | 2,205 | 177 | 202 | 0.092 | 8.03% |
| **All new writers** | **Total** | **4,964** | **407** | **481** | **0.097** | **8.20%** |
| Reactivated | EMAILED | 2,325 | 201 | 234 | 0.101 | 8.65% |
| Reactivated | NOT EMAILED | 1,761 | 140 | 161 | 0.091 | 7.95% |
| **Reactivated** | **Total** | **4,086** | **341** | **395** | **0.097** | **8.35%** |
| Brand new | EMAILED | 434 | 29 | 45 | 0.104 | 6.68% |
| Brand new | NOT EMAILED | 444 | 37 | 41 | 0.092 | 8.33% |
| **Brand new** | **Total** | **878** | **66** | **86** | **0.098** | **7.52%** |

**Notes on the new-writer tables**

* Emailed vs not emailed: in Group 2, emailed doctors convert at 5.99% vs 5.94% in C27 and 8.34% vs 8.03% in C28. In Group 1: 3.41% vs 2.72% and 3.58% vs 3.71%.
* The top-11 list holds 4,985 / 4,964 doctors (5,057 / 5,035 HCP x territory rows), about 10x the 499 / 450 of the 3.0-rules optimizer, and they write 59% / 62% of all new-writer NBRx (345 of 589; 481 of 777).

## 3. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.0 universe (selected-features snapshot, duplicates removed) | 230,127 | 231,412 | |
| 2-3 | HQ email scenarios, 4 per doctor (01), and predicted NBRx + HCP value (02) | 230,127 (920,508 rows) | 231,412 (925,648 rows) | 0 |
| 4 | Split by `WRITER_GROUP` (V7 Kerendia NBRx in the 12 lookback months) | Existing 29,667 / New 200,460 | Existing 30,284 / New 201,128 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,347 | 29,892 | 320 / 392 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID), 467 territories | 27,620 (27,619 BH_ID), 467 territories | 2,223 / 2,272 dropped: all territories off roster |
| E3 | **Fixed top 10K at 1 email** (top 10,000 rows by predicted NBRx) | **9,627 BH_ID (10,000 rows)** | **9,605 BH_ID (10,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 17,496 (17,915 rows) | 18,014 (18,416 rows) | Split, 9,627 + 17,496 = 27,123; 9,605 + 18,014 = 27,619 |
| E5 | After the optimizer (03_02), up to 28 per territory | 27,123 BH_ID: 0 emails 10,595, 1 email 14,286, 3 emails 1,880, 6 emails 362; 22,564 emails | 27,619: 0 emails 10,992, 1 email 14,378, 3 emails 1,931, 6 emails 318; 22,567 emails | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 27,123 | 27,619 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 13,544 (13,779 rows, 5,602 NBRx) | 13,563 (13,797 rows, 7,870 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 13,729 | 13,070 | 186,731 / 188,058 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 13,419 | 12,741 | 310 / 329 dropped: no territory |
| N3 | Core pharma roster (04_01) | 12,122 (12,122 BH_ID), 467 territories | 11,494 (11,492 BH_ID), 467 territories | 1,297 / 1,247 dropped: all territories off roster |
| N4 | Top 11 per territory by predicted NBRx, 1 email each, up to 10,000 in total (04_02, top_pred) | 12,122 BH_ID: 0 emails 7,137, 1 email 4,985 (5,057 emails, rows > doctors for multi-territory doctors) | 11,492: 0 emails 6,528, 1 email 4,964 (5,035 emails) | 0 |
| N6 | New-writer grid, 1+ emails | 4,985 | 4,964 | 0 / 0 dropped |
| N6' | New-writer grid, 0 emails | 7,137 | 6,528 | 0 / 0 dropped |

## 4. Insights

* **The fixed top 10K drive the existing-writer result.** They are 35% / 35% of existing writers (9,627 of 27,123; 9,605 of 27,619) but write 80% / 81% of existing-writer NBRx (5,528 of 6,877; 7,760 of 9,592). Their conversion rate is 33.76% / 41.67%.
* **Optimizer doctors by recommended emails (0 / 1 / 3 / 6):** writing rate 6.6% / 5.5% / 6.1% / 9.7% (C27) and 8.1% / 8.6% / 8.3% / 12.3% (C28). The optimizer adds almost nothing over 0 emails, in line with the near-zero predicted gain (section 1 note).
* **Existing-writer test** (recommended not emailed minus not recommended emailed): +13.78 / +18.59 points (passes), mostly because the fixed top 10K sit in Group 2.
* **0-email existing writers:** 694 / 891 of them wrote, 839 / 1,092 NBRx (12.2% / 11.4% of existing-writer NBRx).
* **New writers:** Group 2 converts at 5.96% / 8.20% against 3.01% / 3.65% for Group 1, and writes 59% / 62% of all new-writer NBRx. Test: +2.52 / +4.44 points (passes).
* **Reactivated vs brand new on the list:** 6.34% vs 4.25% (C27), 8.35% vs 7.52% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the emails caused it.

## 5. Comparison with NBA 3.1 best_v1

NBA 3.0 with the best_v1 settings (this file, run 485942637892076) against NBA 3.1 with the same best_v1 settings (`12_Optimization_Shared/hq_email_optimization_results.md`, run 664565266035964). **The settings are the same, so the difference is the model** (and its HCP universe: 230K / 231K doctors in 3.0, 295K in 3.1). Group 2 = doctors with 1+ recommended emails; difference = 3.0 - 3.1:

| Metric | Cohort | NBA 3.0 (best_v1) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 6,038 | 6,377 | -339 (-5.3%) |
|  | C28 | 8,500 | 8,842 | -342 (-3.9%) |
| Existing writers: emails | C27 | 22,564 | 22,728 | -164 (-0.7%) |
|  | C28 | 22,567 | 22,731 | -164 (-0.7%) |
| New writers: doctors who wrote | C27 | 297 | 414 | -117 |
|  | C28 | 407 | 495 | -88 |
| New writers: NBRx | C27 | 345 | 501 | -156 |
|  | C28 | 481 | 614 | -133 |
| New writers: emails | C27 | 5,057 | 5,137 | -80 |
|  | C28 | 5,035 | 5,137 | -102 |
| **Full plan: NBRx of doctors on the plan** | C27 | 6,383 | 6,878 | -495 (-7.2%) |
|  | C28 | 8,981 | 9,456 | -475 (-5.0%) |
| Full plan: emails | C27 | 27,621 | 27,865 | -244 (-0.9%) |
|  | C28 | 27,602 | 27,868 | -266 (-1.0%) |
| Existing writers: test (rec. not emailed minus not rec. emailed) | C27 | +13.78 pts (passes) | +12.26 pts (passes) | +1.52 pts |
|  | C28 | +18.59 pts (passes) | +14.83 pts (passes) | +3.76 pts |
| New writers: test | C27 | +2.52 pts (passes) | +5.83 pts (passes) | -3.31 pts |
|  | C28 | +4.44 pts (passes) | +7.05 pts (passes) | -2.61 pts |
| Full plan: NBRx per recommended email | C27 | 0.231 | 0.247 | -0.016 |
|  | C28 | 0.325 | 0.339 | -0.014 |

* **Existing writers: 3.1 is still ahead, by much less.** -339 / -342 NBRx (-5% / -4%) for 3.0 with about the same emails. The 1,000-1,350 gap in the earlier comparison (3.0 rules vs best_v1) came mostly from the settings, above all the fixed top 10K.
* **New writers: 3.1 is better.** 414 / 495 new prescribers and 501 / 614 NBRx against 297 / 407 and 345 / 481 for 3.0, with about the same emails.
* **Full plan:** 3.1 catches about 480-500 more NBRx per month (5-7%) with 1% more emails; NBRx per email 0.247 / 0.339 vs 0.231 / 0.325.
* The existing-writer test is higher for 3.0, but it mainly reflects the fixed top 10K in Group 2 in both runs.

### For reference: both models with the 3.0 rules

This comparison uses the previous version of this file (NBA 3.0 with the 3.0 rules, run 220741525238506) and NBA 3.1 round_B with the same 3.0 rules (`12_Optimization_Shared/HQ_email_results_lgb_tweedie_round_B_c27_c28.md`, 16 Dec 2026), so it is also a model-only comparison, under the 3.0 rules.

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 round_B | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,338 | 5,843 | -505 (-8.6%) |
|  | C28 | 7,495 | 8,005 | -510 (-6.4%) |
| Existing writers: emails | C27 | 23,031 | 23,290 | -259 (-1.1%) |
|  | C28 | 23,073 | 23,295 | -222 (-1.0%) |
| New writers: doctors who wrote | C27 | 21 | 170 | -149 |
|  | C28 | 30 | 223 | -193 |
| New writers: NBRx | C27 | 25 | 195 | -170 |
|  | C28 | 39 | 278 | -239 |
| New writers: emails | C27 | 2,462 | 4,201 | -1,739 |
|  | C28 | 2,321 | 4,202 | -1,881 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,363 | 6,038 | -675 (-11.2%) |
|  | C28 | 7,534 | 8,283 | -749 (-9.0%) |
| Full plan: emails | C27 | 25,493 | 27,491 | -1,998 (-7.3%) |
|  | C28 | 25,394 | 27,497 | -2,103 (-7.6%) |
| Existing writers: test (rec. not emailed minus not rec. emailed) | C27 | +9.80 pts (passes) | +8.21 pts (passes) | +1.59 pts |
|  | C28 | +13.63 pts (passes) | +8.99 pts (passes) | +4.64 pts |
| New writers: test | C27 | +1.01 pts (passes) | +1.05 pts (passes) | -0.04 pts |
|  | C28 | +0.81 pts (passes) | +1.54 pts (passes) | -0.73 pts |
| Full plan: NBRx per recommended email | C27 | 0.210 | 0.220 | -0.009 |
|  | C28 | 0.297 | 0.301 | -0.005 |

* **With the 3.0 rules, 3.1 also does better:** +505 / +510 NBRx for existing writers with about the same emails, and 170 / 223 new prescribers against 21 / 30.
* Under both settings 3.1 leads; the gap is about 500 NBRx for existing writers in both cases.

## 6. Change vs the previous version of this file (NBA 3.0 rules)

Same NBA 3.0 model and universe; only the settings change (3.0 rules: fixed top 5K, 40 per territory, new writers by optimizer up to 9 per territory / 5,000; best_v1: as at the top of this file). Previous run 220741525238506, outputs in `lgb_tweedie_f583_rules_3_0/`.

| Metric | Cohort | 3.0 rules | best_v1 | Change |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,338 | 6,038 | +700 |
|  | C28 | 7,495 | 8,500 | +1,005 |
| Existing writers: emails | C27 | 23,031 | 22,564 | -467 |
|  | C28 | 23,073 | 22,567 | -506 |
| New writers: doctors who wrote (Group 2) | C27 | 21 | 297 | +276 |
|  | C28 | 30 | 407 | +377 |
| New writers: NBRx (Group 2) | C27 | 25 | 345 | +320 |
|  | C28 | 39 | 481 | +442 |
| New writers: emails | C27 | 2,462 | 5,057 | +2,595 |
|  | C28 | 2,321 | 5,035 | +2,714 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,363 | 6,383 | +1,020 |
|  | C28 | 7,534 | 8,981 | +1,447 |
| Full plan: emails | C27 | 25,493 | 27,621 | +2,128 |
|  | C28 | 25,394 | 27,602 | +2,208 |
| Full plan: NBRx per recommended email | C27 | 0.210 | 0.231 | +0.021 |
|  | C28 | 0.297 | 0.325 | +0.028 |

* The larger fixed group moves about 700-1,000 existing-writer NBRx from Group 1 into Group 2 with fewer emails.
* The top-11 new-writer list is about 10x larger than the 3.0 optimizer list and catches 297 / 407 new prescribers instead of 21 / 30.

## 7. Checks run

* Run 485942637892076 job_parameters = the settings above (all passed explicitly, `OPT_SUFFIX` best_v1).
* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (27,123 / 27,619); Group 1 + Group 2 = 10,595 + 16,528 and 10,992 + 16,627.
* High Prescriber rows only have 1 recommended email, and their doctors = the fixed group (9,627 / 9,605 BH_IDs, 10,000 rows each).
* E3 + E4 = E2 (9,627 + 17,496 = 27,123; 9,605 + 18,014 = 27,619).
* Optimizer emails for existing writers 12,564 / 12,567 (under 20,000), at most 28 per territory, at most 6 per doctor. New-writer emails 5,057 / 5,035 (under 10,000), 1 per row, at most 11 per territory.
* The new-writer grid keeps every candidate (12,122 / 11,492 = optimizer output): in 3.0 the new-writer flag itself means no V7 NBRx in the lookback.
* New-writer grid: reactivated + brand new = All in every row.
* Existing-writer NBRx in total is unchanged from the 3.0-rules run (6,877 / 9,592), as expected (same universe and Rx table).
* All tables in this file were recomputed from the best_v1 OUT tables on 18 Dec 2026.
