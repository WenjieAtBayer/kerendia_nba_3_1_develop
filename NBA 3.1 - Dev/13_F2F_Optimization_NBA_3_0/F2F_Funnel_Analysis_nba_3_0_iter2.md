# F2F funnel analysis, NBA 3.0 iteration 2: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter10.md`, on the core roster. Funnel from the HCP universe in `counterfactuals_w_hcp_value`, through territory alignment (`03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.0 F2F optimization (job 705649357121991), run 968067585430668 (SUCCESS) |
| Model | NBA 3.0 lgb_tweedie_f583 |
| Folder (existing writers) | `.../f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<c27, c28>/` |
| Folder (new-writer plan and alignment) | `.../f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27, c28>/` |
| Roster | Core roster; rows with TERR_ID NOT_IN_ROSTER are recommendations for doctors missing from the roster |
| Existing writers | 5,000 fixed top rows + 15,000 optimizer calls = 20,000, 16,500-17,500 Group 2 doctors, at most 45 Medium calls per roster territory, captured objective (3.1 iteration 10 rules) |
| New writers | top_pred, 11 per territory, budget 15,000; plan reused from best_v1_tv (NW_PLAN_SUFFIX best_v1_tv) |
| Tables | `counterfactuals_w_hcp_value` (universe, `WRITER_GROUP`, `ACTUAL_NBRX`, `PRED_VALUE`); `counterfactuals_w_hcp_value_w_geo_only_<existing, new>_writers` (alignment, `BH_ID`); `<existing, new>_writers_terr_alignment_not_found`; `<existing, new>_writers_not_found_in_roster`; `nbrx_results_after_optimization_w_pred_value_only_<existing, new>_writers` (plan, `TOTAL_F2F` = recommended actions); `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp` (`CALL_FLAG`) |
| Grain | PROVIDER_ID (the alignment grain of the pipeline); `ACTUAL_NBRX` is the same in every scenario row of a PROVIDER_ID |

## Stage definitions

| Stage | Definition |
|---|---|
| 1. Universe | All PROVIDER_IDs of the writer group in `counterfactuals_w_hcp_value` |
| 1a / 1b (new writers only) | 04_01 keeps only non-writers with predicted NBRx > 0.01 in at least one scenario; only these go to territory alignment. 1a + 1b = 1 |
| 2. Territory aligned | Has a plan row on a roster territory. One existing writer per cohort shares its BH_ID with another PROVIDER_ID that holds the plan row; it is counted as aligned with that doctor's recommendation (0, so Group 1) |
| 3. Territory not aligned | No territory found (`*_terr_alignment_not_found`) |
| 4. Territory not found in roster | Has a territory, but none on the roster (`*_not_found_in_roster`, minus HCPs of stage 2). 2, 3 and 4 do not overlap |
| 5. Group 1 | Aligned HCPs with 0 recommended F2F calls on roster territories |
| 6. Group 2 | Aligned HCPs with 1 or more recommended F2F calls on a roster territory |
| 5a / 6a CALLED, 5b / 6b NOT CALLED | Whether the HCP actually was called face to face in the prediction month (`CALL_FLAG` Called in the backtest per-HCP tables of this run, joined by BH_ID; every aligned HCP has a flag). 5a + 5b = 5 and 6a + 6b = 6 |
| Checks | Existing writers: 2 + 3 + 4 = 1. New writers: 2 + 3 + 4 = 1a. Both: 5 + 6 = 2. All exact for HCPs, NBRx and writers in both cohorts (checked) |

