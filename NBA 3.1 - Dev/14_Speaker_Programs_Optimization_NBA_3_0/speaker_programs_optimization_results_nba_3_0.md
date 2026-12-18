# Speaker program plan with NBA 3.0 and the NBA 3.0 rules (C27 and C28)

*Written:* 17 Dec 2026. Technical details are at the end, in "Details for the team". The comparison with NBA 3.1 best_v1 is in `speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md` (this folder).

We rebuilt the speaker program plan (invite a doctor: 0 or 1) with the old NBA 3.0 model and the NBA 3.0 rules for September (C27) and October (C28) 2026, and checked it the same way as the NBA 3.1 plan: what the doctors really wrote and whether they really attended. NBA 3.0 rules: the top 5,000 existing-writer rows fixed on the list, and the optimizer picks 20% of the other doctors (national budget, no territory limit).

## In short

* **The list picks doctors who write more.** Existing writers on the list wrote 31% (Sep) and 38% (Oct) of the time, against 8% / 11% for those not on it. New doctors on the list started writing at 5.3% / 6.9%, against 3.2% / 4.3% off the list.
* **The 3.0 model has a much smaller new-writer pool:** only 16,372 / 15,606 new doctors pass the 0.01 predicted-NBRx threshold (3.1: 66,107 / 69,067), so its 20% list is small (3,274 / 3,121 doctors).
* **We cannot tell if programs help:** only 24-44 doctors on the existing-writer list and 4-6 on the new-writer list really attended.
* **Unlike for emails, the 3.0 model does react to programs:** an invitation raises the average predicted NBRx from 0.0270 to 0.0293 (Sep), and the prediction changes for almost every doctor.

## 1. Doctors who already prescribe Kerendia (existing writers)

| Group | Cohort | Doctors | Wrote | Conversion | NBRx |
| --- | --- | --- | --- | --- | --- |
| Fixed top group | C27 | 4,796 | 2,244 | 46.79% | 4,231 |
|  | C28 | 4,792 | 2,715 | 56.66% | 5,966 |
| Picked by the optimizer | C27 | 4,465 | 643 | 14.40% | 834 |
|  | C28 | 4,565 | 842 | 18.44% | 1,162 |
| Not picked | C27 | 17,862 | 1,462 | 8.18% | 1,812 |
|  | C28 | 18,262 | 1,944 | 10.65% | 2,464 |
| All existing writers | C27 | 27,123 | 4,349 | 16.03% | 6,877 |
|  | C28 | 27,619 | 5,501 | 19.92% | 9,592 |

| Metric | C27 | C28 |
| --- | --- | --- |
| Doctors on the list (fixed + picked) | 9,261 | 9,357 |
| Recommended invitations | 9,465 | 9,565 |
| Doctors on the list who wrote | 2,887 | 3,557 |
| Conversion on the list | 31.17% | 38.01% |
| **NBRx of doctors on the list** | 5,065 | 7,128 |
| NBRx per recommended invitation | 0.535 | 0.745 |
| Share of all existing-writer NBRx on the list | 73.65% | 74.31% |

**Did attending help?**

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, attended | C27 | 24 | 14 | 58.33% |
|  | C28 | 44 | 21 | 47.73% |
| On the list, did not attend | C27 | 9,237 | 2,873 | 31.10% |
|  | C28 | 9,313 | 3,536 | 37.97% |
| Not on the list, attended | C27 | 5 | 1 | 20.00% |
|  | C28 | 50 | 8 | 16.00% |
| Not on the list, did not attend | C27 | 17,857 | 1,461 | 8.18% |
|  | C28 | 18,212 | 1,936 | 10.63% |

Test (on the list, did not attend minus not on the list, attended): +11.10 points in Sep, +21.97 in Oct, but based on only 5 / 50 attending doctors off the list.

## 2. Doctors who do not prescribe Kerendia yet (new writers)

