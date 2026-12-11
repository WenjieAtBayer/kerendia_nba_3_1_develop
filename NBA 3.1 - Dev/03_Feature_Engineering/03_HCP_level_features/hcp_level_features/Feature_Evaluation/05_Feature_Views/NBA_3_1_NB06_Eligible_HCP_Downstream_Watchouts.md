# NB06 Eligible HCP features: watch-outs for downstream notebooks

**Audience:** owners of the notebooks that read NB06 outputs and build the HCP-patient bridge there (readiness 6.1).  
**Notebook:** `hcp_level_features/06 Eligible HCP Claims Files/06_claim_eligible_hcp`  
**Outputs (run `full_2026_11_16`):** `<S>.full_2026_11_16_hcp_claim_eligible_patient_cohort` (key `NPI_NUMBER` x `COHORT_ID`, 8,085,306 rows, 226 columns) and `<S>.full_2026_11_16_hcp_provider_claim_eligible_patient_cohort` (key `PROVIDER_ID` x `COHORT_ID`, 8,086,528 rows).  
**Sources:** `hcp_level_features/06 Eligible HCP Claims Files/06_eligible_hcp_claims_features_qc.md` (QC 2026-11-27, findings F1-F9); in this folder: `NBA_3_1_Section6_Contender_View_Validation_QC.md` (V6, S2, S3) and `NBA_3_1_V2_Claim_Type_Plan_and_Progress.md` (V2 edits).  
`<S>` = `ph-com-ai-us-prod-catalog-2553213839599380.kerendia_nba_3_1`. Written 2026-12-04.

## 1. Blockers: do not use until resolved

| # | Watch-out | What it means downstream | Resolve by | Status |
| --- | --- | --- | --- | --- |
| W1 | **Stale eligibility input (F1, V6, S2).** NB06 reads `full_2026_11_16_pj_pat_sglt2_filter_m`, built before the C1 fix: mean `ELIGIBLE_PATIENT_FLAG` 0.7697 (77% of patient-months eligible) vs 18.5% with the current PJ06 code (5% sample). No per-indication flags. | Every eligible-based column will change: all `TOTAL_ELIGIBLE_*`, eligible `RUNNING_*`, stage `PCT_*` and `*_ELIGIBLE_PATIENTS_*` DM / HF columns. Only `TOTAL_RX_PATIENTS*`, `PCT_RX_PATIENTS_*` and `DIALYSIS_FLAG` are unaffected. Today eligible counts are non-zero on > 96% of HCP x cohorts; expect this to fall. Do not use these columns in feature selection, and do not tune bridge logic against current values. | PJ06 re-run with C1 / C11 (variant B, code ready, not run), then NB06 (and NB02, 24 more eligible columns) into a new run; re-run the NB06 QC Q3 / Q10 / Q7 | Resolved in `validation_2026_12_04` only (2026-12-04: eligible share 34.2% of patient-months vs 89.7% in `validation_2026_11_16_uc`; NB06 recompute 0 differences, 06 QC section 12). Open for the full run. NB02 re-run in the same validation run (8 eligible tested columns recompute exactly, 24 consistency checks 0 violations) |
| W2 | **Claim-type flags not yet in the pull (V2 edits, 2026-12-04).** NB06 cell 7 now expects `HAS_PD` / `HAS_RV` from the PJ03 Rx pull and stops if they are missing (unless the input is `Rx_01_new`). | NB06 will not run on `full_2026_11_16` as edited. Wait for the PJ03 re-run before scheduling downstream jobs. | PJ03 re-run (Step 4d H6) | Resolved in `validation_2026_12_04` (PJ03 writes `HAS_PD` / `HAS_RV` / `HAS_RJ`, 0 other types; NB06 ran). Open for the full run |

## 2. Grain and joins (relevant to the bridge)

| # | Watch-out | What to do downstream |
| --- | --- | --- |
| W3 | **Sparse grain (F9).** Rows exist only for NPIs with at least one eligible Rx patient-month from 2023-01 to the cohort month (278,033 NPIs in c1 to 294,535 in c28), not universe x 28. 36 pull NPIs never have an eligible patient-month. | Left-join from the HCP universe x cohort spine and zero-fill the count columns. Do not inner-join, or HCPs without eligible history drop out. Decide separately how to fill `PCT_` (NB06 uses 0.0). |
| W4 | **Rx-only HCP-patient link (F8, S3).** NB06 links a patient to an HCP only through the HCP's Rx claims (distinct NPI x patient x calendar month of `pull_rx_hcp`). Patients seen only on Dx or Lab claims are not counted. | If the downstream bridge uses Rx + Dx + Lab, its counts will not match NB06; do not reconcile one against the other without this difference in mind. NB06's NPI x patient x month grain (cell 15 `eligible_patient_months`) can be reused for the Rx part. |
| W5 | **A patient counts at every HCP who wrote for them that month** (follows from the grain in W4). | Never sum NB06 counts across HCPs to get patient totals (territory, region, national); this double-counts shared patients. Aggregate from the bridge at patient level instead. |
| W6 | **Patient tables are keyed by `PATIENT_ID` only (S3).** `pj_pat_sglt2_filter_m`, `pj_dm_hf_flags`, `pj_px`, `pj_pat_new_ckd_stage` have no HCP column. | The HCP link must come from the claims (bridge), as NB06 does from Rx. |
| W7 | **Two keys, two tables (F3).** NPI table is the clean one (0 duplicates, 0 null NPI). Provider table: 3,001 rows with null `PROVIDER_ID`, +1,222 rows vs the NPI table, 42 IDs outside `input_hcp_universe`, 310 universe IDs without a row (3.0 `kerendia_nba_3_0_npi_bhid_mapping`). | Prefer the NPI table and map once in the downstream notebook with the agreed mapping. If you use the provider table, drop null IDs and handle double-mapped NPIs explicitly. Apply the same mapping rule in all six HCP notebooks. |
| W8 | **`FIRST_DIALYSIS_DATE` in `pj_px` is STRING.** | Cast with `to_date` if the bridge uses it (all values cast cleanly in this run). |