Percent columns are shares of the universe (stage 1).

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,166** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a roster territory) | 26,954 | 91.5% | 7,577 | 92.8% | 4,651 | 17.26% |
| 3 | Territory not aligned (no territory found) | 309 | 1.0% | 5 | 0.1% | 5 | 1.62% |
| 4 | Territory not found in roster | 2,208 | 7.5% | 584 | 7.2% | 375 | 16.98% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 10,891 | 37.0% | 567 | 6.9% | 470 | 4.32% |
| 5a | Group 1: CALLED | 1,846 | 6.3% | 215 | 2.6% | 160 | 8.67% |
| 5b | Group 1: NOT CALLED | 9,045 | 30.7% | 352 | 4.3% | 310 | 3.43% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **16,063** | **54.5%** | **7,010** | **85.8%** | **4,181** | **26.03%** |
| 6a | Group 2: CALLED | 6,564 | 22.3% | 4,217 | 51.6% | 2,284 | 34.80% |
| 6b | Group 2: NOT CALLED | 9,499 | 32.2% | 2,793 | 34.2% | 1,897 | 19.97% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,328** | **100.0%** | **9,175** | **100.0%** | **5,507** | **18.16%** |
| 2 | Territory aligned (on a roster territory) | 27,677 | 91.3% | 8,526 | 92.9% | 5,100 | 18.43% |
| 3 | Territory not aligned (no territory found) | 375 | 1.2% | 14 | 0.2% | 13 | 3.47% |
| 4 | Territory not found in roster | 2,276 | 7.5% | 635 | 6.9% | 394 | 17.31% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 11,627 | 38.3% | 624 | 6.8% | 533 | 4.58% |
| 5a | Group 1: CALLED | 2,191 | 7.2% | 250 | 2.7% | 204 | 9.31% |
| 5b | Group 1: NOT CALLED | 9,436 | 31.1% | 374 | 4.1% | 329 | 3.49% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **16,050** | **52.9%** | **7,902** | **86.1%** | **4,567** | **28.45%** |
| 6a | Group 2: CALLED | 6,924 | 22.8% | 4,774 | 52.0% | 2,507 | 36.21% |
| 6b | Group 2: NOT CALLED | 9,126 | 30.1% | 3,128 | 34.1% | 2,060 | 22.57% |

