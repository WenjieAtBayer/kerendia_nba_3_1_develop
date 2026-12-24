# F2F optimization results - Strikers (CR4/CR5), iteration 10 rules

Backtest of one prediction month per cohort (C27, C28) with the plan aligned to the 179 Strikers (overlay) territories instead of the core CR1/CR2 territories. Source: `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `solve_summary`, `doctor_range_sensitivity` and the two plan tables in `.../f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter10/<cohort>/`. Job 1029805096960020, run 1024499300585462 (all 16 tasks SUCCESS, job cluster big_cpu_r6id_32xl). Smoke run 808080564287913 (serverless, 500 HCPs per cohort, suffix `strikers_iter10_smoke`) also succeeded.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks (`12_Optimization_Strikers`) | 00_copy_counterfactuals -> 03_01_..._iter9 -> 03_02_..._iter10 -> 03_03_..._iter9; 00_copy_counterfactuals -> 04_01 -> 04_02_..._without_top5k -> 04_03 -> 04_04 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod |
| Counterfactuals | copied unchanged from `lgb_tweedie_round_B_best_v1_iter10/<cohort>/counterfactuals_w_hcp_value` (read only) |
| OPT_SUFFIX | strikers_iter10 |
| Territories | `CP_KER_HCP` FF in CR4/CR5, `zip_terr_mapping_striker_path`, territories ending in CZ dropped, A = CR4 (PCP/ENDO), B = CR5 (CARD/NEPH/HOS/OTHER); roster `kerendia_overlay_pharma_roster_path`, 179 territories (106 A / 73 B) |
| Fixed top existing writers | none (TOP_FIXED_EXISTING_WRITERS = 0) |
| Existing-writer calls | at most 5,750 (OPT_CALLS as a maximum), at most 11 per roster territory, at most 465 to NOT_IN_ROSTER rows |
| Existing-writer doctor range | 0 (HCP_MIN) to 6,705 (HCP_CAP) |
| Calls per existing-writer row | 0, 1 or 2; objective captured (sum of predicted NBRx of the called rows at their call level) |
| New writers | top_pred, at most 45 per territory, budget 5,750, 0.01 new-writer threshold |
| Scaling | 179 / 467 = 0.383 of the iteration 10 budgets (15,000 -> 5,750, 1,213 NOT_IN_ROSTER -> 465, 17,500 doctors -> 6,705); territory limits flipped (existing 11, new 45) |
| Group 1 / Group 2 | Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls (one row per doctor, BH_ID) |
| CALLED / NOT CALLED | whether the doctor got any Kerendia F2F call in the prediction month (any rep team) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Missing-HCP rules (unchanged from iteration 10)

| Case | Rule |
|---|---|
| Doctor not on a Strikers territory (NOT_IN_ROSTER) | existing writers can get a recommendation (capped at 465 calls) but are always counted NOT CALLED |
| Missing non-writer | gets 1 call only if new-writer budget is left; the roster plan uses all 5,750, so missing non-writers get 0 calls |
| Doctor with no territory | not in the grid of existing writers (as in iteration 10) |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Existing-writer calls (max 5,750) | 2,412 | 2,412 |
| Roster calls / NOT_IN_ROSTER calls (cap 465) | 1,947 / 465 | 1,947 / 465 |
| Roster territories with existing writers / at the 11 limit | 177 / 177 | 177 / 177 |
| Max calls in a roster territory | 11 | 11 |
| Group 2 existing-writer doctors (range 0-6,705) | 2,412 | 2,412 |
| Existing-writer rows 0 / 1 / 2 calls | 27,058 / 2,412 / 0 | 27,941 / 2,412 / 0 |
| High (fixed top) rows | 0 | 0 |
| Objective = predicted NBRx of called rows | 3,356.10 | 3,505.19 |
| LP bound / gap | 3,356.10 / ~0 | 3,505.19 / ~0 |
| Solver status | HiGHS Optimal, 3.6 s | HiGHS Optimal, 3.8 s |
| New-writer calls (budget 5,750) / max per territory (45) | 5,750 / 45 | 5,750 / 45 |
| New-writer territories with calls | 177 | 177 |
| Territories outside the overlay roster (EW and NW plans) | 0 | 0 |
| Duplicate PROVIDER_ID x TERR_ID rows (EW / NW) | 0 / 0 | 0 / 0 |
| Existing-writer grid / non-writer grid (doctors) | 29,470 / 265,233 | 30,353 / 264,350 |
| Missing doctors in a CALLED row | 0 | 0 |

2 of the 179 roster territories have no aligned HCPs, so 177 territories x 11 = 1,947 roster calls is the most the existing-writer plan can place on the roster. With the 465 NOT_IN_ROSTER cap the plan stops at 2,412 calls, well under the 5,750 maximum. The territory limit and the NOT_IN_ROSTER cap bind, not the budget.

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Rows 0 / 1 / 2 | Predicted NBRx of called HCPs (objective) | Gap vs LP bound |
|---|---|---|---|---|---|
| C27 | Fixed 1,000 | 1,000 | 28,470 / 784 / 216 | 2,382.77 | ~0 |
| C27 | Fixed 1,500 | 1,500 | 27,970 / 1,273 / 227 | 2,893.15 | ~0 |
| C27 | Fixed 2,000 | 2,000 | 27,470 / 1,824 / 176 | 3,211.47 | 4.1e-07 |
| C27 | Range 0-6,705 (chosen plan) | 2,412 | 27,058 / 2,412 / 0 | 3,356.10 | ~0 |
| C28 | Fixed 1,000 | 1,000 | 29,353 / 793 / 207 | 2,482.78 | ~0 |
| C28 | Fixed 1,500 | 1,500 | 28,853 / 1,273 / 227 | 3,017.27 | ~0 |
| C28 | Fixed 2,000 | 2,000 | 28,353 / 1,828 / 172 | 3,351.93 | ~0 |
| C28 | Range 0-6,705 (chosen plan) | 2,412 | 27,941 / 2,412 / 0 | 3,505.19 | ~0 |

With a free doctor count the solver spreads every call to a different doctor (no 2-call rows). Fixing fewer doctors moves calls to 2-call rows and costs predicted NBRx.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,972 | 1,133 | 1,640 | 0.330 | 22.79% |
| NOT CALLED | 22,086 | 2,490 | 3,333 | 0.151 | 11.27% |
| **Total** | **27,058** | **3,623** | **4,973** | **0.184** | **13.39%** |

Of which missing from the Strikers roster (always NOT CALLED): 10,736 doctors, 1,405 wrote, 1,960 NBRx. 2,678 of them were actually called in the prediction month. Roster only: 16,322 doctors, 2,218 wrote, 3,013 NBRx (13.59%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,041 | 631 | 1,484 | 1.426 | 60.62% |
| NOT CALLED | 1,371 | 776 | 1,704 | 1.243 | 56.60% |
| **Total** | **2,412** | **1,407** | **3,188** | **1.322** | **58.33%** |

Of which missing from the Strikers roster (always NOT CALLED): 465 doctors, 359 wrote, 976 NBRx. 322 of them were actually called in the prediction month. Roster only: 1,947 doctors, 1,048 wrote, 2,212 NBRx (53.83%).

Split by recommended calls and roster status (all rows are Medium; there is no fixed top)

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 4,972 | 1,133 | 1,640 | 0.330 | 22.79% |
| 0 | roster | NOT CALLED | 11,350 | 1,085 | 1,373 | 0.121 | 9.56% |
| 0 | missing | NOT CALLED | 10,736 | 1,405 | 1,960 | 0.183 | 13.09% |
| 1 | roster | CALLED | 1,041 | 631 | 1,484 | 1.426 | 60.61% |
| 1 | roster | NOT CALLED | 906 | 417 | 728 | 0.804 | 46.03% |
| 1 | missing | NOT CALLED | 465 | 359 | 976 | 2.099 | 77.20% |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 5,400 | 1,242 | 1,812 | 0.336 | 23.00% |
| NOT CALLED | 22,541 | 2,755 | 3,648 | 0.162 | 12.22% |
| **Total** | **27,941** | **3,997** | **5,460** | **0.195** | **14.31%** |

Of which missing from the Strikers roster (always NOT CALLED): 11,052 doctors, 1,546 wrote, 2,126 NBRx. 2,627 of them were actually called in the prediction month. Roster only: 16,889 doctors, 2,451 wrote, 3,334 NBRx (14.51%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,104 | 688 | 1,725 | 1.562 | 62.32% |
| NOT CALLED | 1,308 | 777 | 1,880 | 1.437 | 59.40% |
| **Total** | **2,412** | **1,465** | **3,605** | **1.495** | **60.74%** |

Of which missing from the Strikers roster (always NOT CALLED): 465 doctors, 378 wrote, 1,120 NBRx. 294 of them were actually called in the prediction month. Roster only: 1,947 doctors, 1,087 wrote, 2,485 NBRx (55.83%).

Split by recommended calls and roster status

| Calls | Roster | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|---|
| 0 | roster | CALLED | 5,400 | 1,242 | 1,812 | 0.336 | 23.00% |
| 0 | roster | NOT CALLED | 11,489 | 1,209 | 1,522 | 0.132 | 10.52% |
| 0 | missing | NOT CALLED | 11,052 | 1,546 | 2,126 | 0.192 | 13.99% |
| 1 | roster | CALLED | 1,104 | 688 | 1,725 | 1.562 | 62.32% |
| 1 | roster | NOT CALLED | 843 | 399 | 760 | 0.902 | 47.33% |
| 1 | missing | NOT CALLED | 465 | 378 | 1,120 | 2.409 | 81.29% |

## 2. Distribution of recommended calls (0 / 1 / 2)

| Run | Cohort | Unit | 0 calls | 1 call | 2 calls | Total |
|---|---|---|---|---|---|---|
| 10 core | C27 | Doctors (BH_ID) | 11,970 (40.6%) | 15,528 (52.7%) | 1,972 (6.7%) | 29,470 |
| 10 core | C28 | Doctors (BH_ID) | 12,853 (42.3%) | 15,528 (51.2%) | 1,972 (6.5%) | 30,353 |
| Strikers | C27 | Doctors (BH_ID) | 27,058 (91.8%) | 2,412 (8.2%) | 0 (0.0%) | 29,470 |
| Strikers | C28 | Doctors (BH_ID) | 27,941 (92.1%) | 2,412 (7.9%) | 0 (0.0%) | 30,353 |

Existing-writer rows with calls, predicted vs actual NBRx

| Run | Cohort | Rows with calls | Predicted NBRx | Actual NBRx |
|---|---|---|---|---|
| Strikers | C27 | 2,412 | 3,356 | 3,188 |
| Strikers | C28 | 2,412 | 3,505 | 3,605 |

## 3. Non-writers (new writers) whole universe

The roster plan (top_pred, 45 per territory) uses the whole 5,750 budget, so no missing non-writer gets a call; Group 2 is roster only. Predicted NBRx of the 5,750 picks: 511.2 (C27) / 521.1 (C28); lowest pick 0.042.

#### C27

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 3,839 | 123 | 146 | 0.038 | 3.20% |
| NOT CALLED | 255,644 | 1,490 | 1,640 | 0.006 | 0.58% |
| **Total** | **259,483** | **1,613** | **1,786** | **0.007** | **0.62%** |

Of which missing from the Strikers roster (always NOT CALLED): 239,636 doctors, 1,217 wrote, 1,329 NBRx; 8,145 of them were actually called. Roster only: 19,847 doctors, 396 wrote, 457 NBRx (2.00%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,111 | 184 | 236 | 0.112 | 8.72% |
| NOT CALLED | 3,639 | 261 | 311 | 0.085 | 7.17% |
| **Total** | **5,750** | **445** | **547** | **0.095** | **7.74%** |

#### C28

**Group 1: Recommended Calls = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 4,049 | 135 | 174 | 0.043 | 3.33% |
| NOT CALLED | 254,551 | 1,340 | 1,493 | 0.006 | 0.53% |
| **Total** | **258,600** | **1,475** | **1,667** | **0.006** | **0.57%** |

Of which missing from the Strikers roster (always NOT CALLED): 238,216 doctors, 1,060 wrote, 1,172 NBRx; 7,604 of them were actually called. Roster only: 20,384 doctors, 415 wrote, 495 NBRx (2.04%).

**Group 2: Recommended Calls > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,164 | 177 | 243 | 0.112 | 8.18% |
| NOT CALLED | 3,586 | 240 | 279 | 0.078 | 6.69% |
| **Total** | **5,750** | **417** | **522** | **0.091** | **7.25%** |

## 4. Comparison vs iteration 10 core (CR1/CR2, 467 territories)

| Metric | Cohort | Iteration 10 core | **Strikers** | Strikers vs core |
|---|---|---|---|---|
| Existing-writer recommended calls | C27 | 20,000 | **2,412** | -17,588 (-87.9%) |
| Existing-writer Group 2 doctors, all | C27 | 17,500 | **2,412** | -15,088 (-86.2%) |
| Existing-writer Group 2 doctors who wrote, all | C27 | 4,655 | **1,407** | -3,248 (-69.8%) |
| **Existing-writer Group 2 actual NBRx, all** | C27 | 7,750 | **3,188** | -4,562 (-58.9%) |
| Existing-writer Group 2 conversion rate, all | C27 | 26.60% | **58.33%** | +31.73 pts |
| Existing-writer Group 2 NBRx per recommended call | C27 | 0.388 | **1.322** | +0.934 |
| Existing-writer Group 2 doctors / NBRx, roster only | C27 | 16,118 / 7,188 | **1,947 / 2,212** | -14,171 / -4,976 |
| New-writer Group 2 doctors | C27 | 5,642 | **5,750** | +108 (+1.9%) |
| New-writer Group 2 doctors who wrote | C27 | 492 | **445** | -47 (-9.6%) |
| **New-writer Group 2 actual NBRx** | C27 | 613 | **547** | -66 (-10.8%) |
| New-writer Group 2 conversion rate | C27 | 8.72% | **7.74%** | -0.98 pts |
| Existing-writer recommended calls | C28 | 20,000 | **2,412** | -17,588 (-87.9%) |
| Existing-writer Group 2 doctors, all | C28 | 17,500 | **2,412** | -15,088 (-86.2%) |
| Existing-writer Group 2 doctors who wrote, all | C28 | 4,975 | **1,465** | -3,510 (-70.6%) |
| **Existing-writer Group 2 actual NBRx, all** | C28 | 8,512 | **3,605** | -4,907 (-57.6%) |
| Existing-writer Group 2 conversion rate, all | C28 | 28.43% | **60.74%** | +32.31 pts |
| Existing-writer Group 2 NBRx per recommended call | C28 | 0.426 | **1.495** | +1.069 |
| Existing-writer Group 2 doctors / NBRx, roster only | C28 | 16,120 / 7,917 | **1,947 / 2,485** | -14,173 / -5,432 |
| New-writer Group 2 doctors | C28 | 5,612 | **5,750** | +138 (+2.5%) |
| New-writer Group 2 doctors who wrote | C28 | 469 | **417** | -52 (-11.1%) |
| **New-writer Group 2 actual NBRx** | C28 | 581 | **522** | -59 (-10.2%) |
| New-writer Group 2 conversion rate | C28 | 8.36% | **7.25%** | -1.11 pts |

* Overlap with the core plan: all 2,412 Strikers existing-writer Group 2 doctors are also in core Group 2 (both cohorts). For new writers, 3,076 (C27) / 3,086 (C28) of the 5,750 Strikers picks are also core picks.
* Existing writers: with 11 calls per territory and no fixed top, Strikers calls only the best predicted writers on each territory, so the conversion rate more than doubles while total NBRx is about 41-42% of the core plan, on 12% of its calls.
* New writers: Strikers gets 45 calls per territory but on 177 territories, so its 5,750 picks go deeper into each territory than the core 11-per-territory plan and the conversion rate is about 1 pt lower.
* Our test (existing writers, roster only): doctors recommended but not called converted at 46.03% (C27) / 47.33% (C28), vs 22.79% / 23.00% for doctors called without a recommendation.

## 5. What changed vs iteration 10 core

| Item | Iteration 10 core | Strikers |
|---|---|---|
| Territories | CR1/CR2 core roster, 467 territories | CR4/CR5 overlay roster, 179 territories (177 with HCPs), CZ territories dropped |
| Fixed top existing writers | 5,000 rows at 1 call | none |
| Existing-writer calls | exactly 20,000 (5,000 fixed + 15,000 optimizer) | at most 5,750; the plan uses 2,412 |
| Existing-writer territory limit | 45 | 11 |
| NOT_IN_ROSTER existing-writer calls | no limit (1,213 used) | at most 465 (465 used) |
| Existing-writer doctor range | 16,500-17,500 | 0-6,705 (2,412 used) |
| New writers | top_pred, 11 per territory, 15,000 budget | top_pred, 45 per territory, 5,750 budget |
| New-writer plan in the 03_03 full-universe grid | plan of `best_v1` | plan of this run (`NW_PLAN_SUFFIX` empty); 03_03 now runs after 04_02 |
| Everything else (captured objective, 0/1/2 calls, missing-HCP rules, CALLED definition, 0.01 threshold) | - | unchanged |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of calls.
* CALLED counts any Kerendia F2F call (any rep team), so it does not isolate Strikers rep activity.
* Most existing writers (10,736 / 11,052 in Group 1) and non-writers (about 239,000) are not on a Strikers territory; they are always NOT CALLED, which lowers the all-doctor numbers.
* The 5,750 existing-writer budget cannot be used: 11 calls x 177 territories + 465 NOT_IN_ROSTER = 2,412. Raising the territory limit or the NOT_IN_ROSTER cap is the only way to place more calls.
* The first full run (696373919673560) built the new-writer full-universe grid from the core `best_v1` plan; this was fixed and the job rerun (1024499300585462). All numbers here come from the rerun.
