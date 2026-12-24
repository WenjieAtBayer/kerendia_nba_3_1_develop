# F2F call plan backtest, iteration 7: no Low group, cap of 2,500 two-call rows in Medium, 45 calls per territory, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026. Iteration 7 changes three things from iteration 6 for existing writers: **no Low group** (nobody is fixed at 0 calls), the optimizer may give **up to 45 calls per territory** (was 40), and the call budget per bucket is raised in the same proportion (**16,875** = 15,000 x 45 / 40). Groups: **High** = top 5,000 rows by predicted NBRx with 1 call, fixed at 1 call (scenario 2); **Medium** = all other existing writers, sent to the optimizer (0 / 1 / 2 calls), now including the 5,000 rows that were Low in iterations 3 to 6. As in iteration 6, **at most 2,500 Medium rows can get 2 calls (scenario 3)** per cohort, split across the territory buckets by Medium HCP count. 45 is an upper limit, not a target: a territory can get 0 to 45 optimizer calls. New writers were not rerun. Comparison: `f2f_optimization_results_iter6.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914, run 135804296168086 (21 Dec 2026, SUCCESS). Partial run: only the 6 new tasks `c27/c28_03_01_iter7`, `_03_02_iter7`, `_03_03_iter7`; other tasks not selected and unchanged |
| Task runs | `c27_03_01_iter7` 261604594144229, `c27_03_02_iter7` 302770174823917, `c27_03_03_iter7` 478636669264373, `c28_03_01_iter7` 46517046687616, `c28_03_02_iter7` 1076236884416946, `c28_03_03_iter7` 288221820010123 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter7`, `03_02_optimization_w_pred_value_existing_writer_iter7`, `03_03_capped_existing_writer_alerts_iter7` |
| Job parameters | Same as iteration 6 except `OPT_SUFFIX` best_v1_iter7 and `EW_TERR_CALL_LIMIT` **45**: `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_SELECTION` optimizer, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`. Task parameters on 03_02: `TWO_CALL_CAP` 2500, `CALL_BUDGET` **16875**. No bottom / Low parameter is used |
| 2-call cap | 2,500 **HCP x territory rows** with 2 calls in Medium, per cohort. Split across the 466 territory buckets by their Medium HCP count (largest remainder; sum = 2,500, shares 1 to 21 rows in C27, 1 to 20 in C28), one constraint per bucket (rows with 2 calls <= share) |
| Call budget | 16,875 per bucket. A bucket holds about 1 territory (466 buckets, 467 territories), so it needs at most 45 calls: the budget does not bind; the 45-per-territory limit does |
| Input of 03_01 | `counterfactuals_w_hcp_value` copied from `lgb_tweedie_round_B_best_v1_iter6/<cohort>/`: 884,178 rows per cohort, identical (exceptAll 0 both ways) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx, existing writer, called | As in iteration 6: `KERENDIA_NBRX` and `IS_EXISTING_WRITER` of the NBA 3.1 target variable; called = submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`) |
| Outputs | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter7/<c27/c28>/` ("OUT"): `top_5k_...`, `other_counterfactual_...`, `two_call_cap_by_bucket`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary (no `bottom_5k_...`). New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation; category High if any territory is High, else Medium).

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| High: fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Low: fixed bottom existing writers | none (iteration 6: 5,000 rows) | none (iteration 6: 5,000 rows) |
| Medium: optimizer rows with 0 / 1 / 2 calls | 10,325 / 9,951 / 2,468 (iter6: 8,204 / 7,087 / 2,453) | 10,794 / 10,233 / 2,470 (iter6: 8,632 / 7,406 / 2,459) |
| Medium rows with 2 calls vs cap | 2,468 <= 2,500 (2,416 BH_IDs) | 2,470 <= 2,500 (2,412 BH_IDs) |
| Buckets at their 2-call share / over it | 452 of 466 / 0 | 456 of 466 / 0 |
| Recommended calls, existing writers | 19,887 (5,000 fixed + 14,887 optimizer) | 20,173 (5,000 fixed + 15,173 optimizer) |
| Max optimizer calls per territory (Medium) | 45 (94 of 467 territories at 45; iter6: 61 at 40) | 45 (109 of 467 at 45; iter6: 69 at 40) |
| Max calls per bucket vs budget | 45 <= 16,875 | 45 <= 16,875 |
| Rows per HCP x territory | 1 (no duplicates; 22,744 Medium rows = optimizer input) | 1 (no duplicates; 23,497 Medium rows = optimizer input) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Existing-writer actual NBRx in the grid | 7,571 (same as iter6) | 8,420 (same as iter6) |

