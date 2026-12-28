# Speaker program optimization results - Iteration 2 (F2F iteration 10 rules, 14,200 invitations)

Backtest of one prediction month per cohort (C27, C28). Source (tier 4, pipeline Delta outputs): `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `solve_summary` and `doctor_range_sensitivity` in `.../speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1_iter2/<cohort>/`. Job 995194408809754, run 1002183509156771 (all 6 iteration 2 tasks SUCCESS). The best_v1 md (`speaker_programs_optimization_results.md`) is unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10ch** -> 03_03_capped_existing_writer_alerts_iter9 |
| Model | lgb_tweedie round_B (iteration_5_2238), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL speaker |
| OPT_SUFFIX | best_v1_iter2 (counterfactuals copied from best_v1, no refit) |
| Total existing-writer invitations | 14,200 = 5,000 fixed top rows at 1 invitation + 9,200 Medium invitations from the optimizer |
| Group 2 doctors | between 13,000 (HCP_MIN) and 14,200 (HCP_CAP) |
| Invitations per Medium row | 0 or 1 |
| Objective | captured (sum of predicted NBRx of the invited rows) |
| Territory limit | at most 28 invitations per roster territory |
| New writers | NW_SELECTION optimizer (best_v1 plan, NW_PLAN_SUFFIX best_v1), NW_CALL_BUDGET 14,000 |
| Group 1 / Group 2 | Group 1 = 0 recommended invitations; Group 2 = 1 recommended invitation (one row per doctor, BH_ID) |
| ATTENDED / NOT ATTENDED | whether the doctor actually attended a speaker program in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Scaled rules (F2F iteration 10 -> speaker)

| Rule | F2F iteration 10 | Speaker iteration 2 | Speaker best_v1 |
|---|---|---|---|
| Fixed top rows | 5,000 | 5,000 | 10,000 |
| Optimizer actions | 15,000 | 9,200 | rest of budget |
| Total existing-writer actions | 20,000 | 14,200 | 13,053 (C27) / 13,190 (C28) |
| Doctor range | 16,500-17,500 | 13,000-14,200 | none |
| Per roster territory | 45 | 28 | national 20% budget |
| Missing from roster | recommendable, always NOT CALLED | same | not split out in the best_v1 backtest |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total invitations | 14,200 | 14,200 |
| High rows / doctors (all at 1) | 5,000 / 4,776 | 5,000 / 4,773 |
| Medium invitations | 9,200 | 9,200 |
| Group 2 doctors (range 13,000-14,200) | 13,781 | 13,778 |
| Medium rows 0 / 1 | 16,061 / 9,200 | 16,955 / 9,200 |
| Max invitations in a roster territory (territories at 28) | 28 (103) | 28 (104) |
| Roster territories with invitations | 467 | 466 |
| Medium invitations to NOT_IN_ROSTER rows | 772 | 770 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 3,149.9670 | 3,436.7001 |
| Gap vs LP bound | 8.7e-16 | 5.3e-16 |
| Solver | HiGHS Optimal, 1.4 s | HiGHS Optimal, 1.7 s |
| Missing-from-roster doctors ATTENDED | 0 | 0 |
| Group 2 re-derived from the plan (BH_ID join) = backtest | 13,781 doctors / 7,338 NBRx | 13,778 / 8,080 |

**Doctor-range sensitivity**: fixed counts of 13,000, 13,600 and 14,200 doctors are all **infeasible** in both cohorts. With 0/1 levels each Medium invitation adds a doctor, so 9,200 invitations give about 9,005 new Medium doctors (some doctors have more than one HCP x territory row) on top of the 4,776 / 4,773 High doctors. The doctor count is set by the budget (about 13,780) and the range is not binding; the chosen plan is the optimum.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 6 | 2 | 2 | 0.333 | 33.33% |
| NOT ATTENDED | 15,683 | 729 | 821 | 0.052 | 4.65% |
| **Total** | **15,689** | **731** | **823** | **0.052** | **4.66%** |

Of which missing from the roster: 1,376 doctors, 40 wrote, 43 NBRx.

**Group 2: Recommended invitations = 1**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 23 | 14 | 49 | 2.130 | 60.87% |
| NOT ATTENDED | 13,758 | 4,285 | 7,289 | 0.530 | 31.15% |
| **Total** | **13,781** | **4,299** | **7,338** | **0.532** | **31.19%** |

Of which missing from the roster (always NOT ATTENDED): 1,141 doctors, 340 wrote, 547 NBRx. Roster only: 12,640 doctors, 3,959 wrote, 6,791 NBRx (31.32%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,776 | 2,530 | 5,060 | 52.97% | 12 / 39 |
| Medium (optimizer) | 9,005 | 1,769 | 2,278 | 19.64% | 11 / 10 |

#### C28

**Group 1: Recommended invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 34 | 1 | 1 | 0.029 | 2.94% |
| NOT ATTENDED | 16,541 | 871 | 984 | 0.059 | 5.27% |
| **Total** | **16,575** | **872** | **985** | **0.059** | **5.26%** |

Of which missing from the roster: 1,530 doctors, 57 wrote, 65 NBRx.

**Group 2: Recommended invitations = 1**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 61 | 25 | 43 | 0.705 | 40.98% |
| NOT ATTENDED | 13,717 | 4,565 | 8,037 | 0.586 | 33.28% |
| **Total** | **13,778** | **4,590** | **8,080** | **0.586** | **33.31%** |

Of which missing from the roster (always NOT ATTENDED): 1,128 doctors, 345 wrote, 580 NBRx. Roster only: 12,650 doctors, 4,245 wrote, 7,500 NBRx (33.56%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,773 | 2,644 | 5,587 | 55.39% | 30 / 32 |
| Medium (optimizer) | 9,005 | 1,946 | 2,493 | 21.61% | 31 / 11 |

## 2. New writers whole universe

| Cohort | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx | Group 1 HCPs / NBRx |
|---|---|---|---|---|---|---|
| C27 | 14,000 | 808 | 982 | 5.77% | 21 / 11 | 251,236 / 1,351 |
| C28 | 14,000 | 753 | 933 | 5.38% | 50 / 6 | 250,352 / 1,255 |

## 3. Change vs best_v1

The best_v1 values come from its aggregated `call_metric_backtest_existing_writers` table, which has no roster split; the closest match is assumed to be the iteration 2 roster-only rows (as for the F2F baselines), and the all-doctor rows are shown as well.

| Metric | Cohort | best_v1 | Iteration 2 | Change |
|---|---|---|---|---|
| Existing-writer invitations | C27 | 13,053 | 14,200 | +1,147 |
| Group 2 HCPs, roster only | C27 | 13,053 | 12,640 | -413 (-3.2%) |
| **Group 2 actual NBRx, roster only** | C27 | 6,787 | 6,791 | +4 (+0.1%) |
| Group 2 conversion, roster only | C27 | 30.18% | 31.32% | +1.14 pts |
| Group 2 actual NBRx, all | C27 | 6,787 | 7,338 | +551 |
| Fixed top: doctors / NBRx | C27 | 9,579 / 6,332 | 4,776 / 5,060 | -4,803 / -1,272 |
| Medium Group 2: doctors / NBRx | C27 | 3,474 / 455 | 9,005 / 2,278 | +5,531 / +1,823 |
| Group 1 actual NBRx | C27 | 784 | 823 | +39 |
| New writers Group 2 HCPs / NBRx | C27 | 13,252 / 916 | 14,000 / 982 | +748 / +66 |
| Existing-writer invitations | C28 | 13,190 | 14,200 | +1,010 |
| Group 2 HCPs, roster only | C28 | 13,190 | 12,650 | -540 (-4.1%) |
| **Group 2 actual NBRx, roster only** | C28 | 7,508 | 7,500 | -8 (-0.1%) |
| Group 2 conversion, roster only | C28 | 32.33% | 33.56% | +1.23 pts |
| Group 2 actual NBRx, all | C28 | 7,508 | 8,080 | +572 |
| Fixed top: doctors / NBRx | C28 | 9,564 / 6,975 | 4,773 / 5,587 | -4,791 / -1,388 |
| Medium Group 2: doctors / NBRx | C28 | 3,626 / 533 | 9,005 / 2,493 | +5,379 / +1,960 |
| Group 1 actual NBRx | C28 | 912 | 985 | +73 |
| New writers Group 2 HCPs / NBRx | C28 | 13,816 / 913 | 14,000 / 933 | +184 / +20 |

* Halving the fixed top (10,000 -> 5,000 rows) lowers fixed-top NBRx by 1,272 (C27) / 1,388 (C28); the optimizer's Medium picks make up for it, so roster-only Group 2 NBRx is flat (+4 / -8) with about 400-540 fewer roster doctors and a higher conversion rate.
* Most of the all-doctor gain (+551 / +572) comes from doctors missing from the roster (547 / 580 NBRx), who can be recommended but are always NOT ATTENDED in the backtest.

## 4. What changed vs best_v1

| Item | best_v1 | Iteration 2 |
|---|---|---|
| Fixed top | 10,000 rows | 5,000 rows at 1 invitation |
| Optimizer | national 20% budget | 9,200 Medium invitations, 13,000-14,200 doctors, 28 per territory, captured objective (exact MIP) |
| Missing from roster | not split out | recommendable, always NOT ATTENDED |
| New writers | optimizer plan | same best_v1 plan, budget 14,000 |

**Limits**

* One prediction month per cohort; actual NBRx is observational, so it shows association with the plan, not the effect of invitations.
* Very few doctors attend a speaker program in a month (23 / 61 in Group 2), so the ATTENDED rows are small samples.
* The doctor range is not binding for 0/1 levels; to change the doctor count, change the invitation budget.
