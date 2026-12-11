# NBA 3.1 feature selection: why some feature groups score low, and what we did about it

Written 9 Dec 2026, updated 10 Dec 2026. The story is in chapters 1-6; all detail tables are in the appendix.

## 1. The question
The feature selection results page shows, for every feature group, how many of its features made the top 2,000 (the "conversion rate" = selected features / all features of the group, out of 17,437). Many groups were very low, some at 0% (Copay, FTP, Speaker programs, Messages, iRep, Calendar). We wanted to know: is that because these features carry no information, because something is broken, or because of how the selection model works?

The rates are kept exactly as on the page.

## 2. What we found: the model never even tried most features
The selection model (03d_fv, trained on months c20-c24) was small: 121 trees and 7,449 splits for 11,232 candidate features. It used only **3,046 of them (27%)**. The other 8,186 were never tried, and 6,205 more of the 17,437 were not in the candidate list at all. A feature that is never tried cannot make the top 2,000, so a 0% group mostly means "never tried", not "tried and useless".

For the low groups the gap is large:

| Group | Features | Candidates | Tried by the model | Page rate |
| --- | --- | --- | --- | --- |
| Copay | 33 | 33 | **0** | 0.0% |
| Messages | 3 | 3 | **0** | 0.0% |
| FTP | 29 | 29 | 1 | 0.0% |
| iRep emails | 20 | 20 | 1 | 0.0% |
| Calendar | 3 | 3 | 1 | 0.0% |
| Speaker programs | 17 | 17 | 3 | 0.0% |
| High intent signals | 30 | 30 | 2 | 6.7% |
| OE | 320 | 320 | 33 | 7.2% |
| Veeva Link T1 / T2 | 63 | 63 | 9 | 9.5% |
| Digital paid media | 145 | 145 | 30 | 9.7% |
| Patient events PX | 825 | 641 | 100 | 5.9% |
| Patient events DX | 1,804 | 1,325 | 220 | 5.9% |
| Patient events RX | 1,966 | 1,402 | 272 | 7.6% |
| Monthly claims | 3,150 | 1,734 | 448 | 8.9% |
| Samples | 29 | 29 | 7 | 13.8% |
| All features | 17,437 | 11,232 | 3,046 | 11.5% (2,000) |

(Groups as in the feature dictionary, so NBRX / NRX / TRX and Rx claims include both of their page rows.)

And many of the untried features do carry information: **628 never-used features** show a clear link with new Kerendia prescriptions on their own (doctors with a value write at least 3x as often, on at least 500 doctor-months), and **477 of them** are not copies of features the model already used. Most of them are very sparse (often under 1% of doctors), which is why a small model passes over them.

So there are two ways to help the low groups: give them fewer, fuller features (step 2), and use a bigger selection model that tries more features (step 6).

## 3. How we sorted the 44 groups
Each group went into one of three buckets:
* **Fix** - something is broken in the build or the data.
* **Improve** - rate below 15% and at least 4 untried features with new information.
* **Justify** - everything else; the rate is explained, so keep it and write down why.

First result (step 1): **Fix 4, Improve 18, Justify 22.** After looking closer in step 2, only one of the four Fix items was a real bug, so the final result is **Fix 1, Improve 18, Justify 24, plus 1 data gap.** The groups are listed in appendix A2-A4.

## 4. What we did (step 2)
**The Fix items.**
* Years since graduation (`HCP_EXPERIENCE`): a real bug. Every month used today's value, so early months were up to about 2 years too high. **Fixed in Combine**; it is now worked out for each month.
* HQ email flag: not a bug. Doctors with no HQ email event count as emailable on purpose (decision D7 in the HQ email notebook). Moved to Justify.
* MMIT gaps: not a bug. Change features only compare months from the same data source, so they are empty right after the switch from DRG to MMIT; HPM features exist only from c21. Moved to Justify.
* DTC social: a data gap. The social data is missing for every doctor from c26. The code is fine; the source needs a refresh.

