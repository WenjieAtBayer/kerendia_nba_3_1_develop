# HQ email funnel analysis, NBA 3.1 iteration 2: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter10.md`, on the core roster. Funnel from the HCP universe in `counterfactuals_w_hcp_value`, through territory alignment (`03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.1 HQ email optimization (job 484870218088653), run 368837274955966 (SUCCESS) |
| Model | NBA 3.1 lgb_tweedie_round_B (iteration_5_2238) |
| Folder (existing writers) | `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter2/<c27, c28>/` |
| Folder (new-writer plan and alignment) | `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27, c28>/` |
| Roster | Core roster; rows with TERR_ID NOT_IN_ROSTER are recommendations for doctors missing from the roster |
| Existing writers | 5,000 fixed top rows + 20,000 optimizer emails = 25,000, 22,000-23,300 Group 2 doctors, at most 60 Medium emails per roster territory, captured objective |
| New writers | top_pred, 11 per territory, budget 10,000; plan reused from best_v1 (NW_PLAN_SUFFIX best_v1) |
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
| 5. Group 1 | Aligned HCPs with 0 recommended emails on roster territories |
| 6. Group 2 | Aligned HCPs with 1 or more recommended emails on a roster territory |
| 5a / 6a EMAILED, 5b / 6b NOT EMAILED | Whether the HCP actually received an HQ email in the prediction month (`CALL_FLAG` Called in the backtest per-HCP tables of this run, joined by BH_ID; every aligned HCP has a flag). 5a + 5b = 5 and 6a + 6b = 6 |
| Checks | Existing writers: 2 + 3 + 4 = 1. New writers: 2 + 3 + 4 = 1a. Both: 5 + 6 = 2. All exact for HCPs, NBRx and writers in both cohorts (checked) |

Percent columns are shares of the universe (stage 1).

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a roster territory) | 26,954 | 91.5% | 7,572 | 92.8% | 4,651 | 17.26% |
| 3 | Territory not aligned (no territory found) | 309 | 1.0% | 5 | 0.1% | 5 | 1.62% |
| 4 | Territory not found in roster | 2,208 | 7.5% | 585 | 7.2% | 375 | 16.98% |
| 5 | Group 1: aligned, 0 recommended emails | 5,546 | 18.8% | 104 | 1.3% | 99 | 1.79% |
| 5a | Group 1: EMAILED | 2,025 | 6.9% | 40 | 0.5% | 38 | 1.88% |
| 5b | Group 1: NOT EMAILED | 3,521 | 11.9% | 64 | 0.8% | 61 | 1.73% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **21,408** | **72.6%** | **7,468** | **91.5%** | **4,552** | **21.26%** |
| 6a | Group 2: EMAILED | 10,637 | 36.1% | 3,825 | 46.9% | 2,316 | 21.77% |
| 6b | Group 2: NOT EMAILED | 10,771 | 36.5% | 3,643 | 44.6% | 2,236 | 20.76% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on a roster territory) | 27,696 | 91.2% | 8,424 | 92.9% | 5,061 | 18.27% |
| 3 | Territory not aligned (no territory found) | 379 | 1.2% | 15 | 0.2% | 13 | 3.43% |
| 4 | Territory not found in roster | 2,279 | 7.5% | 630 | 6.9% | 389 | 17.07% |
| 5 | Group 1: aligned, 0 recommended emails | 6,300 | 20.8% | 139 | 1.5% | 123 | 1.95% |
| 5a | Group 1: EMAILED | 3,516 | 11.6% | 79 | 0.9% | 72 | 2.05% |
| 5b | Group 1: NOT EMAILED | 2,784 | 9.2% | 60 | 0.7% | 51 | 1.83% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **21,396** | **70.5%** | **8,285** | **91.4%** | **4,938** | **23.08%** |
| 6a | Group 2: EMAILED | 12,760 | 42.0% | 5,172 | 57.0% | 3,001 | 23.52% |
| 6b | Group 2: NOT EMAILED | 8,636 | 28.5% | 3,113 | 34.3% | 1,937 | 22.43% |

