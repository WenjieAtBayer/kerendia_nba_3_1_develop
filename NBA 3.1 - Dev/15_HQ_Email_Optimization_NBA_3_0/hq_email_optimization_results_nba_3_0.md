# HQ email plan with NBA 3.0 and the NBA 3.0 rules (C27 and C28)

*Written:* 17 Dec 2026. Technical details are at the end, in "Details for the team". The comparison with NBA 3.1 best_v1 is in `hq_email_optimization_comparison_nba_3_0_vs_3_1.md` (this folder).

We rebuilt the HQ email plan (0, 1, 3 or 6 emails per doctor) with the old NBA 3.0 model and the NBA 3.0 rules for September (C27) and October (C28) 2026, and checked it the same way as the NBA 3.1 plan. NBA 3.0 rules: the top 5,000 existing-writer rows fixed at 1 email; up to 40 emails per territory and 20,000 in total for the other existing writers; for new writers up to 9 per territory and 5,000 in total, chosen by the optimizer.

## In short

* **The 3.0 model barely reacts to emails.** The average predicted NBRx is the same with 0, 1, 3 or 6 emails (0.0270 in Sep), and the prediction changes at all for only about a third of the doctors (79,719 of 230,127). This is the main finding and explains the rest.
* **So the optimizer cannot pick well.** Existing writers it picks write at 9.2% / 12.5%, the same as those it leaves out (9.7% / 12.1%). New doctors on its list start writing at 4.2% / 6.7%, about the same as off the list (4.2% / 5.6%).
* **The list still holds 78% of existing-writer NBRx**, but that comes from the fixed top 5,000 (4,221 / 5,957 of the 5,338 / 7,495 NBRx on the list).
* **The new-writer list is tiny:** 499 / 450 doctors (about 5 emails each, 2,462 / 2,321 emails), well under the 5,000 budget, most likely because the model sees no gain for most doctors.

## 1. Doctors who already prescribe Kerendia (existing writers)

| Group | Cohort | Doctors | Wrote | Conversion | NBRx |
| --- | --- | --- | --- | --- | --- |
| Fixed top group | C27 | 4,784 | 2,236 | 46.74% | 4,221 |
|  | C28 | 4,791 | 2,706 | 56.48% | 5,957 |
| Picked by the optimizer | C27 | 9,516 | 875 | 9.20% | 1,117 |
|  | C28 | 9,642 | 1,203 | 12.48% | 1,538 |
| Not picked | C27 | 12,823 | 1,238 | 9.65% | 1,539 |
|  | C28 | 13,186 | 1,592 | 12.07% | 2,097 |
| All existing writers | C27 | 27,123 | 4,349 | 16.03% | 6,877 |
|  | C28 | 27,619 | 5,501 | 19.92% | 9,592 |

| Metric | C27 | C28 |
| --- | --- | --- |
| Doctors on the list (fixed + picked) | 14,300 | 14,433 |
| Recommended emails | 23,031 | 23,073 |
| Doctors on the list who wrote | 3,111 | 3,909 |
| Conversion on the list | 21.76% | 27.08% |
| **NBRx of doctors on the list** | 5,338 | 7,495 |
| NBRx per recommended email | 0.232 | 0.325 |
| Share of all existing-writer NBRx on the list | 77.62% | 78.14% |

Emails per optimizer doctor: 6,071 / 6,161 doctors get 1, 2,943 / 3,029 get 3, 502 / 452 get 6 (C27 / C28).

**The test: on the list vs emailed**

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, emailed | C27 | 6,918 | 1,587 | 22.94% |
|  | C28 | 8,553 | 2,382 | 27.85% |
| On the list, not emailed | C27 | 7,382 | 1,524 | 20.64% |
|  | C28 | 5,880 | 1,527 | 25.97% |
| Not on the list, emailed | C27 | 5,819 | 631 | 10.84% |
|  | C28 | 7,677 | 947 | 12.34% |
| Not on the list, not emailed | C27 | 7,004 | 607 | 8.67% |
|  | C28 | 5,509 | 645 | 11.71% |

Test (on the list, not emailed minus not on the list, emailed): +9.80 points in Sep, +13.63 in Oct. It passes, but because of the fixed top 5,000; the optimizer part alone does not beat the doctors left out (see the first table).

