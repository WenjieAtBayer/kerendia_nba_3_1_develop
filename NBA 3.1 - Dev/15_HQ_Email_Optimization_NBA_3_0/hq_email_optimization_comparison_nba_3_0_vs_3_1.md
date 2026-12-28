# HQ email plan: NBA 3.0 (3.0 rules) vs NBA 3.1 (best_v1), C27 and C28

*Written:* 17 Dec 2026. This file puts the two HQ email plans side by side:

* **NBA 3.0 as it was:** NBA 3.0 model, top 5,000 fixed at 1 email, up to 40 optimizer emails per territory for existing writers, new writers chosen by the optimizer (up to 9 per territory). Full results: `hq_email_optimization_results_nba_3_0.md` (this folder).
* **NBA 3.1 with the new rules:** NBA 3.1 model, top 10,000 fixed at 1 email, up to 28 optimizer emails per territory, new writers = top 11 per territory by predicted NBRx. Full results: `12_Optimization_Shared/hq_email_optimization_results.md`.

Both are checked the same way, on what doctors really wrote in September (C27) and October (C28) 2026. Difference = NBA 3.0 - NBA 3.1.

## In short

* **3.1 is clearly better for HQ email.** With about 2,400 more emails per month (+9%), the 3.1 list catches 1,515 / 1,922 more NBRx (+28% / +26%) and more NBRx per email (0.247 vs 0.210; 0.339 vs 0.297).
* **Existing writers:** about the same number of emails (22,728 vs 23,031), but 3.1's list catches 1,039 / 1,347 more NBRx, mostly because its fixed group is twice as big.
* **New writers: the biggest gap.** 3.1 finds 414 / 495 new prescribers against 21 / 30 for 3.0. The 3.0 list is no better than chance (4.21% on the list vs 4.22% off it in Sep).
* **Why:** the 3.0 model barely reacts to emails (same average prediction for 0, 1, 3 or 6 emails), so its optimizer has almost nothing to work with. 3.1's new-writer list is ranked by predicted NBRx, which does not need the model to react to emails.
* **Caution:** this shows which doctors write, not that the emails caused it.

## 1. Side by side

| Metric | Cohort | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) | Difference |
| --- | --- | --- | --- | --- |
| Existing: doctors on the list | C27 | 14,300 | 18,987 | -4,687 (-24.7%) |
|  | C28 | 14,433 | 19,157 | -4,724 (-24.7%) |
| Existing: recommended emails | C27 | 23,031 | 22,728 | +303 (+1.3%) |
|  | C28 | 23,073 | 22,731 | +342 (+1.5%) |
| Existing: doctors on the list who wrote | C27 | 3,111 | 3,909 | -798 (-20.4%) |
|  | C28 | 3,909 | 4,858 | -949 (-19.5%) |
| **Existing: NBRx on the list** | C27 | 5,338 | 6,377 | -1,039 (-16.3%) |
|  | C28 | 7,495 | 8,842 | -1,347 (-15.2%) |
| Existing: NBRx per email | C27 | 0.232 | 0.281 | -0.049 |
|  | C28 | 0.325 | 0.389 | -0.064 |
| Existing: picked by optimizer / not picked, conversion | C27 | 9.20% / 9.65% | 6.02% / 5.45% |  |
|  | C28 | 12.48% / 12.07% | 7.71% / 7.62% |  |
| Existing: test (on list not emailed minus off list emailed) | C27 | +9.80 pts | +12.26 pts | -2.46 pts |
|  | C28 | +13.63 pts | +14.83 pts | -1.20 pts |
| New: candidates | C27 | 12,122 | 36,531 | -24,409 (-66.8%) |
|  | C28 | 11,492 | 37,506 | -26,014 (-69.4%) |
| New: doctors on the list | C27 | 499 | 5,026 | -4,527 (-90.1%) |
|  | C28 | 450 | 5,063 | -4,613 (-91.1%) |
| New: recommended emails | C27 | 2,462 | 5,137 | -2,675 (-52.1%) |
|  | C28 | 2,321 | 5,137 | -2,816 (-54.8%) |
| **New: doctors who started writing** | C27 | 21 | 414 | -393 (-94.9%) |
|  | C28 | 30 | 495 | -465 (-93.9%) |
| New: NBRx on the list | C27 | 25 | 501 | -476 (-95.0%) |
|  | C28 | 39 | 614 | -575 (-93.6%) |
| New: conversion on / not on the list | C27 | 4.21% / 4.22% | 8.24% / 2.23% |  |
|  | C28 | 6.67% / 5.57% | 9.78% / 2.68% |  |
| New: test (on list not emailed minus off list emailed) | C27 | +1.01 pts | +5.83 pts | -4.82 pts |
|  | C28 | +0.81 pts | +7.05 pts | -6.24 pts |
| **Full plan: NBRx on the list** | C27 | 5,363 | 6,878 | -1,515 (-22.0%) |
|  | C28 | 7,534 | 9,456 | -1,922 (-20.3%) |
| Full plan: emails | C27 | 25,493 | 27,865 | -2,372 (-8.5%) |
|  | C28 | 25,394 | 27,868 | -2,474 (-8.9%) |
| Full plan: NBRx per email | C27 | 0.210 | 0.247 | -0.036 |
|  | C28 | 0.297 | 0.339 | -0.043 |

