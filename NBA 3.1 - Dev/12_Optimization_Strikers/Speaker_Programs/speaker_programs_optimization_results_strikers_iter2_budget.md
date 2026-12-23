# Speaker program optimization results - Strikers (CR4/CR5), iteration 2, budget from integration output

Backtest of one prediction month per cohort (C27, C28) with the speaker program plan aligned to the Strikers (overlay) territories. This version sets the budget the same way as the latest F2F Strikers run: take the CR4 + CR5 invitations from the integration output (notebook 03) and round up. Source: `solve_summary`, `doctor_range_sensitivity`, `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp` and the plan tables in `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_budget/<cohort>/`. Job 508124843593835, run 1109380985117653 (all 16 tasks SUCCESS, about 14 minutes). The earlier Strikers outputs (`strikers_iter2`, `strikers_iter2_doc`) and the core `best_v1_iter2` outputs were not rewritten (Delta history: still version 0, last written on 2026-12-22).

## How the budget was set

The integration output job (661351070256502) was rerun for speaker programs on the iteration 2 results (existing writers `best_v1_iter2`, new writers `best_v1`, the new-writer plan iteration 2 uses). Notebook 03 maps each recommendation from the core CR1/CR2 territories to the Strikers CR4/CR5 territories. Invitations on CR4 + CR5:

| Writers | C27 CR4 | C27 CR5 | C27 total | C28 CR4 | C28 CR5 | C28 total | Budget |
|---|---|---|---|---|---|---|---|
| Existing writers | 5,071 | 4,755 | 9,826 | 4,989 | 4,842 | 9,831 | **11,000** |
| New writers | 6,681 | 3,880 | 10,561 | 6,884 | 4,079 | 10,963 | **12,000** |

