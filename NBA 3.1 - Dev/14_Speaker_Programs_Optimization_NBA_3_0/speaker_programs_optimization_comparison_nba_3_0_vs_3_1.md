# Speaker program plan: NBA 3.0 (3.0 rules) vs NBA 3.1 (best_v1), C27 and C28

*Written:* 17 Dec 2026. This file puts the two speaker program plans side by side:

* **NBA 3.0 as it was:** NBA 3.0 model, top 5,000 fixed, optimizer picks 20% of the other doctors. Full results: `speaker_programs_optimization_results_nba_3_0.md` (this folder).
* **NBA 3.1 with the new rules:** NBA 3.1 model, top 10,000 fixed, optimizer picks 20% of the other doctors. Full results: `12_Optimization_Shared/speaker_programs_optimization_results.md`.

Both are checked the same way, on what doctors really wrote in September (C27) and October (C28) 2026. Difference = NBA 3.0 - NBA 3.1.

## In short

* **The two plans have very different sizes, so totals are not a fair race.** 3.1 recommends about twice as many invitations (26,726 vs 12,739 in Sep), because its fixed group is twice as big and the 3.1 model passes 4x more new doctors over the 0.01 threshold (66,107 vs 16,372).
* **3.1's list holds more of the prescriptions:** 89% of existing-writer NBRx (3.0: 74%) and 54-56% of new-writer NBRx (3.0: 30%). Partly because it is bigger.
* **3.1 separates new doctors better:** on its list new doctors start writing 4.3x / 4.5x as often as off it (3.0: 1.7x / 1.6x).
* **Neither plan can show that programs work:** only 475 (Sep) and 720 (Oct) doctors attended a Kerendia program in the whole country, so a few dozen per list.
* **Both lists are much larger than real program capacity.** If only a few hundred doctors can attend per month, what matters is the order at the top of the list, which this backtest does not test.

## 1. Side by side

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing: doctors on the list | C27 | 9,261 | 13,053 | -3,792 (-29.1%) |
|  | C28 | 9,357 | 13,190 | -3,833 (-29.1%) |
| Existing: recommended invitations | C27 | 9,465 | 13,474 | -4,009 (-29.8%) |
|  | C28 | 9,565 | 13,626 | -4,061 (-29.8%) |
| Existing: doctors on the list who wrote | C27 | 2,887 | 3,680 | -793 (-21.5%) |
|  | C28 | 3,557 | 4,612 | -1,055 (-22.9%) |
| **Existing: NBRx on the list** | C27 | 5,065 | 6,145 | -1,080 (-17.6%) |
|  | C28 | 7,128 | 8,564 | -1,436 (-16.8%) |
| Existing: NBRx per invitation | C27 | 0.535 | 0.456 | +0.079 |
|  | C28 | 0.745 | 0.629 | +0.117 |
| Existing: conversion on / not on the list | C27 | 31.17% / 8.18% | 28.19% / 4.77% |  |
|  | C28 | 38.01% / 10.65% | 34.97% / 6.18% |  |
| Existing: share of NBRx on the list | C27 | 73.65% | 89.43% | -15.78 pts |
|  | C28 | 74.31% | 89.16% | -14.85 pts |
| New: candidates | C27 | 16,372 | 66,107 | -49,735 (-75.2%) |
|  | C28 | 15,606 | 69,067 | -53,461 (-77.4%) |
| New: doctors on the list | C27 | 3,274 | 13,181 | -9,907 (-75.2%) |
|  | C28 | 3,121 | 13,811 | -10,690 (-77.4%) |
| **New: doctors who started writing** | C27 | 172 | 696 | -524 (-75.3%) |
|  | C28 | 214 | 852 | -638 (-74.9%) |
| New: NBRx on the list | C27 | 201 | 828 | -627 (-75.7%) |
|  | C28 | 263 | 1,060 | -797 (-75.2%) |
| New: conversion on / not on the list | C27 | 5.25% / 3.17% | 5.28% / 1.23% |  |
|  | C28 | 6.86% / 4.29% | 6.17% / 1.36% |  |
| New: share of NBRx on the list | C27 | 30.00% | 53.87% | -23.87 pts |
|  | C28 | 29.45% | 56.05% | -26.60 pts |
| **Full plan: NBRx on the list** | C27 | 5,266 | 6,973 | -1,707 (-24.5%) |
|  | C28 | 7,391 | 9,624 | -2,233 (-23.2%) |
| Full plan: invitations | C27 | 12,739 | 26,726 | -13,987 (-52.3%) |
|  | C28 | 12,686 | 27,442 | -14,756 (-53.8%) |
| Full plan: NBRx per invitation | C27 | 0.413 | 0.261 | +0.152 |
|  | C28 | 0.583 | 0.351 | +0.232 |

## 2. What it means

* **More invitations, more prescriptions caught, less per invitation.** 3.1 catches about 1,700 / 2,200 more NBRx, but with about 14,000 more invitations, so per invitation 3.0 looks better (0.413 vs 0.261). This is mostly list size: a longer list always reaches doctors who write less.
* **Ranking quality looks better in 3.1**, mainly for new doctors (4.3x vs 1.7x between on and off the list). For existing writers both lists rank well; 3.1's off-list doctors write less (4.8% vs 8.2%), because its bigger list takes more of the good ones.
* **Attendance:** 21-64 attending doctors per list in 3.1 and 4-44 in 3.0. Too few in both to say anything about the program effect (details in the two results files).

## 3. Decision needed

* **How many invitations can really happen per month?** Real attendance is a few hundred doctors. If that is the limit, we should compare the two plans on their top few hundred doctors, not on lists of 13,000-27,000.
* **Whether to keep speaker programs in the monthly plan** while the backtest cannot judge them, or wait for the uplift model work.

## Details for the team

| Item | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) |
| --- | --- | --- |
| Job / run | Job 576894356004848, run 226955196383253 (17 Dec 2026, 20:22-20:45 UTC) | Job 995194408809754, run 143295590056987 (17 Dec 2026, 20:00-20:06 UTC; steps 03-04 only, 02 output from run 402411861519820) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 |
| Settings | `TOP_FIXED_EXISTING_WRITERS` 5000, 20% national budget, threshold 0.01 | `TOP_FIXED_EXISTING_WRITERS` 10000, 20% national budget, threshold 0.01 |
| Doctor list | 230,127 / 231,412 (3.0 snapshot) | 294,726 (3.1 model data) |
| Outputs | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` | `.../combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` |

Same for both: actual NBRx from `KERENDIA_LAAD_BASED_LRX_V7`, attendance from `ANLT_BASE_FACT_EVNT_PRSNL_PROM`, and the shared notebooks `12_Optimization_Shared/03_01`-`04_04`.

**Checks run (17 Dec 2026):** all numbers recomputed from the output tables of both runs with one script (`call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_*`). Full plan = existing + new (e.g. 3.1 C27: 6,145 + 828 = 6,973 NBRx; 13,474 + 13,252 = 26,726 invitations). Existing writers are close in both (27,123 vs 26,953 in C27), new-writer candidates are not (see above).

**Caveats:** different doctor lists and writer definitions (3.0 from the Rx table, 3.1 from the target table); 3.0 model ran on scikit-learn 1.7.2 instead of the logged 1.3.0; who attends is not random.
