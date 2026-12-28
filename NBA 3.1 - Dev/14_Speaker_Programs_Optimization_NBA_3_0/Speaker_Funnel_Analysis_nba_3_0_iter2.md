# Speaker program funnel analysis, NBA 3.0 iteration 2: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter10.md`, on the core roster. Funnel from the HCP universe in `counterfactuals_w_hcp_value`, through territory alignment (`03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.0 Speaker programs optimization (job 576894356004848), run 752434585347664 (SUCCESS) |
| Model | NBA 3.0 lgb_tweedie_f583 |
| Folder (existing writers) | `.../speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<c27, c28>/` |
| Folder (new-writer plan and alignment) | `.../speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27, c28>/` |
| Roster | Core roster; rows with TERR_ID NOT_IN_ROSTER are recommendations for doctors missing from the roster |
| Existing writers | 5,000 fixed top rows + 9,200 optimizer invitations = 14,200, 13,000-14,200 Group 2 doctors, at most 28 Medium invitations per roster territory, captured objective (3.1 iteration 2 rules) |
| New writers | optimizer, budget 14,000; plan reused from best_v1_tv (NW_PLAN_SUFFIX best_v1_tv) |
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
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,166** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a roster territory) | 26,954 | 91.5% | 7,577 | 92.8% | 4,651 | 17.26% |
| 3 | Territory not aligned (no territory found) | 309 | 1.0% | 5 | 0.1% | 5 | 1.62% |
| 4 | Territory not found in roster | 2,208 | 7.5% | 584 | 7.2% | 375 | 16.98% |
| 5 | Group 1: aligned, 0 recommended invitations | 14,284 | 48.5% | 996 | 12.2% | 801 | 5.61% |
| 5a | Group 1: ATTENDED | 6 | 0.0% | 3 | 0.0% | 3 | 50.00% |
| 5b | Group 1: NOT ATTENDED | 14,278 | 48.4% | 993 | 12.2% | 798 | 5.59% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **12,670** | **43.0%** | **6,581** | **80.6%** | **3,850** | **30.39%** |
| 6a | Group 2: ATTENDED | 23 | 0.1% | 48 | 0.6% | 13 | 56.52% |
| 6b | Group 2: NOT ATTENDED | 12,647 | 42.9% | 6,533 | 80.0% | 3,837 | 30.34% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,328** | **100.0%** | **9,175** | **100.0%** | **5,507** | **18.16%** |
| 2 | Territory aligned (on a roster territory) | 27,677 | 91.3% | 8,526 | 92.9% | 5,100 | 18.43% |
| 3 | Territory not aligned (no territory found) | 375 | 1.2% | 14 | 0.2% | 13 | 3.47% |
| 4 | Territory not found in roster | 2,276 | 7.5% | 635 | 6.9% | 394 | 17.31% |
| 5 | Group 1: aligned, 0 recommended invitations | 15,000 | 49.5% | 1,076 | 11.7% | 918 | 6.12% |
| 5a | Group 1: ATTENDED | 34 | 0.1% | 5 | 0.1% | 5 | 14.71% |
| 5b | Group 1: NOT ATTENDED | 14,966 | 49.3% | 1,071 | 11.7% | 913 | 6.10% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **12,677** | **41.8%** | **7,450** | **81.2%** | **4,182** | **32.99%** |
| 6a | Group 2: ATTENDED | 60 | 0.2% | 40 | 0.4% | 22 | 36.67% |
| 6b | Group 2: NOT ATTENDED | 12,617 | 41.6% | 7,410 | 80.8% | 4,160 | 32.97% |