**The Improve groups.** Their information is spread over many tiny features, so we joined them into fuller ones (for example "HF competitor prescriptions" = Verquvo + Inpefa, or "any copay or FTP use in the last 12 months").
* 71 such features were built from existing features in a test notebook (`Review/02_step2_derived_features`). **28** passed both checks (clear link with new prescriptions, not a copy of a used feature) and were **added to Combine**. Each is listed under its original group, so the next run shows directly whether that group improves.
* Speaker programs needed new 3- and 6-month windows from the raw events, so **the speaker notebook itself was changed**: 13 new features, **10** with a clear link, and **8** of those are also new information (not copies of used features). They are in a test table for now.
* Some groups got nothing useful (Patient events DX and PX, Digital paid media, Competitor share). Details per group in appendix A6, every new feature in A7.

**Testing.** Everything was written to test tables or a test folder only. A Combine test run on 1,000 doctors passed all checks (right rows, no empty values, new features correct, years since graduation now changes over time). Details in appendix A5.

**What changed in the workspace:** two notebooks (Combine, speaker programs), one new notebook (`02_step2_derived_features`), this file, and three test outputs. No production table or job was changed.

## 5. What happens next (step 6: the new model run)
Everything runs on test copies first, so Sehar's tables are not touched and her agreement is only needed at the end (to copy the changes into her real tables).

**First: full Combine into a test table**
* Combine settings: `SPEAKER_TABLE_SUFFIX = _test` (reads the 30-feature speaker test table), `OUTPUT_TABLE_SUFFIX = _test` (writes `fv_combined_physician_data_test`, not the shared table), `TEST_HCP_SAMPLE = 0`, new `RUN_NAME`. Both settings are new (10 Dec) and empty by default, so normal runs behave as before.
* Expected: 8,252,328 rows; the fix, the 28 derived and the 13 speaker features.

**The run (03d_fv, changed 10 Dec)**
* Candidates = the same saved statistical lists (no statistical clean-up rerun) + business + MMIT + a new **step 2 group of 36** (28 derived + the 8 speaker features with new information), read from `feature_selection/_sample_all_hcps_24_train_months/step2_new_features/step2_new_features_36.csv`. Expected 11,232 + 36 = 11,268 candidates.
* 03d_fv settings: `FV_TABLE` = the test table, `FV_DICTIONARY_PATH` = the new Combine dictionary, `STEP2_FEATURES_CSV` = the list above, `OUT_VERSION = _v2` (output `model_based_single_c20_c24_fv/all_v2/`), `TRAIN_COHORTS = c20,...,c24`.
* Bigger model: new settings `LEARNING_RATE` (was fixed at 0.05) and `MIN_CHILD_SAMPLES` (was 100). Several seeds are not built yet.
* Outputs mark the new group (`STEP2_NEW` column, `step2_tier_counts.csv`).
* New task in job `1021609739898059` (not a new job).
* The 12 race / ethnicity features in `excluded_features/race_ethnicity_exclusion_list.csv` are left out when the top 2,000 are picked (results page step, after 03d_fv).
* Found in the dry check: 3 other features are new in today's source tables (`HCP_TIME_TO_ADOPT_KERENDIA` and 2 `MIN_DAYS_TO_PRESCRIBE_KERENDIA_*`). They are not on any list, so 03d_fv leaves them out and reports them.

**How we judge it**
* Each group's rate before vs after (same rule: selected / all features of the group).
* How many features the model tries per group (the table in chapter 2, before vs after).
* Which of the 36 new candidates (28 + 8) reach the top 2,000. Only then do we know which new features are really important.
* Groups still low after this get a written reason instead of more features.

## 6. Open items
* Sehar's agreement at the end, to copy the changes into her real speaker and combined tables.
* Combine widgets are still on the 1,000-doctor test setup.
* Notebook changes not committed to Git.
* For the EOD: HQ email flag works as designed (decision D7); DTC social data missing from c26 (source refresh needed); 50 SGLT2 / GLP-1 / MRA NBRx features stay out because the old competitor-share notebook was replaced by `fv_lrx_competitor_share` (Combine: "to be confirmed").
* Step 1 ideas not done: removing same-value FTP features, the duplicate Competitor share copy and OE counts that stop after c21; a DX CKD-stage family; speaker "ever" versions.

