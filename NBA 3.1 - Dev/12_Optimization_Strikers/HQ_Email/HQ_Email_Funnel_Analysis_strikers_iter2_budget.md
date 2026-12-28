# HQ email funnel analysis: Strikers iteration 2 budget (C27, C28)

*Written:* 24 Dec 2026. Same stages and layout as `12_Optimization_Strikers/F2F_Funnel_Analysis_strikers_iter2.md`, for the HQ email Strikers optimizer run `strikers_iter2_budget`. Results and plan details are in `hq_email_optimization_results_strikers_iter2_budget.md` (not changed). C27 = Sep 2026 prediction month, C28 = Oct 2026. Conversion rate = HCPs with NBRx > 0 in C2x / HCPs.

## Source and run

| Item | Value |
|---|---|
| Job / run | Strikers HQ email optimization job 674332575934055, run 415345769494366 (started 23 Dec 2026 15:08 UTC) |
| Folder | `.../combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_strikers_iter2_budget/<c27, c28>/` |
| Roster | Strikers Dec roster 20261211: 184 territories, 181 with HCPs |
| Existing writers | up to 19,000 emails (levels 0/1/3/6), 108 per territory, NOT_IN_ROSTER cap 1,605, doctor cap 23,300 |
| New writers | top predicted, 29 per territory, budget 5,000 emails |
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
| 5. Group 1 | Aligned, 0 recommended emails |
| 6. Group 2 | Aligned, 1+ recommended emails |
| a / b | EMAILED (actually sent an HQ email in C2x) or not, from `CALL_FLAG` |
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
| 5 | Group 1: aligned, 0 recommended HQ emails | 2,374 | 8.1% | 88 | 1.1% | 80 | 3.37% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 952 | 3.2% | 41 | 0.5% | 37 | 3.89% |
| 5b | Group 1: NOT EMAILED | 1,422 | 4.8% | 47 | 0.6% | 43 | 3.02% |
| **6** | **Group 2: aligned, 1+ recommended HQ emails** | **16,324** | **55.4%** | **5,312** | **65.1%** | **3,277** | **20.07%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 7,889 | 26.8% | 2,710 | 33.2% | 1,667 | 21.13% |
| 6b | Group 2: NOT EMAILED | 8,435 | 28.6% | 2,602 | 31.9% | 1,610 | 19.09% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All existing writers in universe** | **30,354** | **100.0%** | **9,069** | **100.0%** | **5,463** | **18.00%** |
| 2 | Territory aligned (on the Strikers roster) | 19,256 | 63.4% | 5,997 | 66.1% | 3,626 | 18.83% |
| 3 | Territory alignment not found | 7,420 | 24.4% | 2,094 | 23.1% | 1,238 | 16.68% |
| 4 | Territory found but not in the Strikers roster | 3,678 | 12.1% | 978 | 10.8% | 599 | 16.29% |
| 5 | Group 1: aligned, 0 recommended HQ emails | 2,647 | 8.7% | 115 | 1.3% | 98 | 3.70% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 1,510 | 5.0% | 68 | 0.7% | 62 | 4.11% |
| 5b | Group 1: NOT EMAILED | 1,137 | 3.7% | 47 | 0.5% | 36 | 3.17% |
| **6** | **Group 2: aligned, 1+ recommended HQ emails** | **16,609** | **54.7%** | **5,882** | **64.9%** | **3,528** | **21.24%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 9,801 | 32.3% | 3,686 | 40.6% | 2,152 | 21.96% |
| 6b | Group 2: NOT EMAILED | 6,808 | 22.4% | 2,196 | 24.2% | 1,376 | 20.21% |

**Group 2 by recommended emails**

