# F2F funnel analysis: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Funnel from the HCP universe in `01_counterfactuals_scenario_creation`, through territory alignment (`00_territory_alignment`, used by `03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Folder | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_<suffix>/<c27, c28>/` |
| Existing writers | iteration 10 (OPT_SUFFIX `best_v1_iter10`, run 603659843825707): 20,000 calls, captured objective, 16,500-17,500 Group 2 doctors, 45 calls per territory |
| New writers | new writers iteration 2 (OPT_SUFFIX `best_v1_iter10nw`, run 665801488960129): captured optimizer, 11 calls per territory (same picks as the top-pred rule) |
| Tables | `counterfactuals_w_hcp_value` (universe, `WRITER_GROUP`, `ACTUAL_NBRX`, `PRED_VALUE`); `counterfactuals_w_hcp_value_w_geo_only_<existing, new>_writers` (alignment, `SOURCE`); `<existing, new>_writers_terr_alignment_not_found`; `<existing, new>_writers_not_found_in_roster`; `nbrx_results_after_optimization_w_pred_value_only_<existing, new>_writers` (plan, `TOTAL_F2F`) |
| Grain | PROVIDER_ID (the alignment grain of the pipeline). `ACTUAL_NBRX` is the same in every scenario row of a PROVIDER_ID (checked) |

## Stage definitions

| Stage | Definition |
|---|---|
| 1. Universe | All PROVIDER_IDs of the writer group in `counterfactuals_w_hcp_value` |
| 1a / 1b (new writers only) | 04_01 keeps only non-writers with predicted NBRx > 0.01 in at least one call scenario; only these go to territory alignment. 1a + 1b = 1 |
| 2. Territory aligned | Has at least one territory on the core roster (target list, `SOURCE` = TARGET, or ZIP / specialty mapping, `SOURCE` = NON_TARGET) |
| 3. Territory not aligned | No territory from either source (`*_terr_alignment_not_found`) |
| 4. Territory not found in roster | Has a territory, but none on the core roster. HCPs with any roster territory count as aligned (stage 2), so 2, 3 and 4 do not overlap |
| 5. Group 1 | Aligned HCPs with 0 recommended F2F calls on their roster territories |
| 6. Group 2 | Aligned HCPs with 1 or more recommended F2F calls on a roster territory |
| 5a / 6a CALLED, 5b / 6b NOT CALLED | Whether the HCP was actually called face to face in the prediction month (C2x), taken from `CALL_FLAG` in the backtest per-HCP tables (`call_metric_backtest_existing_writers_per_hcp` of best_v1_iter10, `call_metric_backtest_new_writers_full_universe_per_hcp` of best_v1_iter10b), joined by BH_ID (each PROVIDER_ID maps to one BH_ID). 5a + 5b = 5 and 6a + 6b = 6 |
| Checks | Existing writers: 2 + 3 + 4 = 1. New writers: 2 + 3 + 4 = 1a. Both: 5 + 6 = 2 (exact, for HCPs, NBRx and writers) |

