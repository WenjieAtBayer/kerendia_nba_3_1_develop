# QC 05: Additional (add-on) patient features, NBA 3.1

**QC status:** DONE, 23 Nov 2026 (5 of 5). 12 / 14 checks passed; Q7 FAIL (eligible definition differs from recommendations, A3), Q14 FAIL (docs)  
**Verdict:** PASS with actions. Code does what it says: 200 / 200 traced values match an independent pandas recompute, 24 invariants 0 violations, no future data used (truncation test). Actions: A1 Rx class names, A3 eligible definition, A4 `PROVIDER_ID='0'`, docs  
**QC run:** 23 Nov 2026, serverless, read-only QC session. Output Delta v2 from job `291453576693992`, run `118343356232506` (2026-11-03). Notebook not re-run

How to use: fill section 1 and 2 first, record numbers in section 3, then sections 4 to 9. A check is closed only with evidence (number + cell / query). Do not re-run the feature notebook unless agreed (it overwrites the outputs). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `03_patient_features/Final Notebooks/01_Additional_Patient_Features` (12 cells) |
| Helpers (`%run`) | Confirmed cells 2-5: `00_connection` (`wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline`), `00_event_list_config`, `00_cohort_generation`, `00_Patient_Feature_Helpers_31` (all 3 from `sehar.aejaz.ext@bayer.com/kerendia_nba_3_1_develop`; same chain as RX / DX / PX / LAB). Notebook id 3107347226129935 |
| Rule files | `Strategy and Execution Markdowns/02_Patient_Features_Additional_Feature_Recommendations.md` (section 2 new features), `03_Patient_Features_AI_Readiness_Plan.md` (section 7 add-on row), `01_Patient_Features_Strategy_File.md`; skill `patient_features_skills/SKILL.md` section 13 |
| Inputs | `rx_all` (paid, `CLAIM_STATUS = 'S'`), `dx_full_history`, `lab`, `px_all` (CPT 82043 / 82044) |
| Code lists | Rx / Dx / Px / Lab event lists in `<V31>/feature_selection/`; Rx classes mapped by product name (`rx_class_groups`). Known gaps (notebook header): `E87.5` not in Dx list, Lokelma / Veltassa not in Rx list (binder stem skipped), CPT 82044 not in Px list |
| Output | `<V31>/notebook_output/patient_features/addon/claims_addon_patient_features` (grain `HCP_COHORT_ID`, partitioned by `COHORT`) |
| Feature groups | 13.1 untreated eligible pool; 13.2 90-day triggers (new DKD Dx, new SGLT2 start, new albuminuria test); 13.3 HF with LVEF >= 40% proxy; 13.4 potassium barrier; 13.5 MRA switch |
| Universe | `<V31>/HCP_Universe_without_call_hcps` (294,727). Patient status uses claims from any provider; only universe HCPs get a panel |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28 (28-bit cohort mask) |
| Expected grain | One row per `HCP_COHORT_ID` = universe x 28 |
| NBA 3.0 counterpart | None expected (all new in 3.1); earlier prototype `29_patient_features_v31_quick_wins` (79 features) |
| NBA 3.0 final model | `Final NBA 3.0 Modeling Features.xlsx`: confirm no add-on concept is already in the 752 (e.g. MRA features, rule 13.5) |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` vs universe; rows = HCPs x 28; duplicate `HCP_COHORT_ID`; `left_anti` vs universe; HCPs with panel = 0 | Output HCPs within universe, 0 duplicates, row count explained | PASS (A2) |
| Q2 | Right cohorts | `cohorts/claims` loaded; offset 0; bit i of the mask = cohort ci; output `COHORT` = c1..c28 | 0 mismatches | PASS |
| Q3 | Windows and leakage | Lookback window per building block; 90-day trigger window ends at lookback end; washout / "new" logic uses only history before the window; no claim after the last included day | No future claim contributes | PASS |
| Q4 | Data sources vs readiness | Inputs and filters (paid Rx, CPT codes) vs recommendations file; `%run` targets; no 3.0 volume writes | Same sources, differences explained (section 5) | PASS |
| Q5 | Code lists | Each building block's codes / classes vs recommendations file; `rx_class_groups` mapping printed; the 3 known gaps confirmed and their impact noted | Every block's code list documented | PASS (A1) |
| Q6 | All features made | Columns vs section 13 table (NUM + PCT per stem, ratios); types | 0 missing, 0 unexpected | PASS |
| Q7 | Business rules | Section 4 | Every rule matches or difference agreed | FAIL (A3), fixed in code 23 Nov 2026, re-run pending |
| Q8 | Fill rate | % null, % zero, % non-zero, min / max; all cohorts, per split, c28; nulls from denominator 0 reported apart | No unexpected nulls; flags raised | PASS |
| Q9 | NBA 3.0 752 coverage | Check the 752 for overlapping concepts | Overlaps listed, or none | PASS |
| Q10 | Preserved vs new | Section 7 | Every feature labelled (expected: all new) | PASS |
| Q11 | HCP trace | Section 8, at least 5 HCPs, patient-level recompute | Output = recompute for every value | PASS (200 / 200) |
| Q12 | Invariants | `NUM` <= panel; `PCT` in [0, 1]; `PCT` / `RATIO` null exactly when denominator = 0; subset rules (untreated eligible <= eligible; stopped MRA <= MRA patients; hyperkalemia DKD <= DKD); counts >= 0 | 0 violations | PASS |
| Q13 | Cross-notebook consistency | Panel size and key counts vs 01 RX / 02 DX / 04 LAB outputs for the same HCP x cohort (e.g. SGLT2 patients vs RX `NUM_OF_PATIENTS`) | Differences explained (any-provider status, paid filter) | PASS |
| Q14 | Reproducibility and docs | Full-universe run, run id; header (incl. 300-HCP c14 validation) / recommendations / skill match | No stale text | FAIL (docs) |

## 3. Evidence log

| # | Result (numbers) | Where (cell / query) | Notes |
| --- | --- | --- | --- |
| Q1 | 8,095,859 rows, 294,550 HCPs (of 294,727), 0 duplicate `HCP_COHORT_ID`, 0 outside universe. Rows per cohort 280,320 (c1) to 293,738 (c28): only HCP x cohorts with panel > 0 are written (cell 9 `filter(PANEL > 0)`), not universe x 28. So "panel = 0, all `PCT` null" rows do not exist; 177 universe HCPs never get a row. `PROVIDER_ID = '0'` has 28 rows (as RX F10) | QC session; cell 9 | Row count explained by design; see A2 |
| Q2 | 28 cohorts c1-c28; 28 `COHORT` x `LOOKBACK_END_DATE` pairs, 0 mismatches vs `cohorts.parquet`. Cell 7 asserts claims / offset 0 / c1..c28 / c1 = 2023-06-01..2024-05-01 | QC session; cell 7 | |
| Q3 | Code review (cell 8): events capped at the c28 last day; every window ends at the cohort's last day (LB, 180 d, 90 d, washout = 365 d before the 90 d, "before 90 d", ever <= last day, latest lab in lookback); MRA current / stopped use fills with date <= last day (fill end may run past it, but is known at fill time); panel months within lookback; HCP credit within 90 d / lookback. Truncation test: for 3 HCP x cohorts (10004389 c14, 10000066 c20, 10075958 c27) dropping all claims after the cohort's last day (48,356 / 26,701 / 3,415 rows) gives the same values, and they match the output (0 mismatches) | Cell 8; QC session | No future value. Only HCP x cohorts with panel > 0 get a row (A2); panel uses only lookback claims, so row presence does not depend on the future |
| Q4 | Inputs from `INPUT_PATHS_31` (cell 6): `rx_all`, `dx_full_history`, `lab`, `px_all`; patient status from all providers (cell 10 comment + code: no universe filter on inputs), universe filter on panel and credited claims (cell 9). Paid filter `CLAIM_STATUS = 'S'` on Rx blocks and Rx panel. Output only in `<V31>/.../addon/` (+ `_test_sample_1000/`); no 3.0 writes. Output Delta v2, 2026-11-03, job `291453576693992`, run `118343356232506`. All 4 inputs rewritten 2026-11-06 (job `665032125276460`) after the run (as RX F2) | Cells 6, 9, 10; Delta history | `INPUT_PATHS_31` text points to `ops_pipeline` (RX F1); data read from `dev_pipeline` for QC |
| Q5 | Rx classes recomputed with the cell 8 regexes on the 258 `EVENT_NAME`s in `rx_all`: ACEARB 35, SGLT2 18, GLP1 14, MRA 6, KER 1, LOOP 5, KBINDER 0 (binder stem skipped, as header says). Not matched: ACE / ARB brands `BENICAR`, `BENICAR HCT`, `COZAAR`, `LOTREL`, `QBRELIS`, `ZESTRIL` (48,384 paid-claim patients; 13,346 with no mapped ACE / ARB claim); GLP-1 `EXENATIDE` (1,201 patients); loop `ETHACRYNIC ACID` (16,201). `ENTRESTO` / `SACUBITRIL/VALSARTAN` excluded by design; `TEKTURNA` (aliskiren) correctly not ACE / ARB. Dx blocks: T2D `E11%`, DKD `E11.21/22/29`, CKD N18.x + I12.9 / I13.0 / I13.10 + DKD codes + `E08.21`, ESRD, `R80%`, HF `I50.2/3/4%`, `E87.5`. Lab: UACR / GFR by `TEST_TYPE`, K by LOINC `2823-3` / `6298-4`, plausibility ranges. Px: CPT 82043 / 82044, `echo_tests` | Cell 8; QC session | Mapping recomputed from input names, not the notebook's printed list (run output not stored). Dx / lab / Px code presence still to check (A1) |
| Q6 | 40 features (bigint NUM / panel, double PCT / RATIO) = notebook header table: 13.1 18 (8 NUM + PCT stems + `PCT_OF_DIABETIC_CKD_..._UNTREATED_ELIGIBLE` + `RATIO_KERENDIA_TREATED_TO_ELIGIBLE`), 13.2 6, 13.3 8, 13.4 2 (binder stem not built), 13.5 5, panel 1; + keys `PROVIDER_ID`, `COHORT`, `LOOKBACK_END_DATE`, `HCP_COHORT_ID`. 0 missing, 0 unexpected. `THE_HCP_PRESCRIBED_WITH_STEROIDAL_MRA_IN_LAST_365_DAYS_RX` not built (3.1 removal note, cell 9) | Cell 9; QC session | |
| Q7 | Section 4 filled. One rule differs: recommendations 2.1 define eligible as "DKD and on ACE / ARB **or Kerendia**"; notebook eligible = DKD and ACE / ARB in last 180 d only (A3). Other small differences: days supply <= 0 also set to 30; albuminuria test uses 82043 + 82044 (recommendations 2.0 lists 82043 only, 2.2 lists both) | Cell 8; recommendations 2.0-2.2 | A3 to agree or fix |
| Q8 | 0 all-null, 0 constant, 0 near-empty. Nulls only where the denominator can be 0: untreated / DKD and hyperkalemia / DKD 4.28% (DKD = 0), Kerendia ratio 8.20% (eligible = 0), MRA stopped % 8.96% (no MRA patients); panel-based `PCT` never null (A2). 7 features change > 5 points train to holdout, all rising: eligible on Kerendia (N, P) +6.0, Kerendia ratio +6.2, hyperkalemia (N, P) +6.0 / +6.1, untreated + UACR >= 30 (N, P) +5.1 (Kerendia uptake, more lab data). Panel c28 median 501, p90 1,157, p99 2,156; max 564,268 = `PROVIDER_ID='0'` (A4) | QC session | Section 6. c28 non-zero vs recommendations (3.0 I01): UACR variants 48% / 45% vs 60% / 57%; eligible on Kerendia 30% vs 48% (partly A3); new SGLT2 68% vs 74%; new albuminuria test 54% vs 62%; DKD 96% vs 98% |
| Q9 | No add-on feature exists in the 752. Closest 3.0 concepts: `TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH` (19), `RUNNING_TOTAL_PATIENTS_START_SGLT2` (145); Kerendia patients 90 / 180 / 360 d (52, 143, 215); `FREQ_ALBUMIN__URINE_..._PX` (20), `UACR_LAB_DATA_TIME_MIN` (331); systolic / combined HF Dx frequency (136, 162, 179); `PCT_TOTAL_RX_CLAIMS_MRA_30_DAYS_SUPPLY_IN_LAST_12_MONTH` (120); `TOTAL_HCP_NBRX_CLAIMS_INDICATION_GROUP_T2D_AND_CKD_AND_CVD_IN_LAST_12_MONTH` (11). Nothing for potassium / hyperkalemia, new DKD Dx or panel size | `xl` keyword search | Keyword search, so the list is indicative |
| Q10 | All 40 new (section 7); none replaces a 3.0 feature | Section 7 | |
| Q11 | 5 HCP x cohorts with rows + 1 HCP without: 40 values each recomputed in pandas from patient-level claims of all providers (4,172 patients; 155,203 Dx, 81,901 paid class Rx, 18,321 lab, 2,030 Px rows): 200 checked, 0 mismatches. HCP without panel (10037219) has no row | QC session | The recompute is my own code written from the section 13 definitions in cell 8 and the recommendations, so it checks the implementation, not whether the definitions are right |
| Q12 | 24 checks, 0 violations: panel > 0; NUM >= 0 and <= panel; PCT / RATIO in [0, 1]; PCT = NUM / panel exactly; panel-stem PCT never null; untreated <= eligible <= DKD; UACR <= untreated; UACR + eGFR <= UACR; eligible on Kerendia <= eligible; untreated + on Kerendia <= eligible; ACE-only + SGLT2 / GLP-1-only <= DKD; ACE-only <= untreated; each HFpEF sub-stem <= HFpEF; hyperkalemia <= DKD; the 3 DKD / eligible ratios equal NUM / NUM and are null exactly when the denominator is 0; MRA stopped % not null when MRA counts > 0; MRA current + stopped (DKD) <= DKD | QC session | "Stopped <= MRA patients" covered by the stopped % being in [0, 1] (MRA patients not output) |
| Q13 | LAB vs add-on, all 28 cohorts: every LAB HCP x cohort with eGFR / UACR patients has an add-on row; 0 cases of LAB 360 d eGFR or UACR patients > panel (lab claims are in the panel). c28 Spearman LAB eGFR patients vs panel 0.52 (panel also counts Rx / Dx patients) | QC session | Not compared with RX / DX outputs (RX counts all claim statuses, panel paid only) |
| Q14 | Full-universe run (294,550 HCPs), `_tmp` removed (`addon/` has only the output and `_test_sample_1000/`). Notebook header matches the code. Docs stale: recommendations 2.1 say the ACE-only and SGLT2 / GLP-1-only stems are "not built yet" (they are built); eligible definition differs (A3); recommendations 2.0 list Rx classes from mapping v4 (notebook maps by product name, header says so); null policy does not say panel-0 rows are not written (A2). Header gap "CPT 82044 not in Px list" not re-checked. 300-HCP c14 validation in the header not re-run; Q11 case 6 (c14) independently matches | Recommendations file id 3107347226129942 lines 1-183; cell 1 | 3 workspace files share this recommendations path (ids 3065782460312127, 3107347226129942, 3794969181677177); read the latest edited. Sections 2.3-2.5 beyond line 183 not read |

## 4. Business rules (recommendations / readiness vs notebook)

| Rule | Recommendations / readiness says | Notebook does (cell) | Match |
| --- | --- | --- | --- |
| Patient status | Built from claims by any provider, not only universe HCPs | `build_block_events` on unfiltered inputs (cells 8, 10) | Yes |
| HCP panel | Distinct patients with any paid Rx, Dx, lab or CPT 82043 / 82044 claim from the HCP in the lookback; universe HCPs only | `_pm` union of paid Rx, Dx, lab, Px 82043 / 82044, `left_semi` universe; month mask within lookback months (cell 9) | Yes |
| Roll-up | `NUM_OF_PATIENTS_{stem}`, `PCT_OF_PATIENTS_{stem}` = NUM / panel; `PCT` / `RATIO` null when denominator = 0 | `pct()` = null when den 0; rows with panel 0 dropped, so panel-denominator `PCT` is never null; DCKD / ELIG / MRA denominators can be 0 | Yes (A2) |
| 13.1 Untreated eligible | _definition (T2D + CKD, no Kerendia, ...)_ | DCKD = T2D and (CKD or DKD) and not ESRD, all in lookback; ELIG = DCKD + ACE / ARB fill in last 180 d; untreated = ELIG + never Kerendia up to last day; + latest UACR >= 30; + latest eGFR >= 25; ACE-only = DCKD + ACE / ARB, no SGLT2 / GLP-1 (180 d), never Kerendia; SGLT2 / GLP-1-only = no ACE / ARB | Recorded |
| 13.2 Triggers | 90-day window; new = no earlier claim (_washout length_); credited to the HCP on the claim | 90 d = [last day - 89, last day]. New DKD = no DKD code ever before the 90 d (full history); new SGLT2 / albuminuria test = none in 365 d washout before the 90 d. Credit: HCP has a claim of that block for the patient in the 90 d | Recorded; DKD uses full history, others 365 d |
| 13.3 HF LVEF >= 40% proxy | _definition_ | HFpEF = `I50.3%` and no `I50.2%` / `I50.4%` in lookback; + echo in lookback; + loop in 180 d and no MRA / Kerendia in 180 d; + never Kerendia | Recorded |
| 13.4 Potassium barrier | Potassium > 5.0 mEq/L from lab (no `E87.5`); binder stem only if Lokelma / Veltassa in Rx list | DCKD and (`E87.5` in lookback or latest K > 5.0); binder stem not built (0 binder names) | Yes |
| 13.5 MRA switch | Current / stopped MRA with T2D + CKD; % of HCP's MRA patients who stopped; credited to the HCP on the claim | Last fill end (any prescriber, up to last day; days supply null / <= 0 / > 180 -> 30). Current: last end >= last day - 30; stopped: last end + 60 < last day. Credit: HCP's own paid MRA claim in lookback. `PCT_..._STOPPED` denominator = HCP's MRA patients (all, not DCKD) | Recorded |
| Cohort mask | 28-bit mask, bit i = cohort ci, combined with AND / OR / NOT | `_mask`, `derive_patient_stems` (cell 8) | Yes |
| Output grain | One row per `HCP_COHORT_ID`, partitioned by `COHORT` | 0 duplicates; only panel > 0 | Yes (A2) |

## 5. Data sources (recommendations / readiness vs notebook)

| Source | Expected | Notebook uses (cell) | Rows / date range found | Match |
| --- | --- | --- | --- | --- |
| `rx_all` | Paid Rx (`CLAIM_STATUS = 'S'`) | `INPUT_PATHS_31["rx_all"]`, filter `'S'` (cells 8, 10) | 4,025,280,239 rows, 2021-01-02 to 2026-08-31 (RX QC) | Yes |
| `dx_full_history` | Dx status / triggers | `INPUT_PATHS_31["dx_full_history"]` | 1,931,447,787, 2021-01-02 to 2026-08-31 (DX QC) | Yes |
| `lab` | eGFR, UACR, potassium | `INPUT_PATHS_31["lab"]`, uses `MEDIAN_TEST_RESULT` | 388,873,166, 2021-07-01 to 2026-08-31 (LAB QC) | Yes |
| `px_all` | Albuminuria tests (CPT 82043 / 82044) | `INPUT_PATHS_31["px_all"]`, + `echo_tests` | 673,064,078, 2021-01-02 to 2026-08-31 (PX QC) | Yes |
| HCP universe | `HCP_Universe` folder | `HCP_Universe_without_call_hcps` (cell 7) | 294,727 | Yes |
| Cohorts | `cohorts/claims/cohorts.parquet` | `CohortGenerator("claims")` (cell 7) | 28 | Yes |

## 6. Fill rate summary

| Group | # features | All null | Constant | > 99.5% zero | Median % non-zero (c28) | Flags |
| --- | --- | --- | --- | --- | --- | --- |
| Panel | 1 | 0 | 0 | 0 | 100% | max 564,268 = `PROVIDER_ID='0'` (A4) |
| 13.1 Untreated eligible | 18 | 0 | 0 | 0 | 83.3% | UACR variants 48% / 45%; eligible on Kerendia 30%; 5 features drift > 5 pts (UACR untreated N / P, eligible on Kerendia N / P, Kerendia ratio) |
| 13.2 Triggers | 6 | 0 | 0 | 0 | 53.9% | new DKD 33%, new SGLT2 68%, new albuminuria test 54% |
| 13.3 HF proxy | 8 | 0 | 0 | 0 | 85.0% | |
| 13.4 Potassium | 2 | 0 | 0 | 0 | 29.7% | drift +6.0 / +6.1 pts; binder stem not built |
| 13.5 MRA switch | 5 | 0 | 0 | 0 | 38.1% | stopped % non-zero for 87% (c28) / 85% (all cohorts) of HCPs with MRA patients |

## 7. Feature map (3.0 overlap, new features)

| NBA 3.1 feature | Group | Closest NBA 3.0 feature (752 rank) | Status (new / replaces) | Note |
| --- | --- | --- | --- | --- |
| 8 panel stems (DKD, untreated, + UACR, + UACR + eGFR, eligible, eligible on Kerendia, ACE-only, SGLT2 / GLP-1-only) x NUM / PCT + untreated / DKD + Kerendia ratio (18) | 13.1 | Kerendia patients 90 / 180 / 360 d (52, 143, 215); T2D + CKD + CVD NBRx (11) | new | Patient-level across providers; no 3.0 equivalent |
| New DKD Dx, new SGLT2 start, new albuminuria test x NUM / PCT (6) | 13.2 | SGLT2 starts 6M (19), running (145); albumin-urine Px frequency (20) | new | 3.0 starts are claim-based without 365 d washout |
| HFpEF proxy, + echo, + loop no MRA, never Kerendia x NUM / PCT (8) | 13.3 | HF Dx frequency (136, 162, 179) | new | |
| DKD with hyperkalemia NUM / PCT (2) | 13.4 | none | new | |
| MRA current / stopped with DKD x NUM / PCT + stopped % (5) | 13.5 | MRA 30-day-supply share (120) | new | |
| Panel size (1) | Panel | none | new | |

## 8. HCP trace (step-by-step recompute)

Cases (c28, plus one training cohort):

1. Large panel with untreated eligible patients.
2. HCP with a new-SGLT2 or new-DKD trigger inside the 90 days.
3. HCP with panel = 0 (all `PCT` null).
4. HCP with stopped-MRA patients.
5. HCP with a hyperkalemia (potassium > 5.0) DKD patient.
6. Case 1 in a training cohort (e.g. c14, the cohort of the 300-HCP validation).

| Step | What | Value |
| --- | --- | --- |
| 1 | `PROVIDER_ID` in universe; panel patients | |
| 2 | Per patient: raw claims (Rx / Dx / Lab / Px), any provider | |
| 3 | Per patient: building-block status in the cohort (T2D, CKD, Kerendia, SGLT2, MRA, ...) | |
| 4 | Per patient: feature status (eligible, untreated, trigger, stopped) | |
| 5 | HCP roll-up: NUM per stem, panel | |
| 6 | Derived: PCT, RATIO | |
| 7 | Final value in output | |
| 8 | Match (step 6 = step 7) | |

**Results.**

| Case | PROVIDER_ID | Cohort | Panel | Patients traced | Stems traced |
| --- | --- | --- | --- | --- | --- |
| 1 untreated eligible + UACR + on Kerendia | 10004389 | c28 | 117 | all patients the HCP ever had (4,172 over cases 1, 2, 4, 5) | 40 values, 0 mismatch |
| 2 all 3 triggers | 10075958 | c28 | 129 | as above | 40, 0 mismatch |
| 3 no panel | 10037219 | all | 0 | 0 | no row (A2) |
| 4 stopped MRA (stopped % in (0, 1)) | 10000066 | c28 | 114 | as above | 40, 0 mismatch |
| 5 hyperkalemia DKD + HFpEF | 10010463 | c28 | 49 | as above | 40, 0 mismatch |
| 6 case 1 in training | 10004389 | c14 | 376 | as above | 40, 0 mismatch |

| Patient set (recompute = output) | 1 (c28) | 2 | 4 | 5 | 6 (c14) |
| --- | --- | --- | --- | --- | --- |
| Panel | 117 | 129 | 114 | 49 | 376 |
| Diabetic CKD | 51 | 26 | 28 | 2 | 27 |
| Eligible / untreated | 23 / 22 | 20 / 19 | 13 / 12 | 1 / 1 | 11 / 11 |
| Untreated + UACR >= 30 | 2 | 2 | 0 | 0 | 2 |
| New DKD / SGLT2 / albuminuria test | 1 / 0 / 0 | 4 / 4 / 7 | 0 / 4 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| HFpEF proxy | 16 | 5 | 7 | 1 | 10 |
| DKD with hyperkalemia | 0 | 0 | 2 | 1 | 0 |
| HCP MRA patients / stopped / stopped with DKD | 5 / 1 / 0 | 3 / 1 / 0 | 10 / 6 / 2 | 0 / 0 / 0 | 23 / 8 / 1 |

Leakage test (Q3): 10004389 c14, 10000066 c20, 10075958 c27 recomputed after dropping every claim after the cohort's last day: identical values, 0 mismatches with the output.

## 8b. Changes since QC (23 Nov 2026, code only, not re-run)

| Item | Change in `01_Additional_Patient_Features` | Check done |
| --- | --- | --- |
| A1 | Cell 8 `rx_class_groups`: ACEARB adds `BENICAR`, `COZAAR`, `LOTREL`, `QBRELIS`, `ZESTRIL`; GLP1 adds `EXENATIDE`; LOOP adds `ETHACRYNIC` | New regexes run on the 258 `rx_all` names: ACEARB 35 -> 41 (+ `BENICAR`, `BENICAR HCT`, `COZAAR`, `LOTREL`, `QBRELIS`, `ZESTRIL`), GLP1 14 -> 15 (+ `EXENATIDE`), LOOP 5 -> 6 (+ `ETHACRYNIC ACID`); 0 names removed; 0 overlap with SGLT2 / MRA / KER |
| A3 | Cell 8 `derive_patient_stems`: eligible = DKD and (ACE / ARB in last 180 d **or** Kerendia in last 180 d), as in recommendations 2.1. Untreated eligible is still DKD + ACE / ARB + never Kerendia (Kerendia patients cannot be untreated, so it does not change) | Code read; `KER_R180` mask exists (`"KER": ["LB", "R180", "EVER"]`). Expected to change eligible, eligible on Kerendia and the Kerendia ratio; other stems that reference `elig` not re-read. Effect size not measured; re-check Q12 subset rules on the re-run |
| A4 | Cell 7: universe `.filter(PROVIDER_ID != '0')` (panel and credited claims only; patient status still uses claims from all providers) | grep: filter present |
| F1 / `%run` | `%run` targets repointed to the `_sa` config, cohort and helper notebooks; config path to `dev_pipeline` | grep: 0 references to the old folder |

Job `291453576693992` must be repointed to the `_sa` notebooks before the re-run. After the re-run, re-check Q8 (fill rates) and Q11 (trace) with the new eligible rule and class lists.

## 9. Findings and actions

| # | Finding | Severity (blocker / fix / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| A1 | `rx_class_groups` regexes miss Rx names in the 3.1 list: ACE / ARB brands `BENICAR`, `BENICAR HCT`, `COZAAR`, `LOTREL`, `QBRELIS`, `ZESTRIL` (48,384 paid patients, 13,346 with no other mapped ACE / ARB claim); GLP-1 `EXENATIDE` (1,201); loop `ETHACRYNIC ACID` (16,201). Effect: some patients not flagged ACE / ARB (eligible, untreated stems) or loop (HFpEF loop stem). Small vs 76.5M ACE / ARB patients | fix | Add the names to the class regexes; re-run | FIXED in code 23 Nov 2026 (section 8b); re-run pending |
| A2 | Output keeps only HCP x cohorts with panel > 0 (8,095,859 rows, not universe x 28); 177 universe HCPs never have a row. Panel-denominator `PCT` are therefore never null in the table; null appears only after the join to the universe. Readiness / template expect universe x 28 | note / doc | Confirm downstream fill (as LAB L4) and document | OPEN |
| A3 | Eligible differs from recommendations 2.1: notebook = DKD + ACE / ARB (180 d); recommendations = DKD + (ACE / ARB **or Kerendia**). Patients on Kerendia without ACE / ARB are left out of eligible, eligible-on-Kerendia and the Kerendia ratio; may explain part of the lower fill (30% vs 48%) | fix (or agree) | Decide the definition; update code or recommendations | FIXED in code 23 Nov 2026: code changed to the recommendations rule (section 8b); re-run pending |
| A4 | `PROVIDER_ID='0'` has a row in every cohort with panel up to 564,268 patients (largest by far; c28 p99 2,156) | fix | Drop `'0'` from the universe (with RX F10) | FIXED in code 23 Nov 2026 (section 8b); re-run pending |
| A5 | Docs stale: ACE-only / SGLT2-GLP-1-only listed as "not built yet"; panel-0 rows not written not stated; albuminuria test codes listed differently in 2.0 vs 2.2; 3 files share the recommendations path | doc | Update recommendations / readiness / skill section 13; keep one file | OPEN |

## 10. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 12 / 14 (Q7 FAIL: A3; Q14 FAIL: docs) |
| QC by / date | Genie Code for wenjie.chen@bayer.com / 23 Nov 2026 |
| Reviewed by / date | |
| Next | Patient features QC complete; work open items across claim types |

## Appendix A. Fill rate per feature

_Full table (or path to the saved CSV)._
