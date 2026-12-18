# F2F call plan: NBA 3.0 (3.0 rules) vs NBA 3.1 (best_v1), C27 and C28

*Written:* 17 Dec 2026. This file puts the two F2F plans we want to compare side by side:

* **NBA 3.0 as it was:** the NBA 3.0 model with the NBA 3.0 rules (top 5,000 doctors fixed at 1 call, up to 40 optimizer calls per territory for existing writers; new writers picked by the optimizer, up to 6 per territory). Full results: `f2f_optimization_results_nba_3_0.md` (this folder).
* **NBA 3.1 with everything new:** the NBA 3.1 model with the best_v1 rules (top 10,000 fixed at 1 call, up to 28 optimizer calls per territory; new writers = top 11 per territory by predicted NBRx). Full results: `12_Optimization_Shared/f2f_optimization_results.md`.

Both plans are checked the same way: we look at what the doctors really wrote (Kerendia NBRx) in the month after the plan, and whether reps really visited them. C27 = September 2026, C28 = October 2026. Difference = NBA 3.0 - NBA 3.1.

## In short

* **The full 3.1 plan finds more prescriptions.** Doctors on the 3.1 plan wrote 6,757 (Sep) and 9,228 (Oct) NBRx, against 6,378 and 8,838 for 3.0: about 380-390 more each month (+6% / +4%), with about 800-870 more calls. NBRx per call is about the same (0.249 vs 0.242; 0.339 vs 0.336).
* **Existing writers: a tie.** Both plans catch the same NBRx (6,255 vs 6,229; 8,617 vs 8,622) and both pass the test (recommended doctors who were not visited write more than visited doctors who were not recommended). 3.0 needs about 1,500 more calls for it, so 3.1 gets more NBRx per call (0.285 vs 0.265; 0.391 vs 0.367).
* **New writers: this is where 3.1 wins.** 3.1 finds 414 / 493 new prescribers against 130 / 173 for 3.0, and 502 / 611 NBRx against 149 / 216. It also uses more calls (5,137 vs 2,802), but even per call it is about 1.5-1.8x better (0.098 vs 0.053; 0.119 vs 0.077).
* **3.0's new-writer list fails the test** in both months (recommended, not visited: 4.43% / 5.58%; not recommended, visited: 4.87% / 5.79%). 3.1's passes clearly (+4.24 / +4.80 points).
* **Caution:** this shows which doctors write, not that the visits caused it. The two models also start from different doctor lists (see "Details for the team").

## 1. Existing writers

"Group 2" = doctors with 1 or more recommended calls; "Group 1" = 0 calls. "Wrote" = Kerendia NBRx > 0 in the prediction month. Conversion Rate = doctors who wrote / doctors.

**a) Plan size and calls**

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Fixed at 1 call (BH_ID) | C27 | 4,796 | 9,589 | -4,793 (-50.0%) |
|  | C28 | 4,797 | 9,569 | -4,772 (-49.9%) |
| Recommended calls | C27 | 23,503 | 21,967 | +1,536 (+7.0%) |
|  | C28 | 23,516 | 22,048 | +1,468 (+6.7%) |
| HCPs with 1+ calls (Group 2) | C27 | 16,870 | 17,449 | -579 (-3.3%) |
|  | C28 | 16,827 | 17,518 | -691 (-3.9%) |
| HCPs with 2 calls | C27 | 6,151 | 3,950 | +2,201 (+55.7%) |
|  | C28 | 6,210 | 3,933 | +2,277 (+57.9%) |

**b) Results of the recommended doctors (Group 2)**

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| HCPs who wrote | C27 | 3,784 | 3,805 | -21 (-0.6%) |
|  | C28 | 4,703 | 4,676 | +27 (+0.6%) |
| **Total Actual NBRx** | C27 | 6,229 | 6,255 | -26 (-0.4%) |
|  | C28 | 8,622 | 8,617 | +5 (+0.1%) |
| Conversion Rate | C27 | 22.43% | 21.81% | +0.62 pts |
|  | C28 | 27.95% | 26.69% | +1.26 pts |
| **NBRx per recommended call** | C27 | 0.265 | 0.285 | -0.020 |
|  | C28 | 0.367 | 0.391 | -0.024 |
| Fixed group: conversion | C27 | 46.83% | 34.87% | +11.96 pts |
|  | C28 | 56.49% | 43.03% | +13.46 pts |
| Fixed group: NBRx | C27 | 4,235 | 5,731 | -1,496 (-26.1%) |
|  | C28 | 5,975 | 7,976 | -2,001 (-25.1%) |
| Group 1 NBRx (0 calls) | C27 | 648 | 616 | +32 (+5.2%) |
|  | C28 | 970 | 988 | -18 (-1.8%) |
| Group 1 share of existing-writer NBRx | C27 | 9.42% | 8.97% | +0.46 pts |
|  | C28 | 10.11% | 10.29% | -0.17 pts |
| All existing-writer NBRx | C27 | 6,877 | 6,871 | +6 (+0.1%) |
|  | C28 | 9,592 | 9,605 | -13 (-0.1%) |

