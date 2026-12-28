# F2F optimization results - New writers iteration 2: optimizer for non-writers with iteration 10 settings (C27, C28)

*Written:* 22 Dec 2026. This file combines the latest existing-writer results (iteration 10, 20,000 calls, 16,500-17,500 Group 2 doctors) with a new non-writer (new writer) plan from an **optimizer** with the iteration 10 settings, replacing the top-pred rule. `f2f_optimization_results_iter10.md` is not changed.

Backtest of one prediction month per cohort (C27 Sep 2026, C28 Oct 2026). Source: `call_metric_backtest_existing_writers_per_hcp` and `call_metric_backtest_new_writers_full_universe_per_hcp` in `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_<suffix>/<cohort>/`.

**Main result:** the non-writer optimizer gives **exactly the same plan as top-pred** in both cohorts (same 5,137 roster calls to the same doctors, all at 1 call, no 2-call rows), so every non-writer number is unchanged vs iteration 10. A second call is never worth it: the largest predicted gain from a 2nd call is 0.018 (C27) / 0.044 (C28) NBRx, below the value of the last 1-call pick in a territory (median 0.057 / 0.058).

## Run and definitions

| Item | Value |
|---|---|
| Job | 76904572586914, now 90 tasks (10 added: `c27/c28_04_01_iter10nw`, `_04_02_iter10nw`, `_03_01_iter10b`, `_03_02_iter10b`, `_03_03_iter10b`) |
| Run 1: non-writer optimizer | run 665801488960129 (4 tasks SUCCESS), OPT_SUFFIX `best_v1_iter10nw`, `04_01_optimization_input_creation_new_writers` -> **`04_02_optimization_w_pred_value_new_writer_iter10`** (new, `NW_SELECTION` = captured) |
| Run 2: backtest | run 860822553387746 (6 tasks SUCCESS), OPT_SUFFIX `best_v1_iter10b`: `03_01_..._iter9` -> `03_02_..._iter10` -> `03_03_capped_existing_writer_alerts_iter9` with task parameter `NW_PLAN_SUFFIX` = best_v1_iter10nw |
| Existing-writer results used | iteration 10 as reported (run 603659843825707, OPT_SUFFIX `best_v1_iter10`); see the rerun note in section 0 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod |
| Input copies | `counterfactuals_w_hcp_value` copied from best_v1_iter10 to the two new folders: 884,178 rows per cohort, identical (exceptAll 0 both ways). The rebuilt non-writer input is identical to the one of best_v1 |
| Existing writers | 20,000 calls = 5,000 fixed top rows at 1 call + 15,000 Medium calls; 0/1/2 calls per row; captured objective; 45 calls per roster territory; Group 2 doctors 16,500-17,500 |
| **Non-writers (new)** | captured objective: maximise the predicted NBRx (`PRED_VALUE`) of the rows with a call, at the chosen call level; 0, 1 or 2 calls per PROVIDER_ID x TERR_ID row; at most 11 calls per territory and 15,000 in total; one global HiGHS MIP (scipy `milp`) with the gap to the LP bound |
| Non-writers (iteration 10, comparison) | top_pred: 1 call for the top 11 per territory by predicted NBRx with 1 call |
| Group 1 / Group 2 | Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls (one row per doctor, BH_ID) |
| CALLED / NOT CALLED | whether the doctor was actually called face to face in the prediction month (missing doctors always NOT CALLED) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from iteration 9/10)

| Case | Rule |
|---|---|
| Existing writer missing from the roster (NOT_IN_ROSTER) | can get a recommendation but is always counted NOT CALLED |
| Existing writer with no territory | in the grid of existing writers with the missing doctors (as in iteration 9) |
| Non-writer missing from the roster | 1 call if predicted NBRx with 1 call >= the median across territories of the lowest predicted NBRx picked in each territory, within 15,000 minus the plan's calls; always NOT CALLED |
| Cut-off, this run | 0.056914 (C27) / 0.058265 (C28), same as iteration 10 (plan unchanged) |

## 0. Plan size and rule checks

**Non-writers (optimizer, new)**

