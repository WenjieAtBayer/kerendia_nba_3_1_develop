# What happened when we ran the HQ email plan with the NBA 3.1 model (C27 and C28)

*Written:* 16 Dec 2026. Technical details (run IDs, settings, file paths) are at the end, in "Details for the team".

## The short version

We used the NBA 3.1 model to build the HQ email plan for two past months, September and October 2026, the same way as for the F2F call plan, and then checked what those doctors really did.

* **It works end to end.** The email plan now runs with the NBA 3.1 model for both months.
* **The list mostly picks doctors who would write anyway.** Doctors on the list write more than doctors not on it, but almost all of that comes from the 5,000 top doctors who are on the list by rule. The doctors the optimizer adds write about as often as doctors left out (10% against 10-11%).
* **No sign that the email itself makes the difference.** Doctors who really got an email wrote only a little more than those who did not, and the gap is about the same for doctors the plan did not pick. F2F passed this test; HQ email does not.
* **Why:** the model hardly reacts to emails, so it cannot tell for which doctors an email would help (section 4).

## 1. What we wanted to find out

Every month the HQ email optimization decides **which doctors should get Kerendia HQ emails, and how many (0, 1, 3 or 6)**. It works like the F2F plan:

1. For each doctor, it asks the model: "how many new Kerendia prescriptions would this doctor write next month with 0, 1, 3 or 6 emails?"
2. It then shares out the emails so the total expected prescriptions are as high as possible, within the limits per territory and in total.

We pretended to be at the end of August 2026 (C27, planning September) and at the end of September 2026 (C28, planning October), built the plan, and then looked at what really happened.

## 2. How the plan was built

Same rules as NBA 3.0, starting from all 294,726 doctors in the NBA 3.1 universe.

**Doctors who already prescribe Kerendia (existing writers)**

* The 5,000 highest-value ones get 1 email each, fixed (as in NBA 3.0).
* The optimizer shares out more emails among the rest: at most 40 per territory and 20,000 in total.
* **Result for September:** 17,459 doctors get at least 1 email (15,225 get 1, 1,934 get 3, 300 get 6); 9,494 get none. October is almost the same (17,525 doctors).

**Doctors who do not prescribe Kerendia yet (new writers)**

* We keep the ones where the model sees at least a small chance they will start (36,659 doctors for September, 37,514 for October).
* The optimizer shares out at most 9 emails per territory and 5,000 in total.
* **Result:** 4,104 doctors for September and 4,092 for October, almost all with 1 email.

## 3. What really happened

In real life, Kerendia HQ emails went to 72,197 doctors in September and 76,970 in October, so many doctors on the list got one and many did not. That lets us compare.

**Existing writers: share of doctors who wrote Kerendia in the month**

| Group | September: got an email | September: no email | October: got an email | October: no email |
| --- | --- | --- | --- | --- |
| Top 5,000 (on the list by rule) | 48.4% (2,484 doctors) | 49.3% (2,290) | 58.7% (2,927) | 56.9% (1,842) |
| Picked by the optimizer (1, 3 or 6 emails) | 10.1% (4,919) | 8.7% (7,766) | 11.3% (6,315) | 11.8% (6,441) |
| Not picked | 9.8% (5,260) | 7.6% (4,234) | 12.8% (7,035) | 11.7% (3,135) |

* If the plan worked, "picked and got an email" should be clearly above "picked, no email", and that gap should be bigger than for doctors not picked. It is not: in September the gap is +1.4 points for picked doctors and +2.2 for doctors not picked; in October it is -0.5 and +1.1.
* More emails do not help either: doctors the plan gave 3 or 6 emails did about as well as those it gave 1.

**New writers: share of doctors who started prescribing**

| Group | September: got an email | September: no email | October: got an email | October: no email |
| --- | --- | --- | --- | --- |
| Picked by the plan | 4.5% (1,184 doctors) | 4.0% (2,899) | 6.1% (1,303) | 5.2% (2,786) |
| Not picked | 3.3% (13,677) | 3.1% (18,878) | 3.1% (16,745) | 2.8% (16,677) |