The former Low rows now go to the optimizer: of the 5,000 iteration 6 Low rows, 3,213 get calls in C27 (2,983 with 1 call, 230 with 2; 3,443 calls) and 3,181 in C28 (2,961 / 220; 3,401 calls). Optimizer calls rise from 11,993 to 14,887 (C27) and 12,324 to 15,173 (C28). The 2-call cap still binds in almost every bucket.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended calls (Medium with 0 calls); Group 2 = 1 or more (High + Medium with 1 or 2 calls).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,627 | 464 | 616 | 0.234 | 17.66% |
| NOT CALLED | 7,318 | 667 | 778 | 0.106 | 9.11% |
| **Total** | **9,945** | **1,131** | **1,394** | **0.140** | **11.37%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,783 | 1,980 | 3,812 | 0.659 | 34.24% |
| NOT CALLED | 11,225 | 1,539 | 2,365 | 0.211 | 13.71% |
| **Total** | **17,008** | **3,519** | **6,177** | **0.363** | **20.69%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| High (fixed top) | 1 | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| **High (fixed top)** | **all** | **Total** | **4,774** | **2,450** | **4,844** | **1.015** | **51.32%** |
| Medium (optimizer) | 0 | CALLED | 2,627 | 464 | 616 | 0.234 | 17.66% |
| Medium (optimizer) | 0 | NOT CALLED | 7,318 | 667 | 778 | 0.106 | 9.11% |
| Medium (optimizer) | 1 | CALLED | 2,347 | 376 | 494 | 0.210 | 16.02% |
| Medium (optimizer) | 1 | NOT CALLED | 7,471 | 509 | 608 | 0.081 | 6.81% |
| Medium (optimizer) | 2 | CALLED | 694 | 64 | 83 | 0.120 | 9.22% |
| Medium (optimizer) | 2 | NOT CALLED | 1,722 | 120 | 148 | 0.086 | 6.97% |
| **Medium (optimizer)** | **all** | **Total** | **22,179** | **2,200** | **2,727** | **0.123** | **9.92%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,957 | 548 | 694 | 0.235 | 18.53% |
| NOT CALLED | 7,458 | 770 | 921 | 0.123 | 10.32% |
| **Total** | **10,415** | **1,318** | **1,615** | **0.155** | **12.65%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,158 | 2,142 | 4,274 | 0.694 | 34.78% |
| NOT CALLED | 11,122 | 1,600 | 2,531 | 0.228 | 14.39% |
| **Total** | **17,280** | **3,742** | **6,805** | **0.394** | **21.66%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| High (fixed top) | 1 | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| **High (fixed top)** | **all** | **Total** | **4,769** | **2,593** | **5,400** | **1.132** | **54.37%** |
| Medium (optimizer) | 0 | CALLED | 2,957 | 548 | 694 | 0.235 | 18.53% |
| Medium (optimizer) | 0 | NOT CALLED | 7,458 | 770 | 921 | 0.123 | 10.32% |
| Medium (optimizer) | 1 | CALLED | 2,576 | 397 | 496 | 0.193 | 15.41% |
| Medium (optimizer) | 1 | NOT CALLED | 7,523 | 536 | 640 | 0.085 | 7.12% |
| Medium (optimizer) | 2 | CALLED | 716 | 84 | 107 | 0.149 | 11.73% |
| Medium (optimizer) | 2 | NOT CALLED | 1,696 | 132 | 162 | 0.096 | 7.78% |
| **Medium (optimizer)** | **all** | **Total** | **22,926** | **2,467** | **3,020** | **0.132** | **10.76%** |

## 2. Distribution of 0 / 1 / 2 recommended calls

