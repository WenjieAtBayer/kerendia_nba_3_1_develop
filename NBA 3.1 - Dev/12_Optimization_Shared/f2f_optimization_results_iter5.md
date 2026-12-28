# F2F call plan backtest, iteration 5: 0 or 1 call, all existing writers to the optimizer, exactly 39 calls per territory, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 5 keeps iteration 4's setup (no fixed High, no fixed Low, **all** existing writers go to the optimizer as "Medium Prescriber"). It changes two things: (1) only scenario 1 (0 calls) and scenario 2 (1 call) are kept; scenario 3 (2 calls) is dropped; (2) every territory gets **exactly 39 calls** (all its HCPs if it has 39 or fewer), so that Group 2 (F2F > 0) reaches about 17,000 HCPs. The budget is 20,000. New writers were not rerun. Iteration 4 is in `f2f_optimization_results_iter4.md` (unchanged).

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 567875950293897 (21 Dec 2026, SUCCESS). Partial run: only the 6 new tasks `c27/c28_03_01_iter5`, `_03_02_iter5`, `_03_03_iter5`; the other 32 tasks were not selected and are unchanged |
| Task runs | `c27_03_01_iter5` 323122348748348, `c27_03_02_iter5` 25930669972069, `c27_03_03_iter5` 635624236017718, `c28_03_01_iter5` 938206596137972, `c28_03_02_iter5` 307691481374766, `c28_03_03_iter5` 279197198954319 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter5`, `03_02_optimization_w_pred_value_existing_writer_iter5`, `03_03_capped_existing_writer_alerts_iter5` |
| Job parameters | `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `OPT_SUFFIX` best_v1_iter5, **`EW_TERR_CALL_LIMIT` 39**, `EW_SELECTION` optimizer, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`, `LRX_TABLE` V7 (passed but not used for NBRx), `TOP_FIXED_EXISTING_WRITERS` 5000 (passed but not used). Task parameter of 03_02_iter5: **`CALL_BUDGET` 20000** (applied inside each territory bucket, as in 3.0) |
| Input of 03_01 | `counterfactuals_w_hcp_value` (02 output of run 1065961688305288) copied from `lgb_tweedie_round_B_best_v1/<cohort>/` into the new folder before the run: 884,178 rows per cohort, same `PRED_VALUE` sum (30,121.3 C27, 31,717.2 C28) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | `KERENDIA_NBRX` of the NBA 3.1 target variable (`kerendia_nba_3_1_volume/notebook_output/target_variable/target_variable`), filtered on the cohort, `PROVIDER_ID` '0' removed |
| Existing writer | `IS_EXISTING_WRITER` of the same target variable; 26,953 (C27) / 27,695 (C28) doctors are matched to a territory and enter the plan |
| Called | Submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), `CALL_FLAG` = Called / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter5/<c27/c28>/` ("OUT"): `other_counterfactual_hcp_df_only_existing_writers` (optimizer input = all existing writers, 0 / 1 call rows only), `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary. New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation). Every row is `PRESCRIBER_CATEGORY` "Medium Prescriber".

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| Fixed High / Low existing writers | none | none |
| Optimizer input rows (HCP x territory x scenario) | 55,488 (27,744 HCP x territory, 2 scenarios each) | 56,994 (28,497 HCP x territory, 2 scenarios each) |
| Rows with 0 / 1 calls | 10,364 / 17,380 | 11,037 / 17,460 |
| BH_IDs with 0 / 1 calls (highest over territories) | 9,759 / 17,194 | 10,421 / 17,274 |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Recommended calls, existing writers | 17,380 (all optimizer) | 17,460 (all optimizer) |
| Territories with exactly 39 calls / with all their HCPs called (39 or fewer HCPs) | 375 / 92 (of 467) | 383 / 84 (of 467) |
| Territories off the rule min(39, HCPs) | 0 | 0 |
| Rows per HCP x territory | 1 (no duplicates) | 1 (no duplicates) |
| Recommended calls with a predicted gain <= 0 (forced calls) | 8,847 of 17,380 (50.9%) | 8,718 of 17,460 (49.9%) |
| Rows with a positive predicted gain left at 0 calls (territory full) | 163 | 176 |
| Recommended calls, new writers (not rerun) | 5,137 (5,065 BH_IDs) | 5,137 (5,065 BH_IDs) |
| Existing-writer actual NBRx in the grid = target sum for these HCPs | 7,571 = 7,571 | 8,420 = 8,420 |

The plan has the same doctors as iterations 3 and 4 and run 1065961688305288 (grid totals 26,953 / 27,695 HCPs, 4,650 / 5,060 who wrote, 7,571 / 8,420 NBRx). The 20,000 budget is applied inside each territory bucket (3.0 behaviour), so it does not bind; the 39-per-territory rule sets the total (17,380 / 17,460 calls). Group 2 = **17,194 / 17,274 HCPs**, +194 / +274 over the 17,000 target.

## 0b. Why the territory rule had to change (constraint suggestion)

* The shared optimizer (`00_optimizer_library` `run_f2f_optimization`) maximises total predicted NBRx with "at most" limits (calls per territory, budget). With only 0 / 1 calls, it gives a call only when the 1-call prediction is higher than the 0-call prediction. On the optimizer input that is 8,696 of 27,744 HCP x territory rows (8,554 BH_IDs) in C27 and 8,918 of 28,497 (8,764 BH_IDs) in C28. So with "at most" limits Group 2 tops out at about 8,500-8,800 HCPs, whatever the budget or territory limit.
* To reach about 17,000 HCPs, calls have to be forced. Iteration 5 adds a minimum per territory in 03_02_iter5 only: **at most 39 and at least min(39, HCPs in the territory)**, i.e. exactly 39 calls per territory. The shared library is not changed.
* Expected size by calls per territory (exactly K, from the predicted-gain ranking of the optimizer input):

| Calls per territory (K) | C27 Group 2 HCPs | C27 calls | C28 Group 2 HCPs | C28 calls |
| --- | --- | --- | --- | --- |
| 38 | 16,743 | 17,005 | 16,816 | 17,077 |
| **39 (this run)** | **17,194** | **17,380** | **17,274** | **17,460** |
| 40 | 17,470 | 17,746 | 17,563 | 17,838 |

* The 38 and 40 rows are estimates from the gain ranking; the 39 row is the actual run. Within each territory the optimizer still picks the 39 rows with the highest predicted gain, so all positive-gain rows are called first and the rest are filled with the least negative ones.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers` (all existing writers in the plan, no 35-per-territory cap). Group 1 = 0 recommended calls; Group 2 = 1 recommended call (2 calls are no longer possible, so no split by number of calls is needed).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,827 | 847 | 1,519 | 0.537 | 29.96% |
| NOT CALLED | 6,932 | 952 | 1,315 | 0.190 | 13.73% |
| **Total** | **9,759** | **1,799** | **2,834** | **0.290** | **18.43%** |

