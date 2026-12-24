# F2F optimization results - NBA 3.0 iteration 2 (3.1 iteration 10 rules, 20,000 calls)

*Written:* 2026-12-22. Backtest of one prediction month per cohort (C27, C28) on the NBA 3.0 model (lgb_tweedie_f583). Source (tier 4, pipeline Delta outputs): `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `top_5k_hcp_df_only_existing_writers`, `solve_summary` and `doctor_range_sensitivity` in `.../f2f_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<cohort>/`. Job 705649357121991, run 968067585430668 (all 6 iteration 2 tasks SUCCESS). The existing NBA 3.0 md files and the best_v1_tv outputs are unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10ch** -> 03_03_capped_existing_writer_alerts_iter9 (shared `12_Optimization_Shared`) |
| Model | NBA 3.0 lgb_tweedie_f583 (MODEL_DIR `.../modelling/nba_3_0/lgb_tweedie_f583/`), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL f2f |
| OPT_SUFFIX | best_v1_tv_iter2 (counterfactuals copied from best_v1_tv, no refit) |
| Total existing-writer calls | 20,000 = 5,000 fixed top rows at 1 call + 15,000 Medium calls from the optimizer |
| Group 2 doctors | between 16,500 (HCP_MIN) and 17,500 (HCP_CAP) |
| Calls per Medium row | 0, 1 or 2 |
| Objective | captured (sum of predicted NBRx of the Medium rows at their chosen level) |
| Territory limit | at most 45 Medium calls per roster territory |
| New writers | top_pred, 11 per territory, NW_CALL_BUDGET 15,000 (best_v1_tv NW plan, NW_PLAN_SUFFIX best_v1_tv) |
| Group 1 / Group 2 | Group 1 = 0 recommended calls; Group 2 = 1 or more recommended calls (one row per doctor, BH_ID) |
| CALLED / NOT CALLED | whether the doctor was actually called face to face in the prediction month |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Rules (3.1 iteration 10 -> NBA 3.0 iteration 2)

| Rule | 3.1 iteration 10 | NBA 3.0 iteration 2 | NBA 3.0 best_v1_tv |
|---|---|---|---|
| Fixed top rows | 5,000 | 5,000 | 10,000 |
| Optimizer calls | 15,000 | 15,000 | rest of budget |
| Total existing-writer calls | 20,000 | 20,000 | 23,502 (C27) / 23,520 (C28) |
| Doctor range | 16,500-17,500 | 16,500-17,500 | none |
| Per roster territory | 45 | 45 | 3.0 rules |
| Missing from roster | recommendable, always NOT CALLED | same | not split out in the best_v1_tv backtest |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total calls | 20,000 | 20,000 |
| High rows / doctors (all at 1) | 5,000 / 4,809 | 5,000 / 4,812 |
| Medium calls | 15,000 | 15,000 |
| Group 2 doctors (range 16,500-17,500) | 17,500 | 17,500 |
| Medium rows 0 / 1 / 2 | 12,273 / 10,976 / 2,012 | 13,130 / 10,996 / 2,002 |
| Max Medium calls in a roster territory (territories at 45) | 45 (94) | 45 (95) |
| Roster territories with calls | 466 | 467 |
| Medium calls to NOT_IN_ROSTER rows | 1,247 | 1,240 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 2,004.2822 = 2,004.2822 | 1,948.4226 = 1,948.4226 |
| LP bound / gap | 2,004.7297 / 2.2e-04 | 1,948.5151 / 4.7e-05 |
| Solver | HiGHS Optimal, 5.7 s | HiGHS Optimal, 5.1 s |
| Missing-from-roster doctors CALLED | 0 | 0 |
| Group 2 re-derived from the plan (BH_ID join) = backtest | 17,500 doctors / 7,568 NBRx | 17,500 doctors / 8,493 NBRx |

The territory limit applies to the optimizer's Medium rows; the fixed top rows are added on top (as in 3.1).

**Doctor-range sensitivity** (same inputs, doctor count fixed; from `doctor_range_sensitivity`)

| Cohort | Doctor rule | Group 2 doctors | Predicted NBRx of Medium picks (objective) | Gap vs LP bound |
|---|---|---|---|---|
| C27 | Fixed 16,500 | 16,500 | 1,968.78 | 2.4e-04 |
| C27 | Fixed 17,000 | 17,000 | 1,987.46 | 5.2e-04 |
| C27 | Fixed 17,500 | 17,500 | 2,004.28 | 2.2e-04 |
| C27 | Range 16,500-17,500 (chosen plan) | 17,500 | 2,004.28 | 2.2e-04 |
| C28 | Fixed 16,500 | 16,500 | 1,913.55 | 1.8e-04 |
| C28 | Fixed 17,000 | 17,000 | 1,932.46 | 9.5e-05 |
| C28 | Fixed 17,500 | 17,500 | 1,948.42 | 4.7e-05 |
| C28 | Range 16,500-17,500 (chosen plan) | 17,500 | 1,948.42 | 4.7e-05 |

The predicted value rises with more doctors, so the solver lands on the top of the range; every fixed count is at or below the range optimum.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended calls = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 1,846 | 160 | 215 | 0.116 | 8.67% |
| NOT CALLED | 10,124 | 337 | 382 | 0.038 | 3.33% |
| **Total** | **11,970** | **497** | **597** | **0.050** | **4.15%** |

Of which missing from the roster (always NOT CALLED): 1,080 doctors, 28 wrote, 31 NBRx.

**Group 2: Recommended calls > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,564 | 2,284 | 4,217 | 0.642 | 34.80% |
| NOT CALLED | 10,936 | 2,249 | 3,351 | 0.306 | 20.57% |
| **Total** | **17,500** | **4,533** | **7,568** | **0.432** | **25.90%** |

Of which missing from the roster (always NOT CALLED): 1,437 doctors, 352 wrote, 558 NBRx. Roster only: 16,063 doctors, 4,181 wrote, 7,010 NBRx (26.03%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | CALLED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,809 | 2,451 | 4,868 | 50.97% | 2,533 / 3,007 |
| Medium (optimizer) | 12,691 | 2,082 | 2,700 | 16.41% | 4,031 / 1,210 |

#### C28

**Group 1: Recommended calls = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 2,191 | 204 | 250 | 0.114 | 9.31% |
| NOT CALLED | 10,636 | 373 | 428 | 0.040 | 3.51% |
| **Total** | **12,827** | **577** | **678** | **0.053** | **4.50%** |

Of which missing from the roster (always NOT CALLED): 1,201 doctors, 45 wrote, 58 NBRx.

**Group 2: Recommended calls > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| CALLED | 6,924 | 2,507 | 4,774 | 0.689 | 36.21% |
| NOT CALLED | 10,576 | 2,422 | 3,719 | 0.352 | 22.90% |
| **Total** | **17,500** | **4,929** | **8,493** | **0.485** | **28.17%** |

Of which missing from the roster (always NOT CALLED): 1,450 doctors, 362 wrote, 591 NBRx. Roster only: 16,050 doctors, 4,567 wrote, 7,902 NBRx (28.45%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | CALLED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,812 | 2,625 | 5,518 | 54.55% | 2,630 / 3,479 |
| Medium (optimizer) | 12,688 | 2,304 | 2,975 | 18.16% | 4,294 / 1,295 |

## 2. New writers whole universe

| Cohort | Group 2 HCPs | Wrote | NBRx | Conversion | CALLED HCPs / NBRx | Group 1 HCPs / NBRx |
|---|---|---|---|---|---|---|
| C27 | 5,732 | 336 | 396 | 5.86% | 1,265 / 133 | 194,921 / 1,488 |
| C28 | 5,822 | 386 | 460 | 6.63% | 1,226 / 160 | 195,256 / 1,489 |

The new-writer plan is the best_v1_tv plan (no new NW solve); Group 2 also contains the new writers missing from the roster, which are always counted NOT CALLED. The 3.0 new-writer universe is about 200K doctors vs about 265K in 3.1.

## 3. Change vs NBA 3.0 best_v1_tv and vs 3.1 iteration 10

The best_v1_tv values come from its aggregated `call_metric_backtest_existing_writers` / `call_metric_backtest_new_writers` tables, which have no roster split; they are compared with the iteration 2 roster-only rows (as in the F2F iteration 10 md), and the all-doctor rows are shown as well.

| Metric | Cohort | NBA 3.0 best_v1_tv | **NBA 3.0 iteration 2** | 3.0 it2 vs best_v1_tv | 3.1 iteration 10 | 3.0 it2 vs 3.1 |
|---|---|---|---|---|---|---|
| Existing-writer calls | C27 | 23,502 | **20,000** | -3,502 (-14.9%) | 20,000 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C27 | 16,838 | **16,063** | -775 (-4.6%) | 16,118 | -55 (-0.3%) |
| **Group 2 actual NBRx, roster only** | C27 | 6,862 | **7,010** | +148 (+2.2%) | 7,188 | -178 (-2.5%) |
| Group 2 conversion, roster only | C27 | 23.96% | **26.03%** | +2.07 pts | 26.68% | -0.66 pts |
| Group 2 HCPs / actual NBRx, all | C27 | 16,838 / 6,862 | **17,500 / 7,568** | +662 / +706 | 17,500 / 7,750 | +0 / -182 |
| Fixed top: doctors / NBRx | C27 | 4,796 / 4,664 | **4,809 / 4,868** | +13 / +204 | - | - |
| Medium Group 2: doctors / NBRx | C27 | 12,042 / 2,198 | **12,691 / 2,700** | +649 / +502 | - | - |
| Group 1 actual NBRx | C27 | 714 | **597** | -117 | - | - |
| New writers Group 2 HCPs / NBRx | C27 | 5,067 / 358 | **5,732 / 396** | +665 / +38 | 5,642 / 613 | +90 / -217 |
| Existing-writer calls | C28 | 23,520 | **20,000** | -3,520 (-15.0%) | 20,000 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C28 | 16,833 | **16,050** | -783 (-4.7%) | 16,120 | -70 (-0.4%) |
| **Group 2 actual NBRx, roster only** | C28 | 7,655 | **7,902** | +247 (+3.2%) | 7,917 | -15 (-0.2%) |
| Group 2 conversion, roster only | C28 | 25.92% | **28.45%** | +2.54 pts | 28.63% | -0.17 pts |
| Group 2 HCPs / actual NBRx, all | C28 | 16,833 / 7,655 | **17,500 / 8,493** | +667 / +838 | 17,500 / 8,512 | +0 / -19 |
| Fixed top: doctors / NBRx | C28 | 4,797 / 5,298 | **4,812 / 5,518** | +15 / +220 | - | - |
| Medium Group 2: doctors / NBRx | C28 | 12,036 / 2,357 | **12,688 / 2,975** | +652 / +618 | - | - |
| Group 1 actual NBRx | C28 | 867 | **678** | -189 | - | - |
| New writers Group 2 HCPs / NBRx | C28 | 5,064 / 410 | **5,822 / 460** | +758 / +50 | 5,612 / 581 | +210 / -121 |

* Roster-only Group 2 NBRx vs best_v1_tv: +148 (C27) / +247 (C28), with -775 / -783 roster doctors and the same model; the change comes only from the rules (5,000 fixed top rows, optimizer picks within the doctor range and territory limit).
* Vs 3.1 iteration 10 (same rules, 3.1 model): roster-only Group 2 NBRx -178 (C27) / -15 (C28). The existing-writer universe is almost the same (29,470 / 30,327 doctors in the 3.0 backtest), so the gap reflects the two models' picks.
* Missing-from-roster doctors can be recommended but are always counted NOT CALLED; they explain most of the gap between the all-doctor and roster-only rows.

**Limits**

* Source tier 4 (pipeline Delta outputs); one prediction month per cohort. Actual NBRx is observational, so it shows association with the plan, not the effect of calls.
* The best_v1_tv baseline has no roster split; it is compared with the roster-only rows.
* New writers reuse the best_v1_tv plan (NW_PLAN_SUFFIX best_v1_tv); the 3.0 non-writer universe (about 200K) is smaller than 3.1 (about 265K), so new-writer counts are not like-for-like.