## 7. Comparing the five model iterations (10 Dec 2026)
The team ran five iterations on the new combined table (job `1021609739898059`: iteration 1 in run 203549473985726, iterations 2-5 in run 110877431596001). Full explanation in `Review/03_iteration_comparison.md`; CSVs in `feature_selection/_sample_all_hcps_24_train_months/iteration_comparison/`.

* **Iteration 1 (LightGBM) vs 2 (XGBoost): top 2,000 overlap is 54% (1,087), not 99%.** Top 100: 72%. Features above noise in both: 352 (it1 555, it2 867). The mix by category is almost the same (e.g. Claims 1,024 vs 997). In a sample check, 72% of the features only in the it1 top 2,000 have a close stand-in (rank corr >= 0.7) in the it2 top 2,000, so most of the difference is which near-copy gets the credit; 786 of the 913 it1-only features are below noise anyway.
* **Iteration 4 (claims-free) vs 5 (on top of claims):** rank correlation 0.63; only 6 of the top 15 and 45 of the top 100 are shared. Above noise: 259 in it4, 91 in it5. Iteration 5 is the basis for decisions.
* **Top 15 per non-claims group (iteration 5, above noise only): 73 features.** Market access (access) 15, Market access (payer split of claims) 15, Promotional personal 15, Static HCP 15, Promotional non-personal 8, Veeva Link 5. Calendar features are all noise.
* **Watch-outs:** "Market access - payer split of claims" (573 features: approved / rejected / Medicare / federal) and the two writing-status features in High intent signals (`MONTHS_SINCE_FIRST_KERENDIA_RX`, `KERENDIA_WRITER_EVER_FLAG`) come from claims, so they are not true non-claims levers.

---

# Appendix: details

## A1. How the checks were done
Inputs: results page `Strategy and Execution/kerendia_nba31_feature_selection_site/output/feature_selection_results.html` (top 2,000 by mean absolute SHAP, test months c25-c26); model run 03d_fv, output `model_based_single_c20_c24_fv/all/` (11,232 candidates, 500 shadows); feature values `kerendia_nba_3_1.fv_combined_physician_data`; target `notebook_output/target_variable/target_variable`.

1. **Did the model use each feature?** Split counts from the saved `model.txt`: 121 trees, 7,449 splits, **3,046 of 11,232 features used** (plus 173 of 500 shadows). The other 8,186 were never tested, so their low rank is not evidence of no signal.
2. **Signal on its own.** Training rows c20-c24, non-writers (1,342,314 rows, 8,569 with a new Kerendia NBRx). For each feature: NBRx rate when the feature has a value / rate when it has none. *Clear signal* = at least 3x, on at least 500 rows with a value. **628 never-used features have clear signal.**
3. **Copy of a used feature?** Rank correlation of each of the 628 with all 3,046 used features (49,041-row sample). *New information* = highest correlation below 0.7. **477 of 628 are new information.**
4. **Coverage over time.** Share of doctor-months with a value, per cohort c1-c26, 10% of doctors (29,682 per cohort). Looked for months with no data inside c20-c26 and big jumps between training and test months.

**Limits:** test 2 looks at one feature at a time (no control for the others); test 4 is a 10% doctor sample.

Note: for Rx claims, NBRX, NRX, TRX and Prior writing the page splits one feature family over two rows (Claims / Rx market and Market access). Tests 2-3 counts are for the whole family.

## A2. Fix (4): what we saw in step 1
The outcome after step 2 is in chapter 4 and A5.