**Group 2: Recommended Calls = 1**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,583 | 1,597 | 2,909 | 0.521 | 28.60% |
| NOT CALLED | 11,611 | 1,254 | 1,828 | 0.157 | 10.80% |
| **Total** | **17,194** | **2,851** | **4,737** | **0.276** | **16.58%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 3,356 | 1,051 | 1,938 | 0.577 | 31.32% |
| NOT CALLED | 7,065 | 1,058 | 1,538 | 0.218 | 14.98% |
| **Total** | **10,421** | **2,109** | **3,476** | **0.334** | **20.24%** |

**Group 2: Recommended Calls = 1**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,759 | 1,639 | 3,030 | 0.526 | 28.46% |
| NOT CALLED | 11,515 | 1,312 | 1,914 | 0.166 | 11.39% |
| **Total** | **17,274** | **2,951** | **4,944** | **0.286** | **17.08%** |

## 2. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: the new-writer rule did not change. Numbers are those of run 1065961688305288 (`lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`), the same as in `f2f_optimization_results.md`, `_iter3.md` and `_iter4.md`. One row per BH_ID. Reactivated = Kerendia claim at any time up to the end of the lookback; brand new = never.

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

## 3. Change vs iteration 4, iteration 3, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

Iteration 4 = run 1063617390178550 (`f2f_optimization_results_iter4.md`, all existing writers to the optimizer, 0 / 1 / 2 calls, at most 51 per territory). Iteration 3 = run 102718580447870 (`f2f_optimization_results_iter3.md`, High 5,000 fixed at 1 call + Low 5,000 fixed at 0 + optimizer, 40 per territory). 3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`, fixed top 5,000 + optimizer). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`). Change = iteration 5 - comparison.