* 91.5% / 91.3% of the existing writers are aligned to a roster territory; stages 3-4 hold 2,517 / 2,651 HCPs with 589 / 649 NBRx.
* Group 2 holds 43.0% / 41.8% of the HCPs and 80.6% / 81.2% of the NBRx, converting at 30.4% / 33.0% vs 5.6% / 6.1% for Group 1. Roster invitations in the plan: 13,060 / 13,068 on 466 / 467 territories.
* Within Group 2, ATTENDED HCPs convert at 56.5% / 36.7% vs 30.3% / 33.0% NOT ATTENDED; Group 1 has 6 / 34 HCPs ATTENDED without a recommendation (50.0% / 14.7% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the plan also recommends invitations to 1,140 (C27: 30 from stage 3, 1,110 from stage 4) / 1,132 (C28: 30 / 1,102) HCPs not on the roster (1,140 / 1,132 invitations): 535 / 560 NBRx, 333 / 337 with NBRx > 0. They are always NOT ATTENDED (0 / 0 flagged ATTENDED) and are not part of stages 5-6. Group 2 plus these = all-doctor Group 2: 13,810 / 13,809 HCPs, 7,116 / 8,010 NBRx.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **200,656** | **100.0%** | **1,884** | **100.0%** | **1,637** | **0.82%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 18,663 | 9.3% | 835 | 44.3% | 714 | 3.83% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 181,993 | 90.7% | 1,049 | 55.7% | 923 | 0.51% |
| 2 | Territory aligned (on a roster territory) | 16,474 | 8.2% | 755 | 40.1% | 651 | 3.95% |
| 3 | Territory not aligned (no territory found) | 438 | 0.2% | 14 | 0.7% | 9 | 2.05% |
| 4 | Territory not found in roster | 1,751 | 0.9% | 66 | 3.5% | 54 | 3.08% |
| 5 | Group 1: aligned, 0 recommended invitations | 13,180 | 6.6% | 530 | 28.1% | 461 | 3.50% |
| 5a | Group 1: ATTENDED | 10 | 0.0% | 2 | 0.1% | 2 | 20.00% |
| 5b | Group 1: NOT ATTENDED | 13,170 | 6.6% | 528 | 28.0% | 459 | 3.49% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **3,294** | **1.6%** | **225** | **11.9%** | **190** | **5.77%** |
| 6a | Group 2: ATTENDED | 4 | 0.0% | 0 | 0.0% | 0 | 0.00% |
| 6b | Group 2: NOT ATTENDED | 3,290 | 1.6% | 225 | 11.9% | 190 | 5.78% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **201,084** | **100.0%** | **1,949** | **100.0%** | **1,682** | **0.84%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 17,672 | 8.8% | 859 | 44.1% | 722 | 4.09% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 183,412 | 91.2% | 1,090 | 55.9% | 960 | 0.52% |
| 2 | Territory aligned (on a roster territory) | 15,567 | 7.7% | 762 | 39.1% | 641 | 4.12% |
| 3 | Territory not aligned (no territory found) | 453 | 0.2% | 21 | 1.1% | 11 | 2.43% |
| 4 | Territory not found in roster | 1,652 | 0.8% | 76 | 3.9% | 70 | 4.24% |
| 5 | Group 1: aligned, 0 recommended invitations | 12,454 | 6.2% | 538 | 27.6% | 459 | 3.69% |
| 5a | Group 1: ATTENDED | 28 | 0.0% | 5 | 0.3% | 5 | 17.86% |
| 5b | Group 1: NOT ATTENDED | 12,426 | 6.2% | 533 | 27.3% | 454 | 3.65% |
| **6** | **Group 2: aligned, 1+ recommended invitations** | **3,113** | **1.5%** | **224** | **11.5%** | **182** | **5.85%** |
| 6a | Group 2: ATTENDED | 6 | 0.0% | 0 | 0.0% | 0 | 0.00% |
| 6b | Group 2: NOT ATTENDED | 3,107 | 1.5% | 224 | 11.5% | 182 | 5.86% |

* 90.7% / 91.2% of non-writers are below the 0.01 threshold and never reach alignment; they write 1,049 / 1,090 NBRx (55.7% / 55.9% of non-writer NBRx).
* 88.3% / 88.1% of the HCPs above the threshold are aligned to a roster territory; stages 3-4 hold 2,189 / 2,105 HCPs with 80 / 97 NBRx.
* Group 2 holds 1.6% / 1.5% of the HCPs and 11.9% / 11.5% of the NBRx, converting at 5.8% / 5.8% vs 3.5% / 3.7% for Group 1. Roster invitations in the plan: 3,294 / 3,113 on 457 / 456 territories.
* Within Group 2, ATTENDED HCPs convert at 0.0% / 0.0% vs 5.8% / 5.9% NOT ATTENDED; Group 1 has 10 / 28 HCPs ATTENDED without a recommendation (20.0% / 17.9% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the new-writer plan has no NOT_IN_ROSTER rows, but the backtest table `call_metric_backtest_new_writers_full_universe_per_hcp` also puts 659 / 664 non-writers not on the roster in Group 2 (IN_ROSTER = 0, 659 / 664 invitations): 56 / 61 NBRx, 41 / 48 with NBRx > 0, 0 / 0 flagged ATTENDED. They are not part of stages 5-6. Stage 6 plus these = backtest Group 2: 3,953 / 3,777 HCPs, 281 / 285 NBRx.

## 3. Reconciliation with the results md

| Item | C27 | C28 |
|---|---|---|
| Existing writers, Group 2 roster HCPs / NBRx (stage 6) | 12,670 / 6,581 | 12,677 / 7,450 |
| Existing writers, Group 2 all doctors (stage 6 + missing-from-roster) | 13,810 / 7,116 | 13,809 / 8,010 |
| New writers, Group 2 roster HCPs / NBRx (stage 6) | 3,294 / 225 | 3,113 / 224 |
| New writers, backtest Group 2 (stage 6 + 659 / 664 off-roster) | 3,953 / 281 | 3,777 / 285 |

The existing-writer roster-only and all-doctor Group 2 rows match `speaker_programs_optimization_results_nba_3_0_iter2.md` and so does the new-writer backtest Group 2 row. The funnel counts PROVIDER_IDs and the results md counts BH_IDs; no aligned PROVIDER_ID maps to two BH_IDs (checked).

## Notes and limits

* ATTENDED counts any Kerendia speaker program attendance in the prediction month; Group 1 / Group 2 = recommended invitations in the plan, not actions taken.
* Source tier 4 (pipeline Delta outputs). One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the channel.
* The 3.0 non-writer universe is about 200K PROVIDER_IDs vs about 265K in 3.1, so new-writer stages are not like-for-like with the 3.1 funnels.
