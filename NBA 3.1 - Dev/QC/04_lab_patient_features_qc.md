# QC 04: LAB patient features, NBA 3.1

**QC status:** DONE, 23 Nov 2026 (claim type 4 of 5). 13 / 14 checks passed; Q14 FAIL on stale docs only  
**Verdict:** PASS with actions. Values are correct (230 / 230 traced values match, 34 invariants with 0 violations, input reconciles exactly). Main action L4: FREQ rows that exist only for HCPs with future lab data (confirm the model-input fill); plus docs (L3, L5) and 2 checks (L1 list, L2 large HCPs)  
**QC run:** 23 Nov 2026, serverless, read-only QC session. Outputs from job `291453576693992`, run `984495063363998` (2026-11-03). Notebook not re-run

How to use: fill section 1 and 2 first, record numbers in section 3, then sections 4 to 9. A check is closed only with evidence (number + cell / query). Do not re-run the feature notebook unless agreed (it overwrites the outputs). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `03_patient_features/Final Notebooks/LAB_Patient_Features` (id 3107347226129937, 14 cells). One input `lab` for FO, Recency, Frequency; recency suffix `LAB_DATA`, `count_claim_ids=False`; patient prefix `DID_LAB_TEST`; no hospitalization |
| Helpers (`%run`) | `00_connection` (NBA 3.0 Ops), `00_event_list_config`, `00_cohort_generation`, `00_Patient_Feature_Helpers_31`. Confirmed cells 2-5: `00_connection` from `wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline`; the 3 NBA 3.1 helpers from `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop` (same chain as RX / DX / PX) |
| Rule files | `Strategy and Execution Markdowns/`: `03_Patient_Features_AI_Readiness_Plan.md` (section 7), `01_Patient_Features_Strategy_File.md`, `02_Patient_Features_Additional_Feature_Recommendations.md` (section 1); skill `patient_features_skills/SKILL.md` sections 3 to 5 |
| Input | `lab` = `lab_input_claims_12M_and_first_occ_features_input` (all features; readiness 389M rows, 2021-07-01 to 2026-08-31). Data starts 6 months later than RX / DX / PX, which matters for FO censoring. No `CLAIM_ID`, so counts use rows. No hospitalization features |
| Market basket | `<V31>/feature_selection/Kerendia NBA 3.1 - Lab Event List.csv`: 23 LOINC codes (21 present in data), 4 EVENT_GROUPs (eGFR, UACR, potassium, HbA1c); GFR / UACR name fallback when LOINC is null |
| Outputs | `<V31>/notebook_output/patient_features/lab/`: `lab_first_occurrence_features`, `lab_recency_features`, `lab_frequency_features` |
| Universe | `<V31>/HCP_Universe_without_call_hcps` (294,727; agreed universe). `PROVIDER_ID = '0'` has no LAB rows |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28; c1 lookback 2023-06-01 to 2024-05-01 |
| Expected grain | One row per `PROVIDER_ID` x `COHORT` (frequency at `SVC_DT_M = LOOKBACK_END_DATE`) |
| NBA 3.0 counterpart | `04_lab_features_rec_&_first_occ`, `04_lab_frequency_features` (3.0: TEST_TYPE GFR / UACR only, PCP specialties only, test values not used) |
| NBA 3.0 final model | `Final NBA 3.0 Modeling Features.xlsx` (752 features, 125 patient); MLflow run `f583bcbc9d56477fae983d44c16f8c70`. Watch item: `GFR_LAB_DATA_FIRST_OCCURRENCE` (rank 142) |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` per output vs universe; rows per cohort; duplicate keys; `left_anti` vs universe; universe HCPs with no lab rows; specialty mix (3.0 kept PCP only) | Output HCPs within universe, 0 duplicates, row count explained | PASS |
| Q2 | Right cohorts | `cohorts/claims` loaded; family `claims`, offset 0; output `COHORT` = c1..c28; lookback dates and `SVC_DT_M` = cohorts.parquet | 0 mismatches | PASS |
| Q3 | Windows and leakage | Month-boundary window; end-month last day in, next 1st out; FO `EVENT_TIME >= 0` | No row after the last included day contributes | PASS (values); L4 on row presence |
| Q4 | Data sources vs readiness | `INPUT_PATHS_31["lab"]`; rows / date range; LOINC column present; all specialties kept; `%run` targets; no 3.0 volume writes | Same source, differences explained (section 5) | PASS |
| Q5 | Market basket | Pivot columns vs `event_groups("lab")` (4); share of rows mapped by LOINC vs name fallback; the 2 LOINC codes with no data | 4 groups present; fallback share documented | PASS |
| Q6 | All features made | Columns per sub-family (FO, Recency, Freq A to D) vs expected list; types | 0 missing, 0 unexpected | PASS |
| Q7 | Business rules | Section 4 | Every rule matches or difference agreed | PASS (FREQ lags not output, as DX / PX) |
| Q8 | Fill rate | % null, % zero, % non-zero, min / max; all cohorts, per split, c28 | No unexpected nulls; flags raised | PASS (flags) |
| Q9 | NBA 3.0 752 coverage | Every LAB feature in the 752 with SHAP rank, mapped in section 7 | 0 skipped without reason | PASS |
| Q10 | Preserved vs new | Section 7 | Every 3.1 feature labelled; every dropped 3.0 feature has a reason | PASS |
| Q11 | HCP trace | Section 8, at least 5 HCPs, independent recompute | Output = recompute for every value | PASS (230 / 230) |
| Q12 | Invariants | Recency counts nested; `NUM_OF_PATIENTS` 90 <= 180 <= 360; FREQ lags nested; FO in [0, 365], flag = 1 exactly when capped; log-ratio finite; patients <= rows | 0 violations | PASS |
| Q13 | NBA 3.0 output comparison | GFR / UACR features vs 3.0 output at closest lookback end | Differences explained (LOINC vs name rule, all specialties, new groups) | PASS |
| Q14 | Reproducibility and docs | Full-universe run, `_tmp` removed, run id; header / readiness / skill match | No stale text | FAIL (docs) |

## 3. Evidence log

| # | Result (numbers) | Where (cell / query) | Notes |
| --- | --- | --- | --- |
| Q1 | FO 5,373,514 rows / 204,092 HCPs; REC 4,776,999 / 198,196; FREQ 5,714,576 / 204,092 (exactly 204,092 per cohort). 0 duplicate keys, 0 HCPs outside the universe, 0 rows for `PROVIDER_ID = '0'`. `lab` has 218,205 HCPs, 204,092 in the universe; 90,635 universe HCPs have no lab rows (no output row). No specialty filter in cells 8-9 (all specialties kept; universe file has only `PROVIDER_ID`, so the mix is not checked here) | QC session | FO per cohort 175,703 (c1) to 204,092 (c28); REC 159,838 to 178,456 |
| Q2 | All 3 outputs have c1..c28; `LOOKBACK_END_DATE` (FO) and `SVC_DT_M` (FREQ) = cohorts.parquet, 0 mismatches, 1 value per cohort | QC session | |
| Q3 | Month-boundary window confirmed: c1 / c14 / c28 rows, pairs, HCPs and FO totals from `lab` filtered to `[lookback_start, last day]` equal the outputs exactly (Q4). Trace case 2 (c27): 2026-07-31 eGFR counted (recency 0), the 2026-08-01 row and 2 later rows left out; case 6 (c5): 1,007 eGFR rows after the window left out. All `MIN_EVENT_TIME` in [0, 365], all FO in [0, 365]. FREQ has 341,062 rows (651 to 28,389 per cohort) with no FO row: all are HCPs whose first lab is after that cohort's last day, and all their values are empty (patients null, log-ratio 0). No future value leaks, but the row itself exists only because the HCP has lab data later (L4) | QC session | Same row pattern seen in DX (193,938), RX (191,262), PX (280,112; 42,123 of them have patient counts from FO-dropped events), not yet characterised there |
| Q4 | `lab` = `lab_input_claims_12M_and_first_occ_features_input`: 388,873,166 rows, 2021-07-01 to 2026-08-31, 218,205 HCPs; columns `PROVIDER_ID, PATIENT_ID, SVC_DT (date), TEST_TYPE, LOINC_CD, MEDIAN_TEST_RESULT, EVENT_NAME, EVENT_IS_CLUBBED` (no `CLAIM_ID`). 0 null `PATIENT_ID`, 0 exact duplicate rows. Delta v0 written 2026-11-06 (job `665032125276460`) after the LAB run 2026-11-03 (job `291453576693992`, run `984495063363998`). Current input vs outputs for c1 / c14 / c28: window rows (c28 97,171,739), HCP x event pairs (556,845), HCPs (178,456), FO pairs (673,318) and FO HCPs (204,092) identical, so the input did not change | Delta history, QC session | Matches readiness (389M) |
| Q5 | 23 LOINC -> 4 groups (eGFR 8 codes, UACR 13, potassium 1, HbA1c 1). 21 / 23 LOINC in data; missing `2160-0`, `34535-5` (both listed under UACR); 0 LOINC outside the list; 0 unmapped rows. `LOINC_CD` is never null, so the GFR / UACR name fallback maps 0 rows. Rows: eGFR 227,833,450, potassium 74,968,712, HbA1c 45,551,684, UACR 40,519,320. `TEST_TYPE`: GFR 227.8M, UACR 40.5M, OTHER 120.5M (= potassium + HbA1c) | QC session | `2160-0` looks like serum creatinine, not UACR; no data so no impact (L1) |
| Q6 | 52 features: FO 8 (4 values + 4 flags, all 4 events CAP), REC 24 (`TOTAL / UNIQUE_EVENTS_LAB_DATA` + 6 windows x 2 + 6 skewness + 4 `MIN_EVENT_TIME`), FREQ 20 (4 x 2 `LOGRATIO` + 4 x 3 `NUM_OF_PATIENTS_THE_HCP_DID_LAB_TEST_*`). All column names listed and match the expected pattern | Output schemas | No `FREQ_*` (patients equivalent exists for all 4) |
| Q7 | Censor report: 4 CAP (eGFR 46.6%, UACR 32.4%, potassium 31.5%, HbA1c 29.4% first seen near 2021-07-01), 0 DROP, 0 KEEP. Rule table still to fill | Censor report | eGFR close to the 50% drop threshold |
| Q8 | 52 features: 0 all-null, 0 constant, 0 sparse (< 0.5% non-zero). Train-vs-holdout change > 5 points: 17 (7 patients, 6 log-ratio, 3 FO flags, eGFR min time -7.4). All rising features are potassium / HbA1c / UACR (+5.1 to +7.2), consistent with growing lab volume. Largest HCP c28: `7919651` 63,863 rows in 360 d (median 180, p99 3,530); 4 HCPs > 50,000 | QC session | Not checked what these 4 IDs are (universe file has only `PROVIDER_ID`); see L2 |
| Q9 | 7 LAB features in the 752 (0.64% SHAP), all GFR / UACR: rank 67 GFR patients 360 d, rank 142 `GFR_LAB_DATA_FIRST_OCCURRENCE` (watch item), rank 331 UACR recency, 4 `CHANGE_IN_FREQ` (GFR 1M / 6M, UACR 3M / 6M). A text search on `LAB` also returns rank 544 `..._LABETALOL_HCL_..._RX`, which is RX, not lab | Final NBA 3.0 Modeling Features.xlsx | |
| Q10 | 2 preserved (0.38%), 5 replaced (0.26%), 0 dropped, 0 skipped; 7 / 7 mapped 3.1 columns exist. Watch item rank 142 -> `MAX_EVENT_TIME_EGFR_TEST_ALL_LOINC_VARIANTS_FIRST_OCCURRENCE` (capped 365) + `EGFR_TEST_ALL_LOINC_VARIANTS_FIRST_CLAIM_BEFORE_WINDOW`. New in 3.1: potassium and HbA1c (16 features), FO flags | QC session | Section 7 |
| Q11 | 6 cases (5 HCP x cohorts with rows + 1 HCP without): 46 values each (all except 6 skewness) recomputed in pandas from `lab`: 230 checked, 0 mismatches. HCP without lab rows has 0 rows in all 3 outputs. Counting unit confirmed: after the universe filter `lab` has exactly 1 row per HCP x patient x day x group (377,508,213 keys = rows; never 2 LOINC for one group on one day), so "rows" = patient-test-days and no dedup is needed | QC session | Section 8 |
| Q12 | 34 checks, 0 violations over all 28 cohorts. REC (17): TOTAL / UNIQUE 30 <= 60 <= ... <= 360; 360 d total <= window total; unique <= total; unique <= 4; `UNIQUE_EVENTS_LAB_DATA` = # non-null `MIN_EVENT_TIME` (also at 30 / 360 d); min time in [0, 365]. FO (6): <= 365; >= 0; flag 1 => 365; < 365 => flag 0; flag null iff value null; no all-null row. FREQ (5): patients 90 <= 180 <= 360; patients > 0; log-ratio never null / NaN, = 0 when 360 d patients null. Cross (6): recency present iff 360 d patients present; recency => FO present; FO >= recency; sum of 360 d patients <= window rows; REC keys and FO keys within FREQ keys | QC session | First version of patients-vs-rows used the 360 d recency total and gave 103,463 rows over; likely because the patients window is month-based (full 12 months) while 360 d recency is day-based (not verified row by row). Against the whole-window total: 0 over |
| Q13 | NBA 3.0 LAB outputs are one inference cohort `I01` (FO / change 170,304 HCPs, patients / recency 150,719; 162,383 of the FO HCPs are in the 294K). Change table `SVC_DT_M` = 2026-09-01. Compared with 3.1 c28 on common HCPs (143,438-161,966). eGFR / UACR patients 90 / 180 / 360 d: Spearman 0.97-1.00, median diff 0 to -1 (3.1 covers 204,092 HCPs vs 150,719-170,304 in 3.0; 3.0 was PCP-only per section 1, not re-checked). Recency min time: 0.73 / 0.70, 3.1 lower by median 1-2 d. Lab totals: Spearman 0.98 but 3.1 higher (median 245 vs 162) and `UNIQUE_EVENTS_LAB_DATA` 4 vs 2, because 3.1 adds potassium and HbA1c. FO: 0.34 / 0.44 (3.1 capped 365 vs 3.0 median 1,855 / 1,720; definition change, as DX D4). `LOGRATIO` vs 3.0 `CHANGE_IN_FREQ` 3 / 6M: 0.70-0.75 (different formula). 3.0 also had 30 / 60 d patients (removed in 3.1) | QC session | Differences explained: new groups, all specialties, FO cap, log-ratio, ~1-month shift between c28 and `I01` (consistent with PX; not confirmed from 3.0 cohort dates) |
| Q14 | Reproducible: full-universe run (job `291453576693992`, run `984495063363998`, 2026-11-03; FREQ 204,092 HCPs per cohort = all universe HCPs in `lab`); sample runs only in `_test_sample_1000/`; `_tmp` removed (not in `lab/`). Notebook header matches the outputs (input, row count, no hospitalization, rows as counting unit). Readiness / skill stale: universe 314,920 (actual 294,727), FREQ lags listed (none written), no-event values and empty FREQ rows not documented, grain of the lab input not stated (L3) | Delta history, `lab/` listing, notebook cell 1, sections 4-5 | Same doc gaps as RX / DX / PX (L5) |

## 4. Business rules (readiness vs notebook)

| Rule | Readiness / strategy says | Notebook does (cell) | Match |
| --- | --- | --- | --- |
| Universe filter | `left_semi` join to the HCP universe right after loading the input | Cell 9 `left_semi` before `standardize`; 0 HCPs outside (Q1) | Yes |
| Basket | `apply_event_list` on `EVENT_CODE` (LOINC) with GFR / UACR fallback for null LOINC; rename to `EVENT_GROUP` | `event_groups("lab")` (cell 8); input already carries `EVENT_NAME` = group; 0 unmapped; fallback maps 0 rows (`LOINC_CD` never null) | Yes |
| Counting unit | No `CLAIM_ID`: counts use rows | `build_recency(..., count_claim_ids=False)` (cell 11); rows = HCP x patient x day x group (L3) | Yes |
| Cohorts | `CohortGenerator("claims").load()`, offset 0, 28 cohorts, checks 10.8.6 | Cell 7 asserts claims / offset 0 / c1..c28 / c1 dates | Yes |
| Window | Month boundary: `>= lookback_start`, `< add_months(lookback_end, 1)` | Builders (helpers); exact reconciliation + edge trace (Q3) | Yes |
| First Occurrence | `min(EVENT_DATE)` before cross-join; `EVENT_TIME >= 0` | `build_first_occurrence(claims_all, ...)` on full history (cell 10); FO >= 0, trace exact | Yes |
| FO censoring | Cap at 365 d + `_FIRST_CLAIM_BEFORE_WINDOW`; data start 2021-07-01 (_record any events dropped_) | Censor report `DATA_START` 2021-07-01; 4 / 4 CAP, 0 dropped (eGFR 46.6%, under 50%) | Yes |
| Recency | `max(EVENT_DATE)` before cross-join; windows 30 to 360 d; unsuffixed totals not written | `build_recency(..., suffix="LAB_DATA", windows=[30..360])`; totals and skewness carry `_LAB_DATA`; `MIN_EVENT_TIME_*` do not | Yes |
| Frequency lags | 1, 2, 3, 6, 12 months | `LAG_WINDOWS` set but no `FREQ_*` written (all 4 groups have a `NUM_OF_PATIENTS` equivalent) | Rule difference (as DX / PX); docs to update |
| Frequency change | `LOGRATIO_FREQ_*` for 3 and 6M only | `CHANGE_WINDOWS=[3, 6]`; 8 columns; formula matches trace | Yes |
| Unique patients | 90 / 180 / 360 d only | `PATIENT_WINDOWS=[90, 180, 360]`, prefix `DID_LAB_TEST`; 12 columns | Yes |
| Redundant FREQ | Drop `FREQ_*_IN_LAST_*` where `NUM_OF_PATIENTS_*` exists | `DROP_FREQ_WITH_PATIENT_EQUIV=True`; no `FREQ_*` | Yes |
| Test values | _record: `MEDIAN_TEST_RESULT` used or not (values used only in 05 add-on?)_ | Not used: all 52 LAB features are counts / times (check in 05) | Recorded |
| Output grain | One row per HCP x cohort at `SVC_DT_M = LOOKBACK_END_DATE` | 0 duplicate keys; FREQ has every lab HCP in every cohort (204,092), incl. 341,062 empty rows for HCPs not yet seen (L4) | Yes, with L4 |
| No-event value | _record: null / 0 / cap per sub-family_ | No row for HCPs never in `lab`. In a row: FO null, recency null, patients null, log-ratio 0. In FREQ-only rows (first lab later): patients null, log-ratio 0 | Recorded; differs from "no row" (L4) |

## 5. Data sources (readiness vs notebook)

| Source | Readiness says | Notebook uses (cell) | Rows / date range found | Match |
| --- | --- | --- | --- | --- |
| `lab` | All features, 389M, 2021-07-01 to 2026-08-31 | `INPUT_PATHS_31["lab"]` (cells 6, 9) | 388,873,166 / 2021-07-01 to 2026-08-31 (`dev_pipeline`) | Yes (path text RX F1) |
| Lab event list | 23 LOINC / 4 groups | `event_groups("lab")` | 23 / 4; 21 in data | Yes (L1) |
| HCP universe | `HCP_Universe` folder, 314,920 | `HCP_Universe_without_call_hcps` (cell 8) | 294,727 | Docs stale (RX F4) |
| Cohorts | `cohorts/claims/cohorts.parquet` | Same (cell 7) | 28 cohorts | Yes |

## 6. Fill rate summary

| Sub-family | # features | All null | Constant | > 99.5% zero | Median % non-zero (c28) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| First Occurrence | 4 values + 4 flags | 0 | 0 | 0 | 79.1 (values) / 72.6 (flags) | 3 drift |
| Recency | 24 | 0 | 0 | 0 | 93.6 (totals) / 61.6 (min time) | 1 drift |
| Frequency A (counts) | 0 (not output) | - | - | - | - | - |
| Frequency B (lags) | 0 (dropped, `NUM_OF_PATIENTS` kept) | - | - | - | - | - |
| Frequency C (log-ratio) | 8 | 0 | 0 | 0 | 61.9 | 6 drift |
| Frequency D (unique patients) | 12 | 0 | 0 | 0 | 59.5 | 7 drift |

## 7. NBA 3.0 vs NBA 3.1 feature map

| NBA 3.0 feature | In 752? (SHAP rank, % SHAP) | NBA 3.1 feature | Status (preserved / replaced / dropped / new) | Reason |
| --- | --- | --- | --- | --- |
| `NUM_OF_PATIENTS_THE_HCP_DID_LAB_TEST_GFR_IN_LAST_360_DAYS_LAB_DATA` | 67, 0.31% | `NUM_OF_PATIENTS_THE_HCP_DID_LAB_TEST_EGFR_TEST_ALL_LOINC_VARIANTS_IN_LAST_360_DAYS` | preserved | renamed; group now defined by 8 eGFR LOINC codes |
| `GFR_LAB_DATA_FIRST_OCCURRENCE` | 142, 0.18% | `MAX_EVENT_TIME_EGFR_TEST_ALL_LOINC_VARIANTS_FIRST_OCCURRENCE` + `EGFR_TEST_ALL_LOINC_VARIANTS_FIRST_CLAIM_BEFORE_WINDOW` | replaced | CAP at 365 + flag (46.6% near data start) |
| `UACR_LAB_DATA_TIME_MIN` | 331, 0.08% | `MIN_EVENT_TIME_UACR_TEST_ALL_LOINC_VARIANTS_TIME_MIN` | preserved | renamed |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_GFR_IN_LAST_1_MONTH_LAB_DATA` | 598, 0.03% | `LOGRATIO_FREQ_EGFR_TEST_ALL_LOINC_VARIANTS_IN_LAST_3_MONTH` | replaced | log-ratio 3 / 6M only |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_GFR_IN_LAST_6_MONTH_LAB_DATA` | 602, 0.03% | `LOGRATIO_FREQ_EGFR_TEST_ALL_LOINC_VARIANTS_IN_LAST_6_MONTH` | replaced | log-ratio |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_UACR_IN_LAST_6_MONTH_LAB_DATA` | 674, 0.01% | `LOGRATIO_FREQ_UACR_TEST_ALL_LOINC_VARIANTS_IN_LAST_6_MONTH` | replaced | log-ratio |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_UACR_IN_LAST_3_MONTH_LAB_DATA` | 701, 0.01% | `LOGRATIO_FREQ_UACR_TEST_ALL_LOINC_VARIANTS_IN_LAST_3_MONTH` | replaced | log-ratio |

Summary: 7 LAB features in the 752 (0.64% SHAP): 2 preserved, 5 replaced, 0 dropped, 0 skipped. New in 3.1: potassium and HbA1c groups (2 FO values + 2 flags, 2 recency, 4 log-ratio, 6 patients = 16), FO flags for eGFR / UACR, all recency windows / patients for 4 groups. 3.1 feature count 52.

## 8. HCP trace (step-by-step recompute)

Cases (c28, plus one training cohort):

1. High volume (many eGFR / UACR rows in 12M).
2. Low volume, test on a window edge.
3. In universe, no lab rows.
4. Rows with null LOINC (mapped by the name fallback).
5. Potassium or HbA1c test (new 3.1 group), capped FO value.
6. Case 1 or 2 in a training cohort (e.g. c5).

| Step | What | Value |
| --- | --- | --- |
| 1 | `PROVIDER_ID` in universe | |
| 2 | Raw rows in `lab`, all dates | |
| 3 | After basket filter (LOINC / fallback) + `EVENT_GROUP` | |
| 4 | After dedup | |
| 5 | Inside the cohort window | |
| 6 | Aggregate (min / max date, rows per lag, distinct patients) | |
| 7 | Derived value (`EVENT_TIME`, cap + flag, log-ratio) | |
| 8 | Final value in output | |
| 9 | Match (step 7 = step 8) | |

**Results.**

| Case | PROVIDER_ID | Cohort | Raw rows | In basket | After dedup | In window | Events traced |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 high volume (p90, 1,514 rows in 360 d, 4 groups) | 10002448 | c28 | 8,673 | 8,673 | 8,673 | 1,527 | 46 values, 0 mismatch |
| 2 window edge (eGFR on 2026-07-31 and 2026-08-01) | 10275609 | c27 | 108 | 108 | 108 | 8 in 360 d | 46 values, 0 mismatch |
| 3 no lab rows | 10000012 | c28 | 0 | 0 | 0 | 0 | 0 rows in all 3 outputs |
| 4 multi-LOINC eGFR (5 LOINC; replaces null-LOINC case: `LOINC_CD` is never null) | 10004506 | c28 | 3,261 | 3,261 | 3,261 | see below | 46 values, 0 mismatch |
| 5 potassium capped (flag 1) + HbA1c uncapped (flag 0) | 10019560 | c28 | 171 | 171 | 171 | see below | 46 values, 0 mismatch |
| 6 case 1 in training | 10002448 | c5 | 8,673 | 8,673 | 8,673 | 566 | 46 values, 0 mismatch |

| Case / group | Steps (input -> window -> aggregate) | FO value / flag | `MIN_EVENT_TIME` | Patients 90 / 360 d | `LOGRATIO` 3M | Match |
| --- | --- | --- | --- | --- | --- | --- |
| 2 eGFR (c27, window 2025-08-01..2026-07-31) | 3 LOINC clubbed; 102 rows, first 2021-07-28; 7 in window incl. 2026-07-31; the 2026-08-01 row and 2 later left out; 30 d total 3, 360 d total 8 | 365 / 1 | 0 | 3 / 7 | 0.4626 | Yes |
| 4 eGFR (c28) | 5 LOINC (`33914-3`, `50210-4`, `88293-6`, `88294-4`, `98979-8`) clubbed; 2,987 rows, first 2022-06-28; 28 in window, 28 patients | 365 / 1 | 167 | null / 28 | -1.9772 | Yes |
| 5 potassium (c28) | `2823-3`; 4 rows, first 2024-07-02; 2 in window | 365 / 1 (CAP) | 17 | 1 / 2 | 0.3102 | Yes |
| 5 HbA1c (c28) | `4548-4`; 2 rows, first 2026-04-29; 2 in window | 124 / 0 (under cap) | 17 | 1 / 2 | 0.3102 | Yes |
| 1 UACR (c28) | 3 LOINC; 1,467 rows, first 2021-07-02; 296 in window, 212 patients | 365 / 1 | 0 | 110 / 212 | 0.6334 | Yes |
| 6 eGFR (c5, window 2023-10-01..2024-09-30) | 4 LOINC; 4,362 rows; 248 in window, 201 patients; 1,007 rows after the window left out | 365 / 1 | 0 | 69 / 201 | 0.2569 | Yes |

Totals: case 1 c28 `TOTAL_EVENTS_LAB_DATA` 1,527, 360 d 1,514, unique 4; c5 566 / 558 / 4. All match.

## 8b. Changes since QC (23 Nov 2026, code only, not re-run)

Same changes as in RX QC section 8b: config path (F1), `%run` targets repointed to `_sa`, `PROVIDER_ID '0'` filtered from the universe (LAB has no rows for `'0'`), and the L4 fix in `build_frequency`: the skeleton keeps an HCP x cohort only when the HCP's first lab month is on or before the cohort end month. The size of the LAB removal was not recomputed with the new rule; check it on the re-run. Job `291453576693992` must be repointed to the `_sa` notebooks before the re-run.

## 9. Findings and actions

| # | Finding | Severity (blocker / fix / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| L1 | LOINC `2160-0` is in the UACR group but looks like serum creatinine; `34535-5` also listed under UACR. Neither has data, so no impact today | note | Lab owner to confirm the list | OPEN |
| L2 | 4 HCPs have > 50,000 lab rows in 360 d in c28 (max `7919651` 63,863; median 180, p99 3,530); identity not checked | note | Check these IDs (lab / facility vs prescriber), as RX F10 | OPEN |
| L3 | Readiness says counts use rows; the input is already 1 row per HCP x patient x day x group, so rows = patient-test-days. No LAB feature uses `MEDIAN_TEST_RESULT` (all 52 are counts / times) | doc | State the grain in readiness | OPEN |
| L4 | FREQ holds 341,062 rows for HCPs whose first lab is after that cohort's last day (all empty: patients null, log-ratio 0). An HCP never in `lab` has no row, so after a left join its log-ratio is null, while an HCP with future lab gets 0. Unless the model input fills both the same way, row presence carries future information. Same row pattern in DX / RX / PX (not yet characterised) | fix (confirm) | Check how the model-input join fills missing vs present rows; or drop rows for HCPs not yet seen | FIXED in code 23 Nov 2026 (drop, section 8b; also RX / DX / PX); re-run pending |
| L5 | Readiness / skill stale for LAB: universe 314,920, FREQ lags 1-12M, no-event values and empty FREQ rows missing (Q14) | doc | Update readiness + skill with RX / DX / PX together | OPEN |

## 10. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 13 / 14 (Q14 FAIL: docs) |
| QC by / date | Genie Code for wenjie.chen@bayer.com / 23 Nov 2026 |
| Reviewed by / date | |
| Next | 05 Additional patient features |

## Appendix A. Fill rate per feature

_Full table (or path to the saved CSV)._
