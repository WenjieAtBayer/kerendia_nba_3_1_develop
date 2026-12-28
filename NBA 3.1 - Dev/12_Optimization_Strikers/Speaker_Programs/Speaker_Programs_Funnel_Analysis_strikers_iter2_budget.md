# Speaker programs funnel analysis: Strikers iteration 2 budget (C27, C28)

*Written:* 24 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter2.md`, for the speaker programs Strikers optimizer run `strikers_iter2_budget`. Results and plan details are in `speaker_programs_optimization_results_strikers_iter2_budget.md` (not changed). C27 = Sep 2026 prediction month, C28 = Oct 2026. Conversion rate = HCPs with NBRx > 0 in C2x / HCPs.

## Source and run

| Item | Value |
|---|---|
| Job / run | Strikers speaker programs optimization job 508124843593835, run 1109380985117653 (started 23 Dec 2026 15:08 UTC) |
| Folder | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_budget/<c27, c28>/` |
| Roster | Strikers Dec roster 20261211: 184 territories, 181 with HCPs |
| Existing writers | 11,000 invitations, 63 per territory, NOT_IN_ROSTER cap 772, doctor cap 14,200 |
| New writers | optimizer budget 12,000 invitations |
| Tables | `counterfactuals_w_hcp_value` (universe, `ACTUAL_NBRX`, `PRED_VALUE`), `<existing, new>_writers_terr_alignment_not_found` (stage 3), `<existing, new>_writers_not_found_in_roster` (stage 4), `nbrx_results_after_optimization_w_pred_value_only_<existing, new>_writers` (plan, `TOTAL_F2F` = recommended actions), `call_metric_backtest_<existing_writers, new_writers_full_universe>_per_hcp` (`CALL_FLAG`, `ACTUAL_CALL_FLAG`) |
| Grain | PROVIDER_ID; recommendation and activity joined via BH_ID |

## Stage definitions

| Stage | Definition |
|---|---|
| 1. Universe | All PROVIDER_IDs of the writer group in `counterfactuals_w_hcp_value` |
| 1a / 1b (new writers) | Predicted NBRx > 0.01 in at least one scenario / the rest |
| 2. Territory aligned | Has at least one territory on the Strikers roster |
| 3. Alignment not found | No territory alignment |
| 4. Not found in roster | Has a territory, but not on the Strikers roster |
| 5. Group 1 | Aligned, 0 recommended invitations |
| 6. Group 2 | Aligned, 1+ recommended invitations |
| a / b | ATTENDED (actually attended a speaker program in C2x) or not, from `CALL_FLAG` |
| Checks | 2 + 3 + 4 = 1 (existing) or 1a (new); 5 + 6 = 2; a + b = 5 and 6 (exact for HCPs, NBRx and writers; all pass) |

Percent columns are shares of the universe (stage 1).

## 1. Existing writers

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **29,471** | **100.0%** | **8,162** | **100.0%** | **5,031** | **17.07%** |
| 2 | Territory aligned (on the Strikers roster) | 18,698 | 63.4% | 5,400 | 66.2% | 3,357 | 17.95% |
| 3 | Territory alignment not found | 7,159 | 24.3% | 1,902 | 23.3% | 1,126 | 15.73% |
| 4 | Territory found but not in the Strikers roster | 3,614 | 12.3% | 860 | 10.5% | 548 | 15.16% |
| 5 | Group 1: aligned, 0 recommended speaker program invitations | 8,470 | 28.7% | 534 | 6.5% | 462 | 5.45% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 3 | 0.0% | 2 | 0.0% | 2 | 66.67% |
| 5b | Group 1: NOT ATTENDED | 8,467 | 28.7% | 532 | 6.5% | 460 | 5.43% |
| **6** | **Group 2: aligned, 1+ recommended speaker program invitations** | **10,228** | **34.7%** | **4,866** | **59.6%** | **2,895** | **28.30%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 19 | 0.1% | 38 | 0.5% | 9 | 47.37% |
| 6b | Group 2: NOT ATTENDED | 10,209 | 34.6% | 4,828 | 59.2% | 2,886 | 28.27% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on the Strikers roster) | 19,256 | 63.4% | 5,997 | 66.1% | 3,626 | 18.83% |
| 3 | Territory alignment not found | 7,420 | 24.4% | 2,094 | 23.1% | 1,238 | 16.68% |
| 4 | Territory found but not in the Strikers roster | 3,678 | 12.1% | 978 | 10.8% | 599 | 16.29% |
| 5 | Group 1: aligned, 0 recommended speaker program invitations | 9,028 | 29.7% | 665 | 7.3% | 566 | 6.27% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 13 | 0.0% | 2 | 0.0% | 1 | 7.69% |
| 5b | Group 1: NOT ATTENDED | 9,015 | 29.7% | 663 | 7.3% | 565 | 6.27% |
| **6** | **Group 2: aligned, 1+ recommended speaker program invitations** | **10,228** | **33.7%** | **5,332** | **58.8%** | **3,060** | **29.92%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 56 | 0.2% | 34 | 0.4% | 20 | 35.71% |
| 6b | Group 2: NOT ATTENDED | 10,172 | 33.5% | 5,298 | 58.4% | 3,040 | 29.89% |