| Metric | C27 | C28 |
| --- | --- | --- |
| New-writer candidates (grid) | 16,372 | 15,606 |
| Recommended invitations | 3,274 | 3,121 |
| Doctors on the list | 3,274 | 3,121 |
| **Doctors on the list who started writing** | 172 | 214 |
| Conversion on the list | 5.25% | 6.86% |
| Conversion not on the list | 3.17% | 4.29% |
| NBRx of doctors on the list | 201 | 263 |
| NBRx per recommended invitation | 0.061 | 0.084 |
| Share of all new-writer NBRx on the list | 30.00% | 29.45% |
| Reactivated doctors on the list (conversion) | 2,531 (5.69%) | 2,414 (6.71%) |
| Brand-new doctors on the list (conversion) | 743 (3.77%) | 707 (7.36%) |

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, attended | C27 | 4 | 0 | 0.00% |
|  | C28 | 6 | 0 | 0.00% |
| On the list, did not attend | C27 | 3,270 | 172 | 5.26% |
|  | C28 | 3,115 | 214 | 6.87% |
| Not on the list, attended | C27 | 10 | 2 | 20.00% |
|  | C28 | 28 | 5 | 17.86% |
| Not on the list, did not attend | C27 | 13,088 | 413 | 3.16% |
|  | C28 | 12,457 | 530 | 4.25% |

Test (on the list, did not attend minus not on the list, attended): -14.74 points in Sep, -10.99 in Oct. This fails, but it compares against only 10 / 28 attending doctors, so it says little.

## 3. What it means

* **The 3.0 plan ranks existing writers well** (31% / 38% on the list vs 8% / 11% off it) and holds about 74% of existing-writer NBRx.
* **Its new-writer list is weaker:** on-list doctors start writing about 1.6-1.7x as often as off-list ones, from a small pool.
* **As for 3.1, attendance is too rare** to tell whether programs add prescriptions.

## Details for the team

| Item | Value |
| --- | --- |
| Job / run | Job 576894356004848 (`NBA 3.0 Speaker programs optimization c27 c28 (3.0 rules)`), run 226955196383253 (17 Dec 2026, 20:22-20:45 UTC, all 18 tasks SUCCESS). Smoke run before: 731694743346256 (5,000 doctors, SUCCESS) |
| Notebooks | Per cohort: `14_Speaker_Programs_Optimization_NBA_3_0/01_counterfactuals_scenario_creation_nba_3_0` and `02_fit_scenarios_nba_3_0`, then the shared `12_Optimization_Shared/03_01`-`04_04` (unchanged) |
| Model | NBA 3.0 LightGBM `runs:/f583bcbc9d56477fae983d44c16f8c70/model` (ran on scikit-learn 1.7.2, logged with 1.3.0; lightgbm 4.3.0) |
| Settings | `SAMPLE` nba_3_0, `CHANNEL` speaker, scenarios 0/1, `TOP_FIXED_EXISTING_WRITERS` 5000, `OPT_SUFFIX` rules_3_0; national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| Doctor list | NBA 3.0 snapshot, duplicates removed: 230,127 (C27) / 231,412 (C28) doctors |
| Actual NBRx and attendance | Same sources as the NBA 3.1 file (`KERENDIA_LAAD_BASED_LRX_V7`; `ANLT_BASE_FACT_EVNT_PRSNL_PROM`, ATND = ATTENDED, prediction month) |
| Outputs ("OUT") | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/speaker_programs_optimization/nba_3_0/lgb_tweedie_f583_rules_3_0/<c27/c28>/` |

**Sources:** as in `12_Optimization_Shared/speaker_programs_optimization_results.md` (`call_metric_backtest_existing_writers`, `call_metric_backtest_new_writers_by_calls`, `nbrx_results_after_optimization_w_pred_value_only_*`).

**Checks run (17 Dec 2026)**

* Step 02 output `counterfactuals_w_hcp_value`: 230,127 / 231,412 doctors, 2 rows each (0 and 1), no missing predictions. Average predicted NBRx 0.02697 -> 0.02926 (C27) and 0.02595 -> 0.02820 (C28); the prediction changes for 230,127 / 231,411 doctors.
* Fixed rows = 5,000 (4,796 / 4,792 doctors). Optimizer picks = exactly 20% of the other existing writers (4,465 of 22,327; 4,565 of 22,827) and of the new-writer candidates (3,274 of 16,372; 3,121 of 15,606). At most 1 invitation per row.
* Fixed + picked + not picked = all existing writers (4,796 + 4,465 + 17,862 = 27,123). The new-writer grid keeps every candidate (16,372 / 15,606 = optimizer output).
