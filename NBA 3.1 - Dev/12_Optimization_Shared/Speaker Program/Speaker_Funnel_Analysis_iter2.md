# Speaker program funnel analysis, NBA 3.1 iteration 2: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter10.md`, on the core roster. Funnel from the HCP universe in `counterfactuals_w_hcp_value`, through territory alignment (`03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.1 Speaker programs optimization (job 995194408809754), run 1002183509156771 (SUCCESS) |
| Model | NBA 3.1 lgb_tweedie_round_B (iteration_5_2238) |
| Folder (existing writers) | `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter2/<c27, c28>/` |
| Folder (new-writer plan and alignment) | `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27, c28>/` |
| Roster | Core roster; rows with TERR_ID NOT_IN_ROSTER are recommendations for doctors missing from the roster |
| Existing writers | 5,000 fixed top rows + 9,200 optimizer invitations = 14,200, 13,000-14,200 Group 2 doctors, at most 28 Medium invitations per roster territory, captured objective |
| New writers | optimizer, budget 14,000; plan reused from best_v1 (NW_PLAN_SUFFIX best_v1) |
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
| 5. Group 1 | Aligned HCPs with 0 recommended invitations on roster territories |
| 6. Group 2 | Aligned HCPs with 1 or more recommended invitations on a roster territory |
| 5a / 6a ATTENDED, 5b / 6b NOT ATTENDED | Whether the HCP actually attended a Kerendia speaker program in the prediction month (`CALL_FLAG` Called in the backtest per-HCP tables of this run, joined by BH_ID; every aligned HCP has a flag). 5a + 5b = 5 and 6a + 6b = 6 |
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
| 5 | Group 1: aligned, 0 recommended invitations | 14,314 | 48.6% | 781 | 9.6% | 692 | 4.83% |
| 5a | Group 1: ATTENDED | 6 | 0.0% | 2 | 0.0% | 2 | 33.33% |
| 5b | Group 1: NOT ATTENDED | 14,308 | 48.5% | 779 | 9.5% | 690 | 4.82% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **12,640** | **42.9%** | **6,791** | **83.2%** | **3,959** | **31.32%** |
| 6a | Group 2: ATTENDED | 23 | 0.1% | 49 | 0.6% | 14 | 60.87% |
| 6b | Group 2: NOT ATTENDED | 12,617 | 42.8% | 6,742 | 82.6% | 3,945 | 31.27% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on a roster territory) | 27,696 | 91.2% | 8,424 | 92.9% | 5,061 | 18.27% |
| 3 | Territory not aligned (no territory found) | 379 | 1.2% | 15 | 0.2% | 13 | 3.43% |
| 4 | Territory not found in roster | 2,279 | 7.5% | 630 | 6.9% | 389 | 17.07% |
| 5 | Group 1: aligned, 0 recommended invitations | 15,046 | 49.6% | 924 | 10.2% | 816 | 5.42% |
| 5a | Group 1: ATTENDED | 34 | 0.1% | 1 | 0.0% | 1 | 2.94% |
| 5b | Group 1: NOT ATTENDED | 15,012 | 49.5% | 923 | 10.2% | 815 | 5.43% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **12,650** | **41.7%** | **7,500** | **82.7%** | **4,245** | **33.56%** |
| 6a | Group 2: ATTENDED | 61 | 0.2% | 43 | 0.5% | 25 | 40.98% |
| 6b | Group 2: NOT ATTENDED | 12,589 | 41.5% | 7,457 | 82.2% | 4,220 | 33.52% |

