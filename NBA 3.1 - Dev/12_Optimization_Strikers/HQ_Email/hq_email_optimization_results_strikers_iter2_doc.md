# HQ email optimization results - Strikers (CR4/CR5), budgets scaled by doctor coverage

Backtest of one prediction month per cohort (C27, C28) with the HQ email plan aligned to the 179 Strikers (overlay) territories. This version sizes the budgets by how many doctors the Strikers roster covers (about 68% of the core roster doctors) instead of by territory count (179 / 467 = 38%). Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_doc/<cohort>/`. Job 674332575934055, run 825267034686960 (all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl), same notebooks as the territory-scaled run with new job parameters only. The territory-scaled results (`strikers_iter2`) and md, and the core iteration 2 outputs, are unchanged.

## Why scale by doctors

F2F calls are rep time, so the F2F Strikers budget was scaled by the number of territories (reps). HQ emails are not sent by reps, so the budget is sized by doctors instead: the Strikers roster has 18,269 (C27) / 18,836 (C28) existing writers vs 26,953 / 27,695 on the core roster, a ratio of 0.68. Non-writers: 25,295 / 25,838 vs 36,659 / 37,514 (0.69). This keeps emails per doctor about the same as core.

The per-territory limits were changed together with the budget. With the territory-scaled limit of 11 per territory for existing writers (plus the new NOT_IN_ROSTER cap of 1,291), the plan could use at most 11 x 177 + 1,291 = 3,238 of the 13,600 emails, so the larger budget would have no effect. The limits are therefore sized with the same doctor logic: a Strikers territory holds about 1.77x more doctors than a core territory (0.68 / 0.383), so each core limit is multiplied by 1.77 (existing writers 60 -> 106, new writers 11 -> 20).

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/HQ_Email`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL hq_email |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2_doc |
| Territories | CR4/CR5 overlay roster, 179 territories (177 with HCPs), territories ending in CZ dropped (same as F2F Strikers) |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer emails | at most 13,600, at most 106 per roster territory, at most 1,291 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 15,844 (HCP_CAP) |
| Emails per existing-writer row | 0, 1, 3 or 6; objective captured (sum of predicted NBRx of the chosen rows) |
| New writers | top_pred, at most 20 per territory, budget 6,900, 0.01 new-writer threshold |
| Scaling rule | budgets x 0.68 (EW) / 0.69 (NW): 20,000 -> 13,600, 23,300 doctors -> 15,844, 10,000 new-writer -> 6,900; NOT_IN_ROSTER cap = core NOT_IN_ROSTER Group 2 doctors (about 1,900) x 0.68 = 1,291; per-territory limits = core limit x 0.68 / 0.383 (Strikers territories hold about 1.77x more doctors): existing 60 -> 106, new 11 -> 20 |
| Group 1 / Group 2 | Group 1 = 0 recommended emails; Group 2 = 1 or more (one row per doctor, BH_ID) |
| EMAILED / NOT EMAILED | whether the doctor actually was sent an HQ email in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 1,291) but are always counted NOT EMAILED |
| Missing non-writer | gets 1 email only if new-writer budget is left after the roster plan (this run: yes, see section 3) |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer emails (max 13,600) | 13,600 | 13,600 |
| Roster / NOT_IN_ROSTER emails (cap 1,291) | 12,309 / 1,291 | 12,309 / 1,291 |
| Roster territories with existing writers / at the 106 limit | 177 / 26 | 177 / 25 |
| Max emails in a roster territory | 106 | 106 |
| Group 2 existing-writer doctors (range 0-15,844) | 13,600 | 13,600 |
| Existing-writer rows 0 / 1 / 3 / 6 emails | 15,870 / 13,600 / 0 / 0 | 16,753 / 13,600 / 0 / 0 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of chosen rows | 6,659.43 | 7,037.29 |
| LP bound / gap | 6,659.43 / ~0 | 7,037.29 / ~0 |
| Solver status | HiGHS Optimal, 8.3 s | HiGHS Optimal, 9.5 s |
| New-writer roster plan emails (budget 6,900) / max per territory (20) | 3,540 / 20 | 3,540 / 20 |
| New-writer territories with emails | 177 | 177 |
| Territories outside the overlay roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Missing doctors in an EMAILED row | 0 | 0 |

