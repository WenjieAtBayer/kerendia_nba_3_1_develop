# F2F optimization results - Iteration 10 (20,000 calls, 16,500-17,500 Group 2 doctors)

Backtest of one prediction month per cohort (C27, C28). Source: `call_metric_backtest_existing_writers_per_hcp` and `call_metric_backtest_new_writers_full_universe_per_hcp` in `.../f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter10/<cohort>/`. Job 76904572586914, run 603659843825707 (all 6 iteration 10 tasks SUCCESS).

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10** -> 03_03_capped_existing_writer_alerts_iter9 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod |
| OPT_SUFFIX | best_v1_iter10 |
| Total existing-writer calls | 20,000 = 5,000 fixed top rows at 1 call + 15,000 Medium calls from the optimizer |
| Group 2 doctors (new in iteration 10) | between 16,500 (HCP_MIN) and 17,500 (HCP_CAP); the solver picks the best value in the range |
| Calls per Medium row | 0, 1 or 2 |
| Objective | captured (sum of predicted NBRx of the called rows at their chosen call level) |
| Territory limit | at most 45 calls per roster territory |
| New writers | same rule as iteration 9 (top_pred, 11 per territory, budget 15,000); grid identical to 9b |
| Group 1 / Group 2 | Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls (one row per doctor, BH_ID) |
| CALLED / NOT CALLED | whether the doctor was actually called face to face in the prediction month |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from iteration 9)

| Case | Rule |
|---|---|
| Doctor missing from the roster (NOT_IN_ROSTER) | can get a recommendation but is always counted NOT CALLED |
| Doctor with no territory | not in the grid of existing writers (counted with the missing existing writers, as in iteration 9) |
| Fixed top 5,000 rows | same rows as 9b, each at 1 call |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total calls | 20,000 | 20,000 |
| High rows / doctors (all at 1 call) | 5,000 / 4,786 | 5,000 / 4,786 |
| High rows same as 9b | yes | yes |
| Medium calls | 15,000 | 15,000 |
| Group 2 doctors (range 16,500-17,500) | 17,500 | 17,500 |
| Medium rows 0 / 1 / 2 calls | 12,233 / 11,056 / 1,972 | 13,127 / 11,056 / 1,972 |
| Max calls in a roster territory (territories at 45) | 45 (95) | 45 (96) |
| Medium calls to NOT_IN_ROSTER rows | 1,213 | 1,213 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 2,703.9409 | 2,886.2806 |
| LP bound / gap | 2,704.1736 / 8.6e-05 | 2,886.4444 / 5.7e-05 |
| Solver status | HiGHS Optimal, 6.2 s | HiGHS Optimal, 5.9 s |
| Universe (existing + new writer grids, distinct doctors) | 294,698 | 294,698 |
| Missing doctors in a CALLED row | 0 | 0 |

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Medium rows 0 / 1 / 2 | Predicted NBRx of called HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 16,500 | 16,500 | 13,241 / 9,040 / 2,980 | 2,615.97 | 5.7e-04 |
| C27 | Fixed 17,000 | 17,000 | 12,733 / 10,056 / 2,472 | 2,662.01 | 1.4e-04 |
| C27 | Fixed 17,500 | 17,500 | 12,233 / 11,056 / 1,972 | 2,703.94 | 8.6e-05 |
| C27 | Range 16,500-17,500 (chosen plan) | 17,500 | 12,233 / 11,056 / 1,972 | 2,703.94 | 8.6e-05 |
| C28 | Fixed 16,500 | 16,500 | 14,127 / 9,056 / 2,972 | 2,791.30 | 2.1e-04 |
| C28 | Fixed 17,000 | 17,000 | 13,627 / 10,056 / 2,472 | 2,840.67 | 1.0e-04 |
| C28 | Fixed 17,500 | 17,500 | 13,127 / 11,056 / 1,972 | 2,886.26 | 6.5e-05 |
| C28 | Range 16,500-17,500 (chosen plan) | 17,500 | 13,127 / 11,056 / 1,972 | 2,886.28 | 5.7e-05 |

The predicted value keeps rising with more doctors, so the solver lands on the top of the range (17,500). Each 500 fewer doctors costs about 42-49 predicted NBRx.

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

## 2. Distribution of recommended calls (0 / 1 / 2)