Rounding follows the F2F example (about 13.9K -> 15K, about 3.6K -> 5K): round up to the next thousand and add 1,000. The other settings follow the latest F2F Strikers run: doctor cap and NOT_IN_ROSTER cap back to the core values, and the existing-writer limit = budget / 177 territories, rounded up. The new-writer plan is national (no territory limit), as in core.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/Speaker_Programs`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL speaker |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2_budget |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer invitations | at most 11,000 (OPT_CALLS), at most 63 per roster territory (11,000 / 177), at most 772 to NOT_IN_ROSTER rows (core value) |
| Existing-writer doctor range | 0 (HCP_MIN) to 14,200 (HCP_CAP, core value) |
| Invitations per existing-writer row | 0 or 1; objective captured (sum of predicted NBRx of the invited rows) |
| New writers | national optimizer, budget 12,000, at most 20% of eligible non-writers (core rule), 0.01 new-writer threshold |
| Group 1 / Group 2 | Group 1 = 0 recommended invitations; Group 2 = 1 invitation (one row per doctor, BH_ID) |
| ATTENDED / NOT ATTENDED | whether the doctor actually attended a speaker program in the prediction month |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 772) but are always counted NOT ATTENDED |
| Missing non-writer | gets 1 invitation only if new-writer budget is left after the roster plan (this run: yes, 2,920 / 2,561) |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer invitations (max 11,000) | 11,000 | 11,000 |
| Roster / NOT_IN_ROSTER invitations (cap 772) | 10,228 / 772 | 10,228 / 772 |
| CR4 / CR5 invitations in the plan (integration output) | 5,909 / 4,319 (5,071 / 4,755) | 5,885 / 4,343 (4,989 / 4,842) |
| Roster territories with existing writers / at the 63 limit | 181 / 112 | 181 / 112 |
| Max invitations in a roster territory | 63 | 63 |
| Group 2 existing-writer doctors (range 0-14,200) | 11,000 | 11,000 |
| Objective = predicted NBRx of invited rows | 7,738.34 | 8,368.87 |
| Solver status | HiGHS Optimal, gap ~0, 3.0 s | HiGHS Optimal, gap ~0, 3.2 s |
| New-writer invitations (budget 12,000): roster plan / missing non-writers | 9,080 / 2,920 | 9,439 / 2,561 |
| New-writer CR4 / CR5 invitations in the roster plan (integration output) | 5,523 / 3,557 (6,681 / 3,880) | 5,752 / 3,687 (6,884 / 4,079) |
| New-writer territories with invitations / max per territory | 181 / 129 | 181 / 129 |
| Duplicate doctors (EW / NW plan) | 0 / 0 | 0 / 0 |
| Capped alert file (35 doctors per territory): doctors / max per territory | 6,313 / 35 | 6,302 / 35 |

The existing-writer plan uses the whole 11,000; the 63 limit is reached on 112 of 181 territories, and the CR4 share is a bit higher than in the integration output. The new-writer budget is also fully used, but the 20% rule stops the roster plan at 9,080 / 9,439, so 2,920 / 2,561 invitations go to missing non-writers (doctors not on a Strikers territory).

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Predicted NBRx of invited rows (objective) | Gap vs LP bound |
|---|---|---|---|---|
| C27 | Fixed 7,000 | 7,000 | 6,938.22 | ~0 |
| C27 | Fixed 9,000 | 9,000 | 7,443.05 | ~0 |
| C27 | Fixed 11,000 | 11,000 | 7,738.34 | ~0 |
| C27 | Range 0-14,200 (chosen plan) | 11,000 | 7,738.34 | ~0 |
| C28 | Fixed 7,000 | 7,000 | 7,484.22 | ~0 |
| C28 | Fixed 9,000 | 9,000 | 8,039.07 | ~0 |
| C28 | Fixed 11,000 | 11,000 | 8,368.87 | ~0 |
| C28 | Range 0-14,200 (chosen plan) | 11,000 | 8,368.87 | ~0 |

With 1 invitation per doctor, the doctor count equals the invitations, so the chosen plan is the same as the fixed 11,000 test.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 3 | 2 | 2 | 0.667 | 66.67% |
| NOT ATTENDED | 18,467 | 1,608 | 2,047 | 0.111 | 8.71% |
| **Total** | **18,470** | **1,610** | **2,049** | **0.111** | **8.72%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 10,000 doctors, 1,148 wrote, 1,515 NBRx; 6 of them actually attended a speaker program in the prediction month. Roster only: 8,470 doctors, 462 wrote, 534 NBRx (5.45%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 19 | 9 | 38 | 2.000 | 47.37% |
| NOT ATTENDED | 10,981 | 3,411 | 6,074 | 0.553 | 31.06% |
| **Total** | **11,000** | **3,420** | **6,112** | **0.556** | **31.09%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 772 doctors, 525 wrote, 1,246 NBRx; 1 of them actually attended a speaker program in the prediction month. Roster only: 10,228 doctors, 2,895 wrote, 4,866 NBRx (28.30%).

Split by recommended invitations and roster status

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 10,000 | 1,148 | 1,515 | 0.151 | 11.48% |
| 0 | roster | ATTENDED | 3 | 2 | 2 | 0.667 | 66.67% |
| 0 | roster | NOT ATTENDED | 8,467 | 460 | 532 | 0.063 | 5.43% |
| 1 | missing | NOT ATTENDED | 772 | 525 | 1,246 | 1.614 | 68.01% |
| 1 | roster | ATTENDED | 19 | 9 | 38 | 2.000 | 47.37% |
| 1 | roster | NOT ATTENDED | 10,209 | 2,886 | 4,828 | 0.473 | 28.27% |

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 13 | 1 | 2 | 0.154 | 7.69% |
| NOT ATTENDED | 19,340 | 1,848 | 2,336 | 0.121 | 9.56% |
| **Total** | **19,353** | **1,849** | **2,338** | **0.121** | **9.55%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 10,325 doctors, 1,283 wrote, 1,673 NBRx; 26 of them actually attended a speaker program in the prediction month. Roster only: 9,028 doctors, 566 wrote, 665 NBRx (6.27%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 56 | 20 | 34 | 0.607 | 35.71% |
| NOT ATTENDED | 10,944 | 3,593 | 6,693 | 0.612 | 32.83% |
| **Total** | **11,000** | **3,613** | **6,727** | **0.612** | **32.85%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 772 doctors, 553 wrote, 1,395 NBRx; 3 of them actually attended a speaker program in the prediction month. Roster only: 10,228 doctors, 3,060 wrote, 5,332 NBRx (29.92%).

Split by recommended invitations and roster status

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 10,325 | 1,283 | 1,673 | 0.162 | 12.43% |
| 0 | roster | ATTENDED | 13 | 1 | 2 | 0.154 | 7.69% |
| 0 | roster | NOT ATTENDED | 9,015 | 565 | 663 | 0.074 | 6.27% |
| 1 | missing | NOT ATTENDED | 772 | 553 | 1,395 | 1.807 | 71.63% |
| 1 | roster | ATTENDED | 56 | 20 | 34 | 0.607 | 35.71% |
| 1 | roster | NOT ATTENDED | 10,172 | 3,040 | 5,298 | 0.521 | 29.89% |

## 2. Distribution of recommended invitations

| Run | Cohort | 0 / 1 invitations (doctors) | Total |
|---|---|---|---|
| Core iteration 2 | C27 | 15,689 / 13,781 | 29,470 |
| Core iteration 2 | C28 | 16,575 / 13,778 | 30,353 |
| Strikers, scaled by territories | C27 | 25,944 / 3,526 | 29,470 |
| Strikers, scaled by territories | C28 | 26,827 / 3,526 | 30,353 |
| Strikers, scaled by doctors | C27 | 23,214 / 6,256 | 29,470 |
| Strikers, scaled by doctors | C28 | 24,097 / 6,256 | 30,353 |
| **Strikers, budget from integration** | C27 | 18,470 / 11,000 | 29,470 |
| **Strikers, budget from integration** | C28 | 19,353 / 11,000 | 30,353 |

## 3. Non-writers (new writers) whole universe

Group 2 = the roster plan (9,080 / 9,439) plus missing non-writers who got 1 invitation from the budget left over (2,920 / 2,561, always NOT ATTENDED).

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 31 | 0 | 0 | 0.000 | 0.00% |
| NOT ATTENDED | 253,203 | 1,306 | 1,412 | 0.006 | 0.52% |
| **Total** | **253,234** | **1,306** | **1,412** | **0.006** | **0.52%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 216,916 doctors, 834 wrote, 885 NBRx; 70 of them actually attended a speaker program. Roster only: 36,318 doctors, 472 wrote, 527 NBRx (1.30%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 16 | 6 | 11 | 0.688 | 37.50% |
| NOT ATTENDED | 11,984 | 746 | 910 | 0.076 | 6.22% |
| **Total** | **12,000** | **752** | **921** | **0.077** | **6.27%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 2,920 doctors, 217 wrote, 262 NBRx; 6 of them actually attended a speaker program. Roster only: 9,080 doctors, 535 wrote, 659 NBRx (5.89%).

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 58 | 2 | 2 | 0.034 | 3.45% |
| NOT ATTENDED | 252,292 | 1,174 | 1,295 | 0.005 | 0.47% |
| **Total** | **252,350** | **1,176** | **1,297** | **0.005** | **0.47%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 214,597 doctors, 715 wrote, 770 NBRx; 106 of them actually attended a speaker program. Roster only: 37,753 doctors, 461 wrote, 527 NBRx (1.22%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 33 | 2 | 3 | 0.091 | 6.06% |
| NOT ATTENDED | 11,967 | 714 | 889 | 0.074 | 5.97% |
| **Total** | **12,000** | **716** | **892** | **0.074** | **5.97%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 2,561 doctors, 201 wrote, 249 NBRx; 12 of them actually attended a speaker program. Roster only: 9,439 doctors, 515 wrote, 643 NBRx (5.46%).

## Details for the team

**Comparison of the Strikers versions** (Group 2 = doctors with 1 recommended invitation)

| Item | Cohort | Core iteration 2 | Strikers, territories | Strikers, doctors | **Strikers, budget from integration** |
|---|---|---|---|---|---|
| Existing-writer Group 2 doctors | C27 | 13,781 | 3,526 | 6,256 | **11,000** |
| Existing-writer Group 2 doctors who wrote | C27 | 4,299 | 1,905 | 2,791 | **3,420** |
| **Existing-writer Group 2 actual NBRx** | C27 | 7,338 | 3,964 | 5,331 | **6,112** |
| Existing-writer Group 2 conversion rate | C27 | 31.20% | 54.03% | 44.61% | **31.09%** |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.532 | 1.124 | 0.852 | **0.556** |
| New-writer Group 2 doctors | C27 | 14,000 | 5,366 | 9,380 | **12,000** |
| **New-writer Group 2 actual NBRx** | C27 | 982 | 486 | 730 | **921** |
| New-writer Group 2 conversion rate | C27 | 5.77% | 7.29% | 6.31% | **6.27%** |
| Existing-writer Group 2 doctors | C28 | 13,778 | 3,526 | 6,256 | **11,000** |
| Existing-writer Group 2 doctors who wrote | C28 | 4,590 | 1,936 | 2,907 | **3,613** |
| **Existing-writer Group 2 actual NBRx** | C28 | 8,080 | 4,360 | 5,838 | **6,727** |
| Existing-writer Group 2 conversion rate | C28 | 33.31% | 54.91% | 46.47% | **32.85%** |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.586 | 1.237 | 0.933 | **0.612** |
| New-writer Group 2 doctors | C28 | 14,000 | 5,366 | 9,380 | **12,000** |
| **New-writer Group 2 actual NBRx** | C28 | 933 | 474 | 667 | **892** |
| New-writer Group 2 conversion rate | C28 | 5.38% | 6.97% | 5.65% | **5.97%** |

A bigger plan reaches more prescribing doctors (more NBRx in total), but the extra doctors are weaker, so conversion and NBRx per doctor go down, to about the core level.

**What changed**

| Item | Strikers, territories | Strikers, doctors | Strikers, budget from integration |
|---|---|---|---|
| Budget rule | core x 0.383 | core x 0.68 / 0.67 | CR4 + CR5 from integration output, rounded up |
| Existing-writer invitations | at most 3,526 | at most 6,256 | at most 11,000 |
| Existing-writer territory limit | 28 | 50 | 63 |
| NOT_IN_ROSTER cap | 296 | 772 | 772 |
| Existing-writer doctor range | 0-5,443 | 0-9,656 | 0-14,200 |
| New writers | national, budget 5,366 | national, budget 9,380 | national, budget 12,000 |

**Limits and open points**

* The 20% rule for new writers (core rule, not changed) caps the roster plan at about 9,000 to 9,400, so 2,920 / 2,561 invitations go to doctors not on a Strikers territory. Raising the 20% share would keep the full 12,000 on Strikers doctors.
* On 2026-12-23 the shared config (3.0 `00_config`) switched the overlay roster from `Kerendia Overlay roster 20261120.csv` (179 territories, 177 with HCPs) to `Kerendia Overlay roster 20261211.csv` (184 territories, 181 with HCPs; added 520A, 580A, 582B, 604B, 609B, 651A, 680A, 696A; removed 532B, 552A, 665A). This run and the F2F Strikers run of the same day use the December roster. The limit was set with 177, like the F2F Strikers run; with 181 it would be 61.
* The final alert step keeps at most 35 doctors per territory (same rule as F2F and core), so the capped alert file has about 6,300 doctors, not the 11,000 in the plan.
* Attendance is very rare (19 / 56 attended in Group 2), so the ATTENDED rows are too small to judge the effect of speaker programs.
* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the program.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
