# What happened when we ran the F2F call plan with the NBA 3.1 model (C27 and C28)

*Written:* 15 Dec 2026. Technical details (run IDs, settings, file paths) are at the end, in "Details for the team".

## The short version

We used the new NBA 3.1 model to build the face-to-face (F2F) call plan for two past months, September and October 2026, and then checked what those doctors really did.

* **It works end to end.** This is the first time the call plan was built with the real NBA 3.1 model; before, it had only been tested on a small test model.
* **The doctors it picks write more.** Doctors already prescribing Kerendia who were on the list wrote in the month more often than usual (22-26% vs 17-18%). Doctors not yet prescribing who were on the list started prescribing 6 to 9 times more often than usual (5.5-7.4% vs 0.87%).
* **Visited doctors on the list wrote even more** than the ones on the list who were not visited.
* **Still open:** is it better than the NBA 3.0 call plan? We have not compared that yet. The team needs to choose how (section 5).

## 1. What we wanted to find out

Every month the F2F optimization decides **which doctors the reps should visit, and how many times (0, 1 or 2 visits)**. It works like this:

1. For each doctor, it asks the model: "how many new Kerendia prescriptions would this doctor write next month with 0, 1 or 2 visits?"
2. It then shares out the visits so the total expected prescriptions are as high as possible, without giving any territory more visits than it can handle.
3. The result is a list of doctors to visit (the "alerts") for each territory.

We wanted to know two things: does this run with the new model, and does it pick the right doctors? To check, we pretended to be at the end of August 2026 (C27, planning September) and at the end of September 2026 (C28, planning October), built the plan, and then looked at what really happened in September and October.

## 2. How the plan was built

We started with **all 294,726 doctors** in the NBA 3.1 universe and split them into two groups, handled separately (same rules as NBA 3.0).

**Doctors who already prescribe Kerendia (existing writers)**

* The 5,000 highest-value ones get 1 visit each, fixed (as in NBA 3.0).
* The optimizer then shares out more visits among the rest, at most 40 per territory.
* Finally we keep the best 35 doctors per territory.
* **Result:** a list of 13,985 doctors and 19,115 visits for September, and 14,016 doctors and 19,124 visits for October, across 467 territories.

**Doctors who do not prescribe Kerendia yet (new writers)**

* We keep the ones where the model sees at least a small chance they will start (37,122 doctors for September, 37,987 for October).
* The optimizer picks who gets a visit.
* **Result:** a list of 2,305 doctors and 2,802 visits for September, and 2,299 doctors and 2,802 visits for October.

Some doctors could not be placed in a territory (not in the rep roster, or no territory match), so they are not in the lists. For September: 2,317 existing writers not in the roster and 309 with no territory match; 4,017 new writers not in the roster and 529 with no territory match. October is similar (numbers in the details).

## 3. What really happened

**Existing writers: the list picks doctors who are more likely to write**

In September, of the 13,985 doctors on the list, **3,085 (22.1%) wrote Kerendia**. Normally, only 17.1% of existing writers write in a given month. October looks the same: **26.4%** on the list against 18.0% normally.

It gets clearer when we look at whether the rep actually visited the doctor that month:

| Month | On the list and visited | On the list, not visited |
| --- | --- | --- |
| September (C27) | 34.8% wrote (1,780 of 5,110) | 14.7% wrote (1,305 of 8,875) |
| October (C28) | 40.1% wrote (2,142 of 5,341) | 18.0% wrote (1,561 of 8,675) |

**New writers: the list finds doctors who start prescribing**

In September, of the doctors on the new-writer list, **126 of 2,295 (5.5%) started prescribing**. Normally only **0.87%** of non-writers start in a month, so the list finds new writers about 6 times as often as picking at random. In October it was **171 of 2,299 (7.4%)**, about 8.5 times as often.

Again, visited doctors did better:

| Month | On the list and visited | On the list, not visited |
| --- | --- | --- |
| September (C27) | 6.5% started (49 of 753) | 5.0% started (77 of 1,542) |
| October (C28) | 9.3% started (71 of 763) | 6.5% started (100 of 1,536) |

This holds both for doctors who prescribed Kerendia at some point in the past and for doctors who never did (split in the details).

## 4. What this tells us, and what it does not

**Good news**

* The call plan now runs with the NBA 3.1 model, from start to finish, for both months.
* The doctors it picks are clearly more likely to write than an average doctor, especially among new writers.

**Be careful with**

* **Visits and prescriptions go together, but that does not prove the visit caused the prescription.** Reps choose whom to visit, and they may pick doctors who were already about to write.
* **Some groups are small.** For example, only 26 of 411 visited "never prescribed before" doctors started in September, so these rates can change a lot from month to month.
* **Two slightly different sources of prescriptions.** The check uses the Rx table (as NBA 3.0 did), while the "normally" rates come from the model's own target data. They count prescriptions a bit differently (-9% in September, +14% in October), so read the "normally" comparison as a rough guide.