| Category | Subcategory | Page rate | Problem found |
| --- | --- | --- | --- |
| Promotional - non-personal | HQ email | 18.8% (3/16) | `HQ_EMAILABLE_FLAG` = 1 for the 4.6M doctor-months with no HQ email record (old combine used 0). `HQ_HISTORY_MONTHS` = 12 for everyone (no information, by design). |
| Static HCP | Physician attributes | 22.7% (5/22) | `HCP_EXPERIENCE` uses the latest value in every cohort (one row per doctor in `fv_static_physician`), so early cohorts are up to about 2 years too high. |
| Market access | MMIT plan / geo access | 58.3% (60/103) | 23 features have months with no data inside c20-c26, e.g. `PCT_PAT_KERENDIA_HPM_*` empty until c21, `KERENDIA_NET_CHANGE_L6M` empty c18-c23. |
| Promotional - non-personal | DTC | 55.6% (5/9) | 3 DTC social features are empty in test cohort c26 (95% filled in every earlier cohort). |

## A3. Improve (18): what we proposed in step 1
What was actually built and kept is in A6.

| Category | Subcategory | Page rate | New-info features | Proposed action for step 2 |
| --- | --- | --- | --- | --- |
| Market access | Copay | 0.0% (0/33) | 24 | Signal sits in shares (age 65-74, 90-day, >$300, new-Rx fills); fill under 1%. Build a few denser features (any copay use, copay share of Kerendia fills, 3/6/12M). |
| Market access | FTP | 0.0% (0/29) | 8 | 12M fills / new-Rx fills carry signal; many features are the same value. Keep 1-2 per window, add FTP share of Kerendia fills. |
| Promotional - personal | Speaker programs | 0.0% (0/17) | 4 | 13 of 17 count features exist only as 12M. Signal in registered/signed-not-attended, invited, scientific events. Add 3M/6M and ever versions; combine "engaged with any event". |
| Patient events | DX | 5.9% (106/1,804) | 21 | Signal mostly dialysis-related encounters. Group rare codes into clinical families (dialysis, CKD stage) per window. |
| Patient events | PX | 5.9% (49/825) | 99 | Signal mostly dialysis training / ESRD procedures. Same: clinical families instead of single codes. |
| Patient events | RX | 7.6% (150/1,966) | 70 | Signal in phosphate binders (Renvela, Velphoro, Xphozah). Add drug-class features (phosphate binders) per window. |
| Promotional - non-personal | High intent signals | 6.7% (2/30) | 5 | New-writer flags and SMS sent carry signal. Combine into "any high-intent signal 3/6/12M". Note `SMS_SENT_3M` empty from c22. |
| Promotional - non-personal | OE | 7.2% (23/320) | 106 | Signal in adherence support, guidelines, dosing counts. Combine 320 into a few content themes x windows; drop content counts that stop after c21 (e.g. `OE_ACCESS_COVERAGE_COUNT_P6`). |
| Promotional - non-personal | Digital paid media | 9.7% (14/145) | 22 | Signal in MDCalc, Impiricus SMS, ReachMD. Combine by channel type (exposure vs engagement) x 3/6M; placements that start late (e.g. OpenEvidence from c23) only as part of a total. |
| Claims | Monthly claims | 8.9% (281/3,150) | 22 | Signal in Kerendia patients with GFR/UACR stage tests. Add a few stage-group totals instead of every stage x window. |
| Market access | Rx claims | 14.3% (116/810) | 43 (whole Rx claims family) | Signal in Kerendia claims by age group (30-50) and 60-day supply. Add a few patient-mix shares. |
| Rx market | NRX | 8.0% (80/1,001) | 8 | New info is Verquvo / Inpefa (HF drugs). Add an HF-competitor NBRx/NRx total. |
| Rx market | TRX | 8.0% (80/1,001) | 6 | Same: Verquvo / Inpefa switch and add-on. |
| Rx market | NBRX | 11.2% (112/1,001) | 12 | Same: Verquvo / Inpefa; one switch-from-Kerendia feature. |
| Rx market | Competitor share | 10.9% (20/183) | 4 | Verquvo / Inpefa (same values as the NBRX features). Keep one copy. |
| Market access | TRX | 12.0% (3/25) | (family count, see TRX) | Follows the TRX action. |
| Veeva Link | Activity and profile (T1 / T2) | 9.5% (6/63) | 5 | Signal in CKD / cardiorenal trials and kidney society. Combine into a few "CKD expert activity" features. |
| Promotional - personal | Samples | 13.8% (4/29) | 4 | Signal in failed samples and 40 mg samples. Add "any sample 3/6M" and 40 mg share; note fill doubles in c25-c26. |