| Metric | Cohort | Iteration 4 | Iteration 3 | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | **Iteration 5** | Change vs iteration 4 | Change vs iteration 3 | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recommended calls, existing writers | C27 | 21,585 | 20,247 | 21,932 | 20,000 | 23,502 | 17,380 | -4,205 (-19.5%) | -2,867 (-14.2%) | -4,552 (-20.8%) | -2,620 (-13.1%) | -6,122 (-26.0%) |
| Group 2 existing writers (HCPs) | C27 | 14,021 | 14,387 | 15,779 | 19,496 | 16,838 | 17,194 | +3,173 (+22.6%) | +2,807 (+19.5%) | +1,415 (+9.0%) | -2,302 (-11.8%) | +356 (+2.1%) |
| Group 2 HCPs who wrote | C27 | 2,053 | 3,529 | 3,411 | 4,439 | 4,034 | 2,851 | +798 (+38.9%) | -678 (-19.2%) | -560 (-16.4%) | -1,588 (-35.8%) | -1,183 (-29.3%) |
| **Group 2 actual NBRx** | C27 | 3,311 | 6,196 | 6,042 | 7,336 | 6,862 | **4,737** | **+1,426 (+43.1%)** | **-1,459 (-23.5%)** | **-1,305 (-21.6%)** | **-2,599 (-35.4%)** | **-2,125 (-31.0%)** |
| Group 2 conversion rate | C27 | 14.64% | 24.53% | 21.62% | 22.77% | 23.96% | 16.58% | +1.94 pts | -7.95 pts | -5.04 pts | -6.19 pts | -7.38 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 4,260 | 1,375 | 1,529 | 235 | 714 | 2,834 | -1,426 | +1,459 | +1,305 | +2,599 | +2,120 |
| Recommended calls, existing writers | C28 | 21,755 | 20,535 | 22,046 | 20,000 | 23,520 | 17,460 | -4,295 (-19.7%) | -3,075 (-15.0%) | -4,586 (-20.8%) | -2,540 (-12.7%) | -6,060 (-25.8%) |
| Group 2 existing writers (HCPs) | C28 | 14,207 | 14,612 | 15,866 | 19,490 | 16,833 | 17,274 | +3,067 (+21.6%) | +2,662 (+18.2%) | +1,408 (+8.9%) | -2,216 (-11.4%) | +441 (+2.6%) |
| Group 2 HCPs who wrote | C28 | 2,102 | 3,749 | 3,587 | 4,791 | 4,363 | 2,951 | +849 (+40.4%) | -798 (-21.3%) | -636 (-17.7%) | -1,840 (-38.4%) | -1,412 (-32.4%) |
| **Group 2 actual NBRx** | C28 | 3,528 | 6,800 | 6,609 | 8,113 | 7,655 | **4,944** | **+1,416 (+40.1%)** | **-1,856 (-27.3%)** | **-1,665 (-25.2%)** | **-3,169 (-39.1%)** | **-2,711 (-35.4%)** |
| Group 2 conversion rate | C28 | 14.80% | 25.66% | 22.61% | 24.58% | 25.92% | 17.08% | +2.28 pts | -8.58 pts | -5.53 pts | -7.50 pts | -8.84 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 4,892 | 1,620 | 1,811 | 307 | 867 | 3,476 | -1,416 | +1,856 | +1,665 | +3,169 | +2,609 |

