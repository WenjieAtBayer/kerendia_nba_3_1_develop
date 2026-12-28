# F2F call plan backtest, iteration 4: all existing writers to the optimizer, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 4 removes both fixed groups: **no High** (top 5,000 rows fixed at 1 call) and **no Low** (bottom 5,000 rows fixed at 0 calls). **All** existing writers go to the optimizer (0 / 1 / 2 calls). Because the 5,000 fixed calls are gone, the limits were raised to 51 calls per territory and a 20,000 budget (user's choice), so total calls stay near iteration 3. Everything else is the same as iteration 3 (`f2f_optimization_results_iter3.md`). New writers were not rerun.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 1063617390178550 (21 Dec 2026, SUCCESS). Partial run: only the 6 new tasks `c27/c28_03_01_iter4`, `_03_02_iter4`, `_03_03_iter4`; the other 26 tasks were not selected and are unchanged |
| Task runs | `c27_03_01_iter4` 418239541054816, `c27_03_02_iter4` 23106621942347, `c27_03_03_iter4` 1064566992853522, `c28_03_01_iter4` 768719406567501, `c28_03_02_iter4` 161455258131643, `c28_03_03_iter4` 203709515823675 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter4`, `03_02_optimization_w_pred_value_existing_writer_iter4`, `03_03_capped_existing_writer_alerts_iter4` |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_iter4, **`EW_TERR_CALL_LIMIT` 51**, `EW_SELECTION` optimizer, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but not used for NBRx), `TOP_FIXED_EXISTING_WRITERS` 5000 (passed but not used in iteration 4). Task parameter of 03_02_iter4: **`CALL_BUDGET` 20000** (applied inside each territory bucket, as in 3.0) |
| Input of 03_01 | `counterfactuals_w_hcp_value` (02 output of run 1065961688305288) copied from `lgb_tweedie_round_B_best_v1/<cohort>/` into the new folder before the run: 884,178 rows per cohort, same `PRED_VALUE` sum (30,121.3 C27, 31,717.2 C28) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable (`kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable`), filtered on the cohort, `PROVIDER_ID` '0' removed |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable; 26,953 (C27) / 27,695 (C28) doctors are matched to a territory and enter the plan |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter4/<c27/c28>/` ("OUT"): `other_counterfactual_hcp_df_only_existing_writers` (optimizer input = all existing writers), `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary. No `top_5k_...` or `bottom_5k_...` files. New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Every row is `PRESCRIBER_CATEGORY` "Medium Prescriber".

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed High / Low existing writers | none | none |
| Rows with 0 / 1 / 2 calls | 13,524 / 6,855 / 7,365 | 14,092 / 7,055 / 7,350 |
| BH_IDs with 0 / 1 / 2 calls (highest over territories) | 12,932 / 6,739 / 7,282 | 13,488 / 6,946 / 7,261 |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended calls, existing writers | 21,585 (all optimizer) | 21,755 (all optimizer) |
| Max optimizer calls per territory | 51 (269 of 467 territories at 51) | 51 (291 of 467 territories at 51) |
| Rows per HCP x territory | 1 (no duplicates) | 1 (no duplicates) |
| Recommended calls, new writers (not rerun) | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

The plan has the same doctors as iteration 3 and run 1065961688305288 (grid totals 26,953 / 27,695 HCPs, 4,650 / 5,060 who wrote, 7,571 / 8,420 NBRx). The 20,000 budget is applied inside each territory bucket (3.0 behaviour), so it does not bind: the 51-per-territory limit sets the total (21,585 / 21,755 calls).

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers` (all existing writers in the plan, no 35-per-territory cap). Group 1 = 0 recommended calls; Group 2 = 1 or 2 recommended calls.

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,165 | 1,335 | 2,478 | 0.595 | 32.05% |
| NOT CALLED | 8,767 | 1,262 | 1,782 | 0.203 | 14.39% |
| **Total** | **12,932** | **2,597** | **4,260** | **0.329** | **20.08%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,245 | 1,109 | 1,950 | 0.459 | 26.12% |
| NOT CALLED | 9,776 | 944 | 1,361 | 0.139 | 9.66% |
| **Total** | **14,021** | **2,053** | **3,311** | **0.236** | **14.64%** |

Split by recommended calls

