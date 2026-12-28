# HQ email optimization results - Strikers (CR4/CR5), iteration 2 rules

Backtest of one prediction month per cohort (C27, C28) with the HQ email plan aligned to the 179 Strikers (overlay) territories instead of the core CR1/CR2 territories. Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2/<cohort>/`. Job 674332575934055, run 384363817186 (all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl). Smoke run 582212285612536 (serverless, 500 HCPs per cohort, suffix `strikers_iter2_smoke`) also succeeded. The core iteration 2 outputs (`lgb_tweedie_round_B_best_v1_iter2`) and md are unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/HQ_Email`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL hq_email |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2 |
| Territories | same Strikers alignment as F2F Strikers iteration 10: CR4/CR5 overlay roster, 179 territories (177 with HCPs), territories ending in CZ dropped |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer emails | at most 7,666 (OPT_CALLS as a maximum), at most 11 per roster territory, at most 615 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 8,931 (HCP_CAP) |
| Emails per existing-writer row | 0, 1, 3 or 6; objective captured (sum of predicted NBRx of the chosen rows at their level) |
| New writers | top_pred, at most 60 per territory, budget 3,833, 0.01 new-writer threshold |
| Scaling | 179 / 467 = 0.383 of the core iteration 2 budgets (20,000 -> 7,666, 23,300 doctors -> 8,931, 10,000 new-writer -> 3,833); NOT_IN_ROSTER cap 615 (scaled from the core plan); territory limits flipped (existing 11, new 60) |
| Group 1 / Group 2 | Group 1 = 0 recommended emails; Group 2 = 1 or more (one row per doctor, BH_ID) |
| EMAILED / NOT EMAILED | whether the doctor was actually sent an HQ email in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from F2F Strikers)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 615) but are always counted NOT EMAILED |
| Missing non-writer | gets 1 email only if new-writer budget is left; the roster plan uses the whole budget, so missing non-writers get 0 |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer emails (max 7,666) | 2,562 | 2,562 |
| Roster / NOT_IN_ROSTER emails (cap 615) | 1,947 / 615 | 1,947 / 615 |
| Roster territories with existing writers / at the 11 limit | 177 / 177 | 177 / 177 |
| Max emails in a roster territory | 11 | 11 |
| Group 2 existing-writer doctors (range 0-8,931) | 2,562 | 2,562 |
| Existing-writer rows 0 / 1 / 3 / 6 emails | 26,908 / 2,562 / 0 / 0 | 27,791 / 2,562 / 0 / 0 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of chosen rows | 3,524.28 | 3,679.53 |
| LP bound / gap | 3,524.28 / ~0 | 3,679.53 / ~0 |
| Solver status | HiGHS Optimal, 8.1 s | HiGHS Optimal, 8.6 s |
| New-writer emails (budget 3,833) / max per territory (60) | 3,833 / 60 | 3,833 / 60 |
| New-writer territories with emails | 177 | 177 |
| Territories outside the overlay roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Existing-writer grid / non-writer grid (doctors) | 29,470 / 265,233 | 30,353 / 264,350 |
| Missing doctors in an EMAILED row | 0 | 0 |

177 roster territories x 11 = 1,947 roster emails is the most the existing-writer plan can place on the roster. With the 615 NOT_IN_ROSTER cap the plan stops at 2,562 emails, well under the 7,666 maximum. The territory limit and the NOT_IN_ROSTER cap bind, not the budget. Because the limit counts emails, the solver gives each chosen doctor 1 email (no 3 or 6 email rows): a second or third email to the same doctor adds less predicted NBRx than 1 email to the next doctor.

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 / 3 / 6 | Predicted NBRx of chosen HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 2,000 | 2,000 | 27,470 / 1,912 / 64 / 24 | 3,300.05 | ~0 |
| C27 | Fixed 3,000 | - | - | infeasible | - |
| C27 | Fixed 4,000 | - | - | infeasible | - |
| C27 | Range 0-8,931 (chosen plan) | 2,562 | 26,908 / 2,562 / 0 / 0 | 3,524.28 | ~0 |
| C28 | Fixed 2,000 | 2,000 | 28,353 / 1,916 / 69 / 15 | 3,443.13 | ~0 |
| C28 | Fixed 3,000 | - | - | infeasible | - |
| C28 | Fixed 4,000 | - | - | infeasible | - |
| C28 | Range 0-8,931 (chosen plan) | 2,562 | 27,791 / 2,562 / 0 / 0 | 3,679.53 | ~0 |

With a free doctor count the solver gives 1 email to each of 2,562 doctors. Fixing 2,000 doctors moves some emails to 3 and 6 email rows and costs predicted NBRx. 3,000 and 4,000 doctors are infeasible: the territory limit and NOT_IN_ROSTER cap allow at most 2,562 emails, so at most 2,562 doctors.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 7,667 | 1,143 | 1,583 | 0.206 | 14.91% |
| NOT EMAILED | 19,241 | 2,389 | 3,215 | 0.167 | 12.42% |
| **Total** | **26,908** | **3,532** | **4,798** | **0.178** | **13.13%** |