| Check | C27 | C28 |
|---|---|---|
| Optimizer rows (PROVIDER_ID x TERR_ID) / territories | 37,848 / 467 | 38,724 / 467 |
| Rows 0 / 1 / 2 calls | 32,711 / 5,137 / 0 | 33,587 / 5,137 / 0 |
| Roster calls (max possible 467 x 11 = 5,137) | 5,137 | 5,137 |
| Max calls per territory (territories at 11) | 11 (467) | 11 (467) |
| Doctors called on the roster | 5,065 | 5,065 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective = predicted NBRx of called rows (recomputed = new_writer_solve_summary) | 531.5787 | 544.2253 |
| LP bound / gap | 531.5787 / ~0 | 544.2253 / ~0 |
| Solver status | HiGHS Optimal, 10.8 s | HiGHS Optimal, 11.1 s |
| Same picks as the top-pred plan | yes (0 differences) | yes (0 differences) |
| Largest predicted gain of a 2nd call | 0.018 | 0.044 |
| Missing non-writers recommended / calls in total | 577 / 5,642 | 547 / 5,612 |
| Total non-writer calls <= 15,000 | yes | yes |
| Missing doctors in a CALLED row | 0 | 0 |

The 15,000 budget cannot bind: 11 calls per territory cap roster non-writers at 5,137 calls, and top-pred already uses all of them. With the captured objective a 2-call row only pays off if its 2-call value beats two 1-call doctors, which never happens here.

**Existing writers (iteration 10, from `best_v1_iter10`)**

| Check | C27 | C28 |
|---|---|---|
| Total calls | 20,000 | 20,000 |
| High rows / doctors (all at 1 call) | 5,000 / 4,786 | 5,000 / 4,786 |
| Medium calls | 15,000 | 15,000 |
| Group 2 doctors (range 16,500-17,500) | 17,500 | 17,500 |
| Medium rows 0 / 1 / 2 calls | 12,233 / 11,056 / 1,972 | 13,127 / 11,056 / 1,972 |
| Max calls in a roster territory (territories at 45) | 45 (95) | 45 (96) |
| Objective / LP bound / gap | 2,703.9409 / 2,704.1736 / 8.6e-05 | 2,886.2806 / 2,886.4444 / 5.7e-05 |
| Universe (existing + non-writer grids, distinct doctors) | 294,698 | 294,698 |

**Rerun note.** Run 2 rebuilt the existing-writer plan with the same inputs and settings. The headline numbers are identical (Group 2 17,500 doctors, 4,655 / 4,975 wrote, 7,750 / 8,512 NBRx; Group 1 411 / 553 NBRx), but the rows are not: in C27, 369 doctors swap between 1 and 2 calls with the same objective (an equally good solution); in C28, 917 rows differ and the objective is 2,886.2441 instead of 2,886.2806 (within the 5.7e-05 / 6.9e-05 gap to the LP bound). The tables below therefore use the reported iteration 10 outputs (`best_v1_iter10`). The non-writer per-HCP grid of run 2 is identical to iteration 10 (exceptAll 0 both ways).

## 1. Existing writers whole universe (iteration 10)

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,432 | 79 | 88 | 0.061 | 5.52% |
| NOT CALLED | 10,538 | 296 | 323 | 0.031 | 2.81% |
| **Total** | **11,970** | **375** | **411** | **0.034** | **3.13%** |

Of which missing from the roster (always NOT CALLED): 1,135 doctors, 26 wrote, 28 NBRx. 85 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,978 | 2,365 | 4,340 | 0.622 | 33.89% |
| NOT CALLED | 10,522 | 2,290 | 3,410 | 0.324 | 21.76% |
| **Total** | **17,500** | **4,655** | **7,750** | **0.443** | **26.60%** |

Of which missing from the roster (always NOT CALLED): 1,382 doctors, 354 wrote, 562 NBRx. 518 of them were actually called in the prediction month. Roster only: 16,118 doctors, 4,301 wrote, 7,188 NBRx (26.68%).

Split by prescriber category, recommended calls and roster status

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | roster | CALLED | 2,577 | 1,477 | 3,152 | 1.223 | 57.31% |
| High (fixed top) | 1 | roster | NOT CALLED | 1,853 | 865 | 1,546 | 0.834 | 46.68% |
| High (fixed top) | 1 | missing | NOT CALLED | 356 | 188 | 362 | 1.017 | 52.81% |
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,530** | **5,060** | **1.057** | **52.86%** |
| Medium (optimizer) | 0 | roster | CALLED | 1,432 | 79 | 88 | 0.061 | 5.52% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,403 | 270 | 295 | 0.031 | 2.87% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,135 | 26 | 28 | 0.025 | 2.29% |
| Medium (optimizer) | 1 | roster | CALLED | 3,804 | 787 | 1,050 | 0.276 | 20.69% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 6,099 | 935 | 1,137 | 0.186 | 15.33% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 839 | 143 | 169 | 0.201 | 17.04% |
| Medium (optimizer) | 2 | roster | CALLED | 597 | 101 | 138 | 0.231 | 16.92% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 1,188 | 136 | 165 | 0.139 | 11.45% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 187 | 23 | 31 | 0.166 | 12.30% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **24,684** | **2,500** | **3,101** | **0.126** | **10.13%** |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,751 | 117 | 140 | 0.080 | 6.68% |
| NOT CALLED | 11,102 | 370 | 413 | 0.037 | 3.33% |
| **Total** | **12,853** | **487** | **553** | **0.043** | **3.79%** |