* 91.5% / 91.2% of the existing writers are aligned to a roster territory; stages 3-4 hold 2,517 / 2,658 HCPs with 590 / 645 NBRx.
* Group 2 holds 72.6% / 70.5% of the HCPs and 91.5% / 91.4% of the NBRx, converting at 21.3% / 23.1% vs 1.8% / 2.0% for Group 1. Roster emails in the plan: 23,040 / 22,978 on 467 / 467 territories.
* Within Group 2, EMAILED HCPs convert at 21.8% / 23.5% vs 20.8% / 22.4% NOT EMAILED; Group 1 has 2,025 / 3,516 HCPs EMAILED without a recommendation (1.9% / 2.0% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the plan also recommends emails to 1,892 (C27: 97 from stage 3, 1,795 from stage 4) / 1,904 (C28: 104 / 1,800) HCPs not on the roster (1,960 / 2,022 emails): 584 / 632 NBRx, 375 / 390 with NBRx > 0. They are always NOT EMAILED (0 / 0 flagged EMAILED) and are not part of stages 5-6. Group 2 plus these = all-doctor Group 2: 23,300 / 23,300 HCPs, 8,052 / 8,917 NBRx.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 40,999 | 15.5% | 1,591 | 68.2% | 1,352 | 3.30% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 224,256 | 84.5% | 742 | 31.8% | 706 | 0.31% |
| 2 | Territory aligned (on a roster territory) | 36,664 | 13.8% | 1,431 | 61.3% | 1,217 | 3.32% |
| 3 | Territory not aligned (no territory found) | 522 | 0.2% | 35 | 1.5% | 32 | 6.13% |
| 4 | Territory not found in roster | 3,813 | 1.4% | 125 | 5.4% | 103 | 2.70% |
| 5 | Group 1: aligned, 0 recommended emails | 31,599 | 11.9% | 875 | 37.5% | 769 | 2.43% |
| 5a | Group 1: EMAILED | 12,683 | 4.8% | 350 | 15.0% | 306 | 2.41% |
| 5b | Group 1: NOT EMAILED | 18,916 | 7.1% | 525 | 22.5% | 463 | 2.45% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **5,065** | **1.9%** | **556** | **23.8%** | **448** | **8.85%** |
| 6a | Group 2: EMAILED | 2,186 | 0.8% | 246 | 10.5% | 196 | 8.97% |
| 6b | Group 2: NOT EMAILED | 2,879 | 1.1% | 310 | 13.3% | 252 | 8.75% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 41,876 | 15.8% | 1,574 | 71.9% | 1,316 | 3.14% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 222,496 | 84.2% | 615 | 28.1% | 576 | 0.26% |
| 2 | Territory aligned (on a roster territory) | 37,519 | 14.2% | 1,422 | 65.0% | 1,182 | 3.15% |
| 3 | Territory not aligned (no territory found) | 525 | 0.2% | 28 | 1.3% | 22 | 4.19% |
| 4 | Territory not found in roster | 3,832 | 1.4% | 124 | 5.7% | 112 | 2.92% |
| 5 | Group 1: aligned, 0 recommended emails | 32,454 | 12.3% | 894 | 40.8% | 758 | 2.34% |
| 5a | Group 1: EMAILED | 15,366 | 5.8% | 432 | 19.7% | 366 | 2.38% |
| 5b | Group 1: NOT EMAILED | 17,088 | 6.5% | 462 | 21.1% | 392 | 2.29% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **5,065** | **1.9%** | **528** | **24.1%** | **424** | **8.37%** |
| 6a | Group 2: EMAILED | 2,682 | 1.0% | 289 | 13.2% | 226 | 8.43% |
| 6b | Group 2: NOT EMAILED | 2,383 | 0.9% | 239 | 10.9% | 198 | 8.31% |

* 84.5% / 84.2% of non-writers are below the 0.01 threshold and never reach alignment; they write 742 / 615 NBRx (31.8% / 28.1% of non-writer NBRx).
* 89.4% / 89.6% of the HCPs above the threshold are aligned to a roster territory; stages 3-4 hold 4,335 / 4,357 HCPs with 160 / 152 NBRx.
* Group 2 holds 1.9% / 1.9% of the HCPs and 23.8% / 24.1% of the NBRx, converting at 8.8% / 8.4% vs 2.4% / 2.3% for Group 1. Roster emails in the plan: 5,137 / 5,137 on 467 / 467 territories.
* Within Group 2, EMAILED HCPs convert at 9.0% / 8.4% vs 8.8% / 8.3% NOT EMAILED; Group 1 has 12,683 / 15,366 HCPs EMAILED without a recommendation (2.4% / 2.4% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the new-writer plan has no NOT_IN_ROSTER rows, but the backtest table `call_metric_backtest_new_writers_full_universe_per_hcp` also puts 574 / 546 non-writers not on the roster in Group 2 (IN_ROSTER = 0, 574 / 546 emails): 59 / 53 NBRx, 46 / 45 with NBRx > 0, 0 / 0 flagged EMAILED. They are not part of stages 5-6. Stage 6 plus these = backtest Group 2: 5,639 / 5,611 HCPs, 615 / 581 NBRx.

## 3. Reconciliation with the results md

| Item | C27 | C28 |
|---|---|---|
| Existing writers, Group 2 roster HCPs / NBRx (stage 6) | 21,408 / 7,468 | 21,396 / 8,285 |
| Existing writers, Group 2 all doctors (stage 6 + missing-from-roster) | 23,300 / 8,052 | 23,300 / 8,917 |
| New writers, Group 2 roster HCPs / NBRx (stage 6) | 5,065 / 556 | 5,065 / 528 |
| New writers, backtest Group 2 (stage 6 + 574 / 546 off-roster) | 5,639 / 615 | 5,611 / 581 |

The existing-writer roster-only and all-doctor Group 2 rows match `hq_email_optimization_results_iter2.md` and so does the new-writer backtest Group 2 row. The funnel counts PROVIDER_IDs and the results md counts BH_IDs; no aligned PROVIDER_ID maps to two BH_IDs (checked).

## Notes and limits

* EMAILED counts any Kerendia HQ email in the prediction month; Group 1 / Group 2 = recommended emails in the plan, not actions taken.
* Source tier 4 (pipeline Delta outputs). One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the channel.
