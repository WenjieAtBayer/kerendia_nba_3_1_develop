# QC 03: PX patient features, NBA 3.1

**QC status:** DONE, 23 Nov 2026 (claim type 3 of 5). 13 / 14 checks passed; Q14 FAIL on stale docs only  
**Verdict:** PASS with actions. Outputs are correct (4,095 / 4,095 traced values match, 44 invariants with 0 violations, inputs reconcile exactly); actions are docs (P2, Q14), input type (P3) and two reviews (P1 drift, P4 3.0 vs 3.1 counts)  
**QC run:** 23 Nov 2026, serverless, read-only QC session. Outputs from job `291453576693992`, run `162308356708030` (2026-11-03). Notebook not re-run

How to use: fill section 1 and 2 first, record numbers in section 3, then sections 4 to 9. A check is closed only with evidence (number + cell / query). Do not re-run the feature notebook unless agreed (it overwrites the outputs). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `03_patient_features/Final Notebooks/PX_Patient_Features` (id 3107347226129938, 15 cells). `px_all` feeds FO, Recency, Frequency and the hosp denominator; `px_hosp` feeds hosp; collapsed event `ALL_PROCEDURES`, patient label `DID_PROCEDURE` |
| Helpers (`%run`) | `00_connection` (NBA 3.0 Ops), `00_event_list_config`, `00_cohort_generation`, `00_Patient_Feature_Helpers_31`, run from `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop` (user: same as the `_sa` copies) |
| Rule files | `Strategy and Execution Markdowns/`: `03_Patient_Features_AI_Readiness_Plan.md` (section 7), `01_Patient_Features_Strategy_File.md`, `02_Patient_Features_Additional_Feature_Recommendations.md` (section 1); skill `patient_features_skills/SKILL.md` sections 3 to 6 |
| Inputs | `px_all` (First Occurrence + Recency + Frequency; readiness 673M rows, 2021-01-02 to 2026-08-31). `px_hosp` (Hospitalization, pre-filtered; 315M, 2021-01-02 to 2026-08-31). `px_full_history` was removed (identical to `px_all`). There is no 12M PX file, so the frequency window must be applied in the notebook |
| Market basket | `<V31>/feature_selection/Kerendia NBA 3.1 - Px Event List.csv`: 137 CPT / HCPCS codes, 106 EVENT_GROUPs (echo codes clubbed into `echo_tests`); key = `EVENT_CODE` |
| Outputs | `<V31>/notebook_output/patient_features/px/`: `px_first_occurrence_features`, `px_recency_features`, `px_frequency_features`, `px_hospitalization_features` |
| Universe | `<V31>/HCP_Universe_without_call_hcps` (294,727; agreed universe). `PROVIDER_ID = '0'` has no PX rows (see RX F10) |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28; c1 lookback 2023-06-01 to 2024-05-01 |
| Expected grain | One row per `PROVIDER_ID` x `COHORT` (frequency / hosp at `SVC_DT_M = LOOKBACK_END_DATE`) |
| NBA 3.0 counterpart | `03_px_features_rec_&_first_occ`, `03_px_frequency_features`, `03_px_hospitalization_features` |
| NBA 3.0 final model | `Final NBA 3.0 Modeling Features.xlsx` (752 features, 125 patient); MLflow run `f583bcbc9d56477fae983d44c16f8c70`. Watch items: `ECHO_TESTS_PX_FIRST_OCCURRENCE` (rank 92), `FREQ_ALBUMIN__URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_12_MONTH_PX` (rank 20, must keep a `NUM_OF_PATIENTS` equivalent) |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` per output vs universe; rows per cohort; duplicate keys; `left_anti` vs universe; universe HCPs with no PX claims | Output HCPs within universe, 0 duplicates, row count explained | PASS |
| Q2 | Right cohorts | `cohorts/claims` loaded; family `claims`, offset 0; output `COHORT` = c1..c28; lookback dates and `SVC_DT_M` = cohorts.parquet | 0 mismatches | PASS |
| Q3 | Windows and leakage | Month-boundary window applied to full-history `px_all` for Recency / Frequency; `px_hosp` upper bound; FO `EVENT_TIME >= 0` | No claim after the last included day contributes | PASS |
| Q4 | Data sources vs readiness | `INPUT_PATHS_31` keys; rows / date ranges; `px_full_history` not used; `%run` targets; no 3.0 volume writes | Same sources, differences explained (section 5) | PASS |
| Q5 | Market basket | Pivot columns vs `event_groups("px")`; groups with 0 claims; echo clubbing; no raw codes | Columns from the fixed list; empty groups listed | PASS |
| Q6 | All features made | Columns per sub-family (FO, Recency, Freq A to D, Hosp) vs expected list; types | 0 missing, 0 unexpected | PASS |
| Q7 | Business rules | Section 4 | Every rule matches or difference agreed | PASS (FREQ lags not output, as DX) |
| Q8 | Fill rate | % null, % zero, % non-zero, min / max; all cohorts, per split, c28 | No unexpected nulls; flags raised | PASS (flags) |
| Q9 | NBA 3.0 752 coverage | Every PX and PX-hosp feature in the 752 with SHAP rank, mapped in section 7 (incl. the 2 watch items) | 0 skipped without reason | PASS |
| Q10 | Preserved vs new | Section 7 | Every 3.1 feature labelled; every dropped 3.0 feature has a reason | PASS |
| Q11 | HCP trace | Section 8, at least 5 HCPs, independent recompute | Output = recompute for every value | PASS (4,095 / 4,095) |
| Q12 | Invariants | Recency counts nested; `NUM_OF_PATIENTS` 90 <= 180 <= 360; FREQ lags nested; FO in [0, 365], flag = 1 exactly when capped; log-ratio finite; hosp patients <= all-procedure patients; hosp windows nested | 0 violations | PASS |
| Q13 | NBA 3.0 output comparison | Preserved features vs 3.0 output at closest lookback end | Differences explained | PASS (P4 to confirm) |
| Q14 | Reproducibility and docs | Full-universe run, `_tmp` removed, run id; header / readiness / skill match | No stale text | FAIL (docs) |

## 3. Evidence log

| # | Result (numbers) | Where (cell / query) | Notes |
| --- | --- | --- | --- |
| Q1 | FO 7,846,216 rows / 288,981 HCPs; REC 7,622,534 / 288,557; FREQ 8,126,328 / 290,226 (exactly 290,226 per cohort); HOSP 8,126,328 / 290,226. 0 duplicate keys and 0 HCPs outside the universe in all 4. `px_all` covers 290,226 universe HCPs, `px_hosp` 261,993; `PROVIDER_ID = '0'` absent | QC session | Same design as RX / DX: no row for HCPs without claims |
| Q2 | All 4 outputs have c1..c28; `LOOKBACK_END_DATE` (FO) and `SVC_DT_M` (FREQ, HOSP) = cohorts.parquet, 0 mismatches, 1 value per cohort | QC session | |
| Q3 | Window = month boundary: c1 / c14 / c28 claim, pair, FO and 12M hosp totals from inputs filtered to `[lookback_start, last day]` equal the outputs exactly (Q4). Trace case 2 (c27): 2026-07-31 claim counted (recency 0, 30 d total 1), 2026-08-01 claim and 2 later rows left out; case 6 (c5): 1,334 echo rows after the window left out, all values match. All 106 `MIN_EVENT_TIME` in [0, 365]; all FO >= 0; KEEP FO max 2,067 = c28 last day minus data start 2021-01-02 | QC session | `px_all` is full history; builder restricts to each cohort window |
| Q4 | `px_all` = `px_input_claims_all_events_features_input`: 673,064,078 rows, 2021-01-02 to 2026-08-31, 309,369 HCPs. `px_hosp` = `px_hospitalization_claims_all_events_features_input`: 314,928,757, same dates, 277,471 HCPs. Match readiness; no `px_full_history` used. Inputs are Delta v0 written 2026-11-06 (job `665032125276460`) after the PX run 2026-11-03 (job `291453576693992`, run `162308356708030`). Reconciled current inputs vs outputs for c1 / c14 / c28: window claims (c28 124,275,989), HCP x event pairs (2,870,093), FO pairs (5,176,461), 12M hosp claims (56,003,709) identical, so the inputs did not change | Delta history, QC session | `SVC_DT` is a string in both PX inputs (0 unparseable). Config path text `ops_pipeline` as RX F1 |
| Q5 | 137 codes -> 106 groups; 9 clubbed (`echo_tests` 20 codes, CGM supply 3, ESRD monthly 3, 2 dialysis-circuit groups 3 each, 4 groups with 2). 106 / 106 groups and 137 / 137 codes present in both inputs; 0 names / codes outside the list | QC session | 0 empty groups |
| Q6 | FO 160 (101 values + 59 flags; 5 DROP), REC 126 (106 + 20), FREQ 530 (106 x 3 `NUM_OF_PATIENTS_THE_HCP_DID_PROCEDURE_*` + 106 x 2 `LOGRATIO`), HOSP 9 (`..._ALL_PROCEDURES_...`, `..._DID_PROCEDURE_...`). 0 missing, 0 unexpected | Output schemas | 825 PX features |
| Q7 | FO censor report: 5 DROP (unlisted dialysis 64.5%, doxercalciferol 64.1%, HbA1c 56.8%, cinacalcet 52.8%, epoetin beta 51.1%), 59 CAP (10.3-49.3%), 42 KEEP (<= 10.0%). Rule table filled (section 4): all match except FREQ lags not output (same rule difference as DX) | Censor report, notebook cells 6-14 | HbA1c is dropped from FO (recency / frequency kept) |
| Q8 | 825 features: 0 all-null, 0 constant. < 0.5% non-zero: 79 patients, 42 log-ratio, 18 recency, 6 FO values, 1 FO flag. Train-vs-holdout change > 5 points: 12 FO flags, 7 FO values, 8 patients, 8 log-ratio, 5 recency; the largest are the HbA1c-level CPT II groups (e.g. HbA1c 7.0-8.0 FO flag 30.4% -> 43.5%, HbA1c > 9.0 FO value 36.9% -> 46.7%). HOSP non-zero: claims 1M 37.5%, 12M 69.3%; % hospitalized null 6.2-22.6% (no PX claims in the window); hosp patients 30 d non-zero 40.7% vs 1M claims 37.5% (30 d can span 2 months in 30-day end months) | QC session | HbA1c-level codes look like a coding-volume shift over time; modelling to review |
| Q9 | 29 PX features in the 752 (3.76% SHAP): 24 named `*_PX` + 5 named `*_PX_TIME_MIN` / `*_PX_FIRST_OCCURRENCE`. Watch items: rank 20 `FREQ_ALBUMIN__URINE_..._12_MONTH_PX`, rank 92 `ECHO_TESTS_PX_FIRST_OCCURRENCE` | Final NBA 3.0 Modeling Features.xlsx | |
| Q10 | 17 preserved (1.99%), 12 replaced (1.78%), 0 dropped, 0 skipped; 29 / 29 mapped 3.1 columns exist. Rank 20 -> `NUM_OF_PATIENTS_THE_HCP_DID_PROCEDURE_ALBUMIN_URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_360_DAYS` (kept as required). Rank 92 -> `MAX_EVENT_TIME_ECHO_TESTS_FIRST_OCCURRENCE` (CAP + flag). Replaced: 7 `FREQ_*` -> `NUM_OF_PATIENTS`, 4 echo `CHANGE_IN_FREQ` -> `LOGRATIO`, 1 FO capped | QC session | Section 7 |
| Q11 | 6 cases (5 HCP x cohorts with claims + 1 HCP without): 819 values each (all columns except 6 skewness) recomputed in pandas from `px_all` / `px_hosp`: 4,095 checked, 0 mismatches. HCP without PX claims has 0 rows in all 4 outputs | QC session | Section 8 |
| Q12 | 44 checks, 0 violations over all 28 cohorts. REC (16): TOTAL / UNIQUE 30 <= 60 <= ... <= 360; 360 d total <= whole total; unique <= total; `UNIQUE_EVENTS_PX` = # non-null `MIN_EVENT_TIME` (also at 30 / 360 d); min time in [0, 365]. FO (7): CAP <= 365; >= 0; flag 1 => 365; < 365 => flag 0; flag null iff value null; no all-null row; KEEP <= data span. FREQ (5): patients 90 <= 180 <= 360; patients > 0; log-ratio never null / NaN, = 0 when 360 d patients null. HOSP (11): claims 1 <= 6 <= 12M; % in [0, 1]; hosp patients 30 <= 180 <= 360; hosp patients 180 / 360 <= hosp claims 6 / 12M; 12M claims > 0 iff 360 d patients non-null; claims never null / negative. Cross (5): recency present iff 360 d patients present; KEEP / CAP event in recency => FO present; FO >= recency; HOSP keys = FREQ keys; 0 `px_hosp` universe HCPs missing from `px_all` | QC session | |
| Q13 | NBA 3.0 PX outputs are one inference cohort `I01` (hosp 234,405 HCPs, patients / recency 225,488, FO 232,025), all in the 294K. Compared with 3.1 c28 on common HCPs (213,302-219,048), 29 features (section 7 and watch items). Patients (12: echo, albumin-urine, creatinine other, HbA1c; 90 / 180 / 360 d): Spearman 0.91-1.00, median diff 0-1. Hosp patients 30 / 180 / 360 d: 0.87 / 0.96 / 0.98. Hosp claims 1 / 6 / 12M: 0.77 / 0.96 / 0.98, % hospitalized 0.65 / 0.93 / 0.96. Recency min time (4 events): 0.70-0.76, 3.1 lower by median 5-30 d. KEEP FO (AV fistula revision): Spearman 1.000, exactly 30 d lower. Echo FO: 0.33 (3.1 capped 365 vs 3.0 median 2,002 d; D4 definition change). `TOTAL_EVENTS_TIME_180_DAYS_PX` 0.98, `SKEWNESS_TIME_180_DAYS_PX` 0.55 | QC session | Inferred, not confirmed from 3.0 cohort dates: `I01` ends about 1 month after c28 (KEEP FO exactly 30 d higher in 3.0, recency higher in 3.0); counts 3.1 lower (see P4) |
| Q14 | Reproducible: full-universe run (job `291453576693992`, run `162308356708030`, 2026-11-03; FREQ / HOSP 290,226 HCPs per cohort = all universe HCPs in `px_all`); sample runs go to `_test_sample_1000/` only; `_tmp` removed (not in `px/`). Notebook header matches the outputs (inputs, row counts, 3.1 changes). Readiness / skill stale: universe 314,920 (actual 294,727), FREQ lags 1-12M listed (none written), PX censored FO list (5 DROP / 59 CAP) and no-event values not documented | Delta history, `px/` listing, notebook cell 1, section 4-5 | Same doc gaps as RX F3-F5 / DX D5 |

## 4. Business rules (readiness vs notebook)

| Rule | Readiness / strategy says | Notebook does (cell) | Match |
| --- | --- | --- | --- |
| Universe filter | `left_semi` join to the HCP universe right after loading each input | Universe loaded cell 8; 0 output HCPs outside universe (Q1) | Yes |
| Basket | `apply_event_list` on `EVENT_CODE` (CPT / HCPCS), rename to `EVENT_GROUP`, dedup per claim; fail if > 10% of the list has no claims | `px_event_keys = event_groups("px")` (cell 8); inputs already carry `EVENT_NAME` = group; 106 / 106 groups have claims, 0 outside list (Q5) | Yes |
| Cohorts | `CohortGenerator("claims").load()`, offset 0, 28 cohorts, checks 10.8.6 | Cell 7 asserts claims / offset 0 / c1..c28; 0 date mismatches (Q2) | Yes |
| Window | Month boundary: `>= lookback_start`, `< add_months(lookback_end, 1)` | Builders (helpers); exact reconciliation + edge trace (Q3) | Yes |
| First Occurrence | `min(EVENT_DATE)` before cross-join; `EVENT_TIME >= 0` | `build_first_occurrence` on full history (cell 10); FO >= 0, trace exact | Yes |
| FO censoring | Censored events dropped; others capped at 365 d + `_FIRST_CLAIM_BEFORE_WINDOW` (_record the PX list used_) | Censor report: DROP > 50% (5: unlisted dialysis, doxercalciferol, HbA1c, cinacalcet, epoetin beta), CAP 10-50% (59), KEEP <= 10% (42) | Yes (list not in readiness, P2) |
| Recency | `max(EVENT_DATE)` before cross-join; windows 30 to 360 d; unsuffixed totals not written | `build_recency(..., suffix="PX", windows=[30..360])` (cell 11); 106 `MIN_EVENT_TIME`, `TOTAL / UNIQUE_EVENTS_PX` + per window + skewness (totals and skewness carry `_PX`; `MIN_EVENT_TIME_*` do not) | Yes |
| Frequency lags | 1, 2, 3, 6, 12 months | `LAG_WINDOWS` set but no `FREQ_*` written (all 106 have a `NUM_OF_PATIENTS` equivalent, `DROP_FREQ_WITH_PATIENT_EQUIV=True`) | Rule difference (as DX); docs to update |
| Frequency change | `LOGRATIO_FREQ_*` for 3 and 6M only | `CHANGE_WINDOWS=[3, 6]`; 212 columns; formula matches trace | Yes |
| Unique patients | 90 / 180 / 360 d only | `PATIENT_WINDOWS=[90, 180, 360]`, prefix `DID_PROCEDURE`; 318 columns | Yes |
| Redundant FREQ | Drop `FREQ_*_IN_LAST_*` where `NUM_OF_PATIENTS_*` exists (albumin-urine kept as `NUM_OF_PATIENTS`) | No `FREQ_*`; albumin-urine 90 / 180 / 360 d present | Yes |
| Hospitalization | Pre-filtered `px_hosp`; lags 1 / 6 / 12M; patient windows 30 / 180 / 360 d; collapsed event `ALL_PROCEDURES` | Cell 12: `build_hospitalization(claims_freq, hosp_claims, collapsed="ALL_PROCEDURES", patient_label="DID_PROCEDURE", lag_windows=[1,6,12], patient_windows=[30,180,360])`; denominator = `px_all` rows | Yes |
| Output grain | One row per HCP x cohort at `SVC_DT_M = LOOKBACK_END_DATE` | 0 duplicate keys; FREQ / HOSP `SVC_DT_M` = lookback end (Q1, Q2) | Yes |
| No-event value | _record: null / 0 / cap per sub-family_ | No row for HCPs without PX claims in any table. In a row: FO null, recency null, patients null, log-ratio 0, hosp claims 0, % hospitalized null when no PX claims in the lag, hosp patients null | Recorded; not in readiness (doc) |

## 5. Data sources (readiness vs notebook)

| Source | Readiness says | Notebook uses (cell) | Rows / date range found | Match |
| --- | --- | --- | --- | --- |
| `px_all` | FO + Recency + Frequency, 673M, 2021-01-02 to 2026-08-31 | `INPUT_PATHS_31["px_all"]` (cell 6, 9) + hosp denominator | 673,064,078 / 2021-01-02 to 2026-08-31 (`dev_pipeline`) | Yes (path text RX F1) |
| `px_hosp` | Hosp, 315M, 2021-01-02 to 2026-08-31 | `INPUT_PATHS_31["px_hosp"]` (cell 12) | 314,928,757 / same | Yes |
| Px event list | 137 codes / 106 groups | `event_groups("px")` | 137 / 106, 9 clubbed | Yes |
| HCP universe | `HCP_Universe` folder, 314,920 | `HCP_Universe_without_call_hcps` | 294,727 | Docs stale (RX F4) |
| Cohorts | `cohorts/claims/cohorts.parquet` | Same (cell 7) | 28 cohorts | Yes |

## 6. Fill rate summary

| Sub-family | # features | All null | Constant | > 99.5% zero | Median % non-zero (c28) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| First Occurrence | 101 values + 59 flags | 0 | 0 | 7 | 8.9 (values) / 10.0 (flags) | 19 drift |
| Recency | 106 + 20 | 0 | 0 | 18 | 2.6 (min time) | 5 drift |
| Frequency A (counts) | 0 (not output) | - | - | - | - | - |
| Frequency B (lags) | 0 (dropped, `NUM_OF_PATIENTS` kept) | - | - | - | - | - |
| Frequency C (log-ratio) | 212 | 0 | 0 | 42 | 2.7 | 8 drift |
| Frequency D (unique patients) | 318 | 0 | 0 | 79 | 2.1 | 8 drift |
| Hospitalization | 9 | 0 | 0 | 0 | 59.1 | - |

## 7. NBA 3.0 vs NBA 3.1 feature map

| NBA 3.0 feature | In 752? (SHAP rank, % SHAP) | NBA 3.1 feature | Status (preserved / replaced / dropped / new) | Reason |
| --- | --- | --- | --- | --- |
| `FREQ_ALBUMIN__URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_12_MONTH_PX` | 20, 0.68% | `NUM_OF_PATIENTS_THE_HCP_DID_PROCEDURE_ALBUMIN_URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_360_DAYS` | replaced | FREQ dropped where patients equivalent exists |
| `NUM_OF_HOSPITALIZED_PATIENTS_THE_HCP_DID_PROCEDURE_IN_LAST_360_DAYS_PX` | 37, 0.47% | same without `_PX` | preserved | renamed |
| `CREATININE_OTHER_SOURCE_PX_TIME_MIN` | 90, 0.25% | `MIN_EVENT_TIME_CREATININE_OTHER_SOURCE_TIME_MIN` | preserved | renamed |
| `ECHO_TESTS_PX_FIRST_OCCURRENCE` | 92, 0.25% | `MAX_EVENT_TIME_ECHO_TESTS_FIRST_OCCURRENCE` + `ECHO_TESTS_FIRST_CLAIM_BEFORE_WINDOW` | replaced | CAP at 365 + flag |
| `PERC_HOSPITALIZED_..._ALL_PROCEDURES_IN_LAST_12 / 6_MONTH_PX` | 107, 169 | same without `_PX` | preserved | renamed |
| `NUM_OF_PATIENTS_THE_HCP_DID_PROCEDURE_HEMOGLOBIN__GLYCOSYLATED__A1C__IN_LAST_90_DAYS_PX` | 121, 0.19% | `..._HEMOGLOBIN_GLYCOSYLATED_A1C_IN_LAST_90_DAYS` | preserved | renamed (HbA1c FO is dropped, patients kept) |
| `CHANGE_IN_FREQ_OF_HCP_CLAIMS_FOR_ECHO_TESTS_IN_LAST_1 / 2 / 3 / 6_MONTH_PX` | 396, 174, 126, 262 | `LOGRATIO_FREQ_ECHO_TESTS_IN_LAST_3 / 6_MONTH` | replaced | log-ratio 3 / 6M only |
| `FREQ_ECHO_TESTS_IN_LAST_12 / 6_MONTH_PX` | 150, 258 | `NUM_OF_PATIENTS_..._ECHO_TESTS_IN_LAST_360 / 180_DAYS` | replaced | FREQ dropped |
| `TOTAL_HOSPITALIZED_CLAIMS_ALL_PROCEDURES_IN_LAST_12 / 6 / 1_MONTH_PX` | 160, 482, 703 | same without `_PX` | preserved | renamed |
| `NUM_OF_HOSPITALIZED_PATIENTS_..._IN_LAST_180_DAYS_PX` | 276 | same without `_PX` | preserved | renamed |
| `SKEWNESS_TIME_180_DAYS_DAYS_PX`, `TOTAL_EVENTS_TIME_180_DAYS_PX` | 289, 315 | `SKEWNESS_TIME_180_DAYS_PX`, `TOTAL_EVENTS_TIME_180_DAYS_PX` | preserved | renamed / same |
| `FREQ_CREATININE__OTHER_SOURCE_IN_LAST_12_MONTH_PX`, `FREQ_GLUCOSE__..._12_MONTH_PX`, `FREQ_END_STAGE_RENAL_DISEASE_..._12_MONTH_PX`, `FREQ_UNLISTED_DIALYSIS_..._3_MONTH_PX` | 351, 678, 705, 741 | `NUM_OF_PATIENTS_..._IN_LAST_360 / 90_DAYS` | replaced | FREQ dropped |
| `HEMOGLOBIN_GLYCOSYLATED_A1C_PX_TIME_MIN`, `ECHO_TESTS_PX_TIME_MIN` | 366, 521 | `MIN_EVENT_TIME_..._TIME_MIN` | preserved | renamed |
| `NUM_OF_PATIENTS_..._ECHO_TESTS_IN_LAST_180 / 360_DAYS_PX`, `..._CREATININE__OTHER_SOURCE_IN_LAST_180_DAYS_PX` | 452, 543, 520 | same without `_PX` (single `_`) | preserved | renamed |
| `REVISION_OPEN_ARTERIOVENOUS_FISTULA_..._PX_FIRST_OCCURRENCE` | 691 | `MAX_EVENT_TIME_REVISION_OPEN_ARTERIOVENOUS_FISTULA_..._FIRST_OCCURRENCE` | preserved | KEEP (raw days) |

Summary: 29 PX + PX-hosp features in the 752 (3.76% SHAP): 17 preserved, 12 replaced, 0 dropped, 0 skipped. New in 3.1: 59 FO `_FIRST_CLAIM_BEFORE_WINDOW` flags; HbA1c (and 4 dialysis / ESRD events) dropped from FO only.

## 8. HCP trace (step-by-step recompute)

Cases (c28, plus one training cohort):

1. High volume (many basket PX claims in 12M).
2. Low volume, claim on a window edge.
3. In universe, no PX claims.
4. Echo test (clubbed `echo_tests`) with a capped FO value.
5. Albumin-urine test (rank-20 watch item) and a hospitalized patient (`px_hosp`).
6. Case 1 or 2 in a training cohort (e.g. c5).

| Step | What | Value |
| --- | --- | --- |
| 1 | `PROVIDER_ID` in universe | |
| 2 | Raw rows in input (`px_all` / `px_hosp`), all dates | |
| 3 | After basket filter + `EVENT_GROUP` clubbing | |
| 4 | After dedup | |
| 5 | Inside the cohort window | |
| 6 | Aggregate (min / max date, claims per lag, distinct patients, hosp patients) | |
| 7 | Derived value (`EVENT_TIME`, cap + flag, log-ratio) | |
| 8 | Final value in output | |
| 9 | Match (step 7 = step 8) | |

**Results.** Inputs already clubbed (0 unmapped rows), 0 null `CLAIM_ID`, 0 duplicate (`CLAIM_ID`, patient, date, code) rows for these HCPs. Hosp recompute: T = `px_all` rows in the last n months, H = `px_hosp` rows, % = H / T (null if T = 0), hosp patients = distinct `px_hosp` patients in months within w days of the end day.

| Case | PROVIDER_ID | Cohort | `px_all` rows | `px_hosp` rows | Non-null values expected | Values checked | Mismatch |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 high volume (p90, 943 claims in 360 d) | 10005626 | c28 | 4,230 | 2,467 | 83 | 819 | 0 |
| 2 window edge (echo on 2026-07-31 and 2026-08-01) | 12013702 | c27 | 937 | 181 | 47 | 819 | 0 |
| 3 no PX claims | 10002097 | c28 | 0 | 0 | 0 | 0 rows in all 4 outputs | - |
| 4 echo CAP + KEEP event | 10000002 | c28 | 1,589 | 879 | 170 | 819 | 0 |
| 5 albumin-urine + hospitalized | 10000193 | c28 | 630 | 68 | 148 | 819 | 0 |
| 6 case 1 in training | 10005626 | c5 | 4,230 | 2,467 | 79 | 819 | 0 |

| Case / event | Steps (input -> window -> aggregate) | FO value / flag | `MIN_EVENT_TIME` | Patients 90 / 360 d | `LOGRATIO` 3M | Match |
| --- | --- | --- | --- | --- | --- | --- |
| 2 ECHO_TESTS (c27, window 2025-08-01..2026-07-31) | 9 echo codes clubbed; 783 rows, first 2021-01-06; 3 in window incl. 2026-07-31; the 2026-08-01 claim and 2 later rows left out | 365 / 1 (CAP) | 0 | 2 / 3 | 0.6466 | Yes |
| 4 ECHO_TESTS (c28) | 5 codes; 37 rows, first 2021-02-09; 3 in window | 365 / 1 (CAP) | 70 | 1 / 3 | 0.1431 | Yes |
| 4 Basic metabolic panel, ionized Ca (c28) | `80047`; 6 rows, first 2021-03-01; 3 in window | 2009 (KEEP, raw) | 322 | null / 3 | -0.5108 | Yes |
| 5 Albumin urine (rank-20 watch item, c28) | `82043`; 22 rows, first 2021-06-03; 7 in window, 7 patients | 365 / 1 (CAP) | 11 | 2 / 7 | 0.1001 | Yes |
| 6 ECHO_TESTS (c5, window 2023-10-01..2024-09-30) | 11 codes; 2,913 rows; 629 in window, 281 patients; 1,334 rows after the window left out | 365 / 1 (CAP) | 3 | 74 / 281 | -0.0446 | Yes |

| Hospitalization (c28) | Hosp claims 1 / 6 / 12M | % hospitalized 1 / 6 / 12M | Hosp patients 30 / 180 / 360 d | Match |
| --- | --- | --- | --- | --- |
| 5 (10000193) | 0 / 4 / 16 | 0.000 / 0.056 / 0.107 | null / 4 / 10 | Yes |
| 1 (10005626) | 55 / 291 / 538 | 0.573 / 0.565 / 0.561 | 45 / 183 / 299 | Yes |

Totals: case 1 `TOTAL_EVENTS_TIME_360_DAYS_PX` 943, `UNIQUE_EVENTS_TIME_360_DAYS_PX` 6; case 2 `TOTAL_EVENTS_TIME_30_DAYS_PX` 1 (the 2026-07-31 claim), 360 d 3. All match.

## 8b. Changes since QC (23 Nov 2026, code only, not re-run)

Same changes as in RX QC section 8b: config path (F1), `%run` targets repointed to `_sa`, `PROVIDER_ID '0'` filtered from the universe (PX has no rows for `'0'`), and the L4 frequency fix in `build_frequency`. Job `291453576693992` must be repointed to the `_sa` notebooks before the re-run.

| L4 in PX (current output) | Rows | HCPs | Rows with any non-zero value |
| --- | --- | --- | --- |
| FREQ rows with an FO row | 7,846,216 | 288,981 | 7,580,411 |
| Future-only (first PX claim after the cohort's last day) | 218,704 | 19,727 | 0 |
| No FO row but earlier claims (FO-dropped events; legitimate) | 61,408 | 8,393 | 42,123 |

The fix removes exactly the 218,704 future-only rows (`px_all` is the full history, so there are no other rows). The 61,408 rows with earlier claims are kept.

| P7 | L4 also in PX: 218,704 future-only FREQ rows (above) | fix | Fixed in helper 23 Nov 2026; re-run pending | FIXED in code |

## 9. Findings and actions

| # | Finding | Severity (blocker / fix / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| P1 | HbA1c-level CPT II groups (`MOST_RECENT_HEMOGLOBIN_A1C_..._DM` etc.) are the 8 largest train-to-holdout shifts (+9.4 to +13.1 points non-zero) across FO, recency, patients and log-ratio | note | Modelling drift review | OPEN |
| P2 | 5 FO events dropped as left-censored, incl. `HEMOGLOBIN_GLYCOSYLATED_A1C` (56.8%); recency / patients / log-ratio for them are still output. Not listed in readiness | doc | Add PX censored list to readiness | OPEN |
| P3 | `SVC_DT` is a string in both PX inputs (0 unparseable values) | note | Cast to date in input creation | OPEN |
| P4 | 3.1 c28 PX counts lower than 3.0 `I01` on common HCPs: 12M hosp claims median 19 vs 32, `TOTAL_EVENTS_TIME_180_DAYS_PX` 76 vs 122; sum 12M hosp claims 56.0M (3.1, 290,226 HCPs) vs 67.8M (3.0, 234,405). Ranks agree (Spearman 0.98). Not caused by claim-ID counting: 3.1 totals = input rows. Likely a different input pull (row grain / claim types) plus the 1-month shift | note | Compare 3.0 vs 3.1 PX input SQL | OPEN |
| P5 | Albumin-urine and creatinine-other recency are same-day for 85% of HCPs (3.1 85.3%, 3.0 85.1%; urine ACR pair), so their stats look identical | note | Modelling to consider redundancy | OPEN |
| P6 | Readiness / skill stale for PX: universe 314,920, FREQ lags 1-12M, no censored FO list, no-event values missing (Q14) | doc | Update readiness section 7 + skill with RX / DX / PX together | OPEN |

## 10. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 13 / 14 (Q14 FAIL: docs) |
| QC by / date | Genie Code for wenjie.chen@bayer.com / 23 Nov 2026 |
| Reviewed by / date | |
| Next | 04 LAB |

## Appendix A. Fill rate per feature

_Full table (or path to the saved CSV)._