* 91.5% / 91.2% of the existing writers are aligned to a roster territory; stages 3-4 hold 2,517 / 2,658 HCPs with 590 / 645 NBRx.
* Group 2 holds 42.9% / 41.7% of the HCPs and 83.2% / 82.7% of the NBRx, converting at 31.3% / 33.6% vs 4.8% / 5.4% for Group 1. Roster invitations in the plan: 13,059 / 13,072 on 467 / 466 territories.
* Within Group 2, ATTENDED HCPs convert at 60.9% / 41.0% vs 31.3% / 33.5% NOT ATTENDED; Group 1 has 6 / 34 HCPs ATTENDED without a recommendation (33.3% / 2.9% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the plan also recommends invitations to 1,141 (C27: 14 from stage 3, 1,127 from stage 4) / 1,128 (C28: 17 / 1,111) HCPs not on the roster (1,141 / 1,128 invitations): 547 / 580 NBRx, 340 / 345 with NBRx > 0. They are always NOT ATTENDED (0 / 0 flagged ATTENDED) and are not part of stages 5-6. Group 2 plus these = all-doctor Group 2: 13,781 / 13,778 HCPs, 7,338 / 8,080 NBRx.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 74,309 | 28.0% | 1,911 | 81.9% | 1,654 | 2.23% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 190,946 | 72.0% | 422 | 18.1% | 404 | 0.21% |
| 2 | Territory aligned (on a roster territory) | 66,264 | 25.0% | 1,700 | 72.9% | 1,470 | 2.22% |
| 3 | Territory not aligned (no territory found) | 1,234 | 0.5% | 54 | 2.3% | 51 | 4.13% |
| 4 | Territory not found in roster | 6,811 | 2.6% | 157 | 6.7% | 133 | 1.95% |
| 5 | Group 1: aligned, 0 recommended invitations | 53,012 | 20.0% | 784 | 33.6% | 716 | 1.35% |
| 5a | Group 1: ATTENDED | 46 | 0.0% | 2 | 0.1% | 2 | 4.35% |
| 5b | Group 1: NOT ATTENDED | 52,966 | 20.0% | 782 | 33.5% | 714 | 1.35% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **13,252** | **5.0%** | **916** | **39.3%** | **754** | **5.69%** |
| 6a | Group 2: ATTENDED | 21 | 0.0% | 11 | 0.5% | 6 | 28.57% |
| 6b | Group 2: NOT ATTENDED | 13,231 | 5.0% | 905 | 38.8% | 748 | 5.65% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 77,332 | 29.3% | 1,833 | 83.7% | 1,561 | 2.02% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 187,040 | 70.7% | 356 | 16.3% | 331 | 0.18% |
| 2 | Territory aligned (on a roster territory) | 69,084 | 26.1% | 1,646 | 75.2% | 1,396 | 2.02% |
| 3 | Territory not aligned (no territory found) | 1,232 | 0.5% | 40 | 1.8% | 32 | 2.60% |
| 4 | Territory not found in roster | 7,016 | 2.7% | 147 | 6.7% | 133 | 1.90% |
| 5 | Group 1: aligned, 0 recommended invitations | 55,268 | 20.9% | 733 | 33.5% | 660 | 1.19% |
| 5a | Group 1: ATTENDED | 77 | 0.0% | 2 | 0.1% | 2 | 2.60% |
| 5b | Group 1: NOT ATTENDED | 55,191 | 20.9% | 731 | 33.4% | 658 | 1.19% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **13,816** | **5.2%** | **913** | **41.7%** | **736** | **5.33%** |
| 6a | Group 2: ATTENDED | 50 | 0.0% | 6 | 0.3% | 5 | 10.00% |
| 6b | Group 2: NOT ATTENDED | 13,766 | 5.2% | 907 | 41.4% | 731 | 5.31% |

* 72.0% / 70.7% of non-writers are below the 0.01 threshold and never reach alignment; they write 422 / 356 NBRx (18.1% / 16.3% of non-writer NBRx).
* 89.2% / 89.3% of the HCPs above the threshold are aligned to a roster territory; stages 3-4 hold 8,045 / 8,248 HCPs with 211 / 187 NBRx.
* Group 2 holds 5.0% / 5.2% of the HCPs and 39.3% / 41.7% of the NBRx, converting at 5.7% / 5.3% vs 1.4% / 1.2% for Group 1. Roster invitations in the plan: 13,252 / 13,816 on 466 / 466 territories.
* Within Group 2, ATTENDED HCPs convert at 28.6% / 10.0% vs 5.7% / 5.3% NOT ATTENDED; Group 1 has 46 / 77 HCPs ATTENDED without a recommendation (4.3% / 2.6% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the new-writer plan has no NOT_IN_ROSTER rows, but the backtest table `call_metric_backtest_new_writers_full_universe_per_hcp` also puts 748 / 184 non-writers not on the roster in Group 2 (IN_ROSTER = 0, 748 / 184 invitations): 66 / 20 NBRx, 54 / 17 with NBRx > 0, 0 / 0 flagged ATTENDED. They are not part of stages 5-6. Stage 6 plus these = backtest Group 2: 14,000 / 14,000 HCPs, 982 / 933 NBRx.

## 3. Reconciliation with the results md

| Item | C27 | C28 |
|---|---|---|
| Existing writers, Group 2 roster HCPs / NBRx (stage 6) | 12,640 / 6,791 | 12,650 / 7,500 |
| Existing writers, Group 2 all doctors (stage 6 + missing-from-roster) | 13,781 / 7,338 | 13,778 / 8,080 |
| New writers, Group 2 roster HCPs / NBRx (stage 6) | 13,252 / 916 | 13,816 / 913 |
| New writers, backtest Group 2 (stage 6 + 748 / 184 off-roster) | 14,000 / 982 | 14,000 / 933 |

The existing-writer roster-only and all-doctor Group 2 rows match `speaker_programs_optimization_results_iter2.md` and so does the new-writer backtest Group 2 row. The funnel counts PROVIDER_IDs and the results md counts BH_IDs; no aligned PROVIDER_ID maps to two BH_IDs (checked).

## Notes and limits

* ATTENDED counts any Kerendia speaker program attendance in the prediction month; Group 1 / Group 2 = recommended invitations in the plan, not actions taken.
* Source tier 4 (pipeline Delta outputs). One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the channel.