The fixed group is 5,000 doctors in 3.0 and 10,000 in 3.1, so its conversion and NBRx are not comparable one to one: the bigger 3.1 group reaches further down the list.

**c) The test: recommended vs visited**

| Group | Cohort | HCPs (3.0 / 3.1) | Conversion (3.0 / 3.1) | NBRx per HCP (3.0 / 3.1) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 6,572 / 6,618 | 32.15% / 32.03% | 0.579 / 0.576 |
|  | C28 | 6,917 / 7,019 | 37.36% / 37.47% | 0.759 / 0.758 |
| Recommended, not called | C27 | 10,298 / 10,831 | 16.23% / 15.56% | 0.235 / 0.226 |
|  | C28 | 9,910 / 10,499 | 21.38% / 19.49% | 0.340 / 0.314 |
| Not recommended, called | C27 | 1,867 / 1,792 | 10.18% / 10.10% | 0.123 / 0.123 |
|  | C28 | 2,171 / 2,096 | 13.91% / 12.50% | 0.181 / 0.159 |
| Not recommended, not called | C27 | 8,386 / 7,712 | 4.47% / 4.63% | 0.050 / 0.051 |
|  | C28 | 8,621 / 8,081 | 5.75% / 7.07% | 0.067 / 0.081 |

| Test: recommended not called minus not recommended called | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | +6.05 pts (passes) | +5.46 pts (passes) | +0.59 pts |
|  | C28 | +7.47 pts (passes) | +6.99 pts (passes) | +0.48 pts |

**d) Optimizer doctors (fixed group removed) and capped list**

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Optimizer HCPs with 1+ calls, called | C27 | 3,877 | 1,864 | +2,013 (+108.0%) |
|  | C28 | 4,114 | 2,027 | +2,087 (+103.0%) |
| &nbsp;&nbsp;conversion | C27 | 18.47% | 9.50% | +8.97 pts |
|  | C28 | 21.75% | 10.26% | +11.49 pts |
| Optimizer HCPs with 1+ calls, not called | C27 | 8,197 | 5,996 | +2,201 (+36.7%) |
|  | C28 | 7,916 | 5,922 | +1,994 (+33.7%) |
| &nbsp;&nbsp;conversion | C27 | 10.03% | 4.74% | +5.29 pts |
|  | C28 | 13.87% | 5.91% | +7.96 pts |
| Optimizer HCPs writing rate, 0 / 1 / 2 calls | C27 | 5.5% / 12.3% / 13.1% | 5.7% / 6.0% / 5.7% | |
|  | C28 | 7.4% / 15.8% / 17.3% | 8.2% / 7.3% / 6.7% | |
| Capped list (top 35 per territory): HCPs | C27 | 14,482 | 14,097 | +385 (+2.7%) |
|  | C28 | 14,396 | 14,061 | +335 (+2.4%) |
| Capped list: NBRx | C27 | 6,033 | 6,064 | -31 (-0.5%) |
|  | C28 | 8,366 | 8,334 | +32 (+0.4%) |

The 3.0 optimizer doctors look much stronger, but they are a different slice: in 3.0 the doctors ranked 5,001-10,000 are still in the optimizer, while in 3.1 they are already in the fixed group.

**What it means**

* **Same NBRx, fewer calls in 3.1.** Group 2 NBRx is the same within noise (-26 / +5), but 3.1 uses about 1,500 fewer calls each month, mostly because it gives far fewer second visits (3,950 vs 6,151 doctors with 2 calls in Sep).
* **Both plans pass the test**, 3.0 by a slightly wider margin (+6.05 / +7.47 vs +5.46 / +6.99 points).
* **Almost nothing valuable is left out by either plan:** about 9-10% of existing-writer NBRx comes from Group 1 in both.

## 2. New writers

New writers = doctors with no Kerendia NBRx in the 12 lookback months. "Wrote" = started writing in the prediction month. Reactivated = wrote Kerendia at some time before the lookback; brand new = never.

