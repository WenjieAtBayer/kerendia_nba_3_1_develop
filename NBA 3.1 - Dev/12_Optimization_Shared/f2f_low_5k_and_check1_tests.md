# F2F: we tried to fix the failing client check (NBA 3.0 vs NBA 3.1, Sep and Oct 2026)

*Written:* 18 Dec 2026. These are tests on the saved F2F results only. No notebook, job or output was changed.

## The story in one minute

**Words used here:**

* **Group 2** = doctors the plan says to visit. **Group 1** = doctors the plan says not to visit.
* **Visited** = a rep really visited the doctor that month.
* **Wrote** = the doctor wrote at least one new Kerendia prescription (NBRx) that month.

**What the client checks.** The client looks at four things. Three of them already pass for both 3.0 and 3.1:

* Group 2 doctors who were visited do better than Group 2 doctors who were not.
* Visited doctors in Group 2 do better than visited doctors in Group 1.
* Not visited doctors in Group 2 do better than not visited doctors in Group 1.

The one that fails: **visited Group 2 doctors should do better in 3.1 than in 3.0.** They don't. In Sep, 31.1% of them wrote in 3.1 against 32.1% in 3.0. Oct is the same (32.3% vs 33.4%).

**What we tried.**

| What we tried | What happened |
| --- | --- |
| Never visit the 5,000 weakest doctors, so the visits go to better doctors | No change at all. The plan already never visits them, so the same doctors get visits. |
| Pick doctors by their chance of writing instead of expected NBRx | No change |
| Mix the 3.0 and 3.1 predictions | Small improvement, still fails |
| Drop the limit of 40 visits per territory | No change |
| Plan fewer visits (5,000 instead of 15,000 for the middle doctors) | Almost passes, but we lose about 1,000 NBRx a month |

So no fix works without losing NBRx.

**Why it fails (3.1 is not picking worse doctors).** A simple way to see it, using Sep:

* Both plans share most of their visited doctors: 7,144. Those doctors give the same result in both plans.
* On top of that, 3.1 adds 518 visited doctors of its own and 3.0 adds 171.
* 3.1's extra doctors write *more often* than 3.0's extra doctors (8.7% vs 6.4%).
* But all these extra doctors are small writers compared with the shared 7,144 (about 33% wrote). 3.1 adds three times as many of them, so its average goes down.

It's like two shopping lists that share the same main items: one list adds more cheap extras. Its average price per item goes down, even if its extras are better value.

We also checked how well each model puts writers at the top of its list, using the same doctors for both. 3.1 does it better than 3.0 in both months.

**What we suggest.** Don't change the plan only to pass this check. Show the client two simple numbers next to it, where 3.1 wins in both months:

* Total doctors who wrote among visited Group 2 doctors: 3.1 has more (Sep 2,381 vs 2,347; Oct 2,619 vs 2,592).
* The doctors that only one plan picked: 3.1's write more often (Sep 8.7% vs 6.4%; Oct 11.2% vs 8.2%).

The sections below give the full numbers.

## 1. The "never visit the 5,000 weakest doctors" idea

The 5,000 weakest = the doctors with the lowest predicted NBRx. The table shows whether the plan visits them today. "Current rule" is the plan the team uses now; "old optimizer" is the earlier plan.

| Plan | Doctors in the lowest 5,000 (Sep / Oct) | Of them in Group 2 | Their NBRx in Group 2 | All their NBRx |
| --- | --- | --- | --- | --- |
| 3.1, current rule | 4,934 / 4,941 | 0 / 0 | 0 / 0 | 67 / 61 |
| 3.0, current rule | 4,899 / 4,910 | 0 / 0 | 0 / 0 | 129 / 115 |
| 3.1, old optimizer | 4,934 / 4,941 | 2,619 / 2,535 | 41 / 28 | 67 / 61 |
| 3.0, old optimizer | 4,899 / 4,910 | 597 / 513 | 23 / 14 | 129 / 115 |

