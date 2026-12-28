# Speaker program optimization results - Strikers (CR4/CR5), budgets scaled by doctor coverage

Backtest of one prediction month per cohort (C27, C28) with the speaker program plan aligned to the 179 Strikers (overlay) territories. This version sizes the budgets by how many doctors the Strikers roster covers (about 68% of the core roster doctors) instead of by territory count (179 / 467 = 38%). Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_doc/<cohort>/`. Job 508124843593835, run 978588941354565 (all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl), same notebooks as the territory-scaled run with new job parameters only. The territory-scaled results (`strikers_iter2`) and md, and the core iteration 2 outputs, are unchanged.

## Why scale by doctors

F2F calls are rep time, so the F2F Strikers budget was scaled by the number of territories (reps). Speaker invitations are not sent by reps, so the budget is sized by doctors instead: the Strikers roster has 18,269 (C27) / 18,836 (C28) existing writers vs 26,953 / 27,695 on the core roster, a ratio of 0.68. Non-writers: 44,384 / 46,133 vs 66,256 / 69,078 (0.67). This keeps invitations per doctor about the same as core.

The per-territory limit was changed together with the budget. With the territory-scaled limit of 28 per territory for existing writers (plus the new NOT_IN_ROSTER cap of 772), the plan could use at most 28 x 177 + 772 = 5,728 of the 6,256 invitations. The limit is therefore sized with the same doctor logic: a Strikers territory holds about 1.77x more doctors than a core territory (0.68 / 0.383), so the core limit is multiplied by 1.77 (28 -> 50). The new-writer plan has no territory limit, so it is not affected.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/Speaker_Programs`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL speaker |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2_doc |
| Territories | CR4/CR5 overlay roster, 179 territories (177 with HCPs), territories ending in CZ dropped (same as F2F Strikers) |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer invitations | at most 6,256, at most 50 per roster territory, at most 772 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 9,656 (HCP_CAP) |
| Invitations per existing-writer row | 0 or 1; objective captured (sum of predicted NBRx of the chosen rows) |
| New writers | national optimizer (no territory limit, at most 20% of eligible non-writers), budget 9,380, 0.01 new-writer threshold |
| Scaling rule | budgets x 0.68 (EW) / 0.67 (NW): 9,200 -> 6,256, 14,200 doctors -> 9,656, 14,000 new-writer -> 9,380; NOT_IN_ROSTER cap = core NOT_IN_ROSTER Group 2 doctors (about 1,135) x 0.68 = 772; per-territory limit = core limit x 0.68 / 0.383 (Strikers territories hold about 1.77x more doctors): 28 -> 50 |
| Group 1 / Group 2 | Group 1 = 0 recommended invitations; Group 2 = 1 or more (one row per doctor, BH_ID) |
| ATTENDED / NOT ATTENDED | whether the doctor actually attended a speaker program in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 772) but are always counted NOT ATTENDED |
| Missing non-writer | gets 1 invitation only if new-writer budget is left after the roster plan (this run: yes, see section 3) |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer invitations (max 6,256) | 6,256 | 6,256 |
| Roster / NOT_IN_ROSTER invitations (cap 772) | 5,484 / 772 | 5,484 / 772 |
| Roster territories with existing writers / at the 50 limit | 177 / 37 | 177 / 34 |
| Max invitations in a roster territory | 50 | 50 |
| Group 2 existing-writer doctors (range 0-9,656) | 6,256 | 6,256 |
| Existing-writer rows 0 / 1 invitations | 23,214 / 6,256 | 24,097 / 6,256 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of chosen rows | 6,587.70 | 7,101.12 |
| LP bound / gap | 6,587.70 / ~0 | 7,101.12 / ~0 |
| Solver status | HiGHS Optimal, 3.4 s | HiGHS Optimal, 3.6 s |
| New-writer roster plan invitations (budget 9,380) / max per territory (no limit) | 8,877 / 129 | 9,227 / 128 |
| New-writer territories with invitations | 177 | 177 |
| Territories outside the overlay roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Missing doctors in an ATTENDED row | 0 | 0 |

The existing-writer plan uses the whole 6,256 budget; the 50 per territory limit is reached on 37 (C27) / 34 (C28) territories. The national new-writer plan stops at 8,877 (C27) / 9,227 (C28) because it may pick at most 20% of the eligible non-writers; the rest of the 9,380 goes to missing non-writers (section 3).

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 | Predicted NBRx of chosen HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 4,000 | 4,000 | 25,470 / 4,000 | 5,630.18 | ~0 |
| C27 | Fixed 6,000 | 6,000 | 23,470 / 6,000 | 6,502.00 | ~0 |
| C27 | Fixed 8,000 | - | - | infeasible | - |
| C27 | Range 0-9,656 (chosen plan) | 6,256 | 23,214 / 6,256 | 6,587.70 | ~0 |
| C28 | Fixed 4,000 | 4,000 | 26,353 / 4,000 | 6,056.97 | ~0 |
| C28 | Fixed 6,000 | 6,000 | 24,353 / 6,000 | 7,008.23 | ~0 |
| C28 | Fixed 8,000 | - | - | infeasible | - |
| C28 | Range 0-9,656 (chosen plan) | 6,256 | 24,097 / 6,256 | 7,101.12 | ~0 |

