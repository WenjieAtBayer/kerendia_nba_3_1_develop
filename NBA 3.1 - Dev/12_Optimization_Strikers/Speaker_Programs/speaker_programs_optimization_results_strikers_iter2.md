# Speaker program optimization results - Strikers (CR4/CR5), iteration 2 rules

Backtest of one prediction month per cohort (C27, C28) with the speaker program plan aligned to the 179 Strikers (overlay) territories instead of the core CR1/CR2 territories. Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2/<cohort>/`. Job 508124843593835, run 945326849020709 (all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl). Smoke run 146102843215065 (serverless, 500 HCPs per cohort, suffix `strikers_iter2_smoke`) also succeeded. The core iteration 2 outputs (`lgb_tweedie_round_B_best_v1_iter2`) and md are unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/Speaker_Programs`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL speaker |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2 |
| Territories | same Strikers alignment as F2F Strikers iteration 10: CR4/CR5 overlay roster, 179 territories (177 with HCPs), territories ending in CZ dropped |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer invitations | at most 3,526 (OPT_CALLS as a maximum), at most 28 per roster territory, at most 296 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 5,443 (HCP_CAP) |
| Invitations per existing-writer row | 0 or 1; objective captured (sum of predicted NBRx of the chosen rows) |
| New writers | national optimizer (no territory limit), budget 5,366, 0.01 new-writer threshold |
| Scaling | 179 / 467 = 0.383 of the core iteration 2 budgets (9,200 -> 3,526, 14,200 doctors -> 5,443, 14,000 new-writer -> 5,366); NOT_IN_ROSTER cap 296 (scaled from the core plan); existing-writer limit 28 per territory (same as core) |
| Group 1 / Group 2 | Group 1 = 0 recommended invitations; Group 2 = 1 invitation (one row per doctor, BH_ID) |
| ATTENDED / NOT ATTENDED | whether the doctor actually attended a speaker program in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from F2F Strikers)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 296) but are always counted NOT ATTENDED |
| Missing non-writer | gets 1 invitation only if new-writer budget is left; the roster plan uses the whole budget, so missing non-writers get 0 |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer invitations (max 3,526) | 3,526 | 3,526 |
| Roster / NOT_IN_ROSTER invitations (cap 296) | 3,230 / 296 | 3,230 / 296 |
| Roster territories with existing writers / at the 28 limit | 177 / 55 | 177 / 57 |
| Max invitations in a roster territory | 28 | 28 |
| Group 2 existing-writer doctors (range 0-5,443) | 3,526 | 3,526 |
| Existing-writer rows 0 / 1 invitations | 25,944 / 3,526 | 26,827 / 3,526 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of chosen rows | 4,879.54 | 5,240.65 |
| LP bound / gap | 4,879.54 / ~0 | 5,240.65 / ~0 |
| Solver status | HiGHS Optimal, 3.4 s | HiGHS Optimal, 3.6 s |
| New-writer invitations (budget 5,366) / max per territory (no limit) | 5,366 / 80 | 5,366 / 77 |
| New-writer territories with invitations | 177 | 177 |
| Territories outside the overlay roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Existing-writer grid / non-writer grid (doctors) | 29,470 / 265,235 | 30,353 / 264,351 |
| Missing doctors in an ATTENDED row | 0 | 0 |

The whole 3,526 budget is used: 3,230 roster invitations + 296 NOT_IN_ROSTER. The 28 per territory limit is reached on 55 (C27) / 57 (C28) territories, so the budget binds, not the territory limit.

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 | Predicted NBRx of chosen HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 1,000 | 1,000 | 28,470 / 1,000 | 2,824.20 | ~0 |
| C27 | Fixed 2,000 | 2,000 | 27,470 / 2,000 | 3,912.80 | ~0 |
| C27 | Fixed 3,000 | 3,000 | 26,470 / 3,000 | 4,607.32 | ~0 |
| C27 | Range 0-5,443 (chosen plan) | 3,526 | 25,944 / 3,526 | 4,879.54 | ~0 |
| C28 | Fixed 1,000 | 1,000 | 29,353 / 1,000 | 3,009.04 | ~0 |
| C28 | Fixed 2,000 | 2,000 | 28,353 / 2,000 | 4,189.78 | ~0 |
| C28 | Fixed 3,000 | 3,000 | 27,353 / 3,000 | 4,943.17 | ~0 |
| C28 | Range 0-5,443 (chosen plan) | 3,526 | 26,827 / 3,526 | 5,240.65 | ~0 |

