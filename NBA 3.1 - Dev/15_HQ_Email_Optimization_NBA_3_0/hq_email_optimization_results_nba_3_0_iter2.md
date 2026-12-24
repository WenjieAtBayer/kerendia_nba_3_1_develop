# HQ email optimization results - NBA 3.0 iteration 2 (3.1 iteration 2 rules, 25,000 emails)

*Written:* 2026-12-22. Backtest of one prediction month per cohort (C27, C28) on the NBA 3.0 model (lgb_tweedie_f583). Source (tier 4, pipeline Delta outputs): `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `top_5k_hcp_df_only_existing_writers`, `solve_summary` and `doctor_range_sensitivity` in `.../hq_email_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<cohort>/`. Job 880161805935260, run 1115914165107328 (all 6 iteration 2 tasks SUCCESS). The existing NBA 3.0 md files and the best_v1_tv outputs are unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10ch** -> 03_03_capped_existing_writer_alerts_iter9 (shared `12_Optimization_Shared`) |
| Model | NBA 3.0 lgb_tweedie_f583 (MODEL_DIR `.../modelling/nba_3_0/lgb_tweedie_f583/`), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL hq_email |
| OPT_SUFFIX | best_v1_tv_iter2 (counterfactuals copied from best_v1_tv, no refit) |
| Total existing-writer emails | 25,000 = 5,000 fixed top rows at 1 email + 20,000 Medium emails from the optimizer |
| Group 2 doctors | between 22,000 (HCP_MIN) and 23,300 (HCP_CAP) |
| Emails per Medium row | 0, 1, 3 or 6 |
| Objective | captured (sum of predicted NBRx of the Medium rows at their chosen level) |
| Territory limit | at most 60 Medium emails per roster territory |
| New writers | top_pred, 11 per territory, NW_CALL_BUDGET 10,000 (best_v1_tv NW plan, NW_PLAN_SUFFIX best_v1_tv) |
| Group 1 / Group 2 | Group 1 = 0 recommended emails; Group 2 = 1 or more recommended emails (one row per doctor, BH_ID) |
| EMAILED / NOT EMAILED | whether the doctor actually received an HQ email in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Rules (3.1 iteration 2 -> NBA 3.0 iteration 2)

| Rule | 3.1 iteration 2 | NBA 3.0 iteration 2 | NBA 3.0 best_v1_tv |
|---|---|---|---|
| Fixed top rows | 5,000 | 5,000 | 10,000 |
| Optimizer emails | 20,000 | 20,000 | rest of budget |
| Total existing-writer emails | 25,000 | 25,000 | 22,553 (C27) / 22,576 (C28) |
| Doctor range | 22,000-23,300 | 22,000-23,300 | none |
| Per roster territory | 60 | 60 | 3.0 rules |
| Missing from roster | recommendable, always NOT EMAILED | same | not split out in the best_v1_tv backtest |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total emails | 25,000 | 25,000 |
| High rows / doctors (all at 1) | 5,000 / 4,804 | 5,000 / 4,807 |
| Medium emails | 20,000 | 20,000 |
| Group 2 doctors (range 22,000-23,300) | 23,300 | 23,300 |
| Medium rows 0 / 1 / 3 / 6 | 6,362 / 18,554 / 208 / 137 | 7,229 / 18,533 / 243 / 123 |
| Max Medium emails in a roster territory (territories at 60) | 60 (63) | 60 (65) |
| Roster territories with emails | 467 | 467 |
| Medium emails to NOT_IN_ROSTER rows | 1,663 | 1,735 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 1,715.8273 = 1,715.8273 | 1,667.9425 = 1,667.9425 |
| LP bound / gap | 1,715.9262 / 5.8e-05 | 1,668.0176 / 4.5e-05 |
| Solver | HiGHS Optimal, 12.6 s | HiGHS Optimal, 12.4 s |
| Missing-from-roster doctors EMAILED | 0 | 0 |
| Group 2 re-derived from the plan (BH_ID join) = backtest | 23,300 doctors / 7,980 NBRx | 23,300 doctors / 8,960 NBRx |

The territory limit applies to the optimizer's Medium rows; the fixed top rows are added on top (as in 3.1).

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Predicted NBRx of Medium picks (objective) | Gap vs LP bound |
|---|---|---|---|---|
| C27 | Fixed 22,000 | 22,000 | 1,697.12 | 8.3e-05 |
| C27 | Fixed 22,650 | 22,650 | 1,707.17 | 6.9e-05 |
| C27 | Fixed 23,300 | 23,300 | 1,715.83 | 5.6e-05 |
| C27 | Range 22,000-23,300 (chosen plan) | 23,300 | 1,715.83 | 5.8e-05 |
| C28 | Fixed 22,000 | 22,000 | 1,648.43 | 6.3e-05 |
| C28 | Fixed 22,650 | 22,650 | 1,658.85 | 5.5e-05 |
| C28 | Fixed 23,300 | 23,300 | 1,667.94 | 4.5e-05 |
| C28 | Range 22,000-23,300 (chosen plan) | 23,300 | 1,667.94 | 4.5e-05 |

The predicted value rises with more doctors, so the solver lands on the top of the range. The C27 fixed 23,300 solve is 0.002 above the range plan (1,715.8297 vs 1,715.8273), inside the 5.8e-05 MIP gap.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 2,093 | 53 | 58 | 0.028 | 2.53% |
| NOT EMAILED | 4,077 | 111 | 127 | 0.031 | 2.72% |
| **Total** | **6,170** | **164** | **185** | **0.030** | **2.66%** |

Of which missing from the roster (always NOT EMAILED): 588 doctors, 9 wrote, 9 NBRx.

**Group 2: Recommended emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 10,569 | 2,302 | 3,811 | 0.361 | 21.78% |
| NOT EMAILED | 12,731 | 2,564 | 4,169 | 0.327 | 20.14% |
| **Total** | **23,300** | **4,866** | **7,980** | **0.342** | **20.88%** |

Of which missing from the roster (always NOT EMAILED): 1,929 doctors, 371 wrote, 580 NBRx. Roster only: 21,371 doctors, 4,495 wrote, 7,400 NBRx (21.03%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,804 | 2,449 | 4,862 | 50.98% | 2,341 / 2,345 |
| Medium (optimizer) | 18,496 | 2,417 | 3,118 | 13.07% | 8,228 / 1,466 |

#### C28

**Group 1: Recommended emails = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 3,564 | 95 | 108 | 0.030 | 2.67% |
| NOT EMAILED | 3,463 | 90 | 103 | 0.030 | 2.60% |
| **Total** | **7,027** | **185** | **211** | **0.030** | **2.63%** |

Of which missing from the roster (always NOT EMAILED): 671 doctors, 11 wrote, 11 NBRx.

**Group 2: Recommended emails > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 12,712 | 2,998 | 5,208 | 0.410 | 23.58% |
| NOT EMAILED | 10,588 | 2,323 | 3,752 | 0.354 | 21.94% |
| **Total** | **23,300** | **5,321** | **8,960** | **0.385** | **22.84%** |

Of which missing from the roster (always NOT EMAILED): 1,980 doctors, 396 wrote, 638 NBRx. Roster only: 21,320 doctors, 4,925 wrote, 8,322 NBRx (23.10%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,807 | 2,603 | 5,465 | 54.15% | 2,760 / 3,269 |
| Medium (optimizer) | 18,493 | 2,718 | 3,495 | 14.70% | 9,952 / 1,939 |

## 2. New writers whole universe

| Cohort | Group 2 HCPs | Wrote | NBRx | Conversion | EMAILED HCPs / NBRx | Group 1 HCPs / NBRx |
|---|---|---|---|---|---|---|
| C27 | 5,622 | 360 | 432 | 6.40% | 2,210 / 169 | 195,031 / 1,452 |
| C28 | 5,668 | 408 | 482 | 7.20% | 2,758 / 243 | 195,410 / 1,467 |

The new-writer plan is the best_v1_tv plan (no new NW solve); Group 2 also contains the new writers missing from the roster, which are always counted NOT EMAILED. The 3.0 new-writer universe is about 200K doctors vs about 265K in 3.1.

## 3. Change vs NBA 3.0 best_v1_tv and vs 3.1 iteration 2

The best_v1_tv values come from its aggregated `call_metric_backtest_existing_writers` / `call_metric_backtest_new_writers` tables, which have no roster split; they are compared with the iteration 2 roster-only rows (as in the F2F iteration 10 md), and the all-doctor rows are shown as well.

| Metric | Cohort | NBA 3.0 best_v1_tv | **NBA 3.0 iteration 2** | 3.0 it2 vs best_v1_tv | 3.1 iteration 2 | 3.0 it2 vs 3.1 |
|---|---|---|---|---|---|---|
| Existing-writer emails | C27 | 22,553 | **25,000** | +2,447 (+10.8%) | 25,000 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C27 | 16,530 | **21,371** | +4,841 (+29.3%) | 21,408 | -37 (-0.2%) |
| **Group 2 actual NBRx, roster only** | C27 | 6,684 | **7,400** | +716 (+10.7%) | 7,468 | -68 (-0.9%) |
| Group 2 conversion, roster only | C27 | 23.64% | **21.03%** | -2.60 pts | 21.26% | -0.23 pts |
| Group 2 HCPs / actual NBRx, all | C27 | 16,530 / 6,684 | **23,300 / 7,980** | +6,770 / +1,296 | 23,300 / 8,052 | +0 / -72 |
| Fixed top: doctors / NBRx | C27 | 9,627 / 6,096 | **4,804 / 4,862** | -4,823 / -1,234 | - | - |
| Medium Group 2: doctors / NBRx | C27 | 6,903 / 588 | **18,496 / 3,118** | +11,593 / +2,530 | - | - |
| Group 1 actual NBRx | C27 | 892 | **185** | -707 | - | - |
| New writers Group 2 HCPs / NBRx | C27 | 4,988 / 387 | **5,622 / 432** | +634 / +45 | 5,639 / 615 | -17 / -183 |
| Existing-writer emails | C28 | 22,576 | **25,000** | +2,424 (+10.7%) | 25,000 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C28 | 16,625 | **21,320** | +4,695 (+28.2%) | 21,396 | -76 (-0.4%) |
| **Group 2 actual NBRx, roster only** | C28 | 7,537 | **8,322** | +785 (+10.4%) | 8,285 | +37 (+0.4%) |
| Group 2 conversion, roster only | C28 | 25.79% | **23.10%** | -2.69 pts | 23.08% | +0.02 pts |
| Group 2 HCPs / actual NBRx, all | C28 | 16,625 / 7,537 | **23,300 / 8,960** | +6,675 / +1,423 | 23,300 / 8,917 | +0 / +43 |
| Fixed top: doctors / NBRx | C28 | 9,605 / 6,887 | **4,807 / 5,465** | -4,798 / -1,422 | - | - |
| Medium Group 2: doctors / NBRx | C28 | 7,020 / 650 | **18,493 / 3,495** | +11,473 / +2,845 | - | - |
| Group 1 actual NBRx | C28 | 985 | **211** | -774 | - | - |
| New writers Group 2 HCPs / NBRx | C28 | 4,964 / 428 | **5,668 / 482** | +704 / +54 | 5,611 / 581 | +57 / -99 |

* Roster-only Group 2 NBRx vs best_v1_tv: +716 (C27) / +785 (C28), with +4,841 / +4,695 roster doctors and the same model; the change comes only from the rules (5,000 fixed top rows, optimizer picks within the doctor range and territory limit).
* Vs 3.1 iteration 2 (same rules, 3.1 model): roster-only Group 2 NBRx -68 (C27) / +37 (C28). The existing-writer universe is almost the same (29,470 / 30,327 doctors in the 3.0 backtest), so the gap reflects the two models' picks.
* Missing-from-roster doctors can be recommended but are always counted NOT EMAILED; they explain most of the gap between the all-doctor and roster-only rows.

**Limits**

* Source tier 4 (pipeline Delta outputs); one prediction month per cohort. Actual NBRx is observational, so it shows association with the plan, not the effect of emails.
* The best_v1_tv baseline has no roster split; it is compared with the roster-only rows.
* New writers reuse the best_v1_tv plan (NW_PLAN_SUFFIX best_v1_tv); the 3.0 non-writer universe (about 200K) is smaller than 3.1 (about 265K), so new-writer counts are not like-for-like.