Percent columns are shares of the universe (stage 1).

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a roster territory) | 26,954 | 91.5% | 7,572 | 92.8% | 4,651 | 17.26% |
| 3 | Territory not aligned (no territory found) | 309 | 1.0% | 5 | 0.1% | 5 | 1.62% |
| 4 | Territory not found in roster | 2,208 | 7.5% | 585 | 7.2% | 375 | 16.98% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 10,836 | 36.8% | 384 | 4.7% | 350 | 3.23% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 1,432 | 4.9% | 88 | 1.1% | 79 | 5.52% |
| 5b | Group 1: NOT CALLED | 9,404 | 31.9% | 296 | 3.6% | 271 | 2.88% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **16,118** | **54.7%** | **7,188** | **88.1%** | **4,301** | **26.68%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 6,978 | 23.7% | 4,340 | 53.2% | 2,365 | 33.89% |
| 6b | Group 2: NOT CALLED | 9,140 | 31.0% | 2,848 | 34.9% | 1,936 | 21.18% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on a roster territory) | 27,696 | 91.2% | 8,424 | 92.9% | 5,061 | 18.27% |
| 3 | Territory not aligned (no territory found) | 379 | 1.2% | 15 | 0.2% | 13 | 3.43% |
| 4 | Territory not found in roster | 2,279 | 7.5% | 630 | 6.9% | 389 | 17.07% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 11,576 | 38.1% | 507 | 5.6% | 446 | 3.85% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 1,751 | 5.8% | 140 | 1.5% | 117 | 6.68% |
| 5b | Group 1: NOT CALLED | 9,825 | 32.4% | 367 | 4.0% | 329 | 3.35% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **16,120** | **53.1%** | **7,917** | **87.3%** | **4,615** | **28.63%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 7,364 | 24.3% | 4,828 | 53.2% | 2,573 | 34.94% |
| 6b | Group 2: NOT CALLED | 8,756 | 28.8% | 3,089 | 34.1% | 2,042 | 23.32% |

* About 91% of existing writers (93% of their NBRx) are aligned to a roster territory. The 2,208 / 2,279 not found in the roster still write 585 / 630 NBRx (about 7%), at the same conversion as aligned HCPs; the 309 / 379 with no territory write almost nothing.
* Group 2 holds 88.1% / 87.3% of all existing-writer NBRx with 54.7% / 53.1% of the HCPs; Group 1 converts at 3.2% / 3.9%.
* Within Group 2, HCPs actually called convert at 33.9% / 34.9% vs 21.2% / 23.3% for those not called; 9,140 / 8,756 recommended existing writers on the roster were not called in C2x.
* **Outside the funnel (missing-from-roster recommendations):** iteration 10 also recommends calls to existing writers of stages 3 and 4, in a shared pool: 1,382 HCPs, 562 NBRx, 354 with NBRx > 0 in C27 (29 from stage 3, 1,353 from stage 4); 1,380 HCPs, 595 NBRx, 360 in C28 (27 / 1,353). They are always NOT CALLED and are not part of stages 5-6. Roster calls 18,431 / 18,435, calls to missing HCPs 1,569 / 1,565 (20,000 in total).

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 41,509 | 15.6% | 1,595 | 68.4% | 1,358 | 3.27% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 223,746 | 84.4% | 738 | 31.6% | 700 | 0.31% |
| 2 | Territory aligned (on a roster territory) | 37,127 | 14.0% | 1,439 | 61.7% | 1,224 | 3.30% |
| 3 | Territory not aligned (no territory found) | 529 | 0.2% | 35 | 1.5% | 32 | 6.05% |
| 4 | Territory not found in roster | 3,853 | 1.5% | 121 | 5.2% | 102 | 2.65% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 32,062 | 12.1% | 884 | 37.9% | 777 | 2.42% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 6,378 | 2.4% | 276 | 11.8% | 238 | 3.73% |
| 5b | Group 1: NOT CALLED | 25,684 | 9.7% | 608 | 26.1% | 539 | 2.10% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,065** | **1.9%** | **555** | **23.8%** | **447** | **8.83%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,810 | 0.7% | 243 | 10.4% | 189 | 10.44% |
| 6b | Group 2: NOT CALLED | 3,255 | 1.2% | 312 | 13.4% | 258 | 7.93% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 42,411 | 16.0% | 1,586 | 72.5% | 1,327 | 3.13% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 221,961 | 84.0% | 603 | 27.5% | 565 | 0.25% |
| 2 | Territory aligned (on a roster territory) | 37,992 | 14.4% | 1,433 | 65.5% | 1,192 | 3.14% |
| 3 | Territory not aligned (no territory found) | 530 | 0.2% | 28 | 1.3% | 22 | 4.15% |
| 4 | Territory not found in roster | 3,889 | 1.5% | 125 | 5.7% | 113 | 2.91% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 32,927 | 12.5% | 905 | 41.3% | 768 | 2.33% |
| 5a | Group 1: CALLED (actually called F2F in C2x) | 6,727 | 2.5% | 308 | 14.1% | 241 | 3.58% |
| 5b | Group 1: NOT CALLED | 26,200 | 9.9% | 597 | 27.3% | 527 | 2.01% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,065** | **1.9%** | **528** | **24.1%** | **424** | **8.37%** |
| 6a | Group 2: CALLED (actually called F2F in C2x) | 1,808 | 0.7% | 248 | 11.3% | 183 | 10.12% |
| 6b | Group 2: NOT CALLED | 3,257 | 1.2% | 280 | 12.8% | 241 | 7.40% |

