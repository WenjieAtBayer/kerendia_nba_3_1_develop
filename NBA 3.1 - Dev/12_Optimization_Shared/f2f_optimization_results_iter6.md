# F2F call plan backtest, iteration 6: iteration 3 rules plus a cap of 2,500 two-call HCPs in Medium, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 6 keeps the iteration 3 groups for existing writers: **High** = top 5,000 rows by predicted NBRx with 1 call, fixed at 1 call (scenario 2); **Low** = from the remaining rows, the bottom 5,000 rows by predicted NBRx with 0 calls (scenario 1), fixed at 0 calls; **Medium** = all others, sent to the optimizer (0 / 1 / 2 calls). New in iteration 6: in Medium, **at most 2,500 rows can get 2 calls (scenario 3)** per cohort. The cap is split across the optimizer's territory buckets in proportion to the Medium HCPs in each bucket. The only other limit is 40 calls per territory; the 15,000 budget per bucket never binds. New writers were not rerun. Comparison: `f2f_optimization_results_iter3.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 36433472141445 (21 Dec 2026, SUCCESS after repair 912396557121685). Partial run: only the 6 new tasks `c27/c28_03_01_iter6`, `_03_02_iter6`, `_03_03_iter6`; other tasks not selected and unchanged. The first attempt of `_03_02_iter6` failed after the optimizer had solved all buckets, in a summary line (`sum` overwritten by the PySpark `sum` from `%run`); fixed with `builtins.sum`, no logic change, and only 03_02 / 03_03 were rerun |
| Task runs | `c27_03_01_iter6` 451327068052752, `c27_03_02_iter6` 522223572868141, `c27_03_03_iter6` 647213672973292, `c28_03_01_iter6` 234699203001028, `c28_03_02_iter6` 476466523169528, `c28_03_03_iter6` 188058361277129 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter6`, `03_02_optimization_w_pred_value_existing_writer_iter6`, `03_03_capped_existing_writer_alerts_iter6` |
| Job parameters | Same as iteration 3 except `OPT_SUFFIX` best_v1_iter6: `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `TOP_FIXED_EXISTING_WRITERS` 5000, `BOTTOM_FIXED_EXISTING_WRITERS` 5000, `EW_SELECTION` optimizer, `EW_TERR_CALL_LIMIT` 40, budget 15,000 per bucket, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`. Task parameter `TWO_CALL_CAP` 2500 (new widget in 03_02_iter6) |
| 2-call cap | 2,500 **HCP x territory rows** with 2 calls in Medium, per cohort. Split across the 466 territory buckets by their Medium HCP count (largest remainder; sum = 2,500, shares 1 to 18 rows), and added to each bucket's optimizer as a constraint (rows with 2 calls <= share). The unit (rows, not doctors) is my choice, as the question was not answered; the distinct doctors with 2 calls are also shown below |
| Input of 03_01 | `counterfactuals_w_hcp_value` copied from `lgb_tweedie_round_B_best_v1_iter3/<cohort>/`: 884,178 rows per cohort, identical (exceptAll 0). The 03_01 outputs (High, Low, optimizer input) are identical to iteration 3 |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx, existing writer, called | As in iteration 3: `KERENDIA_NBRX` and `IS_EXISTING_WRITER` of the NBA 3.1 target variable; called = submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`) |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter6/<c27/c28>/` ("OUT"): `top_5k_...`, `bottom_5k_...`, `other_counterfactual_...`, **`two_call_cap_by_bucket`** (new), `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary. New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation; category High if any territory is High, else Medium if any is Medium, else Low).

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| High: fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Low: fixed bottom existing writers (0 calls each) | 5,000 rows (4,934 BH_IDs) | 5,000 rows (4,941 BH_IDs) |
| Medium: optimizer rows with 0 / 1 / 2 calls | 8,204 / 7,087 / 2,453 (iter3: 7,983 / 4,275 / 5,486) | 8,632 / 7,406 / 2,459 (iter3: 8,506 / 4,447 / 5,544) |
| Medium rows with 2 calls vs cap | 2,453 <= 2,500 (2,407 BH_IDs) | 2,459 <= 2,500 (2,398 BH_IDs) |
| Buckets at their 2-call share / over it | 444 of 466 / 0 | 446 of 466 / 0 |
| Recommended calls, existing writers | 16,993 (5,000 fixed + 11,993 optimizer) | 17,324 (5,000 fixed + 12,324 optimizer) |
| Max optimizer calls per territory (Medium) | 40 (61 of 467 territories at 40; iter3: 185) | 40 (69 of 467 at 40; iter3: 205) |
| Rows per HCP x territory | 1 (no duplicates; 17,744 Medium rows = optimizer input) | 1 (no duplicates; 18,497 Medium rows = optimizer input) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Existing-writer actual NBRx in the grid | 7,571 (same as iter3) | 8,420 (same as iter3) |

