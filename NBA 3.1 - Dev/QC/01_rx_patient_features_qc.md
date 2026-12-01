# QC 01: RX patient features, NBA 3.1

**QC status:** DONE, 23 Nov 2026 (claim type 1 of 5; next: 02 DX)  
**Verdict:** PASS with actions. The feature values are correct: the HCP trace matched 9,800 of 9,800 values and 31 invariant checks found 0 violations. 2 fixes, 3 documentation fixes and 4 modelling notes are open (section 9).  
**QC run:** 23 Nov 2026, serverless, on the outputs of job `291453576693992` run `33940649731782` (written 2026-11-03). The notebook was not re-run.

How to use: fill section 1 and 2 first, record numbers in section 3, then sections 4 to 9. A check is closed only with evidence (number + cell / query). Do not re-run the feature notebook unless agreed (it overwrites the outputs). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `03_patient_features/Final Notebooks/RX_Patient_Features` (17 cells) |
| Helpers (`%run`) | `00_connection` (NBA 3.0 Ops), `00_event_list_config`, `00_cohort_generation`, `00_Patient_Feature_Helpers_31`, run from `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop` (user: same as the `_sa` copies) |
| Rule files | `Strategy and Execution Markdowns/`: `03_Patient_Features_AI_Readiness_Plan.md` (section 7 rules, section 6 helpers), `01_Patient_Features_Strategy_File.md`, `02_Patient_Features_Additional_Feature_Recommendations.md` (section 1 removals); skill `databricks-skills/patient_features_skills/SKILL.md` sections 3 to 5 |
| Inputs | `<V31>/hcp_level_model/dev_pipeline/query_output/`: `rx_input_claims_total_events_and_first_occ_features_input` (`rx_all`: First Occurrence + Recency) and `rx_input_claims_12M_features_input` (`rx_12m`: Frequency). Written by `01_Input_data_creation` (job `665032125276460`) from Snowflake `STG_CAR_IQV_LAAD_FCT_RX` with `CLAIM_TYPE = 'PD'`, then the NDC crosswalk from `pt_lvl_nbrx`, then `apply_event_list` |
| Market basket | `<V31>/feature_selection/Kerendia NBA 3.1 - Rx Event List.csv`: 346 names, 258 EVENT_GROUPs; key = product name via NDC crosswalk from `pt_lvl_nbrx` |
| Outputs | `<V31>/notebook_output/patient_features/rx/`: `rx_first_occurrence_features` (398 features), `rx_recency_features` (278), `rx_frequency_features` (1,290) = 1,966 features; plus `rx_first_occurrence_censor_report` |
| Universe | `<V31>/HCP_Universe_without_call_hcps`: 294,727 HCPs (agreed universe; readiness's 314,920 is out of date) |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28 (c1-c24 train, c25-c26 test, c27-c28 holdout); c1 lookback 2023-06-01 to 2024-05-01 |
| Expected grain | One row per `PROVIDER_ID` x `COHORT` (frequency at `SVC_DT_M = LOOKBACK_END_DATE`); rows = universe x 28 unless all-null rows are dropped by design (record which) |
| NBA 3.0 counterpart | `01_rx_features_rec_&_first_occ`, `01_rx_frequency_features` (`NBA 3.0 Ops - Pipeline/03_Feature_Engineering/01_Patient_Features`) |
| NBA 3.0 final model | 752 features: `/Users/sehar.aejaz.ext@bayer.com/Extra Notebooks/Final NBA 3.0 Modeling Features.xlsx` (125 patient features in total across RX / DX / PX / LAB + hosp); MLflow run `f583bcbc9d56477fae983d44c16f8c70` |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` per output vs universe; rows per cohort; duplicate (`PROVIDER_ID`, `COHORT`) keys; `left_anti` output vs universe; universe HCPs with no RX claims | Output HCPs within universe, 0 duplicates, row count explained | PASS (1 note) |
| Q2 | Right cohorts | File loaded is `cohorts/claims` (not `promotional`); metadata family `claims`, offset 0; output `COHORT` set = c1..c28; per cohort lookback start / end and `SVC_DT_M` = cohorts.parquet | 0 mismatches | PASS |
| Q3 | Windows and leakage | Month-boundary window (`>= lookback_start`, `< add_months(lookback_end, 1)`); last day of end month in, 1st of next month out; First Occurrence `EVENT_TIME >= 0` | No claim after the last included day contributes | PASS |
| Q4 | Data sources vs readiness | `INPUT_PATHS_31` keys resolve to the section 1 files; row counts and date ranges vs readiness; history covers c1 lookback minus the longest lag (2023-05-01 for `rx_12m`); claim status filter; `%run` targets; no read or write on `kerendia_nba_3_volume` outputs | Same sources, differences explained (section 5) | PASS (2 notes) |
| Q5 | Market basket | Pivot columns vs `event_groups("rx")`; groups with 0 claims; no non-basket or raw (unclubbed) names; clubbing of split names (rule #5) | Columns come from the fixed list; empty groups listed | PASS |
| Q6 | All features made | Columns per sub-family (FO, Recency, Freq A to D) vs expected list from skill + readiness section 7; data types | 0 missing, 0 unexpected columns | PASS |
| Q7 | Business rules | Rule table, section 4 | Every rule matches, or the difference is documented and agreed | PASS (differences in section 4) |
| Q8 | Fill rate | Per feature: % null, % zero, % non-zero, min / max; all cohorts, per split, c28 (section 6, full table in appendix A) | No unexpected nulls; flags for all-null, constant, > 99.5% zero, sudden change between cohorts; caps / sentinels reported apart | PASS (flags) |
| Q9 | NBA 3.0 752 coverage | Every RX patient feature in the 752 with SHAP rank, mapped in section 7 | 0 features skipped without a written reason | PASS |
| Q10 | Preserved vs new | Section 7 | Every 3.1 feature labelled preserved / replaced / new; every dropped 3.0 feature has a reason | PASS |
| Q11 | HCP trace | Section 8, at least 5 HCPs, recomputed from the input files independently of the notebook | Output = recompute for every value traced | PASS (9,800 / 9,800) |
| Q12 | Invariants | Recency counts nested (30 <= 60 <= ... <= 360); `NUM_OF_PATIENTS` 90 <= 180 <= 360; FREQ lags nested (1 <= 2 <= 3 <= 6 <= 12M); FO in [0, 365]; `_FIRST_CLAIM_BEFORE_WINDOW` = 1 exactly when capped; log-ratio finite; counts >= 0; patients <= claims | 0 violations | PASS |
| Q13 | NBA 3.0 output comparison | Preserved features vs 3.0 output at the closest lookback end: HCPs with value > 0, mean, Spearman per feature | Differences explained (basket, universe, censoring, cohort dates) | PASS (1 note) |
| Q14 | Reproducibility and docs | Outputs come from the full-universe run (not `_test_sample_*`), `_tmp` removed, run id recorded; notebook header, readiness and skill match the run | No stale text | FAIL (stale config path + docs) |

Output files (all Delta, in `<V31>/notebook_output/patient_features/rx/`): `rx_first_occurrence_features`, `rx_recency_features`, `rx_frequency_features`, `rx_first_occurrence_censor_report`.

## 3. Evidence log

| # | Result (numbers) | Where (cell / query) | Notes |
| --- | --- | --- | --- |
| Q1 | Universe 294,727 rows = 294,727 distinct HCPs. FO 8,056,166 rows / 293,947 HCPs; REC 8,046,833 / 294,454; FREQ 8,245,160 / 294,470 (exactly 294,470 per cohort). 0 duplicate keys and 0 HCPs outside the universe in all 3 outputs. 151 universe HCPs have no claim in `rx_all` (e.g. `10035636`: 0 rows in all 3 outputs) | QC session, output scans | Rows are not universe x 28 (8,252,356): FO drops all-null rows, REC writes only HCP x cohort with a claim, FREQ skeleton = HCPs with any `rx_12m` claim. Downstream joins must left-join on the universe and fill |
| Q2 | 28 cohorts from `cohorts/claims/cohorts.parquet`, `metadata.json` family `claims`, offset 0; c1-c24 Training, c25-c26 Testing, c27-c28 Holdout. Output `COHORT` sets = c1..c28; lookback dates 0 mismatches | QC session | |
| Q3 | Helpers: window `EVENT_DATE >= START` and `< add_months(END, 1)`; FO `EVENT_TIME >= 0` kept. REC `MIN_EVENT_TIME` in [0, 365] on all rows; trace (claims after the last day excluded) matched 100%. Case 4: claim on 2026-08-31 gives `MIN_EVENT_TIME = 0` (last day in) | Helpers code, Q11, Q12 | |
| Q4 | Inputs read from `<V31>/hcp_level_model/dev_pipeline/query_output/`. `rx_all` 4,025,280,239 rows, 2021-01-02 to 2026-08-31; `rx_12m` 2,547,955,416 rows, 2023-05-01 to 2026-08-31 (starts before c1 lookback 2023-06-01). Both `CLAIM_TYPE = 'PD'` only. Writes to `kerendia_nba_3_volume` not checked | Input scans, input notebook | Notes: (1) `INPUT_PATHS_31` in the `_sa` `00_event_list_config` points to `.../ops_pipeline/query_output/`, which does not exist; (2) input files were rewritten 2026-11-06 (run `447282206990649`), after the output run (2026-11-03) |
| Q5 | Event list 346 names -> 258 groups (116 clubbed rows). 258 / 258 groups have claims in both inputs; 0 names outside the list. Clubbing checked on `EDARBI` + `EDARBYCLOR` -> `EDARBI_AZILSARTAN_FAMILY` (case 5) | QC session | 0 empty groups, so the > 10% stop rule is not hit |
| Q6 | FO: 234 value + 164 flag + 4 keys = 402 cols (24 DROP events have no column). REC: 258 `MIN_EVENT_TIME_*` + `TOTAL_EVENTS_RX`, `UNIQUE_EVENTS_RX` + 6 x (`TOTAL_`, `UNIQUE_`, `SKEWNESS_`) + 3 keys = 281. FREQ: 258 x 3 `NUM_OF_PATIENTS` + 258 x 2 `LOGRATIO` + 4 keys = 1,294. No `FREQ_*_IN_LAST_*` columns | Output schemas | 1,966 features in total |
| Q7 | See section 4 | Notebook + helpers | |
| Q8 | See section 6. 0 all-null features; 1 constant; 316 features < 0.5% non-zero; 218 with > 5 point train-vs-holdout change | QC session | |
| Q9 | 59 RX patient features in the 752 (7.99% of SHAP); all 59 mapped (section 7) | Final NBA 3.0 Modeling Features.xlsx | |
| Q10 | 12 preserved (4.64% SHAP), 46 replaced (3.34%), 1 dropped with reason (0.01%); 58 / 58 mapped 3.1 columns exist in the output | QC session | `DILTIAZEM_HCL` 90 d moved from preserved to replaced after Q13 (split into 5 groups in 3.1) |
| Q11 | 5 HCPs x c28 + 1 HCP x c5; 9,800 values recomputed in pandas from the input files; 0 mismatches (skewness not recomputed) | QC session | Section 8 |
| Q12 | 28 within-table checks (REC 16, FO 7, FREQ 5) + 3 cross-table checks: 0 violations. Includes REC 30 <= ... <= 360 <= total, `UNIQUE_EVENTS` = count of non-null `MIN_EVENT_TIME`, FO CAP <= 365, flag = 1 only at 365, `NUM_OF_PATIENTS` 90 <= 180 <= 360, log-ratio finite and 0 when no 12M claims, REC present iff FREQ 360 present (8,245,160 rows), FO >= recency | QC session | FREQ lag nesting and patients <= claims not testable: lag columns are not written |
| Q13 | NBA 3.0 ops has 1 cohort `I01`: lookback 2025-09-30 to 2026-09-30 (`hcp_model_inference_anchor_dates.csv`), 232,152 HCPs, of which 219,861 are in the 294K universe. Compared with 3.1 c28 (2025-09-01 to 2026-08-31, 1 month earlier) on those 219,861 HCPs. See the table below | `kerendia_nba_3_volume/.../ops_pipeline` (read only) | All differences explained by the 1-month shift or the basket. The 3.0 output `_delta_log` was modified on 23 Nov 2026 during this QC, so a 3.0 ops run was writing |
| Q14 | Outputs from job `291453576693992`, run `33940649731782`; row counts match the full 294K universe (not a test sample). Output folder has no `_tmp`; `_test_sample_1000/` sits beside the full outputs (separate sample run, not read by downstream). Stale: config path, readiness universe 314,920, readiness 34 censored events (actual 24), FREQ lags listed but not output | Volume listing, docs | |

**Q13 detail: NBA 3.0 `I01` vs NBA 3.1 c28, 219,861 common HCPs (missing = 0)**

| Feature | HCPs > 0 (3.0) | HCPs > 0 (3.1) | Mean 3.0 | Mean 3.1 | Spearman | % equal | Explanation |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Kerendia patients 90 d | 41,221 | 40,270 | 0.733 | 0.716 | 0.928 | 92.3 | 1-month shift |
| Kerendia patients 180 d | 46,677 | 45,667 | 0.906 | 0.889 | 0.953 | 93.3 | 1-month shift |
| Kerendia patients 360 d | 54,973 | 53,777 | 1.216 | 1.193 | 0.969 | 94.0 | 1-month shift |
| Entresto patients 360 d | 74,911 | 84,084 | 1.559 | 1.958 | 0.941 | 82.9 | 3.1 Entresto group differs from 3.0 product group; generic sacubitril/valsartan is a separate 3.1 group |
| HCTZ patients 360 d | 209,232 | 209,339 | 39.79 | 40.22 | 0.998 | 34.4 | 1-month shift |
| Lisinopril-HCTZ patients 360 d | 188,282 | 188,551 | 13.45 | 13.63 | 0.997 | 62.5 | 1-month shift |
| Diltiazem HCL patients 90 d | 154,605 | 22,879 | 4.085 | 0.158 | 0.333 | 30.4 | Basket: 3.0 group = all diltiazem HCL; 3.1 splits it into 5 groups (any of the 5: 161,545 HCPs) |
| `TOTAL_EVENTS_TIME_360_DAYS_RX` | 219,847 | 219,784 | 3,186.8 | 3,220.7 | 0.998 | 1.4 | 1-month shift + larger 3.1 basket |
| `TOTAL_EVENTS_TIME_180_DAYS_RX` | 219,020 | 219,038 | 1,579.2 | 1,598.5 | 0.998 | 2.0 | Same |
| Kerendia `TIME_MIN` (both non-null) | 55,153 | 53,777 | 73.7 | 66.4 | 0.763 | 4.5 | 3.0 is measured 1 month later: median 3.0 - 3.1 = +17 d |
| `SKEWNESS_TIME_360` (both non-null) | 219,451 | 219,448 | -0.024 | -0.015 | 0.945 | 0.1 | 1-month shift |

## 4. Business rules (readiness vs notebook)

| Rule | Readiness / strategy says | Notebook does (cell) | Match |
| --- | --- | --- | --- |
| Universe filter | `left_semi` join to the HCP universe right after loading each input | Input creation joins the full `HCP_Universe` (314,920); the feature notebook then limits to `HCP_Universe_without_call_hcps` (294,727) | Yes (0 HCPs outside 294K) |
| Basket | `apply_event_list`: keep basket events, rename to `EVENT_GROUP`, dedup per claim; fail if > 10% of the list has no claims | Applied at input creation; 258 / 258 groups have claims | Yes. Dedup: 0 duplicate keys for the 5 traced HCPs only |
| RX event key | Product name via NDC crosswalk from `pt_lvl_nbrx` | NDC crosswalk join at input creation | Yes |
| Claim status | Readiness text not re-checked | `CLAIM_TYPE = 'PD'` only at input creation | Agree the PD-only rule |
| Cohorts | `CohortGenerator("claims").load()`, offset 0, 28 cohorts | Same | Yes |
| Window | Month boundary: `>= lookback_start`, `< add_months(lookback_end, 1)` | Same (helpers) | Yes |
| First Occurrence | `min(EVENT_DATE)` per HCP x event before the cross-join; `EVENT_TIME = datediff(LOOKBACK_END, first date)`, keep `>= 0` | Same, measured from the last day of the end month | Yes |
| FO censoring | Drop the 34 left-censored events; cap the rest at 365 d + flag; keep recent launches; check telmisartan-HCTZ and amiloride | Share-based: 24 DROP (50.1-71.8%), 164 CAP (10.8-48.4%), 70 KEEP (<= 9.9%). Kerendia, Mounjaro, Inpefa KEEP; telmisartan-HCTZ and `AMILORIDE_HCL` CAP | Difference: 24 dropped, not 34 |
| Recency | Windows 30 / 60 / 90 / 180 / 270 / 360 d; unsuffixed totals not written | Same, plus `TOTAL_EVENTS_RX` / `UNIQUE_EVENTS_RX` over the lookback | Yes |
| Frequency lags | 1, 2, 3, 6, 12 months | Used internally only; no `FREQ_*` column is written (all have a `NUM_OF_PATIENTS` equivalent) | Yes by rule; docs should say so |
| Frequency change | `LOGRATIO_FREQ_*` for 3 and 6M only, replaces `CHANGE_IN_FREQ_*` | Same; 0 when no 12M claims | Yes |
| Unique patients | 90 / 180 / 360 d only | Months whose last day is within w days of the end day. The 90 d window spans 4 months in c10-c12 and c22-c24, 3 in the rest | Difference to agree |
| Redundant FREQ | Drop `FREQ_*_IN_LAST_*` where a `NUM_OF_PATIENTS_*` equivalent exists | All 258 dropped | Yes |
| Output grain | One row per HCP x cohort | Same; 0 duplicate keys | Yes |
| No-event value | - | FO / REC / `NUM_OF_PATIENTS`: null (FO rows with all features null are dropped); `LOGRATIO`: 0 | Record in docs |

## 5. Data sources (readiness vs notebook)

| Source | Readiness says | Notebook uses (cell) | Rows / date range found | Match |
| --- | --- | --- | --- | --- |
| `rx_all` | FO + Recency, 4.03B, 2021-01-02 to 2026-08-31 | `dev_pipeline/query_output/` (config in `_sa` says `ops_pipeline`) | 4,025,280,239; 2021-01-02 to 2026-08-31 | Yes |
| `rx_12m` | Frequency, 2.55B, 2023-05-01 to 2026-08-31 | Same folder | 2,547,955,416; 2023-05-01 to 2026-08-31 | Yes |
| Rx event list | 346 names / 258 groups | Same CSV | 346 / 258 | Yes |
| HCP universe | `HCP_Universe` folder, 314,920 | `HCP_Universe_without_call_hcps` | 294,727 | Agreed change (294K) |
| Cohorts | `cohorts/claims/cohorts.parquet` | Same | 28 cohorts | Yes |

## 6. Fill rate summary

| Sub-family | # features | All null | Constant | > 99.5% zero | Median % non-zero (c28) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| First Occurrence value | 234 | 0 | 0 | 26 | 13.45 | 38 with train-vs-holdout change; CAP max 365, KEEP max 2,067 d |
| First Occurrence flag | 164 | 0 | 0 | 6 | 19.04 | 46 with change |
| Recency `MIN_EVENT_TIME` | 258 | 0 | 0 | 44 | 6.83 | 20 with change; range 0-365 |
| Recency totals / unique / skewness | 7 / 7 / 6 | 0 | 0 | 0 | 99.29 / 99.29 / 97.76 | none |
| Frequency A (counts) / B (lags) | 0 | - | - | - | - | not written by design |
| Frequency C (log-ratio) | 516 | 0 | 0 | 89 | 6.12 | 46 with change; range -6.42 to 7.66 |
| Frequency D (unique patients) | 774 | 0 | 1 | 151 | 5.16 | 68 with change; constant = `LABETALOL_HCL` 90 d (always 1) |

% are over output rows, not universe x 28. "Change" = non-zero share differs by more than 5 points between train and holdout, or is 0 in one of them. Largest: `SACUBITRIL_OR_VALSARTAN` (about 15% train vs 60% holdout), `DAPAGLIFLOZIN` (30-40% vs 74-76%), `SITAGLIPTIN_PHOSPHATE` (0% train vs 35.6% holdout). These look like generic names starting in the data, not a pipeline bug.

## 7. NBA 3.0 vs NBA 3.1 feature map

| NBA 3.0 feature | In 752? (SHAP rank, % SHAP) | NBA 3.1 feature | Status (preserved / replaced / dropped / new) | Reason |
| --- | --- | --- | --- | --- |
| `KERENDIA_RX_TIME_MIN` | 3, 1.959% | `MIN_EVENT_TIME_KERENDIA_TIME_MIN` | preserved | renamed |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_LISINOPRIL_HCTZ_IN_LAST_360_DAYS_RX` | 22, 0.661% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_LISINOPRIL_OR_HYDROCHLOROTHI_IN_LAST_360_DAYS` | preserved | renamed |
| `SYNJARDY_XR_RX_FIRST_OCCURRENCE` | 34, 0.475% | `MAX_EVENT_TIME_SYNJARDY_XR_FIRST_OCCURRENCE` | replaced | FO capped at 365 + flag |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_HYDROCHLOROTHIAZIDE_IN_LAST_360_DAYS_RX` | 36, 0.471% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_HYDROCHLOROTHIAZIDE_IN_LAST_360_DAYS` | preserved | renamed |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_RYBELSUS_IN_LAST_30_DAYS_RX` | 47, 0.409% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_RYBELSUS_IN_LAST_90_DAYS` | replaced | 30/60 d window dropped |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS_RX` | 52, 0.391% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | preserved | renamed |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_ENTRESTO_IN_LAST_360_DAYS_RX` | 54, 0.371% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_ENTRESTO_IN_LAST_360_DAYS` | preserved | renamed |
| `TELMISARTAN_HCTZ_RX_FIRST_OCCURRENCE` | 56, 0.365% | `MAX_EVENT_TIME_TELMISARTAN_OR_HYDROCHLOROTH_FIRST_OCCURRENCE` | replaced | FO capped at 365 + flag |
| `FREQ_ENTRESTO_IN_LAST_12_MONTH_RX` | 85, 0.260% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_ENTRESTO_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_METOPROLOL_TART_IN_LAST_2_MONTH_RX` | 109, 0.205% | `LOGRATIO_FREQ_METOPROLOL_TARTRATE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `AMILORIDE_HCL_RX_FIRST_OCCURRENCE` | 139, 0.177% | `MAX_EVENT_TIME_AMILORIDE_HCL_FIRST_OCCURRENCE` | replaced | FO capped at 365 + flag |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS_RX` | 143, 0.174% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS` | preserved | renamed |
| `SKEWNESS_TIME_180_DAYS_DAYS_RX` | 151, 0.164% | `SKEWNESS_TIME_180_DAYS_RX` | preserved | renamed |
| `VICTOZA_3_PAK_RX_TIME_MIN` | 168, 0.152% | `MIN_EVENT_TIME_VICTOZA_TIME_MIN` | preserved | renamed |
| `FREQ_METOPROLOL_TART_IN_LAST_12_MONTH_RX` | 172, 0.149% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_METOPROLOL_TARTRATE_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_PROPRANOLOL_HCL_IN_LAST_2_MONTH_RX` | 177, 0.144% | `LOGRATIO_FREQ_PROPRANOLOL_HCL_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_FUROSEMIDE_IN_LAST_3_MONTH_RX` | 192, 0.130% | `LOGRATIO_FREQ_FUROSEMIDE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS_RX` | 215, 0.118% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS` | preserved | renamed |
| `SKEWNESS_TIME_360_DAYS_DAYS_RX` | 253, 0.103% | `SKEWNESS_TIME_360_DAYS_RX` | preserved | renamed |
| `FREQ_FARXIGA_IN_LAST_3_MONTH_RX` | 274, 0.097% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_FARXIGA_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_FUROSEMIDE_IN_LAST_12_MONTH_RX` | 326, 0.077% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_FUROSEMIDE_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_GLIPIZIDE_IN_LAST_2_MONTH_RX` | 342, 0.071% | `LOGRATIO_FREQ_GLIPIZIDE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `TOTAL_EVENTS_TIME_360_DAYS_RX` | 386, 0.060% | `TOTAL_EVENTS_TIME_360_DAYS_RX` | preserved | same name |
| `FREQ_SEVELAMER_CARB_IN_LAST_1_MONTH_RX` | 391, 0.058% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_SEVELAMER_CARBONATE_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_DILTIAZEM_HCL_IN_LAST_90_DAYS_RX` | 455, 0.046% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_DILTIAZEM_HCL_IN_LAST_90_DAYS` (+ 4 other diltiazem groups) | replaced | 3.0 group split into 5 groups in 3.1 (Q13) |
| `FREQ_LOSARTAN_POT_IN_LAST_12_MONTH_RX` | 459, 0.045% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_LOSARTAN_POTASSIUM_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_TELMISARTAN_IN_LAST_3_MONTH_RX` | 476, 0.043% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_TELMISARTAN_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_KERENDIA_IN_LAST_12_MONTH_RX` | 484, 0.043% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_AMLODIP_BES_OROLMESAR_IN_LAST_3_MONTH_RX` | 495, 0.041% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_AMLODIPINE_OR_OLMESARTAN_MED_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_60_DAYS_RX` | 497, 0.040% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | replaced | 30/60 d window dropped |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_NIFEDIPINE_ER_IN_LAST_6_MONTH_RX` | 510, 0.039% | `LOGRATIO_FREQ_NIFEDIPINE_ER_IN_LAST_6_MONTH` | replaced | log-ratio 3/6M |
| `FREQ_SYNJARDY_IN_LAST_12_MONTH_RX` | 535, 0.036% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_SYNJARDY_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_LABETALOL_HCL_IN_LAST_3_MONTH_RX` | 544, 0.035% | `LOGRATIO_FREQ_LABETALOL_HCL_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `FREQ_DILTIAZEM_HCL_IN_LAST_3_MONTH_RX` | 550, 0.034% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_DILTIAZEM_HCL_IN_LAST_90_DAYS` (+ 4 other diltiazem groups) | replaced | FREQ dropped; group split into 5 in 3.1 |
| `FREQ_CALCITRIOL_IN_LAST_12_MONTH_RX` | 559, 0.032% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_CALCITRIOL_IN_LAST_360_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_KERENDIA_IN_LAST_6_MONTH_RX` | 575, 0.030% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_GLIPIZIDE_IN_LAST_1_MONTH_RX` | 582, 0.029% | `LOGRATIO_FREQ_GLIPIZIDE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_CALCIUM_ACE_IN_LAST_2_MONTH_RX` | 587, 0.028% | `LOGRATIO_FREQ_CALCIUM_ACETATE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `FREQ_EDARBI_IN_LAST_3_MONTH_RX` | 590, 0.028% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_EDARBI_AZILSARTAN_FAMILY_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_NIFEDIPINE_ER_IN_LAST_2_MONTH_RX` | 617, 0.024% | `LOGRATIO_FREQ_NIFEDIPINE_ER_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_NADOLOL_IN_LAST_1_MONTH_RX` | 626, 0.023% | `LOGRATIO_FREQ_NADOLOL_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_IRBESARTAN_IN_LAST_1_MONTH_RX` | 643, 0.019% | `LOGRATIO_FREQ_IRBESARTAN_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `TOTAL_EVENTS_TIME_180_DAYS_RX` | 658, 0.016% | `TOTAL_EVENTS_TIME_180_DAYS_RX` | preserved | same name |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_BENAZEPRIL_HCL_IN_LAST_30_DAYS_RX` | 668, 0.015% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_BENAZEPRIL_HCL_IN_LAST_90_DAYS` | replaced | 30/60 d window dropped |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_DILT_XR_IN_LAST_2_MONTH_RX` | 673, 0.015% | `LOGRATIO_FREQ_DILT_XR_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_TELMISARTAN_IN_LAST_1_MONTH_RX` | 677, 0.015% | `LOGRATIO_FREQ_TELMISARTAN_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `EDARBYCLOR_RX_TIME_MIN` | 685, 0.013% | `MIN_EVENT_TIME_EDARBI_AZILSARTAN_FAMILY_TIME_MIN` | replaced | clubbed into EDARBI AZILSARTAN FAMILY |
| `FREQ_KERENDIA_IN_LAST_2_MONTH_RX` | 690, 0.013% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_EDARBI_IN_LAST_6_MONTH_RX` | 692, 0.012% | `LOGRATIO_FREQ_EDARBI_AZILSARTAN_FAMILY_IN_LAST_6_MONTH` | replaced | log-ratio 3/6M |
| `FREQ_DILTIAZEM_SR_IN_LAST_6_MONTH_RX` | 710, 0.008% | - | dropped | DILTIAZEM SR not in the 3.1 Rx list |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_CALCITRIOL_IN_LAST_1_MONTH_RX` | 720, 0.005% | `LOGRATIO_FREQ_CALCITRIOL_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_METOLAZONE_IN_LAST_2_MONTH_RX` | 722, 0.005% | `LOGRATIO_FREQ_METOLAZONE_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_KERENDIA_IN_LAST_2_MONTH_RX` | 723, 0.005% | `LOGRATIO_FREQ_KERENDIA_IN_LAST_3_MONTH` | replaced | log-ratio 3/6M |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_30_DAYS_RX` | 725, 0.005% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | replaced | 30/60 d window dropped |
| `FREQ_AMLODIP_BES_ORVALSAR_IN_LAST_2_MONTH_RX` | 732, 0.003% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_AMLODIPINE_BESYLATE_OR_VALSA_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_KERENDIA_IN_LAST_3_MONTH_RX` | 733, 0.003% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `FREQ_KERENDIA_IN_LAST_1_MONTH_RX` | 740, 0.002% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | replaced | FREQ dropped, NUM_OF_PATIENTS kept |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_EDARBYCLOR_IN_LAST_1_MONTH_RX` | 748, 0.000% | `LOGRATIO_FREQ_EDARBI_AZILSARTAN_FAMILY_IN_LAST_3_MONTH` | replaced | clubbed + log-ratio |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_EDARBYCLOR_IN_LAST_60_DAYS_RX` | 752, 0.000% | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_EDARBI_AZILSARTAN_FAMILY_IN_LAST_90_DAYS` | replaced | clubbed + 90 d |

Summary: 59 RX features in the 752 (7.99% of SHAP): 12 preserved (4.64%), 46 replaced (3.34%), 1 dropped with reason (0.01%), 0 skipped. New in 3.1: 164 `_FIRST_CLAIM_BEFORE_WINDOW` flags, 516 `LOGRATIO_FREQ_*`, and features for every one of the 258 event groups (1,966 RX features in total).

## 8. HCP trace (step-by-step recompute)

Cases (c28, plus one training cohort):

1. High volume (many basket RX claims in 12M).
2. Low volume, claim on the last day of the end month or the 1st of the next month (window edge).
3. In universe, no RX claims.
4. Capped FO event (first claim before window, flag = 1) plus a recent launch (Kerendia).
5. Clubbed event (2 or more raw names in one `EVENT_GROUP`).
6. Case 1 or 2 in a training cohort (e.g. c5).

For each case, print the value at every step:

| Step | What | Value |
| --- | --- | --- |
| 1 | `PROVIDER_ID` in universe | |
| 2 | Raw rows in input (`rx_all` / `rx_12m`), all dates | |
| 3 | After basket filter + `EVENT_GROUP` clubbing | |
| 4 | After dedup | |
| 5 | Inside the cohort window (rows dropped after end) | |
| 6 | Aggregate (min / max date, claims per lag, distinct patients) | |
| 7 | Derived value (`EVENT_TIME`, 365 cap + flag, log-ratio) | |
| 8 | Final value in output | |
| 9 | Match (step 7 = step 8) | |

**Results.**

The input files already have the basket applied, so steps 2 and 3 are the same rows. Dedup: 0 duplicate (`CLAIM_ID`, `PATIENT_ID`, `PROVIDER_ID`, `SVC_DT`, `EVENT_NAME`) rows for these HCPs. Every output column (1,960 per HCP x cohort, skewness excluded) was compared with an independent pandas recompute.

| Case | PROVIDER_ID | Cohort | `rx_all` rows (all dates) | `rx_12m` rows | Non-null values expected | Values checked | Mismatch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 high volume, Kerendia | 10004457 | c28 | 36,110 | 22,597 | 743 | 1,960 | 0 |
| 2 low volume | 10035175 | c28 | 78 | 34 | 28 | 1,960 | 0 |
| 3 no RX claims | 10035636 | c28 | 0 | 0 | 0 | 0 rows in FO / REC / FREQ | - |
| 4 capped FO, window edge | 10002123 | c28 | 594 | 594 | 182 | 1,960 | 0 |
| 5 clubbed `EDARBI` + `EDARBYCLOR` | 10000339 | c28 | 34,285 | 20,368 | 441 | 1,960 | 0 |
| 6 case 1 in training | 10004457 | c5 | 36,110 | 22,597 | 709 | 1,960 | 0 |

| Case / event | Steps (input -> window -> aggregate) | FO value / flag | `MIN_EVENT_TIME` | Patients 90 / 360 d | `LOGRATIO` 3M | Output match |
| --- | --- | --- | --- | --- | --- | --- |
| 1 KERENDIA (c28) | 15 rows all history, first 2024-04-03; 2 in window, last 2026-06-02; 1 patient | 880 (KEEP) | 90 | 1 / 1 | 0.3102 | Yes |
| 6 KERENDIA (c5) | 5 rows in 2023-10-01..2024-09-30, last 2024-09-25; 3 in last 3M | 180 | 5 | 1 / 1 | 0.7309 | Yes |
| 2 LISINOPRIL (c28) | 16 rows all history; 5 in window, last 2026-08-12; 2 patients | - (DROP) | 19 | 1 / 2 | -0.1252 | Yes |
| 4 JARDIANCE (c28) | first claim 2025-08-25 (7 days before the window); 64 in window, last 2026-08-31; 24 patients | 365 / 1 (CAP) | 0 | 10 / 24 | 0.0 | Yes |
| 5 EDARBI family (c28) | 510 rows all history (2 raw names); 30 in window; 6 patients | 365 / 1 (CAP) | 13 | 3 / 6 | -0.2364 | Yes |

Totals: case 1 `TOTAL_EVENTS_TIME_360_DAYS_RX` 7,060, `UNIQUE_EVENTS_TIME_360_DAYS_RX` 94, `TOTAL_EVENTS_TIME_30_DAYS_RX` 564; case 2: 5 / 1 / 1. All match.

## 8b. Changes since QC (23 Nov 2026, code only, not re-run)

| Item | Change | Check done |
| --- | --- | --- |
| F1 | `_sa` `00_event_list_config`: `QUERY_OUTPUT_31` -> `.../dev_pipeline/query_output` | grep: new value present |
| `%run` targets | All 6 `_sa` patient-feature notebooks (incl. EDA) now `%run` the `_sa` config, cohort and helper notebooks. The old targets under `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop` no longer exist (that folder now holds only `01_HCP_Universe`, `04_Promotional_Features`, `EDA Promotion`, `Feature Analysis`) | grep: 0 references to the old folder left |
| F10 | Universe cell in RX / DX / PX / LAB / Additional: `.filter(PROVIDER_ID != '0')` (universe file not changed) | grep: filter present in all 5 |
| L4 | `00_Patient_Feature_Helpers_31` `build_frequency`: skeleton = HCP x cohort only where the HCP's first claim month in the frequency input <= cohort end month | Toy test as expected. Rows it removes from the current outputs: RX 167,504, DX 203,167, PX 218,704, all with 0 non-zero values |
| Job | Job `291453576693992` (run as Sehar) still points to the notebooks in the old folder, which no longer exist | Not changed: repoint the 6 tasks to the `_sa` notebooks before the re-run |

L4 in RX (current output): FREQ 8,245,160 rows = 8,053,898 with an FO row + 150,686 future-only (15,246 HCPs; first claim in any history after the cohort's last day; 0 non-zero values) + 40,576 without an FO row but with earlier claims (7,087 HCPs; 30,864 have patient counts; legitimate). Another 11,323 rows have an FO row but no `rx_12m` claim up to the cohort end (all 0); the fix drops them too, so their frequency features become null (as for HCPs with no claims).

## 9. Findings and actions

| # | Finding | Severity (blocker / fix / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| F1 | `INPUT_PATHS_31` in the `_sa` `00_event_list_config` points to `.../ops_pipeline/query_output/`, which does not exist (data is in `dev_pipeline`) | fix | Point to `dev_pipeline` (or confirm Sehar's copy does) | FIXED in code 23 Nov 2026 (section 8b); re-run pending |
| F2 | Input files rewritten 2026-11-06, after the output run (2026-11-03). The trace still matched 100%, but only for 6 HCP x cohorts | fix | Re-run RX features on the current inputs, or confirm the rewrite did not change RX rows | OPEN: closed by the planned re-run of all 5 |
| F3 | Readiness says 34 censored FO events are dropped; the share rule drops 24 | doc | Update readiness | OPEN |
| F4 | Readiness says universe `HCP_Universe` 314,920; the run uses 294,727 | doc | Update readiness | OPEN |
| F5 | Readiness lists FREQ lags 1-12M; no `FREQ_*` column is written (all replaced by `NUM_OF_PATIENTS`); the no-event value (null vs 0) is not documented | doc | Update readiness / skill | OPEN |
| F6 | `NUM_OF_PATIENTS` 90 d covers 4 months in c10-c12 and c22-c24 and 3 months in the other 22 cohorts (rule: month last day within 90 days) | note | Agree, or change to a fixed 3 months | OPEN |
| F7 | Large train-vs-holdout change for `SACUBITRIL_OR_VALSARTAN`, `DAPAGLIFLOZIN`, `SITAGLIPTIN_PHOSPHATE` (generic names appearing) | note | Modelling to review (drift) | OPEN |
| F8 | 1 constant feature (`LABETALOL_HCL` 90 d patients) and 316 features < 0.5% non-zero | note | Feature selection to filter | OPEN |
| F9 | 3.1 Rx list splits diltiazem into 5 groups (`DILTIAZEM_HCL`, `_HCL_ER`, `_HYDROCHLORIDE`, `_HYDROCHLORIDE_E`, `DILT_XR`); the 3.0 `DILTIAZEM_HCL` feature (2 features in the 752) is close to their union (90 d: 154,605 vs 161,545 HCPs > 0). Similar split for Entresto vs sacubitril/valsartan | note | Decide: club the diltiazem names in the event list, or accept the split | OPEN |
| F10 | `PROVIDER_ID = '0'` (placeholder) is in the 294K universe and has 28 rows in every RX output (and in `claims_addon_patient_features`). In c28 it has 617,258 RX claims in 360 d and 237 unique events: the largest HCP (p99 = 11,233), i.e. unattributed prescriber claims. No rows in DX / PX / LAB outputs (found in DX QC, D2) | fix | Remove `'0'` from `HCP_Universe_without_call_hcps` (or filter it before modelling); owner of the universe to confirm | FIXED in code 23 Nov 2026: filtered in all 5 notebooks (section 8b); re-run pending |

## 10. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 13 / 14 (Q14 FAIL on docs) |
| QC by / date | Genie Code for Wenjie Chen, 23 Nov 2026 |
| Reviewed by / date | |
| Next | 02 DX |

## Appendix A. Fill rate per feature

The per-feature table (1,966 rows) was computed in the QC session and not saved. Section 6 has the summary and the flagged features.
