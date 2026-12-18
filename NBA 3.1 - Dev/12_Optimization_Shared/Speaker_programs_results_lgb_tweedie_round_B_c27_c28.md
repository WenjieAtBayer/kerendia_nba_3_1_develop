# What happened when we ran the speaker program plan with the NBA 3.1 model (C27 and C28)

*Written:* 16 Dec 2026. Technical details (run IDs, settings, file paths) are at the end, in "Details for the team".

## The short version

We used the NBA 3.1 model to build the speaker program plan for two past months, September and October 2026, the same way as for the F2F call plan, and then checked what those doctors really did.

* **It works end to end.** The speaker program plan now runs with the NBA 3.1 model for both months.
* **The list picks doctors who are more likely to write.** Existing writers picked by the optimizer wrote 3 times as often as those not picked (20-23% against 7-8%); picked new writers started about 4 times as often (5.3-5.7% against 1.2-1.4%).
* **We cannot tell if the program itself helps.** Very few doctors really attended a Kerendia speaker program (475 in September and 720 in October, in the whole country), so only 20 to 50 doctors on each list attended. That is too few to judge.
* **The model hardly reacts to speaker programs** (section 4), so the plan mostly picks doctors who would write anyway.

## 1. What we wanted to find out

Every month the speaker program optimization decides **which doctors should be invited to a Kerendia speaker program (0 or 1)**. It works like the F2F plan:

1. For each doctor, it asks the model: "how many new Kerendia prescriptions would this doctor write next month with and without attending a program?"
2. It then picks the doctors where attending adds the most, up to a national budget. Unlike F2F there is no limit per territory (same as NBA 3.0).

We pretended to be at the end of August 2026 (C27, planning September) and at the end of September 2026 (C28, planning October), built the plan, and then looked at what really happened.

## 2. How the plan was built

Same rules as NBA 3.0, starting from all 294,726 doctors in the NBA 3.1 universe.

**Doctors who already prescribe Kerendia (existing writers)**

* The 5,000 highest-value ones are on the list, fixed (as in NBA 3.0).
* The optimizer picks 20% of the other doctors, the ones where the model sees the biggest gain.
* **Result for September:** 9,201 doctors on the list (4,763 top doctors and 4,438 picked by the optimizer); 17,752 not on it. October: 9,346 doctors.

**Doctors who do not prescribe Kerendia yet (new writers)**

* We keep the ones where the model sees at least a small chance they will start (66,256 doctors for September, 69,078 for October).
* The optimizer picks 20% of them.
* **Result:** 13,252 doctors for September and 13,816 for October.

## 3. What really happened

**The list picks doctors who are more likely to write**

| Group | September (C27) | October (C28) |
| --- | --- | --- |
| Existing writers, top 5,000 | 51.7% wrote (4,763 doctors) | 54.0% wrote (4,759) |
| Existing writers, picked by the optimizer | 20.2% wrote (4,438) | 23.2% wrote (4,587) |
| Existing writers, not picked | 7.3% wrote (17,752) | 7.8% wrote (18,349) |
| New writers, picked | 5.7% started (13,252) | 5.3% started (13,816) |
| New writers, not picked | 1.4% started (53,004) | 1.2% started (55,262) |

This shows the plan ranks doctors well by how likely they are to write. It does not show that the program makes them write.

**Did attending help? Too few doctors to say**

| Group | September: attended | September: did not attend | October: attended | October: did not attend |
| --- | --- | --- | --- | --- |
| Existing writers, top 5,000 | 8 of 12 wrote (67%) | 49.2% | 18 of 31 wrote (58%) | 57.6% |
| Existing writers, picked by the optimizer | 4 of 8 wrote | 18.2% | 5 of 18 wrote (28%) | 25.6% |
| Existing writers, not picked | 3 of 9 wrote | 6.7% | 6 of 46 wrote (13%) | 8.7% |
| New writers, picked | 5 of 21 started (24%) | 5.3% | 5 of 50 started (10%) | 6.2% |