* Slightly fewer than 5,000 doctors, because a few doctors are in two territories. None of them is in the top 5,000.
* **Current rule:** when we take the lowest 5,000 out before picking, the 15,000 picked doctors are exactly the same, in both models and both months. About 1,500-1,800 of the lowest doctors make their territory's top 40 (small territories), but they are always cut at the national 15,000 step, so removing them changes nothing.
* **Old optimizer:** the idea would move about 2,600 calls a month away from weak doctors in 3.1. We did not test it, because the old optimizer picks doctors by the extra NBRx the model expects from a call, and for 3.1 that number is close to zero and noisy (earlier team finding: its picks did worse than random). The doctors it would give those calls to would not be trustworthy either.

## 2. The other fixes we tried

The top 5,000 doctors always keep their visit. Each cell for a month shows: share of visited Group 2 doctors who wrote / NBRx per visited Group 2 doctor. "Check 1" is the failing check.

| Plan | Group 2 NBRx (Sep / Oct) | Group 2 visited, Sep | Group 2 visited, Oct | Check 1 |
| --- | --- | --- | --- | --- |
| 3.0, current rule | 7,254 / 8,144 | 32.1% / 0.587 | 33.4% / 0.627 | baseline |
| 3.1, current rule | 7,336 / 8,113 | 31.1% / 0.568 | 32.3% / 0.602 | fails |
| 3.1, rank middle by chance of writing | 7,348 / 8,113 | 31.1% / 0.569 | 32.4% / 0.603 | fails |
| 3.1, mix of 3.1 and 3.0 predictions | 7,335 / 8,128 | 31.5% / 0.576 | 32.7% / 0.610 | fails |
| 3.1, no 40-per-territory limit | 7,413 / 8,203 | 31.2% / 0.570 | 32.3% / 0.600 | fails (3.0 same rule: 32.3% / 0.594, 33.8% / 0.634) |
| 3.1, 10,000 middle calls | 7,038 / 7,752 | 35.5% / 0.659 | 36.9% / 0.696 | fails (3.0 same rule: 36.4% / 0.676, 37.7% / 0.724) |
| 3.1, 5,000 middle calls | 6,316 / 6,992 | 43.4% / 0.835 | 45.3% / 0.894 | Sep passes, Oct NBRx per doctor just misses (3.0 same rule: 42.7% / 0.826, 44.9% / 0.899) |

* The other three client checks pass in every row.
* Fewer middle calls make Group 2 smaller and stronger, so the per-doctor numbers go up, but total Group 2 NBRx goes down.

## 3. Why the check fails

**Visited Group 2 doctors, split into the ones both plans picked and the ones only one plan picked:**

| Visited Group 2 doctors | Sep: doctors / wrote / NBRx | Oct: doctors / wrote / NBRx |
| --- | --- | --- |
| In both plans | 7,144 / 32.7% / 4,279 | 7,497 / 34.0% / 4,793 |
| Only in the 3.1 plan | 518 / 8.7% / 76 | 607 / 11.2% / 85 |
| Only in the 3.0 plan | 171 / 6.4% / 13 | 268 / 8.2% / 25 |

**How well each model ranks the same doctors** (doctors outside both top 5,000 lists; AUC = how well a model puts writers above non-writers, 0.5 = chance, 1.0 = perfect):

| Doctors | Sep: 3.1 / 3.0 | Oct: 3.1 / 3.0 |
| --- | --- | --- |
| All middle doctors | 0.753 / 0.715 | 0.753 / 0.723 |
| Middle doctors that reps visited | 0.683 / 0.634 | 0.691 / 0.652 |

## 4. A fairer way to show the check

| Group 2 visited doctors | Sep: 3.1 / 3.0 | Oct: 3.1 / 3.0 |
| --- | --- | --- |
| Doctors who wrote | 2,381 / 2,347 | 2,619 / 2,592 |
| NBRx | 4,355 / 4,296 | 4,878 / 4,872 |
| Write rate of the doctors only one plan has | 8.7% / 6.4% | 11.2% / 8.2% |

3.1 is ahead on all three in both months (Oct NBRx is close: +6).

## 5. What we did not do

* No code, job or output was changed; nothing was rerun.
* The "5,000 weakest" idea was not tested with the old optimizer (see section 1).
* New writers were not part of this test.
* Like the other F2F results, these numbers show which doctors write, not that the visits cause the NBRx.

## Details for the team

**Runs and outputs used** (base `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_11_new38_prod/f2f_optimization/`):