| Cohort | Emails | Status | HCPs | HCPs with NBRx > 0 | Actual NBRx | NBRx per HCP | Conversion rate |
|---|---|---|---|---|---|---|---|
| C27 | 1 | EMAILED | 7,691 | 1,575 | 2,527 | 0.329 | 20.48% |
| C27 | 1 | NOT EMAILED | 8,266 | 1,526 | 2,394 | 0.290 | 18.46% |
| C27 | 1 | Total | 15,957 | 3,101 | 4,921 | 0.308 | 19.43% |
| C27 | 3 | EMAILED | 173 | 85 | 169 | 0.977 | 49.13% |
| C27 | 3 | NOT EMAILED | 143 | 65 | 155 | 1.084 | 45.45% |
| C27 | 3 | Total | 316 | 150 | 324 | 1.025 | 47.47% |
| C27 | 6 | EMAILED | 25 | 7 | 14 | 0.560 | 28.00% |
| C27 | 6 | NOT EMAILED | 26 | 19 | 53 | 2.038 | 73.08% |
| C27 | 6 | Total | 51 | 26 | 67 | 1.314 | 50.98% |
| C28 | 1 | EMAILED | 9,597 | 2,033 | 3,399 | 0.354 | 21.18% |
| C28 | 1 | NOT EMAILED | 6,686 | 1,309 | 2,056 | 0.308 | 19.58% |
| C28 | 1 | Total | 16,283 | 3,342 | 5,455 | 0.335 | 20.52% |
| C28 | 3 | EMAILED | 179 | 107 | 239 | 1.335 | 59.78% |
| C28 | 3 | NOT EMAILED | 114 | 63 | 125 | 1.096 | 55.26% |
| C28 | 3 | Total | 293 | 170 | 364 | 1.242 | 58.02% |
| C28 | 6 | EMAILED | 25 | 12 | 48 | 1.920 | 48.00% |
| C28 | 6 | NOT EMAILED | 8 | 4 | 15 | 1.875 | 50.00% |
| C28 | 6 | Total | 33 | 16 | 63 | 1.909 | 48.48% |

* Group 2 converts at 20.07% / 21.24% (C27 / C28) vs 3.37% / 3.70% for Group 1, and holds 65.1% / 64.9% of the universe NBRx.
* Emailed HCPs in Group 2: 7,889 / 9,801, converting at 21.13% / 21.96% vs 19.09% / 20.21%.
* Outside the funnel: 1,605 / 1,605 HCPs without a roster territory also get 1 email (TERR_ID NOT_IN_ROSTER cap; C27 from stage 3 / 4: 1,074 / 531, C28: 1,085 / 520). They hold 1,743 / 1,957 NBRx and 845 / 921 writers; 872 / 1,034 were actually sent an HQ email.

## 2. New writers (non-writers)

#### C27

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **265,255** | **100.0%** | **2,333** | **100.0%** | **2,058** | **0.78%** |
| 1a | Predicted NBRx > 0.01 (can enter the new-writer plan) | 40,999 | 15.5% | 1,591 | 68.2% | 1,352 | 3.30% |
| 1b | Predicted NBRx <= 0.01 | 224,256 | 84.5% | 742 | 31.8% | 706 | 0.31% |
| 2 | Territory aligned (on the Strikers roster) | 25,854 | 9.7% | 1,012 | 43.4% | 846 | 3.27% |
| 3 | Territory alignment not found | 10,432 | 3.9% | 382 | 16.4% | 338 | 3.24% |
| 4 | Territory found but not in the Strikers roster | 4,713 | 1.8% | 197 | 8.4% | 168 | 3.56% |
| 5 | Group 1: aligned, 0 recommended HQ emails | 20,854 | 7.9% | 529 | 22.7% | 452 | 2.17% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 8,290 | 3.1% | 189 | 8.1% | 160 | 1.93% |
| 5b | Group 1: NOT EMAILED | 12,564 | 4.7% | 340 | 14.6% | 292 | 2.32% |
| **6** | **Group 2: aligned, 1+ recommended HQ emails** | **5,000** | **1.9%** | **483** | **20.7%** | **394** | **7.88%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 2,198 | 0.8% | 209 | 9.0% | 172 | 7.83% |
| 6b | Group 2: NOT EMAILED | 2,802 | 1.1% | 274 | 11.7% | 222 | 7.92% |