More invited doctors add predicted NBRx; 8,000 doctors is infeasible because the budget is 6,256 invitations.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 7 | 4 | 4 | 0.571 | 57.14% |
| NOT ATTENDED | 23,207 | 2,235 | 2,826 | 0.122 | 9.63% |
| **Total** | **23,214** | **2,239** | **2,830** | **0.122** | **9.65%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 10,429 doctors, 1,233 wrote, 1,635 NBRx. 9 of them actually attended a program in the prediction month. Roster only: 12,785 doctors, 1,006 wrote, 1,195 NBRx (7.87%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 11 | 5 | 29 | 2.636 | 45.45% |
| NOT ATTENDED | 6,245 | 2,786 | 5,302 | 0.849 | 44.61% |
| **Total** | **6,256** | **2,791** | **5,331** | **0.852** | **44.61%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 772 doctors, 531 wrote, 1,301 NBRx. 2 of them actually attended a program in the prediction month. Roster only: 5,484 doctors, 2,260 wrote, 4,030 NBRx (41.21%).

Split by recommended invitations and roster status

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 10,429 | 1,233 | 1,635 | 0.157 | 11.82% |
| 0 | roster | ATTENDED | 7 | 4 | 4 | 0.571 | 57.14% |
| 0 | roster | NOT ATTENDED | 12,778 | 1,002 | 1,191 | 0.093 | 7.84% |
| 1 | missing | NOT ATTENDED | 772 | 531 | 1,301 | 1.685 | 68.78% |
| 1 | roster | ATTENDED | 11 | 5 | 29 | 2.636 | 45.45% |
| 1 | roster | NOT ATTENDED | 5,473 | 2,255 | 4,001 | 0.731 | 41.20% |

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 35 | 6 | 7 | 0.200 | 17.14% |
| NOT ATTENDED | 24,062 | 2,549 | 3,220 | 0.134 | 10.59% |
| **Total** | **24,097** | **2,555** | **3,227** | **0.134** | **10.60%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 10,745 doctors, 1,366 wrote, 1,787 NBRx. 26 of them actually attended a program in the prediction month. Roster only: 13,352 doctors, 1,189 wrote, 1,440 NBRx (8.91%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 34 | 15 | 29 | 0.853 | 44.12% |
| NOT ATTENDED | 6,222 | 2,892 | 5,809 | 0.934 | 46.48% |
| **Total** | **6,256** | **2,907** | **5,838** | **0.933** | **46.47%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 772 doctors, 558 wrote, 1,459 NBRx. 3 of them actually attended a program in the prediction month. Roster only: 5,484 doctors, 2,349 wrote, 4,379 NBRx (42.83%).

Split by recommended invitations and roster status

| Invitations | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT ATTENDED | 10,745 | 1,366 | 1,787 | 0.166 | 12.71% |
| 0 | roster | ATTENDED | 35 | 6 | 7 | 0.200 | 17.14% |
| 0 | roster | NOT ATTENDED | 13,317 | 1,183 | 1,433 | 0.108 | 8.88% |
| 1 | missing | NOT ATTENDED | 772 | 558 | 1,459 | 1.890 | 72.28% |
| 1 | roster | ATTENDED | 34 | 15 | 29 | 0.853 | 44.12% |
| 1 | roster | NOT ATTENDED | 5,450 | 2,334 | 4,350 | 0.798 | 42.83% |

## 2. Distribution of recommended invitations

| Run | Cohort | Unit | 0 / 1 invitations | Total |
|---|---|---|---|---|
| Core iteration 2 | C27 | Doctors (BH_ID) | 15,689 (53.2%) / 13,781 (46.8%) | 29,470 |
| Core iteration 2 | C28 | Doctors (BH_ID) | 16,575 (54.6%) / 13,778 (45.4%) | 30,353 |
| Strikers, scaled by territories | C27 | Doctors (BH_ID) | 25,944 (88.0%) / 3,526 (12.0%) | 29,470 |
| Strikers, scaled by territories | C28 | Doctors (BH_ID) | 26,827 (88.4%) / 3,526 (11.6%) | 30,353 |
| Strikers, scaled by doctors | C27 | Doctors (BH_ID) | 23,214 (78.8%) / 6,256 (21.2%) | 29,470 |
| Strikers, scaled by doctors | C28 | Doctors (BH_ID) | 24,097 (79.4%) / 6,256 (20.6%) | 30,353 |

## 3. Non-writers (new writers) whole universe

Group 2 = the roster plan (8,877 / 9,227) plus missing non-writers who got 1 invitation from the budget left over (503 / 153, always NOT ATTENDED). Predicted NBRx of the roster picks: 1,142.6 (C27) / 1,233.3 (C28).

#### C27

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 29 | 0 | 0 | 0.000 | 0.00% |
| NOT ATTENDED | 255,826 | 1,466 | 1,603 | 0.006 | 0.57% |
| **Total** | **255,855** | **1,466** | **1,603** | **0.006** | **0.57%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 220,348 doctors, 994 wrote, 1,078 NBRx; 79 of them actually attended a program. Roster only: 35,507 doctors, 472 wrote, 525 NBRx (1.33%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 13 | 5 | 10 | 0.769 | 38.46% |
| NOT ATTENDED | 9,367 | 587 | 720 | 0.077 | 6.27% |
| **Total** | **9,380** | **592** | **730** | **0.078** | **6.31%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 503 doctors, 71 wrote, 86 NBRx; 2 of them actually attended a program. Roster only: 8,877 doctors, 521 wrote, 644 NBRx (5.87%).

#### C28

**Group 1: Recommended Invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 55 | 2 | 2 | 0.036 | 3.64% |
| NOT ATTENDED | 254,916 | 1,360 | 1,520 | 0.006 | 0.53% |
| **Total** | **254,971** | **1,362** | **1,522** | **0.006** | **0.53%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 218,065 doctors, 912 wrote, 1,008 NBRx; 124 of them actually attended a program. Roster only: 36,906 doctors, 450 wrote, 514 NBRx (1.22%).

**Group 2: Recommended Invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 28 | 2 | 3 | 0.107 | 7.14% |
| NOT ATTENDED | 9,352 | 528 | 664 | 0.071 | 5.65% |
| **Total** | **9,380** | **530** | **667** | **0.071** | **5.65%** |

Of which missing from the Strikers roster (always NOT ATTENDED): 153 doctors, 27 wrote, 38 NBRx; 2 of them actually attended a program. Roster only: 9,227 doctors, 503 wrote, 629 NBRx (5.45%).

## Details for the team

**Comparison: core iteration 2 vs Strikers scaled by territories vs Strikers scaled by doctors**

| Metric | Cohort | Core iteration 2 | Strikers, territories | **Strikers, doctors** |
|---|---|---|---|---|
| Existing-writer Group 2 doctors | C27 | 13,781 | 3,526 | **6,256** |
| Existing-writer Group 2 doctors who wrote | C27 | 4,299 | 1,905 | **2,791** |
| **Existing-writer Group 2 actual NBRx** | C27 | 7,338 | 3,964 | **5,331** |
| Existing-writer Group 2 conversion rate | C27 | 31.20% | 54.03% | **44.61%** |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.532 | 1.124 | **0.852** |
| New-writer Group 2 doctors | C27 | 14,000 | 5,366 | **9,380** |
| **New-writer Group 2 actual NBRx** | C27 | 982 | 486 | **730** |
| New-writer Group 2 conversion rate | C27 | 5.77% | 7.29% | **6.31%** |
| Existing-writer Group 2 doctors | C28 | 13,778 | 3,526 | **6,256** |
| Existing-writer Group 2 doctors who wrote | C28 | 4,590 | 1,936 | **2,907** |
| **Existing-writer Group 2 actual NBRx** | C28 | 8,080 | 4,360 | **5,838** |
| Existing-writer Group 2 conversion rate | C28 | 33.31% | 54.91% | **46.47%** |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.586 | 1.237 | **0.933** |
| New-writer Group 2 doctors | C28 | 14,000 | 5,366 | **9,380** |
| **New-writer Group 2 actual NBRx** | C28 | 933 | 474 | **667** |
| New-writer Group 2 conversion rate | C28 | 5.38% | 6.97% | **5.65%** |

**What changed**

| Item | Core iteration 2 | Strikers, territories | Strikers, doctors |
|---|---|---|---|
| Existing-writer invitations | exactly 14,200 (5,000 fixed + 9,200 optimizer) | at most 3,526 | at most 6,256 |
| Existing-writer territory limit | 28 | 28 | 50 |
| NOT_IN_ROSTER cap | no limit | 296 | 772 |
| Existing-writer doctor range | 13,000-14,200 | 0-5,443 | 0-9,656 |
| New writers | national optimizer, budget 14,000 | national optimizer, budget 5,366 | national optimizer, budget 9,380 |
| Fixed top, objective, levels, missing-HCP rules, CALLED definition, 0.01 threshold | - | none / unchanged | none / unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the channel.
* ATTENDED counts any speaker program attendance in the prediction month, so it does not isolate Strikers activity.
* The 0.68 doctor ratio is a sizing choice, not a rule from the team; the territory-scaled version is kept for comparison.
* Core and Strikers rosters cover many of the same doctors; if both plans run, one doctor can be in both.
* Very few doctors attended a speaker program in the prediction month (existing-writer Group 2: 11 / 34), so the ATTENDED split means little. The national new-writer plan is capped at 20% of eligible non-writers, so part of the 9,380 goes to missing non-writers.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