| Run | Cohort | Unit | 0 calls | 1 call | 2 calls | Total |
|---|---|---|---|---|---|---|
| 9B | C27 | Doctors (BH_ID) | 11,470 (38.9%) | 16,526 (56.1%) | 1,474 (5.0%) | 29,470 |
| 9B | C28 | Doctors (BH_ID) | 12,353 (40.7%) | 16,528 (54.5%) | 1,472 (4.8%) | 30,353 |
| 10 | C27 | Doctors (BH_ID) | 11,970 (40.6%) | 15,528 (52.7%) | 1,972 (6.7%) | 29,470 |
| 10 | C28 | Doctors (BH_ID) | 12,853 (42.3%) | 15,528 (51.2%) | 1,972 (6.5%) | 30,353 |

Medium rows with calls, predicted vs actual NBRx

| Run | Cohort | Medium rows with calls | Predicted NBRx | Actual NBRx |
|---|---|---|---|---|
| 9b | C27 | 13,524 | 2,742 | 2,803 |
| 9b | C28 | 13,528 | 2,928 | 3,009 |
| 10 | C27 | 13,028 | 2,704 | 2,763 |
| 10 | C28 | 13,028 | 2,886 | 2,975 |

## 3. Non-writers whole universe

Unchanged from iteration 9b (grid identical): Group 2 5,642 | 5,612 HCPs, 492 | 469 wrote, 613 | 581 NBRx; Group 1 NBRx 1,720 | 1,608 (C27 | C28). See `f2f_optimization_results_iter9.md` section 3 for the full tables and universe reconciliation.

## 4. Change vs earlier runs

| Metric | Cohort | 3.1 optimizer | 3.1 top-pred | NBA 3.0 | Iteration 8b | Iteration 9b | **Iteration 10** | 10 vs 9b | 10 vs 3.1 optimizer | 10 vs 3.1 top-pred | 10 vs NBA 3.0 | 10 vs 8b |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Recommended calls | C27 | 21,932 | 20,000 | 23,502 | 16,829 | 20,000 | **20,000** | +0 (+0.0%) | -1,932 (-8.8%) | +0 (+0.0%) | -3,502 (-14.9%) | +3,171 (+18.8%) |
| Group 2 HCPs, roster only | C27 | 15,779 | 19,496 | 16,838 | 14,927 | 16,567 | **16,118** | -449 (-2.7%) | +339 (+2.1%) | -3,378 (-17.3%) | -720 (-4.3%) | +1,191 (+8.0%) |
| Group 2 HCPs who wrote, roster only | C27 | 3,411 | 4,439 | 4,034 | 3,637 | 4,329 | **4,301** | -28 (-0.6%) | +890 (+26.1%) | -138 (-3.1%) | +267 (+6.6%) | +664 (+18.3%) |
| **Group 2 actual NBRx, roster only** | C27 | 6,042 | 7,336 | 6,862 | 6,338 | 7,222 | **7,188** | -34 (-0.5%) | +1,146 (+19.0%) | -148 (-2.0%) | +326 (+4.8%) | +850 (+13.4%) |
| Group 2 conversion rate, roster only | C27 | 21.62% | 22.77% | 23.96% | 24.37% | 26.13% | **26.68%** | +0.55 pts | +5.06 pts | +3.91 pts | +2.72 pts | +2.31 pts |
| Group 2 HCPs, all | C27 | 15,779 | 19,496 | 16,838 | 14,927 | 18,000 | **17,500** | -500 (-2.8%) | +1,721 (+10.9%) | -1,996 (-10.2%) | +662 (+3.9%) | +2,573 (+17.2%) |
| **Group 2 actual NBRx, all** | C27 | 6,042 | 7,336 | 6,862 | 6,338 | 7,790 | **7,750** | -40 (-0.5%) | +1,708 (+28.3%) | +414 (+5.6%) | +888 (+12.9%) | +1,412 (+22.3%) |
| Group 2 conversion rate, all | C27 | 21.62% | 22.77% | 23.96% | 24.37% | 26.04% | **26.60%** | +0.56 pts | +4.98 pts | +3.83 pts | +2.64 pts | +2.23 pts |
| NBRx of the picks outside the fixed top, all | C27 | 1,198 | 2,492 | 2,198 | 1,494 | 2,730 | **2,690** | -40 | +1,492 | +198 | +492 | +1,196 |
| Group 1 actual NBRx, all | C27 | 1,529 | 235 | 714 | 1,233 | 371 | **411** | +40 | -1,118 | +176 | -303 | -822 |
| Recommended calls | C28 | 22,046 | 20,000 | 23,520 | 17,184 | 20,000 | **20,000** | +0 (+0.0%) | -2,046 (-9.3%) | +0 (+0.0%) | -3,520 (-15.0%) | +2,816 (+16.4%) |
| Group 2 HCPs, roster only | C28 | 15,866 | 19,490 | 16,833 | 15,273 | 16,579 | **16,120** | -459 (-2.8%) | +254 (+1.6%) | -3,370 (-17.3%) | -713 (-4.2%) | +847 (+5.5%) |
| Group 2 HCPs who wrote, roster only | C28 | 3,587 | 4,791 | 4,363 | 3,896 | 4,642 | **4,615** | -27 (-0.6%) | +1,028 (+28.7%) | -176 (-3.7%) | +252 (+5.8%) | +719 (+18.5%) |
| **Group 2 actual NBRx, roster only** | C28 | 6,609 | 8,113 | 7,655 | 7,008 | 7,948 | **7,917** | -31 (-0.4%) | +1,308 (+19.8%) | -196 (-2.4%) | +262 (+3.4%) | +909 (+13.0%) |
| Group 2 conversion rate, roster only | C28 | 22.61% | 24.58% | 25.92% | 25.51% | 28.00% | **28.63%** | +0.63 pts | +6.02 pts | +4.05 pts | +2.71 pts | +3.12 pts |
| Group 2 HCPs, all | C28 | 15,866 | 19,490 | 16,833 | 15,273 | 18,000 | **17,500** | -500 (-2.8%) | +1,634 (+10.3%) | -1,990 (-10.2%) | +667 (+4.0%) | +2,227 (+14.6%) |
| **Group 2 actual NBRx, all** | C28 | 6,609 | 8,113 | 7,655 | 7,008 | 8,546 | **8,512** | -34 (-0.4%) | +1,903 (+28.8%) | +399 (+4.9%) | +857 (+11.2%) | +1,504 (+21.5%) |
| Group 2 conversion rate, all | C28 | 22.61% | 24.58% | 25.92% | 25.51% | 27.81% | **28.43%** | +0.62 pts | +5.82 pts | +3.85 pts | +2.51 pts | +2.92 pts |
| NBRx of the picks outside the fixed top, all | C28 | 1,209 | 2,713 | 2,357 | 1,608 | 2,922 | **2,888** | -34 | +1,679 | +175 | +531 | +1,280 |
| Group 1 actual NBRx, all | C28 | 1,811 | 307 | 867 | 1,412 | 519 | **553** | +34 | -1,258 | +246 | -314 | -859 |