The cap binds: almost every bucket uses its full share, and the total stays slightly below 2,500 because 22 / 20 buckets do not use all of theirs. With fewer 2-call rows, the optimizer moves Medium doctors to 1 call (4,275 -> 7,087 in C27) but uses 3,254 / 3,211 fewer calls than iteration 3, and the 40-per-territory limit now binds in far fewer territories.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls (Low + Medium with 0 calls); Group 2 = 1 or more (High + Medium with 1 or 2 calls).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,740 | 461 | 607 | 0.222 | 16.82% |
| NOT CALLED | 10,051 | 673 | 778 | 0.077 | 6.70% |
| **Total** | **12,791** | **1,134** | **1,385** | **0.108** | **8.87%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,670 | 1,983 | 3,821 | 0.674 | 34.97% |
| NOT CALLED | 8,492 | 1,533 | 2,365 | 0.278 | 18.05% |
| **Total** | **14,162** | **3,516** | **6,186** | **0.437** | **24.83%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| High (fixed top) | 1 | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| **High (fixed top)** | all | **Total** | **4,774** | **2,450** | **4,844** | **1.015** | **51.32%** |
| Medium (optimizer) | 0 | CALLED | 2,433 | 447 | 593 | 0.244 | 18.37% |
| Medium (optimizer) | 0 | NOT CALLED | 5,424 | 621 | 726 | 0.134 | 11.45% |
| Medium (optimizer) | 1 | CALLED | 2,150 | 361 | 476 | 0.221 | 16.79% |
| Medium (optimizer) | 1 | NOT CALLED | 4,831 | 498 | 598 | 0.124 | 10.31% |
| Medium (optimizer) | 2 | CALLED | 778 | 82 | 110 | 0.141 | 10.54% |
| Medium (optimizer) | 2 | NOT CALLED | 1,629 | 125 | 158 | 0.097 | 7.67% |
| **Medium (optimizer)** | all | **Total** | **17,245** | **2,134** | **2,661** | **0.154** | **12.37%** |
| Low (fixed bottom) | 0 | CALLED | 307 | 14 | 14 | 0.046 | 4.56% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,627 | 52 | 52 | 0.011 | 1.12% |
| **Low (fixed bottom)** | all | **Total** | **4,934** | **66** | **66** | **0.013** | **1.34%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 3,037 | 524 | 661 | 0.218 | 17.25% |
| NOT CALLED | 10,186 | 768 | 909 | 0.089 | 7.54% |
| **Total** | **13,223** | **1,292** | **1,570** | **0.119** | **9.77%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,078 | 2,166 | 4,307 | 0.709 | 35.64% |
| NOT CALLED | 8,394 | 1,602 | 2,543 | 0.303 | 19.09% |
| **Total** | **14,472** | **3,768** | **6,850** | **0.473** | **26.04%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| High (fixed top) | 1 | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| **High (fixed top)** | all | **Total** | **4,769** | **2,593** | **5,400** | **1.132** | **54.37%** |
| Medium (optimizer) | 0 | CALLED | 2,731 | 516 | 650 | 0.238 | 18.89% |
| Medium (optimizer) | 0 | NOT CALLED | 5,551 | 719 | 859 | 0.155 | 12.95% |
| Medium (optimizer) | 1 | CALLED | 2,438 | 401 | 506 | 0.208 | 16.45% |
| Medium (optimizer) | 1 | NOT CALLED | 4,867 | 529 | 642 | 0.132 | 10.87% |
| Medium (optimizer) | 2 | CALLED | 774 | 104 | 130 | 0.168 | 13.44% |
| Medium (optimizer) | 2 | NOT CALLED | 1,624 | 141 | 172 | 0.106 | 8.68% |
| **Medium (optimizer)** | all | **Total** | **17,985** | **2,410** | **2,959** | **0.165** | **13.40%** |
| Low (fixed bottom) | 0 | CALLED | 306 | 8 | 11 | 0.036 | 2.61% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,635 | 49 | 50 | 0.011 | 1.06% |
| **Low (fixed bottom)** | all | **Total** | **4,941** | **57** | **61** | **0.012** | **1.15%** |

