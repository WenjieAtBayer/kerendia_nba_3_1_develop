# Speaker program plan with NBA 3.1 and the best_v1 rules (C27 and C28)

*Written:* 17 Dec 2026. Technical details are at the end, in "Details for the team". The comparison with NBA 3.0 is in `14_Speaker_Programs_Optimization_NBA_3_0/speaker_programs_optimization_comparison_nba_3_0_vs_3_1.md`.

We built the speaker program plan (invite a doctor: 0 or 1) with the NBA 3.1 model for two past months, September (C27) and October (C28) 2026, and then checked what the doctors really wrote and whether they really attended a program. The rules are the ones we chose for F2F (best_v1) where they apply to this channel: the top 10,000 existing-writer rows are fixed on the list, and the optimizer picks 20% of the other doctors (national budget, no territory limit, as in NBA 3.0).

## In short

* **The list picks doctors who write more.** Existing writers on the list wrote 28% (Sep) and 35% (Oct) of the time, against 5-6% for doctors not on it. New doctors on the list started writing about 4x as often as those not on it (5.3% vs 1.2% in Sep).
* **The list holds most of the prescriptions:** 89% of existing-writer NBRx and 54-56% of new-writer NBRx come from doctors on the list.
* **We still cannot tell if programs help.** Only 21-64 doctors on each list really attended a program. That is too few to judge.
* **The model hardly reacts to speaker programs** (see the 16 Dec file), so the plan mostly picks doctors who would write anyway.

## 1. Doctors who already prescribe Kerendia (existing writers)

| Group | Cohort | Doctors | Wrote | Conversion | NBRx |
| --- | --- | --- | --- | --- | --- |
| Fixed top group | C27 | 9,579 | 3,345 | 34.92% | 5,743 |
|  | C28 | 9,564 | 4,102 | 42.89% | 7,963 |
| Picked by the optimizer | C27 | 3,474 | 335 | 9.64% | 402 |
|  | C28 | 3,626 | 510 | 14.07% | 601 |
| Not picked | C27 | 13,900 | 663 | 4.77% | 726 |
|  | C28 | 14,505 | 897 | 6.18% | 1,041 |
| All existing writers | C27 | 26,953 | 4,343 | 16.11% | 6,871 |
|  | C28 | 27,695 | 5,509 | 19.89% | 9,605 |

| Metric | C27 | C28 |
| --- | --- | --- |
| Doctors on the list (fixed + picked) | 13,053 | 13,190 |
| Recommended invitations | 13,474 | 13,626 |
| Doctors on the list who wrote | 3,680 | 4,612 |
| Conversion on the list | 28.19% | 34.97% |
| **NBRx of doctors on the list** | 6,145 | 8,564 |
| NBRx per recommended invitation | 0.456 | 0.629 |
| Share of all existing-writer NBRx on the list | 89.43% | 89.16% |

**Did attending help?** (attended = attended a Kerendia speaker program in the prediction month)

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, attended | C27 | 22 | 13 | 59.09% |
|  | C28 | 64 | 28 | 43.75% |
| On the list, did not attend | C27 | 13,031 | 3,667 | 28.14% |
|  | C28 | 13,126 | 4,584 | 34.92% |
| Not on the list, attended | C27 | 7 | 2 | 28.57% |
|  | C28 | 31 | 1 | 3.23% |
| Not on the list, did not attend | C27 | 13,893 | 661 | 4.76% |
|  | C28 | 14,474 | 896 | 6.19% |

The groups of attending doctors are tiny (7 to 64 doctors): one doctor more or less moves the rate by 2 to 14 points. The usual test (on the list, did not attend minus not on the list, attended) gives -0.43 points in Sep and +31.70 in Oct, which only shows how unstable such small groups are.

## 2. Doctors who do not prescribe Kerendia yet (new writers)