More invited doctors always add predicted NBRx; the chosen plan uses the whole budget (3,526 doctors, 1 invitation each).

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 10 | 5 | 6 | 0.600 | 50.00% |
| NOT ATTENDED | 25,934 | 3,120 | 4,191 | 0.162 | 12.03% |
| **Total** | **25,944** | **3,125** | **4,197** | **0.162** | **12.05%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 10,905 doctors, 1,514 wrote, 2,162 NBRx. 9 of them actually attended a program in the prediction month. Roster only: 15,039 doctors, 1,611 wrote, 2,035 NBRx (10.71%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 8 | 4 | 27 | 3.375 | 50.00% |
| NOT ATTENDED | 3,518 | 1,901 | 3,937 | 1.119 | 54.04% |
| **Total** | **3,526** | **1,905** | **3,964** | **1.124** | **54.03%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 296 doctors, 250 wrote, 774 NBRx. 2 of them actually attended a program in the prediction month. Roster only: 3,230 doctors, 1,655 wrote, 3,190 NBRx (51.24%).

Split by recommended invitations and roster status (no fixed top)

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 10,905 | 1,514 | 2,162 | 0.198 | 13.88% |
| 0 | roster | ATTENDED | 10 | 5 | 6 | 0.600 | 50.00% |
| 0 | roster | NOT ATTENDED | 15,029 | 1,606 | 2,029 | 0.135 | 10.69% |
| 1 | missing | NOT ATTENDED | 296 | 250 | 774 | 2.615 | 84.46% |
| 1 | roster | ATTENDED | 8 | 4 | 27 | 3.375 | 50.00% |
| 1 | roster | NOT ATTENDED | 3,222 | 1,651 | 3,163 | 0.982 | 51.24% |

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 46 | 8 | 9 | 0.196 | 17.39% |
| NOT ATTENDED | 26,781 | 3,518 | 4,696 | 0.175 | 13.14% |
| **Total** | **26,827** | **3,526** | **4,705** | **0.175** | **13.14%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 11,221 doctors, 1,668 wrote, 2,356 NBRx. 29 of them actually attended a program in the prediction month. Roster only: 15,606 doctors, 1,858 wrote, 2,349 NBRx (11.91%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 23 | 13 | 27 | 1.174 | 56.52% |
| NOT ATTENDED | 3,503 | 1,923 | 4,333 | 1.237 | 54.90% |
| **Total** | **3,526** | **1,936** | **4,360** | **1.237** | **54.91%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 296 doctors, 256 wrote, 890 NBRx. 0 of them actually attended a program in the prediction month. Roster only: 3,230 doctors, 1,680 wrote, 3,470 NBRx (52.01%).

Split by recommended invitations and roster status (no fixed top)

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 11,221 | 1,668 | 2,356 | 0.210 | 14.86% |
| 0 | roster | ATTENDED | 46 | 8 | 9 | 0.196 | 17.39% |
| 0 | roster | NOT ATTENDED | 15,560 | 1,850 | 2,340 | 0.150 | 11.89% |
| 1 | missing | NOT ATTENDED | 296 | 256 | 890 | 3.007 | 86.49% |
| 1 | roster | ATTENDED | 23 | 13 | 27 | 1.174 | 56.52% |
| 1 | roster | NOT ATTENDED | 3,207 | 1,667 | 3,443 | 1.074 | 51.98% |

## 2. Distribution of recommended invitations

| Run | Cohort | Unit | 0 / 1 invitations | Total |
|---|---|---|---|---|
| Core iteration 2 | C27 | Doctors (BH_ID) | 15,689 (53.2%) / 13,781 (46.8%) | 29,470 |
| Core iteration 2 | C28 | Doctors (BH_ID) | 16,575 (54.6%) / 13,778 (45.4%) | 30,353 |
| Strikers | C27 | Doctors (BH_ID) | 25,944 (88.0%) / 3,526 (12.0%) | 29,470 |
| Strikers | C28 | Doctors (BH_ID) | 26,827 (88.4%) / 3,526 (11.6%) | 30,353 |

## 3. Non-writers (new writers) whole universe

The national new-writer plan uses the whole 5,366 budget and picks only roster doctors, so no missing non-writer gets an invitation; Group 2 is roster only. Predicted NBRx of the picks: 875.0 (C27) / 930.0 (C28). With no territory limit, the most picks on one territory is 80 (C27) / 77 (C28).

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 34 | 2 | 6 | 0.176 | 5.88% |
| NOT ATTENDED | 259,835 | 1,665 | 1,841 | 0.007 | 0.64% |
| **Total** | **259,869** | **1,667** | **1,847** | **0.007** | **0.64%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 220,851 doctors, 1,065 wrote, 1,164 NBRx; 81 of them actually attended a program. Roster only: 39,018 doctors, 602 wrote, 683 NBRx (1.54%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 8 | 3 | 4 | 0.500 | 37.50% |
| NOT ATTENDED | 5,358 | 388 | 482 | 0.090 | 7.24% |
| **Total** | **5,366** | **391** | **486** | **0.091** | **7.29%** |

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 66 | 2 | 2 | 0.030 | 3.03% |
| NOT ATTENDED | 258,919 | 1,516 | 1,713 | 0.007 | 0.59% |
| **Total** | **258,985** | **1,518** | **1,715** | **0.007** | **0.59%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 218,218 doctors, 939 wrote, 1,046 NBRx; 126 of them actually attended a program. Roster only: 40,767 doctors, 579 wrote, 669 NBRx (1.42%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 17 | 2 | 3 | 0.176 | 11.76% |
| NOT ATTENDED | 5,349 | 372 | 471 | 0.088 | 6.95% |
| **Total** | **5,366** | **374** | **474** | **0.088** | **6.97%** |

## Details for the team

**Comparison vs core iteration 2 (CR1/CR2, 467 territories)**

| Metric | Cohort | Core iteration 2 | **Strikers** | Strikers vs core |
|---|---|---|---|---|
| Existing-writer Group 2 doctors, all | C27 | 13,781 | **3,526** | -10,255 (-74.4%) |
| Existing-writer Group 2 doctors who wrote, all | C27 | 4,299 | **1,905** | -2,394 (-55.7%) |
| **Existing-writer Group 2 actual NBRx, all** | C27 | 7,338 | **3,964** | -3,374 (-46.0%) |
| Existing-writer Group 2 conversion rate, all | C27 | 31.20% | **54.03%** | +22.83 pts |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.532 | **1.124** | +0.592 |
| New-writer Group 2 doctors | C27 | 14,000 | **5,366** | -8,634 (-61.7%) |
| New-writer Group 2 doctors who wrote | C27 | 808 | **391** | -417 (-51.6%) |
| **New-writer Group 2 actual NBRx** | C27 | 982 | **486** | -496 (-50.5%) |
| New-writer Group 2 conversion rate | C27 | 5.77% | **7.29%** | +1.52 pts |
| Existing-writer Group 2 doctors, all | C28 | 13,778 | **3,526** | -10,252 (-74.4%) |
| Existing-writer Group 2 doctors who wrote, all | C28 | 4,590 | **1,936** | -2,654 (-57.8%) |
| **Existing-writer Group 2 actual NBRx, all** | C28 | 8,080 | **4,360** | -3,720 (-46.0%) |
| Existing-writer Group 2 conversion rate, all | C28 | 33.31% | **54.91%** | +21.59 pts |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.586 | **1.237** | +0.650 |
| New-writer Group 2 doctors | C28 | 14,000 | **5,366** | -8,634 (-61.7%) |
| New-writer Group 2 doctors who wrote | C28 | 753 | **374** | -379 (-50.3%) |
| **New-writer Group 2 actual NBRx** | C28 | 933 | **474** | -459 (-49.2%) |
| New-writer Group 2 conversion rate | C28 | 5.38% | **6.97%** | +1.59 pts |

**What changed vs core iteration 2**

| Item | Core iteration 2 | Strikers |
|---|---|---|
| Territories | CR1/CR2 core roster, 467 territories | CR4/CR5 overlay roster, 179 territories (177 with HCPs), CZ territories dropped |
| Fixed top existing writers | 5,000 rows at 1 invitation | none |
| Existing-writer invitations | exactly 14,200 (5,000 fixed + 9,200 optimizer) | at most 3,526; the plan uses 3,526 |
| Existing-writer territory limit | 28 | 28 |
| NOT_IN_ROSTER existing-writer invitations | no limit | at most 296 (296 used) |
| Existing-writer doctor range | 13,000-14,200 | 0-5,443 (3,526 used) |
| New writers | national optimizer, budget 14,000 | national optimizer, budget 5,366 (budget now read from NW_CALL_BUDGET instead of a fixed 20% share) |
| New-writer plan in the 03_03 full-universe grid | plan of `best_v1` | plan of this run (`NW_PLAN_SUFFIX` empty); 03_03 runs after 04_02 |
| Everything else (captured objective, levels, missing-HCP rules, CALLED definition, 0.01 threshold) | - | unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the channel.
* ATTENDED counts any speaker program attendance in the prediction month, so it does not isolate Strikers activity.
* Most existing writers (about 10,600-11,200 in Group 1) and non-writers (about 218,000-240,000) are not on a Strikers territory; they are always counted as not reached, which lowers the all-doctor numbers.
* Very few doctors attended a speaker program in the prediction month (Group 2: 8 / 23), so the ATTENDED vs NOT ATTENDED split is not meaningful for speaker.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