The existing-writer plan uses the whole 13,600 budget, every chosen doctor gets 1 email, and the 106 per territory limit is reached on only 26 (C27) / 25 (C28) territories, so the budget binds. The new-writer roster plan stops at 3,540 = 20 x 177 territories: the 20 per territory limit binds, as the 11 per territory limit does in core (5,639 of 10,000). The rest of the 6,900 goes to missing non-writers (section 3).

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 / 3 / 6 | Predicted NBRx of chosen HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 9,000 | 9,000 | 20,470 / 7,397 / 1,419 / 184 | 6,150.85 | ~0 |
| C27 | Fixed 12,000 | 12,000 | 17,470 / 11,352 / 581 / 67 | 6,538.61 | ~0 |
| C27 | Fixed 15,000 | - | - | infeasible | - |
| C27 | Range 0-15,844 (chosen plan) | 13,600 | 15,870 / 13,600 / 0 / 0 | 6,659.43 | ~0 |
| C28 | Fixed 9,000 | 9,000 | 21,353 / 7,490 / 1,322 / 188 | 6,482.66 | ~0 |
| C28 | Fixed 12,000 | 12,000 | 18,353 / 11,392 / 541 / 67 | 6,903.61 | ~0 |
| C28 | Fixed 15,000 | - | - | infeasible | - |
| C28 | Range 0-15,844 (chosen plan) | 13,600 | 16,753 / 13,600 / 0 / 0 | 7,037.29 | ~0 |

Fixing fewer doctors moves emails to 3 and 6 email rows and costs predicted NBRx. 15,000 doctors is infeasible because the budget is 13,600 emails.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,396 | 63 | 68 | 0.028 | 2.63% |
| NOT EMAILED | 13,474 | 1,114 | 1,396 | 0.104 | 8.27% |
| **Total** | **15,870** | **1,177** | **1,464** | **0.092** | **7.42%** |

