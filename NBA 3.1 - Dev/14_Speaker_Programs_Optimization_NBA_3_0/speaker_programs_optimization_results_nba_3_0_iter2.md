# Speaker program optimization results - NBA 3.0 iteration 2 (3.1 iteration 2 rules, 14,200 invitations)

*Written:* 2026-12-22. Backtest of one prediction month per cohort (C27, C28) on the NBA 3.0 model (lgb_tweedie_f583). Source (tier 4, pipeline Delta outputs): `call_metric_backtest_existing_writers_per_hcp`, `call_metric_backtest_new_writers_full_universe_per_hcp`, `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `top_5k_hcp_df_only_existing_writers`, `solve_summary` and `doctor_range_sensitivity` in `.../speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_best_v1_tv_iter2/<cohort>/`. Job 576894356004848, run 752434585347664 (all 6 iteration 2 tasks SUCCESS). The existing NBA 3.0 md files and the best_v1_tv outputs are unchanged.

## Run and definitions

| Item | Value |
|---|---|
| Notebooks | 03_01_optimization_input_creation_existing_writers_iter9 -> **03_02_optimization_w_pred_value_existing_writer_iter10ch** -> 03_03_capped_existing_writer_alerts_iter9 (shared `12_Optimization_Shared`) |
| Model | NBA 3.0 lgb_tweedie_f583 (MODEL_DIR `.../modelling/nba_3_0/lgb_tweedie_f583/`), RUN_NAME combined_2026_12_11_new38_prod, CHANNEL speaker |
| OPT_SUFFIX | best_v1_tv_iter2 (counterfactuals copied from best_v1_tv, no refit) |
| Total existing-writer invitations | 14,200 = 5,000 fixed top rows at 1 invitation + 9,200 Medium invitations from the optimizer |
| Group 2 doctors | between 13,000 (HCP_MIN) and 14,200 (HCP_CAP) |
| Invitations per Medium row | 0 or 1 |
| Objective | captured (sum of predicted NBRx of the Medium rows at their chosen level) |
| Territory limit | at most 28 Medium invitations per roster territory |
| New writers | optimizer, NW_CALL_BUDGET 14,000 (best_v1_tv NW plan, NW_PLAN_SUFFIX best_v1_tv) |
| Group 1 / Group 2 | Group 1 = 0 recommended invitations; Group 2 = 1 recommended invitation (one row per doctor, BH_ID) |
| ATTENDED / NOT ATTENDED | whether the doctor actually attended a speaker program in the prediction month (CALL_FLAG Called / Not Called) |
| Conversion rate | share of doctors with at least 1 NBRx in the prediction month |

## Rules (3.1 iteration 2 -> NBA 3.0 iteration 2)

| Rule | 3.1 iteration 2 | NBA 3.0 iteration 2 | NBA 3.0 best_v1_tv |
|---|---|---|---|
| Fixed top rows | 5,000 | 5,000 | 10,000 |
| Optimizer invitations | 9,200 | 9,200 | rest of budget |
| Total existing-writer invitations | 14,200 | 14,200 | 13,466 (C27) / 13,615 (C28) |
| Doctor range | 13,000-14,200 | 13,000-14,200 | none |
| Per roster territory | 28 | 28 | 3.0 rules |
| Missing from roster | recommendable, always NOT ATTENDED | same | not split out in the best_v1_tv backtest |

## 0. Plan size and rule checks

| Check | C27 | C28 |
|---|---|---|
| Total invitations | 14,200 | 14,200 |
| High rows / doctors (all at 1) | 5,000 / 4,806 | 5,000 / 4,805 |
| Medium invitations | 9,200 | 9,200 |
| Group 2 doctors (range 13,000-14,200) | 13,810 | 13,809 |
| Medium rows 0 / 1 | 16,061 / 9,200 | 16,928 / 9,200 |
| Max Medium invitations in a roster territory (territories at 28) | 28 (95) | 28 (95) |
| Roster territories with invitations | 466 | 467 |
| Medium invitations to NOT_IN_ROSTER rows | 760 | 763 |
| Duplicate PROVIDER_ID x TERR_ID rows | 0 | 0 |
| Objective (recomputed from the plan = solve_summary) | 1,473.8392 = 1,473.8392 | 1,427.2870 = 1,427.2870 |
| LP bound / gap | 1,473.8392 / 3.2e-15 | 1,427.2870 / 5.3e-15 |
| Solver | HiGHS Optimal, 1.6 s | HiGHS Optimal, 1.5 s |
| Missing-from-roster doctors ATTENDED | 0 | 0 |
| Group 2 re-derived from the plan (BH_ID join) = backtest | 13,810 doctors / 7,116 NBRx | 13,809 doctors / 8,010 NBRx |

The territory limit applies to the optimizer's Medium rows; the fixed top rows are added on top (as in 3.1).

**Doctor-range sensitivity**: fixed counts of 13,000, 13,600 and 14,200 doctors are all **infeasible** in both cohorts. With 0/1 levels each Medium invitation adds a doctor, so 9,200 invitations give 9,004 / 9,004 new Medium doctors on top of the 4,806 / 4,805 High doctors. The doctor count is set by the budget (about 13,810) and the range is not binding; the chosen plan is the optimum.

## 1. Existing writers whole universe

#### C27

**Group 1: Recommended invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 6 | 3 | 3 | 0.500 | 50.00% |
| NOT ATTENDED | 15,654 | 844 | 1,046 | 0.067 | 5.39% |
| **Total** | **15,660** | **847** | **1,049** | **0.067** | **5.41%** |

Of which missing from the roster (always NOT ATTENDED): 1,377 doctors, 47 wrote, 54 NBRx.

**Group 2: Recommended invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 23 | 13 | 48 | 2.087 | 56.52% |
| NOT ATTENDED | 13,787 | 4,170 | 7,068 | 0.513 | 30.25% |
| **Total** | **13,810** | **4,183** | **7,116** | **0.515** | **30.29%** |

Of which missing from the roster (always NOT ATTENDED): 1,140 doctors, 333 wrote, 535 NBRx. Roster only: 12,670 doctors, 3,850 wrote, 6,581 NBRx (30.39%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,806 | 2,455 | 4,862 | 51.08% | 11 / 40 |
| Medium (optimizer) | 9,004 | 1,728 | 2,254 | 19.19% | 12 / 8 |

#### C28

**Group 1: Recommended invitations = 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 34 | 5 | 5 | 0.147 | 14.71% |
| NOT ATTENDED | 16,484 | 982 | 1,156 | 0.070 | 5.96% |
| **Total** | **16,518** | **987** | **1,161** | **0.070** | **5.98%** |

Of which missing from the roster (always NOT ATTENDED): 1,519 doctors, 70 wrote, 89 NBRx.

**Group 2: Recommended invitations > 0**

| STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 60 | 22 | 40 | 0.667 | 36.67% |
| NOT ATTENDED | 13,749 | 4,497 | 7,970 | 0.580 | 32.71% |
| **Total** | **13,809** | **4,519** | **8,010** | **0.580** | **32.73%** |

Of which missing from the roster (always NOT ATTENDED): 1,132 doctors, 337 wrote, 560 NBRx. Roster only: 12,677 doctors, 4,182 wrote, 7,450 NBRx (32.99%).

| Segment | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx |
|---|---|---|---|---|---|
| High (fixed top) | 4,805 | 2,613 | 5,483 | 54.38% | 18 / 25 |
| Medium (optimizer) | 9,004 | 1,906 | 2,527 | 21.17% | 42 / 15 |

## 2. New writers whole universe

| Cohort | Group 2 HCPs | Wrote | NBRx | Conversion | ATTENDED HCPs / NBRx | Group 1 HCPs / NBRx |
|---|---|---|---|---|---|---|
| C27 | 3,953 | 231 | 281 | 5.84% | 4 / 0 | 196,700 / 1,603 |
| C28 | 3,777 | 230 | 285 | 6.09% | 6 / 0 | 197,301 / 1,664 |

The new-writer plan is the best_v1_tv plan (no new NW solve); Group 2 also contains the new writers missing from the roster, which are always counted NOT ATTENDED. The 3.0 new-writer universe is about 200K doctors vs about 265K in 3.1.

## 3. Change vs NBA 3.0 best_v1_tv and vs 3.1 iteration 2

The best_v1_tv values come from its aggregated `call_metric_backtest_existing_writers` / `call_metric_backtest_new_writers` tables, which have no roster split; they are compared with the iteration 2 roster-only rows (as in the F2F iteration 10 md), and the all-doctor rows are shown as well.

| Metric | Cohort | NBA 3.0 best_v1_tv | **NBA 3.0 iteration 2** | 3.0 it2 vs best_v1_tv | 3.1 iteration 2 | 3.0 it2 vs 3.1 |
|---|---|---|---|---|---|---|
| Existing-writer invitations | C27 | 13,466 | **14,200** | +734 (+5.5%) | 14,200 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C27 | 13,088 | **12,670** | -418 (-3.2%) | 12,640 | +30 (+0.2%) |
| **Group 2 actual NBRx, roster only** | C27 | 6,485 | **6,581** | +96 (+1.5%) | 6,791 | -210 (-3.1%) |
| Group 2 conversion, roster only | C27 | 28.74% | **30.39%** | +1.64 pts | 31.32% | -0.93 pts |
| Group 2 HCPs / actual NBRx, all | C27 | 13,088 / 6,485 | **13,810 / 7,116** | +722 / +631 | 13,781 / 7,338 | +29 / -222 |
| Fixed top: doctors / NBRx | C27 | 9,622 / 6,086 | **4,806 / 4,862** | -4,816 / -1,224 | - | - |
| Medium Group 2: doctors / NBRx | C27 | 3,466 / 399 | **9,004 / 2,254** | +5,538 / +1,855 | - | - |
| Group 1 actual NBRx | C27 | 1,091 | **1,049** | -42 | - | - |
| New writers Group 2 HCPs / NBRx | C27 | 3,294 / 225 | **3,953 / 281** | +659 / +56 | 14,000 / 982 | -10,047 / -701 |
| Existing-writer invitations | C28 | 13,615 | **14,200** | +585 (+4.3%) | 14,200 | +0 (+0.0%) |
| Group 2 HCPs, roster only | C28 | 13,216 | **12,677** | -539 (-4.1%) | 12,650 | +27 (+0.2%) |
| **Group 2 actual NBRx, roster only** | C28 | 7,385 | **7,450** | +65 (+0.9%) | 7,500 | -50 (-0.7%) |
| Group 2 conversion, roster only | C28 | 31.29% | **32.99%** | +1.70 pts | 33.56% | -0.57 pts |
| Group 2 HCPs / actual NBRx, all | C28 | 13,216 / 7,385 | **13,809 / 8,010** | +593 / +625 | 13,778 / 8,080 | +31 / -70 |
| Fixed top: doctors / NBRx | C28 | 9,601 / 6,875 | **4,805 / 5,483** | -4,796 / -1,392 | - | - |
| Medium Group 2: doctors / NBRx | C28 | 3,615 / 510 | **9,004 / 2,527** | +5,389 / +2,017 | - | - |
| Group 1 actual NBRx | C28 | 1,137 | **1,161** | +24 | - | - |
| New writers Group 2 HCPs / NBRx | C28 | 3,113 / 224 | **3,777 / 285** | +664 / +61 | 14,000 / 933 | -10,223 / -648 |

* Roster-only Group 2 NBRx vs best_v1_tv: +96 (C27) / +65 (C28), with -418 / -539 roster doctors and the same model; the change comes only from the rules (5,000 fixed top rows, optimizer picks within the doctor range and territory limit).
* Vs 3.1 iteration 2 (same rules, 3.1 model): roster-only Group 2 NBRx -210 (C27) / -50 (C28). The existing-writer universe is almost the same (29,470 / 30,327 doctors in the 3.0 backtest), so the gap reflects the two models' picks.
* Missing-from-roster doctors can be recommended but are always counted NOT ATTENDED; they explain most of the gap between the all-doctor and roster-only rows.
* New writers: the 3.0 best_v1_tv NW plan holds only 3,294 (C27) / 3,113 (C28) roster invitations, so the 14,000 budget is not reached; the 3.1 iteration 2 NW plan uses all 14,000. The new-writer rows are therefore not comparable with 3.1.

**Limits**

* Source tier 4 (pipeline Delta outputs); one prediction month per cohort. Actual NBRx is observational, so it shows association with the plan, not the effect of invitations.
* The best_v1_tv baseline has no roster split; it is compared with the roster-only rows.
* New writers reuse the best_v1_tv plan (NW_PLAN_SUFFIX best_v1_tv); the 3.0 non-writer universe (about 200K) is smaller than 3.1 (about 265K), so new-writer counts are not like-for-like.
* Very few doctors attend a speaker program in a month, so the ATTENDED rows are small samples; the doctor range is not binding for 0/1 levels.
