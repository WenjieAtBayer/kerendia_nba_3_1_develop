# HQ email plan with NBA 3.1 and the best_v1 rules (C27 and C28)

*Written:* 17 Dec 2026. Technical details are at the end, in "Details for the team". The comparison with NBA 3.0 is in `15_HQ_Email_Optimization_NBA_3_0/hq_email_optimization_comparison_nba_3_0_vs_3_1.md`.

We built the HQ email plan (0, 1, 3 or 6 emails per doctor in the month) with the NBA 3.1 model for two past months, September (C27) and October (C28) 2026, and then checked what the doctors really wrote and whether they really got an HQ email. The rules are the F2F best_v1 rules: the top 10,000 existing-writer rows fixed at 1 email, up to 28 optimizer emails per territory for the other existing writers, and for new writers the top 11 doctors per territory by predicted NBRx, 1 email each.

## In short

* **The list picks doctors who write more.** Existing writers on the list wrote 21% (Sep) and 25% (Oct) of the time; new doctors on the list started writing at 8.2% / 9.8%, against 2.2% / 2.7% for those not on it.
* **The new-writer list passes the test:** doctors on the list who got no email still started writing more often (8.00% / 9.82%) than doctors off the list who got one (2.17% / 2.77%). The existing-writer list passes it too.
* **The optimizer adds little for existing writers.** The doctors it picks (beyond the fixed top 10,000) write at 6.0% / 7.7%, almost the same as those it leaves out (5.5% / 7.6%).
* **Caution:** this shows which doctors write, not that the emails caused it. Many doctors get HQ emails anyway (72,197 emails were sent in Sep, 76,970 in Oct).

## 1. Doctors who already prescribe Kerendia (existing writers)

| Group | Cohort | Doctors | Wrote | Conversion | NBRx |
| --- | --- | --- | --- | --- | --- |
| Fixed top group | C27 | 9,590 | 3,343 | 34.86% | 5,730 |
|  | C28 | 9,570 | 4,119 | 43.04% | 7,977 |
| Picked by the optimizer | C27 | 9,397 | 566 | 6.02% | 647 |
|  | C28 | 9,587 | 739 | 7.71% | 865 |
| Not picked | C27 | 7,966 | 434 | 5.45% | 494 |
|  | C28 | 8,538 | 651 | 7.62% | 763 |
| All existing writers | C27 | 26,953 | 4,343 | 16.11% | 6,871 |
|  | C28 | 27,695 | 5,509 | 19.89% | 9,605 |

| Metric | C27 | C28 |
| --- | --- | --- |
| Doctors on the list (fixed + picked) | 18,987 | 19,157 |
| Recommended emails | 22,728 | 22,731 |
| Doctors on the list who wrote | 3,909 | 4,858 |
| Conversion on the list | 20.59% | 25.36% |
| **NBRx of doctors on the list** | 6,377 | 8,842 |
| NBRx per recommended email | 0.281 | 0.389 |
| Share of all existing-writer NBRx on the list | 92.81% | 92.06% |

Emails per optimizer doctor: 8,111 / 8,376 doctors get 1, 1,088 / 1,025 get 3, 198 / 186 get 6 (C27 / C28).

**The test: on the list vs emailed** (emailed = got at least one HQ email in the prediction month)

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, emailed | C27 | 8,392 | 1,948 | 23.21% |
|  | C28 | 10,458 | 2,864 | 27.39% |
| On the list, not emailed | C27 | 10,595 | 1,961 | 18.51% |
|  | C28 | 8,699 | 1,994 | 22.92% |
| Not on the list, emailed | C27 | 4,272 | 267 | 6.25% |
|  | C28 | 5,817 | 471 | 8.10% |
| Not on the list, not emailed | C27 | 3,694 | 167 | 4.52% |
|  | C28 | 2,721 | 180 | 6.62% |

Test (on the list, not emailed minus not on the list, emailed): +12.26 points in Sep, +14.83 in Oct. Passes.

## 2. Doctors who do not prescribe Kerendia yet (new writers)