* Doctors who attended often wrote more, but the groups are tiny: one or two doctors more or less changes the rate by 5 to 10 points.
* In October the top doctors who attended did no better than those who did not (58% against 58%).

## 4. What this tells us, and what it does not

**Why the plan mostly picks doctors who would write anyway**

The optimizer can only find the doctors where a program helps if the model "feels" the program. Here it barely does. Of the model's 2,262 inputs, "attended a program last month" has no weight at all, and "attended in the last 12 months" ranks 2,110th. Some contact inputs rank higher (any speaker contact in the last 3 months ranks 71st, days since the last program 213th), but attending one more program changes the predicted prescriptions very little. So the doctors with the biggest predicted gain are mostly the doctors who write the most anyway.

**Be careful with**

* **Very few doctors attend programs.** With 20 to 50 attending doctors per list and month, a monthly backtest cannot tell whether the plan works. Several months together would be needed.
* **Who attends is not random.** Doctors who attend may differ from the others in ways we do not see.
* **Two sources of prescriptions.** The attended table uses the Rx table (as NBA 3.0 did); the first table uses the model's own prescription data. They count prescriptions a bit differently (details).
* These runs use the **NBA 3.0 rules**, not the new F2F settings.

**What it does not tell us**

* Whether the NBA 3.1 speaker plan is better or worse than the NBA 3.0 one. We have not compared that.

## 5. What the team needs to decide

* **How to judge this channel:** accept that a monthly backtest cannot judge it, or run the check over several months together.
* **Keep the NBA 3.0 rules for now**, or use the 3.1 plan anyway (it runs and ranks doctors well, but we cannot show the program adds anything).
* **Whether speaker programs should be part of the uplift model work** (a model that learns how much an action changes the result), planned after the internal review.

## Details for the team

### The run