Of which missing from the Strikers roster (always NOT EMAILED): 10,586 doctors, 1,313 wrote, 1,785 NBRx. 4,753 of them actually got the email in the prediction month. Roster only: 16,322 doctors, 2,219 wrote, 3,013 NBRx (13.60%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 990 | 509 | 1,083 | 1.094 | 51.41% |
| NOT EMAILED | 1,572 | 989 | 2,280 | 1.450 | 62.91% |
| **Total** | **2,562** | **1,498** | **3,363** | **1.313** | **58.47%** |

Of which missing from the Strikers roster (always NOT EMAILED): 615 doctors, 451 wrote, 1,151 NBRx. 360 of them actually got the email in the prediction month. Roster only: 1,947 doctors, 1,047 wrote, 2,212 NBRx (53.78%).

Split by recommended emails and roster status (no fixed top)

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 10,586 | 1,313 | 1,785 | 0.169 | 12.40% |
| 0 | roster | EMAILED | 7,667 | 1,143 | 1,583 | 0.206 | 14.91% |
| 0 | roster | NOT EMAILED | 8,655 | 1,076 | 1,430 | 0.165 | 12.43% |
| 1 | missing | NOT EMAILED | 615 | 451 | 1,151 | 1.872 | 73.33% |
| 1 | roster | EMAILED | 990 | 509 | 1,083 | 1.094 | 51.41% |
| 1 | roster | NOT EMAILED | 957 | 538 | 1,129 | 1.180 | 56.22% |

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 9,917 | 1,493 | 2,026 | 0.204 | 15.05% |
| NOT EMAILED | 17,874 | 2,411 | 3,252 | 0.182 | 13.49% |
| **Total** | **27,791** | **3,904** | **5,278** | **0.190** | **14.05%** |

Of which missing from the Strikers roster (always NOT EMAILED): 10,902 doctors, 1,451 wrote, 1,937 NBRx. 6,142 of them actually got the email in the prediction month. Roster only: 16,889 doctors, 2,453 wrote, 3,341 NBRx (14.52%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 1,166 | 667 | 1,615 | 1.385 | 57.20% |
| NOT EMAILED | 1,396 | 891 | 2,172 | 1.556 | 63.83% |
| **Total** | **2,562** | **1,558** | **3,787** | **1.478** | **60.81%** |

Of which missing from the Strikers roster (always NOT EMAILED): 615 doctors, 473 wrote, 1,309 NBRx. 408 of them actually got the email in the prediction month. Roster only: 1,947 doctors, 1,085 wrote, 2,478 NBRx (55.73%).

Split by recommended emails and roster status (no fixed top)

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 10,902 | 1,451 | 1,937 | 0.178 | 13.31% |
| 0 | roster | EMAILED | 9,917 | 1,493 | 2,026 | 0.204 | 15.05% |
| 0 | roster | NOT EMAILED | 6,972 | 960 | 1,315 | 0.189 | 13.77% |
| 1 | missing | NOT EMAILED | 615 | 473 | 1,309 | 2.128 | 76.91% |
| 1 | roster | EMAILED | 1,166 | 667 | 1,615 | 1.385 | 57.20% |
| 1 | roster | NOT EMAILED | 781 | 418 | 863 | 1.105 | 53.52% |

## 2. Distribution of recommended emails

| Run | Cohort | Unit | 0 / 1 / 3 / 6 emails | Total |
|---|---|---|---|---|
| Core iteration 2 | C27 | Doctors (BH_ID) | 6,170 (20.9%) / 22,813 (77.4%) / 452 (1.5%) / 35 (0.1%) | 29,470 |
| Core iteration 2 | C28 | Doctors (BH_ID) | 7,053 (23.2%) / 22,813 (75.2%) / 454 (1.5%) / 33 (0.1%) | 30,353 |
| Strikers | C27 | Doctors (BH_ID) | 26,908 (91.3%) / 2,562 (8.7%) / 0 (0.0%) / 0 (0.0%) | 29,470 |
| Strikers | C28 | Doctors (BH_ID) | 27,791 (91.6%) / 2,562 (8.4%) / 0 (0.0%) / 0 (0.0%) | 30,353 |

## 3. Non-writers (new writers) whole universe

The new-writer plan uses the whole 3,833 budget and picks only roster doctors, so no missing non-writer gets an email; Group 2 is roster only. Predicted NBRx of the picks: 416.7 (C27) / 426.3 (C28).

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,602 | 180 | 211 | 0.025 | 2.09% |
| NOT EMAILED | 252,798 | 1,535 | 1,699 | 0.007 | 0.61% |
| **Total** | **261,400** | **1,715** | **1,910** | **0.007** | **0.66%** |

Of which missing from the Strikers roster (always NOT EMAILED): 239,938 doctors, 1,221 wrote, 1,331 NBRx; 39,819 of them actually got the email. Roster only: 21,462 doctors, 494 wrote, 579 NBRx (2.30%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 1,673 | 146 | 178 | 0.106 | 8.73% |
| NOT EMAILED | 2,160 | 197 | 245 | 0.113 | 9.12% |
| **Total** | **3,833** | **343** | **423** | **0.110** | **8.95%** |

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,464 | 234 | 265 | 0.025 | 2.24% |
| NOT EMAILED | 250,053 | 1,320 | 1,492 | 0.006 | 0.53% |
| **Total** | **260,517** | **1,554** | **1,757** | **0.007** | **0.60%** |

Of which missing from the Strikers roster (always NOT EMAILED): 238,512 doctors, 1,065 wrote, 1,178 NBRx; 35,695 of them actually got the email. Roster only: 22,005 doctors, 489 wrote, 579 NBRx (2.22%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,026 | 170 | 226 | 0.112 | 8.39% |
| NOT EMAILED | 1,807 | 168 | 206 | 0.114 | 9.30% |
| **Total** | **3,833** | **338** | **432** | **0.113** | **8.82%** |

## Details for the team

**Comparison vs core iteration 2 (CR1/CR2, 467 territories)**

| Metric | Cohort | Core iteration 2 | **Strikers** | Strikers vs core |
|---|---|---|---|---|
| Existing-writer Group 2 doctors, all | C27 | 23,300 | **2,562** | -20,738 (-89.0%) |
| Existing-writer Group 2 doctors who wrote, all | C27 | 4,927 | **1,498** | -3,429 (-69.6%) |
| **Existing-writer Group 2 actual NBRx, all** | C27 | 8,052 | **3,363** | -4,689 (-58.2%) |
| Existing-writer Group 2 conversion rate, all | C27 | 21.15% | **58.47%** | +37.32 pts |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.346 | **1.313** | +0.967 |
| New-writer Group 2 doctors | C27 | 5,639 | **3,833** | -1,806 (-32.0%) |
| New-writer Group 2 doctors who wrote | C27 | 494 | **343** | -151 (-30.6%) |
| **New-writer Group 2 actual NBRx** | C27 | 615 | **423** | -192 (-31.2%) |
| New-writer Group 2 conversion rate | C27 | 8.76% | **8.95%** | +0.19 pts |
| Existing-writer Group 2 doctors, all | C28 | 23,300 | **2,562** | -20,738 (-89.0%) |
| Existing-writer Group 2 doctors who wrote, all | C28 | 5,328 | **1,558** | -3,770 (-70.8%) |
| **Existing-writer Group 2 actual NBRx, all** | C28 | 8,917 | **3,787** | -5,130 (-57.5%) |
| Existing-writer Group 2 conversion rate, all | C28 | 22.87% | **60.81%** | +37.94 pts |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.383 | **1.478** | +1.095 |
| New-writer Group 2 doctors | C28 | 5,611 | **3,833** | -1,778 (-31.7%) |
| New-writer Group 2 doctors who wrote | C28 | 469 | **338** | -131 (-27.9%) |
| **New-writer Group 2 actual NBRx** | C28 | 581 | **432** | -149 (-25.6%) |
| New-writer Group 2 conversion rate | C28 | 8.36% | **8.82%** | +0.46 pts |

**What changed vs core iteration 2**

| Item | Core iteration 2 | Strikers |
|---|---|---|
| Territories | CR1/CR2 core roster, 467 territories | CR4/CR5 overlay roster, 179 territories (177 with HCPs), CZ territories dropped |
| Fixed top existing writers | 5,000 rows at 1 email | none |
| Existing-writer emails | exactly 25,000 (5,000 fixed + 20,000 optimizer) | at most 7,666; the plan uses 2,562 |
| Existing-writer territory limit | 60 | 11 |
| NOT_IN_ROSTER existing-writer emails | no limit | at most 615 (615 used) |
| Existing-writer doctor range | 22,000-23,300 | 0-8,931 (2,562 used) |
| New writers | top_pred, 11 per territory, budget 10,000 | top_pred, 60 per territory, budget 3,833 |
| New-writer plan in the 03_03 full-universe grid | plan of `best_v1` | plan of this run (`NW_PLAN_SUFFIX` empty); 03_03 runs after 04_02 |
| Everything else (captured objective, levels, missing-HCP rules, CALLED definition, 0.01 threshold) | - | unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the channel.
* EMAILED counts any HQ email in the prediction month, so it does not isolate Strikers activity.
* Most existing writers (about 10,600-11,200 in Group 1) and non-writers (about 218,000-240,000) are not on a Strikers territory; they are always counted as not reached, which lowers the all-doctor numbers.
* The 7,666 existing-writer budget cannot be used: 11 emails x 177 territories + 615 NOT_IN_ROSTER = 2,562. Raising the territory limit or the NOT_IN_ROSTER cap is the only way to place more emails.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