| Metric | C27 | C28 |
| --- | --- | --- |
| New-writer candidates (grid) | 36,531 | 37,506 |
| Recommended emails | 5,137 | 5,137 |
| Doctors on the list | 5,026 | 5,063 |
| **Doctors on the list who started writing** | 414 | 495 |
| Conversion on the list | 8.24% | 9.78% |
| Conversion not on the list | 2.23% | 2.68% |
| NBRx of doctors on the list | 501 | 614 |
| NBRx per recommended email | 0.098 | 0.120 |
| Share of all new-writer NBRx on the list | 38.81% | 37.46% |
| Reactivated doctors on the list (conversion) | 3,258 (8.16%) | 3,368 (9.89%) |
| Brand-new doctors on the list (conversion) | 1,768 (8.37%) | 1,695 (9.56%) |

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, emailed | C27 | 2,165 | 185 | 8.55% |
|  | C28 | 2,681 | 261 | 9.74% |
| On the list, not emailed | C27 | 2,861 | 229 | 8.00% |
|  | C28 | 2,382 | 234 | 9.82% |
| Not on the list, emailed | C27 | 12,645 | 275 | 2.17% |
|  | C28 | 15,360 | 426 | 2.77% |
| Not on the list, not emailed | C27 | 18,860 | 426 | 2.26% |
|  | C28 | 17,083 | 444 | 2.60% |

Test (on the list, not emailed minus not on the list, emailed): +5.83 points in Sep, +7.05 in Oct. Passes.

## 3. What it means

* **The plan ranks doctors well**, mainly through the fixed top 10,000 (5,730 / 7,977 of the 6,377 / 8,842 NBRx on the existing-writer list) and the new-writer list.
* **Getting an email or not makes little difference within the list** for new writers (8.55% vs 8.00% in Sep; 9.74% vs 9.82% in Oct), which fits a model that ranks doctors by how likely they are to write, not by how much the email adds.
* **The new-writer list is almost the same as the F2F new-writer list:** both take the top 11 per territory by predicted NBRx, and 5,075 / 5,073 of the 5,137 doctor x territory picks are the same (99%). Why the other 1% differ was not checked.

## Details for the team

| Item | Value |
| --- | --- |
| Job / run | Job 484870218088653, run 664565266035964 (17 Dec 2026, 20:00-20:09 UTC, 14 tasks SUCCESS, steps 03_01-04_04 only; 6 tasks disabled) |
| Steps 01-02 | Not rerun. The 02 output `counterfactuals_w_hcp_value` was copied from the 16 Dec run 135006168654050 (`.../iteration_5_2238/lgb_tweedie_round_B/<cohort>/`), same rows (1,178,904 per cohort) |
| Model | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 |
| Settings | `CHANNEL` hq_email, scenarios 0/1/3/6, `TOP_FIXED_EXISTING_WRITERS` 10000, `OPT_SUFFIX` best_v1, `EW_TERR_CALL_LIMIT` 28, `NW_SELECTION` top_pred, `NW_TERR_CALL_LIMIT` 11, `NW_CALL_BUDGET` 10000 |
| Actual NBRx | `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7`, prediction month |
| Emails in the backtest | HQ emails sent in the prediction month (same source as `HQ_email_results_lgb_tweedie_round_B_c27_c28.md`, 16 Dec) |
| Outputs ("OUT") | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` |

**Sources:** section 1 from `OUT/<cohort>/call_metric_backtest_existing_writers` (High = fixed group, Medium = optimizer; `TOTAL_F2F` holds the number of emails, `CALL_FLAG` Called = emailed); emails = sum of `TOTAL_F2F` in `nbrx_results_after_optimization_w_pred_value_only_existing_writers`. Section 2 from `call_metric_backtest_new_writers_by_calls` and `nbrx_results_after_optimization_w_pred_value_only_new_writers`.

**Checks run (17 Dec 2026)**

* Fixed + picked + not picked = all existing writers (e.g. 9,590 + 9,397 + 7,966 = 26,953). Existing writers = 26,953 / 27,695, the same as F2F 3.1.
* Fixed rows = 10,000 with exactly 1 email each; optimizer doctors get at most 6. New-writer emails = 5,137 in both months, at most 11 per territory (467 territories).
* New-writer picks overlap with F2F 3.1 best_v1: 5,075 (C27) / 5,073 (C28) of 5,137 doctor x territory rows.
* The new-writer grid has fewer doctors than the optimizer output (36,531 vs 36,659; 37,506 vs 37,514), as in F2F; not investigated.
* The older file `HQ_email_results_lgb_tweedie_round_B_c27_c28.md` (16 Dec) is the same model with the NBA 3.0 rules.