In practice "Improve" means fewer, denser features. A larger or repeated selection model (step 6) is the second lever.

## A4. Justify (22)
After step 2, HQ email and MMIT plan / geo access are also Justify (see chapter 4), making 24.

| Category | Subcategory | Page rate | Why |
| --- | --- | --- | --- |
| Promotional - personal | Messages | 0.0% (0/3) | 2 of 3 follow F2F features closely (rho 0.77-0.95); only 1 with new information. |
| Promotional - personal | iRep emails | 0.0% (0/20) | Only 1 feature with new information. `IREP_OPEN_TRACKING_CHANGE_FLAG` is a period marker (0 until c22, 100% after); T1D / other features empty. |
| Calendar / launch timing | Calendar | 0.0% (0/3) | No feature passes the signal test. |
| Claims | Lab claims | 11.9% (17/143) | No new-information features. |
| Claims | Dx claims | 18.6% (21/113) | Normal selection. |
| Claims | Eligible patients | 21.2% (46/217) | Normal selection. |
| Claims | Rx NPS claims | 38.7% (63/163) | Normal selection. |
| Market access | NRX | 24.0% (6/25) | Normal selection. |
| Market access | NBRX | 32.0% (8/25) | Normal selection. |
| Market access | Prior writing | 44.4% (8/18) | Normal selection. |
| Patient events | LAB | 13.5% (7/52) | No new-information features. |
| Patient events | Add-on | 32.5% (13/40) | Normal selection. |
| Promotional - personal | MSL | 50.0% (1/2) | Normal selection. |
| Promotional - personal | F2F calls + account calls | 56.1% (32/57) | Normal selection. |
| Rx market | Adoption | 13.3% (2/15) | No new-information features. |
| Rx market | Prior writing | 50.0% (3/6) | Normal selection. |
| Static HCP | Market events | 33.3% (1/3) | Normal selection. |
| Static HCP | Comorbidity | 42.9% (6/14) | Normal selection. |
| Static HCP | Colocation / IDN | 52.9% (9/17) | Normal selection. |
| Static HCP | Census / SDoH | 83.3% (30/36) | Normal selection. 12 race / ethnicity features are excluded from the top 2,000 (list: `feature_selection/excluded_features/race_ethnicity_exclusion_list.csv`). |
| Veeva Link | Vendor scores (T3) + peers | 23.8% (5/21) | Normal selection. |
| Claims | Rx claims | 15.6% (603/3,862) | Rate at or above 15%; the family's new-information features are handled under Market access Rx claims (Improve). |

## A5. Step 2 details (9-10 Dec 2026)

Rule agreed: test tables first (`<table>_test`); no production table, job or Combine run changed.

**Fix group, after reading the producer notebooks**

| Item | Outcome | Evidence |
| --- | --- | --- |
| HQ email `HQ_EMAILABLE_FLAG` | Not a bug, move to Justify | Notebook 15 decision D7 (20 Nov): doctors with no HQ email event are emailable by default on purpose |
| `HCP_EXPERIENCE` | **Fixed in Combine (not run yet)** | `_prep_physician_experience` re-anchors the stored c28 value to each cohort's prediction year. Scratch test: 0 differences vs the old per-cohort values on 6,035,718 filled rows; 8,252,328 rows kept |
| MMIT gaps | Not a bug, move to Justify | `51_mmit` DEC-08: change features compare months from the same source only (DRG to 202509, MMIT from 202510), so 3M / 6M changes are empty right after the switch; DEC-11 / column notes: HPM features from c21 |
| DTC social, c26 | Source data gap, not code | Current `fv_promotional_non_personal_dtc` (written 8 Dec): social features empty (null) for every doctor in c26-c28, filled for 95.2% in c24-c25. Search features are fine. Needs a refresh of the social source; until then the test month c26 has no social data |