## 2. What it means

* **For existing writers, most of the gain is the bigger fixed group.** The fixed top 10,000 bring 5,730 / 7,977 NBRx in 3.1 against 4,221 / 5,957 for the top 5,000 in 3.0. In both models the optimizer's extra picks write about as often as the doctors left out, so neither model shows that the optimizer adds much for emails.
* **For new writers, 3.1 works and 3.0 does not.** 3.1's list starts writers at about 3.7x the off-list rate; 3.0's list is at the off-list rate.
* **3.1 sends the emails to different doctors:** 1 email to many doctors (8,111 get 1 in Sep), instead of 3.0's mix with more 3- and 6-email doctors (2,943 get 3 and 502 get 6, against 1,088 and 198 in 3.1).

## 3. Decision needed

* **Use NBA 3.1 best_v1 for the HQ email plan.** Nothing in this backtest favours 3.0.
* **Whether to keep the optimizer step for existing writers** or simply rank by predicted NBRx, as for new writers, since the optimizer picks are no better than the doctors it leaves out in either model.

## Details for the team

| Item | NBA 3.0 (3.0 rules) | NBA 3.1 (best_v1) |
| --- | --- | --- |
| Job / run | Job 880161805935260, run 220741525238506 (17 Dec 2026, 20:22-21:00 UTC) | Job 484870218088653, run 664565266035964 (17 Dec 2026, 20:00-20:09 UTC; steps 03-04 only, 02 output from run 135006168654050) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 |
| Settings | `TOP_FIXED_EXISTING_WRITERS` 5000, existing 40 per territory / 20,000, `NW_SELECTION` optimizer, new 9 per territory / 5,000 | `TOP_FIXED_EXISTING_WRITERS` 10000, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 |
| Doctor list | 230,127 / 231,412 (3.0 snapshot) | 294,726 (3.1 model data) |
| Outputs | `.../combined_2026_12_11_new38_prod/hq_email_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` | `.../combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` |

Same for both: actual NBRx from `KERENDIA_LAAD_BASED_LRX_V7`, HQ emails sent in the prediction month, and the shared notebooks `12_Optimization_Shared/03_01`-`04_04`.

**Checks run (17 Dec 2026):** all numbers recomputed from the output tables of both runs with one script. Full plan = existing + new (e.g. 3.1 C27: 6,377 + 501 = 6,878 NBRx; 22,728 + 5,137 = 27,865 emails).

**Caveats:** different doctor lists and writer definitions (3.0 from the Rx table, 3.1 from the target table); 3.0 model ran on scikit-learn 1.7.2 instead of the logged 1.3.0; who gets an email is not random.
