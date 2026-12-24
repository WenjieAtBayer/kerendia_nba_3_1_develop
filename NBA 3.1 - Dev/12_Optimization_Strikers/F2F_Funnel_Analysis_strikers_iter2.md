# F2F funnel analysis, Strikers (CR4/CR5) iteration 2: existing writers and new writers (C27, C28)

*Written:* 23 Dec 2026. Same stages and layout as `F2F_Funnel_Analysis_strikers_iter10.md`, for the iteration 2 run (15,000 existing-writer calls at most 85 per territory, 5,000 new-writer calls at most 29 per territory). Funnel from the HCP universe in `01_counterfactuals_scenario_creation`, through Strikers territory alignment (`00_territory_alignment` in `12_Optimization_Strikers`, used by `03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

**Roster change vs iteration 10:** this run used the December 2026 Strikers roster (`Kerendia Overlay roster 20261211.csv`, 184 territories). Iteration 10 used November (`20261120`, 179). December adds 520A, 580A, 582B, 604B, 609B, 651A, 680A, 696A and drops 532B, 552A, 665A. So stages 2 and 4 differ from iteration 10 even though the alignment rules are the same; stages 1, 1a, 1b and 3 are unchanged (apart from 1 new-writer HCP in stage 3).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.1 F2F optimization - Strikers (CR4/CR5) iter10 (job 1029805096960020), run 1012597508378940 (23 Dec 2026, SUCCESS; run parameters OPT_SUFFIX `strikers_iter2`, SMOKE_HCPS 0) |
| Folder | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2/<c27, c28>/` |
| Roster | Strikers overlay roster (`Kerendia Overlay roster 20261211.csv`, 184 territories, 181 with aligned HCPs, CR4 / CR5); CZ territories dropped |
| Existing writers | iteration 10 Strikers rules with larger limits: no fixed top, captured objective, at most 15,000 calls, 0-17,500 Group 2 doctors, 85 calls per territory, at most 1,213 calls to doctors not on the roster |
| New writers | top_pred, 29 calls per territory, 5,000 budget |
| Tables | `counterfactuals_w_hcp_value` (universe, `WRITER_GROUP`, `ACTUAL_NBRX`, `PRED_VALUE`); `counterfactuals_w_hcp_value_w_geo_only_<existing, new>_writers` (alignment, `SOURCE`); `<existing, new>_writers_terr_alignment_not_found`; `<existing, new>_writers_not_found_in_roster`; `nbrx_results_after_optimization_w_pred_value_only_<existing, new>_writers` (plan, `TOTAL_F2F`); `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp` (`CALL_FLAG`) |
| Grain | PROVIDER_ID (the alignment grain of the pipeline). `ACTUAL_NBRX` is the same in every scenario row of a PROVIDER_ID (checked) |

## Stage definitions

| Stage | Definition |
|---|---|
| 1. Universe | All PROVIDER_IDs of the writer group in `counterfactuals_w_hcp_value` |
| 1a / 1b (new writers only) | 04_01 keeps only non-writers with predicted NBRx > 0.01 in at least one call scenario; only these go to territory alignment. 1a + 1b = 1 |
| 2. Territory aligned | Has at least one territory on the Strikers roster (target list, `SOURCE` = TARGET, or Strikers ZIP / specialty mapping, `SOURCE` = NON_TARGET) |
| 3. Territory not aligned | No Strikers territory from either source (`*_terr_alignment_not_found`) |
| 4. Territory not found in roster | Has a territory, but none on the Strikers roster (`*_not_found_in_roster`). HCPs with any roster territory count as aligned (stage 2), so 2, 3 and 4 do not overlap |
| 5. Group 1 | Aligned HCPs with 0 recommended F2F calls on their roster territories |
| 6. Group 2 | Aligned HCPs with 1 or more recommended F2F calls on a roster territory |
| 5a / 6a CALLED, 5b / 6b NOT CALLED | Whether the HCP was actually called face to face in the prediction month (C2x) by any Kerendia rep, taken from `CALL_FLAG` in the backtest per-HCP tables of this run, joined by BH_ID (each PROVIDER_ID maps to one BH_ID; every aligned HCP has a flag). 5a + 5b = 5 and 6a + 6b = 6 |
| Checks | Existing writers: 2 + 3 + 4 = 1. New writers: 2 + 3 + 4 = 1a. Both: 5 + 6 = 2 (exact, for HCPs, NBRx and writers) |

Percent columns are shares of the universe (stage 1). Existing writer PROVIDER_ID 22456120 shares BH_ID BH13015400 with 12306192 (which holds the plan row) and is counted with that doctor's recommendation.

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a Strikers roster territory) | 18,698 | 63.4% | 5,400 | 66.2% | 3,357 | 17.95% |
| 3 | Territory not aligned (no Strikers territory found) | 7,159 | 24.3% | 1,902 | 23.3% | 1,126 | 15.73% |
| 4 | Territory not found in Strikers roster | 3,614 | 12.3% | 860 | 10.5% | 548 | 15.16% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 4,922 | 16.7% | 242 | 3.0% | 208 | 4.23% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 667 | 2.3% | 96 | 1.2% | 78 | 11.69% |
| 5b | Group 1: NOT CALLED | 4,255 | 14.4% | 146 | 1.8% | 130 | 3.06% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **13,776** | **46.7%** | **5,158** | **63.2%** | **3,149** | **22.86%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 5,453 | 18.5% | 3,128 | 38.3% | 1,730 | 31.73% |
| 6b | Group 2: NOT CALLED | 8,323 | 28.2% | 2,030 | 24.9% | 1,419 | 17.05% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on a Strikers roster territory) | 19,256 | 63.4% | 5,997 | 66.1% | 3,626 | 18.83% |
| 3 | Territory not aligned (no Strikers territory found) | 7,420 | 24.4% | 2,094 | 23.1% | 1,238 | 16.68% |
| 4 | Territory not found in Strikers roster | 3,678 | 12.1% | 978 | 10.8% | 599 | 16.29% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 5,471 | 18.0% | 291 | 3.2% | 252 | 4.61% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 808 | 2.7% | 88 | 1.0% | 69 | 8.54% |
| 5b | Group 1: NOT CALLED | 4,663 | 15.4% | 203 | 2.2% | 183 | 3.92% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **13,785** | **45.4%** | **5,706** | **62.9%** | **3,374** | **24.48%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 5,735 | 18.9% | 3,497 | 38.6% | 1,875 | 32.69% |
| 6b | Group 2: NOT CALLED | 8,050 | 26.5% | 2,209 | 24.4% | 1,499 | 18.62% |