**What it does not tell us**

* Whether NBA 3.1's call plan is **better than NBA 3.0's**. For that we need to run the same check on NBA 3.0's plan.

## 5. What the team needs to decide

How to compare with NBA 3.0. Two options:

* **Option A: check NBA 3.0's real alerts.** NBA 3.0 sent real alerts to the reps for the same two months (11,728 for September and 11,525 for October). We can run the same check on them. **Quick (about 30 minutes)**, but not fully fair: the reps really received those alerts and acted on them, and the alerts went through extra business rules. This favours NBA 3.0.
* **Option B: rebuild NBA 3.0's plan the same way.** Run this same call plan with the old NBA 3.0 model on its own data, with exactly the same rules, on the doctors both models share. **Fair, like-for-like comparison**, but it needs some notebook changes and **a few hours**.

## Details for the team

### The run

| Item | Value |
| --- | --- |
| Job | F2F optimization, job 76904572586914 |
| Job run | 888022452853836, 15 Dec 2026 14:26-14:59 (Buenos Aires), 32 min, all 20 tasks SUCCESS |
| Model | `lgb_tweedie/round_B/model_files/` (LightGBM Tweedie, Round B, 2,262 features, MLflow run 3f2934e4eefc4170b4844db39e97d010) under `.../combined_2026_12_11_new38_prod/modelling/iteration_5_2238/` |
| Doctor data (FEATURE_DATA) | `iteration_5_2238/model_data/kerendia_nba_3_1_hcp_model_data` |
| Cohorts | C27 (prediction month Sep 2026, lookback Aug 2025-Jul 2026) and C28 (prediction month Oct 2026, lookback Sep 2025-Aug 2026) |
| Rules | Same as NBA 3.0: 0 / 1 / 2 call scenarios, top 5,000 existing writers fixed at 1 call (TOP_FIXED_EXISTING_WRITERS = 5000), at most 40 calls per territory and 15,000 in total, existing-writer list capped at 35 doctors per territory, new-writer threshold 0.01 |
| Actual NBRx in the backtest | Kerendia Rx table `PHCDW.PHCDW_DSAA.KERENDIA_LAAD_BASED_LRX_V7` (NBA 3.0 used V6) |
| Calls in the backtest | Submitted Kerendia calls in the prediction month (`CPH_DB_PROD.MODEL_V2.FACT_CALL`), same query as NBA 3.0 |
| Outputs | `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/f2f_optimization/iteration_5_2238/lgb_tweedie_round_B/<c27/c28>/` ("OUT" below) |

Step 02 checked that the model, scored on the doctor's real number of calls, gives the same predictions as the Round B backtest (`predictions/predictions_c25_c28.parquet`).

### How many doctors at each step

| Step | C27 | C28 | Source (under OUT/<cohort>/) |
| --- | --- | --- | --- |
| Call scenarios (3 per doctor) | 884,178 rows, 294,726 doctors | 884,178 rows, 294,726 doctors | `f2f_counterfactual_scenarios` |
| Existing writers fixed at 1 call (top 5,000 rows) | 5,000 rows, 4,774 doctors | 5,000 rows, 4,769 doctors | `top_5k_hcp_df_only_existing_writers` |
| Other existing writers given to the optimizer | 68,232 rows, 22,179 doctors | 70,491 rows, 22,926 doctors | `other_counterfactual_hcp_df_only_existing_writers` |
| Existing writers after the optimizer | 26,953 doctors, 15,779 with at least 1 call, 21,932 calls, 467 territories | 27,695 doctors, 15,866 with at least 1 call, 22,046 calls, 467 territories | `nbrx_results_after_optimization_w_pred_value_only_existing_writers` |
| **Existing-writer alerts** (35 per territory) | **13,985 doctors, 19,115 calls** | **14,016 doctors, 19,124 calls** | `nbrx_results_after_optimization_and_capping_only_existing_writers_capped_35_per_terr` |
| New-writer candidates after the optimizer | 37,122 doctors | 37,987 doctors | `nbrx_results_after_optimization_w_pred_value_only_new_writers` |
| **New-writer alerts** (at least 1 call) | **2,305 doctors, 2,802 calls** | **2,299 doctors, 2,802 calls** | same table, TOTAL_F2F > 0 |
| Existing writers not in the roster / no territory | 2,317 / 309 doctors | 2,388 / 379 doctors | `existing_writers_not_found_in_roster`, `existing_writers_terr_alignment_not_found` |
| New writers not in the roster / no territory | 4,017 / 529 doctors | 4,057 / 530 doctors | `new_writers_not_found_in_roster`, `new_writers_terr_alignment_not_found` |

