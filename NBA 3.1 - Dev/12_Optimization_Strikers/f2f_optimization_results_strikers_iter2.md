# F2F optimization results - Strikers (CR4/CR5), iteration 2 (15K existing / 5K new writer calls)

Backtest of one prediction month per cohort (C27, C28) with the Strikers iteration 10 rules and larger budgets: 15,000 existing-writer calls (85 per territory) and 5,000 new-writer calls (29 per territory). Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2/<cohort>/`. Job 1029805096960020, run 1012597508378940 (23 Dec 2026, all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl). The job definition was not changed; the new values were passed as run parameters.

**Roster change vs iteration 10:** this run used the December 2026 Strikers roster (`Kerendia Overlay roster 20261211.csv`, 184 territories, 109 A / 75 B), because the shared NBA 3.0 `00_config` now points to it. Iteration 10 used the November roster (`20261120`, 179 territories). December adds 520A, 580A, 582B, 604B, 609B, 651A, 680A, 696A and drops 532B, 552A, 665A. So the comparison with iteration 10 (section 4) mixes the budget change with a roster change (about 430 more existing writers aligned per cohort). The user chose to keep the December roster.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10 -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 (unchanged) |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter10/<cohort>/counterfactuals_w_hcp_value` (read only) |
| OPT_SUFFIX | strikers_iter2 |
| Territories | `CP_KER_HCP` FF in CR4/CR5, `zip_terr_mapping_striker_path` (Q4 2026), territories ending in CZ dropped, A = CR4 (PCP/ENDO), B = CR5 (CARD/NEPH/HOS/OTHER); roster `Kerendia Overlay roster 20261211.csv`, 184 territories (181 with aligned HCPs) |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer calls | at most 15,000 (OPT_CALLS as a maximum), at most 85 per roster territory, at most 1,213 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 17,500 (HCP_CAP) |
| Calls per existing-writer row | 0, 1 or 2; objective captured (sum of predicted NBRx of the called rows at their call level) |
| New writers | top_pred, at most 29 per territory, budget 5,000, 0.01 new-writer threshold |
| Scaling | NOT_IN_ROSTER cap and doctor cap are back at the iteration 10 core values (1,213 / 17,500) for the 15,000 budget; territory limits 85 (existing) and 29 (new) chosen so that 181 territories can take the 15,000 / 5,000 budgets |
| Group 1 / Group 2 | Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls (one row per doctor, BH_ID) |
| CALLED / NOT CALLED | whether the doctor got any Kerendia F2F call in the prediction month (any rep team) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from iteration 10)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 1,213 calls) but are always counted NOT CALLED |
| Missing non-writer | gets 1 call only if new-writer budget is left; the roster plan uses all 5,000, so missing non-writers get 0 calls |
| Doctor with no territory | not in the grid of existing writers (as in iteration 10) |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer calls (max 15,000) | 15,000 | 15,000 |
| Roster calls / NOT_IN_ROSTER calls (cap 1,213) | 13,787 / 1,213 | 13,787 / 1,213 |
| Roster territories with existing writers / at the 85 limit | 181 / 107 | 181 / 107 |
| Max / min calls in a roster territory | 85 / 27 | 85 / 27 |
| Group 2 existing-writer doctors (range 0-17,500) | 14,989 | 14,998 |
| Existing-writer rows 0 / 1 / 2 calls | 14,481 / 14,978 / 11 | 15,355 / 14,996 / 2 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of called rows | 6,676.74 | 7,058.67 |
| LP bound / gap | 6,676.74 / ~0 | 7,058.67 / ~0 |
| Solver status | HiGHS Optimal, 4.5 s | HiGHS Optimal, 4.5 s |
| Lowest predicted NBRx of a called row: roster / NOT_IN_ROSTER | 0.011 / 0.543 | 0.016 / 0.573 |
| New-writer calls (budget 5,000) / max per territory (29) | 5,000 / 29 | 5,000 / 29 |
| New-writer territories with calls / at the 29 limit | 181 / 146 | 181 / 143 |
| Territories outside the December roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Existing-writer grid / non-writer grid (doctors) | 29,470 / 265,232 | 30,353 / 264,349 |
| Missing doctors in a CALLED row | 0 | 0 |

