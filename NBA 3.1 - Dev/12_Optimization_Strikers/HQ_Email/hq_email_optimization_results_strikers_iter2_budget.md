# HQ email optimization results - Strikers (CR4/CR5), iteration 2, budget from integration output

Backtest of one prediction month per cohort (C27, C28) with the HQ email plan aligned to the Strikers (overlay) territories. This version sets the budget the same way as the latest F2F Strikers run: take the CR4 + CR5 emails from the integration output (notebook 03) and round up. Source: `solve_summary`, `doctor_range_sensitivity`, `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp` and the plan tables in `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_budget/<cohort>/`. Job 674332575934055, run 415345769494366 (all 16 tasks SUCCESS, about 14 minutes). The earlier Strikers outputs (`strikers_iter2`, `strikers_iter2_doc`) and the core `best_v1_iter2` outputs were not rewritten (Delta history: still version 0, last written on 2026-12-22).

## How the budget was set

The integration output job (661351070256502) was rerun for HQ email on the iteration 2 results (existing writers `best_v1_iter2`, new writers `best_v1`, the new-writer plan iteration 2 uses). Notebook 03 maps each recommendation from the core CR1/CR2 territories to the Strikers CR4/CR5 territories. Emails on CR4 + CR5:

| Writers | C27 CR4 | C27 CR5 | C27 total | C28 CR4 | C28 CR5 | C28 total | Budget |
|---|---|---|---|---|---|---|---|
| Existing writers | 10,214 | 7,015 | 17,229 | 10,012 | 7,149 | 17,161 | **19,000** |
| New writers | 2,298 | 1,260 | 3,558 | 2,305 | 1,254 | 3,559 | **5,000** |

Rounding follows the F2F example (about 13.9K -> 15K, about 3.6K -> 5K): round up to the next thousand and add 1,000. The other settings follow the latest F2F Strikers run: doctor cap and NOT_IN_ROSTER cap back to the core values, and the per-territory limits = budget / 177 territories, rounded up.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers/HQ_Email`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10ch -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL hq_email |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter2/<cohort>/counterfactuals_w_hcp_value` (read only, no refit) |
| OPT_SUFFIX | strikers_iter2_budget |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer emails | at most 19,000 (OPT_CALLS), at most 108 per roster territory (19,000 / 177), at most 1,605 to NOT_IN_ROSTER rows (core value) |
| Existing-writer doctor range | 0 (HCP_MIN) to 23,300 (HCP_CAP, core value) |
| Emails per existing-writer row | 0, 1, 3 or 6; objective captured (sum of predicted NBRx of the chosen rows) |
| New writers | top_pred, at most 29 per territory (5,000 / 177), budget 5,000, 0.01 new-writer threshold |
| Group 1 / Group 2 | Group 1 = 0 recommended emails; Group 2 = 1 or more (one row per doctor, BH_ID) |
| EMAILED / NOT EMAILED | whether the doctor was actually sent an HQ email in the prediction month |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 1,605) but are always counted NOT EMAILED |
| Missing non-writer | gets 1 email only if new-writer budget is left after the roster plan (this run: none left) |
| Doctor with no territory | not in the grid of existing writers |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer emails (max 19,000) | 18,816 | 18,965 |
| Roster / NOT_IN_ROSTER emails (cap 1,605) | 17,211 / 1,605 | 17,360 / 1,605 |
| CR4 / CR5 emails in the plan (integration output) | 10,283 / 6,928 (10,214 / 7,015) | 10,324 / 7,036 (10,012 / 7,149) |
| Roster territories with existing writers / at the 108 limit | 181 / 89 | 181 / 95 |
| Max emails in a roster territory | 108 | 108 |
| Group 2 existing-writer doctors (range 0-23,300) | 17,929 | 18,214 |
| Existing-writer rows 0 / 1 / 3 / 6 emails | 11,541 / 17,562 / 316 / 51 | 12,139 / 17,888 / 293 / 33 |
| Objective = predicted NBRx of chosen rows | 7,009.85 | 7,418.47 |
| Solver status | HiGHS Optimal, gap ~0, 7.9 s | HiGHS Optimal, gap ~0, 10.5 s |
| New-writer emails (budget 5,000) / max per territory (29) | 5,000 / 29 | 5,000 / 29 |
| New-writer CR4 / CR5 emails (integration output) | 2,970 / 2,030 (2,298 / 1,260) | 2,965 / 2,035 (2,305 / 1,254) |
| New-writer territories with emails / NOT_IN_ROSTER emails | 181 / 0 | 181 / 0 |
| Duplicate doctors (EW / NW plan) | 0 / 0 | 0 / 0 |
| Capped alert file (35 doctors per territory): doctors / emails / max per territory | 6,360 / 7,180 / 35 | 6,363 / 7,046 / 35 |

