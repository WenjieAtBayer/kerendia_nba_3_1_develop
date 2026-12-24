# HQ email plan backtest with actual NBRx from the target variable, NBA 3.1 (C27 and C28), rerun 18 Dec 2026

*Written:* 18 Dec 2026. Rerun of all steps (01-05) with **actual NBRx and the existing-writer flag taken from the NBA 3.1 target variable** instead of the V7 Rx table, and with the same job parameters for NBA 3.0 and NBA 3.1 (fixed top 10,000). Each version uses its own model. The previous version of this file is kept unchanged below the line *Previous version*.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 484870218088653, run 873230397126555 (18 Dec 2026, 11:01-11:30 UTC, all 20 tasks SUCCESS); all parameters passed explicitly, job defaults unchanged |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1, `CHANNEL` hq_email, `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 (existing-writer budget 20,000 from `CHANNEL_RULES`), `SCENARIO_CALLS` 0,1,3,6, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but no longer used for NBRx) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable `kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable` (Delta), filtered on `HCP_COHORT_ID` ending in the cohort, `PROVIDER_ID` '0' removed. Total in the target: 10,495 (C27), 11,258 (C28) |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable: 29,471 (C27) and 30,354 (C28) doctors; 26,953 / 27,695 of them are matched to a territory and enter the optimizer (the others are in `existing_writers_not_found_in_roster` / `..._terr_alignment_not_found`) |
| Emailed | Got at least one HQ email in the prediction month, `CALL_FLAG` = Called (emailed) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"): `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers` / `..._new_writers`, `top_5k_hcp_df_only_existing_writers` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Fixed top = `PRESCRIBER_CATEGORY` High; optimizer = Medium.

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed top existing writers (1 email each) | 10,000 rows (9,590 BH_IDs) | 10,000 rows (9,570 BH_IDs) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended emails, existing writers | 22,728 | 22,731 |
| Recommended emails, new writers | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Max optimizer emails per territory, existing writers (excl. fixed top) | 28 | 28 |
| Max new-writer emails per territory | 11 | 11 |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

Optimizer emails for existing writers outside the fixed top: 12,728 (C27) / 12,731 (C28), at most 28 / 28 per territory (limit: 28). New writers: top 11 per territory, budget 10,000 (not reached; the 11-per-territory limit binds). The fixed top rows all have exactly 1 email. The existing-writer NBRx in the grid equals the target-variable `KERENDIA_NBRX` summed over the same HCPs, and every HCP in the plan has `IS_EXISTING_WRITER` = true.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended emails; Group 2 = 1 or more, including the fixed top.

### C27

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 4,272 | 278 | 319 | 0.075 | 6.51% |
| NOT EMAILED | 3,694 | 198 | 228 | 0.062 | 5.36% |
| **Total** | **7,966** | **476** | **547** | **0.069** | **5.98%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,392 | 2,076 | 3,546 | 0.423 | 24.74% |
| NOT EMAILED | 10,595 | 2,098 | 3,478 | 0.328 | 19.80% |
| **Total** | **18,987** | **4,174** | **7,024** | **0.370** | **21.98%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | EMAILED | 4,985 | 1,841 | 3,274 | 0.657 | 36.93% |
| Fixed top | NOT EMAILED | 4,605 | 1,723 | 3,041 | 0.660 | 37.42% |
| Optimizer | EMAILED | 3,407 | 235 | 272 | 0.080 | 6.90% |
| Optimizer | NOT EMAILED | 5,990 | 375 | 437 | 0.073 | 6.26% |

### C28

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 5,817 | 429 | 497 | 0.085 | 7.37% |
| NOT EMAILED | 2,721 | 156 | 180 | 0.066 | 5.73% |
| **Total** | **8,538** | **585** | **677** | **0.079** | **6.85%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,458 | 2,643 | 4,753 | 0.454 | 25.27% |
| NOT EMAILED | 8,699 | 1,832 | 2,990 | 0.344 | 21.06% |
| **Total** | **19,157** | **4,475** | **7,743** | **0.404** | **23.36%** |

Group 2 split: fixed top (High) vs optimizer (Medium)

| Segment | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| Fixed top | EMAILED | 5,836 | 2,346 | 4,413 | 0.756 | 40.20% |
| Fixed top | NOT EMAILED | 3,734 | 1,472 | 2,580 | 0.691 | 39.42% |
| Optimizer | EMAILED | 4,622 | 297 | 340 | 0.074 | 6.43% |
| Optimizer | NOT EMAILED | 4,965 | 360 | 410 | 0.083 | 7.25% |

## 2. New writers (0 and 1+ recommended emails, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

### C27

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 12,681 | 306 | 350 | 0.028 | 2.41% |
| All new writers | NOT EMAILED | 18,913 | 462 | 524 | 0.028 | 2.44% |
| **All new writers** | **Total** | **31,594** | **768** | **874** | **0.028** | **2.43%** |
| Reactivated | EMAILED | 6,749 | 166 | 184 | 0.027 | 2.46% |
| Reactivated | NOT EMAILED | 8,070 | 203 | 230 | 0.029 | 2.52% |
| **Reactivated** | **Total** | **14,819** | **369** | **414** | **0.028** | **2.49%** |
| Brand new | EMAILED | 5,932 | 140 | 166 | 0.028 | 2.36% |
| Brand new | NOT EMAILED | 10,843 | 259 | 294 | 0.027 | 2.39% |
| **Brand new** | **Total** | **16,775** | **399** | **460** | **0.027** | **2.38%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,186 | 196 | 246 | 0.113 | 8.97% |
| All new writers | NOT EMAILED | 2,879 | 252 | 310 | 0.108 | 8.75% |
| **All new writers** | **Total** | **5,065** | **448** | **556** | **0.110** | **8.85%** |
| Reactivated | EMAILED | 1,556 | 139 | 162 | 0.104 | 8.93% |
| Reactivated | NOT EMAILED | 1,741 | 150 | 182 | 0.105 | 8.62% |
| **Reactivated** | **Total** | **3,297** | **289** | **344** | **0.104** | **8.77%** |
| Brand new | EMAILED | 630 | 57 | 84 | 0.133 | 9.05% |
| Brand new | NOT EMAILED | 1,138 | 102 | 128 | 0.112 | 8.96% |
| **Brand new** | **Total** | **1,768** | **159** | **212** | **0.120** | **8.99%** |

### C28

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 15,363 | 366 | 432 | 0.028 | 2.38% |
| All new writers | NOT EMAILED | 17,086 | 392 | 462 | 0.027 | 2.29% |
| **All new writers** | **Total** | **32,449** | **758** | **894** | **0.028** | **2.34%** |
| Reactivated | EMAILED | 7,760 | 202 | 227 | 0.029 | 2.60% |
| Reactivated | NOT EMAILED | 7,470 | 179 | 208 | 0.028 | 2.40% |
| **Reactivated** | **Total** | **15,230** | **381** | **435** | **0.029** | **2.50%** |
| Brand new | EMAILED | 7,603 | 164 | 205 | 0.027 | 2.16% |
| Brand new | NOT EMAILED | 9,616 | 213 | 254 | 0.026 | 2.22% |
| **Brand new** | **Total** | **17,219** | **377** | **459** | **0.027** | **2.19%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,682 | 226 | 289 | 0.108 | 8.43% |
| All new writers | NOT EMAILED | 2,383 | 198 | 239 | 0.100 | 8.31% |
| **All new writers** | **Total** | **5,065** | **424** | **528** | **0.104** | **8.37%** |
| Reactivated | EMAILED | 1,873 | 157 | 184 | 0.098 | 8.38% |
| Reactivated | NOT EMAILED | 1,497 | 129 | 151 | 0.101 | 8.62% |
| **Reactivated** | **Total** | **3,370** | **286** | **335** | **0.099** | **8.49%** |
| Brand new | EMAILED | 809 | 69 | 105 | 0.130 | 8.53% |
| Brand new | NOT EMAILED | 886 | 69 | 88 | 0.099 | 7.79% |
| **Brand new** | **Total** | **1,695** | **138** | **193** | **0.114** | **8.14%** |

## 3. Change vs the previous version

Previous = previous best_v1 run 664565266035964 (same settings; numbers from the previous version below, outputs overwritten), with NBRx from the V7 Rx table. Latest = this rerun. Change = latest - previous.

| Metric | Cohort | Previous | Latest | Change |
| --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C27 | 6,871 | 7,571 | +700 (+10.2%) |
| Group 2 existing writers (HCPs) | C27 | 18,987 | 18,987 | +0 (+0.0%) |
| Group 2 HCPs who wrote | C27 | 3,909 | 4,174 | +265 (+6.8%) |
| **Group 2 actual NBRx** | C27 | 6,377 | 7,024 | **+647 (+10.1%)** |
| Group 2 conversion rate | C27 | 20.59% | 21.98% | +1.40 pts |
| New writers with 1+ emails (HCPs / wrote / NBRx) | C27 | see previous version | 5,065 / 448 / 556 | - |
| Existing writers in the plan | C28 | 27,695 | 27,695 | +0 (+0.0%) |
| Existing-writer actual NBRx (all) | C28 | 9,605 | 8,420 | -1,185 (-12.3%) |
| Group 2 existing writers (HCPs) | C28 | 19,157 | 19,157 | +0 (+0.0%) |
| Group 2 HCPs who wrote | C28 | 4,858 | 4,475 | -383 (-7.9%) |
| **Group 2 actual NBRx** | C28 | 8,842 | 7,743 | **-1,099 (-12.4%)** |
| Group 2 conversion rate | C28 | 25.36% | 23.36% | -2.00 pts |
| New writers with 1+ emails (HCPs / wrote / NBRx) | C28 | see previous version | 5,065 / 424 / 528 | - |

The existing-writer population and the plan are the same as before. The other differences come from the NBRx source: the target variable gives more existing-writer NBRx than V7 in C27 (7,571 vs 6,871) and fewer in C28 (8,420 vs 9,605).

---

*Previous version (before the 18 Dec 2026 target-variable rerun), kept for reference:*

# HQ email plan backtest with actual NBRx, full new plan best_v1 (C27 and C28)

*Written:* 17 Dec 2026, layout aligned with `f2f_optimization_results.md` on 18 Dec 2026. Results of the **full new plan** (`OPT_SUFFIX` = best_v1) for the HQ email channel: fixed top 10,000 rows at 1 email, up to 28 optimizer emails per territory for existing writers; top 11 per territory by predicted NBRx, 1 email each, for new writers. Section 3 compares with the 16 Dec plan (same model, NBA 3.0 rules). The comparison with NBA 3.0 is in `15_HQ_Email_Optimization_NBA_3_0/hq_email_optimization_comparison_nba_3_0_vs_3_1.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 484870218088653, run 664565266035964 (17 Dec 2026, 20:00-20:09 UTC, 14 tasks SUCCESS) |
| Steps | 03_01-04_04 only. The 02 output `counterfactuals_w_hcp_value` was copied from the 16 Dec run 135006168654050 (same 1,178,904 rows per cohort) |
| Model | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Settings | `CHANNEL` hq_email, scenarios 0/1/3/6, `OPT_SUFFIX` best_v1, `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Emailed | Got at least one HQ email in the prediction month (same source as `HQ_email_results_lgb_tweedie_round_B_c27_c28.md`; 72,197 emails sent in Sep, 76,970 in Oct). Shown as `CALL_FLAG` = Called (emailed) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 10K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended emails: 0 / 1 / 3 / 6) x `CALL_FLAG` (Called = emailed). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended emails; Group 2 = 1 or more recommended emails, which includes the fixed top 10K (1 email each).

### C27

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 4,272 | 267 | 303 | 0.071 | 6.25% |
| NOT EMAILED | 3,694 | 167 | 191 | 0.052 | 4.52% |
| **Total** | **7,966** | **434** | **494** | **0.062** | **5.45%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,392 | 1,948 | 3,231 | 0.385 | 23.21% |
| NOT EMAILED | 10,595 | 1,961 | 3,146 | 0.297 | 18.51% |
| **Total** | **18,987** | **3,909** | **6,377** | **0.336** | **20.59%** |

### C28

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 5,817 | 471 | 555 | 0.095 | 8.10% |
| NOT EMAILED | 2,721 | 180 | 208 | 0.076 | 6.62% |
| **Total** | **8,538** | **651** | **763** | **0.089** | **7.62%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,458 | 2,864 | 5,423 | 0.519 | 27.39% |
| NOT EMAILED | 8,699 | 1,994 | 3,419 | 0.393 | 22.92% |
| **Total** | **19,157** | **4,858** | **8,842** | **0.462** | **25.36%** |

### A note on Group 2

Group 2 includes the **fixed top 10K** doctors (9,590 BH_IDs in C27, 9,570 in C28; 10,000 HCP x territory rows each). They convert at 34.86% (C27) and 43.04% (C28) and write 83% / 83% of all existing-writer NBRx (5,730 of 6,871; 7,977 of 9,605). Group 2 for **optimizer doctors only** (fixed top 10K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 10K, separately for emailed and not emailed. C27: 8,392 - 4,985 = 3,407 emailed and 10,595 - 4,605 = 5,990 not emailed. C28: 10,458 - 5,836 = 4,622 emailed and 8,699 - 3,734 = 4,965 not emailed. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | EMAILED | 3,407 | 219 | 252 | 0.074 | 6.43% |
| C27 | NOT EMAILED | 5,990 | 347 | 395 | 0.066 | 5.79% |
| C28 | EMAILED | 4,622 | 331 | 388 | 0.084 | 7.16% |
| C28 | NOT EMAILED | 4,965 | 408 | 477 | 0.096 | 8.22% |

**Writer-type columns for existing writers.** In C27 `PREDICTED_NEW_WRITER` = 0 everywhere; in C28 the same 100 doctors flagged as existing writers by the target table have no Rx-table NBRx in the lookback and count as predicted (reactivated) new writers, 9 of whom wrote (as in F2F).

## 2. New writers (0 and 1+ recommended emails, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: 36,531 (C27) / 37,506 (C28) new-writer candidates after the optimizer, without the doctors who have Kerendia NBRx in the lookback in the V7 Rx table (same rule as F2F). Group 2 = the top 11 doctors per territory by predicted NBRx (1 email each). One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 12,645 | 275 | 316 | 0.025 | 2.17% |
| All new writers | NOT EMAILED | 18,860 | 426 | 474 | 0.025 | 2.26% |
| **All new writers** | **Total** | **31,505** | **701** | **790** | **0.025** | **2.23%** |
| Reactivated | EMAILED | 6,713 | 144 | 160 | 0.024 | 2.15% |
| Reactivated | NOT EMAILED | 8,017 | 179 | 198 | 0.025 | 2.23% |
| **Reactivated** | **Total** | **14,730** | **323** | **358** | **0.024** | **2.19%** |
| Brand new | EMAILED | 5,932 | 131 | 156 | 0.026 | 2.21% |
| Brand new | NOT EMAILED | 10,843 | 247 | 276 | 0.025 | 2.28% |
| **Brand new** | **Total** | **16,775** | **378** | **432** | **0.026** | **2.25%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,165 | 185 | 227 | 0.105 | 8.55% |
| All new writers | NOT EMAILED | 2,861 | 229 | 274 | 0.096 | 8.00% |
| **All new writers** | **Total** | **5,026** | **414** | **501** | **0.100** | **8.24%** |
| Reactivated | EMAILED | 1,535 | 128 | 147 | 0.096 | 8.34% |
| Reactivated | NOT EMAILED | 1,723 | 138 | 162 | 0.094 | 8.01% |
| **Reactivated** | **Total** | **3,258** | **266** | **309** | **0.095** | **8.16%** |
| Brand new | EMAILED | 630 | 57 | 80 | 0.127 | 9.05% |
| Brand new | NOT EMAILED | 1,138 | 91 | 112 | 0.098 | 8.00% |
| **Brand new** | **Total** | **1,768** | **148** | **192** | **0.109** | **8.37%** |

### C28

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 15,360 | 426 | 502 | 0.033 | 2.77% |
| All new writers | NOT EMAILED | 17,083 | 444 | 523 | 0.031 | 2.60% |
| **All new writers** | **Total** | **32,443** | **870** | **1,025** | **0.032** | **2.68%** |
| Reactivated | EMAILED | 7,757 | 239 | 270 | 0.035 | 3.08% |
| Reactivated | NOT EMAILED | 7,468 | 207 | 240 | 0.032 | 2.77% |
| **Reactivated** | **Total** | **15,225** | **446** | **510** | **0.033** | **2.93%** |
| Brand new | EMAILED | 7,603 | 187 | 232 | 0.031 | 2.46% |
| Brand new | NOT EMAILED | 9,615 | 237 | 283 | 0.029 | 2.46% |
| **Brand new** | **Total** | **17,218** | **424** | **515** | **0.030** | **2.46%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 2,681 | 261 | 332 | 0.124 | 9.74% |
| All new writers | NOT EMAILED | 2,382 | 234 | 282 | 0.118 | 9.82% |
| **All new writers** | **Total** | **5,063** | **495** | **614** | **0.121** | **9.78%** |
| Reactivated | EMAILED | 1,872 | 180 | 211 | 0.113 | 9.62% |
| Reactivated | NOT EMAILED | 1,496 | 153 | 180 | 0.120 | 10.23% |
| **Reactivated** | **Total** | **3,368** | **333** | **391** | **0.116** | **9.89%** |
| Brand new | EMAILED | 809 | 81 | 121 | 0.150 | 10.01% |
| Brand new | NOT EMAILED | 886 | 81 | 102 | 0.115 | 9.14% |
| **Brand new** | **Total** | **1,695** | **162** | **223** | **0.132** | **9.56%** |

**Notes on the new-writer tables**

* Emailed vs not emailed: in Group 2, emailed doctors convert at 8.55% vs 8.00% in C27 and 9.74% vs 9.82% in C28. In Group 1: 2.17% vs 2.26% and 2.77% vs 2.60%.

## 3. Comparison with the earlier results (today's plan vs new plan best_v1)

Today's plan = the NBA 3.0 rules, run on the NBA 3.1 model on 16 Dec 2026. Earlier = `HQ_email_results_lgb_tweedie_round_B_c27_c28.md` (same NBA 3.1 model, NBA 3.0 rules: fixed top 5,000 rows at 1 email, up to 40 optimizer emails per territory and 20,000 in total for existing writers; optimizer with up to 9 per territory and 5,000 in total for new writers). Latest = this file (fixed top 10,000 rows at 1 email, up to 28 optimizer emails per territory for existing writers; top 11 per territory by predicted NBRx, 1 email each, for new writers). Both use the same model, the same doctor populations and the same actual NBRx, so the differences come only from the selection rules. Change = latest - earlier. C27 = September, C28 = October.

### 3.1 Existing writers

**a) Plan size and emails**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Fixed at 1 email (BH_ID) | C27 | 4,774 | 9,590 | +4,816 |
|  | C28 | 4,769 | 9,570 | +4,801 |
| Optimizer limit | C27 / C28 | 40 per territory, 20,000 total | 28 per territory | |
| Recommended emails | C27 | 23,290 | 22,728 | -562 (-2.4%) |
|  | C28 | 23,295 | 22,731 | -564 (-2.4%) |
| Doctors with 1+ emails (Group 2) | C27 | 17,459 | 18,987 | +1,528 |
|  | C28 | 17,525 | 19,157 | +1,632 |

**b) Results of the recommended doctors (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Doctors who wrote | C27 | 3,508 | 3,909 | +401 (+11.4%) |
|  | C28 | 4,241 | 4,858 | +617 (+14.5%) |
| **Total Actual NBRx** | C27 | 5,843 | 6,377 | +534 (+9.1%) |
|  | C28 | 8,005 | 8,842 | +837 (+10.5%) |
| Conversion Rate | C27 | 20.09% | 20.59% | +0.49 pts |
|  | C28 | 24.20% | 25.36% | +1.16 pts |
| **NBRx per recommended email** | C27 | 0.251 | 0.281 | +0.030 |
|  | C28 | 0.344 | 0.389 | +0.045 |
| Group 1 NBRx (share of existing-writer NBRx) | C27 | 1,028 (15.0%) | 494 (7.2%) | -534 |
|  | C28 | 1,600 (16.7%) | 763 (7.9%) | -837 |

**c) The test: recommended vs emailed**

| Group | Cohort | Doctors (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, emailed | C27 | 7,403 / 8,392 | 22.99% / 23.21% | 0.392 / 0.385 |
|  | C28 | 9,242 / 10,458 | 26.34% / 27.39% | 0.524 / 0.519 |
| Recommended, not emailed | C27 | 10,056 / 10,595 | 17.96% / 18.51% | 0.292 / 0.297 |
|  | C28 | 8,283 / 8,699 | 21.82% / 22.92% | 0.382 / 0.393 |
| Not recommended, emailed | C27 | 5,260 / 4,272 | 9.75% / 6.25% | 0.120 / 0.071 |
|  | C28 | 7,035 / 5,817 | 12.82% / 8.10% | 0.161 / 0.095 |
| Not recommended, not emailed | C27 | 4,234 / 3,694 | 7.61% / 4.52% | 0.094 / 0.052 |
|  | C28 | 3,135 / 2,721 | 11.67% / 6.62% | 0.149 / 0.076 |

| Test: recommended not emailed minus not recommended emailed | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +8.21 pts (passes) | +12.26 pts (passes) | +4.05 pts |
|  | C28 | +8.99 pts (passes) | +14.83 pts (passes) | +5.83 pts |

**d) Optimizer doctors (fixed group removed) and capped list**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Optimizer doctors with 1+ emails, emailed (conv.) | C27 | 4,919 (10.14%) | 3,407 (6.43%) | -1,512 |
|  | C28 | 6,315 (11.31%) | 4,622 (7.16%) | -1,693 |
| Optimizer doctors with 1+ emails, not emailed (conv.) | C27 | 7,766 (8.73%) | 5,990 (5.79%) | -1,776 |
|  | C28 | 6,441 (11.78%) | 4,965 (8.22%) | -1,476 |
| Optimizer doctors writing rate, 0 / 1 / 3 / 6 emails | C27 | 8.8% / 9.2% / 9.4% / 11.7% | 5.4% / 6.0% / 6.1% / 6.6% | |
|  | C28 | 12.5% / 11.5% / 12.0% / 11.2% | 7.6% / 7.7% / 7.3% / 10.8% | |
| Capped list (top 35 per territory): doctors / NBRx | C27 | 14,375 / 5,579 | 14,605 / 5,888 | +230 / +309 |
|  | C28 | 14,438 / 7,667 | 14,671 / 8,132 | +233 / +465 |

**What it means**

* **For about the same number of emails (-2%), the plan points to doctors who write more:** +534 NBRx (+9%) in C27 and +837 (+10%) in C28. NBRx per recommended email rises from 0.251 to 0.281 and from 0.344 to 0.389.
* **The NBRx gain equals the NBRx that left Group 1** (534 / 837): doubling the fixed group moves doctors who write anyway onto the plan.
* **The test passes in both versions and gets stronger** (+12.26 / +14.83 points, earlier +8.21 / +8.99).
* **The optimizer doctors write about the same whether they get 0, 1, 3 or 6 emails** (5.4-6.6% in C27, 7.3-7.7% in C28 except the small 6-email group). The gain is in who is on the list, not in how many emails they get.

### 3.2 New writers

**a) Plan size and results of the recommended doctors (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Selection rule | C27 / C28 | Optimizer, 9 per territory, 5,000 total | Top 11 per territory by predicted NBRx | |
| Recommended emails | C27 | 4,201 | 5,137 | +936 (+22.3%) |
|  | C28 | 4,202 | 5,137 | +935 (+22.3%) |
| Doctors with 1+ emails (grid) | C27 | 4,083 | 5,026 | +943 (+23.1%) |
|  | C28 | 4,089 | 5,063 | +974 (+23.8%) |
| **Doctors who wrote** | C27 | 170 | 414 | +244 (+143.5%) |
|  | C28 | 223 | 495 | +272 (+122.0%) |
| Total Actual NBRx | C27 | 195 | 501 | +306 (+156.9%) |
|  | C28 | 278 | 614 | +336 (+120.9%) |
| Conversion Rate | C27 | 4.16% | 8.24% | +4.07 pts |
|  | C28 | 5.45% | 9.78% | +4.32 pts |
| NBRx per recommended email | C27 | 0.046 | 0.098 | +0.051 |
|  | C28 | 0.066 | 0.120 | +0.053 |

**b) The test: recommended vs emailed**

| Group | Cohort | Doctors (earlier / latest) | Conversion (earlier / latest) | NBRx per HCP (earlier / latest) |
| --- | --- | --- | --- | --- |
| Recommended, emailed | C27 | 1,184 / 2,165 | 4.48% / 8.55% | 0.052 / 0.105 |
|  | C28 | 1,303 / 2,681 | 6.06% / 9.74% | 0.077 / 0.124 |
| Recommended, not emailed | C27 | 2,899 / 2,861 | 4.04% / 8.00% | 0.046 / 0.096 |
|  | C28 | 2,786 / 2,382 | 5.17% / 9.82% | 0.064 / 0.118 |
| Not recommended, emailed | C27 | 13,627 / 12,645 | 2.99% / 2.17% | 0.035 / 0.025 |
|  | C28 | 16,741 / 15,360 | 3.63% / 2.77% | 0.044 / 0.033 |
| Not recommended, not emailed | C27 | 18,821 / 18,860 | 2.86% / 2.26% | 0.033 / 0.025 |
|  | C28 | 16,676 / 17,083 | 3.20% / 2.60% | 0.038 / 0.031 |

| Test: recommended not emailed minus not recommended emailed | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +1.05 pts (passes) | +5.83 pts (passes) | +4.78 pts |
|  | C28 | +1.54 pts (passes) | +7.05 pts (passes) | +5.51 pts |

**c) Writer type on the list (Group 2)**

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Reactivated share (doctors) | C27 | 49% | 65% | +15 pts |
|  | C28 | 55% | 67% | +12 pts |
| Conversion, reactivated vs brand new | C27 | 4.36% vs 3.97% | 8.16% vs 8.37% | |
|  | C28 | 5.88% vs 4.93% | 9.89% vs 9.56% | |

**What it means**

* **Ranking by predicted NBRx beats the optimizer for new writers.** 22% more emails give about 2.2-2.4x the new prescribers (414 vs 170; 495 vs 223), and NBRx per email doubles (0.046 to 0.098; 0.066 to 0.120).
* **The test is won clearly in both months** (+5.83 / +7.05 points, earlier +1.05 / +1.54).
* Getting an email or not makes little difference within the list (8.55% vs 8.00% in C27; 9.74% vs 9.82% in C28).

### 3.3 Full plan (existing + new writers, Group 2)

| Metric | Cohort | Earlier | Latest | Change |
| --- | --- | --- | --- | --- |
| Doctors on the plan | C27 | 21,542 | 24,013 | +2,471 (+11.5%) |
|  | C28 | 21,614 | 24,220 | +2,606 (+12.1%) |
| Recommended emails | C27 | 27,491 | 27,865 | +374 (+1.4%) |
|  | C28 | 27,497 | 27,868 | +371 (+1.3%) |
| Doctors on the plan who wrote | C27 | 3,678 | 4,323 | +645 (+17.5%) |
|  | C28 | 4,464 | 5,353 | +889 (+19.9%) |
| NBRx of doctors on the plan | C27 | 6,038 | 6,878 | +840 (+13.9%) |
|  | C28 | 8,283 | 9,456 | +1,173 (+14.2%) |

Almost the same emails (+374 / +371) give +840 / +1,173 NBRx (+14%). About 40% of the gain comes from new writers (+306 / +336) and 60% from existing writers (+534 / +837).

## 4. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.1 universe, model data (`FEATURE_DATA`) | 294,726 | 294,726 | |
| 2-3 | HQ email scenarios, 4 per doctor (01), and predicted NBRx + HCP value (02) | 294,726 (1,178,904 rows) | 294,726 (1,178,904 rows) | 0 |
| 4 | Split by `IS_EXISTING_WRITER` | Existing 29,471 / New 265,255 | Existing 30,354 / New 264,372 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,162 | 29,975 | 309 / 379 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 26,954 (26,953 BH_ID), 467 territories | 27,696 (27,695 BH_ID), 467 territories | 2,208 / 2,279 dropped: all territories off roster |
| E3 | **Fixed top 10K at 1 email** (top 10,000 rows by predicted NBRx) | **9,590 BH_ID (10,000 rows)** | **9,570 BH_ID (10,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 17,363 | 18,125 | Split, 9,590 + 17,363 = 26,953 |
| E5 | After the optimizer (03_02) | 26,953 BH_ID: 0 emails 7,966, 1 email 17,701, 3 emails 1,088, 6 emails 198; 22,728 emails | 27,695: 0 emails 8,538, 1 email 17,946, 3 emails 1,025, 6 emails 186; 22,731 emails | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 26,953 | 27,695 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 14,605 (14,849 rows, 5,888 NBRx) | 14,671 (14,915 rows, 8,132 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 40,999 | 41,876 | 224,256 / 222,496 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 40,477 | 41,351 | 522 / 525 dropped: no territory |
| N3 | Core pharma roster (04_01) | 36,664 (36,659 BH_ID), 467 territories | 37,519 (37,514 BH_ID), 467 territories | 3,813 / 3,832 dropped: all territories off roster |
| N4 | **Top 11 per territory by predicted NBRx** (`NW_SELECTION` = top_pred) (04_02) | 36,659 BH_ID: 0 emails 31,594, 1 email 5,065 (5,137 emails) | 37,514: 0 emails 32,449, 1 email 5,065 (5,137 emails) | 0 |
| N6 | New-writer grid, 1+ emails | 5,026 | 5,063 | 39 / 2 dropped: Rx-table NBRx in the lookback |
| N6' | New-writer grid, 0 emails | 31,505 | 32,443 | 89 / 6 dropped, same reason |

## 5. Insights (latest run)

* **The fixed top 10K drive the existing-writer result.** They are 36% / 35% of existing writers but write 83% / 83% of existing-writer NBRx (5,730 of 6,871; 7,977 of 9,605). Their conversion rate is 34.86% / 43.04%.
* **Optimizer doctors by recommended emails (0 / 1 / 3 / 6):** writing rate 5.4% / 6.0% / 6.1% / 6.6% (C27) and 7.6% / 7.7% / 7.3% / 10.8% (C28).
* **Existing-writer test** (recommended not emailed minus not recommended emailed): +12.26 / +14.83 points.
* **0-email existing writers:** 434 / 651 of them wrote, 494 / 763 NBRx (7.2% / 7.9% of existing-writer NBRx).
* **New writers:** Group 2 converts at 8.24% / 9.78% against 2.23% / 2.68% for Group 1, and writes 39% / 37% of all new-writer NBRx. Test: +5.83 / +7.05 points (passes).
* **Reactivated vs brand new on the list:** 8.16% vs 8.37% (C27), 9.89% vs 9.56% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the emails caused it.

## 6. Checks run

* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (26,953 / 27,695).
* High Prescriber rows only have 1 recommended email, and their doctors = the fixed group (9,590 / 9,570 BH_IDs, 10,000 rows each).
* E3 + E4 = E2 (9,590 + 17,363 = 26,953; 9,570 + 18,125 = 27,695).
* Optimizer emails at most 28 per territory; new-writer emails = 5,137 in both months (11 in each of 467 territories). New-writer picks overlap with F2F 3.1 best_v1 for 5,075 (C27) / 5,073 (C28) of 5,137 doctor x territory rows.
* New-writer grid = optimizer output minus the 128 / 8 candidates with Rx-table NBRx in the lookback (36,659 - 128 = 36,531; 37,514 - 8 = 37,506), the same rule as in F2F.
* New-writer grid: reactivated + brand new = All in every row.
* All tables in this file were recomputed from the OUT tables on 18 Dec 2026.