Baseline runs (3.1 optimizer, 3.1 top-pred, NBA 3.0, iteration 8b) are roster only, so their "all" and "roster only" values are the same.

* Iteration 10 gives up 500 Group 2 doctors vs 9b. The 505 (C27) / 500 (C28) doctors dropped from 9b wrote only 40 / 34 NBRx, so Group 2 NBRx falls only 0.5% and the conversion rate rises by about 0.6 pts.
* Iteration 10 stays above the 3.1 optimizer, NBA 3.0 and iteration 8b on every NBRx row. Roster-only NBRx is still 148 (C27) / 196 (C28) below 3.1 top-pred, which calls about 3,370 more roster doctors.
* Our test (roster only): doctors recommended but not called converted at 21.18% (C27) / 23.32% (C28), vs 5.52% / 6.68% for doctors called without a recommendation (9b: 20.66% vs 5.47% / 22.70% vs 6.74%).

## 5. What changed vs iteration 9b

| Item | Iteration 9b | Iteration 10 |
|---|---|---|
| Group 2 doctor rule | at most 18,000 (solver used all 18,000) | between 16,500 and 17,500 (solver uses 17,500) |
| Doctors 0 / 1 / 2 calls, C27 | 11,470 / 16,526 / 1,474 | 11,970 / 15,528 / 1,972 |
| Doctors 0 / 1 / 2 calls, C28 | 12,353 / 16,528 / 1,472 | 12,853 / 15,528 / 1,972 |
| Objective C27 / C28 | 2,742.24 / 2,928.46 | 2,703.94 / 2,886.28 |
| Group 2 NBRx all, C27 / C28 | 7,790 / 8,546 | 7,750 / 8,512 |
| Everything else (fixed top, 45/territory, missing-HCP rules, NW rule, 20,000 calls) | - | unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of calls.
* Doctors missing from the roster can be recommended but are always NOT CALLED, which lowers the all-doctor numbers.
* With fewer doctors the 500 freed calls go to 2-call rows; the backtest does not show a gain from the second call (2-call Medium rows convert below 1-call rows).