**Improve group: derived features (test table)**

Notebook `Review/02_step2_derived_features` builds 71 denser features from existing columns (all inputs are zero-imputed counts / flags) and writes `kerendia_nba_3_1.fv_derived_step2_test` (8,252,328 rows, 28 cohorts, 0 empty values). Same tests as step 1 (non-writers c20-c24):

| Group | New features | Clear signal | Also new information |
| --- | --- | --- | --- |
| Copay (copay or FTP, share of Kerendia claims) | 6 | 6 | 6 |
| FTP share of Kerendia claims | 3 | 1 | 1 |
| High intent (rep request or SMS) | 2 | 2 | 2 |
| Monthly claims (GFR stage 3-5, UACR stage 2-3) | 8 | 5 | 5 |
| Rx claims (age under 50, 60-90 day supply shares) | 6 | 6 | 3 |
| HF competitors (Verquvo + Inpefa) | 12 | 12 | 6 |
| Samples (any activity, 40 mg share) | 4 | 4 | 1 |
| Veeva Link CKD activity | 2 | 2 | 2 |
| OE content-theme groups | 15 | 12 | 1 |
| Patient events (dialysis DX / PX, phosphate binders) | 9 | 2 | 1 |
| Digital paid media (placements reached / engaged) | 4 | 0 | 0 |
| **Total** | **71** | **52** | **28** |

Digital totals are near-copies of `DIGITAL_ENGAGEMENT_RATE_6M` / `OE_EXPOSURE_TOUCHPOINT_P3` (rho 0.89-0.99): drop them. OE and patient-event groups mostly copy used features.

