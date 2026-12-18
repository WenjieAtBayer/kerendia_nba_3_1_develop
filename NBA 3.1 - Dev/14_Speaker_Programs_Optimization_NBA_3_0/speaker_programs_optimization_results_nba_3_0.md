# Speaker program plan backtest with actual NBRx, existing writers uncapped (C27 and C28): NBA 3.0 model with the NBA 3.0 rules

*Written:* 17 Dec 2026, layout aligned with `13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md` on 18 Dec 2026. **NBA 3.0 Speaker program results with the NBA 3.0 rules** (fixed top 5,000 rows, optimizer picks 20% of the other existing writers and 20% of new-writer candidates, national budget, no territory limit). Sections 1-4 follow the layout of the 3.1 file `12_Optimization_Shared/speaker_programs_optimization_results.md`. Section 5 compares with NBA 3.1 best_v1 (full comparison: `speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md`, this folder).

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 576894356004848 (`NBA 3.0 Speaker programs optimization c27 c28 (3.0 rules)`), run 226955196383253 (17 Dec 2026, 20:22-20:45 UTC, all 18 tasks SUCCESS). Smoke run before: 731694743346256 |
| Steps | Per cohort: `14_Speaker_Programs_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and scikit-learn 1.7.2; logged with 1.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` speaker, scenarios 0/1, `OPT_SUFFIX` rules_3_0, `TOP_FIXED_EXISTING_WRITERS` 5000; national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| HCP universe | NBA 3.0 selected-features snapshot per cohort, exact duplicates removed: 230,127 doctors (C27), 231,412 (C28). Existing writer = Kerendia NBRx in the V7 Rx table in the 12 lookback months |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Attended | Attended a Kerendia speaker program in the prediction month (`CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM`, ATND = ATTENDED; 475 doctors in Sep, 720 in Oct nationally). Shown as `CALL_FLAG` = Called (attended) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 5K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended invitations: 0 / 1) x `CALL_FLAG` (Called = attended). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended invitations; Group 2 = 1 or more recommended invitations, which includes the fixed top 5K (1 invitation each).

### C27

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 5 | 1 | 1 | 0.200 | 20.00% |
| NOT ATTENDED | 17,857 | 1,461 | 1,811 | 0.101 | 8.18% |
| **Total** | **17,862** | **1,462** | **1,812** | **0.101** | **8.18%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 24 | 14 | 43 | 1.792 | 58.33% |
| NOT ATTENDED | 9,237 | 2,873 | 5,022 | 0.544 | 31.10% |
| **Total** | **9,261** | **2,887** | **5,065** | **0.547** | **31.17%** |

### C28

**Group 1: Recommended Invitations = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 50 | 8 | 9 | 0.180 | 16.00% |
| NOT ATTENDED | 18,212 | 1,936 | 2,455 | 0.135 | 10.63% |
| **Total** | **18,262** | **1,944** | **2,464** | **0.135** | **10.65%** |

**Group 2: Recommended Invitations > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| ATTENDED | 44 | 21 | 39 | 0.886 | 47.73% |
| NOT ATTENDED | 9,313 | 3,536 | 7,089 | 0.761 | 37.97% |
| **Total** | **9,357** | **3,557** | **7,128** | **0.762** | **38.01%** |

### A note on Group 2