**a) Plan size and results of the recommended doctors (Group 2)**

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| New-writer candidates in the grid | C27 | 54,919 | 36,994 | +17,925 (+48.5%) |
|  | C28 | 52,079 | 37,979 | +14,100 (+37.1%) |
| Recommended calls | C27 | 2,802 | 5,137 | -2,335 (-45.5%) |
|  | C28 | 2,802 | 5,137 | -2,335 (-45.5%) |
| HCPs with 1+ calls (grid) | C27 | 2,371 | 5,026 | -2,655 (-52.8%) |
|  | C28 | 2,378 | 5,063 | -2,685 (-53.0%) |
| **HCPs who wrote** | C27 | 130 | 414 | -284 (-68.6%) |
|  | C28 | 173 | 493 | -320 (-64.9%) |
| Total Actual NBRx | C27 | 149 | 502 | -353 (-70.3%) |
|  | C28 | 216 | 611 | -395 (-64.6%) |
| Conversion Rate | C27 | 5.48% | 8.24% | -2.75 pts |
|  | C28 | 7.28% | 9.74% | -2.46 pts |
| NBRx per recommended call | C27 | 0.053 | 0.098 | -0.045 |
|  | C28 | 0.077 | 0.119 | -0.042 |
| All new-writer NBRx (candidates) | C27 | 1,100 | 1,299 | -199 (-15.3%) |
|  | C28 | 1,416 | 1,651 | -235 (-14.2%) |
| Group 2 share of new-writer NBRx | C27 | 13.55% | 38.65% | -25.10 pts |
|  | C28 | 15.25% | 37.01% | -21.75 pts |

**b) The test: recommended vs visited**

| Group | Cohort | HCPs (3.0 / 3.1) | Conversion (3.0 / 3.1) | NBRx per HCP (3.0 / 3.1) |
| --- | --- | --- | --- | --- |
| Recommended, called | C27 | 497 / 1,800 | 9.46% / 9.39% | 0.109 / 0.121 |
|  | C28 | 497 / 1,807 | 13.68% / 11.40% | 0.187 / 0.153 |
| Recommended, not called | C27 | 1,874 / 3,226 | 4.43% / 7.59% | 0.051 / 0.088 |
|  | C28 | 1,881 / 3,256 | 5.58% / 8.81% | 0.065 / 0.103 |
| Not recommended, called | C27 | 5,013 / 6,359 | 4.87% / 3.35% | 0.060 / 0.039 |
|  | C28 | 5,114 / 6,725 | 5.79% / 4.01% | 0.074 / 0.051 |
| Not recommended, not called | C27 | 47,535 / 25,609 | 1.24% / 1.93% | 0.014 / 0.022 |
|  | C28 | 44,587 / 26,191 | 1.61% / 2.34% | 0.018 / 0.027 |

| Test: recommended not called minus not recommended called | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Conversion difference | C27 | -0.44 pts (fails) | +4.24 pts (passes) | -4.68 pts |
|  | C28 | -0.21 pts (fails) | +4.80 pts (passes) | -5.01 pts |

**c) Writer type on the list (Group 2)**

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Reactivated share (HCPs) | C27 | 51.37% | 64.96% | -13.59 pts |
|  | C28 | 51.89% | 66.60% | -14.71 pts |
| Conversion, reactivated | C27 | 7.06% | 8.12% | -1.06 pts |
|  | C28 | 10.05% | 9.88% | +0.17 pts |
| Conversion, brand new | C27 | 3.82% | 8.46% | -4.64 pts |
|  | C28 | 4.28% | 9.46% | -5.18 pts |

**What it means**

* **3.1 finds about 3x more new prescribers** (414 vs 130; 493 vs 173). Part of this is the larger list (5,137 vs 2,802 calls), but 3.1 is also better per call (0.098 vs 0.053; 0.119 vs 0.077 NBRx), and the gap is far above the noise (2 x the square root of the 3.1 count is about 45-50 NBRx).
* **3.0's new-writer list does no better than chance:** the doctors it recommends but reps did not visit write slightly less often than the doctors reps visited off-plan. 3.1's list passes clearly.
* **The difference is mainly in brand-new doctors:** 3.0's brand-new picks convert at 3.8% / 4.3%, 3.1's at 8.5% / 9.5%.

## 3. Full plan (existing + new writers, Group 2)

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| HCPs on the plan | C27 | 19,241 | 22,475 | -3,234 (-14.4%) |
|  | C28 | 19,205 | 22,581 | -3,376 (-15.0%) |
| Recommended calls | C27 | 26,305 | 27,104 | -799 (-2.9%) |
|  | C28 | 26,318 | 27,185 | -867 (-3.2%) |
| HCPs on the plan who wrote | C27 | 3,914 | 4,219 | -305 (-7.2%) |
|  | C28 | 4,876 | 5,169 | -293 (-5.7%) |
| **NBRx of HCPs on the plan** | C27 | 6,378 | 6,757 | -379 (-5.6%) |
|  | C28 | 8,838 | 9,228 | -390 (-4.2%) |
| NBRx per recommended call | C27 | 0.242 | 0.249 | -0.007 |
|  | C28 | 0.336 | 0.339 | -0.004 |