* **Better than iteration 4, still below every plan with a fixed top.** Group 2 actual NBRx rises to 4,737 / 4,944 (+43% / +40% vs iteration 4) because Group 2 is larger (17,194 / 17,274 HCPs), with about 4,200 fewer calls. It stays 22-25% below the 3.1 optimizer plan, 24-27% below iteration 3, and 31-35% below NBA 3.0.
* **The extra HCPs come from forced calls.** About half of the recommended calls (50.9% / 49.9%) go to HCP x territory rows where the 1-call prediction is not above the 0-call prediction. The optimizer cannot separate strong from weak writers on the predicted call gain, which is close to zero in NBA 3.1 (see iteration 4).
* **Group 2 writes less than Group 1.** Conversion 16.58% / 17.08% in Group 2 vs 18.43% / 20.24% in Group 1; NBRx per HCP 0.276 / 0.286 vs 0.290 / 0.334. Recommended but not called vs called without a recommendation: 10.80% vs 29.96% (C27) and 11.39% vs 31.32% (C28) wrote Kerendia.
* **Not like-for-like.** Iteration 5 uses 0 / 1 calls and about 17,400 calls; the other plans use 0 / 1 / 2 calls and 20,000-23,500 calls. A larger Group 2 by itself raises Group 2 NBRx.

## 4. What changed from the original methodology

**Original methodology (3.0 rule, kept in the 3.1 optimizer run).** The top 5,000 existing-writer rows by predicted NBRx with 1 call are fixed at 1 call (High); all other existing writers go to the optimizer (0 / 1 / 2 calls, at most 40 calls per territory, 15,000 budget inside each territory bucket). Iteration 3 also fixed the bottom 5,000 rows at 0 calls (Low). Iteration 4 sent all existing writers to the optimizer (0 / 1 / 2 calls, at most 51 per territory, 20,000 budget).

**What changed**

| Item | Original methodology / iterations 3-4 | Iteration 5 |
| --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer); iteration 3 also Low; iteration 4 only the optimizer | **Only the optimizer**: all existing writers, labelled Medium |
| Scenarios | 0 / 1 / 2 calls | **0 / 1 call** (scenario 3 = 2 calls dropped in 03_01_iter5) |
| Territory rule | At most 40 (51 in iteration 4) optimizer calls | **Exactly 39**: at most 39 and at least min(39, HCPs in the territory), set in 03_02_iter5 (`run_f2f_optimization_exact`); shared library unchanged |
| Budget (`CALL_BUDGET`) | 15,000 (20,000 in iteration 4), inside each territory bucket (did not bind) | **20,000**, inside each territory bucket (does not bind) |
| 03_01 | Saves `other_counterfactual_...` with 3 scenarios | Same rows with 0 / 1 call only; checks 2 scenarios per HCP x territory and no HCP x territory lost |
| 03_02 | Optimizer output (+ fixed rows) | Optimizer output only; checks 1 row per HCP x territory, no HCP dropped, every territory exactly min(39, HCPs) calls; prints the forced-call share |
| 03_03 | High > Medium > Low per BH_ID | Same code; every row is Medium |
| Job | 32 tasks | 6 tasks added (`c27/c28_03_01_iter5` -> `_03_02_iter5` -> `_03_03_iter5`); existing tasks and job defaults unchanged |
| Unchanged | Model, scenarios (01, 02 output reused), optimizer classes, territory alignment, backtest, cap of 35 per territory for the alert list, new-writer rule | same |

**Limits**

* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* About half of the Group 2 calls are forced (predicted gain <= 0); the 17,000 size comes from the territory rule, not from the model.
* Iteration 5 uses fewer calls and only 0 / 1 calls, so the comparison with the other plans is not like-for-like.
* The 38 / 40 rows of the K table are estimates from the gain ranking, not runs.
* New writers were not rerun; their numbers are from run 1065961688305288.