## 3. Definitions that differ from what you might assume

| # | Watch-out | Detail |
| --- | --- | --- |
| W9 | **Windows are sums, not means (D1, F7).** | `_IN_LAST_N_MONTH` = sum of N monthly counts ending with the cohort month (3.0 used the mean of N+1). Same names as 3.0, different values: do not compare 3.0 and 3.1 window columns directly. |
| W10 | **History starts 2023-01-01.** | Counted claims start at `DATA_START_DATE`, `RUNNING_` included. 3.1 `RUNNING_` is lower than 3.0 (which started 2022-01); c1 has 17 months of history, c28 has 44, so `RUNNING_` grows with the cohort (F6). |
| W11 | **`PCT_` is 0.0 when the denominator is 0.** | Kept from 3.0. Readiness 5.3 asks for null in new Track C features, so new downstream views must not copy this rule blindly. |
| W12 | **Rejected-only claims are counted (F2).** | 3.37% of eligible patient-months come from patients whose only claims with the HCP that month were rejected. The new `_APPROVED` columns (W13) exclude them; the decision on which to use is still open. |
| W13 | **New approved-only columns (V2, code edited 2026-12-04, not run).** | `<feature>_APPROVED` (e.g. `TOTAL_ELIGIBLE_PATIENTS_APPROVED`, `TOTAL_ELIGIBLE_PATIENTS_GFR_DX_STAGE_3_APPROVED`) use only Rx rows with `HAS_PD = 1` or `HAS_RV = 1`. Their `PCT_` divides by the all-claims `TOTAL_ELIGIBLE_PATIENTS`, not by an approved total. Approved <= all-claims count is expected. Column count will rise above 226. |
| W14 | **CKD stage is the PJ06 Dx-first label (F7).** | `GFR_DX_STAGE` = Dx first, then lab; stage 3 not split into 3a / 3b; values only STAGE_2 / 3 / 4 / UNKNOWN among eligible rows. Readiness 6.2 (lab first, 3a / 3b) is for the new V7 view, not NB06. |
| W15 | **DM type is patient-level, not monthly.** | `DM_TYPE` comes from `pj_dm_hf_flags` (one row per patient; null -> NONE). HF month = month >= month of `HF_FIRST_DATE`; `HF_TYPE` values `HFPEF_PROXY` / `HFREF_PROXY` / `MIXED` / `UNKNOWN` (the client summary still lists old names, F5). HFpEF proxy adequacy is still open (V8). |
| W16 | **`DIALYSIS_FLAG` is cohort-month only and uses all Rx patients (D2).** | 1 when any Rx patient of the HCP in the cohort month (not only eligible ones) had a first dialysis on / before the claim day or before 2017-01-01. Not windowed. 41.7% of rows are 1. |

## 4. Run and data checks before consuming

| # | Watch-out | Check |
| --- | --- | --- |
| W17 | **Run of record not set (F4).** `run_registry`: `full_2026_11_16` `IS_RUN_OF_RECORD` = False. | Read the run named as run of record, not the latest table name; it will change after the W1 re-run. |
| W18 | **Drift (F6).** 19 UACR stage and `RUNNING_` columns move > 5 points in non-zero share from training to holdout (max +12.8). | Expected (history length, UACR coverage); flag for modelling. |
| W19 | **Completeness (F9 rule).** Last month must be >= 95% of the median of the 3 months before. Aug 2026 100.3%, Sep 2026 98.7% in this run; NB06 has no flag for it. | Re-check after each new run. |
| W20 | **Cohorts.** 28 cohorts, offset 0: training c1-c24, testing c25-c26, holdout c27-c28. | Join on `COHORT_ID`; metadata matched `input_claims_cohorts` with 0 mismatches. |

## 5. Checklist for a downstream notebook

* [ ] Reads the run of record produced after the PJ06 (C1) and PJ03 (claim type) re-runs (W1, W2, W17).
* [ ] Starts from the HCP universe x cohort spine and zero-fills NB06 counts (W3).
* [ ] Uses the NPI table, or handles null / double-mapped `PROVIDER_ID` explicitly (W7).
* [ ] Does not sum NB06 counts across HCPs for patient totals (W5).
* [ ] Documents whether the bridge is Rx-only (as NB06) or Rx + Dx + Lab (W4).
* [ ] Picks all-claims or `_APPROVED` eligible columns and records why (W12, W13).
* [ ] Does not compare 3.0 and 3.1 window columns as like for like (W9, W10).
