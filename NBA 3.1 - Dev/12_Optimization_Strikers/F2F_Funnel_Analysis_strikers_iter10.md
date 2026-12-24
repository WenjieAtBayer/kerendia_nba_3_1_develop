# F2F funnel analysis, Strikers (CR4/CR5): existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Strikers version of `12_Optimization_Shared/F2F_Funnel_Analysis.md`, with the same stages and layout. Funnel from the HCP universe in `01_counterfactuals_scenario_creation`, through Strikers territory alignment (`00_territory_alignment` in `12_Optimization_Strikers`, used by `03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.1 F2F optimization - Strikers (CR4/CR5) iter10 (job 1029805096960020), run 1024499300585462 (22 Dec 2026, SUCCESS; OPT_SUFFIX `strikers_iter10`, SMOKE_HCPS 0). All tables below were last written inside this run's time window (Delta history) |
| Folder | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter10/<c27, c28>/` |
| Roster | Strikers overlay roster (`Kerendia Overlay roster 20261120.csv`, 179 territories, CR4 / CR5); CZ territories dropped |
| Existing writers | iteration 10 rules scaled to Strikers: no fixed top, captured objective, at most 5,750 calls, 0-6,705 Group 2 doctors, 11 calls per territory, at most 465 calls to doctors not on the roster |
| New writers | top_pred, 45 calls per territory, 5,750 budget |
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

Percent columns are shares of the universe (stage 1).

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a Strikers roster territory) | 18,269 | 62.0% | 5,225 | 64.0% | 3,266 | 17.88% |
| 3 | Territory not aligned (no Strikers territory found) | 7,159 | 24.3% | 1,902 | 23.3% | 1,126 | 15.73% |
| 4 | Territory not found in Strikers roster | 4,043 | 13.7% | 1,035 | 12.7% | 639 | 15.81% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 16,322 | 55.4% | 3,013 | 36.9% | 2,218 | 13.59% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 4,972 | 16.9% | 1,640 | 20.1% | 1,133 | 22.79% |
| 5b | Group 1: NOT CALLED | 11,350 | 38.5% | 1,373 | 16.8% | 1,085 | 9.56% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **1,947** | **6.6%** | **2,212** | **27.1%** | **1,048** | **53.83%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,041 | 3.5% | 1,484 | 18.2% | 631 | 60.61% |
| 6b | Group 2: NOT CALLED | 906 | 3.1% | 728 | 8.9% | 417 | 46.03% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on a Strikers roster territory) | 18,836 | 62.1% | 5,819 | 64.2% | 3,538 | 18.78% |
| 3 | Territory not aligned (no Strikers territory found) | 7,420 | 24.4% | 2,094 | 23.1% | 1,238 | 16.68% |
| 4 | Territory not found in Strikers roster | 4,098 | 13.5% | 1,156 | 12.7% | 687 | 16.76% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 16,889 | 55.6% | 3,334 | 36.8% | 2,451 | 14.51% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 5,400 | 17.8% | 1,812 | 20.0% | 1,242 | 23.00% |
| 5b | Group 1: NOT CALLED | 11,489 | 37.9% | 1,522 | 16.8% | 1,209 | 10.52% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **1,947** | **6.4%** | **2,485** | **27.4%** | **1,087** | **55.83%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,104 | 3.6% | 1,725 | 19.0% | 688 | 62.32% |
| 6b | Group 2: NOT CALLED | 843 | 2.8% | 760 | 8.4% | 399 | 47.33% |

* Only about 62% of existing writers (64% of their NBRx) are aligned to a Strikers territory, vs about 91% on the core roster. The 7,159 / 7,420 with no Strikers territory and the 4,043 / 4,098 whose territory is not on the Strikers roster still write 2,937 / 3,250 NBRx (36% of the total) at almost the same conversion as aligned HCPs, because the Strikers footprint covers only part of the country.
* Group 2 is capped by the 11-calls-per-territory limit: 177 territories with HCPs x 11 = 1,947 roster calls, all on 1-call rows. With 6.6% / 6.4% of the HCPs it holds 27.1% / 27.4% of existing-writer NBRx and converts at 53.8% / 55.8%, vs 13.6% / 14.5% for Group 1.
* Within Group 2, HCPs actually called convert at 60.6% / 62.3% vs 46.0% / 47.3% for those not called. Group 1 has 4,972 / 5,400 HCPs called without a recommendation, converting at 22.8% / 23.0%.
* **Outside the funnel (missing-from-roster recommendations):** the plan also gives 1 call to 465 existing writers not on the Strikers roster (the NOT_IN_ROSTER cap), in C27 284 from stage 3 and 181 from stage 4: 976 NBRx, 359 with NBRx > 0. In C28 it is 465 (293 / 172): 1,120 NBRx, 378 with NBRx > 0. They are always NOT CALLED and are not part of stages 5-6. Roster calls 1,947, calls to missing HCPs 465 (2,412 in total of the 5,750 maximum, in both cohorts).

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 41,509 | 15.6% | 1,595 | 68.4% | 1,358 | 3.27% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 223,746 | 84.4% | 738 | 31.6% | 700 | 0.31% |
| 2 | Territory aligned (on a Strikers roster territory) | 25,600 | 9.7% | 1,004 | 43.0% | 841 | 3.29% |
| 3 | Territory not aligned (no Strikers territory found) | 10,572 | 4.0% | 384 | 16.5% | 340 | 3.22% |
| 4 | Territory not found in Strikers roster | 5,337 | 2.0% | 207 | 8.9% | 177 | 3.32% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 19,850 | 7.5% | 457 | 19.6% | 396 | 1.99% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 3,842 | 1.4% | 146 | 6.3% | 123 | 3.20% |
| 5b | Group 1: NOT CALLED | 16,008 | 6.0% | 311 | 13.3% | 273 | 1.71% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,750** | **2.2%** | **547** | **23.4%** | **445** | **7.74%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 2,111 | 0.8% | 236 | 10.1% | 184 | 8.72% |
| 6b | Group 2: NOT CALLED | 3,639 | 1.4% | 311 | 13.3% | 261 | 7.17% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 42,411 | 16.0% | 1,586 | 72.5% | 1,327 | 3.13% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 221,961 | 84.0% | 603 | 27.5% | 565 | 0.25% |
| 2 | Territory aligned (on a Strikers roster territory) | 26,137 | 9.9% | 1,017 | 46.5% | 832 | 3.18% |
| 3 | Territory not aligned (no Strikers territory found) | 10,816 | 4.1% | 387 | 17.7% | 340 | 3.14% |
| 4 | Territory not found in Strikers roster | 5,458 | 2.1% | 182 | 8.3% | 155 | 2.84% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 20,387 | 7.7% | 495 | 22.6% | 415 | 2.04% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 4,051 | 1.5% | 174 | 7.9% | 135 | 3.33% |
| 5b | Group 1: NOT CALLED | 16,336 | 6.2% | 321 | 14.7% | 280 | 1.71% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,750** | **2.2%** | **522** | **23.8%** | **417** | **7.25%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 2,164 | 0.8% | 243 | 11.1% | 177 | 8.18% |
| 6b | Group 2: NOT CALLED | 3,586 | 1.4% | 279 | 12.7% | 240 | 6.69% |

* Stages 1, 1a and 1b are the same as in the core funnel (the 0.01 threshold does not depend on the roster): 84% of non-writers never reach alignment, but they write 738 / 603 NBRx (32% / 28% of non-writer NBRx), mostly one-off writers (conversion 0.3%).
* Of the HCPs above the threshold, 62% / 62% are aligned to a Strikers territory (core: 89% / 90%); the 15,909 / 16,274 in stages 3-4 write 591 / 569 NBRx at the same conversion as aligned HCPs.
* Group 2 is set by the 5,750 budget (at most 45 calls on each of 177 territories) and holds 23.4% / 23.8% of non-writer NBRx at 7.7% / 7.3% conversion, vs 2.0% / 2.0% for Group 1.
* Within Group 2, called non-writers convert at 8.7% / 8.2% vs 7.2% / 6.7% not called; within Group 1, 3,842 / 4,051 non-writers were called without a recommendation (3.2% / 3.3% conversion).
* **Outside the funnel (missing-from-roster recommendations):** none. The 5,750 budget is used up on the roster, so non-writers not on the Strikers roster get 0 calls in both cohorts (no NOT_IN_ROSTER rows in the plan; no off-roster Group 2 rows in `call_metric_backtest_new_writers_full_universe_per_hcp`).

## 3. Reconciliation with the backtest tables

| Item | C27 funnel (PROVIDER_ID) | C27 backtest (BH_ID) | C28 funnel (PROVIDER_ID) | C28 backtest (BH_ID) |
|---|---|---|---|---|
| Existing writers, universe HCPs / NBRx | 29,471 / 8,162 | 29,470 / 8,161 | 30,354 / 9,069 | 30,353 / 9,065 |
| Existing writers, Group 2 roster HCPs / NBRx / writers | 1,947 / 2,212 / 1,048 | 1,947 / 2,212 / 1,048 | 1,947 / 2,485 / 1,087 | 1,947 / 2,485 / 1,087 |
| Existing writers, Group 1 roster HCPs / NBRx | 16,322 / 3,013 | 16,322 / 3,013 | 16,889 / 3,334 | 16,889 / 3,334 |
| Existing writers, off-roster Group 2 HCPs / NBRx / writers | 465 / 976 / 359 | 465 / 976 / 359 | 465 / 1,120 / 378 | 465 / 1,120 / 378 |
| New writers, universe HCPs / NBRx | 265,255 / 2,333 | 265,233 / 2,333 | 264,372 / 2,189 | 264,350 / 2,189 |
| New writers, Group 2 roster HCPs / NBRx / writers | 5,750 / 547 / 445 | 5,750 / 547 / 445 | 5,750 / 522 / 417 | 5,750 / 522 / 417 |
| New writers, Group 1 roster HCPs / NBRx | 19,850 / 457 | 19,847 / 457 | 20,387 / 495 | 20,384 / 495 |

Group 2 and the existing-writer Group 1 match exactly. The small differences elsewhere come from several PROVIDER_IDs mapping to one doctor (BH_ID) in the backtest tables. The backtest Group 1 also includes the HCPs of stages 1b, 3 and 4 (IN_ROSTER = 0), which are not shown in this row.

## Notes and limits

* No HCP in `*_not_found_in_roster` also has a Strikers roster territory, so stage 4 equals that table (4,043 / 4,098 existing writers, 5,337 / 5,458 non-writers).
* Every aligned HCP has a plan row; 2 of the 179 roster territories have no aligned HCPs, so the plan uses 177.
* CALLED counts any Kerendia F2F call (any rep team), so it does not isolate Strikers rep activity.
* Group 1 / Group 2 = recommended calls in the plan, not calls actually made. One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of calls.