Both budgets now bind. Existing writers: the 15,000 calls are all used. The NOT_IN_ROSTER cap (1,213) also binds: the lowest off-roster pick (0.54-0.57 predicted NBRx) is far above the lowest roster pick (0.01-0.02), so more off-roster calls would raise the objective. 107 of the 181 territories reach 85 calls. Of the 74 below 85, 10 (C27) / 3 (C28) have called every writer they have; the other 64 / 71 still have writers, but their next pick is below the national cut-off. New writers: 5,000 calls; 146 / 143 territories reach 29, and the others stop because the national budget keeps the 5,000 highest of the per-territory top 29.

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 / 2 | Predicted NBRx of called HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 1,000 | 1,000 | 28,470 / 453 / 547 | 2,387.68 | ~0 |
| C27 | Fixed 1,500 | 1,500 | 27,970 / 687 / 813 | 2,958.92 | ~0 |
| C27 | Fixed 2,000 | 2,000 | 27,470 / 923 / 1,077 | 3,417.00 | ~0 |
| C27 | Range 0-17,500 (chosen plan) | 14,989 | 14,481 / 14,978 / 11 | 6,676.74 | ~0 |
| C28 | Fixed 1,000 | 1,000 | 29,353 / 478 / 522 | 2,488.40 | ~0 |
| C28 | Fixed 1,500 | 1,500 | 28,853 / 714 / 786 | 3,087.81 | ~0 |
| C28 | Fixed 2,000 | 2,000 | 28,353 / 958 / 1,042 | 3,571.19 | ~0 |
| C28 | Range 0-17,500 (chosen plan) | 14,998 | 15,355 / 14,996 / 2 | 7,058.67 | ~0 |

With a free doctor count the solver spreads almost every call to a different doctor (11 / 2 two-call rows). The fixed counts (1,000-2,000, kept from iteration 10) are far below the chosen 14,989 / 14,998 doctors and force most calls into 2-call rows, so they are much lower; they are information only.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 667 | 78 | 96 | 0.144 | 11.69% |
| NOT CALLED | 13,814 | 1,091 | 1,364 | 0.099 | 7.90% |
| **Total** | **14,481** | **1,169** | **1,460** | **0.101** | **8.07%** |