* About 63% of existing writers (66% of their NBRx) are aligned to a Strikers territory, vs 62% in iteration 10: the December roster aligns 429 (C27) / 420 (C28) more existing writers (net), all coming out of stage 4 (iteration 10 stage 4: 4,043 / 4,098); stage 3 is unchanged. The 7,159 / 7,420 with no Strikers territory and the 3,614 / 3,678 whose territory is not on the roster still write 2,762 / 3,072 NBRx (34% of the total).
* Group 2 is now set by the 15,000-call budget (107 of 181 territories at the 85 limit): with 46.7% / 45.4% of the HCPs it holds 63.2% / 62.9% of existing-writer NBRx and converts at 22.9% / 24.5%, vs 4.2% / 4.6% for Group 1. Group 1 keeps only the lowest predicted writers on the roster.
* Within Group 2, HCPs actually called convert at 31.7% / 32.7% vs 17.1% / 18.6% for those not called. Group 1 has 667 / 808 HCPs called without a recommendation, converting at 11.7% / 8.5%.
* **Outside the funnel (missing-from-roster recommendations):** the plan also gives 1 call to 1,213 existing writers not on the Strikers roster (the NOT_IN_ROSTER cap), in C27 803 from stage 3 and 410 from stage 4: 1,543 NBRx, 712 with NBRx > 0. In C28 it is 1,213 (801 / 412): 1,764 NBRx, 783 with NBRx > 0. They are always NOT CALLED and are not part of stages 5-6. Roster calls 13,787 (13,776 / 13,785 doctors; 11 / 2 of them with 2 calls), calls to missing HCPs 1,213 (15,000 in total of the 15,000 maximum, in both cohorts).

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 41,509 | 15.6% | 1,595 | 68.4% | 1,358 | 3.27% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 223,746 | 84.4% | 738 | 31.6% | 700 | 0.31% |
| 2 | Territory aligned (on a Strikers roster territory) | 26,153 | 9.9% | 1,014 | 43.5% | 850 | 3.25% |
| 3 | Territory not aligned (no Strikers territory found) | 10,573 | 4.0% | 384 | 16.5% | 340 | 3.22% |
| 4 | Territory not found in Strikers roster | 4,783 | 1.8% | 197 | 8.4% | 168 | 3.51% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 21,153 | 8.0% | 531 | 22.8% | 455 | 2.15% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 4,218 | 1.6% | 181 | 7.8% | 147 | 3.49% |
| 5b | Group 1: NOT CALLED | 16,935 | 6.4% | 350 | 15.0% | 308 | 1.82% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,000** | **1.9%** | **483** | **20.7%** | **395** | **7.90%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,820 | 0.7% | 208 | 8.9% | 167 | 9.18% |
| 6b | Group 2: NOT CALLED | 3,180 | 1.2% | 275 | 11.8% | 228 | 7.17% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 42,411 | 16.0% | 1,586 | 72.5% | 1,327 | 3.13% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 221,961 | 84.0% | 603 | 27.5% | 565 | 0.25% |
| 2 | Territory aligned (on a Strikers roster territory) | 26,696 | 10.1% | 1,039 | 47.5% | 851 | 3.19% |
| 3 | Territory not aligned (no Strikers territory found) | 10,817 | 4.1% | 387 | 17.7% | 340 | 3.14% |
| 4 | Territory not found in Strikers roster | 4,898 | 1.9% | 160 | 7.3% | 136 | 2.78% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 21,696 | 8.2% | 572 | 26.1% | 474 | 2.18% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 4,413 | 1.7% | 210 | 9.6% | 157 | 3.56% |
| 5b | Group 1: NOT CALLED | 17,283 | 6.5% | 362 | 16.5% | 317 | 1.83% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,000** | **1.9%** | **467** | **21.3%** | **377** | **7.54%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,851 | 0.7% | 211 | 9.6% | 158 | 8.54% |
| 6b | Group 2: NOT CALLED | 3,149 | 1.2% | 256 | 11.7% | 219 | 6.95% |

