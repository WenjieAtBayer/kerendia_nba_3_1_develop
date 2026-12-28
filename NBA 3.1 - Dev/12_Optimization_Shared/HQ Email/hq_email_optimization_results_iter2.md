# HQ email optimization results - Iteration 2 (F2F iteration 10 rules, 25,000 emails)

Backtest of one prediction month per cohort (C27, C28). Source (tier 4, pipeline Delta outputs): `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `solve_summary` and `doctor_range_sensitivity` in `.../hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter2/<cohort>/`. Job 484870218088653, run 368837274955966 (all 6 iteration 2 tasks SUCCESS). The best_v1 md (`hq_email_optimization_results.md`) is unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10ch** -> 03_03_capped_existing_writer_alerts_iter9 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL hq_email |
| OPT_SUFFIX | best_v1_iter2 (counterfactuals copied from best_v1, no refit) |
| Total existing-writer emails | 25,000 = 5,000 fixed top rows at 1 email + 20,000 Medium emails from the optimizer |
| Group 2 doctors | between 22,000 (HCP_MIN) and 23,300 (HCP_CAP) |
| Emails per Medium row | 0, 1, 3 or 6 |
| Objective | captured (sum of predicted NBRx of the emailed rows at their chosen level) |
| Territory limit | at most 60 emails per roster territory |
| New writers | NW_SELECTION top_pred, 11 per territory, NW_CALL_BUDGET 10,000, best_v1 plan (NW_PLAN_SUFFIX best_v1) |
| Group 1 / Group 2 | Group 1 = 0 recommended emails; Group 2 = 1 or more (one row per doctor, BH_ID) |
| EMAILED / NOT EMAILED | whether the doctor was actually sent an HQ email in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Scaled rules (F2F iteration 10 -> HQ email)

| Rule | F2F iteration 10 | HQ email iteration 2 | HQ email best_v1 |
|---|---|---|---|
| Fixed top rows | 5,000 | 5,000 | 10,000 |
| Optimizer actions | 15,000 | 20,000 | rest of budget |
| Total existing-writer actions | 20,000 | 25,000 | 22,153 (C27) / 22,137 (C28) |
| Doctor range | 16,500-17,500 | 22,000-23,300 | none |
| Per roster territory | 45 | 60 | 28 |
| Missing from roster | recommendable, always NOT CALLED | same | not split out in the best_v1 backtest |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total emails | 25,000 | 25,000 |
| High rows / doctors (all at 1) | 5,000 / 4,786 | 5,000 / 4,786 |
| Medium emails | 20,000 | 20,000 |
| Group 2 doctors (range 22,000-23,300) | 23,300 | 23,300 |
| Medium rows 0 / 1 / 3 / 6 | 6,342 / 18,431 / 453 / 35 | 7,230 / 18,437 / 455 / 33 |
| Max emails in a roster territory (territories at 60) | 60 (66) | 60 (68) |
| Roster territories with emails | 467 | 467 |
| Medium emails to NOT_IN_ROSTER rows | 1,604 | 1,672 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 3,030.5049 | 3,248.2662 |
| LP bound / gap | 3,030.7008 / 6.5e-05 | 3,248.3731 / 3.3e-05 |
| Solver | HiGHS Optimal, 10.1 s (no full-MIP fallback needed) | HiGHS Optimal, 11.9 s |
| Missing-from-roster doctors EMAILED in the plan backtest | 0 | 0 |
| Group 2 re-derived from the plan (BH_ID join) = backtest | 23,300 doctors / 8,052 NBRx | 23,300 / 8,917 |

**Doctor-range sensitivity** (doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Medium rows 0 / 1 / 3 / 6 | Objective | Gap vs LP bound |
|---|---|---|---|---|
| C27 | Fixed 22,000 | 7,642 / 16,502 / 1,068 / 49 | 2,988.03 | 9.2e-05 |
| C27 | Fixed 22,650 | 6,992 / 17,456 / 778 / 35 | 3,010.93 | 7.5e-05 |
| C27 | Fixed 23,300 | 6,342 / 18,434 / 448 / 37 | 3,030.50 | 6.5e-05 |
| C27 | Range (chosen plan) | 6,342 / 18,431 / 453 / 35 | 3,030.50 | 6.5e-05 |
| C28 | Fixed 22,000 | 8,530 / 16,502 / 1,080 / 43 | 3,200.32 | 4.9e-05 |
| C28 | Fixed 22,650 | 7,880 / 17,468 / 770 / 37 | 3,226.01 | 3.8e-05 |
| C28 | Fixed 23,300 | 7,230 / 18,440 / 450 / 35 | 3,248.27 | 3.3e-05 |
| C28 | Range (chosen plan) | 7,230 / 18,437 / 455 / 33 | 3,248.27 | 3.3e-05 |

The predicted value rises with more doctors, so the solver lands on the top of the range (23,300). Each 650 fewer doctors costs about 20-26 predicted NBRx.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,025 | 38 | 40 | 0.020 | 1.88% |
| NOT EMAILED | 4,145 | 65 | 69 | 0.017 | 1.57% |
| **Total** | **6,170** | **103** | **109** | **0.018** | **1.67%** |

Of which missing from the roster: 625 doctors, 5 wrote, 6 NBRx.

**Group 2: Recommended emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,637 | 2,316 | 3,825 | 0.360 | 21.77% |
| NOT EMAILED | 12,663 | 2,611 | 4,227 | 0.334 | 20.62% |
| **Total** | **23,300** | **4,927** | **8,052** | **0.346** | **21.15%** |

Of which missing from the roster (always NOT EMAILED): 1,892 doctors, 375 wrote, 584 NBRx. Roster only: 21,408 doctors, 4,552 wrote, 7,468 NBRx (21.26%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / wrote / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,786 | 2,530 | 5,059 | 52.86% | 2,292 / 1,205 / 2,426 |
| Medium (optimizer) | 18,514 | 2,397 | 2,993 | 12.95% | 8,345 / 1,111 / 1,399 |

#### C28

**Group 1: Recommended emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 3,516 | 72 | 79 | 0.022 | 2.05% |
| NOT EMAILED | 3,537 | 62 | 69 | 0.020 | 1.75% |
| **Total** | **7,053** | **134** | **148** | **0.021** | **1.90%** |

Of which missing from the roster: 754 doctors, 12 wrote, 13 NBRx.

**Group 2: Recommended emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 12,760 | 3,001 | 5,172 | 0.405 | 23.52% |
| NOT EMAILED | 10,540 | 2,327 | 3,745 | 0.355 | 22.08% |
| **Total** | **23,300** | **5,328** | **8,917** | **0.383** | **22.87%** |

Of which missing from the roster (always NOT EMAILED): 1,904 doctors, 390 wrote, 632 NBRx. Roster only: 21,396 doctors, 4,938 wrote, 8,285 NBRx (23.08%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / wrote / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,786 | 2,667 | 5,625 | 55.73% | 2,719 / 1,541 / 3,363 |
| Medium (optimizer) | 18,514 | 2,661 | 3,292 | 14.37% | 10,041 / 1,460 / 1,809 |

## 2. New writers whole universe

| Cohort | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / NBRx | Group 1 HCPs / NBRx |
|---|---|---|---|---|---|---|
| C27 | 5,639 | 494 | 615 | 8.76% | 2,186 / 246 | 259,595 / 1,718 |
| C28 | 5,611 | 469 | 581 | 8.36% | 2,682 / 289 | 258,740 / 1,608 |

## 3. Change vs best_v1

The best_v1 values come from its aggregated `call_metric_backtest_existing_writers` table, which has no roster split; the closest match is assumed to be the iteration 2 roster-only rows (as for the F2F baselines), and the all-doctor rows are shown as well.

| Metric | Cohort | best_v1 | Iteration 2 | Change |
|---|---|---|---|---|
| Existing-writer emails | C27 | 22,153 | 25,000 | +2,847 |
| Group 2 HCPs, roster only | C27 | 18,987 | 21,408 | +2,421 (+12.8%) |
| **Group 2 actual NBRx, roster only** | C27 | 7,024 | 7,468 | +444 (+6.3%) |
| Group 2 conversion, roster only | C27 | 21.98% | 21.26% | -0.72 pts |
| Group 2 actual NBRx, all | C27 | 7,024 | 8,052 | +1,028 |
| Fixed top: doctors / NBRx | C27 | 9,590 / 6,315 | 4,786 / 5,059 | -4,804 / -1,256 |
| Medium Group 2: doctors / NBRx | C27 | 9,397 / 709 | 18,514 / 2,993 | +9,117 / +2,284 |
| Group 1 actual NBRx | C27 | 547 | 109 | -438 |
| New writers Group 2 HCPs / NBRx | C27 | 5,065 / 570 | 5,639 / 615 | +574 / +45 |
| Existing-writer emails | C28 | 22,137 | 25,000 | +2,863 |
| Group 2 HCPs, roster only | C28 | 19,157 | 21,396 | +2,239 (+11.7%) |
| **Group 2 actual NBRx, roster only** | C28 | 7,743 | 8,285 | +542 (+7.0%) |
| Group 2 conversion, roster only | C28 | 23.36% | 23.08% | -0.28 pts |
| Group 2 actual NBRx, all | C28 | 7,743 | 8,917 | +1,174 |
| Fixed top: doctors / NBRx | C28 | 9,570 / 6,993 | 4,786 / 5,625 | -4,784 / -1,368 |
| Medium Group 2: doctors / NBRx | C28 | 9,587 / 750 | 18,514 / 3,292 | +8,927 / +2,542 |
| Group 1 actual NBRx | C28 | 677 | 148 | -529 |
| New writers Group 2 HCPs / NBRx | C28 | 5,065 / 536 | 5,611 / 581 | +546 / +45 |

* Halving the fixed top lowers fixed-top NBRx by 1,256 (C27) / 1,368 (C28), but the optimizer's Medium picks add 2,284 / 2,542, so roster-only Group 2 NBRx rises by 444 / 542 with 2,847 / 2,863 more emails.
* Group 1 now holds only 109 / 148 NBRx (best_v1: 547 / 677): almost every existing writer who went on to write is in Group 2.
* The new-writer grid is the best_v1 plan with budget 10,000 (top_pred, 11 per territory); it gives 5,639 / 5,611 HCPs vs 5,065 in best_v1.

## 4. What changed vs best_v1

| Item | best_v1 | Iteration 2 |
|---|---|---|
| Fixed top | 10,000 rows | 5,000 rows at 1 email |
| Optimizer | 28 per territory | 20,000 Medium emails, 22,000-23,300 doctors, 60 per territory, captured objective (exact MIP, full-MIP fallback if the LP gap is 0.1% or more) |
| Missing from roster | not split out | recommendable, always NOT EMAILED |
| New writers | top_pred, 11 per territory, budget 10,000 | same rule, best_v1 plan |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of emails.
* EMAILED and NOT EMAILED Group 2 doctors convert at similar rates (21.77% vs 20.62% C27; 23.52% vs 22.08% C28), so the backtest shows little difference linked to actually being emailed.
* Doctors missing from the roster can be recommended but are always NOT EMAILED, which lowers the all-doctor EMAILED numbers.