Of which missing from the roster (always NOT CALLED): 1,278 doctors, 42 wrote, 50 NBRx. 48 of them were actually called in the prediction month.

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 7,364 | 2,573 | 4,828 | 0.656 | 34.94% |
| NOT CALLED | 10,136 | 2,402 | 3,684 | 0.363 | 23.70% |
| **Total** | **17,500** | **4,975** | **8,512** | **0.486** | **28.43%** |

Of which missing from the roster (always NOT CALLED): 1,380 doctors, 360 wrote, 595 NBRx. 262 of them were actually called in the prediction month. Roster only: 16,120 doctors, 4,615 wrote, 7,917 NBRx (28.63%).

Split by prescriber category, recommended calls and roster status

| Segment | Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|---|
| High (fixed top) | 1 | roster | CALLED | 2,683 | 1,598 | 3,583 | 1.335 | 59.56% |
| High (fixed top) | 1 | roster | NOT CALLED | 1,751 | 882 | 1,660 | 0.948 | 50.37% |
| High (fixed top) | 1 | missing | NOT CALLED | 352 | 188 | 381 | 1.082 | 53.41% |
| **High (fixed top)** | **all** | **all** | **Total** | **4,786** | **2,668** | **5,624** | **1.175** | **55.75%** |
| Medium (optimizer) | 0 | roster | CALLED | 1,751 | 117 | 140 | 0.080 | 6.68% |
| Medium (optimizer) | 0 | roster | NOT CALLED | 9,824 | 328 | 363 | 0.037 | 3.34% |
| Medium (optimizer) | 0 | missing | NOT CALLED | 1,278 | 42 | 50 | 0.039 | 3.29% |
| Medium (optimizer) | 1 | roster | CALLED | 4,023 | 862 | 1,107 | 0.275 | 21.43% |
| Medium (optimizer) | 1 | roster | NOT CALLED | 5,876 | 991 | 1,222 | 0.208 | 16.87% |
| Medium (optimizer) | 1 | missing | NOT CALLED | 843 | 143 | 174 | 0.206 | 16.96% |
| Medium (optimizer) | 2 | roster | CALLED | 658 | 113 | 138 | 0.210 | 17.17% |
| Medium (optimizer) | 2 | roster | NOT CALLED | 1,129 | 169 | 207 | 0.183 | 14.97% |
| Medium (optimizer) | 2 | missing | NOT CALLED | 185 | 29 | 40 | 0.216 | 15.68% |
| **Medium (optimizer)** | **all** | **all** | **Total** | **25,567** | **2,794** | **3,441** | **0.135** | **10.93%** |

## 2. Non-writers whole universe (optimizer, new writers iteration 2)

Source: `lgb_tweedie_round_B_best_v1_iter10b/<cohort>/call_metric_backtest_new_writers_full_universe_per_hcp` (plan from `best_v1_iter10nw`). All non-writers of the universe: 265,234 doctors (C27; 37,122 roster + 228,112 missing) / 264,351 (C28; 37,987 + 226,364), with 2,333 / 2,189 actual NBRx.

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,374 | 238 | 276 | 0.043 | 3.73% |
| NOT CALLED | 253,218 | 1,328 | 1,444 | 0.006 | 0.52% |
| **Total** | **259,592** | **1,566** | **1,720** | **0.007** | **0.60%** |