## 2. Distribution of 0 / 1 / 2 recommended calls

Rows = HCP x territory rows of the optimizer output; doctors = BH_ID with its highest recommendation over its territories. Existing writers: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` (iteration 6). New writers: `lgb_tweedie_round_B_best_v1/<cohort>/nbrx_results_after_optimization_w_pred_value_only_new_writers` (run 1065961688305288, top-pred rule, not rerun; the new-writer rule gives only 0 or 1 call).

| Writer type | Cohort | Unit | 0 calls | 1 call | 2 calls | Total | Recommended calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers | C27 | Rows | 13,204 (47.6%) | 12,087 (43.6%) | 2,453 (8.8%) | 27,744 | 16,993 |
| Existing writers | C27 | Doctors (BH_ID) | 12,791 (47.5%) | 11,755 (43.6%) | 2,407 (8.9%) | 26,953 | |
| Existing writers | C28 | Rows | 13,632 (47.8%) | 12,406 (43.5%) | 2,459 (8.6%) | 28,497 | 17,324 |
| Existing writers | C28 | Doctors (BH_ID) | 13,223 (47.7%) | 12,074 (43.6%) | 2,398 (8.7%) | 27,695 | |
| New writers | C27 | Rows | 32,711 (86.4%) | 5,137 (13.6%) | 0 | 37,848 | 5,137 |
| New writers | C27 | Doctors (BH_ID) | 32,057 (86.4%) | 5,065 (13.6%) | 0 | 37,122 | |
| New writers | C28 | Rows | 33,587 (86.7%) | 5,137 (13.3%) | 0 | 38,724 | 5,137 |
| New writers | C28 | Doctors (BH_ID) | 32,922 (86.7%) | 5,065 (13.3%) | 0 | 37,987 | |

Iteration 3 existing writers for comparison: rows 12,983 / 9,275 / 5,486 (C27) and 13,506 / 9,447 / 5,544 (C28); doctors 12,566 / 8,955 / 5,432 and 13,083 / 9,144 / 5,468. The cap cuts the 2-call doctors from 5,432 / 5,468 to 2,407 / 2,398 and moves them mainly to 1 call.

## 3. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: identical to section 2 of `f2f_optimization_results_iter3.md` (run 1065961688305288, `lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`). Totals: C27 Group 1 32,057 HCPs / 883 NBRx, Group 2 5,065 HCPs / 555 NBRx (8.83%); C28 Group 1 32,922 / 905, Group 2 5,065 / 528 (8.37%).

## 4. Change vs iteration 3, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`). Iteration 3 = run 102718580447870 (`f2f_optimization_results_iter3.md`). Change = iteration 6 - comparison.

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 3 | **Iteration 6** | Change vs iteration 3 | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recommended calls, existing writers | C27 | 21,932 | 20,000 | 23,502 | 20,247 | 16,993 | -3,254 (-16.1%) | -4,939 (-22.5%) | -3,007 (-15.0%) | -6,509 (-27.7%) |
| Group 2 existing writers (HCPs) | C27 | 15,779 | 19,496 | 16,838 | 14,387 | 14,162 | -225 (-1.6%) | -1,617 (-10.2%) | -5,334 (-27.4%) | -2,676 (-15.9%) |
| Group 2 HCPs who wrote | C27 | 3,411 | 4,439 | 4,034 | 3,529 | 3,516 | -13 (-0.4%) | +105 (+3.1%) | -923 (-20.8%) | -518 (-12.8%) |
| **Group 2 actual NBRx** | C27 | 6,042 | 7,336 | 6,862 | 6,196 | **6,186** | **-10 (-0.2%)** | **+144 (+2.4%)** | **-1,150 (-15.7%)** | **-676 (-9.9%)** |
| NBRx of the picks outside the fixed top | C27 | 1,198 | 2,492 | 2,198 | 1,352 | 1,342 | -10 (-0.7%) | +144 (+12.0%) | -1,150 (-46.1%) | -856 (-38.9%) |
| Group 2 conversion rate | C27 | 21.62% | 22.77% | 23.96% | 24.53% | 24.83% | +0.30 pts | +3.21 pts | +2.06 pts | +0.87 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,529 | 235 | 714 | 1,375 | 1,385 | +10 | -144 | +1,150 | +671 |
| Recommended calls, existing writers | C28 | 22,046 | 20,000 | 23,520 | 20,535 | 17,324 | -3,211 (-15.6%) | -4,722 (-21.4%) | -2,676 (-13.4%) | -6,196 (-26.3%) |
| Group 2 existing writers (HCPs) | C28 | 15,866 | 19,490 | 16,833 | 14,612 | 14,472 | -140 (-1.0%) | -1,394 (-8.8%) | -5,018 (-25.7%) | -2,361 (-14.0%) |
| Group 2 HCPs who wrote | C28 | 3,587 | 4,791 | 4,363 | 3,749 | 3,768 | +19 (+0.5%) | +181 (+5.0%) | -1,023 (-21.4%) | -595 (-13.6%) |
| **Group 2 actual NBRx** | C28 | 6,609 | 8,113 | 7,655 | 6,800 | **6,850** | **+50 (+0.7%)** | **+241 (+3.6%)** | **-1,263 (-15.6%)** | **-805 (-10.5%)** |
| NBRx of the picks outside the fixed top | C28 | 1,209 | 2,713 | 2,357 | 1,400 | 1,450 | +50 (+3.6%) | +241 (+19.9%) | -1,263 (-46.6%) | -907 (-38.5%) |
| Group 2 conversion rate | C28 | 22.61% | 24.58% | 25.92% | 25.66% | 26.04% | +0.38 pts | +3.43 pts | +1.46 pts | +0.12 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,811 | 307 | 867 | 1,620 | 1,570 | -50 | -241 | +1,263 | +703 |

