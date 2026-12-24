# F2F call plan backtest, iteration 8 (rerun 8b): Low group back, cap of 1,500 two-call rows in Medium with the freed calls moved to other HCPs, 43 calls per territory, NBA 3.1 (C27 and C28), 21 Dec 2026

*Written:* 21 Dec 2026; updated the same day for the 1,500-cap rerun (**8b**). Iteration 8 is iteration 7 with these changes for existing writers: the **Low group is back** (bottom 5,000 rows fixed at 0 calls, as in iterations 3 to 6), a tighter 2-call cap, and the optimizer may give **up to 43 calls per territory** (was 45). The first iteration 8 run capped 2-call rows at 2,000 ("2,000 cap"); this file now reports the rerun **8b with the cap at 1,500** as the main result and keeps the 2,000-cap run as a comparison. In 8b each territory bucket must keep **at least the Medium calls it had in the 2,000-cap run**, so the calls freed by the tighter cap go to other Medium HCPs instead of being dropped (on its own the optimizer only adds a call when predicted NBRx rises, and most territories were below 43). The call budget per bucket keeps the proportional rule (**16,125** = 15,000 x 43 / 40). Groups: **High** = top 5,000 rows by predicted NBRx with 1 call, fixed at 1 call (scenario 2); **Low** = from the rest, the bottom 5,000 rows by predicted NBRx with 0 calls, fixed at 0 calls (scenario 1); **Medium** = all other existing writers, sent to the optimizer (0 / 1 / 2 calls). 43 is an upper limit, not a target: a territory can get 0 to 43 optimizer calls. New writers were not rerun. Comparison: `f2f_optimization_results_iter7.md` and `f2f_optimization_results_iter6.md`.

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 76904572586914 (now 62 tasks). **8b (1,500 cap): run 17858151969288** (21 Dec 2026, SUCCESS), only the 6 tasks `c27/c28_03_01_iter8b`, `_03_02_iter8b`, `_03_03_iter8b`. 2,000 cap: run 1034950998962141 (tasks `..._iter8`). Other tasks not selected and unchanged |
| Task runs | 8b: `c27_03_01_iter8b` 904231067499803, `c27_03_02_iter8b` 134858277399561, `c27_03_03_iter8b` 303887695023757, `c28_03_01_iter8b` 704946301788388, `c28_03_02_iter8b` 739559285221435, `c28_03_03_iter8b` 576930053336525. 2,000 cap: `c27_03_01_iter8` 855970272756617, `c27_03_02_iter8` 140920335793166, `c27_03_03_iter8` 1635443662973, `c28_03_01_iter8` 694119742052353, `c28_03_02_iter8` 657879797857541, `c28_03_03_iter8` 582360064789756 |
| Notebooks | `12_Optimization_Shared/03_01_optimization_input_creation_existing_writers_iter8` and `03_03_capped_existing_writer_alerts_iter8` (both runs; copies of the iteration 6 notebooks, code unchanged). 03_02: `03_02_optimization_w_pred_value_existing_writer_iter8` (2,000 cap) and **`03_02_optimization_w_pred_value_existing_writer_iter8b`** (8b: same code plus the minimum calls per bucket) |
| Job parameters | Same as iteration 7 except `OPT_SUFFIX` **best_v1_iter8b** (2,000 cap: best_v1_iter8) and `EW_TERR_CALL_LIMIT` **43**: `RUN_NAME` combined_2026_12_11_new38_prod, `SMOKE_HCPS` 0, `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_SELECTION` optimizer, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 15000, `MODEL_DIR` `iteration_5_2238/lgb_tweedie/round_B/model_files/`, `FEATURE_DATA` `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data`. Task parameters on 03_02, 8b: `TWO_CALL_CAP` **1500**, `CALL_BUDGET` **16125**, `MIN_CALLS_SUFFIX` **best_v1_iter8** (2,000 cap: `TWO_CALL_CAP` 2000, `CALL_BUDGET` 16125). `BOTTOM_FIXED_EXISTING_WRITERS` = 5000 (notebook default, as in iteration 6) |
| 2-call cap | 8b: 1,500 **HCP x territory rows** with 2 calls in Medium, per cohort (2,000 in the first run). Split across the 466 territory buckets by their Medium HCP count (largest remainder; sum = 1,500, shares 1 to 11 rows in C27, 1 to 10 in C28; 2,000 cap: 1 to 15 / 1 to 14), one constraint per bucket (rows with 2 calls <= share) |
| Minimum calls per bucket (8b only) | Medium calls of the bucket >= the bucket's Medium calls in the 2,000-cap run (summed over its territories; same buckets, checked by territories and Medium HCPs per bucket). If a bucket could not reach it, the minimum would be lowered to the most calls it can take; this was never needed (0 buckets) |
| Call budget | 16,125 per bucket. A bucket holds 1 or 2 territories (466 buckets, 467 territories), so it needs at most 86 calls: the budget does not bind; the 43-per-territory limit does |
| Input of 03_01 | `counterfactuals_w_hcp_value`: 2,000 cap copied from `lgb_tweedie_round_B_best_v1_iter7/<cohort>/`, 8b copied from `lgb_tweedie_round_B_best_v1_iter8/<cohort>/`: 884,178 rows per cohort, identical (exceptAll 0 both ways) |
| Model | LightGBM Tweedie Round B (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx, existing writer, called | As in iteration 6: `KERENDIA_NBRX` and `IS_EXISTING_WRITER` of the NBA 3.1 target variable; called = submitted Kerendia call in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`) |
| Outputs | 8b: `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter8b/<c27/c28>/` ("OUT"); 2,000 cap: `.../lgb_tweedie_round_B_best_v1_iter8/<c27/c28>/` (kept): `top_5k_...`, `bottom_5k_...`, `other_counterfactual_...`, `two_call_cap_by_bucket`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`, capped list and summary. New-writer outputs stay in `lgb_tweedie_round_B_best_v1/` |

"Wrote" = `KERENDIA_NBRX` > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs. HCP level = BH_ID (a doctor in several territories takes its highest recommendation; category High if any territory is High, else Medium if any is Medium, else Low).

## 0. Plan size and rule checks

| Check | C27 | C28 |
| --- | --- | --- |
| High: fixed top existing writers (1 call each) | 5,000 rows (4,774 BH_IDs) | 5,000 rows (4,769 BH_IDs) |
| Low: fixed bottom existing writers (0 calls each) | 5,000 rows (4,934 BH_IDs); the same 5,000 rows as in iteration 6 and the 2,000-cap run | 5,000 rows (4,941 BH_IDs); the same 5,000 rows as in iteration 6 and the 2,000-cap run |
| High / Medium / Low rows vs the 2,000-cap run | same HCP x territory rows in each group | same HCP x territory rows in each group |
| Medium: optimizer rows with 0 / 1 / 2 calls | **7,408 / 8,843 / 1,493** (2,000 cap: 8,086 / 7,676 / 1,982; iter7: 10,325 / 9,951 / 2,468; iter6: 8,204 / 7,087 / 2,453) | **7,806 / 9,198 / 1,493** (2,000 cap: 8,488 / 8,028 / 1,981; iter7: 10,794 / 10,233 / 2,470; iter6: 8,632 / 7,406 / 2,459) |
| Medium rows with 2 calls vs cap | 1,493 <= 1,500 (1,458 BH_IDs) | 1,493 <= 1,500 (1,451 BH_IDs) |
| Buckets at their 2-call share / over it | 461 of 466 / 0 | 462 of 466 / 0 |
| Buckets at or above their minimum calls | 466 of 466 (minimum total 11,640; 112 buckets above it; none lowered) | 466 of 466 (minimum total 11,990; 123 above it; none lowered) |
| Recommended calls, existing writers | **16,829** (5,000 fixed + 11,829 optimizer; 2,000 cap: 16,640) | **17,184** (5,000 fixed + 12,184 optimizer; 2,000 cap: 16,990) |
| Max optimizer calls per territory (Medium) | 43 (41 of 467 territories at 43; 2,000 cap: 33; iter7: 94 at 45; iter6: 61 at 40) | 43 (47 of 467 at 43; 2,000 cap: 43; iter7: 109 at 45; iter6: 69 at 40) |
| Territories with fewer Medium calls than in the 2,000-cap run | 1 (the minimum is per bucket; a bucket of 2 territories can shift calls between them) | 1 |
| Max calls per bucket vs budget | <= 86 (2 territories x 43) <= 16,125 | <= 86 <= 16,125 |
| Rows per HCP x territory | 1 (no duplicates; 17,744 Medium rows = optimizer input) | 1 (no duplicates; 18,497 Medium rows = optimizer input) |
| Existing writers in the plan (BH_ID) | 26,953 | 27,695 |
| Existing-writer actual NBRx in the grid | 7,571 (same as iter6 / iter7 / 2,000 cap) | 8,420 (same as iter6 / iter7 / 2,000 cap) |

With the Low group back, the Medium pool is the same as in iteration 6 and the 2,000-cap run (17,744 / 18,497 rows). Lowering the cap from 2,000 to 1,500 takes the second call away from about 490 rows per cohort (1,982 to 1,493 in C27). Because each bucket must keep its 2,000-cap calls, those calls go to other Medium HCPs: Medium 1-call rows rise from 7,676 to 8,843 (C27) and from 8,028 to 9,198 (C28). Optimizer calls are 11,829 / 12,184, which is 189 / 194 above the minimum: the optimizer chose to add these calls itself because it predicted they raise NBRx.

## 1. Existing writers (uncapped)

Iteration 8b (1,500 cap). Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. The High and Low rows are the same as in the 2,000-cap run. Group 1 = 0 recommended calls (Medium with 0 calls + Low); Group 2 = 1 or more (High + Medium with 1 or 2 calls).

### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,450 | 400 | 526 | 0.215 | 16.33% |
| NOT CALLED | 9,576 | 613 | 707 | 0.074 | 6.40% |
| **Total** | **12,026** | **1,013** | **1,233** | **0.103** | **8.42%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,960 | 2,044 | 3,902 | 0.655 | 34.30% |
| NOT CALLED | 8,967 | 1,593 | 2,436 | 0.272 | 17.77% |
| **Total** | **14,927** | **3,637** | **6,338** | **0.425** | **24.37%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,742 | 1,540 | 3,235 | 1.180 | 56.16% |
| High (fixed top) | 1 | NOT CALLED | 2,032 | 910 | 1,609 | 0.792 | 44.78% |
| **High (fixed top)** | **all** | **Total** | **4,774** | **2,450** | **4,844** | **1.015** | **51.32%** |
| Medium (optimizer) | 0 | CALLED | 2,143 | 386 | 512 | 0.239 | 18.01% |
| Medium (optimizer) | 0 | NOT CALLED | 4,949 | 561 | 655 | 0.132 | 11.34% |
| Medium (optimizer) | 1 | CALLED | 2,727 | 454 | 602 | 0.221 | 16.65% |
| Medium (optimizer) | 1 | NOT CALLED | 5,968 | 604 | 729 | 0.122 | 10.12% |
| Medium (optimizer) | 2 | CALLED | 491 | 50 | 65 | 0.132 | 10.18% |
| Medium (optimizer) | 2 | NOT CALLED | 967 | 79 | 98 | 0.101 | 8.17% |
| **Medium (optimizer)** | **all** | **Total** | **17,245** | **2,134** | **2,661** | **0.154** | **12.37%** |
| Low (fixed bottom) | 0 | CALLED | 307 | 14 | 14 | 0.046 | 4.56% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,627 | 52 | 52 | 0.011 | 1.12% |
| **Low (fixed bottom)** | **all** | **Total** | **4,934** | **66** | **66** | **0.013** | **1.34%** |

### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,727 | 480 | 603 | 0.221 | 17.60% |
| NOT CALLED | 9,695 | 684 | 809 | 0.083 | 7.06% |
| **Total** | **12,422** | **1,164** | **1,412** | **0.114** | **9.37%** |

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,388 | 2,210 | 4,365 | 0.683 | 34.60% |
| NOT CALLED | 8,885 | 1,686 | 2,643 | 0.297 | 18.98% |
| **Total** | **15,273** | **3,896** | **7,008** | **0.459** | **25.51%** |

Split by prescriber category and recommended calls

| Segment | Calls | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | CALLED | 2,866 | 1,661 | 3,671 | 1.281 | 57.96% |
| High (fixed top) | 1 | NOT CALLED | 1,903 | 932 | 1,729 | 0.909 | 48.98% |
| **High (fixed top)** | **all** | **Total** | **4,769** | **2,593** | **5,400** | **1.132** | **54.37%** |
| Medium (optimizer) | 0 | CALLED | 2,421 | 472 | 592 | 0.245 | 19.50% |
| Medium (optimizer) | 0 | NOT CALLED | 5,060 | 635 | 759 | 0.150 | 12.55% |
| Medium (optimizer) | 1 | CALLED | 3,036 | 488 | 621 | 0.205 | 16.07% |
| Medium (optimizer) | 1 | NOT CALLED | 6,017 | 656 | 794 | 0.132 | 10.90% |
| Medium (optimizer) | 2 | CALLED | 486 | 61 | 73 | 0.150 | 12.55% |
| Medium (optimizer) | 2 | NOT CALLED | 965 | 98 | 120 | 0.124 | 10.16% |
| **Medium (optimizer)** | **all** | **Total** | **17,985** | **2,410** | **2,959** | **0.165** | **13.40%** |
| Low (fixed bottom) | 0 | CALLED | 306 | 8 | 11 | 0.036 | 2.61% |
| Low (fixed bottom) | 0 | NOT CALLED | 4,635 | 49 | 50 | 0.011 | 1.06% |
| **Low (fixed bottom)** | **all** | **Total** | **4,941** | **57** | **61** | **0.012** | **1.15%** |

## 2. Distribution of 0 / 1 / 2 recommended calls

Rows = HCP x territory rows of the optimizer output; doctors = BH_ID with its highest recommendation over its territories. Existing writers: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` (iteration 8b). New writers: `lgb_tweedie_round_B_best_v1/<cohort>/nbrx_results_after_optimization_w_pred_value_only_new_writers` (run 1065961688305288, top-pred rule, not rerun; the new-writer rule gives only 0 or 1 call).

| Writer type | Cohort | Unit | 0 calls | 1 call | 2 calls | Total | Recommended calls |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers | C27 | Rows | 12,408 (44.7%) | 13,843 (49.9%) | 1,493 (5.4%) | 27,744 | 16,829 |
| Existing writers | C27 | Doctors (BH_ID) | 12,026 (44.6%) | 13,469 (50.0%) | 1,458 (5.4%) | 26,953 | |
| Existing writers | C28 | Rows | 12,806 (44.9%) | 14,198 (49.8%) | 1,493 (5.2%) | 28,497 | 17,184 |
| Existing writers | C28 | Doctors (BH_ID) | 12,422 (44.9%) | 13,822 (49.9%) | 1,451 (5.2%) | 27,695 | |
| New writers | C27 | Rows | 32,711 (86.4%) | 5,137 (13.6%) | 0 | 37,848 | 5,137 |
| New writers | C27 | Doctors (BH_ID) | 32,057 (86.4%) | 5,065 (13.6%) | 0 | 37,122 | |
| New writers | C28 | Rows | 33,587 (86.7%) | 5,137 (13.3%) | 0 | 38,724 | 5,137 |
| New writers | C28 | Doctors (BH_ID) | 32,922 (86.7%) | 5,065 (13.3%) | 0 | 37,987 | |

For comparison, existing-writer doctors 0 / 1 / 2: 2,000-cap run 12,689 / 12,324 / 1,940 (C27) and 13,094 / 12,671 / 1,930 (C28); iteration 7 9,945 / 14,592 / 2,416 and 10,415 / 14,868 / 2,412; iteration 6 12,791 / 11,755 / 2,407 and 13,223 / 12,074 / 2,398. Compared with the 2,000-cap run, about 660 more doctors per cohort get a recommended call.

### Where the freed calls went (Medium HCP x territory rows, 2,000-cap run to 8b)

Actual NBRx = `ACTUAL_NBRX` of the row in the prediction month; "wrote" = rows with NBRx > 0.

| 2,000 cap -> 8b | C27 rows | C27 actual NBRx (rows that wrote) | C28 rows | C28 actual NBRx (rows that wrote) |
| --- | --- | --- | --- | --- |
| 2 -> 1 call | 368 | 43 (29) | 362 | 40 (26) |
| 2 -> 0 calls | 135 | 16 (15) | 134 | 23 (22) |
| **0 -> 1 call (newly called)** | **896** | **167 (130)** | **910** | **171 (144)** |
| 0 -> 2 calls | 3 | 1 (1) | 5 | 1 (1) |
| 1 -> 0 calls | 86 | 10 (10) | 99 | 19 (16) |
| 1 -> 2 calls | 11 | 1 (1) | 3 | 0 (0) |
| Unchanged 0 / 1 / 2 | 7,187 / 7,579 / 1,479 | | 7,573 / 7,926 / 1,485 | |

About 900 Medium rows per cohort get a call they did not have in the 2,000-cap run, and they wrote 168 / 172 NBRx (0 -> 1 or 2). The 221 / 233 rows that lost all their calls wrote 26 / 42.

## 3. New writers (0 and 1+ recommended calls, by writer type)

Not rerun: identical to section 2 of `f2f_optimization_results_iter3.md` (run 1065961688305288, `lgb_tweedie_round_B_best_v1/<cohort>/call_metric_backtest_new_writers_by_calls`). Totals: C27 Group 1 32,057 HCPs / 883 NBRx, Group 2 5,065 HCPs / 555 NBRx (8.83%); C28 Group 1 32,922 / 905, Group 2 5,065 / 528 (8.37%).

## 4. Change vs the 2,000-cap run, iterations 7, 6 and 3, the 3.1 optimizer plan, the 3.1 top-pred plan and NBA 3.0

3.1 optimizer = run 1065961688305288 (`f2f_optimization_results.md`; no Low group, no 2-call cap, 40 per territory). 3.1 top-pred = run 463266646740026 (`f2f_optimization_results_ew_top_pred.md`). NBA 3.0 = run 584604444776833 (`13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md`). Iteration 3 = run 102718580447870; iteration 6 = run 36433472141445; iteration 7 = run 135804296168086; iteration 8 (2,000 cap) = run 1034950998962141. Change = iteration 8b - comparison.

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 3 | Iteration 6 | Iteration 7 | Iteration 8 (2,000 cap) | **Iteration 8b (1,500 cap)** | Change vs iteration 8 (2,000 cap) | Change vs iteration 7 | Change vs iteration 6 | Change vs 3.1 optimizer | Change vs 3.1 top-pred | Change vs NBA 3.0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Recommended calls, existing writers | C27 | 21,932 | 20,000 | 23,502 | 20,247 | 16,993 | 19,887 | 16,640 | **16,829** | +189 (+1.1%) | -3,058 (-15.4%) | -164 (-1.0%) | -5,103 (-23.3%) | -3,171 (-15.9%) | -6,673 (-28.4%) |
| Group 2 existing writers (HCPs) | C27 | 15,779 | 19,496 | 16,838 | 14,387 | 14,162 | 17,008 | 14,264 | **14,927** | +663 (+4.6%) | -2,081 (-12.2%) | +765 (+5.4%) | -852 (-5.4%) | -4,569 (-23.4%) | -1,911 (-11.3%) |
| Group 2 HCPs who wrote | C27 | 3,411 | 4,439 | 4,034 | 3,529 | 3,516 | 3,519 | 3,531 | **3,637** | +106 (+3.0%) | +118 (+3.4%) | +121 (+3.4%) | +226 (+6.6%) | -802 (-18.1%) | -397 (-9.8%) |
| **Group 2 actual NBRx** | C27 | 6,042 | 7,336 | 6,862 | 6,196 | 6,186 | 6,177 | 6,196 | **6,338** | **+142 (+2.3%)** | **+161 (+2.6%)** | **+152 (+2.5%)** | **+296 (+4.9%)** | **-998 (-13.6%)** | **-524 (-7.6%)** |
| NBRx of the picks outside the fixed top | C27 | 1,198 | 2,492 | 2,198 | 1,352 | 1,342 | 1,333 | 1,352 | **1,494** | +142 (+10.5%) | +161 (+12.1%) | +152 (+11.3%) | +296 (+24.7%) | -998 (-40.0%) | -704 (-32.0%) |
| Group 2 conversion rate | C27 | 21.62% | 22.77% | 23.96% | 24.53% | 24.83% | 20.69% | 24.75% | **24.37%** | -0.38 pts | +3.68 pts | -0.46 pts | +2.75 pts | +1.60 pts | +0.41 pts |
| Group 1 actual NBRx (left out of the plan) | C27 | 1,529 | 235 | 714 | 1,375 | 1,385 | 1,394 | 1,375 | **1,233** | -142 | -161 | -152 | -296 | +998 | +519 |
| Recommended calls, existing writers | C28 | 22,046 | 20,000 | 23,520 | 20,535 | 17,324 | 20,173 | 16,990 | **17,184** | +194 (+1.1%) | -2,989 (-14.8%) | -140 (-0.8%) | -4,862 (-22.1%) | -2,816 (-14.1%) | -6,336 (-26.9%) |
| Group 2 existing writers (HCPs) | C28 | 15,866 | 19,490 | 16,833 | 14,612 | 14,472 | 17,280 | 14,601 | **15,273** | +672 (+4.6%) | -2,007 (-11.6%) | +801 (+5.5%) | -593 (-3.7%) | -4,217 (-21.6%) | -1,560 (-9.3%) |
| Group 2 HCPs who wrote | C28 | 3,587 | 4,791 | 4,363 | 3,749 | 3,768 | 3,742 | 3,793 | **3,896** | +103 (+2.7%) | +154 (+4.1%) | +128 (+3.4%) | +309 (+8.6%) | -895 (-18.7%) | -467 (-10.7%) |
| **Group 2 actual NBRx** | C28 | 6,609 | 8,113 | 7,655 | 6,800 | 6,850 | 6,805 | 6,882 | **7,008** | **+126 (+1.8%)** | **+203 (+3.0%)** | **+158 (+2.3%)** | **+399 (+6.0%)** | **-1,105 (-13.6%)** | **-647 (-8.5%)** |
| NBRx of the picks outside the fixed top | C28 | 1,209 | 2,713 | 2,357 | 1,400 | 1,450 | 1,405 | 1,482 | **1,608** | +126 (+8.5%) | +203 (+14.4%) | +158 (+10.9%) | +399 (+33.0%) | -1,105 (-40.7%) | -749 (-31.8%) |
| Group 2 conversion rate | C28 | 22.61% | 24.58% | 25.92% | 25.66% | 26.04% | 21.66% | 25.98% | **25.51%** | -0.47 pts | +3.85 pts | -0.53 pts | +2.90 pts | +0.93 pts | -0.41 pts |
| Group 1 actual NBRx (left out of the plan) | C28 | 1,811 | 307 | 867 | 1,620 | 1,570 | 1,615 | 1,538 | **1,412** | -126 | -203 | -158 | -399 | +1,105 | +545 |

* **Vs the 2,000-cap run: more NBRx for about 190 more calls.** 8b has +189 / +194 calls and +142 / +126 Group 2 NBRx, with +663 / +672 Group 2 doctors. Conversion drops by 0.38 / 0.47 pts because the newly called doctors write less often than the average Group 2 doctor (their rows: 130 of 896 and 144 of 910 wrote).
* **Highest Group 2 NBRx of the optimizer iterations** (3, 6, 7, 8): 6,338 / 7,008. Vs iteration 3: 3,418 / 3,351 fewer calls and +142 / +208 NBRx. Vs iteration 6: 164 / 140 fewer calls and +152 / +158 NBRx.
* **Vs iteration 7:** about 3,000 fewer calls per cohort and +161 / +203 Group 2 NBRx. The Low group (fixed at 0 calls) writes only 66 / 61 NBRx.
* **Vs the 3.1 optimizer baseline:** +296 / +399 Group 2 NBRx with about 4,900 to 5,100 fewer calls. 3.1 top-pred and NBA 3.0 still have more Group 2 NBRx (-998 / -1,105 and -524 / -647), but use 2,800 to 6,700 more calls.
* **The 43-call limit binds in few territories**: 41 / 47 of 467 territories reach 43 (2,000 cap: 33 / 43).
* Our test (recommended but not called vs called without a recommendation): 17.77% vs 16.33% (C27) and 18.98% vs 17.60% (C28) wrote Kerendia; 2,000 cap: 18.04% vs 16.91% and 19.10% vs 17.27%; iteration 6: 18.05% vs 16.82% and 19.09% vs 17.25%; iteration 7: 13.71% vs 17.66% and 14.39% vs 18.53%. Doctors recommended but not called still write more often than doctors called without a recommendation.

## 5. What changed from iteration 7 and from the 2,000-cap run

| Item | Iteration 7 | Iteration 8 (2,000 cap) | Iteration 8b (1,500 cap) |
| --- | --- | --- | --- |
| Groups | High (fixed 1 call) + Medium (optimizer); no Low group | **High (fixed 1 call) + Medium (optimizer) + Low (bottom 5,000 rows fixed at 0 calls)**, as in iteration 6 | same as the 2,000-cap run |
| Calls per territory (Medium) | at most 45 | **at most 43** (upper limit) | at most 43 |
| Call budget per bucket | 16,875 | **16,125** (15,000 x 43 / 40; does not bind) | 16,125 |
| 2-call limit in Medium | at most 2,500 rows per cohort, split by Medium HCP count | at most 2,000 rows, same split rule | **at most 1,500 rows**, same split rule |
| Minimum calls | none | none | **each bucket keeps at least its 2,000-cap Medium calls** |
| Notebooks | iter7 copies without the Low split | iter8 copies of the iteration 6 notebooks (Low split included), code unchanged; only title cells differ | 03_01 / 03_03 iter8 notebooks; new `03_02_..._iter8b` (iter8 code plus the minimum) |
| Job | 50 tasks | 6 tasks added (`c27/c28_03_01_iter8` -> `_03_02_iter8` -> `_03_03_iter8`); 56 tasks | 6 more tasks (`..._iter8b`); 62 tasks; other tasks and job defaults unchanged |
| Unchanged | Model, scenarios, fixed top 5,000, territory alignment, backtest, new-writer rule | same | same |

**Limits**

* The cap counts HCP x territory rows (1,493 rows = 1,458 doctors in C27).
* Splitting the cap by bucket size is not the same as one cohort-wide cap; 5 / 4 buckets per cohort leave part of their share unused.
* The minimum per bucket depends on the 2,000-cap run; another reference run would give another minimum and plan. It is per bucket, not per territory (1 territory per cohort ends up with fewer calls than in the 2,000-cap run).
* The call budget never binds, so changing it has no effect on the result.
* The gains vs the 2,000-cap run and iteration 6 (+126 to +158 NBRx, about 2%) are modest and may be partly noise of a one-month backtest.
* The backtest shows which doctors the plan picks and how much they wrote; it does not show that the calls cause the extra NBRx.
* The comparison with NBA 3.0 uses each version's own target variable.