| Recommended calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| 0 | CALLED | 4,165 | 1,335 | 2,478 | 0.595 | 32.05% |
| 0 | NOT CALLED | 8,767 | 1,262 | 1,782 | 0.203 | 14.39% |
| **0** | **Total** | **12,932** | **2,597** | **4,260** | **0.329** | **20.08%** |
| 1 | CALLED | 2,119 | 616 | 1,157 | 0.546 | 29.07% |
| 1 | NOT CALLED | 4,620 | 523 | 790 | 0.171 | 11.32% |
| **1** | **Total** | **6,739** | **1,139** | **1,947** | **0.289** | **16.90%** |
| 2 | CALLED | 2,126 | 493 | 793 | 0.373 | 23.19% |
| 2 | NOT CALLED | 5,156 | 421 | 571 | 0.111 | 8.17% |
| **2** | **Total** | **7,282** | **914** | **1,364** | **0.187** | **12.55%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,641 | 1,532 | 2,794 | 0.602 | 33.01% |
| NOT CALLED | 8,847 | 1,426 | 2,098 | 0.237 | 16.12% |
| **Total** | **13,488** | **2,958** | **4,892** | **0.363** | **21.93%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,474 | 1,158 | 2,174 | 0.486 | 25.88% |
| NOT CALLED | 9,733 | 944 | 1,354 | 0.139 | 9.70% |
| **Total** | **14,207** | **2,102** | **3,528** | **0.248** | **14.80%** |

Split by recommended calls

| Recommended calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| 0 | CALLED | 4,641 | 1,532 | 2,794 | 0.602 | 33.01% |
| 0 | NOT CALLED | 8,847 | 1,426 | 2,098 | 0.237 | 16.12% |
| **0** | **Total** | **13,488** | **2,958** | **4,892** | **0.363** | **21.93%** |
| 1 | CALLED | 2,248 | 657 | 1,276 | 0.568 | 29.23% |
| 1 | NOT CALLED | 4,698 | 504 | 772 | 0.164 | 10.73% |
| **1** | **Total** | **6,946** | **1,161** | **2,048** | **0.295** | **16.71%** |
| 2 | CALLED | 2,226 | 501 | 898 | 0.403 | 22.51% |
| 2 | NOT CALLED | 5,035 | 440 | 582 | 0.116 | 8.74% |
| **2** | **Total** | **7,261** | **941** | **1,480** | **0.204** | **12.96%** |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: the new-writer rule did not change. Numbers are those of run 1065961688305288 (`lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`), the same as in `f2f_optimization_results.md` and `f2f_optimization_results_iter3.md`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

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

## 3. Change vs iteration 3, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