* 91.5% / 91.3% of the existing writers are aligned to a roster territory; stages 3-4 hold 2,517 / 2,651 HCPs with 589 / 649 NBRx.
* Group 2 holds 54.5% / 52.9% of the HCPs and 85.8% / 86.1% of the NBRx, converting at 26.0% / 28.5% vs 4.3% / 4.6% for Group 1. Roster F2F calls in the plan: 18,386 / 18,393 on 466 / 467 territories.
* Within Group 2, CALLED HCPs convert at 34.8% / 36.2% vs 20.0% / 22.6% NOT CALLED; Group 1 has 1,846 / 2,191 HCPs CALLED without a recommendation (8.7% / 9.3% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the plan also recommends F2F calls to 1,437 (C27: 64 from stage 3, 1,373 from stage 4) / 1,450 (C28: 85 / 1,365) HCPs not on the roster (1,614 / 1,607 F2F calls): 558 / 591 NBRx, 352 / 362 with NBRx > 0. They are always NOT CALLED (0 / 0 flagged CALLED) and are not part of stages 5-6. Group 2 plus these = all-doctor Group 2: 17,500 / 17,500 HCPs, 7,568 / 8,493 NBRx.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **200,656** | **100.0%** | **1,884** | **100.0%** | **1,637** | **0.82%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 63,268 | 31.5% | 1,370 | 72.7% | 1,182 | 1.87% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 137,388 | 68.5% | 514 | 27.3% | 455 | 0.33% |
| 2 | Territory aligned (on a roster territory) | 55,066 | 27.4% | 1,234 | 65.5% | 1,070 | 1.94% |
| 3 | Territory not aligned (no territory found) | 2,226 | 1.1% | 24 | 1.3% | 18 | 0.81% |
| 4 | Territory not found in roster | 5,976 | 3.0% | 112 | 5.9% | 94 | 1.57% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 49,999 | 24.9% | 884 | 46.9% | 766 | 1.53% |
| 5a | Group 1: CALLED | 4,272 | 2.1% | 266 | 14.1% | 210 | 4.92% |
| 5b | Group 1: NOT CALLED | 45,727 | 22.8% | 618 | 32.8% | 556 | 1.22% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,067** | **2.5%** | **350** | **18.6%** | **304** | **6.00%** |
| 6a | Group 2: CALLED | 1,265 | 0.6% | 133 | 7.1% | 115 | 9.09% |
| 6b | Group 2: NOT CALLED | 3,802 | 1.9% | 217 | 11.5% | 189 | 4.97% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **201,084** | **100.0%** | **1,949** | **100.0%** | **1,682** | **0.84%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 59,981 | 29.8% | 1,380 | 70.8% | 1,168 | 1.95% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 141,103 | 70.2% | 569 | 29.2% | 514 | 0.36% |
| 2 | Territory aligned (on a roster territory) | 52,035 | 25.9% | 1,233 | 63.3% | 1,042 | 2.00% |
| 3 | Territory not aligned (no territory found) | 2,243 | 1.1% | 29 | 1.5% | 19 | 0.85% |
| 4 | Territory not found in roster | 5,703 | 2.8% | 118 | 6.1% | 107 | 1.88% |
| 5 | Group 1: aligned, 0 recommended F2F calls | 46,971 | 23.4% | 833 | 42.7% | 705 | 1.50% |
| 5a | Group 1: CALLED | 4,364 | 2.2% | 256 | 13.1% | 195 | 4.47% |
| 5b | Group 1: NOT CALLED | 42,607 | 21.2% | 577 | 29.6% | 510 | 1.20% |
| **6** | **Group 2: aligned, 1+ recommended F2F calls** | **5,064** | **2.5%** | **400** | **20.5%** | **337** | **6.65%** |
| 6a | Group 2: CALLED | 1,226 | 0.6% | 160 | 8.2% | 130 | 10.60% |
| 6b | Group 2: NOT CALLED | 3,838 | 1.9% | 240 | 12.3% | 207 | 5.39% |

* 68.5% / 70.2% of non-writers are below the 0.01 threshold and never reach alignment; they write 514 / 569 NBRx (27.3% / 29.2% of non-writer NBRx).
* 87.0% / 86.8% of the HCPs above the threshold are aligned to a roster territory; stages 3-4 hold 8,202 / 7,946 HCPs with 136 / 147 NBRx.
* Group 2 holds 2.5% / 2.5% of the HCPs and 18.6% / 20.5% of the NBRx, converting at 6.0% / 6.7% vs 1.5% / 1.5% for Group 1. Roster F2F calls in the plan: 5,137 / 5,137 on 467 / 467 territories.
* Within Group 2, CALLED HCPs convert at 9.1% / 10.6% vs 5.0% / 5.4% NOT CALLED; Group 1 has 4,272 / 4,364 HCPs CALLED without a recommendation (4.9% / 4.5% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the new-writer plan has no NOT_IN_ROSTER rows, but the backtest table `call_metric_backtest_new_writers_full_universe_per_hcp` also puts 665 / 758 non-writers not on the roster in Group 2 (IN_ROSTER = 0, 665 / 758 F2F calls): 46 / 60 NBRx, 32 / 49 with NBRx > 0, 0 / 0 flagged CALLED. They are not part of stages 5-6. Stage 6 plus these = backtest Group 2: 5,732 / 5,822 HCPs, 396 / 460 NBRx.

## 3. Reconciliation with the results md

| Item | C27 | C28 |
|---|---|---|
| Existing writers, Group 2 roster HCPs / NBRx (stage 6) | 16,063 / 7,010 | 16,050 / 7,902 |
| Existing writers, Group 2 all doctors (stage 6 + missing-from-roster) | 17,500 / 7,568 | 17,500 / 8,493 |
| New writers, Group 2 roster HCPs / NBRx (stage 6) | 5,067 / 350 | 5,064 / 400 |
| New writers, backtest Group 2 (stage 6 + 665 / 758 off-roster) | 5,732 / 396 | 5,822 / 460 |

The existing-writer roster-only and all-doctor Group 2 rows match `f2f_optimization_results_nba_3_0_iter2.md` and so does the new-writer backtest Group 2 row. The funnel counts PROVIDER_IDs and the results md counts BH_IDs; no aligned PROVIDER_ID maps to two BH_IDs (checked).

## Notes and limits

* CALLED counts any Kerendia F2F call in the prediction month; Group 1 / Group 2 = recommended F2F calls in the plan, not actions taken.
* Source tier 4 (pipeline Delta outputs). One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the channel.
* The 3.0 non-writer universe is about 200K PROVIDER_IDs vs about 265K in 3.1, so new-writer stages are not like-for-like with the 3.1 funnels.