| Plan | Run | Folder |
| --- | --- | --- |
| 3.1, current rule (`EW_SELECTION` top_pred) | 463266646740026 (job 76904572586914) | `iteration_5_2238/lgb_tweedie_round_B_best_v1_ewtop/` |
| 3.0, current rule (`EW_SELECTION` top_pred) | 460126262404998 (job 705649357121991) | `nba_3_0/lgb_tweedie_f583_best_v1_tv_ewtop/` |
| 3.1, old optimizer | 1065961688305288 | `iteration_5_2238/lgb_tweedie_round_B_best_v1/` |
| 3.0, old optimizer | 584604444776833 | `nba_3_0/lgb_tweedie_f583_best_v1_tv/` |

All four: top 5,000 fixed at 1 call, 40 calls per territory, 15,000 middle calls. Tables per month folder (`c27/`, `c28/`): `top_5k_hcp_df_only_existing_writers`, `other_counterfactual_hcp_df_only_existing_writers` (scenario 2 = 1 call), `nbrx_results_after_optimization_w_pred_value_only_existing_writers`, `call_metric_backtest_existing_writers`.

**How the tests were done:**

* **Lowest 5,000:** lines from `other_counterfactual_hcp_df_only_existing_writers` with 1 call (`SCENARIO_ID` 2), sorted by `PRED_VALUE` ascending, then `PROVIDER_ID`; first 5,000 lines. This is the same ranking 03_01 uses for the top 5,000, from the other end.
* **Current rule rebuilt** like the top_pred selection in 03_02: top 40 per territory by `PRED_VALUE` (1 call), then the best 15,000 nationally. The rebuild gives exactly the job's picks in all four cases (both models, both months). Each fix in section 2 changes only the ranking score or the limits in this rebuild.
* **Chance of writing:** `P_WRITE` from the 3.1 hurdle model, round_B (`modelling/iteration_5_2238/hurdle_lgb/round_B/predictions/predictions_c25_c28.parquet`), every middle doctor matched.
* **Mix:** average of each doctor's percentile rank under the 3.1 and 3.0 predictions (1 call); 20 Oct doctors without a 3.0 prediction get the lowest 3.0 rank.
* **Visited doctors:** the job builds this list from Snowflake (`called_hcps_in_prediction_window` in 00_settings). Here the Unity Catalog copy `kerendia_metric_views.fact_calls` was used, calls with Kerendia as the only product (`is_kerendia_only`) in the month. It matches the job within 0.5%: Group 2 visited doctors 7,662 vs 7,698 (3.1 Sep), 8,104 vs 8,128 (3.1 Oct), 7,315 vs 7,348 (3.0 Sep), 7,765 vs 7,787 (3.0 Oct). The tables above use this list, so they can differ slightly from the job's backtest tables (for example 3.1 Sep: 31.1% here, 31.2% in the job's table).
* **NBRx:** actual NBRx from the target variable, as in the job (`ACTUAL_NBRX`), one value per doctor. Group 2 NBRx matches the job's backtest table exactly (7,336 / 8,113 for 3.1, 7,254 / 8,144 for 3.0).
* **AUC:** on doctors outside both top 5,000 lists (21,357 in Sep, 22,086 in Oct), with each model's prediction at 1 call (highest line per doctor) and "wrote at least 1 NBRx" as the outcome.

**Full check numbers, current rule** (doctors / conversion / NBRx per doctor):

| Group | 3.1 Sep | 3.0 Sep | 3.1 Oct | 3.0 Oct |
| --- | --- | --- | --- | --- |
| Group 2 visited | 7,662 / 31.1% / 0.568 | 7,315 / 32.1% / 0.587 | 8,104 / 32.3% / 0.602 | 7,765 / 33.4% / 0.627 |
| Group 2 not visited | 11,834 / 17.4% / 0.252 | 12,202 / 16.7% / 0.242 | 11,386 / 19.1% / 0.284 | 11,753 / 18.6% / 0.278 |
| Group 1 visited | 708 / 6.5% / 0.071 | 1,055 / 7.6% / 0.107 | 982 / 6.6% / 0.081 | 1,321 / 8.6% / 0.107 |
| Group 1 not visited | 6,749 / 2.4% / 0.027 | 6,381 / 2.9% / 0.033 | 7,223 / 2.8% / 0.031 | 6,837 / 3.0% / 0.035 |