| Metric | C27 | C28 |
| --- | --- | --- |
| New-writer candidates (grid) | 66,107 | 69,067 |
| Recommended invitations | 13,252 | 13,816 |
| Doctors on the list | 13,181 | 13,811 |
| **Doctors on the list who started writing** | 696 | 852 |
| Conversion on the list | 5.28% | 6.17% |
| Conversion not on the list | 1.23% | 1.36% |
| NBRx of doctors on the list | 828 | 1,060 |
| NBRx per recommended invitation | 0.062 | 0.077 |
| Share of all new-writer NBRx on the list | 53.87% | 56.05% |
| Reactivated doctors on the list (conversion) | 7,505 (5.36%) | 8,000 (6.64%) |
| Brand-new doctors on the list (conversion) | 5,676 (5.18%) | 5,811 (5.52%) |

| Group | Cohort | Doctors | Wrote | Conversion |
| --- | --- | --- | --- | --- |
| On the list, attended | C27 | 21 | 5 | 23.81% |
|  | C28 | 50 | 5 | 10.00% |
| On the list, did not attend | C27 | 13,160 | 691 | 5.25% |
|  | C28 | 13,761 | 847 | 6.16% |
| Not on the list, attended | C27 | 46 | 2 | 4.35% |
|  | C28 | 77 | 2 | 2.60% |
| Not on the list, did not attend | C27 | 52,880 | 648 | 1.23% |
|  | C28 | 55,179 | 748 | 1.36% |

Test (on the list, did not attend minus not on the list, attended): +0.90 points in Sep, +3.56 in Oct. Positive, but again based on 46 / 77 attending doctors.

## 3. What it means

* **The plan ranks doctors well:** doctors on the list write far more often than those not on it, for both existing and new writers.
* **It does not show that programs work:** with so few attendees, a monthly backtest cannot measure the effect of the program itself.
* **Most of the list is the fixed top 10,000**, which brings 5,743 / 7,963 of the 6,145 / 8,564 NBRx on the list. The optimizer adds 3,474 / 3,626 doctors who write at 10-14%.

## Details for the team

| Item | Value |
| --- | --- |
| Job / run | Job 995194408809754, run 143295590056987 (17 Dec 2026, 20:00-20:06 UTC, 14 tasks SUCCESS, steps 03_01-04_04 only; 6 tasks disabled) |
| Steps 01-02 | Not rerun. The 02 output `counterfactuals_w_hcp_value` was copied from the 16 Dec run 402411861519820 (`.../iteration_5_2238/lgb_tweedie_round_B/<cohort>/`), same rows (589,452 per cohort) |
| Model | LightGBM Tweedie Round B, MLflow run 3f2934e4eefc4170b4844db39e97d010 (`iteration_5_2238/lgb_tweedie/round_B/model_files/`) |
| Settings | `CHANNEL` speaker, `SCENARIO_CALLS` 0,1, `TOP_FIXED_EXISTING_WRITERS` 10000, `OPT_SUFFIX` best_v1; national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| Actual NBRx | `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7`, prediction month |
| Attendance | Kerendia speaker programs with ATND = ATTENDED in the prediction month, `CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM` (475 doctors in Sep, 720 in Oct nationally) |
| Outputs ("OUT") | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B_best_v1/<c27/c28>/` |

**Sources:** section 1 from `OUT/<cohort>/call_metric_backtest_existing_writers` (High = fixed group, Medium = optimizer; `TOTAL_F2F` holds the invitation 0/1, `CALL_FLAG` Called = attended); invitations = sum of `TOTAL_F2F` in `nbrx_results_after_optimization_w_pred_value_only_existing_writers`. Section 2 from `call_metric_backtest_new_writers_by_calls` and `nbrx_results_after_optimization_w_pred_value_only_new_writers`.

**Checks run (17 Dec 2026)**

* Fixed rows = 10,000 (9,579 / 9,564 doctors). Optimizer picks = exactly 20% of the other existing writers (3,474 of 17,374; 3,626 of 18,131) and of the new-writer candidates (13,252 of 66,256; 13,816 of 69,078).
* Every doctor gets at most 1 invitation. Fixed + picked + not picked = all existing writers (e.g. 9,579 + 3,474 + 13,900 = 26,953).
* The new-writer grid has slightly fewer doctors than the optimizer output (66,107 vs 66,256; 69,067 vs 69,078), as in F2F; not investigated.
* The older file `Speaker_programs_results_lgb_tweedie_round_B_c27_c28.md` (16 Dec) is the same model with the NBA 3.0 rules (top 5,000); it explains why the model barely reacts to programs.