* Picked new writers start a bit more often than those not picked (about 4-5% against 3%), so the list helps a little here.
* The email gap is small (+0.5 and +0.9 points) and the groups are small, so we cannot say the email made the difference.

## 4. What this tells us, and what it does not

**Why the plan does not find the doctors where an email helps**

The optimizer can only pick well if the model "feels" the email. Here it barely does. Of the model's 2,262 inputs, emails sent in the last 12 months ranks 1,967th and days since the last email ranks 518th. Adding emails hardly changes the predicted prescriptions, so the plan ends up ranking doctors by how much they write anyway, not by how much an email would add. F2F visits are much stronger inputs in the model, which is why the F2F plan did better.

**Be careful with**

* **Who gets an email in real life is not random.** Emailed doctors may differ from the others in ways we do not see, so this test cannot fully separate "the email helped" from "these doctors were different anyway".
* **Two sources of prescriptions.** The tables above use the Rx table (as NBA 3.0 did). A second check with the model's own prescription data gives slightly different rates but the same picture (details).
* These runs use the **NBA 3.0 rules**, not the new F2F settings.

**What it does not tell us**

* Whether the NBA 3.1 email plan is better or worse than the NBA 3.0 one. We have not compared that.

## 5. What the team needs to decide

* **Keep the NBA 3.0 email rules for now**, or use the 3.1 plan anyway (it runs, but we found no gain from it).
* **Whether HQ email should be part of the uplift model work** (a model that learns how much an action changes the result), planned after the internal review.

## Details for the team

### The run