**Added to Combine (9 Dec 2026, not run yet):** the 28 features that passed both tests are now built in `NBA_3_1_Combine_Physician_Data_FV` (new cell 7b, used at the end of `build_set`, listed in the dictionary under the sub-category of their inputs). Check: the cell's code run on today's combined table gives the same values as the test table for all 28 features on all 8,252,328 rows. The other 43 test features are not added. Combine output: 17,437 source features (today's tables) + 3 calendar + 28 step 2 = 17,468 features.

**Speaker programs (10 Dec 2026):** `speaker_program_feature` now adds 13 features (E-5): 3M / 6M of any-event attendance, signed, registered, invited and scientific events, and any speaker-program contact 3 / 6 / 12M (30 features in total). `FV_TABLE_SUFFIX = "_test"`, so the run wrote only `fv_promotional_personal_speaker_programs_test` (8,252,328 rows, 0 duplicates, no nulls, all 7 notebook checks pass; new windows always 3M <= 6M <= 12M). On non-writers c20-c24, 10 of the 13 show clear signal (lift 3.8-7.5 on >= 500 rows); best: `SPKR_SIGNED_NO_ATND_3M` 7.5, `SPKR_ANY_STATE_3M` 7.0. The 17 old features differ from the 8 Dec production table on at most 846 of 8.25M rows (the calculation was not changed; most likely newer Snowflake data). Copy check (10 Dec): 8 of the 10 are new information; see A7. Combine reads the production table, so these features reach Combine only after the production table is replaced (`FV_TABLE_SUFFIX = ""`, with Sehar).

**Combine test run, 1,000 doctors (10 Dec 2026):** output only in `notebook_output/combined_2026_12_09_step2_test/hcp_combined/_test_sample_1000/` (shared table not touched). 28,000 rows (1,000 doctors x 28 months), no duplicate rows, all 7 month groups, 17,468 feature columns = dictionary, no empty values. All 28 new features match their inputs and none is all zero. `HCP_EXPERIENCE` now changes across months for 765 of 1,000 doctors (example: 17 in c1-c6, 18 in c7-c18, 19 in c19-c28).

## A6. Improve: outcome per group (step 2)

"Kept" = passed both step 1 tests (at least 3x NBRx rate on at least 500 non-writer rows, rank correlation below 0.7 with every feature the model used). Kept features are candidates, not proven important: importance is only known after the step 6 model run.

| Subcategory | Built | Kept | Notes |
| --- | --- | --- | --- |
| Copay | 6 | 6 | Any copay or FTP fill, copay share of Kerendia claims (3 / 6 / 12M) |
| FTP | 3 | 1 | FTP share of Kerendia claims 12M; 3M / 6M on too few doctors. Removing same-value FTP features not done |
| Speaker programs | 13 | 8 | Built in the speaker notebook (test table). 10 with clear signal; 2 of them copy the existing attendance features. "Ever" versions not built |
| Patient events DX | 3 | 0 | Dialysis diagnosis family: lift 1.6-1.8 only. CKD-stage family not built |
| Patient events PX | 3 | 0 | Dialysis / ESRD procedure family: lift 1.8-2.1 only |
| Patient events RX | 3 | 1 | Phosphate binders 90 days (lift 3.5); 180 / 360 days copy existing features or weaker |
| High intent signals | 2 | 2 | Rep request or SMS (3M, 12M). New-writer flags left out (they describe writing itself) |
| OE | 15 | 1 | Practical content 3M; the other theme groups copy existing OE features (rho 0.78-1.0). Dropping counts that stop after c21 not done |
| Digital paid media | 4 | 0 | Placement totals copy existing features (rho 0.89-0.99) |
| Monthly claims | 8 | 5 | GFR stage 3-5 (3 / 6 / 12M), UACR stage 2-3 (6 / 12M) |
| Market access Rx claims | 6 | 3 | Kerendia patients under 50, share (3 / 6 / 12M); 60-90 day supply shares copy existing features (rho 0.99) |
| NBRX (Rx market) | 4 | 4 | HF competitors Verquvo + Inpefa, 1 / 3 / 6 / 12M |
| NRX (Rx market) | 4 | 1 | HF competitors 1M; longer windows copy existing features |
| TRX (Rx market) | 4 | 1 | HF competitors 1M; longer windows copy existing features |
| Market access TRX | - | - | Covered by the TRX row |
| Competitor share | 0 | 0 | Not built: its signal is the same Verquvo / Inpefa values as the NBRX features. Removing the duplicate copy not done |
| Veeva Link T1 / T2 | 2 | 2 | CKD / cardiorenal activity sum and any-activity flag |
| Samples | 4 | 1 | 40 mg share 12M; "any sample activity" copies existing features (rho 0.94-1.0) |
| **Total** | **71 + 13** | **28 + 8** | 28 in Combine; all 13 speaker features are in the speaker test table (the notebook makes all of them) |

Groups that got nothing useful (DX, PX, Digital, Competitor share) and those with one kept feature go to Justify if their rate stays low after step 6.

## A7. Features added

**The 28 kept derived features (Combine cell 7b).** Lift = NBRx rate with a value / without, non-writers c20-c24; rho = highest rank correlation with a feature the model used.

| Feature | Subcategory | Lift | rho |
| --- | --- | --- | --- |
| CPY_OR_FTP_ANY_3M | Copay | 6.27 | 0.25 |
| CPY_OR_FTP_ANY_6M | Copay | 6.15 | 0.29 |
| CPY_OR_FTP_ANY_12M | Copay | 6.45 | 0.30 |
| CPY_FILLS_SHARE_OF_KERENDIA_3M | Copay | 6.01 | 0.26 |
| CPY_FILLS_SHARE_OF_KERENDIA_6M | Copay | 6.00 | 0.30 |
| CPY_FILLS_SHARE_OF_KERENDIA_12M | Copay | 6.11 | 0.30 |
| FTP_FILLS_SHARE_OF_KERENDIA_12M | FTP | 11.41 | 0.16 |
| HIS_RAR_OR_SMS_3M | High intent signals | 4.94 | 0.19 |
| HIS_RAR_OR_SMS_12M | High intent signals | 4.90 | 0.31 |
| KER_CLAIMS_GFR_STAGE_3_5_3M | Monthly claims | 4.84 | 0.09 |
| KER_CLAIMS_GFR_STAGE_3_5_6M | Monthly claims | 6.38 | 0.10 |
| KER_CLAIMS_GFR_STAGE_3_5_12M | Monthly claims | 6.36 | 0.12 |
| KER_CLAIMS_UACR_STAGE_2_3_6M | Monthly claims | 5.28 | 0.09 |
| KER_CLAIMS_UACR_STAGE_2_3_12M | Monthly claims | 6.28 | 0.09 |
| KER_CLAIMS_AGE_UNDER_50_SHARE_3M | Rx claims | 8.41 | 0.31 |
| KER_CLAIMS_AGE_UNDER_50_SHARE_6M | Rx claims | 8.00 | 0.33 |
| KER_CLAIMS_AGE_UNDER_50_SHARE_12M | Rx claims | 7.07 | 0.34 |
| HF_COMP_NBRX_CLAIMS_1M | NBRX | 6.61 | 0.29 |
| HF_COMP_NBRX_CLAIMS_3M | NBRX | 6.04 | 0.42 |
| HF_COMP_NBRX_CLAIMS_6M | NBRX | 5.28 | 0.56 |
| HF_COMP_NBRX_CLAIMS_12M | NBRX | 4.83 | 0.69 |
| HF_COMP_NRX_CLAIMS_1M | NRX | 5.62 | 0.49 |
| HF_COMP_TRX_CLAIMS_1M | TRX | 5.14 | 0.69 |
| SMPL_40MG_SHARE_12M | Samples | 6.22 | 0.34 |
| OE_THEME_PRACTICAL_COUNT_P3 | OE | 3.32 | 0.53 |
| PAT_RX_PHOSPHATE_BINDER_PATIENT_CODE_SUM_90D | Patient events RX | 3.51 | 0.68 |
| veeva_ckd_activity_sum | Veeva Link T1 / T2 | 3.06 | 0.49 |
| veeva_ckd_any | Veeva Link T1 / T2 | 3.05 | 0.48 |

The other 43 of the 71 are in `fv_derived_step2_test` and the notebook output (`Review/02_step2_derived_features`, cell 4) but not in Combine.

**The 13 new speaker features (speaker test table).** Rows = non-writer rows c20-c24 with a value (of 1,342,314). rho = highest rank correlation with any of the 3,046 features the model used (44,737-row sample, as for the 28).

| Feature | Rows | Lift | Clear signal | rho | New information |
| --- | --- | --- | --- | --- | --- |
| SPKR_SIGNED_NO_ATND_3M | 3,060 | 7.53 | yes | 0.11 | yes |
| SPKR_ANY_STATE_3M | 4,847 | 7.00 | yes | 0.45 | yes |
| EVT_ATTENDED_ANY_3M | 1,476 | 6.73 | yes | 0.71 | no (copies SPKR_ATTENDED_3M) |
| SPKR_REGISTERED_NOT_ATTENDED_6M | 544 | 6.06 | yes | 0.04 | yes |
| SPKR_SIGNED_NO_ATND_6M | 6,395 | 5.74 | yes | 0.14 | yes |
| SPKR_ANY_STATE_6M | 10,216 | 5.60 | yes | 0.47 | yes |
| EVT_ATTENDED_ANY_6M | 3,416 | 5.05 | yes | 0.79 | no (copies SPKR_ATTENDED_6M) |
| SPKR_ANY_STATE_12M | 15,954 | 4.85 | yes | 0.50 | yes |
| SCI_EVENT_ATTENDED_6M | 663 | 4.02 | yes | 0.15 | yes |
| SPKR_INVITED_6M | 749 | 3.77 | yes | 0.03 | yes |
| SPKR_REGISTERED_NOT_ATTENDED_3M | 237 | 6.62 | no (under 500 rows) | 0.03 | - |
| SCI_EVENT_ATTENDED_3M | 284 | 5.52 | no (under 500 rows) | 0.13 | - |
| SPKR_INVITED_3M | 432 | 3.63 | no (under 500 rows) | 0.02 | - |

The 6M windows are fairly close to their own 12M versions (rho 0.77-0.87), but those 12M features were barely tried by the model (3 of 17 speaker features used), so they still add new information to the model.