* Group 2 converts at 28.30% / 29.92% (C27 / C28) vs 5.45% / 6.27% for Group 1, and holds 59.6% / 58.8% of the universe NBRx.
* Attended HCPs in Group 2: 19 / 56, converting at 47.37% / 35.71% vs 28.27% / 29.89%.
* Outside the funnel: 772 / 772 HCPs without a roster territory also get 1 invitation (TERR_ID NOT_IN_ROSTER cap; C27 from stage 3 / 4: 522 / 250, C28: 531 / 241). They hold 1,246 / 1,395 NBRx and 525 / 553 writers; 1 / 3 actually attended a speaker program.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (can enter the new-writer plan) | 74,309 | 28.0% | 1,911 | 81.9% | 1,654 | 2.23% |
| 1b | Predicted NBRx <= 0.01 | 190,946 | 72.0% | 422 | 18.1% | 404 | 0.21% |
| 2 | Territory aligned (on the Strikers roster) | 45,404 | 17.1% | 1,186 | 50.8% | 1,007 | 2.22% |
| 3 | Territory alignment not found | 19,785 | 7.5% | 485 | 20.8% | 437 | 2.21% |
| 4 | Territory found but not in the Strikers roster | 9,120 | 3.4% | 240 | 10.3% | 210 | 2.30% |
| 5 | Group 1: aligned, 0 recommended speaker program invitations | 36,324 | 13.7% | 527 | 22.6% | 472 | 1.30% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 31 | 0.0% | 0 | 0.0% | 0 | 0.00% |
| 5b | Group 1: NOT ATTENDED | 36,293 | 13.7% | 527 | 22.6% | 472 | 1.30% |
| **6** | **Group 2: aligned, 1+ recommended speaker program invitations** | **9,080** | **3.4%** | **659** | **28.2%** | **535** | **5.89%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 16 | 0.0% | 11 | 0.5% | 6 | 37.50% |
| 6b | Group 2: NOT ATTENDED | 9,064 | 3.4% | 648 | 27.8% | 529 | 5.84% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (can enter the new-writer plan) | 77,332 | 29.3% | 1,833 | 83.7% | 1,561 | 2.02% |
| 1b | Predicted NBRx <= 0.01 | 187,040 | 70.7% | 356 | 16.3% | 331 | 0.18% |
| 2 | Territory aligned (on the Strikers roster) | 47,197 | 17.9% | 1,170 | 53.4% | 976 | 2.07% |
| 3 | Territory alignment not found | 20,601 | 7.8% | 473 | 21.6% | 419 | 2.03% |
| 4 | Territory found but not in the Strikers roster | 9,534 | 3.6% | 190 | 8.7% | 166 | 1.74% |
| 5 | Group 1: aligned, 0 recommended speaker program invitations | 37,758 | 14.3% | 527 | 24.1% | 461 | 1.22% |
| 5a | Group 1: ATTENDED (actually attended a speaker program in C2x) | 58 | 0.0% | 2 | 0.1% | 2 | 3.45% |
| 5b | Group 1: NOT ATTENDED | 37,700 | 14.3% | 525 | 24.0% | 459 | 1.22% |
| **6** | **Group 2: aligned, 1+ recommended speaker program invitations** | **9,439** | **3.6%** | **643** | **29.4%** | **515** | **5.46%** |
| 6a | Group 2: ATTENDED (actually attended a speaker program in C2x) | 33 | 0.0% | 3 | 0.1% | 2 | 6.06% |
| 6b | Group 2: NOT ATTENDED | 9,406 | 3.6% | 640 | 29.2% | 513 | 5.45% |

* Group 2 converts at 5.89% / 5.46% (C27 / C28) vs 1.30% / 1.22% for Group 1, and holds 28.2% / 29.4% of the universe NBRx.
* Attended HCPs in Group 2: 16 / 33, converting at 37.50% / 6.06% vs 5.84% / 5.45%.
* Outside the funnel: 2,920 / 2,561 HCPs without a roster territory also get 1 invitation (TERR_ID NOT_IN_ROSTER, missing non-writers). They hold 262 / 249 NBRx and 217 / 201 writers; 6 / 12 actually attended a speaker program.

## 3. Reconciliation with the backtest tables

| Cohort | Writer group | Funnel Group 1 HCPs / NBRx / writers | Backtest roster Group 1 (BH_ID) | Funnel Group 2 HCPs / NBRx / writers | Backtest roster Group 2 (BH_ID) |
|---|---|---|---|---|---|
| C27 | existing | 8,470 / 534 / 462 | 8,470 / 534 / 462 | 10,228 / 4,866 / 2,895 | 10,228 / 4,866 / 2,895 |
| C27 | new | 36,324 / 527 / 472 | 36,318 / 527 / 472 | 9,080 / 659 / 535 | 9,080 / 659 / 535 |
| C28 | existing | 9,028 / 665 / 566 | 9,028 / 665 / 566 | 10,228 / 5,332 / 3,060 | 10,228 / 5,332 / 3,060 |
| C28 | new | 37,758 / 527 / 461 | 37,753 / 527 / 461 | 9,439 / 643 / 515 | 9,439 / 643 / 515 |

Group 2 matches exactly. Group 1 differs by a few HCPs because the backtest is at BH_ID grain (several PROVIDER_IDs can share one BH_ID); the universe differs by 1 to 23 HCPs for the same reason.

## Notes and limits

* `CALL_FLAG` is the activity flag for on-roster HCPs; off-roster HCPs use `ACTUAL_CALL_FLAG` (outside the funnel).
* Speaker program attendance is rare (under 60 HCPs per group), so the a / b split is thin and its conversion rates are noisy.
* Group 1 / Group 2 = recommended actions in the plan, not actions taken; actual NBRx is observational, so the funnel shows association with the plan, not its effect.
