# QC 02: DX patient features, NBA 3.1

**QC status:** DONE, 23 Nov 2026 (claim type 2 of 5). 13 / 14 checks pass; Q14 fails on stale docs only  
**Verdict:** PASS with actions: features are correct (8,990 / 8,990 traced values, 41 invariants, 0 violations); fix config path / docs (D5); D1 closed (inputs reconcile exactly with outputs)  
**QC run:** 23 Nov 2026, serverless, read-only (feature notebook not re-run). Outputs from job `291453576693992`, run `140359851718412`, written 2026-11-03

How to use: fill section 1 and 2 first, record numbers in section 3, then sections 4 to 9. A check is closed only with evidence (number + cell / query). Do not re-run the feature notebook unless agreed (it overwrites the outputs). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `03_patient_features/Final Notebooks/DX_Patient_Features` (16 cells) |
| Helpers (`%run`) | `00_connection` (NBA 3.0 Ops), `00_event_list_config`, `00_cohort_generation`, `00_Patient_Feature_Helpers_31`, run from `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop` (user: same as the `_sa` copies) |
| Rule files | `Strategy and Execution Markdowns/`: `03_Patient_Features_AI_Readiness_Plan.md` (section 7), `01_Patient_Features_Strategy_File.md`, `02_Patient_Features_Additional_Feature_Recommendations.md` (section 1); skill `patient_features_skills/SKILL.md` sections 3 to 6 |
| Inputs | `dx_full_history` (First Occurrence; readiness 1.93B rows, 2021-01-02 to 2026-08-31). `dx_12m` (Recency + Frequency; 1.22B, 2023-05-01 to 2026-08-31). `dx_hosp` (Hospitalization, pre-filtered; 567M, 2023-05-01 to 2026-08-31). Note: the `dx_full_history` / `dx_12m` keys were swapped in `INPUT_PATHS_31` on 28 Oct 2026; confirm each key now points to the right content |
| Market basket | `<V31>/feature_selection/Kerendia NBA 3.1 - Dx Event List.csv`: 368 ICD-10 codes, 240 EVENT_GROUPs; key = `EVENT_CODE` |
| Outputs | `<V31>/notebook_output/patient_features/dx/`: `dx_first_occurrence_features`, `dx_recency_features`, `dx_frequency_features`, `dx_hospitalization_features` |
| Universe | `<V31>/HCP_Universe_without_call_hcps` (294,727; agreed universe) |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28; c1 lookback 2023-06-01 to 2024-05-01 |
| Expected grain | One row per `PROVIDER_ID` x `COHORT` (frequency / hosp at `SVC_DT_M = LOOKBACK_END_DATE`); rows = universe x 28 unless all-null rows are dropped by design |
| NBA 3.0 counterpart | `02_dx_features_rec_&_first_occ`, `02_dx_frequency_features`, `02_dx_hospitalization_features` |
| NBA 3.0 final model | `Final NBA 3.0 Modeling Features.xlsx` (752 features, 125 patient); MLflow run `f583bcbc9d56477fae983d44c16f8c70` |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` per output vs universe; rows per cohort; duplicate (`PROVIDER_ID`, `COHORT`) keys; `left_anti` output vs universe; universe HCPs with no DX claims | Output HCPs within universe, 0 duplicates, row count explained | PASS |
| Q2 | Right cohorts | `cohorts/claims` loaded; family `claims`, offset 0; output `COHORT` = c1..c28; lookback dates and `SVC_DT_M` = cohorts.parquet | 0 mismatches | PASS |
| Q3 | Windows and leakage | Month-boundary window; end-month last day in, next 1st out; FO `EVENT_TIME >= 0`; hosp window bounds | No claim after the last included day contributes | PASS |
| Q4 | Data sources vs readiness | `INPUT_PATHS_31` keys vs content (full history vs 12M); rows / date ranges; `dx_12m` and `dx_hosp` start 2023-05-01 covers c1 minus the longest lag; `%run` targets; no 3.0 volume writes | Same sources, differences explained (section 5) | PASS (same 2 notes as RX) |
| Q5 | Market basket | Pivot columns vs `event_groups("dx")`; groups with 0 claims; unspecified-stage CKD codes rolled up (rule #5); no raw codes | Columns from the fixed list; empty groups listed | PASS |
| Q6 | All features made | Columns per sub-family (FO, Recency, Freq A to D, Hosp) vs expected list; types | 0 missing, 0 unexpected | PASS |
| Q7 | Business rules | Section 4 | Every rule matches or difference agreed | PASS (1 difference + 1 undocumented rule, section 4) |
| Q8 | Fill rate | % null, % zero, % non-zero, min / max; all cohorts, per split, c28 | No unexpected nulls; flags raised | PASS (flags) |
| Q9 | NBA 3.0 752 coverage | Every DX and DX-hosp feature in the 752 with SHAP rank, mapped in section 7 | 0 skipped without reason | PASS |
| Q10 | Preserved vs new | Section 7 | Every 3.1 feature labelled; every dropped 3.0 feature has a reason | PASS |
| Q11 | HCP trace | Section 8, at least 5 HCPs, independent recompute | Output = recompute for every value | PASS (8,990 / 8,990) |
| Q12 | Invariants | Recency counts nested; `NUM_OF_PATIENTS` 90 <= 180 <= 360; FREQ lags nested; FO in [0, 365], flag = 1 exactly when capped; log-ratio finite; hosp patients <= all-diagnosis patients; hosp windows nested (1 <= 6 <= 12M, 30 <= 180 <= 360 d) | 0 violations | PASS |
| Q13 | NBA 3.0 output comparison | Preserved features vs 3.0 output at closest lookback end | Differences explained (3.0 DX 12M file had no universe join; 3.0 patients windows 30/60/90/180/360) | PASS (notes D3, D4) |
| Q14 | Reproducibility and docs | Full-universe run, `_tmp` removed, run id; header / readiness / skill match | No stale text | FAIL (docs) |

## 3. Evidence log

| # | Result (numbers) | Where (cell / query) | Notes |
| --- | --- | --- | --- |
| Q1 | FO 7,992,786 rows / 292,088 HCPs; REC 7,851,283 / 291,466; FREQ 8,163,428 / 291,551 (exactly 291,551 per cohort); HOSP 8,163,428 / 291,551, same keys as FREQ (0 rows differ either way). 0 duplicate keys, 0 HCPs outside the universe in all 4 outputs. `dx_12m` covers 291,551 universe HCPs, `dx_full_history` 292,443 | QC session | Same design as RX: rows are not universe x 28; downstream must left-join on the universe and fill |
| Q2 | All 4 outputs have cohorts c1..c28; `LOOKBACK_END_DATE` (FO) and `SVC_DT_M` (FREQ, HOSP) = cohorts.parquet, 0 mismatches | QC session | |
| Q3 | Same helpers as RX (window `>= lookback_start`, `< add_months(lookback_end, 1)`; hosp = months E-n+1..E). Evidence on the data: `MIN_EVENT_TIME` in [0, 365] and FO >= recency on all rows (Q12); trace case 2 (c27): the 2026-07-31 claim counts with recency 0, the 2026-08-01 claim and 6 later rows are left out; case 6 (c5): 10 rows after the window left out; hospitalization trace matched for 2 HCPs | Q11, Q12, helper code | |
| Q4 | Keys match content: `dx_full_history` = `dx_input_claims_all_events_features_input` (1,931,447,787 rows, 2021-01-02 to 2026-08-31); `dx_12m` = `dx_input_claims_12M_and_first_occ_features_input` (1,219,966,931, 2023-05-01 to 2026-08-31); `dx_hosp` = `dx_hospitalization_claims_all_events_features_input` (566,717,646, 2023-05-01 to 2026-08-31). All ICD-10 only. Matches readiness | Delta history, input scans | Same notes as RX F1/F2: config in `_sa` says `ops_pipeline`, data is in `dev_pipeline`; inputs are version 0 written 2026-11-04 / 2026-11-06, outputs written 2026-11-03 (job `291453576693992`, run `140359851718412`) |
| Q5 | Event list 368 codes -> 240 groups; 5 clubbed groups (T2D retinopathy 46 codes, DM underlying cond. retinopathy 39, T1D retinopathy 28, other DM retinopathy 15, bypass-graft atherosclerosis 5). 240 / 240 groups present in all 3 inputs; 0 names and 0 codes outside the list. `dx_12m` has 366 of 368 codes, `dx_hosp` 360 | QC session | 0 empty groups |
| Q6 | FO 335 features (239 values + 96 flags; 1 DROP has no column), REC 260 (240 `MIN_EVENT_TIME` + 20 totals / unique / skew), FREQ 1,200 (240 x 3 `NUM_OF_PATIENTS_THE_HCP_DIAGNOSED_WITH_*` + 240 x 2 `LOGRATIO`), HOSP 9. 0 missing, 0 unexpected vs expected list. Types: FO int; counts bigint; skew / log-ratio / pct double | Output schemas | 1,804 DX features in total |
| Q7 | Section 4: 14 rules; 12 match, 1 differs (FREQ lags listed in readiness are not output), 1 recorded (no-event values, not in readiness). The DX censored list is also missing from readiness. FO censor report: 1 DROP (`TYPE_2_DIABETES_MELLITUS_WITHOUT_COMPLICATIONS`, 60.4% of HCPs first seen within 60 d of data start), 96 CAP (10.2-46.1%), 143 KEEP (<= 9.9%); data start 2021-01-02 | Censor report, cells 7-14 | |
| Q8 | 0 all-null, 0 constant. < 0.5% non-zero: 61 log-ratio, 158 patients, 26 recency. Train-vs-holdout change > 5 points: 59 FO flags, 30 FO values, 4 patients, 1 log-ratio (largest: FO for resistant hypertension, CKD 3a / 3b flags). HOSP: 1M claims non-zero 61.5%, 12M 84.8%; % hospitalized null 3.8-13.3% (no DX claims in the window) | QC session | FO flag drift is expected: later cohorts have more history before the window |
| Q9 | 30 DX features in the 752 (1.34% SHAP): 27 accelerator DX + 3 claim-based DX hosp (`PERC_` 6M / 1M, `TOTAL_` 1M) | Final NBA 3.0 Modeling Features.xlsx | |
| Q10 | 13 preserved (0.49%), 17 replaced (0.85%), 0 dropped, 0 skipped; 30 / 30 mapped 3.1 columns exist. Replaced: 9 `FREQ_*` -> `NUM_OF_PATIENTS`, 7 `CHANGE_IN_FREQ` -> `LOGRATIO`, 1 FO capped (renal-artery atherosclerosis) | QC session | |
| Q11 | 7 cases (5 HCPs with claims + 2 without), c28 / c27 / c5. 1,798 values per HCP x cohort (all FO, REC, FREQ, HOSP columns except 6 skewness) recomputed in pandas from the 3 input files: 8,990 checked, 0 mismatches. The 2 HCPs with no DX claims have 0 rows in all 4 outputs | QC session | Section 8. 2,284 universe HCPs have no DX claim; one of them is `PROVIDER_ID = '0'` (placeholder id in the universe) |
| Q12 | 41 checks, 0 violations: REC 16 (nesting, `UNIQUE` = count of non-null min times, min time in [0, 365]); FO 6 (CAP <= 365, flag = 1 only at 365, no negatives, no all-null rows); FREQ 5 (90 <= 180 <= 360, log-ratio finite and 0 without 12M claims); HOSP 11 (1 <= 6 <= 12M, 30 <= 180 <= 360 d, % in [0, 1], hosp patients <= hosp claims); cross-table 3 over 8,163,428 rows (REC present iff FREQ 360 present, FO present when REC present, FO >= recency). Every universe HCP in `dx_hosp` is also in `dx_12m` | QC session | |
| Q13 | NBA 3.0 ops cohort `I01` (lookback ends 2026-09-30) vs 3.1 c28 (ends 2026-08-31) on 288,760 common HCPs. Patient counts, totals and % hospitalized agree well (Spearman 0.75-0.99); recency median difference 30 d = the 1-month shift. Differences explained: (1) 3.0 FO was first occurrence inside the 12M window, capped at 365 for all events (3.0 max 365; for sideroblastic anemia 3.0 FO is non-null exactly where 3.0 recency is, 2,106 HCPs), 3.1 uses full history with KEEP / CAP; (2) 3.0 had 345 DX events vs 3.1 240 groups (110 3.0 names not in 3.1, e.g. retinopathy variants now in 5 clubbed groups, lipid-metabolism codes) -> 3.0 claim counts ~1.3x higher; (3) 3.0 hosp table covers 220,994 universe HCPs vs 3.1 291,551 | `kerendia_nba_3_volume/.../ops_pipeline` (read only) | See table below. 3.0 `dx_recency_features` / `dx_num_patients_features` have 1.57M HCPs (no universe filter), 287,149 in the 294K |
| Q14 | Full run: 291,551 HCPs per cohort in FREQ / HOSP (not the 1,000 sample); job `291453576693992`, run `140359851718412`. Output folder has no `_tmp`; `_test_sample_1000/` is a separate sample run. Notebook header / cell 8 say 294,727 universe (correct). Stale: `_sa` config `QUERY_OUTPUT_31` = `ops_pipeline` (data in `dev_pipeline`); readiness universe 314,920; readiness FO rule lists only the 34 RX censored events; readiness FREQ lags 1-12M not output; section 1 note on swapped keys is now resolved (config comment: key = content, Q4) | Volume listing, docs | |

**Q13 detail: NBA 3.0 `I01` vs NBA 3.1 c28, 288,760 common HCPs.** Counts: HCPs with value > 0, mean over HCPs > 0, Spearman with null = 0. Times / %: HCPs non-null, medians, median (3.0 - 3.1) on HCPs with both, Spearman on both.

| Feature | HCPs 3.0 | HCPs 3.1 | Both | Mean / median 3.0 | Mean / median 3.1 | Median diff | Spearman |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Proteinuria recency | 132,100 | 132,584 | 129,261 | 72 | 70 | 30 | 0.805 |
| DM underlying cond. nephropathy recency | 9,053 | 9,127 | 8,689 | 131 | 125 | 30 | 0.904 |
| Secondary sideroblastic anemia FO (KEEP) | 906 | 4,508 | 876 | 223 | 1,173.5 | 30 | 0.600 |
| Renal artery atherosclerosis FO (CAP; 3.0 clipped at 365) | 46,277 | 114,457 | 45,458 | 245 | 365 | -49 | 0.241 |
| HHD + CKD with HF, patients 360 d | 160,822 | 162,628 | 158,509 | 7.60 | 7.74 | 0 | 0.980 |
| Proteinuria patients 360 d | 131,425 | 132,584 | 128,586 | 8.93 | 9.03 | 0 | 0.976 |
| Proteinuria patients 180 d | 100,848 | 104,527 | 96,039 | 6.55 | 6.72 | 0 | 0.933 |
| Renal artery atherosclerosis patients 90 d | 18,138 | 19,038 | 14,467 | 1.61 | 1.61 | 0 | 0.769 |
| HCKD stage 5 / ESRD patients 180 d | 55,659 | 57,525 | 52,406 | 5.02 | 5.04 | 0 | 0.922 |
| Total DX claims 360 d | 286,701 | 285,053 | 284,895 | 1,625.9 | 1,280.5 | 73 | 0.978 |
| Unique DX events 360 d | 286,701 | 285,053 | 284,895 | 39.9 | 34.6 | 5 | 0.992 |
| Hosp claims 1M | 147,913 | 175,180 | 132,884 | 89.7 | 81.6 | 0 | 0.774 |
| Hosp claims 6M | 182,943 | 227,800 | 176,955 | 551.8 | 398.6 | 0 | 0.817 |
| Hosp claims 12M | 191,831 | 246,964 | 187,892 | 1,029.7 | 695.7 | 6 | 0.811 |
| % hospitalized 1M | 204,503 | 255,581 | 197,795 | 0.207 | 0.250 | 0 | 0.797 |
| % hospitalized 6M | 204,503 | 280,172 | 203,891 | 0.306 | 0.303 | -0.013 | 0.955 |
| % hospitalized 12M | 204,503 | 285,100 | 204,271 | 0.314 | 0.317 | -0.017 | 0.970 |
| Hosp patients 30 d | 149,310 | 175,180 | 134,081 | 16.6 | 12.0 | 0 | 0.760 |
| Hosp patients 180 d | 188,162 | 227,800 | 181,601 | 53.4 | 37.3 | 0 | 0.767 |
| Hosp patients 360 d | 199,846 | 246,964 | 195,195 | 80.4 | 54.7 | 1 | 0.749 |

Hosp claims 12M: 59,072 HCPs have 3.1 > 0 but 3.0 = 0 / missing, 3,939 the other way; where both > 0, Spearman 0.982 and median ratio 3.0 / 3.1 = 1.27 (larger 3.0 basket). Total DX claims 360 d: median ratio 1.32. 3.0 % hospitalized is null for the same 16,432 HCPs in all 3 windows.

## 4. Business rules (readiness vs notebook)

| Rule | Readiness / strategy says | Notebook does (cell) | Match |
| --- | --- | --- | --- |
| Universe filter | `left_semi` join to the HCP universe right after loading each input | Cells 9, 10, 14: `left_semi` on `hcp_universe` for all 3 inputs; 0 output HCPs outside universe (Q1) | Yes |
| Basket | `apply_event_list` on `EVENT_CODE` (ICD-10), rename to `EVENT_GROUP`, dedup per claim; fail if > 10% of the list has no claims | Inputs arrive already clubbed (`EVENT_NAME` = group, 0 names / codes outside the list, Q5); cells pivot on `event_groups("dx")`; `validate_event_input` in cell 9 (helper content not re-read). 0 duplicate rows in the traced HCPs; global dedup not re-tested | Yes |
| Cohorts | `CohortGenerator("claims").load()`, offset 0, 28 cohorts, checks 10.8.6 | Cell 7: asserts family `claims`, offset 0, c1..c28, c1 = 2023-06-01 / 2024-05-01 | Yes |
| Window | Month boundary: `>= lookback_start`, `< add_months(lookback_end, 1)` | Helpers (same as RX); confirmed by trace edge case (Q3) | Yes |
| First Occurrence | `min(EVENT_DATE)` before cross-join; `EVENT_TIME >= 0` | Cell 11 `build_first_occurrence` on `dx_full_history`; 0 negative values (Q12) | Yes |
| FO censoring | Censored events dropped; others capped at 365 d + `_FIRST_CLAIM_BEFORE_WINDOW` | Cell 11: > 50% first seen within 60 d of data start -> drop; <= 10% -> raw; else cap 365 + flag. DX result: 1 DROP (T2D without complications), 96 CAP, 143 KEEP | Yes (DX list not in readiness, D5) |
| Recency | `max(EVENT_DATE)` before cross-join; windows 30 to 360 d; unsuffixed totals not written | Cell 12 `build_recency(suffix="DX", windows=[30..360], count_claim_ids=True)`; totals written as `TOTAL_EVENTS_DX` (suffixed) | Yes |
| Frequency lags | 1, 2, 3, 6, 12 months | Cell 13 passes `LAG_WINDOWS`, but `DROP_FREQ_WITH_PATIENT_EQUIV=True` drops all 240 x 5 `FREQ_*` (every group has `NUM_OF_PATIENTS`); 0 `FREQ_*` columns written | No (doc, D5) |
| Frequency change | `LOGRATIO_FREQ_*` for 3 and 6M only | 240 x 2 `LOGRATIO` columns (Q6) | Yes |
| Unique patients | 90 / 180 / 360 d only | 240 x 3 `NUM_OF_PATIENTS_THE_HCP_DIAGNOSED_WITH_*` | Yes |
| Redundant FREQ | Drop `FREQ_*_IN_LAST_*` where `NUM_OF_PATIENTS_*` exists | As above | Yes |
| Hospitalization | Pre-filtered `dx_hosp`; lags 1 / 6 / 12M; patient windows 30 / 180 / 360 d; collapsed event `ALL_DIAGNOSIS` | Cell 14: `dx_hosp` + universe join; total = `dx_12m` claims; `HOSP_LAG_WINDOWS=[1,6,12]`, `HOSP_PAT_WINDOWS=[30,180,360]`, `ALL_DIAGNOSIS`; 9 columns | Yes |
| Output grain | One row per HCP x cohort at `SVC_DT_M = LOOKBACK_END_DATE` | 0 duplicate keys; `SVC_DT_M` / `LOOKBACK_END_DATE` = cohort end, 1 value per cohort (Q2) | Yes |
| No-event value | null / 0 / cap per sub-family | FO: null. REC: `MIN_EVENT_TIME` and window totals null (e.g. 30 d totals null 9.7%). FREQ: patients null, `LOGRATIO` 0. HOSP: claims 0, % null when no DX claims, hosp patients null. HCPs with no DX claims have no row | Recorded (not in readiness, D5) |

## 5. Data sources (readiness vs notebook)

| Source | Readiness says | Notebook uses (cell) | Rows / date range found | Match |
| --- | --- | --- | --- | --- |
| `dx_full_history` | FO, 1.93B, 2021-01-02 to 2026-08-31 | Cell 9 -> FO | 1,931,447,787; 2021-01-02 to 2026-08-31 | Yes |
| `dx_12m` | Recency + Frequency, 1.22B, 2023-05-01 to 2026-08-31 | Cells 10, 12, 13; also hosp denominator (cell 14) | 1,219,966,931; 2023-05-01 to 2026-08-31 | Yes |
| `dx_hosp` | Hosp, 567M, 2023-05-01 to 2026-08-31 | Cell 14 | 566,717,646; 2023-05-01 to 2026-08-31 | Yes |
| Dx event list | 368 codes / 240 groups | `event_groups("dx")` (cell 8) | 368 / 240, 5 clubbed groups | Yes |
| HCP universe | `HCP_Universe` folder, 314,920 | `HCP_Universe_without_call_hcps` (cell 8) | 294,727 | No (doc, D5) |
| Cohorts | `cohorts/claims/cohorts.parquet` | Cell 7 | 28 cohorts, 0 date mismatches | Yes |

## 6. Fill rate summary

| Sub-family | # features | All null | Constant | > 99.5% zero | Median % non-zero (c28) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| First Occurrence | 239 values + 96 flags | 0 | 0 | 0 | 12.2 (values) / 46.8 (flags) | 89 drift (59 flags, 30 values) |
| Recency | 240 + 20 | 0 | 0 | 26 | 4.1 (min time) | - |
| Frequency A (counts) | 0 (not output) | - | - | - | - | - |
| Frequency B (lags) | 0 (dropped, `NUM_OF_PATIENTS` kept) | - | - | - | - | - |
| Frequency C (log-ratio) | 480 | 0 | 0 | 61 | 4.0 | 1 drift |
| Frequency D (unique patients) | 720 | 0 | 0 | 158 | 2.7 | 4 drift |
| Hospitalization | 9 | 0 | 0 | 0 | 78.1 | - |

## 7. NBA 3.0 vs NBA 3.1 feature map

| NBA 3.0 feature | In 752? (SHAP rank, % SHAP) | NBA 3.1 feature | Status (preserved / replaced / dropped / new) | Reason |
| --- | --- | --- | --- | --- |
| | | | | |

Summary: 30 DX + DX-hosp features in the 752 (1.34% SHAP): 13 preserved, 17 replaced, 0 dropped, 0 skipped; all 30 mapped 3.1 columns exist (Q10). New in 3.1: FO `_FIRST_CLAIM_BEFORE_WINDOW` flags (96), 5 clubbed retinopathy / bypass-graft groups.

## 8. HCP trace (step-by-step recompute)

Cases (c28, plus one training cohort):

1. High volume (many basket DX claims in 12M).
2. Low volume, claim on a window edge (last day of end month / 1st of next month).
3. In universe, no DX claims.
4. Capped FO event (flag = 1) and an uncapped one.
5. Hospitalized patient (row in `dx_hosp`).
6. Clubbed group (2 or more ICD-10 codes in one `EVENT_GROUP`), training cohort (e.g. c5).

| Step | What | Value |
| --- | --- | --- |
| 1 | `PROVIDER_ID` in universe | |
| 2 | Raw rows in input (`dx_full_history` / `dx_12m` / `dx_hosp`), all dates | |
| 3 | After basket filter + `EVENT_GROUP` clubbing | |
| 4 | After dedup | |
| 5 | Inside the cohort window | |
| 6 | Aggregate (min / max date, claims per lag, distinct patients, hosp patients) | |
| 7 | Derived value (`EVENT_TIME`, cap + flag, log-ratio) | |
| 8 | Final value in output | |
| 9 | Match (step 7 = step 8) | |

**Results.**

Inputs are already basket-filtered and clubbed (steps 2 = 3): every traced row maps to an `EVENT_GROUP`, 0 unmapped. Dedup: 0 duplicate (`CLAIM_ID`, `PATIENT_ID`, `SVC_DT`, code) rows and 0 null `CLAIM_ID` for these HCPs. Hospitalization recompute: T = all `dx_12m` rows in the last n months, H = `dx_hosp` rows, % = H / T (null when T = 0), hosp patients = distinct `dx_hosp` patients in months whose last day is within w days of the end day.

| Case | PROVIDER_ID | Cohort | `dx_full_history` rows | `dx_12m` rows | `dx_hosp` rows | Non-null values expected | Values checked | Mismatch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 high volume (p90, 2,756 claims in 360 d) | 10002309 | c28 | 5,632 | 5,060 | 691 | 480 | 1,798 | 0 |
| 2 window edge (claims on 2026-07-31 and 2026-08-01) | 12053196 | c27 | 85 | 30 | 8 | 64 | 1,798 | 0 |
| 3a no DX claims | 0 | c28 | 0 | 0 | 0 | 0 | 0 rows in all 4 outputs | - |
| 3b no DX claims | 10005594 | c28 | 0 | 0 | 0 | 0 | 0 rows in all 4 outputs | - |
| 4 capped + raw FO | 10001772 | c28 | 6,152 | 3,358 | 669 | 398 | 1,798 | 0 |
| 5 hospitalized | 10000034 | c28 | 698 | 693 | 536 | 200 | 1,798 | 0 |
| 6 clubbed group, training | 10000072 | c5 | 4,823 | 3,711 | 1,839 | 382 | 1,798 | 0 |

| Case / event | Steps (input -> window -> aggregate) | FO value / flag | `MIN_EVENT_TIME` | Patients 90 / 360 d | `LOGRATIO` 3M | Match |
| --- | --- | --- | --- | --- | --- | --- |
| 1 PROTEINURIA_UNSPECIFIED (c28) | `R80.9`; 43 rows all history, first 2024-03-14; 17 in window, 12 patients, last 2026-08-14 | 365 / 1 (CAP) | 17 | 5 / 12 | 0.3727 | Yes |
| 2 T2D without complications (c27, window 2025-08-01..2026-07-31) | `E11.9`; 51 rows, first 2021-11-18; 5 in window incl. 2026-07-31; the 2026-08-01 claim and 6 later rows are excluded | - (DROP) | 0 | 1 / 2 | 1.0986 | Yes |
| 4 CKD stage 3a (c28) | `N18.31`; 6 rows, first 2023-01-27; 2 in window, last 2026-05-06 | 365 / 1 (CAP) | 117 | null / 2 | -0.3677 | Yes |
| 4 Secondary sideroblastic anemia (c28) | `D64.1`; 2 rows, first 2025-10-20 | 315 (KEEP, raw) | 314 | null / 1 | -0.3677 | Yes |
| 6 T2D retinopathy group (c5, window 2023-10-01..2024-09-30) | 12 different codes clubbed; 38 rows, first 2021-02-08; 6 in window, 3 patients; 10 rows after the window excluded | 365 / 1 (CAP) | 26 | 2 / 3 | 0.2113 | Yes |

| Hospitalization (c28) | Hosp claims 1 / 6 / 12M | % hospitalized 1 / 6 / 12M | Hosp patients 30 / 180 / 360 d | Match |
| --- | --- | --- | --- | --- |
| 5 (10000034) | 11 / 126 / 268 | 0.524 / 0.640 / 0.747 | 1 / 4 / 6 | Yes |
| 1 (10002309) | 34 / 245 / 436 | 0.110 / 0.154 / 0.158 | 7 / 43 / 60 | Yes |

Totals: case 1 `TOTAL_EVENTS_TIME_360_DAYS_DX` 2,756, `UNIQUE_EVENTS_TIME_360_DAYS_DX` 59, `TOTAL_EVENTS_TIME_30_DAYS_DX` 309; case 2: 6 / 2 / 4 (30 d includes the 2026-07-31 claim). All match.

## 8b. Changes since QC (23 Nov 2026, code only, not re-run)

Same changes as in RX QC section 8b: config path (F1), `%run` targets repointed to `_sa`, `PROVIDER_ID '0'` filtered from the universe (DX has no rows for `'0'`, so no DX change), and the L4 frequency fix in `build_frequency`. Job `291453576693992` must be repointed to the `_sa` notebooks before the re-run.

| L4 in DX (current output) | Rows | HCPs | Rows with any non-zero value |
| --- | --- | --- | --- |
| FREQ rows with an FO row | 7,969,490 | 291,256 | 7,838,670 |
| Future-only (first DX claim in full history after the cohort's last day) | 175,534 | 16,050 | 0 |
| No FO row but earlier claims (legitimate) | 18,404 | 3,023 | 12,613 |

The fix removes 203,167 rows (the 175,534 future-only rows + 25,657 rows with an FO row but no `dx_12m` claim up to the cohort end + 1,976 other rows without an FO row), all with 0 non-zero values. Their FREQ features become null after the join, as for HCPs with no claims.

| D7 | L4 also in DX: 175,534 future-only FREQ rows (above) | fix | Fixed in helper 23 Nov 2026; re-run pending | FIXED in code |

## 9. Findings and actions

| # | Finding | Severity (blocker / fix / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| D1 | Inputs in `dev_pipeline` were rewritten (2026-11-04 / 06) after the DX run (2026-11-03). Reconciled current inputs (universe-joined) vs outputs for c1, c14, c28: 12M claims (c28 370,040,683), HCP x event pairs (9,897,598), FO HCP x event pairs (17,642,679) and 12M hosp claims (171,804,054) are identical in all 3 cohorts, so the inputs did not change for DX. The config-path text (`ops_pipeline`) stays under D5 | fix | No re-run needed | CLOSED 23 Nov 2026 |
| D2 | Universe contains `PROVIDER_ID = '0'` (placeholder, C1 / C2 flags = 1). It has 0 rows in all 3 DX inputs and 0 rows in all DX, PX and LAB outputs, so no DX impact. It does have 28 rows in each RX output and in `claims_addon_patient_features`: in c28 it carries 617,258 RX claims in 360 d (largest HCP; p99 = 11,233), i.e. unattributed prescriber claims | note (DX) | Closed for DX; moved to RX as F10 (remove `'0'` from the universe before modelling) | CLOSED 23 Nov 2026 |
| D3 | 3.1 hosp features cover more HCPs than 3.0 (12M hosp claims > 0: 246,964 vs 191,831; 3.0 hosp table has 220,994 universe HCPs). Where both > 0, Spearman 0.98 | note | Confirm the 3.0 hosp HCP restriction was not intended for 3.1 | OPEN |
| D4 | FO definition changed: 3.0 = first claim inside the 12M window (max 365); 3.1 = full history with KEEP raw / CAP + flag. Low 3.0 vs 3.1 FO correlation (0.24-0.60) is expected | note | Modelling aware; no code change | OPEN |
| D5 | Docs: readiness universe 314,920 (actual 294,727); readiness lists FREQ lags 1-12M (none output); readiness FO rule names only the 34 RX censored events (DX drops 1); no-event values not documented | doc | Update readiness / skill | OPEN |
| D6 | Train-vs-holdout change > 5 points for 89 FO features (mostly `_FIRST_CLAIM_BEFORE_WINDOW` flags) and 245 sparse features (< 0.5% non-zero) | note | Feature-selection / drift review | OPEN |

## 10. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 13 / 14 (Q14 FAIL on docs) |
| QC by / date | Genie Code for wenjie.chen@bayer.com / 23 Nov 2026 |
| Reviewed by / date | |
| Next | 03 PX |

## Appendix A. Fill rate per feature

_Full table (or path to the saved CSV)._