Rows = HCP x territory rows of the optimizer output; doctors = BH_ID with its highest recommendation over its territories. Existing writers: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` (iteration 7). New writers: `lgb_tweedie_round_B_best_v1/<cohort>/nbrx_results_after_optimization_w_pred_value_only_new_writers` (run 1065961688305288, top-pred rule, not rerun; the new-writer rule gives only 0 or 1 call).

| Writer type | Cohort | Unit | 0 calls | 1 call | 2 calls | Total | Recommended calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers | C27 | Rows | 10,325 (37.2%) | 14,951 (53.9%) | 2,468 (8.9%) | 27,744 | 19,887 |
| Existing writers | C27 | Doctors (BH_ID) | 9,945 (36.9%) | 14,592 (54.1%) | 2,416 (9.0%) | 26,953 | |
| Existing writers | C28 | Rows | 10,794 (37.9%) | 15,233 (53.5%) | 2,470 (8.7%) | 28,497 | 20,173 |
| Existing writers | C28 | Doctors (BH_ID) | 10,415 (37.6%) | 14,868 (53.7%) | 2,412 (8.7%) | 27,695 | |
| New writers | C27 | Rows | 32,711 (86.4%) | 5,137 (13.6%) | 0 | 37,848 | 5,137 |
| New writers | C27 | Doctors (BH_ID) | 32,057 (86.4%) | 5,065 (13.6%) | 0 | 37,122 | |
| New writers | C28 | Rows | 33,587 (86.7%) | 5,137 (13.3%) | 0 | 38,724 | 5,137 |
| New writers | C28 | Doctors (BH_ID) | 32,922 (86.7%) | 5,065 (13.3%) | 0 | 37,987 | |

Iteration 6 existing writers for comparison: rows 13,204 / 12,087 / 2,453 (C27) and 13,632 / 12,406 / 2,459 (C28); doctors 12,791 / 11,755 / 2,407 and 13,223 / 12,074 / 2,398. About 2,850 doctors per cohort move from 0 to 1 call; 2-call doctors stay near the cap.

## 3. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: identical to section 2 of `f2f_optimization_results_iter3.md` (run 1065961688305288, `lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`). Totals: C27 Group 1 32,057 HCPs / 883 NBRx, Group 2 5,065 HCPs / 555 NBRx (8.83%); C28 Group 1 32,922 / 905, Group 2 5,065 / 528 (8.37%).

## 4. Change vs iteration 6, iteration 3, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`; also no Low group, but no 2-call cap and 40 per territory). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`). Iteration 3 = run 102718580447870; iteration 6 = run 36433472141445. Change = iteration 7 - comparison.

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 3 | Iteration 6 | **Iteration 7** | Change vs iteration 6 | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recommended calls, existing writers | C27 | 21,932 | 20,000 | 23,502 | 20,247 | 16,993 | **19,887** | +2,894 (+17.0%) | -2,045 (-9.3%) | -113 (-0.6%) | -3,615 (-15.4%) |
| Group 2 existing writers (HCPs) | C27 | 15,779 | 19,496 | 16,838 | 14,387 | 14,162 | **17,008** | +2,846 (+20.1%) | +1,229 (+7.8%) | -2,488 (-12.8%) | +170 (+1.0%) |
| Group 2 HCPs who wrote | C27 | 3,411 | 4,439 | 4,034 | 3,529 | 3,516 | **3,519** | +3 (+0.1%) | +108 (+3.2%) | -920 (-20.7%) | -515 (-12.8%) |
| **Group 2 actual NBRx** | C27 | 6,042 | 7,336 | 6,862 | 6,196 | 6,186 | **6,177** | **-9 (-0.1%)** | **+135 (+2.2%)** | **-1,159 (-15.8%)** | **-685 (-10.0%)** |
| NBRx of the picks outside the fixed top | C27 | 1,198 | 2,492 | 2,198 | 1,352 | 1,342 | **1,333** | -9 (-0.7%) | +135 (+11.3%) | -1,159 (-46.5%) | -865 (-39.4%) |
| Group 2 conversion rate | C27 | 21.62% | 22.77% | 23.96% | 24.53% | 24.83% | **20.69%** | -4.14 pts | -0.93 pts | -2.08 pts | -3.27 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,529 | 235 | 714 | 1,375 | 1,385 | **1,394** | +9 | -135 | +1,159 | +680 |
| Recommended calls, existing writers | C28 | 22,046 | 20,000 | 23,520 | 20,535 | 17,324 | **20,173** | +2,849 (+16.4%) | -1,873 (-8.5%) | +173 (+0.9%) | -3,347 (-14.2%) |
| Group 2 existing writers (HCPs) | C28 | 15,866 | 19,490 | 16,833 | 14,612 | 14,472 | **17,280** | +2,808 (+19.4%) | +1,414 (+8.9%) | -2,210 (-11.3%) | +447 (+2.7%) |
| Group 2 HCPs who wrote | C28 | 3,587 | 4,791 | 4,363 | 3,749 | 3,768 | **3,742** | -26 (-0.7%) | +155 (+4.3%) | -1,049 (-21.9%) | -621 (-14.2%) |
| **Group 2 actual NBRx** | C28 | 6,609 | 8,113 | 7,655 | 6,800 | 6,850 | **6,805** | **-45 (-0.7%)** | **+196 (+3.0%)** | **-1,308 (-16.1%)** | **-850 (-11.1%)** |
| NBRx of the picks outside the fixed top | C28 | 1,209 | 2,713 | 2,357 | 1,400 | 1,450 | **1,405** | -45 (-3.1%) | +196 (+16.2%) | -1,308 (-48.2%) | -952 (-40.4%) |
| Group 2 conversion rate | C28 | 22.61% | 24.58% | 25.92% | 25.66% | 26.04% | **21.66%** | -4.38 pts | -0.95 pts | -2.92 pts | -4.26 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,811 | 307 | 867 | 1,620 | 1,570 | **1,615** | +45 | -196 | +1,308 | +748 |

* **About 2,850 more calls, no more NBRx.** Compared with iteration 6, existing-writer calls rise by 17% (16,993 -> 19,887; 17,324 -> 20,173) and Group 2 gains about 2,800 doctors, but Group 2 NBRx is flat (-9 in C27, -45 in C28) and the doctors who wrote are unchanged (+3 / -26).
* **The extra calls go to the weakest doctors.** Most new 1-call picks are former Low doctors (3,213 / 3,181 of the 5,000 Low rows now get calls). In iteration 6 the whole Low group wrote only 66 / 61 NBRx. Medium 1-call doctors not called now write 0.081 / 0.085 NBRx per HCP (iteration 6: 0.124 / 0.132).
* **Conversion drops.** Group 2 conversion falls from 24.83% / 26.04% to 20.69% / 21.66%, below the 3.1 optimizer baseline (21.62% / 22.61%). Group 2 NBRx stays +135 / +196 above that baseline with about 2,000 fewer calls, because the 2-call cap is kept.
* **The 45-call limit binds in few territories**: 94 / 109 of 467 territories reach 45. Most territories stop below the limit.
* Our test (recommended but not called vs called without a recommendation): 13.71% vs 17.66% (C27) and 14.39% vs 18.53% (C28) wrote Kerendia; in iteration 6 it was 18.05% vs 16.82% and 19.09% vs 17.25%. With the weak doctors now recommended, the recommended-not-called group is weaker than the called-without-recommendation group.

## 5. What changed from iteration 6

| Item | Iteration 6 | Iteration 7 |
| --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer) + Low (fixed 0 calls) | **High (fixed 1 call) + Medium (optimizer); no Low group** |
| Calls per territory (Medium) | at most 40 | **at most 45** (upper limit, no minimum) |
| Call budget per bucket | 15,000 | **16,875** (15,000 x 45 / 40; does not bind) |
| 2-call limit in Medium | at most 2,500 rows per cohort, split by Medium HCP count | same rule; shares change because Medium is larger (22,744 / 23,497 rows vs 17,744 / 18,497) |
| 03_01 | Low split and its checks | copy without the Low split; saves High and optimizer input only; new check that every existing writer is High or in the optimizer input |
| 03_02 | loads and appends Low rows | does not load or append Low rows; output has High and Medium only; `CALL_BUDGET` 16875 as task parameter |
| 03_03 | iter6 | copy, logic unchanged |
| Job | 44 tasks | 6 tasks added (`c27/c28_03_01_iter7` -> `_03_02_iter7` -> `_03_03_iter7`); now 50 tasks; other tasks and job defaults unchanged |
| Unchanged | Model, scenarios, fixed top 5,000, territory alignment, backtest, new-writer rule | same |

**Limits**

* The cap counts HCP x territory rows (2,468 rows = 2,416 doctors in C27).
* Splitting the cap by bucket size is not the same as one cohort-wide cap; 14 / 10 buckets leave part of their share unused.
* The call budget never binds, so raising it has no effect on the result.
* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* The comparison with NBA 3.0 uses each version's own target variable.