#### C28

| Stage | Description | HCPs | % of universe HCPs | Actual NBRx in C2x | % of universe NBRx | HCPs with NBRx > 0 | Conversion rate |
|---|---|---|---|---|---|---|---|
| **1** | **All new writers (non-writers) in universe** | **264,372** | **100.0%** | **2,189** | **100.0%** | **1,892** | **0.72%** |
| 1a | Predicted NBRx > 0.01 (can enter the new-writer plan) | 41,876 | 15.8% | 1,574 | 71.9% | 1,316 | 3.14% |
| 1b | Predicted NBRx <= 0.01 | 222,496 | 84.2% | 615 | 28.1% | 576 | 0.26% |
| 2 | Territory aligned (on the Strikers roster) | 26,392 | 10.0% | 1,033 | 47.2% | 846 | 3.21% |
| 3 | Territory alignment not found | 10,655 | 4.0% | 382 | 17.5% | 335 | 3.14% |
| 4 | Territory found but not in the Strikers roster | 4,829 | 1.8% | 159 | 7.3% | 135 | 2.80% |
| 5 | Group 1: aligned, 0 recommended HQ emails | 21,392 | 8.1% | 563 | 25.7% | 466 | 2.18% |
| 5a | Group 1: EMAILED (actually sent an HQ email in C2x) | 10,086 | 3.8% | 255 | 11.6% | 218 | 2.16% |
| 5b | Group 1: NOT EMAILED | 11,306 | 4.3% | 308 | 14.1% | 248 | 2.19% |
| **6** | **Group 2: aligned, 1+ recommended HQ emails** | **5,000** | **1.9%** | **470** | **21.5%** | **380** | **7.60%** |
| 6a | Group 2: EMAILED (actually sent an HQ email in C2x) | 2,665 | 1.0% | 251 | 11.5% | 198 | 7.43% |
| 6b | Group 2: NOT EMAILED | 2,335 | 0.9% | 219 | 10.0% | 182 | 7.79% |

* Group 2 converts at 7.88% / 7.60% (C27 / C28) vs 2.17% / 2.18% for Group 1, and holds 20.7% / 21.5% of the universe NBRx.
* Emailed HCPs in Group 2: 2,198 / 2,665, converting at 7.83% / 7.43% vs 7.92% / 7.79%.
* Outside the funnel: no recommendations go to HCPs without a roster territory.

## 3. Reconciliation with the backtest tables

| Cohort | Writer group | Funnel Group 1 HCPs / NBRx / writers | Backtest roster Group 1 (BH_ID) | Funnel Group 2 HCPs / NBRx / writers | Backtest roster Group 2 (BH_ID) |
|---|---|---|---|---|---|
| C27 | existing | 2,374 / 88 / 80 | 2,374 / 88 / 80 | 16,324 / 5,312 / 3,277 | 16,324 / 5,312 / 3,277 |
| C27 | new | 20,854 / 529 / 452 | 20,850 / 529 / 452 | 5,000 / 483 / 394 | 5,000 / 483 / 394 |
| C28 | existing | 2,647 / 115 / 98 | 2,647 / 115 / 98 | 16,609 / 5,882 / 3,528 | 16,609 / 5,882 / 3,528 |
| C28 | new | 21,392 / 563 / 466 | 21,388 / 563 / 466 | 5,000 / 470 / 380 | 5,000 / 470 / 380 |

Group 2 matches exactly. Group 1 differs by a few HCPs because the backtest is at BH_ID grain (several PROVIDER_IDs can share one BH_ID); the universe differs by 1 to 23 HCPs for the same reason.

## Notes and limits

* `CALL_FLAG` is the activity flag for on-roster HCPs; off-roster HCPs use `ACTUAL_CALL_FLAG` (outside the funnel).
* HQ emails are sent broadly (about half of Group 2 existing writers are emailed), so the a / b difference is small.
* Group 1 / Group 2 = recommended actions in the plan, not actions taken; actual NBRx is observational, so the funnel shows association with the plan, not its effect.