* The biggest drop is the 0.01 threshold: 84% of non-writers never reach alignment, but they write 738 / 603 NBRx (32% / 28% of non-writer NBRx), mostly one-off writers (conversion 0.3%).
* Of the HCPs above the threshold, 89% / 90% are aligned. Group 2 is capped by the 11-calls-per-territory limit (467 territories x 11 = 5,137 calls, 5,065 HCPs) and holds 24% of non-writer NBRx at 8.8% / 8.4% conversion, vs 2.4% / 2.3% for Group 1.
* Within Group 2, called non-writers convert at 10.4% / 10.1% vs 7.9% / 7.4% not called; within Group 1, 6,378 / 6,727 non-writers were called without a recommendation (3.7% / 3.6% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the backtest also gives 1 call to non-writers not on the roster whose predicted NBRx with 1 call is >= the cut-off (0.056914 / 0.058265): 577 doctors, 58 NBRx, 45 with NBRx > 0 in C27; 547 doctors, 53 NBRx, 45 in C28 (doctor grain, from `call_metric_backtest_new_writers_full_universe_per_hcp`). Always NOT CALLED; not part of stages 5-6.

## 3. Reconciliation with the backtest tables

| Item | C27 funnel (PROVIDER_ID) | C27 backtest (BH_ID) | C28 funnel (PROVIDER_ID) | C28 backtest (BH_ID) |
|---|---|---|---|---|
| Existing writers, universe HCPs / NBRx | 29,471 / 8,162 | 29,470 / 8,161 | 30,354 / 9,069 | 30,353 / 9,065 |
| Existing writers, Group 2 roster HCPs / NBRx / writers | 16,118 / 7,188 / 4,301 | 16,118 / 7,188 / 4,301 | 16,120 / 7,917 / 4,615 | 16,120 / 7,917 / 4,615 |
| Existing writers, Group 1 roster HCPs / NBRx | 10,836 / 384 | 10,835 / 383 | 11,576 / 507 | 11,575 / 503 |
| New writers, universe HCPs / NBRx | 265,255 / 2,333 | 265,234 / 2,333 | 264,372 / 2,189 | 264,351 / 2,189 |
| New writers, Group 2 roster HCPs / NBRx / writers | 5,065 / 555 / 447 | 5,065 / 555 / 447 | 5,065 / 528 / 424 | 5,065 / 528 / 424 |
| New writers, Group 1 roster HCPs / NBRx | 32,062 / 884 | 32,057 / 884 | 32,927 / 905 | 32,922 / 905 |

Group 2 matches exactly. The small differences elsewhere come from several PROVIDER_IDs mapping to one doctor (BH_ID) in the backtest tables.

## Notes and limits

* 109 (C27) / 109 (C28) existing writers and 164 / 168 non-writers listed in `*_not_found_in_roster` also have a roster territory; they are counted as aligned (stage 2), not stage 4.
* One aligned existing writer per cohort has no row in the plan and is counted in Group 1.
* Group 1 / Group 2 = recommended calls in the plan, not calls actually made. One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of calls.