| Item | Value |
| --- | --- |
| Job | Speaker programs optimization, job 995194408809754 (same 20 tasks and cluster as the F2F job 76904572586914) |
| Job run | 402411861519820, 16 Dec 2026, all 20 tasks SUCCESS after two repairs (see "Fixes") |
| Notebooks | The shared notebooks in `12_Optimization_Shared` (named `12_F2F_Optimization` at run time), with job parameter `CHANNEL = speaker` and `SCENARIO_CALLS = 0,1` |
| Model | `lgb_tweedie/round_B/model_files/` (LightGBM Tweedie, Round B, 2,262 features, MLflow run 3f2934e4eefc4170b4844db39e97d010) under `.../combined_2026_12_11_new38_prod/modelling/iteration_5_2238/` |
| Doctor data (FEATURE_DATA) | `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data` |
| Cohorts | C27 (prediction month Sep 2026) and C28 (prediction month Oct 2026) |
| How a program scenario is built | `SPKR_ATTENDED_1M` set to 0 or 1, rolled into `SPKR_ATTENDED_12M` and `SPKR_ANY_STATE_3M` / `6M` / `12M`; `SPKR_DAYS_SINCE_ATTENDED` reset to a recent value when attending |
| Rules | Same as NBA 3.0: 0 / 1 scenarios; top 5,000 existing writers fixed at 1; national budget int(0.2 x doctors) for the other existing writers and for new writers; no territory limit; new-writer threshold 0.01 |
| Actual NBRx in the backtest | `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` |
| Attendance in the backtest | Kerendia speaker programs with ATND = ATTENDED in the prediction month, `CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_EVNT_PRSNL_PROM` (same query as NBA 3.0; NBA 3.0 looked at the lookback window, here we use the prediction month, as for F2F) |
| Outputs | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/speaker_programs_optimization/iteration_5_2238/lgb_tweedie_round_B/<c27/c28>/` ("OUT" below) |

### How many doctors at each step

| Step | C27 | C28 | Source (under OUT/<cohort>/) |
| --- | --- | --- | --- |
| Existing writers fixed (top 5,000 rows) | 5,000 rows, 4,763 doctors | 5,000 rows, 4,759 doctors | `top_5k_hcp_df_only_existing_writers` |
| Other existing writers given to the optimizer | 45,488 rows, 22,190 doctors | 46,994 rows, 22,936 doctors | `other_counterfactual_hcp_df_only_existing_writers` |
| Existing writers after the optimizer | 26,953 doctors, 9,201 on the list | 27,695 doctors, 9,346 on the list | `nbrx_results_after_optimization_w_pred_value_only_existing_writers` |
| New-writer candidates (with territory) | 134,456 rows, 66,256 doctors | 140,190 rows, 69,078 doctors | `counterfactuals_w_hcp_value_w_geo_only_new_writers` |
| New writers after the optimizer | 13,252 on the list | 13,816 on the list | `nbrx_results_after_optimization_w_pred_value_only_new_writers` |
| Existing writers not in the roster / no territory match | 2,317 / 309 doctors | 2,388 / 379 doctors | `existing_writers_not_found_in_roster`, `existing_writers_terr_alignment_not_found` |
| New writers not in the roster / no territory match | 7,084 / 1,234 doctors | 7,305 / 1,232 doctors | `new_writers_not_found_in_roster`, `new_writers_terr_alignment_not_found` |
| Doctors who attended a Kerendia program (whole country) | 475 (484 programs attended) | 720 (727) | attendance query above |

Doctor counts are distinct BH_ID; a doctor in several territories counts once.

### Where the numbers in section 3 come from

* First table ("the list picks doctors"): rebuilt from the optimizer outputs above, with the prescriptions in the model's own data (`ACTUAL_NBRX` in the optimizer output), because the pipeline only scores new writers on the list.
* Second table ("did attending help"): pipeline backtest tables `call_metric_backtest_existing_writers` (PRESCRIBER_CATEGORY x TOTAL_F2F x CALL_FLAG; High Prescriber = top 5,000; "Called" = attended in the month; rate = HCPS_WITH_NBRX / HCPS) and `call_metric_backtest_new_writers` (NEW_WRITER_CONVERSION_RATE), with the Rx table.

### Second check (different method)

We rebuilt the attended / not attended groups from the optimizer outputs, pulled the attendance ourselves from the same events table, and used the model's prescription data instead of the Rx table.

* Doctor counts per group match the backtest tables exactly for existing writers (for example 12 top doctors who attended, September). For new writers the backtest has 13,181 picked doctors against 13,252 in the optimizer output (C27); the 71 missing doctors (0.5%) are probably lost in the backtest join and were not looked into further.
* Rates differ a little but tell the same story, for example top doctors who attended: 8 of 12 against 51.6% (September), 17 of 31 against 54.0% (October); picked new writers who attended: 6 of 21 against 5.7%, 5 of 50 against 5.3%.

### Fixes made to get the run through

* Steps 03_01 and 04_01 checked for exactly 3 scenarios per doctor (F2F 0/1/2). They now count the scenarios in the data (2 for speaker programs).
* The national optimizer (GLPK, one constraint per doctor) did not finish on 134,456 new-writer rows. With 0 / 1 programs and one national budget, the best plan is simply the doctors with the largest predicted gain, up to the budget; `run_national_optimization` in `00_optimizer_library` now does this for 0 / 1 scenarios. On a 1,500-doctor sample it gave exactly the same total predicted NBRx as GLPK (213.604937).

### Model inputs for speaker programs (Round B, rank by importance out of 2,262)

`SPKR_ANY_STATE_3M` 71, `SPKR_DAYS_SINCE_ATTENDED` 213, `SPKR_ANY_STATE_12M` 265, `SPKR_ANY_STATE_6M` 802, `SPKR_ATTENDED_12M` 2,110, `SPKR_ATTENDED_1M` 2,182 (zero importance).
