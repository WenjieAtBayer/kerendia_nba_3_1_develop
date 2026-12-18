# HQ email plan backtest with actual NBRx, existing writers uncapped (C27 and C28): NBA 3.0 model with the NBA 3.0 rules

*Written:* 17 Dec 2026, layout aligned with `13_F2F_Optimization_NBA_3_0/f2f_optimization_results_nba_3_0.md` on 18 Dec 2026. **NBA 3.0 HQ email results with the NBA 3.0 rules** (fixed top 5,000 rows at 1 email, up to 40 optimizer emails per territory and 20,000 in total for existing writers; optimizer with up to 9 per territory and 5,000 in total for new writers). Sections 1-4 follow the layout of the 3.1 file `12_Optimization_Shared/hq_email_optimization_results.md`. Section 5 compares with NBA 3.1 best_v1 (full comparison: `hq_email_optimization_comparison_nba_3_0_vs_3_1.md`, this folder).

## Run and definitions

| Item | Value |
| --- | --- |
| Job / run | Job 880161805935260 (`NBA 3.0 HQ email optimization c27 c28 (3.0 rules)`), run 220741525238506 (17 Dec 2026, 20:22-21:00 UTC, all 18 tasks SUCCESS). Smoke run before: 737612292329319 |
| Steps | Per cohort: `15_HQ_Email_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM, `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (scored with lightgbm 4.3.0 and scikit-learn 1.7.2; logged with 1.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` hq_email, scenarios 0/1/3/6, `OPT_SUFFIX` rules_3_0, `TOP_FIXED_EXISTING_WRITERS` 5000, `NW_SELECTION` optimizer; limits from `CHANNEL_RULES` in `00_settings` (existing 40 per territory / 20,000; new 9 per territory / 5,000) |
| HCP universe | NBA 3.0 selected-features snapshot per cohort, exact duplicates removed: 230,127 doctors (C27), 231,412 (C28). Existing writer = Kerendia NBRx in the V7 Rx table in the 12 lookback months |
| Cohorts | C27: prediction month Sep 2026, lookback Aug 2025-Jul 2026. C28: prediction month Oct 2026, lookback Sep 2025-Aug 2026 |
| Actual NBRx | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (weekly), summed over the prediction month |
| Emailed | Got at least one HQ email in the prediction month (same source as `HQ_email_results_lgb_tweedie_round_B_c27_c28.md`; 72,197 emails sent in Sep, 76,970 in Oct). Shown as `CALL_FLAG` = Called (emailed) / Not Called |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` ("OUT"). Tables used: `call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, and the optimizer outputs for the funnel |

**Grid columns** are the same as in the F2F results files (`HCPS`, `HCPS_WITH_NBRX`, `ACTUAL_NBRX`, `AVG_NBRX`, `CONVERSION_RATE`, writer-type columns, `COHORT_ID`). One row per `PRESCRIBER_CATEGORY` (High = **fixed top 5K**, Medium = optimizer) x `TOTAL_F2F` (here the number of recommended emails: 0 / 1 / 3 / 6) x `CALL_FLAG` (Called = emailed). HCP level = BH_ID; a doctor in several territories takes its highest recommendation.

"Wrote" below = Kerendia NBRx > 0 in the prediction month. NBRx per HCP = Total Actual NBRx / Total HCPs; Conversion Rate = HCPs who Wrote / Total HCPs.

## 1. Existing writers (uncapped)

Source: `OUT/<cohort>/call_metric_backtest_existing_writers`. Group 1 = 0 recommended emails; Group 2 = 1 or more recommended emails, which includes the fixed top 5K (1 email each).

### C27

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 5,819 | 631 | 787 | 0.135 | 10.84% |
| NOT EMAILED | 7,004 | 607 | 752 | 0.107 | 8.67% |
| **Total** | **12,823** | **1,238** | **1,539** | **0.120** | **9.65%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 6,918 | 1,587 | 2,750 | 0.398 | 22.94% |
| NOT EMAILED | 7,382 | 1,524 | 2,588 | 0.351 | 20.64% |
| **Total** | **14,300** | **3,111** | **5,338** | **0.373** | **21.76%** |

### C28

**Group 1: Recommended Emails = 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 7,677 | 947 | 1,228 | 0.160 | 12.34% |
| NOT EMAILED | 5,509 | 645 | 869 | 0.158 | 11.71% |
| **Total** | **13,186** | **1,592** | **2,097** | **0.159** | **12.07%** |

**Group 2: Recommended Emails > 0**

| CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|
| EMAILED | 8,553 | 2,382 | 4,740 | 0.554 | 27.85% |
| NOT EMAILED | 5,880 | 1,527 | 2,755 | 0.469 | 25.97% |
| **Total** | **14,433** | **3,909** | **7,495** | **0.519** | **27.08%** |

### A note on Group 2

Group 2 includes the **fixed top 5K** doctors (4,784 BH_IDs in C27, 4,791 in C28; 5,000 HCP x territory rows each). They convert at 46.74% (C27) and 56.48% (C28) and write 61% / 62% of all existing-writer NBRx (4,221 of 6,877; 5,957 of 9,592). Group 2 for **optimizer doctors only** (fixed top 5K removed):

**How the doctor counts below are worked out.** Group 2 doctors minus the fixed top 5K, separately for emailed and not emailed. C27: 6,918 - 2,536 = 4,382 emailed and 7,382 - 2,248 = 5,134 not emailed. C28: 8,553 - 2,981 = 5,572 emailed and 5,880 - 1,810 = 4,070 not emailed. Writers and NBRx are taken away in the same way.

| Cohort | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| C27 | EMAILED | 4,382 | 410 | 519 | 0.118 | 9.36% |
| C27 | NOT EMAILED | 5,134 | 465 | 598 | 0.116 | 9.06% |
| C28 | EMAILED | 5,572 | 696 | 906 | 0.163 | 12.49% |
| C28 | NOT EMAILED | 4,070 | 507 | 632 | 0.155 | 12.46% |

**Writer-type columns for existing writers.** In the 3.0 data the existing-writer flag itself comes from V7 NBRx in the lookback, so `PREDICTED_NEW_WRITER` = 0 in both cohorts and the new / reactivated / brand-new rates are empty (null).

### A note on email fill (why 3.0 uses about as many emails as 3.1 with the same settings)

The NBA 3.0 email limits (40 per territory, 20,000 in total) are **upper limits, not targets**: the optimizer only gives an email when the model predicts it adds NBRx. With the same settings, 3.0 recommends 23,031 / 23,073 existing-writer emails and NBA 3.1 round_B 23,290 / 23,295, so the fill is almost the same (about 1% fewer for 3.0). The 3.0 model barely reacts to emails (average predicted NBRx is the same for 0, 1, 3 and 6 emails to 4 decimals), so where it places the optimizer emails is close to arbitrary. Compare the two models on NBRx per email, not on total emails.

Source: `OUT/<cohort>/nbrx_results_after_optimization_w_pred_value_only_existing_writers` for this run and for the 3.1 round_B run.

## 2. New writers (0 and 1+ recommended emails, by writer type)

Source: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls`. Population: new-writer candidates after the optimizer, 12,122 (C27) / 11,492 (C28) (3.0 new writers with predicted NBRx > 0.01, aligned to a roster territory). Group 2 = the doctors the optimizer gives 1, 3 or 6 emails. One row per BH_ID. **Reactivated** = Kerendia claim at any time up to the end of the lookback; **brand new** = never.

### C27

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 4,993 | 229 | 266 | 0.053 | 4.59% |
| All new writers | NOT EMAILED | 6,630 | 262 | 298 | 0.045 | 3.95% |
| **All new writers** | **Total** | **11,623** | **491** | **564** | **0.049** | **4.22%** |
| Reactivated | EMAILED | 4,035 | 185 | 215 | 0.053 | 4.58% |
| Reactivated | NOT EMAILED | 4,772 | 207 | 237 | 0.050 | 4.34% |
| **Reactivated** | **Total** | **8,807** | **392** | **452** | **0.051** | **4.45%** |
| Brand new | EMAILED | 958 | 44 | 51 | 0.053 | 4.59% |
| Brand new | NOT EMAILED | 1,858 | 55 | 61 | 0.033 | 2.96% |
| **Brand new** | **Total** | **2,816** | **99** | **112** | **0.040** | **3.52%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 231 | 6 | 9 | 0.039 | 2.60% |
| All new writers | NOT EMAILED | 268 | 15 | 16 | 0.060 | 5.60% |
| **All new writers** | **Total** | **499** | **21** | **25** | **0.050** | **4.21%** |
| Reactivated | EMAILED | 196 | 5 | 8 | 0.041 | 2.55% |
| Reactivated | NOT EMAILED | 195 | 9 | 10 | 0.051 | 4.62% |
| **Reactivated** | **Total** | **391** | **14** | **18** | **0.046** | **3.58%** |
| Brand new | EMAILED | 35 | 1 | 1 | 0.029 | 2.86% |
| Brand new | NOT EMAILED | 73 | 6 | 6 | 0.082 | 8.22% |
| **Brand new** | **Total** | **108** | **7** | **7** | **0.065** | **6.48%** |

### C28

**Group 1: Recommended Emails = 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 5,830 | 332 | 407 | 0.070 | 5.69% |
| All new writers | NOT EMAILED | 5,212 | 283 | 331 | 0.064 | 5.43% |
| **All new writers** | **Total** | **11,042** | **615** | **738** | **0.067** | **5.57%** |
| Reactivated | EMAILED | 4,531 | 270 | 317 | 0.070 | 5.96% |
| Reactivated | NOT EMAILED | 3,921 | 214 | 255 | 0.065 | 5.46% |
| **Reactivated** | **Total** | **8,452** | **484** | **572** | **0.068** | **5.73%** |
| Brand new | EMAILED | 1,299 | 62 | 90 | 0.069 | 4.77% |
| Brand new | NOT EMAILED | 1,291 | 69 | 76 | 0.059 | 5.34% |
| **Brand new** | **Total** | **2,590** | **131** | **166** | **0.064** | **5.06%** |

**Group 2: Recommended Emails > 0**

| WRITER_TYPE | CALL_STATUS | Total HCPs | HCPs who Wrote Kerendia | Total Actual NBRx | NBRx per HCP | Conversion Rate |
|---|---|---|---|---|---|---|
| All new writers | EMAILED | 250 | 17 | 26 | 0.104 | 6.80% |
| All new writers | NOT EMAILED | 200 | 13 | 13 | 0.065 | 6.50% |
| **All new writers** | **Total** | **450** | **30** | **39** | **0.087** | **6.67%** |
| Reactivated | EMAILED | 200 | 13 | 16 | 0.080 | 6.50% |
| Reactivated | NOT EMAILED | 152 | 13 | 13 | 0.086 | 8.55% |
| **Reactivated** | **Total** | **352** | **26** | **29** | **0.082** | **7.39%** |
| Brand new | EMAILED | 50 | 4 | 10 | 0.200 | 8.00% |
| Brand new | NOT EMAILED | 48 | 0 | 0 | 0.000 | 0.00% |
| **Brand new** | **Total** | **98** | **4** | **10** | **0.102** | **4.08%** |

**Notes on the new-writer tables**

* Emailed vs not emailed: in Group 2, emailed doctors convert at 2.60% vs 5.60% in C27 and 6.80% vs 6.50% in C28. In Group 1: 4.59% vs 3.95% and 5.69% vs 5.43%.

## 3. HCP funnel, start to end

Counts are distinct doctors (PROVIDER_ID) unless marked BH_ID. Each step reconciles with the one before it.

| # | Stage (notebook) | C27 | C28 | Dropped here and why |
| --- | --- | --- | --- | --- |
| 1 | NBA 3.0 universe (selected-features snapshot, duplicates removed) | 230,127 | 231,412 | |
| 2-3 | HQ email scenarios, 4 per doctor (01), and predicted NBRx + HCP value (02) | 230,127 (920,508 rows) | 231,412 (925,648 rows) | 0 |
| 4 | Split by `WRITER_GROUP` (V7 Kerendia NBRx in the 12 lookback months) | Existing 29,667 / New 200,460 | Existing 30,284 / New 201,128 | Split, no drop |
| **Existing writers** | | | | |
| E1 | Territory alignment (03_01) | 29,347 | 29,892 | 320 / 392 dropped: no territory (`existing_writers_terr_alignment_not_found`) |
| E2 | Core pharma roster (03_01) | 27,124 (27,123 BH_ID), 467 territories | 27,620 (27,619 BH_ID), 467 territories | 2,223 / 2,272 dropped: all territories off roster |
| E3 | **Fixed top 5K at 1 email** (top 5,000 rows by predicted NBRx) | **4,784 BH_ID (5,000 rows)** | **4,791 BH_ID (5,000 rows)** | Split. Rows > doctors because some doctors have several territories |
| E4 | Optimizer input (rest) | 22,339 | 22,828 | Split, 4,784 + 22,339 = 27,123 |
| E5 | After the optimizer (03_02) | 27,123 BH_ID: 0 emails 12,823, 1 email 10,855, 3 emails 2,943, 6 emails 502; 23,031 emails | 27,619: 0 emails 13,186, 1 email 10,952, 3 emails 3,029, 6 emails 452; 23,073 emails | 0 |
| E6 | Uncapped grid (`call_metric_backtest_existing_writers`) | 27,123 | 27,619 | 0 |
| E6' | For reference: capped list (top 35 per territory) | 12,860 (13,066 rows, 5,158 NBRx) | 12,931 (13,135 rows, 7,229 NBRx) | Not used here |
| **New writers** | | | | |
| N1 | Any scenario predicts > 0.01 NBRx (04_01) | 13,729 | 13,070 | 186,731 / 188,058 below the threshold (business rule) |
| N2 | Territory alignment (04_01) | 13,419 | 12,741 | 310 / 329 dropped: no territory |
| N3 | Core pharma roster (04_01) | 12,122 (12,122 BH_ID), 467 territories | 11,494 (11,492 BH_ID), 467 territories | 1,297 / 1,247 dropped: all territories off roster |
| N4 | Optimizer, up to 9 per territory and 5,000 in total (04_02) | 12,122 BH_ID: 0 emails 11,623, 1 email 50, 3 emails 105, 6 emails 344 (2,462 emails) | 11,492: 0 emails 11,042, 1 email 34, 3 emails 83, 6 emails 333 (2,321 emails) | 0 |
| N6 | New-writer grid, 1+ emails | 499 | 450 | 0 / 0 dropped |
| N6' | New-writer grid, 0 emails | 11,623 | 11,042 | 0 / 0 dropped |

## 4. Insights

* **The fixed top 5K drive the existing-writer result.** They are 18% / 17% of existing writers but write 61% / 62% of existing-writer NBRx (4,221 of 6,877; 5,957 of 9,592). Their conversion rate is 46.74% / 56.48%.
* **Optimizer doctors by recommended emails (0 / 1 / 3 / 6):** writing rate 9.7% / 9.2% / 8.9% / 11.0% (C27) and 12.1% / 12.2% / 12.8% / 14.8% (C28).
* **Existing-writer test** (recommended not emailed minus not recommended emailed): +9.80 / +13.63 points.
* **0-email existing writers:** 1,238 / 1,592 of them wrote, 1,539 / 2,097 NBRx (22.4% / 21.9% of existing-writer NBRx).
* **New writers:** Group 2 converts at 4.21% / 6.67% against 4.22% / 5.57% for Group 1, and writes 4% / 5% of all new-writer NBRx. Test: +1.01 / +0.81 points (passes).
* **Reactivated vs brand new on the list:** 3.58% vs 6.48% (C27), 7.39% vs 4.08% (C28). Small cells, read with care.
* **C28 is higher than C27 in almost every cell**, as in F2F, partly because the Rx table gives more NBRx in October.
* **Caution:** the results show which doctors on the plan write, not that the emails caused it.

## 5. Comparison with NBA 3.1 best_v1

The comparison we use is NBA 3.0 with the 3.0 rules (this file) against NBA 3.1 with the best_v1 rules (`12_Optimization_Shared/hq_email_optimization_results.md`, run 664565266035964). All tables, the test and the details are in `hq_email_optimization_comparison_nba_3_0_vs_3_1.md` (this folder). Key numbers (Group 2 = doctors with 1+ recommended emails; difference = 3.0 - 3.1):

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,338 | 6,377 | -1,039 (-16.3%) |
|  | C28 | 7,495 | 8,842 | -1,347 (-15.2%) |
| Existing writers: emails | C27 | 23,031 | 22,728 | +303 (+1.3%) |
|  | C28 | 23,073 | 22,731 | +342 (+1.5%) |
| New writers: doctors who wrote | C27 | 21 | 414 | -393 |
|  | C28 | 30 | 495 | -465 |
| New writers: NBRx | C27 | 25 | 501 | -476 |
|  | C28 | 39 | 614 | -575 |
| New writers: emails | C27 | 2,462 | 5,137 | -2,675 |
|  | C28 | 2,321 | 5,137 | -2,816 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,363 | 6,878 | -1,515 (-22.0%) |
|  | C28 | 7,534 | 9,456 | -1,922 (-20.3%) |
| Full plan: emails | C27 | 25,493 | 27,865 | -2,372 (-8.5%) |
|  | C28 | 25,394 | 27,868 | -2,474 (-8.9%) |
| Existing writers: test (rec. not emailed minus not rec. emailed) | C27 | +9.80 pts (passes) | +12.26 pts (passes) | -2.46 pts |
|  | C28 | +13.63 pts (passes) | +14.83 pts (passes) | -1.19 pts |
| New writers: test | C27 | +1.01 pts (passes) | +5.83 pts (passes) | -4.82 pts |
|  | C28 | +0.81 pts (passes) | +7.05 pts (passes) | -6.24 pts |
| Full plan: NBRx per recommended email | C27 | 0.210 | 0.247 | -0.036 |
|  | C28 | 0.297 | 0.339 | -0.043 |

* **Existing writers: 3.1 is better.** About 1,000-1,350 more NBRx on the list (+15-16%) with about the same emails.
* **New writers: 3.1 is clearly better.** About 15-20x more new prescribers (414 / 495 vs 21 / 30).
* **Full plan:** 3.1 catches about 1,500-1,900 more NBRx per month with 9% more emails.

### For reference: NBA 3.1 with the same 3.0 rules

This earlier comparison keeps the rules the same in both runs, so it shows the effect of the model alone. NBA 3.1 round_B = `12_Optimization_Shared/HQ_email_results_lgb_tweedie_round_B_c27_c28.md` (16 Dec 2026, same rules as this file).

| Metric | Cohort | NBA 3.0 | NBA 3.1 round_B | Difference |
| --- | --- | --- | --- | --- |
| Existing writers: Group 2 NBRx | C27 | 5,338 | 5,843 | -505 (-8.6%) |
|  | C28 | 7,495 | 8,005 | -510 (-6.4%) |
| Existing writers: emails | C27 | 23,031 | 23,290 | -259 (-1.1%) |
|  | C28 | 23,073 | 23,295 | -222 (-1.0%) |
| New writers: doctors who wrote | C27 | 21 | 170 | -149 |
|  | C28 | 30 | 223 | -193 |
| New writers: NBRx | C27 | 25 | 195 | -170 |
|  | C28 | 39 | 278 | -239 |
| New writers: emails | C27 | 2,462 | 4,201 | -1,739 |
|  | C28 | 2,321 | 4,202 | -1,881 |
| **Full plan: NBRx of doctors on the plan** | C27 | 5,363 | 6,038 | -675 (-11.2%) |
|  | C28 | 7,534 | 8,283 | -749 (-9.0%) |
| Full plan: emails | C27 | 25,493 | 27,491 | -1,998 (-7.3%) |
|  | C28 | 25,394 | 27,497 | -2,103 (-7.6%) |
| Existing writers: test (rec. not emailed minus not rec. emailed) | C27 | +9.80 pts (passes) | +8.21 pts (passes) | +1.59 pts |
|  | C28 | +13.63 pts (passes) | +8.99 pts (passes) | +4.64 pts |
| New writers: test | C27 | +1.01 pts (passes) | +1.05 pts (passes) | -0.04 pts |
|  | C28 | +0.81 pts (passes) | +1.54 pts (passes) | -0.73 pts |
| Full plan: NBRx per recommended email | C27 | 0.210 | 0.220 | -0.009 |
|  | C28 | 0.297 | 0.301 | -0.005 |

* **With the same rules, 3.1 still does better:** +505 / +510 NBRx for existing writers with about the same emails, and 170 / 223 new prescribers against 21 / 30.
* So most of the new-writer gain comes from the model, and the rest of the best_v1 gain comes from the rules.

## 6. Checks run

* Sum of `HCPS` in the existing-writer grid = distinct BH_IDs after the optimizer (27,123 / 27,619).
* High Prescriber rows only have 1 recommended email, and their doctors = the fixed group (4,784 / 4,791 BH_IDs, 5,000 rows each).
* E3 + E4 = E2 (4,784 + 22,339 = 27,123; 4,791 + 22,828 = 27,619).
* Optimizer emails for existing writers 18,031 / 18,073 (under 20,000), at most 40 per territory, at most 6 per doctor. New-writer emails 2,462 / 2,321 (under 5,000), at most 9 per territory.
* The new-writer grid keeps every candidate (12,122 / 11,492 = optimizer output): in 3.0 the new-writer flag itself means no V7 NBRx in the lookback.
* New-writer grid: reactivated + brand new = All in every row.
* All tables in this file were recomputed from the OUT tables on 18 Dec 2026.