### Backtest 1: existing-writer alerts (step 03_03)

"Wrote" = Kerendia NBRx in the prediction month (and in the lookback, so an existing writer). Source: `OUT/<cohort>/existing_writer_alerts_summary`, stage "capped at 35 per territory".

| Month | Called in the month | Doctors | Wrote Kerendia in the month | Rate |
| --- | --- | --- | --- | --- |
| C27 | Yes | 5,110 | 1,780 | 34.8% |
| C27 | No | 8,875 | 1,305 | 14.7% |
| C27 | **All alerts** | **13,985** | **3,085** | **22.1%** |
| C28 | Yes | 5,341 | 2,142 | 40.1% |
| C28 | No | 8,675 | 1,561 | 18.0% |
| C28 | **All alerts** | **14,016** | **3,703** | **26.4%** |

Before the 35-per-territory cap the picture is the same: called 32.9% (1,846 of 5,610) vs not called 13.5% (1,374 of 10,169) in C27; 37.8% (2,233 of 5,907) vs 16.4% (1,634 of 9,959) in C28.

For reference, among all existing writers the share with NBRx in the month was 17.1% in C27 (5,031 of 29,471) and 18.0% in C28 (5,462 of 30,328) (doctors in both the NBA 3.1 and NBA 3.0 universes; NBA 3.1 target table; `11_HCP_Level_Model/Iteration_5_Modeling_Ablations/Overlap with NBA 3_0/overlap_summary.csv`).

### Backtest 2: new-writer alerts (step 04_04)

New-writer alert doctors with at least 1 recommended call and no Kerendia NBRx in the lookback by the Rx table (2,295 of 2,305 in C27; 2,299 of 2,299 in C28). "Started writing" = Kerendia NBRx in the prediction month. Source: `OUT/<cohort>/call_metric_backtest_new_writers`.

| Month | Called in the month | Doctors | Started writing | Rate | Wrote before (reactivated) | Never wrote before (brand new) |
| --- | --- | --- | --- | --- | --- | --- |
| C27 | Yes | 753 | 49 | 6.5% | 23 of 342 (6.7%) | 26 of 411 (6.3%) |
| C27 | No | 1,542 | 77 | 5.0% | 45 of 951 (4.7%) | 32 of 591 (5.4%) |
| C27 | **All alerts** | **2,295** | **126** | **5.5%** | | |
| C28 | Yes | 763 | 71 | 9.3% | 33 of 373 (8.8%) | 38 of 390 (9.7%) |
| C28 | No | 1,536 | 100 | 6.5% | 66 of 924 (7.1%) | 34 of 612 (5.6%) |
| C28 | **All alerts** | **2,299** | **171** | **7.4%** | | |

For reference, among all non-writers 0.87% started writing in both months (1,636 of 188,147 in C27; 1,628 of 188,170 in C28; same source as above).

Alerts by territory: `OUT/<cohort>/new_writer_alerts_by_territory` (467 territories).

### Technical notes

* The backtest uses the Rx table (V7) for actual NBRx, as NBA 3.0 did. The model's target table is built differently: on the doctors shared with NBA 3.0, the Rx table gives 9,098 NBRx in C27 vs 10,040 in the target (-9%) and 12,485 vs 10,949 in C28 (+14%); the existing-writer flags agree within 0.3%. The "all existing writers" and "all non-writers" reference rates above come from the target table, so compare them with the alert rates as a rough guide only.
* The 15,000 total-call limit is applied per group of territories solved together (same as NBA 3.0), so in practice only the 40-per-territory limit binds (see `F2F_Optimization_3_0_vs_3_1_before_after.md`).

### NBA 3.0 comparison options: files and details

* **A. NBA 3.0's real field alerts** for the same months: `kerendia_nba_3_volume/hcp_level_model/ops_pipeline_snapshots/nba_alerts/f2f_alerts/veeva_alerts_2026_08_27.parquet` (11,728 alerts, alert date 7 Sep 2026: 9,867 "Kerendia NBA ML Alert", 1,861 "Kerendia NBA NW Alert") and `veeva_alerts_2026_09_25.parquet` (11,525 alerts, 7 Oct 2026: 9,678 ML, 1,847 NW).
* **B. Re-run this F2F pipeline with the NBA 3.0 model** (`runs:/f583bcbc9d56477fae983d44c16f8c70/model`, 752 features) on its own feature snapshots (2026_08_27 for C27, 2026_09_25 for C28), with the same rules, ideally on the doctors in both universes (217,618 in C27, 218,498 in C28). Needs notebook changes for the NBA 3.0 features and call features.
