# HQ email funnel analysis, NBA 3.0 iteration 2: existing writers and new writers (C27, C28)

*Written:* 22 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter10.md`, on the core roster. Funnel from the HCP universe in `counterfactuals_w_hcp_value`, through territory alignment (`03_01` / `04_01`), to the optimizer plan (`03_02` / `04_02`). Existing writers and new writers (non-writers) are shown separately, one funnel per cohort (C27 = Sep 2026 prediction month, C28 = Oct 2026).

Each stage shows the number of HCPs, their **actual NBRx in the prediction month (C2x)** and the number of HCPs with **NBRx > 0** in C2x (conversion rate = HCPs with NBRx > 0 / HCPs).

## Source and run

| Item | Value |
|---|---|
| Job / run | NBA 3.0 HQ email optimization (job 880161805935260), run 1115914165107328 (SUCCESS) |
| Model | NBA 3.0 lgb_tweedie_f583 |
| Folder (existing writers) | `.../hq_email_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<c27, c28>/` |
| Folder (new-writer plan and alignment) | `.../hq_email_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv/<c27, c28>/` |
| Roster | Core roster; rows with TERR_ID NOT_IN_ROSTER are recommendations for doctors missing from the roster |
| Existing writers | 5,000 fixed top rows + 20,000 optimizer emails = 25,000, 22,000-23,300 Group 2 doctors, at most 60 Medium emails per roster territory, captured objective (3.1 iteration 2 rules) |
| New writers | top_pred, 11 per territory, budget 10,000; plan reused from best_v1_tv (NW_PLAN_SUFFIX best_v1_tv) |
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
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,166** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on a roster territory) | 26,954 | 91.5% | 7,577 | 92.8% | 4,651 | 17.26% |
| 3 | Territory not aligned (no territory found) | 309 | 1.0% | 5 | 0.1% | 5 | 1.62% |
| 4 | Territory not found in roster | 2,208 | 7.5% | 584 | 7.2% | 375 | 16.98% |
| 5 | Group 1: aligned, 0 recommended emails | 5,583 | 18.9% | 177 | 2.2% | 156 | 2.79% |
| 5a | Group 1: EMAILED | 2,093 | 7.1% | 58 | 0.7% | 53 | 2.53% |
| 5b | Group 1: NOT EMAILED | 3,490 | 11.8% | 119 | 1.5% | 103 | 2.95% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **21,371** | **72.5%** | **7,400** | **90.6%** | **4,495** | **21.03%** |
| 6a | Group 2: EMAILED | 10,569 | 35.9% | 3,811 | 46.7% | 2,302 | 21.78% |
| 6b | Group 2: NOT EMAILED | 10,802 | 36.7% | 3,589 | 44.0% | 2,193 | 20.30% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,328** | **100.0%** | **9,175** | **100.0%** | **5,507** | **18.16%** |
| 2 | Territory aligned (on a roster territory) | 27,677 | 91.3% | 8,526 | 92.9% | 5,100 | 18.43% |
| 3 | Territory not aligned (no territory found) | 375 | 1.2% | 14 | 0.2% | 13 | 3.47% |
| 4 | Territory not found in roster | 2,276 | 7.5% | 635 | 6.9% | 394 | 17.31% |
| 5 | Group 1: aligned, 0 recommended emails | 6,357 | 21.0% | 204 | 2.2% | 175 | 2.75% |
| 5a | Group 1: EMAILED | 3,564 | 11.8% | 108 | 1.2% | 95 | 2.67% |
| 5b | Group 1: NOT EMAILED | 2,793 | 9.2% | 96 | 1.0% | 80 | 2.86% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **21,320** | **70.3%** | **8,322** | **90.7%** | **4,925** | **23.10%** |
| 6a | Group 2: EMAILED | 12,712 | 41.9% | 5,208 | 56.8% | 2,998 | 23.58% |
| 6b | Group 2: NOT EMAILED | 8,608 | 28.4% | 3,114 | 33.9% | 1,927 | 22.39% |

* 91.5% / 91.3% of the existing writers are aligned to a roster territory; stages 3-4 hold 2,517 / 2,651 HCPs with 589 / 649 NBRx.
* Group 2 holds 72.5% / 70.3% of the HCPs and 90.6% / 90.7% of the NBRx, converting at 21.0% / 23.1% vs 2.8% / 2.8% for Group 1. Roster emails in the plan: 22,951 / 22,891 on 467 / 467 territories.
* Within Group 2, EMAILED HCPs convert at 21.8% / 23.6% vs 20.3% / 22.4% NOT EMAILED; Group 1 has 2,093 / 3,564 HCPs EMAILED without a recommendation (2.5% / 2.7% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the plan also recommends emails to 1,929 (C27: 126 from stage 3, 1,803 from stage 4) / 1,980 (C28: 149 / 1,831) HCPs not on the roster (2,049 / 2,109 emails): 580 / 638 NBRx, 371 / 396 with NBRx > 0. They are always NOT EMAILED (0 / 0 flagged EMAILED) and are not part of stages 5-6. Group 2 plus these = all-doctor Group 2: 23,300 / 23,300 HCPs, 7,980 / 8,960 NBRx.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **200,656** | **100.0%** | **1,884** | **100.0%** | **1,637** | **0.82%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 13,834 | 6.9% | 746 | 39.6% | 631 | 4.56% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 186,822 | 93.1% | 1,138 | 60.4% | 1,006 | 0.54% |
| 2 | Territory aligned (on a roster territory) | 12,212 | 6.1% | 669 | 35.5% | 571 | 4.68% |
| 3 | Territory not aligned (no territory found) | 315 | 0.2% | 13 | 0.7% | 8 | 2.54% |
| 4 | Territory not found in roster | 1,307 | 0.7% | 64 | 3.4% | 52 | 3.98% |
| 5 | Group 1: aligned, 0 recommended emails | 7,224 | 3.6% | 289 | 15.3% | 248 | 3.43% |
| 5a | Group 1: EMAILED | 3,055 | 1.5% | 141 | 7.5% | 113 | 3.70% |
| 5b | Group 1: NOT EMAILED | 4,169 | 2.1% | 148 | 7.9% | 135 | 3.24% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **4,988** | **2.5%** | **380** | **20.2%** | **323** | **6.48%** |
| 6a | Group 2: EMAILED | 2,210 | 1.1% | 169 | 9.0% | 146 | 6.61% |
| 6b | Group 2: NOT EMAILED | 2,778 | 1.4% | 211 | 11.2% | 177 | 6.37% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **201,084** | **100.0%** | **1,949** | **100.0%** | **1,682** | **0.84%** |
| 1a | Predicted NBRx > 0.01 (04_01 threshold; enters territory alignment) | 13,042 | 6.5% | 747 | 38.3% | 621 | 4.76% |
| 1b | Predicted NBRx <= 0.01 (dropped before alignment) | 188,042 | 93.5% | 1,202 | 61.7% | 1,061 | 0.56% |
| 2 | Territory aligned (on a roster territory) | 11,456 | 5.7% | 662 | 34.0% | 551 | 4.81% |
| 3 | Territory not aligned (no territory found) | 340 | 0.2% | 20 | 1.0% | 10 | 2.94% |
| 4 | Territory not found in roster | 1,246 | 0.6% | 65 | 3.3% | 60 | 4.82% |
| 5 | Group 1: aligned, 0 recommended emails | 6,492 | 3.2% | 244 | 12.5% | 194 | 2.99% |
| 5a | Group 1: EMAILED | 3,289 | 1.6% | 127 | 6.5% | 97 | 2.95% |
| 5b | Group 1: NOT EMAILED | 3,203 | 1.6% | 117 | 6.0% | 97 | 3.03% |
| **6** | **Group 2: aligned, 1+ recommended emails** | **4,964** | **2.5%** | **418** | **21.4%** | **357** | **7.19%** |
| 6a | Group 2: EMAILED | 2,758 | 1.4% | 243 | 12.5% | 202 | 7.32% |
| 6b | Group 2: NOT EMAILED | 2,206 | 1.1% | 175 | 9.0% | 155 | 7.03% |

* 93.1% / 93.5% of non-writers are below the 0.01 threshold and never reach alignment; they write 1,138 / 1,202 NBRx (60.4% / 61.7% of non-writer NBRx).
* 88.3% / 87.8% of the HCPs above the threshold are aligned to a roster territory; stages 3-4 hold 1,622 / 1,586 HCPs with 77 / 85 NBRx.
* Group 2 holds 2.5% / 2.5% of the HCPs and 20.2% / 21.4% of the NBRx, converting at 6.5% / 7.2% vs 3.4% / 3.0% for Group 1. Roster emails in the plan: 5,060 / 5,035 on 467 / 467 territories.
* Within Group 2, EMAILED HCPs convert at 6.6% / 7.3% vs 6.4% / 7.0% NOT EMAILED; Group 1 has 3,055 / 3,289 HCPs EMAILED without a recommendation (3.7% / 2.9% conversion).
* **Outside the funnel (missing-from-roster recommendations):** the new-writer plan has no NOT_IN_ROSTER rows, but the backtest table `call_metric_backtest_new_writers_full_universe_per_hcp` also puts 634 / 704 non-writers not on the roster in Group 2 (IN_ROSTER = 0, 634 / 704 emails): 52 / 64 NBRx, 37 / 51 with NBRx > 0, 0 / 0 flagged EMAILED. They are not part of stages 5-6. Stage 6 plus these = backtest Group 2: 5,622 / 5,668 HCPs, 432 / 482 NBRx.

## 3. Reconciliation with the results md

| Item | C27 | C28 |
|---|---|---|
| Existing writers, Group 2 roster HCPs / NBRx (stage 6) | 21,371 / 7,400 | 21,320 / 8,322 |
| Existing writers, Group 2 all doctors (stage 6 + missing-from-roster) | 23,300 / 7,980 | 23,300 / 8,960 |
| New writers, Group 2 roster HCPs / NBRx (stage 6) | 4,988 / 380 | 4,964 / 418 |
| New writers, backtest Group 2 (stage 6 + 634 / 704 off-roster) | 5,622 / 432 | 5,668 / 482 |

The existing-writer roster-only and all-doctor Group 2 rows match `hq_email_optimization_results_nba_3_0_iter2.md` and so does the new-writer backtest Group 2 row. The funnel counts PROVIDER_IDs and the results md counts BH_IDs; no aligned PROVIDER_ID maps to two BH_IDs (checked).

## Notes and limits

* EMAILED counts any Kerendia HQ email in the prediction month; Group 1 / Group 2 = recommended emails in the plan, not actions taken.
* Source tier 4 (pipeline Delta outputs). One prediction month per cohort; actual NBRx is observational, so the funnel shows association with the plan, not the effect of the channel.
* The 3.0 non-writer universe is about 200K PROVIDER_IDs vs about 265K in 3.1, so new-writer stages are not like-for-like with the 3.1 funnels.