Of which missing from the Strikers roster (always NOT EMAILED): 9,910 doctors, 1,010 wrote, 1,284 NBRx. 4,397 of them actually got an HQ email in the prediction month. Roster only: 5,960 doctors, 167 wrote, 180 NBRx (2.80%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 6,261 | 1,589 | 2,598 | 0.415 | 25.38% |
| NOT EMAILED | 7,339 | 2,264 | 4,099 | 0.559 | 30.85% |
| **Total** | **13,600** | **3,853** | **6,697** | **0.492** | **28.33%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,291 doctors, 754 wrote, 1,652 NBRx. 716 of them actually got an HQ email in the prediction month. Roster only: 12,309 doctors, 3,099 wrote, 5,045 NBRx (25.18%).

Split by recommended emails and roster status

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 9,910 | 1,010 | 1,284 | 0.130 | 10.19% |
| 0 | roster | EMAILED | 2,396 | 63 | 68 | 0.028 | 2.63% |
| 0 | roster | NOT EMAILED | 3,564 | 104 | 112 | 0.031 | 2.92% |
| 1 | missing | NOT EMAILED | 1,291 | 754 | 1,652 | 1.280 | 58.40% |
| 1 | roster | EMAILED | 6,261 | 1,589 | 2,598 | 0.415 | 25.38% |
| 1 | roster | NOT EMAILED | 6,048 | 1,510 | 2,447 | 0.405 | 24.97% |

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 3,710 | 140 | 153 | 0.041 | 3.77% |
| NOT EMAILED | 13,043 | 1,178 | 1,449 | 0.111 | 9.03% |
| **Total** | **16,753** | **1,318** | **1,602** | **0.096** | **7.87%** |

Of which missing from the Strikers roster (always NOT EMAILED): 10,226 doctors, 1,098 wrote, 1,354 NBRx. 5,720 of them actually got an HQ email in the prediction month. Roster only: 6,527 doctors, 220 wrote, 248 NBRx (3.37%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 7,373 | 2,020 | 3,488 | 0.473 | 27.40% |
| NOT EMAILED | 6,227 | 2,124 | 3,975 | 0.638 | 34.11% |
| **Total** | **13,600** | **4,144** | **7,463** | **0.549** | **30.47%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,291 doctors, 826 wrote, 1,892 NBRx. 830 of them actually got an HQ email in the prediction month. Roster only: 12,309 doctors, 3,318 wrote, 5,571 NBRx (26.96%).

Split by recommended emails and roster status

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 10,226 | 1,098 | 1,354 | 0.132 | 10.74% |
| 0 | roster | EMAILED | 3,710 | 140 | 153 | 0.041 | 3.77% |
| 0 | roster | NOT EMAILED | 2,817 | 80 | 95 | 0.034 | 2.84% |
| 1 | missing | NOT EMAILED | 1,291 | 826 | 1,892 | 1.466 | 63.98% |
| 1 | roster | EMAILED | 7,373 | 2,020 | 3,488 | 0.473 | 27.40% |
| 1 | roster | NOT EMAILED | 4,936 | 1,298 | 2,083 | 0.422 | 26.30% |

## 2. Distribution of recommended emails

| Run | Cohort | Unit | 0 / 1 / 3 / 6 emails | Total |
|---|---|---|---|---|
| Core iteration 2 | C27 | Doctors (BH_ID) | 6,170 (20.9%) / 22,813 (77.4%) / 452 (1.5%) / 35 (0.1%) | 29,470 |
| Core iteration 2 | C28 | Doctors (BH_ID) | 7,053 (23.2%) / 22,813 (75.2%) / 454 (1.5%) / 33 (0.1%) | 30,353 |
| Strikers, scaled by territories | C27 | Doctors (BH_ID) | 26,908 (91.3%) / 2,562 (8.7%) / 0 (0.0%) / 0 (0.0%) | 29,470 |
| Strikers, scaled by territories | C28 | Doctors (BH_ID) | 27,791 (91.6%) / 2,562 (8.4%) / 0 (0.0%) / 0 (0.0%) | 30,353 |
| Strikers, scaled by doctors | C27 | Doctors (BH_ID) | 15,870 (53.9%) / 13,600 (46.1%) / 0 (0.0%) / 0 (0.0%) | 29,470 |
| Strikers, scaled by doctors | C28 | Doctors (BH_ID) | 16,753 (55.2%) / 13,600 (44.8%) / 0 (0.0%) / 0 (0.0%) | 30,353 |

## 3. Non-writers (new writers) whole universe

Group 2 = the roster plan (3,540 / 3,540) plus missing non-writers who got 1 email from the budget left over (1,781 / 1,949, always NOT EMAILED). Predicted NBRx of the roster picks: 382.4 (C27) / 391.6 (C28).

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,742 | 202 | 236 | 0.027 | 2.31% |
| NOT EMAILED | 251,170 | 1,373 | 1,497 | 0.006 | 0.55% |
| **Total** | **259,912** | **1,575** | **1,733** | **0.007** | **0.61%** |

Of which missing from the Strikers roster (always NOT EMAILED): 238,157 doctors, 1,041 wrote, 1,107 NBRx; 39,047 of them actually got an HQ email. Roster only: 21,755 doctors, 534 wrote, 626 NBRx (2.45%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 1,533 | 124 | 153 | 0.100 | 8.09% |
| NOT EMAILED | 3,788 | 359 | 447 | 0.118 | 9.48% |
| **Total** | **5,321** | **483** | **600** | **0.113** | **9.08%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,781 doctors, 180 wrote, 224 NBRx; 772 of them actually got an HQ email. Roster only: 3,540 doctors, 303 wrote, 376 NBRx (8.56%).

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,608 | 250 | 291 | 0.027 | 2.36% |
| NOT EMAILED | 248,253 | 1,169 | 1,298 | 0.005 | 0.47% |
| **Total** | **258,861** | **1,419** | **1,589** | **0.006** | **0.55%** |

Of which missing from the Strikers roster (always NOT EMAILED): 236,563 doctors, 891 wrote, 957 NBRx; 34,636 of them actually got an HQ email. Roster only: 22,298 doctors, 528 wrote, 632 NBRx (2.37%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 1,882 | 154 | 200 | 0.106 | 8.18% |
| NOT EMAILED | 3,607 | 319 | 400 | 0.111 | 8.84% |
| **Total** | **5,489** | **473** | **600** | **0.109** | **8.62%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,949 doctors, 174 wrote, 221 NBRx; 1,059 of them actually got an HQ email. Roster only: 3,540 doctors, 299 wrote, 379 NBRx (8.45%).

## Details for the team

**Comparison: core iteration 2 vs Strikers scaled by territories vs Strikers scaled by doctors**

| Metric | Cohort | Core iteration 2 | Strikers, territories | **Strikers, doctors** |
|---|---|---|---|---|
| Existing-writer Group 2 doctors | C27 | 23,300 | 2,562 | **13,600** |
| Existing-writer Group 2 doctors who wrote | C27 | 4,927 | 1,498 | **3,853** |
| **Existing-writer Group 2 actual NBRx** | C27 | 8,052 | 3,363 | **6,697** |
| Existing-writer Group 2 conversion rate | C27 | 21.15% | 58.47% | **28.33%** |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.346 | 1.313 | **0.492** |
| New-writer Group 2 doctors | C27 | 5,639 | 3,833 | **5,321** |
| **New-writer Group 2 actual NBRx** | C27 | 615 | 423 | **600** |
| New-writer Group 2 conversion rate | C27 | 8.76% | 8.95% | **9.08%** |
| Existing-writer Group 2 doctors | C28 | 23,300 | 2,562 | **13,600** |
| Existing-writer Group 2 doctors who wrote | C28 | 5,328 | 1,558 | **4,144** |
| **Existing-writer Group 2 actual NBRx** | C28 | 8,917 | 3,787 | **7,463** |
| Existing-writer Group 2 conversion rate | C28 | 22.87% | 60.81% | **30.47%** |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.383 | 1.478 | **0.549** |
| New-writer Group 2 doctors | C28 | 5,611 | 3,833 | **5,489** |
| **New-writer Group 2 actual NBRx** | C28 | 581 | 432 | **600** |
| New-writer Group 2 conversion rate | C28 | 8.36% | 8.82% | **8.62%** |

**What changed**

| Item | Core iteration 2 | Strikers, territories | Strikers, doctors |
|---|---|---|---|
| Existing-writer emails | exactly 25,000 (5,000 fixed + 20,000 optimizer) | at most 7,666 | at most 13,600 |
| Existing-writer territory limit | 60 | 11 | 106 |
| NOT_IN_ROSTER cap | no limit | 615 | 1,291 |
| Existing-writer doctor range | 22,000-23,300 | 0-8,931 | 0-15,844 |
| New writers | top_pred, 11 per territory, budget 10,000 | top_pred, 60 per territory, budget 3,833 | top_pred, 20 per territory, budget 6,900 |
| Fixed top, objective, levels, missing-HCP rules, CALLED definition, 0.01 threshold | - | none / unchanged | none / unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the channel.
* EMAILED counts any HQ email in the prediction month, so it does not isolate Strikers activity.
* The 0.68 doctor ratio is a sizing choice, not a rule from the team; the territory-scaled version is kept for comparison.
* Core and Strikers rosters cover many of the same doctors; if both plans run, one doctor can be in both.
* The new-writer roster plan is limited by 20 per territory (3,540 of 6,900); raising it would put more of the budget on roster doctors instead of missing ones.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