| Item | Value |
| --- | --- |
| Job | HQ email optimization, job 484870218088653 (same 20 tasks and cluster as the F2F job 76904572586914) |
| Job run | 135006168654050, 16 Dec 2026, all 20 tasks SUCCESS after two repairs (see "Fixes") |
| Notebooks | The shared notebooks in `12_Optimization_Shared` (named `12_F2F_Optimization` at run time), with job parameter `CHANNEL = hq_email` and `SCENARIO_CALLS = 0,1,3,6` |
| Model | `lgb_tweedie/round_B/model_files/` (LightGBM Tweedie, Round B, 2,262 features, MLflow run 3f2934e4eefc4170b4844db39e97d010) under `.../combined_2026_12_11_new38_prod/modelling/iteration_5_2238/` |
| Doctor data (FEATURE_DATA) | `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data` |
| Cohorts | C27 (prediction month Sep 2026) and C28 (prediction month Oct 2026) |
| How an email scenario is built | The scenario's emails are added to `HQ_EMAIL_SENT_12M`; `HQ_EMAIL_DAYS_SINCE_LAST_SENT` is reset to a recent value when at least 1 email is sent |
| Rules | Same as NBA 3.0: 0 / 1 / 3 / 6 emails; top 5,000 existing writers fixed at 1 email; existing writers at most 40 per territory and 20,000 in total; new writers at most 9 per territory and 5,000 in total, threshold 0.01 |
| Actual NBRx in the backtest | `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` |
| Emails in the backtest | Kerendia HQ emails with metric SENT in the prediction month, `CPH_DB_PROD.ANALYTICS_V2.ANLT_BASE_FACT_NONPERSONAL_PROMOTIONS` (same source as the NBA 3.1 HQ email features). NBA 3.0 used `PHCDW.PHCDW_CDM.HCP_EMAIL_LIST`, which we can no longer read. NBA 3.0 also looked at the lookback window; here we use the prediction month, as for F2F |
| Outputs | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/hq_email_optimization/iteration_5_2238/lgb_tweedie_round_B/<c27/c28>/` ("OUT" below) |

### How many doctors at each step

| Step | C27 | C28 | Source (under OUT/<cohort>/) |
| --- | --- | --- | --- |
| Existing writers fixed at 1 email (top 5,000 rows) | 5,000 rows, 4,774 doctors | 5,000 rows, 4,769 doctors | `top_5k_hcp_df_only_existing_writers` |
| Other existing writers given to the optimizer | 90,976 rows, 22,179 doctors | 93,988 rows, 22,926 doctors | `other_counterfactual_hcp_df_only_existing_writers` |
| Existing writers after the optimizer | 26,953 doctors, 17,459 with at least 1 email, 23,290 emails | 27,695 doctors, 17,525 with at least 1 email, 23,295 emails | `nbrx_results_after_optimization_w_pred_value_only_existing_writers` |
| New-writer candidates (with territory) | 149,504 rows, 36,659 doctors | 152,968 rows, 37,514 doctors | `counterfactuals_w_hcp_value_w_geo_only_new_writers` |
| New writers after the optimizer | 4,104 doctors with at least 1 email, 4,201 emails, max 9 per territory | 4,092 doctors, 4,202 emails, max 9 per territory | `nbrx_results_after_optimization_w_pred_value_only_new_writers` |
| Existing writers not in the roster / no territory match | 2,317 / 309 doctors | 2,388 / 379 doctors | `existing_writers_not_found_in_roster`, `existing_writers_terr_alignment_not_found` |
| New writers not in the roster / no territory match | 3,973 / 522 doctors | 3,999 / 525 doctors | `new_writers_not_found_in_roster`, `new_writers_terr_alignment_not_found` |

Doctor counts are distinct BH_ID; a doctor in several territories counts once, with its highest number of emails. Existing-writer email totals include the 5,000 fixed rows.

### Where the numbers in section 3 come from

* Existing writers: `call_metric_backtest_existing_writers` (by PRESCRIBER_CATEGORY x TOTAL_F2F x CALL_FLAG; High Prescriber = top 5,000; "Called" = got an email in the month). Rate = HCPS_WITH_NBRX / HCPS. The "picked by the optimizer" row adds up the Medium Prescriber rows with 1, 3 and 6 emails.
* New writers, picked: `call_metric_backtest_new_writers` (NEW_WRITER_CONVERSION_RATE).
* New writers, not picked: second check below (the pipeline only scores picked new writers).

### Second check (different method)

We rebuilt the groups from the optimizer outputs, pulled the emails sent in each month ourselves from the same email table, and used the prescriptions in the model's own data (`ACTUAL_NBRX` in the optimizer output) instead of the Rx table.

* Doctor counts per group match the backtest tables exactly for existing writers (for example 3,956 Medium Prescriber doctors with 1 email who got one, September). For picked new writers the backtest has 4,083 doctors against 4,104 in the optimizer output (C27); the 21 missing doctors (0.5%) are probably lost in the backtest join and were not looked into further.
* Rates move by up to about 1 point, but the picture is the same. Picked by the optimizer: 11.2% with an email against 9.5% without (September), 10.1% against 10.5% (October). Not picked: 10.2% against 8.8%, and 11.7% against 10.4%.
* Picked against not picked, existing writers: 21.4% against 9.6% (September) and 22.3% against 11.3% (October). Without the top 5,000: 10.2% against 9.6%, and 10.3% against 11.3%.
* New writers: picked 4.3% against not picked 3.2% (September), 4.8% against 3.0% (October).

### Fixes made to get the run through

* Steps 03_01 and 04_01 checked for exactly 3 scenarios per doctor (F2F 0/1/2). They now count the scenarios in the data (4 for email).
* The backtest email source was changed to `ANLT_BASE_FACT_NONPERSONAL_PROMOTIONS` (see above).

### Model inputs for HQ email (Round B, rank by importance out of 2,262)

`HQ_EMAIL_DAYS_SINCE_LAST_SENT` 518, `HQ_EMAIL_SENT_12M` 1,967. The model has no 1-month or 3-month email sent inputs.