The 3.1 plan covers about 3,300 more doctors with about 800 more calls (fewer second visits, more new writers) and catches about 380-390 more NBRx each month. The whole gain comes from new writers; on existing writers the two plans are level.

## Details for the team

**Runs**

| Item | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) |
| --- | --- | --- |
| Job / run | Job 705649357121991, run 315114115209586 (17 Dec 2026, 15:01-15:45 UTC) | Job 76904572586914, run 128041265908407 (16 Dec 2026, 19:28-19:37 UTC; steps 03-04 only, 02 output reused) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B, `iteration_5_2238/lgb_tweedie/round_B/model_files/` |
| Settings | `TOP_FIXED_EXISTING_WRITERS` 5000, `EW_TERR_CALL_LIMIT` 40, `NW_SELECTION` optimizer, `NW_TERR_CALL_LIMIT` 6, `NW_CALL_BUDGET` 3000 (existing-writer budget 15,000 default) | `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 (existing-writer budget 15,000 default) |
| Doctor list | 3.0 selected-features snapshot, duplicates removed: 230,127 (C27) / 231,412 (C28); existing writer = V7 NBRx in the lookback | 3.1 model data, 294,726 doctors; existing writer from the target table |
| Outputs ("OUT") | `.../combined_2026_12_11_new38_prod/f2f_optimization/nba_3_0/lgb_tweedie_f583_round_B/<c27/c28>/` | `.../combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` |

Same for both: actual NBRx from `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (summed over the prediction month), calls from `CPH_DB_PROD.MODEL_V2.FACT_CALL`, the same roster, territories and optimizer / backtest notebooks (`12_Optimization_Shared/03_01`-`04_04`).

**Sources per table**

* Sections 1a-1c and 3: `OUT/<cohort>/call_metric_backtest_existing_writers` (one row per `PRESCRIBER_CATEGORY` x `TOTAL_F2F` x `CALL_FLAG`; High = fixed group, Medium = optimizer). Recommended calls = sum of `TOTAL_F2F` in `nbrx_results_after_optimization_w_pred_value_only_existing_writers`.
* Section 1d: same grid (Medium rows); capped list = `nbrx_results_after_optimization_and_capping_only_existing_writers_capped_35_per_terr` (distinct BH_ID, sum of `ACTUAL_NBRX_PREDICTION` over rows).
* Sections 2 and 3: `OUT/<cohort>/call_metric_backtest_new_writers_by_calls` (`WRITER_TYPE` ALL / REACTIVATED / BRAND_NEW, `CALL_GROUP` 0 / 1+); new-writer calls = sum of `TOTAL_F2F` in `nbrx_results_after_optimization_w_pred_value_only_new_writers`.
* Full plan = existing-writer Group 2 + new-writer Group 2 (HCPs, writers, NBRx) and existing + new calls.

**Caveats**

* The doctor lists differ: 3.0 has about 22% fewer doctors (230,127 vs 294,726) and its writer split comes from the Rx table, 3.1's from the target table. Existing writers end up close (27,123 vs 26,953 in C27) but new-writer candidates differ a lot (54,919 vs 36,994).
* The fixed group size differs (5,000 vs 10,000), so the fixed-group and optimizer-only rows compare different slices of doctors.
* The 3.0 model ran with scikit-learn 1.7.2, not the 1.3.0 it was logged with.
* Reps choose whom to visit, so "called vs not called" is not a causal test.

**Checks run**

* All numbers were recomputed on 17 Dec 2026 from the output tables of both runs with one script. They match the two results files: e.g. 3.0 Group 2 6,229 / 8,622 NBRx and 23,503 / 23,516 calls; 3.1 Group 2 6,255 / 8,617 NBRx, 21,967 / 22,048 calls, capped list 14,097 / 6,064 and 14,061 / 8,334, new writers 414 / 493 writers.
* Group 1 + Group 2 NBRx = all existing-writer NBRx in every column (e.g. 3.0 C27: 648 + 6,229 = 6,877).
* Full plan totals = sums of the existing and new-writer rows (e.g. 3.1 C27: 6,255 + 502 = 6,757 NBRx; 21,967 + 5,137 = 27,104 calls).