The new-writer plan uses the whole 5,000 on Strikers doctors. The existing-writer plan uses 99% of the 19,000: about half of the territories are at the 108 limit and the NOT_IN_ROSTER cap is full, so the remaining territories do not have enough eligible doctors to take the last 184 / 35 emails (likely cause, consistent with the 19,000-doctor test being infeasible below). The CR4 / CR5 split of the plan is close to the integration output.

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 / 3 / 6 | Predicted NBRx of chosen rows (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 13,000 | 13,000 | 16,470 / 11,422 / 1,324 / 254 | 6,815.48 | ~0 |
| C27 | Fixed 16,000 | 16,000 | 13,470 / 14,973 / 905 / 122 | 6,980.57 | ~0 |
| C27 | Fixed 19,000 | - | - | infeasible | - |
| C27 | Range 0-23,300 (chosen plan) | 17,929 | 11,541 / 17,562 / 316 / 51 | 7,009.85 | ~0 |
| C28 | Fixed 13,000 | 13,000 | 17,353 / 11,413 / 1,347 / 240 | 7,193.68 | ~0 |
| C28 | Fixed 16,000 | 16,000 | 14,353 / 15,032 / 867 / 101 | 7,379.08 | ~0 |
| C28 | Fixed 19,000 | - | - | infeasible | - |
| C28 | Range 0-23,300 (chosen plan) | 18,214 | 12,139 / 17,888 / 293 / 33 | 7,418.47 | ~0 |

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 952 | 37 | 41 | 0.043 | 3.89% |
| NOT EMAILED | 10,589 | 871 | 1,065 | 0.101 | 8.23% |
| **Total** | **11,541** | **908** | **1,106** | **0.096** | **7.87%** |

Of which missing from the Strikers roster (always NOT EMAILED): 9,167 doctors, 828 wrote, 1,018 NBRx; 4,057 of them actually got an HQ email in the prediction month. Roster only: 2,374 doctors, 80 wrote, 88 NBRx (3.37%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 7,889 | 1,667 | 2,710 | 0.344 | 21.13% |
| NOT EMAILED | 10,040 | 2,455 | 4,345 | 0.433 | 24.45% |
| **Total** | **17,929** | **4,122** | **7,055** | **0.393** | **22.99%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,605 doctors, 845 wrote, 1,743 NBRx; 872 of them actually got an HQ email in the prediction month. Roster only: 16,324 doctors, 3,277 wrote, 5,312 NBRx (20.07%).

Split by recommended emails and roster status

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 9,167 | 828 | 1,018 | 0.111 | 9.03% |
| 0 | roster | EMAILED | 952 | 37 | 41 | 0.043 | 3.89% |
| 0 | roster | NOT EMAILED | 1,422 | 43 | 47 | 0.033 | 3.02% |
| 1 | missing | NOT EMAILED | 1,605 | 845 | 1,743 | 1.086 | 52.65% |
| 1 | roster | EMAILED | 7,691 | 1,575 | 2,527 | 0.329 | 20.48% |
| 1 | roster | NOT EMAILED | 8,266 | 1,526 | 2,394 | 0.290 | 18.46% |
| 3 | roster | EMAILED | 173 | 85 | 169 | 0.977 | 49.13% |
| 3 | roster | NOT EMAILED | 143 | 65 | 155 | 1.084 | 45.45% |
| 6 | roster | EMAILED | 25 | 7 | 14 | 0.560 | 28.00% |
| 6 | roster | NOT EMAILED | 26 | 19 | 53 | 2.038 | 73.08% |

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 1,510 | 62 | 68 | 0.045 | 4.11% |
| NOT EMAILED | 10,629 | 951 | 1,158 | 0.109 | 8.95% |
| **Total** | **12,139** | **1,013** | **1,226** | **0.101** | **8.35%** |

Of which missing from the Strikers roster (always NOT EMAILED): 9,492 doctors, 915 wrote, 1,111 NBRx; 5,288 of them actually got an HQ email in the prediction month. Roster only: 2,647 doctors, 98 wrote, 115 NBRx (3.70%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 9,801 | 2,152 | 3,686 | 0.376 | 21.96% |
| NOT EMAILED | 8,413 | 2,297 | 4,153 | 0.494 | 27.30% |
| **Total** | **18,214** | **4,449** | **7,839** | **0.430** | **24.43%** |

Of which missing from the Strikers roster (always NOT EMAILED): 1,605 doctors, 921 wrote, 1,957 NBRx; 1,034 of them actually got an HQ email in the prediction month. Roster only: 16,609 doctors, 3,528 wrote, 5,882 NBRx (21.24%).

Split by recommended emails and roster status

| Emails | Roster | STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | missing | NOT EMAILED | 9,492 | 915 | 1,111 | 0.117 | 9.64% |
| 0 | roster | EMAILED | 1,510 | 62 | 68 | 0.045 | 4.11% |
| 0 | roster | NOT EMAILED | 1,137 | 36 | 47 | 0.041 | 3.17% |
| 1 | missing | NOT EMAILED | 1,605 | 921 | 1,957 | 1.219 | 57.38% |
| 1 | roster | EMAILED | 9,597 | 2,033 | 3,399 | 0.354 | 21.18% |
| 1 | roster | NOT EMAILED | 6,686 | 1,309 | 2,056 | 0.308 | 19.58% |
| 3 | roster | EMAILED | 179 | 107 | 239 | 1.335 | 59.78% |
| 3 | roster | NOT EMAILED | 114 | 63 | 125 | 1.096 | 55.26% |
| 6 | roster | EMAILED | 25 | 12 | 48 | 1.920 | 48.00% |
| 6 | roster | NOT EMAILED | 8 | 4 | 15 | 1.875 | 50.00% |

## 2. Distribution of recommended emails

| Run | Cohort | 0 / 1 / 3 / 6 emails (doctors) | Total |
|---|---|---|---|
| Core iteration 2 | C27 | 6,170 / 22,813 / 452 / 35 | 29,470 |
| Core iteration 2 | C28 | 7,053 / 22,813 / 454 / 33 | 30,353 |
| Strikers, scaled by territories | C27 | 26,908 / 2,562 / 0 / 0 | 29,470 |
| Strikers, scaled by territories | C28 | 27,791 / 2,562 / 0 / 0 | 30,353 |
| Strikers, scaled by doctors | C27 | 15,870 / 13,600 / 0 / 0 | 29,470 |
| Strikers, scaled by doctors | C28 | 16,753 / 13,600 / 0 / 0 | 30,353 |
| **Strikers, budget from integration** | C27 | 11,541 / 17,562 / 316 / 51 | 29,470 |
| **Strikers, budget from integration** | C28 | 12,139 / 17,888 / 293 / 33 | 30,353 |

## 3. Non-writers (new writers) whole universe

Group 2 = the roster plan only (5,000 / 5,000); no budget is left for missing non-writers.

#### C27

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,288 | 160 | 189 | 0.023 | 1.93% |
| NOT EMAILED | 251,944 | 1,504 | 1,661 | 0.007 | 0.60% |
| **Total** | **260,232** | **1,664** | **1,850** | **0.007** | **0.64%** |

Of which missing from the Strikers roster (always NOT EMAILED): 239,382 doctors, 1,212 wrote, 1,321 NBRx; 39,607 of them actually got an HQ email. Roster only: 20,850 doctors, 452 wrote, 529 NBRx (2.17%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,198 | 172 | 209 | 0.095 | 7.83% |
| NOT EMAILED | 2,802 | 222 | 274 | 0.098 | 7.92% |
| **Total** | **5,000** | **394** | **483** | **0.097** | **7.88%** |

#### C28

**Group 1: Recommended Emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,084 | 218 | 255 | 0.025 | 2.16% |
| NOT EMAILED | 249,265 | 1,294 | 1,464 | 0.006 | 0.52% |
| **Total** | **259,349** | **1,512** | **1,719** | **0.007** | **0.58%** |

Of which missing from the Strikers roster (always NOT EMAILED): 237,961 doctors, 1,046 wrote, 1,156 NBRx; 35,435 of them actually got an HQ email. Roster only: 21,388 doctors, 466 wrote, 563 NBRx (2.18%).

**Group 2: Recommended Emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,665 | 198 | 251 | 0.094 | 7.43% |
| NOT EMAILED | 2,335 | 182 | 219 | 0.094 | 7.79% |
| **Total** | **5,000** | **380** | **470** | **0.094** | **7.60%** |

## Details for the team

**Comparison of the Strikers versions** (Group 2 = doctors with at least 1 recommended email)

| Item | Cohort | Core iteration 2 | Strikers, territories | Strikers, doctors | **Strikers, budget from integration** |
|---|---|---|---|---|---|
| Existing-writer Group 2 doctors | C27 | 23,300 | 2,562 | 13,600 | **17,929** |
| Existing-writer Group 2 doctors who wrote | C27 | 4,927 | 1,498 | 3,853 | **4,122** |
| **Existing-writer Group 2 actual NBRx** | C27 | 8,052 | 3,363 | 6,697 | **7,055** |
| Existing-writer Group 2 conversion rate | C27 | 21.15% | 58.47% | 28.33% | **22.99%** |
| Existing-writer Group 2 NBRx per doctor | C27 | 0.346 | 1.313 | 0.492 | **0.393** |
| New-writer Group 2 doctors | C27 | 5,639 | 3,833 | 5,321 | **5,000** |
| **New-writer Group 2 actual NBRx** | C27 | 615 | 423 | 600 | **483** |
| New-writer Group 2 conversion rate | C27 | 8.76% | 8.95% | 9.08% | **7.88%** |
| Existing-writer Group 2 doctors | C28 | 23,300 | 2,562 | 13,600 | **18,214** |
| Existing-writer Group 2 doctors who wrote | C28 | 5,328 | 1,558 | 4,144 | **4,449** |
| **Existing-writer Group 2 actual NBRx** | C28 | 8,917 | 3,787 | 7,463 | **7,839** |
| Existing-writer Group 2 conversion rate | C28 | 22.87% | 60.81% | 30.47% | **24.43%** |
| Existing-writer Group 2 NBRx per doctor | C28 | 0.383 | 1.478 | 0.549 | **0.430** |
| New-writer Group 2 doctors | C28 | 5,611 | 3,833 | 5,489 | **5,000** |
| **New-writer Group 2 actual NBRx** | C28 | 581 | 432 | 600 | **470** |
| New-writer Group 2 conversion rate | C28 | 8.36% | 8.82% | 8.62% | **7.60%** |

A bigger plan reaches more prescribing doctors (more NBRx in total), but the extra doctors are weaker, so conversion and NBRx per doctor go down. The new-writer plan now keeps all 5,000 emails on Strikers doctors; in the doctor-scaled version part of the budget went to missing non-writers.

**What changed**

| Item | Strikers, territories | Strikers, doctors | Strikers, budget from integration |
|---|---|---|---|
| Budget rule | core x 0.383 | core x 0.68 | CR4 + CR5 from integration output, rounded up |
| Existing-writer emails | at most 7,666 | at most 13,600 | at most 19,000 |
| Existing-writer territory limit | 11 | 106 | 108 |
| NOT_IN_ROSTER cap | 615 | 1,291 | 1,605 |
| Existing-writer doctor range | 0-8,931 | 0-15,844 | 0-23,300 |
| New writers | top_pred, 60 per territory, budget 3,833 | top_pred, 20 per territory, budget 6,900 | top_pred, 29 per territory, budget 5,000 |

**Limits and open points**

* On 2026-12-23 the shared config (3.0 `00_config`) switched the overlay roster from `Kerendia Overlay roster 20261120.csv` (179 territories, 177 with HCPs) to `Kerendia Overlay roster 20261211.csv` (184 territories, 181 with HCPs; added 520A, 580A, 582B, 604B, 609B, 651A, 680A, 696A; removed 532B, 552A, 665A). This run and the F2F Strikers run of the same day use the December roster. The limits were set with 177, like the F2F Strikers run; with 181 they would be 105 (existing) and 28 (new).
* The final alert step keeps at most 35 doctors per territory (same rule as F2F and core), so the capped alert file has about 6,360 doctors, not the 17,929 / 18,214 in the plan.
* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of the email.
* EMAILED counts any HQ email in the prediction month, so it does not isolate Strikers activity.
* Predictions reuse the core iteration 2 counterfactuals; no model was refit for Strikers.