Of which missing from the Strikers roster (always NOT CALLED): 9,559 doctors, 961 wrote, 1,218 NBRx. 2,168 of them were actually called in the prediction month. Roster only: 4,922 doctors, 208 wrote, 242 NBRx (4.23%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,453 | 1,730 | 3,128 | 0.574 | 31.73% |
| NOT CALLED | 9,536 | 2,131 | 3,573 | 0.375 | 22.35% |
| **Total** | **14,989** | **3,861** | **6,701** | **0.447** | **25.76%** |

Of which missing from the Strikers roster (always NOT CALLED): 1,213 doctors, 712 wrote, 1,543 NBRx. 725 of them were actually called in the prediction month. Roster only: 13,776 doctors, 3,149 wrote, 5,158 NBRx (22.86%).

Split by recommended calls and roster status (all rows are Medium; there is no fixed top)

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 667 | 78 | 96 | 0.144 | 11.69% |
| 0 | roster | NOT CALLED | 4,255 | 130 | 146 | 0.034 | 3.06% |
| 0 | missing | NOT CALLED | 9,559 | 961 | 1,218 | 0.127 | 10.05% |
| 1 | roster | CALLED | 5,450 | 1,730 | 3,128 | 0.574 | 31.74% |
| 1 | roster | NOT CALLED | 8,315 | 1,416 | 2,027 | 0.244 | 17.03% |
| 1 | missing | NOT CALLED | 1,213 | 712 | 1,543 | 1.272 | 58.70% |
| 2 | roster | CALLED | 3 | 0 | 0 | 0.000 | 0.00% |
| 2 | roster | NOT CALLED | 8 | 3 | 3 | 0.375 | 37.50% |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 808 | 69 | 88 | 0.109 | 8.54% |
| NOT CALLED | 14,547 | 1,236 | 1,507 | 0.104 | 8.50% |
| **Total** | **15,355** | **1,305** | **1,595** | **0.104** | **8.50%** |

Of which missing from the Strikers roster (always NOT CALLED): 9,884 doctors, 1,053 wrote, 1,304 NBRx. 2,180 of them were actually called in the prediction month. Roster only: 5,471 doctors, 252 wrote, 291 NBRx (4.61%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,735 | 1,875 | 3,497 | 0.610 | 32.69% |
| NOT CALLED | 9,263 | 2,282 | 3,973 | 0.429 | 24.64% |
| **Total** | **14,998** | **4,157** | **7,470** | **0.498** | **27.72%** |

Of which missing from the Strikers roster (always NOT CALLED): 1,213 doctors, 783 wrote, 1,764 NBRx. 702 of them were actually called in the prediction month. Roster only: 13,785 doctors, 3,374 wrote, 5,706 NBRx (24.48%).

Split by recommended calls and roster status

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 808 | 69 | 88 | 0.109 | 8.54% |
| 0 | roster | NOT CALLED | 4,663 | 183 | 203 | 0.044 | 3.92% |
| 0 | missing | NOT CALLED | 9,884 | 1,053 | 1,304 | 0.132 | 10.65% |
| 1 | roster | CALLED | 5,735 | 1,875 | 3,497 | 0.610 | 32.69% |
| 1 | roster | NOT CALLED | 8,048 | 1,497 | 2,203 | 0.274 | 18.60% |
| 1 | missing | NOT CALLED | 1,213 | 783 | 1,764 | 1.454 | 64.55% |
| 2 | roster | NOT CALLED | 2 | 2 | 6 | 3.000 | 100.00% |

## 2. Distribution of recommended calls (0 / 1 / 2)

| Run | Cohort | Unit | 0 calls | 1 call | 2 calls | Total |
|---|---|---|---|---|---|---|
| Strikers iter10 | C27 | Doctors (BH_ID) | 27,058 (91.8%) | 2,412 (8.2%) | 0 (0.0%) | 29,470 |
| Strikers iter10 | C28 | Doctors (BH_ID) | 27,941 (92.1%) | 2,412 (7.9%) | 0 (0.0%) | 30,353 |
| Strikers iter2 | C27 | Doctors (BH_ID) | 14,481 (49.1%) | 14,978 (50.8%) | 11 (0.04%) | 29,470 |
| Strikers iter2 | C28 | Doctors (BH_ID) | 15,355 (50.6%) | 14,996 (49.4%) | 2 (0.01%) | 30,353 |

Existing-writer rows with calls, predicted vs actual NBRx

| Run | Cohort | Rows with calls | Predicted NBRx | Actual NBRx |
|---|---|---|---|---|
| Strikers iter10 | C27 | 2,412 | 3,356 | 3,188 |
| Strikers iter10 | C28 | 2,412 | 3,505 | 3,605 |
| Strikers iter2 | C27 | 14,989 | 6,677 | 6,701 |
| Strikers iter2 | C28 | 14,998 | 7,059 | 7,470 |

## 3. Non-writers (new writers) whole universe

The roster plan (top_pred, 29 per territory) uses the whole 5,000 budget, so no missing non-writer gets a call; Group 2 is roster only. Predicted NBRx of the 5,000 picks: 470.8 (C27) / 481.0 (C28); lowest pick 0.036 / 0.037.

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,214 | 147 | 181 | 0.043 | 3.49% |
| NOT CALLED | 256,018 | 1,516 | 1,669 | 0.007 | 0.59% |
| **Total** | **260,232** | **1,663** | **1,850** | **0.007** | **0.64%** |

Of which missing from the Strikers roster (always NOT CALLED): 239,083 doctors, 1,208 wrote, 1,319 NBRx; 8,062 of them were actually called. Roster only: 21,149 doctors, 455 wrote, 531 NBRx (2.15%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,820 | 167 | 208 | 0.114 | 9.18% |
| NOT CALLED | 3,180 | 228 | 275 | 0.086 | 7.17% |
| **Total** | **5,000** | **395** | **483** | **0.097** | **7.90%** |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,411 | 157 | 210 | 0.048 | 3.56% |
| NOT CALLED | 254,938 | 1,358 | 1,512 | 0.006 | 0.53% |
| **Total** | **259,349** | **1,515** | **1,722** | **0.007** | **0.58%** |

Of which missing from the Strikers roster (always NOT CALLED): 237,657 doctors, 1,041 wrote, 1,150 NBRx; 7,555 of them were actually called. Roster only: 21,692 doctors, 474 wrote, 572 NBRx (2.19%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,851 | 158 | 211 | 0.114 | 8.54% |
| NOT CALLED | 3,149 | 219 | 256 | 0.081 | 6.95% |
| **Total** | **5,000** | **377** | **467** | **0.093** | **7.54%** |

## 4. Comparison vs Strikers iteration 10 (5,750 / 5,750 budgets, November roster)

| Metric | Cohort | Strikers iter10 | **Strikers iter2** | iter2 vs iter10 |
|---|---|---|---|---|
| Existing-writer recommended calls | C27 | 2,412 | **15,000** | +12,588 |
| Existing-writer Group 2 doctors, all | C27 | 2,412 | **14,989** | +12,577 |
| Existing-writer Group 2 doctors who wrote, all | C27 | 1,407 | **3,861** | +2,454 (+174.4%) |
| **Existing-writer Group 2 actual NBRx, all** | C27 | 3,188 | **6,701** | +3,513 (+110.2%) |
| Existing-writer Group 2 conversion rate, all | C27 | 58.33% | **25.76%** | -32.57 pts |
| Existing-writer Group 2 NBRx per recommended call | C27 | 1.322 | **0.447** | -0.875 |
| Existing-writer Group 2 doctors / NBRx, roster only | C27 | 1,947 / 2,212 | **13,776 / 5,158** | +11,829 / +2,946 |
| New-writer Group 2 doctors | C27 | 5,750 | **5,000** | -750 (-13.0%) |
| New-writer Group 2 doctors who wrote | C27 | 445 | **395** | -50 (-11.2%) |
| **New-writer Group 2 actual NBRx** | C27 | 547 | **483** | -64 (-11.7%) |
| New-writer Group 2 conversion rate | C27 | 7.74% | **7.90%** | +0.16 pts |
| Existing-writer recommended calls | C28 | 2,412 | **15,000** | +12,588 |
| Existing-writer Group 2 doctors, all | C28 | 2,412 | **14,998** | +12,586 |
| Existing-writer Group 2 doctors who wrote, all | C28 | 1,465 | **4,157** | +2,692 (+183.8%) |
| **Existing-writer Group 2 actual NBRx, all** | C28 | 3,605 | **7,470** | +3,865 (+107.2%) |
| Existing-writer Group 2 conversion rate, all | C28 | 60.74% | **27.72%** | -33.02 pts |
| Existing-writer Group 2 NBRx per recommended call | C28 | 1.495 | **0.498** | -0.997 |
| Existing-writer Group 2 doctors / NBRx, roster only | C28 | 1,947 / 2,485 | **13,785 / 5,706** | +11,838 / +3,221 |
| New-writer Group 2 doctors | C28 | 5,750 | **5,000** | -750 (-13.0%) |
| New-writer Group 2 doctors who wrote | C28 | 417 | **377** | -40 (-9.6%) |
| **New-writer Group 2 actual NBRx** | C28 | 522 | **467** | -55 (-10.5%) |
| New-writer Group 2 conversion rate | C28 | 7.25% | **7.54%** | +0.29 pts |

* Overlap with iteration 10: 2,393 (C27) / 2,394 (C28) of the 2,412 iteration 10 existing-writer Group 2 doctors are also in iter2 Group 2; the other 19 / 18 were all on the three territories that left the roster (665A, 532B, 552A). For new writers, 4,541 of the 5,000 iter2 picks are also iteration 10 picks (both cohorts).
* Existing writers: 6.2x the calls give 2.1x the Group 2 NBRx (6,701 / 7,470). Calls beyond the best 11 per territory go to lower-value writers, so conversion falls from about 59-61% to 26-28%, and NBRx per call from 1.3-1.5 to 0.45-0.50. Group 2 now holds 82% of existing-writer NBRx in both cohorts (6,701 of 8,161; 7,470 of 9,065), vs 39-40% in iteration 10.
* New writers: 750 fewer calls, spread less deeply (29 instead of 45 per territory), keep conversion about the same (+0.2-0.3 pts), with about 11% fewer NBRx.
* Our test (existing writers, roster only, 1-call rows): doctors recommended but not called converted at 17.03% (C27) / 18.60% (C28), vs 11.69% / 8.54% for doctors called without a recommendation.

## 5. What changed vs Strikers iteration 10

| Item | Strikers iteration 10 | Strikers iteration 2 |
|---|---|---|
| Roster | November 2026 (`20261120`), 179 territories (177 with HCPs) | December 2026 (`20261211`), 184 territories (181 with HCPs) |
| Existing-writer calls | at most 5,750; the plan uses 2,412 | at most 15,000; the plan uses 15,000 |
| Existing-writer territory limit | 11 | 85 |
| NOT_IN_ROSTER existing-writer calls | at most 465 (465 used) | at most 1,213 (1,213 used) |
| Existing-writer doctor range | 0-6,705 (2,412 used) | 0-17,500 (14,989 / 14,998 used) |
| New writers | top_pred, 45 per territory, 5,750 budget | top_pred, 29 per territory, 5,000 budget |
| Everything else (no fixed top, captured objective, 0/1/2 calls, missing-HCP rules, CALLED definition, 0.01 threshold, sensitivity 1,000/1,500/2,000) | - | unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of calls.
* CALLED counts any Kerendia F2F call (any rep team), so it does not isolate Strikers rep activity.
* The roster changed between the two runs (see top), so section 4 is not a pure budget comparison.
* Most existing writers in Group 1 (9,559 / 9,884) and most non-writers (about 238,000) are not on a Strikers territory; they are always NOT CALLED, which lowers the all-doctor numbers.
* The NOT_IN_ROSTER cap (1,213) binds and its last pick is much better than the last roster pick; a higher cap would raise predicted NBRx, but those calls cannot be made by a Strikers territory.