Iteration 3 = run 102718580447870 (`f2f_optimization_results_iter3.md`, best_v1_iter3: High 5,000 fixed at 1 call + Low 5,000 fixed at 0 + optimizer, 40 per territory). 3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`, best_v1: fixed top 5,000 + optimizer). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`, best_v1_ewtop). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`). Change = iteration 4 - comparison.

| Metric | Cohort | Iteration 3 | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | **Iteration 4** | Change vs iteration 3 | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers in the plan | C27 | 26,953 | 26,953 | 26,953 | 26,953 | 26,953 | +0 | +0 | +0 | +0 |
| Recommended calls, existing writers | C27 | 20,247 | 21,932 | 20,000 | 23,502 | 21,585 | +1,338 (+6.6%) | -347 (-1.6%) | +1,585 (+7.9%) | -1,917 (-8.2%) |
| Group 2 existing writers (HCPs) | C27 | 14,387 | 15,779 | 19,496 | 16,838 | 14,021 | -366 (-2.5%) | -1,758 (-11.1%) | -5,475 (-28.1%) | -2,817 (-16.7%) |
| Group 2 HCPs who wrote | C27 | 3,529 | 3,411 | 4,439 | 4,034 | 2,053 | -1,476 (-41.8%) | -1,358 (-39.8%) | -2,386 (-53.8%) | -1,981 (-49.1%) |
| **Group 2 actual NBRx** | C27 | 6,196 | 6,042 | 7,336 | 6,862 | **3,311** | **-2,885 (-46.6%)** | **-2,731 (-45.2%)** | **-4,025 (-54.9%)** | **-3,551 (-51.7%)** |
| Group 2 conversion rate | C27 | 24.53% | 21.62% | 22.77% | 23.96% | 14.64% | -9.89 pts | -6.98 pts | -8.13 pts | -9.32 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,375 | 1,529 | 235 | 714 | 4,260 | +2,885 | +2,731 | +4,025 | +3,546 |
| Existing writers in the plan | C28 | 27,695 | 27,695 | 27,695 | 27,676 | 27,695 | +0 | +0 | +0 | +19 |
| Recommended calls, existing writers | C28 | 20,535 | 22,046 | 20,000 | 23,520 | 21,755 | +1,220 (+5.9%) | -291 (-1.3%) | +1,755 (+8.8%) | -1,765 (-7.5%) |
| Group 2 existing writers (HCPs) | C28 | 14,612 | 15,866 | 19,490 | 16,833 | 14,207 | -405 (-2.8%) | -1,659 (-10.5%) | -5,283 (-27.1%) | -2,626 (-15.6%) |
| Group 2 HCPs who wrote | C28 | 3,749 | 3,587 | 4,791 | 4,363 | 2,102 | -1,647 (-43.9%) | -1,485 (-41.4%) | -2,689 (-56.1%) | -2,261 (-51.8%) |
| **Group 2 actual NBRx** | C28 | 6,800 | 6,609 | 8,113 | 7,655 | **3,528** | **-3,272 (-48.1%)** | **-3,081 (-46.6%)** | **-4,585 (-56.5%)** | **-4,127 (-53.9%)** |
| Group 2 conversion rate | C28 | 25.66% | 22.61% | 24.58% | 25.92% | 14.80% | -10.86 pts | -7.81 pts | -9.78 pts | -11.12 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,620 | 1,811 | 307 | 867 | 4,892 | +3,272 | +3,081 | +4,585 | +4,025 |

* **Iteration 4 is the weakest plan in both months.** Without the fixed top, Group 2 actual NBRx falls to 3,311 / 3,528, about half of iteration 3 (6,196 / 6,800) and of the 3.1 optimizer (6,042 / 6,609), with more calls than iteration 3. Group 1 now holds 56% / 58% of the existing-writer NBRx (4,260 of 7,571; 4,892 of 8,420).
* **The optimizer drops the strongest writers.** Of the 4,774 / 4,769 doctors that were the fixed top (High) in iteration 3, 2,745 / 2,801 (57% / 59%) get 0 calls in iteration 4 (C27: 1,172 get 1 call, 857 get 2; C28: 1,140 / 828).
* **Reason:** the optimizer picks HCPs by the predicted gain from a call (scenario 1 or 2 minus scenario 0), not by predicted NBRx. In NBA 3.1 this gain is about zero and noise: mean +0.0003 NBRx per HCP x territory, positive for only 31% of rows, and not related to the HCP's baseline predicted NBRx (correlation -0.02 C27, +0.00 C28). So the choice is close to random, and the fixed top was what made the earlier plans work.
* **Recommended doctors write less than the others.** Within the plan, NBRx per HCP falls with the recommendation: 0.329 / 0.363 at 0 calls, 0.289 / 0.295 at 1 call, 0.187 / 0.204 at 2 calls. Our test (recommended but not called vs called without a recommendation) is reversed: 9.66% vs 32.05% (C27) and 9.70% vs 33.01% (C28) wrote Kerendia; the reps' own off-plan picks write far more than the plan's picks.

## 4. What changed from the original methodology

**Original methodology (3.0 rule, kept in the 3.1 optimizer run).** The top 5,000 existing-writer rows by predicted NBRx with 1 call are fixed at 1 call (High); all other existing writers go to the optimizer (0 / 1 / 2 calls, at most 40 calls per territory, 15,000 budget inside each territory bucket). Iteration 3 also fixed the bottom 5,000 rows at 0 calls (Low).

**What changed**

| Item | Original methodology / iteration 3 | Iteration 4 |
| --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer); iteration 3 also Low (fixed 0 calls) | **Only the optimizer**: all existing writers, labelled Medium |
| Calls per territory (`EW_TERR_CALL_LIMIT`) | 40 optimizer calls (fixed top on top) | **51** (job parameter at run-now) |
| Budget (`CALL_BUDGET`) | 15,000, inside each territory bucket (did not bind) | **20,000** (task parameter of 03_02_iter4), inside each territory bucket (does not bind) |
| 03_01 | Saves `top_5k_...` (and `bottom_5k_...` in iteration 3) and `other_counterfactual_...` | Saves only `other_counterfactual_hcp_df_only_existing_writers` = all collapsed existing-writer rows; checks no rows / HCPs lost and 3 scenarios per HCP x territory |
| 03_02 | Optimizer output + fixed High (+ Low) rows | Optimizer output only; checks 1 row per HCP x territory and no HCP x territory lost; `EW_SELECTION` must be optimizer |
| 03_03 | High > Medium > Low per BH_ID | Same code; every row is Medium |
| Job | 26 tasks | 6 tasks added (`c27/c28_03_01_iter4` -> `_03_02_iter4` -> `_03_03_iter4`, no dependency on 01 / 02); existing tasks and job defaults unchanged |
| Unchanged | Model, scenarios (01, 02 output reused), optimizer (`run_f2f_optimization`), territory alignment, backtest, cap of 35 per territory for the alert list, new-writer rule | same |

**Limits**

* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* Iteration 4 uses more calls than iteration 3 (21,585 / 21,755 vs 20,247 / 20,535) and different limits (51 vs 40 per territory), so it is not an exact like-for-like test of removing the fixed groups (a 40-per-territory run without fixed groups was not done).
* The comparison with NBA 3.0 uses each version's own target variable and plan (27,676 vs 27,695 existing writers in C28), so small differences come from the inputs, not the selection rule.