## 2. Doctors who do not prescribe Kerendia yet (new writers)

| Metric | C27 | C28 |
| --- | --- | --- |
| New-writer candidates (grid) | 12,122 | 11,492 |
| Recommended emails | 2,462 | 2,321 |
| Doctors on the list | 499 | 450 |
| **Doctors on the list who started writing** | 21 | 30 |
| Conversion on the list | 4.21% | 6.67% |
| Conversion not on the list | 4.22% | 5.57% |
| NBRx of doctors on the list | 25 | 39 |
| NBRx per recommended email | 0.010 | 0.017 |
| Share of all new-writer NBRx on the list | 4.24% | 5.02% |
| Reactivated doctors on the list (conversion) | 391 (3.58%) | 352 (7.39%) |
| Brand-new doctors on the list (conversion) | 108 (6.48%) | 98 (4.08%) |

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, emailed | C27 | 231 | 6 | 2.60% |
|  | C28 | 250 | 17 | 6.80% |
| On the list, not emailed | C27 | 268 | 15 | 5.60% |
|  | C28 | 200 | 13 | 6.50% |
| Not on the list, emailed | C27 | 4,993 | 229 | 4.59% |
|  | C28 | 5,830 | 332 | 5.69% |
| Not on the list, not emailed | C27 | 6,630 | 262 | 3.95% |
|  | C28 | 5,212 | 283 | 5.43% |

Test (on the list, not emailed minus not on the list, emailed): +1.01 points in Sep, +0.81 in Oct. Within noise: with 268 / 200 doctors, one writer more or less moves the rate by 0.4-0.5 points.

## 3. What it means

* **The NBA 3.0 email plan is mostly the fixed top 5,000.** Beyond them, the optimizer picks doctors no better than chance, because the 3.0 model gives almost no gain for an email.
* **This is not a bug in our rerun:** the smoke run showed the same (equal average prediction for all 4 scenarios), and the speaker channel with the same 3.0 setup reacts normally.

## Details for the team

| Item | Value |
| --- | --- |
| Job / run | Job 880161805935260 (`NBA 3.0 HQ email optimization c27 c28 (3.0 rules)`), run 220741525238506 (17 Dec 2026, 20:22-21:00 UTC, all 18 tasks SUCCESS). Smoke run before: 737612292329319 (5,000 doctors, SUCCESS) |
| Notebooks | Per cohort: `15_HQ_Email_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (ran on scikit-learn 1.7.2, logged with 1.3.0; lightgbm 4.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` hq_email, scenarios 0/1/3/6, `TOP_FIXED_EXISTING_WRITERS` 5000, `OPT_SUFFIX` rules_3_0, `NW_SELECTION` optimizer; NBA 3.0 limits from `CHANNEL_RULES` in `00_settings` (existing 40 per territory / 20,000; new 9 per territory / 5,000) |
| Doctor list | NBA 3.0 snapshot, duplicates removed: 230,127 (C27) / 231,412 (C28) doctors |
| Actual NBRx and emails | Same sources as the NBA 3.1 file (`KERENDIA_LAAD_BASED_LRX_V7`; HQ emails sent in the prediction month) |
| Outputs ("OUT") | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/hq_email_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` |

**Sources:** as in `12_Optimization_Shared/hq_email_optimization_results.md`.

**Checks run (17 Dec 2026)**

* Step 02 output `counterfactuals_w_hcp_value`: 230,127 / 231,412 doctors, 4 rows each (0/1/3/6), no missing predictions. Average predicted NBRx by scenario 0.02698 / 0.02698 / 0.02697 / 0.02697 (C27) and 0.02595 / 0.02595 / 0.02594 / 0.02595 (C28). The prediction differs across scenarios for 79,719 / 79,427 doctors.
* Fixed rows = 5,000 (4,784 / 4,791 doctors). Optimizer emails for existing writers 18,031 / 18,073 (under 20,000), at most 40 per territory, at most 6 per doctor. New-writer emails 2,462 / 2,321 (under 5,000), at most 9 per territory.
* Fixed + picked + not picked = all existing writers (4,784 + 9,516 + 12,823 = 27,123). The new-writer grid keeps every candidate (12,122 / 11,492 = optimizer output).