Group 2 includes the **fixed top 5K** doctors (4,796 BH_IDs in C27, 4,792 in C28; 5,000 HCP x territory rows each). They convert at 46.79% (C27) and 56.66% (C28) and write 62% / 62% of all existing-writer NBRx (4,231 of 6,877; 5,966 of 9,592). Group 2 for **optimizer doctors only** (fixed top 5K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 5K, separately for attended and not attended. C27: 24 - 12 = 12 attended and 9,237 - 4,784 = 4,453 not attended. C28: 44 - 19 = 25 attended and 9,313 - 4,773 = 4,540 not attended. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | ATTENDED | 12 | 6 | 7 | 0.583 | 50.00% |
| C27 | NOT ATTENDED | 4,453 | 637 | 827 | 0.186 | 14.30% |
| C28 | ATTENDED | 25 | 10 | 12 | 0.480 | 40.00% |
| C28 | NOT ATTENDED | 4,540 | 832 | 1,150 | 0.253 | 18.33% |

**Writer-type columns for existing writers.** In the 3.0 data the existing-writer flag itself comes from V7 NBRx in the lookback, so `PREDICTED_NEW_WRITER` = 0 in both cohorts and the new / reactivated / brand-new rates are empty (null).

### A note on invitation fill (why 3.0 uses about as many invitations as 3.1 with the same settings)

Speaker programs use a national budget (20% of the other doctors, no territory limit), so the number of invitations is set by the rule, not by the model: 3.0 recommends 9,465 / 9,565 existing-writer invitations and NBA 3.1 round_B 9,438 / 9,587 with the same settings. The small difference comes from the different number of optimizer doctors (3.0: 22,327 / 22,827; 3.1: 22,190 / 22,936). Compare the two models on NBRx per invitation.

Source: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` for this run and for the 3.1 round_B run.

## 2. New writers (0 and 1+ recommended invitations, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer, 16,372 (C27) / 15,606 (C28) (3.0 new writers with predicted NBRx > 0.01, aligned to a roster territory). Group 2 = the 20% picked by the optimizer. One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 10 | 2 | 2 | 0.200 | 20.00% |
| All new writers | NOT ATTENDED | 13,088 | 413 | 467 | 0.036 | 3.16% |
| **All new writers** | **Total** | **13,098** | **415** | **469** | **0.036** | **3.17%** |
| Reactivated | ATTENDED | 9 | 2 | 2 | 0.222 | 22.22% |
| Reactivated | NOT ATTENDED | 9,652 | 309 | 353 | 0.037 | 3.20% |
| **Reactivated** | **Total** | **9,661** | **311** | **355** | **0.037** | **3.22%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,436 | 104 | 114 | 0.033 | 3.03% |
| **Brand new** | **Total** | **3,437** | **104** | **114** | **0.033** | **3.03%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 4 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,270 | 172 | 201 | 0.061 | 5.26% |
| **All new writers** | **Total** | **3,274** | **172** | **201** | **0.061** | **5.25%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,528 | 144 | 169 | 0.067 | 5.70% |
| **Reactivated** | **Total** | **2,531** | **144** | **169** | **0.067** | **5.69%** |
| Brand new | ATTENDED | 1 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 742 | 28 | 32 | 0.043 | 3.77% |
| **Brand new** | **Total** | **743** | **28** | **32** | **0.043** | **3.77%** |

### C28

**Group 1: Recommended Invitations = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 28 | 5 | 5 | 0.179 | 17.86% |
| All new writers | NOT ATTENDED | 12,457 | 530 | 625 | 0.050 | 4.25% |
| **All new writers** | **Total** | **12,485** | **535** | **630** | **0.050** | **4.29%** |
| Reactivated | ATTENDED | 22 | 5 | 5 | 0.227 | 22.73% |
| Reactivated | NOT ATTENDED | 9,333 | 424 | 495 | 0.053 | 4.54% |
| **Reactivated** | **Total** | **9,355** | **429** | **500** | **0.053** | **4.59%** |
| Brand new | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 3,124 | 106 | 130 | 0.042 | 3.39% |
| **Brand new** | **Total** | **3,130** | **106** | **130** | **0.042** | **3.39%** |

**Group 2: Recommended Invitations > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | ATTENDED | 6 | 0 | 0 | 0.000 | 0.00% |
| All new writers | NOT ATTENDED | 3,115 | 214 | 263 | 0.084 | 6.87% |
| **All new writers** | **Total** | **3,121** | **214** | **263** | **0.084** | **6.86%** |
| Reactivated | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Reactivated | NOT ATTENDED | 2,411 | 162 | 190 | 0.079 | 6.72% |
| **Reactivated** | **Total** | **2,414** | **162** | **190** | **0.079** | **6.71%** |
| Brand new | ATTENDED | 3 | 0 | 0 | 0.000 | 0.00% |
| Brand new | NOT ATTENDED | 704 | 52 | 73 | 0.104 | 7.39% |
| **Brand new** | **Total** | **707** | **52** | **73** | **0.103** | **7.36%** |

**Notes on the new-writer tables**

* Attended vs not attended: in Group 2, attended doctors convert at 0.00% vs 5.26% in C27 and 0.00% vs 6.87% in C28. In Group 1: 20.00% vs 3.16% and 17.86% vs 4.25%.

## 3. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.0 universe (selected-features snapshot, duplicates removed) | 230,127 | 231,412 | |
| 2-3 | Speaker program scenarios, 2 per doctor (01), and predicted NBRx + HCP value (02) | 230,127 (460,254 rows) | 231,412 (462,824 rows) | 0 |
| 4 | Split by `WRITER_GROUP` (V7 Kerendia NBRx in the 12 lookback months) | Existing 29,667 / New 200,460 | Existing 30,284 / New 201,128 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,347 | 29,892 | 320 / 392 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID), 467 territories | 27,620 (27,619 BH_ID), 467 territories | 2,223 / 2,272 dropped: all territories off roster |
| E3 | **Fixed top 5K at 1 invitation** (top 5,000 rows by predicted NBRx) | **4,796 BH_ID (5,000 rows)** | **4,792 BH_ID (5,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 22,327 | 22,827 | Split, 4,796 + 22,327 = 27,123 |
| E5 | After the optimizer (03_02) | 27,123 BH_ID: 0 invitations 17,862, 1 invitation 9,261; 9,465 invitations | 27,619: 0 invitations 18,262, 1 invitation 9,357; 9,565 invitations | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 27,123 | 27,619 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 8,684 (8,868 rows, 4,959 NBRx) | 8,714 (8,896 rows, 6,907 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 18,545 | 17,705 | 181,915 / 183,423 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 18,113 | 17,263 | 432 / 442 dropped: no territory |
| N3 | Core pharma roster (04_01) | 16,372 (16,372 BH_ID), 467 territories | 15,608 (15,606 BH_ID), 467 territories | 1,741 / 1,655 dropped: all territories off roster |
| N4 | Optimizer picks 20% of candidates (national budget, no territory limit) (04_02) | 16,372 BH_ID: 0 invitations 13,098, 1 invitation 3,274 (3,274 invitations) | 15,606: 0 invitations 12,485, 1 invitation 3,121 (3,121 invitations) | 0 |
| N6 | New-writer grid, 1+ invitations | 3,274 | 3,121 | 0 / 0 dropped |
| N6' | New-writer grid, 0 invitations | 13,098 | 12,485 | 0 / 0 dropped |

## 4. Insights

* **The fixed top 5K drive the existing-writer result.** They are 18% / 17% of existing writers but write 62% / 62% of existing-writer NBRx (4,231 of 6,877; 5,966 of 9,592). Their conversion rate is 46.79% / 56.66%.
* **Optimizer doctors by recommended invitations (0 / 1):** writing rate 8.2% / 14.4% (C27) and 10.6% / 18.4% (C28).
* **Existing-writer test** (recommended not attended minus not recommended attended): +11.10 / +21.97 points. The attended groups are tiny (a few dozen doctors), so this test cannot be read for speaker programs.
* **0-invitation existing writers:** 1,462 / 1,944 of them wrote, 1,812 / 2,464 NBRx (26.3% / 25.7% of existing-writer NBRx).
* **New writers:** Group 2 converts at 5.25% / 6.86% against 3.17% / 4.29% for Group 1, and writes 30% / 29% of all new-writer NBRx. Test: -14.74 / -10.99 points (fails in both months).
* **Reactivated vs brand new on the list:** 5.69% vs 3.77% (C27), 6.71% vs 7.36% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the invitations caused it.

## 5. Comparison with NBA 3.1 best_v1

The comparison we use is NBA 3.0 with the 3.0 rules (this file) against NBA 3.1 with the best_v1 rules (`12_Optimization_Shared/speaker_programs_optimization_results.md`, run 143295590056987). All tables, the test and the details are in `speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md` (this folder). Key numbers (Group 2 = doctors with 1+ recommended invitations; difference = 3.0 - 3.1):

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,065 | 6,145 | -1,080 (-17.6%) |
|  | C28 | 7,128 | 8,564 | -1,436 (-16.8%) |
| Existing writers: invitations | C27 | 9,465 | 13,474 | -4,009 (-29.8%) |
|  | C28 | 9,565 | 13,626 | -4,061 (-29.8%) |
| New writers: doctors who wrote | C27 | 172 | 696 | -524 |
|  | C28 | 214 | 852 | -638 |
| New writers: NBRx | C27 | 201 | 828 | -627 |
|  | C28 | 263 | 1,060 | -797 |
| New writers: invitations | C27 | 3,274 | 13,252 | -9,978 |
|  | C28 | 3,121 | 13,816 | -10,695 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,266 | 6,973 | -1,707 (-24.5%) |
|  | C28 | 7,391 | 9,624 | -2,233 (-23.2%) |
| Full plan: invitations | C27 | 12,739 | 26,726 | -13,987 (-52.3%) |
|  | C28 | 12,686 | 27,442 | -14,756 (-53.8%) |
| Existing writers: test (rec. not attended minus not rec. attended) | C27 | +11.10 pts (passes) | -0.43 pts (fails) | +11.53 pts |
|  | C28 | +21.97 pts (passes) | +31.70 pts (passes) | -9.73 pts |
| New writers: test | C27 | -14.74 pts (fails) | +0.90 pts (passes) | -15.64 pts |
|  | C28 | -10.99 pts (fails) | +3.56 pts (passes) | -14.54 pts |
| Full plan: NBRx per recommended invitation | C27 | 0.413 | 0.261 | +0.152 |
|  | C28 | 0.583 | 0.351 | +0.232 |

* **3.1 gets more NBRx** (+1,707 / +2,233) **but with about twice the invitations** (26,726 vs 12,739 in Sep).
* **Per invitation, 3.0 is higher** (0.413 vs 0.261; 0.583 vs 0.351), mostly because a longer list reaches doctors who write less.
* **The attendance tests cannot be read:** only a few dozen doctors attended in each group.

### For reference: NBA 3.1 with the same 3.0 rules

This earlier comparison keeps the rules the same in both runs, so it shows the effect of the model alone. NBA 3.1 round_B = `12_Optimization_Shared/Speaker_programs_results_lgb_tweedie_round_B_c27_c28.md` (16 Dec 2026, same rules as this file).

| Metric | Cohort | NBA 3.0 | NBA 3.1 round_B | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,065 | 5,479 | -414 (-7.6%) |
|  | C28 | 7,128 | 7,689 | -561 (-7.3%) |
| Existing writers: invitations | C27 | 9,465 | 9,438 | +27 (+0.3%) |
|  | C28 | 9,565 | 9,587 | -22 (-0.2%) |
| New writers: doctors who wrote | C27 | 172 | 696 | -524 |
|  | C28 | 214 | 852 | -638 |
| New writers: NBRx | C27 | 201 | 828 | -627 |
|  | C28 | 263 | 1,060 | -797 |
| New writers: invitations | C27 | 3,274 | 13,252 | -9,978 |
|  | C28 | 3,121 | 13,816 | -10,695 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,266 | 6,307 | -1,041 (-16.5%) |
|  | C28 | 7,391 | 8,749 | -1,358 (-15.5%) |
| Full plan: invitations | C27 | 12,739 | 22,690 | -9,951 (-43.9%) |
|  | C28 | 12,686 | 23,403 | -10,717 (-45.8%) |
| Existing writers: test (rec. not attended minus not rec. attended) | C27 | +11.10 pts (passes) | +0.90 pts (passes) | +10.20 pts |
|  | C28 | +21.97 pts (passes) | +28.86 pts (passes) | -6.89 pts |
| New writers: test | C27 | -14.74 pts (fails) | +0.90 pts (passes) | -15.64 pts |
|  | C28 | -10.99 pts (fails) | +3.56 pts (passes) | -14.54 pts |
| Full plan: NBRx per recommended invitation | C27 | 0.413 | 0.278 | +0.135 |
|  | C28 | 0.583 | 0.374 | +0.209 |

* **With the same rules, 3.1 gets +414 / +561 existing-writer NBRx for about the same invitations.**
* For new writers the same 20% rule gives a much bigger 3.1 list (13,252 vs 3,274 invitations), because 3.1 has many more candidates above the 0.01 threshold.

## 6. Checks run

* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (27,123 / 27,619).
* High Prescriber rows only have 1 recommended invitation, and their doctors = the fixed group (4,796 / 4,792 BH_IDs, 5,000 rows each).
* E3 + E4 = E2 (4,796 + 22,327 = 27,123; 4,792 + 22,827 = 27,619).
* Optimizer picks = exactly 20% of the other existing writers (4,465 of 22,327; 4,565 of 22,827) and of the new-writer candidates (3,274 of 16,372; 3,121 of 15,606); every doctor gets at most 1 invitation.
* The new-writer grid keeps every candidate (16,372 / 15,606 = optimizer output): in 3.0 the new-writer flag itself means no V7 NBRx in the lookback.
* New-writer grid: reactivated + brand new = All in every row.
* All tables in this file were recomputed from the OUT tables on 18 Dec 2026.