Of which missing from the roster (always NOT CALLED): 227,535 doctors, 789 wrote, 836 NBRx. 5,714 of them were actually called in the prediction month. Roster only: 32,057 doctors, 777 wrote, 884 NBRx (2.42%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,810 | 189 | 243 | 0.134 | 10.44% |
| NOT CALLED | 3,832 | 303 | 370 | 0.097 | 7.91% |
| **Total** | **5,642** | **492** | **613** | **0.109** | **8.72%** |

Of which missing from the roster (always NOT CALLED): 577 doctors, 45 wrote, 58 NBRx. 198 of them were actually called in the prediction month. Roster only: 5,065 doctors, 447 wrote, 555 NBRx (8.83%).

Split by recommended calls and roster status

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 6,374 | 238 | 276 | 0.043 | 3.73% |
| 0 | roster | NOT CALLED | 25,683 | 539 | 608 | 0.024 | 2.10% |
| 0 | missing | NOT CALLED | 227,535 | 789 | 836 | 0.004 | 0.35% |
| 1 | roster | CALLED | 1,810 | 189 | 243 | 0.134 | 10.44% |
| 1 | roster | NOT CALLED | 3,255 | 258 | 312 | 0.096 | 7.93% |
| 1 | missing | NOT CALLED | 577 | 45 | 58 | 0.101 | 7.80% |
| 2 | all | all | 0 | 0 | 0 | - | - |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,725 | 241 | 308 | 0.046 | 3.58% |
| NOT CALLED | 252,014 | 1,182 | 1,300 | 0.005 | 0.47% |
| **Total** | **258,739** | **1,423** | **1,608** | **0.006** | **0.55%** |

Of which missing from the roster (always NOT CALLED): 225,817 doctors, 655 wrote, 703 NBRx. 5,202 of them were actually called in the prediction month. Roster only: 32,922 doctors, 768 wrote, 905 NBRx (2.33%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,808 | 183 | 248 | 0.137 | 10.12% |
| NOT CALLED | 3,804 | 286 | 333 | 0.088 | 7.52% |
| **Total** | **5,612** | **469** | **581** | **0.104** | **8.36%** |

Of which missing from the roster (always NOT CALLED): 547 doctors, 45 wrote, 53 NBRx. 83 of them were actually called in the prediction month. Roster only: 5,065 doctors, 424 wrote, 528 NBRx (8.37%).

Split by recommended calls and roster status

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 6,725 | 241 | 308 | 0.046 | 3.58% |
| 0 | roster | NOT CALLED | 26,197 | 527 | 597 | 0.023 | 2.01% |
| 0 | missing | NOT CALLED | 225,817 | 655 | 703 | 0.003 | 0.29% |
| 1 | roster | CALLED | 1,808 | 183 | 248 | 0.137 | 10.12% |
| 1 | roster | NOT CALLED | 3,257 | 241 | 280 | 0.086 | 7.40% |
| 1 | missing | NOT CALLED | 547 | 45 | 53 | 0.097 | 8.23% |
| 2 | all | all | 0 | 0 | 0 | - | - |

Our test (roster only): non-writers recommended but not called converted at 7.93% (C27) / 7.40% (C28), vs 3.73% / 3.58% for non-writers called without a recommendation.

## 3. Distribution of recommended calls (0 / 1 / 2)

| Group | Cohort | Unit | 0 calls | 1 call | 2 calls | Total |
|---|---|---|---|---|---|---|
| Existing writers (iteration 10) | C27 | Doctors (BH_ID) | 11,970 (40.6%) | 15,528 (52.7%) | 1,972 (6.7%) | 29,470 |
| Existing writers (iteration 10) | C28 | Doctors (BH_ID) | 12,853 (42.3%) | 15,528 (51.2%) | 1,972 (6.5%) | 30,353 |
| Non-writers (optimizer) | C27 | Doctors (BH_ID) | 259,592 (97.9%) | 5,642 (2.1%) | 0 (0.0%) | 265,234 |
| Non-writers (optimizer) | C28 | Doctors (BH_ID) | 258,739 (97.9%) | 5,612 (2.1%) | 0 (0.0%) | 264,351 |

Rows with calls, predicted vs actual NBRx

| Group | Cohort | Rows / doctors with calls | Predicted NBRx | Actual NBRx |
|---|---|---|---|---|
| Existing writers, Medium (iteration 10) | C27 | 13,028 rows | 2,704 | 2,763 |
| Existing writers, Medium (iteration 10) | C28 | 13,028 rows | 2,886 | 2,975 |
| Non-writers, roster (optimizer) | C27 | 5,137 rows / 5,065 doctors | 532 | 555 |
| Non-writers, roster (optimizer) | C28 | 5,137 rows / 5,065 doctors | 544 | 528 |
| Non-writers, missing (cut-off rule) | C27 | 577 doctors | 59 | 58 |
| Non-writers, missing (cut-off rule) | C28 | 547 doctors | 61 | 53 |

## 4. Non-writers: top-pred (iteration 10) vs optimizer

| Metric | Cohort | Top-pred (iteration 10) | **Optimizer (this run)** | Change |
|---|---|---|---|---|
| Roster calls / rows with 2 calls | C27 | 5,137 / 0 | **5,137 / 0** | 0 |
| Predicted NBRx of called roster rows | C27 | 531.58 | **531.58** | 0 |
| Group 2 HCPs, all (roster + missing) | C27 | 5,642 | **5,642** | 0 |
| Group 2 HCPs who wrote, all | C27 | 492 | **492** | 0 |
| **Group 2 actual NBRx, all** | C27 | 613 | **613** | 0 |
| Group 2 actual NBRx, roster only | C27 | 555 | **555** | 0 |
| Group 2 conversion rate, all | C27 | 8.72% | **8.72%** | 0 pts |
| Group 1 actual NBRx, all | C27 | 1,720 | **1,720** | 0 |
| Roster calls / rows with 2 calls | C28 | 5,137 / 0 | **5,137 / 0** | 0 |
| Predicted NBRx of called roster rows | C28 | 544.23 | **544.23** | 0 |
| Group 2 HCPs, all (roster + missing) | C28 | 5,612 | **5,612** | 0 |
| Group 2 HCPs who wrote, all | C28 | 469 | **469** | 0 |
| **Group 2 actual NBRx, all** | C28 | 581 | **581** | 0 |
| Group 2 actual NBRx, roster only | C28 | 528 | **528** | 0 |
| Group 2 conversion rate, all | C28 | 8.36% | **8.36%** | 0 pts |
| Group 1 actual NBRx, all | C28 | 1,608 | **1,608** | 0 |

* With the captured objective and 11 calls per territory, the optimum is to give 1 call to the 11 non-writers with the highest predicted NBRx in each territory, which is exactly the top-pred rule.
* To change the non-writer plan, a setting has to change: a higher territory limit (more of the 15,000 budget can be used), or a different objective (e.g. the 3.0 total objective, which picks by predicted gain from a call; about half the non-writers have no predicted gain from 1 call, so its picks would be noisy).

## 5. Change vs earlier runs (existing writers, iteration 10)

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 8b | Iteration 9b | **Iteration 10** |
|---|---|---|---|---|---|---|---|
| Group 2 HCPs, roster only | C27 | 15,779 | 19,496 | 16,838 | 14,927 | 16,567 | **16,118** |
| **Group 2 actual NBRx, roster only** | C27 | 6,042 | 7,336 | 6,862 | 6,338 | 7,222 | **7,188** |
| Group 2 conversion rate, roster only | C27 | 21.62% | 22.77% | 23.96% | 24.37% | 26.13% | **26.68%** |
| **Group 2 actual NBRx, all** | C27 | 6,042 | 7,336 | 6,862 | 6,338 | 7,790 | **7,750** |
| Group 1 actual NBRx, all | C27 | 1,529 | 235 | 714 | 1,233 | 371 | **411** |
| Group 2 HCPs, roster only | C28 | 15,866 | 19,490 | 16,833 | 15,273 | 16,579 | **16,120** |
| **Group 2 actual NBRx, roster only** | C28 | 6,609 | 8,113 | 7,655 | 7,008 | 7,948 | **7,917** |
| Group 2 conversion rate, roster only | C28 | 22.61% | 24.58% | 25.92% | 25.51% | 28.00% | **28.63%** |
| **Group 2 actual NBRx, all** | C28 | 6,609 | 8,113 | 7,655 | 7,008 | 8,546 | **8,512** |
| Group 1 actual NBRx, all | C28 | 1,811 | 307 | 867 | 1,412 | 519 | **553** |

Baseline runs are roster only. Full change table (with differences) in `f2f_optimization_results_iter10.md` section 4.

## 6. Universe reconciliation

| Item | C27 | C28 |
|---|---|---|
| Existing-writer grid + non-writer grid | 29,470 + 265,234 = 294,704 | 30,353 + 264,351 = 294,704 |
| Doctors in both grids | 6 | 6 |
| Distinct doctors in the grids | **294,698** | **294,698** |
| Missing doctors in a CALLED row | 0 | 0 |

## 7. What changed vs iteration 10

| Item | Iteration 10 | New writers iteration 2 |
|---|---|---|
| Non-writer rule | top_pred, 11 per territory | captured optimizer, 0/1/2 calls, 11 per territory, 15,000 total, global HiGHS MIP |
| Non-writer plan | 5,137 roster calls, 1 each | identical (0 differences) |
| Non-writer backtest grid | - | identical (exceptAll 0) |
| Existing-writer plan | best_v1_iter10 | same (rebuilt plan differs only in ties / within the solver gap; not used) |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of calls.
* Doctors missing from the roster can be recommended but are always NOT CALLED, which lowers the all-doctor numbers.
* The non-writer optimizer cannot improve on top-pred under the 11-per-territory limit; its result only confirms that top-pred is optimal for the captured objective.
* The existing-writer MIP is not exactly reproducible row by row (equal-value alternatives and a small gap to the LP bound); headline Group 1 / Group 2 numbers did not move in the rerun.