* **Same NBRx with about 3,200 fewer calls.** Compared with iteration 3, Group 2 NBRx is almost unchanged (-10 in C27, +50 in C28) while existing-writer calls drop by 16% (20,247 -> 16,993; 20,535 -> 17,324). The doctors in Group 2 are nearly the same (14,162 vs 14,387; 14,472 vs 14,612); mostly their number of calls changed.
* **Second calls were not paying off.** In iteration 3, Medium doctors with 2 calls were the weakest Medium group (not called: 0.098 / 0.107 NBRx per HCP). Removing about 3,000 of them from 2 calls costs no NBRx, which is consistent with the near-zero predicted call effect of the 3.1 model.
* **Still well below top-pred and NBA 3.0** on Group 2 NBRx (-1,150 / -1,263 vs top-pred, -676 / -805 vs NBA 3.0), but with the fewest calls of all plans and the highest Group 2 conversion rate (24.83% / 26.04%).
* Our test (recommended but not called vs called without a recommendation): 18.05% vs 16.82% (C27) and 19.09% vs 17.25% (C28) wrote Kerendia, close to iteration 3 (17.78% vs 16.92%; 18.72% vs 17.71%).

## 5. What changed from iteration 3

| Item | Iteration 3 | Iteration 6 |
| --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer) + Low (fixed 0 calls) | same |
| 2-call limit in Medium | none (5,486 / 5,544 rows with 2 calls) | **at most 2,500 rows with 2 calls per cohort**, split across the 466 buckets by Medium HCP count (largest remainder), one constraint per bucket |
| 03_01 | iter3 | copy, logic unchanged (outputs identical to iteration 3) |
| 03_02 | `run_f2f_optimization` from `00_optimizer_library` | local `run_f2f_optimization_two_call_cap`: same parameters and buckets, plus the `two_call_cap` global constraint on `IS_2_CALLS`; new widget `TWO_CALL_CAP` (2500); saves `two_call_cap_by_bucket`; checks: cap per bucket and per cohort, 40 per territory, 1 row per HCP x territory, no row lost. Shared library unchanged |
| 03_03 | iter3 | copy, logic unchanged |
| Job | 38 tasks | 6 tasks added (`c27/c28_03_01_iter6` -> `_03_02_iter6` -> `_03_03_iter6`); now 44 tasks; other tasks and job defaults unchanged |
| Unchanged | Model, scenarios, fixed top / bottom 5,000, 40 calls per territory, 15,000 per bucket, territory alignment, backtest, new-writer rule | same |

**Limits**

* The cap counts HCP x territory rows. A cap on doctors (BH_ID) would allow slightly more rows (2,453 rows = 2,407 doctors in C27).
* Splitting the cap by bucket size is not the same as one cohort-wide cap: a single cap could move 2-call slots to the buckets with the highest predicted gain. 22 / 20 buckets leave part of their share unused.
* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* The comparison with NBA 3.0 uses each version's own target variable.