* Stages 1, 1a and 1b are the same as in iteration 10 (the 0.01 threshold does not depend on the roster): 84% of non-writers never reach alignment, but they write 738 / 603 NBRx (32% / 28% of non-writer NBRx), mostly one-off writers (conversion 0.3%).
* Of the HCPs above the threshold, 63% / 63% are aligned to a Strikers territory (iteration 10: 62% / 62%); the 15,356 / 15,715 in stages 3-4 write 581 / 547 NBRx at about the same conversion as aligned HCPs.
* Group 2 is set by the 5,000 budget (at most 29 calls on each of 181 territories; 146 / 143 territories at 29) and holds 20.7% / 21.3% of non-writer NBRx at 7.9% / 7.5% conversion, vs 2.2% / 2.2% for Group 1.
* Within Group 2, called non-writers convert at 9.2% / 8.5% vs 7.2% / 7.0% not called; within Group 1, 4,218 / 4,413 non-writers were called without a recommendation (3.5% / 3.6% conversion).
* **Outside the funnel (missing-from-roster recommendations):** none. The 5,000 budget is used up on the roster, so non-writers not on the Strikers roster get 0 calls in both cohorts (no NOT_IN_ROSTER rows in the plan; no off-roster Group 2 rows in `call_metric_backtest_new_writers_full_universe_per_hcp`).

## 3. Reconciliation with the backtest tables

| Item | C27 funnel (PROVIDER_ID) | C27 backtest (BH_ID) | C28 funnel (PROVIDER_ID) | C28 backtest (BH_ID) |
|---|---|---|---|---|
| Existing writers, universe HCPs / NBRx | 29,471 / 8,162 | 29,470 / 8,161 | 30,354 / 9,069 | 30,353 / 9,065 |
| Existing writers, Group 2 roster HCPs / NBRx / writers | 13,776 / 5,158 / 3,149 | 13,776 / 5,158 / 3,149 | 13,785 / 5,706 / 3,374 | 13,785 / 5,706 / 3,374 |
| Existing writers, Group 1 roster HCPs / NBRx | 4,922 / 242 | 4,922 / 242 | 5,471 / 291 | 5,471 / 291 |
| Existing writers, off-roster Group 2 HCPs / NBRx / writers | 1,213 / 1,543 / 712 | 1,213 / 1,543 / 712 | 1,213 / 1,764 / 783 | 1,213 / 1,764 / 783 |
| New writers, universe HCPs / NBRx | 265,255 / 2,333 | 265,232 / 2,333 | 264,372 / 2,189 | 264,349 / 2,189 |
| New writers, Group 2 roster HCPs / NBRx / writers | 5,000 / 483 / 395 | 5,000 / 483 / 395 | 5,000 / 467 / 377 | 5,000 / 467 / 377 |
| New writers, Group 1 roster HCPs / NBRx | 21,153 / 531 | 21,149 / 531 | 21,696 / 572 | 21,692 / 572 |

Group 2 and the existing-writer Group 1 match exactly. The small differences elsewhere come from several PROVIDER_IDs mapping to one doctor (BH_ID) in the backtest tables. The backtest Group 1 also includes the HCPs of stages 1b, 3 and 4 (IN_ROSTER = 0), which are not shown in this row.

## Notes and limits

* No HCP in `*_not_found_in_roster` also has a Strikers roster territory, so stage 4 equals that table (3,614 / 3,678 existing writers, 4,783 / 4,898 non-writers).
* Every aligned HCP has a plan row; 3 of the 184 roster territories have no aligned HCPs, so the plans use 181.
* CALLED counts any Kerendia F2F call (any rep team), so it does not isolate Strikers rep activity.
* Group 1 / Group 2 = recommended calls in the plan, not calls actually made. One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of calls.
