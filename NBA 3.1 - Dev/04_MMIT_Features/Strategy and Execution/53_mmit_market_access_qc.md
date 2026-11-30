# QC 53: Market access (MMIT + DRG) features, NBA 3.1

**QC status:** DONE, 2026-11-30 (market access block; next: Spine swap re-run, NBA 3.1 full-model selection)  
**Verdict:** PASS with actions. Grain, cohorts, leakage, ranges, invariants and 6 independent HCP traces all pass; the feature set matches the plan families. Open: NBA 3.0 752-feature mapping (file not readable), 3.0 vs 3.1 comparison on covered lookback, train-vs-holdout drift sign-off. Failed: reproducibility (the saved notebook does not write the tables the output was built from).  
**QC run:** 2026-11-30, serverless (default session), on the output written 2026-11-27 07:26 (Delta version 1). Notebook re-run during QC: no.

How to use: fill sections 1 and 2 first, record numbers in section 3, then sections 4 to 10. A check is closed only with evidence (number + query / cell). Do not re-run the feature notebook unless agreed: it overwrites the outputs. Rule source = `50_mmit_market_access_nba_3_1_readiness_plan.md` ("readiness"). `<V31>` = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume`. `<OUT>` = `<V31>/hcp_level_model/dev_pipeline/notebook_output/market_access_nba_3_1/mmit`. `<STG>` = `<OUT>/staging`. `MA` = `ph-com-ai-us-prod-catalog-2553213839599380.market_access`.

## 1. What is under QC

| Item | Value |
| --- | --- |
| Notebook | `04_MMIT_Features/Implementation/51_mmit_market_access_features` (36 cells) |
| Rule file | `50_mmit_market_access_nba_3_1_readiness_plan.md` (sections 2, 3, 4, 5, 6, 7, 8) |
| Source tables | DRG `CPH_DB_PROD.ANALYTICS_V2.ANLT_DRG_FRMLRY_HIST` (Snowflake, to 202509); MMIT `MA.bronze_statuses`, `bronze_restrictions`, `bronze_st`, `bronze_pa_v2`, `bronze_pa_udf`, `bronze_derived_fields`, `bronze_iqvia_bridge`, `bronze_states`, `bronze_zip_code`, `silver_plan_dim` (from 202510); LAAD `STG_CAR_IQV_LAAD_FCT_RX` (all paid claims, 202306-202608); MASA mapping file (Jan 2025) |
| Universe | `<V31>/HCP_Universe_without_call_hcps`: 294,727 rows, 294,726 HCPs after removing 1 null / `'0'` ID |
| Cohorts | `<V31>/cohorts/claims/cohorts.parquet`: family `claims`, offset 0, c1 to c28; Training c1-c24, Testing c25-c26, Holdout c27-c28 |
| Mapping | Interim: `MA.bronze_iqvia_bridge` (IQVIA PAYER_PLAN_ID -> MMIT OrgId) + MASA (PAYER_PLAN_ID -> DRG plan). Bayer Payer Spine not available |
| Output | `<OUT>/kerendia_nba_3_1_hcp_model_market_access_features` (Delta): 8,252,328 rows x 6 keys + 104 features |
| Expected grain | One row per `PROVIDER_ID` x `COHORT` = universe x 28 |
| NBA 3.0 counterpart | 44 DRG `PCT_PLANS_*` features, rebuilt for 3.1 cohorts in `<STG>/m1_nba30_drg_block` (values c1-c19) |
| NBA 3.0 final model | 752 features: `/Users/sehar.aejaz.ext@bayer.com/Extra Notebooks/Final NBA 3.0 Modeling Features.xlsx` (not readable during QC, see Q8) |

## 2. QC checklist

Status: `PASS` / `FAIL` / `OPEN` / `N/A`. Evidence goes in section 3.

| # | Check | How | Pass when | Status |
| --- | --- | --- | --- | --- |
| Q1 | HCP universe | Distinct `PROVIDER_ID` in output vs universe; rows per cohort; duplicate keys; `left_anti` both ways; placeholder IDs | Output = universe x 28, 0 duplicates, 0 outside | PASS |
| Q2 | Right cohorts | `cohorts.parquet` + `metadata.json`; output `COHORT` / `DATASET` / `PREDICTION_MONTH` / `SVC_DT` vs file | 0 mismatches | PASS |
| Q3 | Windows and point-in-time | Access month = `SVC_DT` month (lookback end); MMIT feed used for Period M must be dated before `PREDICTION_MONTH` (= M + 2 months); 12M lookback recomputed in traces | No feed on/after prediction month; lookback = 12 months ending at `SVC_DT` | PASS |
| Q4 | Data sources vs readiness | Section 5: tables, periods, feed dates, mapping | Same sources, differences explained | PASS (differences explained) |
| Q5 | All features made | Section 6: plan families 1-4 + relative vs output columns and types | 0 missing without a reason, 0 unexpected | PASS |
| Q6 | Business rules | Section 4: readiness rule vs notebook decision | Each rule matches or difference documented | PASS (differences documented) |
| Q7 | Fill rate | Section 7: % null, % zero, % non-zero, min / max; by Training / Testing / Holdout / c28 | No unexpected nulls; flags listed | PASS (flags F5-F7) |
| Q8 | NBA 3.0 752 coverage | Every 3.0 access feature in the 752 (SHAP rank, %) mapped | 0 skipped without a reason | OPEN (752 file not readable; mapped at family level from the 44-feature block) |
| Q9 | Preserved vs new | Section 8: 3.1 features labelled preserved / replaced / new; dropped 3.0 features have a reason | All labelled | PASS |
| Q10 | HCP trace | Section 9: 6 HCP x cohort cases recomputed from staging inputs independently of the notebook aggregates | Output = recompute for every value | PASS |
| Q11 | Invariants | Ranges, unrestricted <= covered, tiers sum to 1, net = improved - worsened, improved + worsened <= 1, plan-mix <= 1, source flag consistency | 0 violations | PASS |
| Q12 | NBA 3.0 output comparison | 3.0 block (m1) vs 3.1 on c19 common HCPs: % > 0, means, Spearman | Differences explained | OPEN (covered lookback not comparable, F4) |
| Q13 | Reproducibility and docs | Output history vs staging tables; notebook paths; header / decision log vs run | Output reproducible from the saved notebook; no stale text | FAIL (F3) |
| Q14 | Feed / value-set drift (owner: NBA team) | MMIT periods and feed dates; HPM value set; per-split non-zero shift vs training | Every shift > 20 pts vs training explained and signed off | OPEN (explained, sign-off pending, F5-F7) |

## 3. Evidence log

| # | Result (numbers) | Where (query / cell) | Notes |
| --- | --- | --- | --- |
| Q1 | rows 8,252,328 = distinct `HCP_COHORT_ID` 8,252,328; 294,726 HCPs; 28 cohorts; 294,726 rows in every cohort; output-not-in-universe 0; universe-not-in-output 0; duplicate `PROVIDER_ID` x `COHORT` 0; universe has 1 null / `'0'` row (excluded, as in notebook cell 3) | QC query 1 on output + universe parquet | Matches notebook V12 |
| Q2 | 28 distinct cohort combos, 0 mismatches on `DATASET`, `PREDICTION_MONTH`, `SVC_DT` (= `lookback_end_date`); `HCP_COHORT_ID` = `PROVIDER_ID_COHORT` on all rows; metadata: family `claims`, offset 0, 28 cohorts, lookback 12 months, data lag 1 month, generated 2026-10-28 | QC query 2; `metadata.json` | `SVC_DT` is the 1st of the lookback end month, prediction month is 2 months later |
| Q3 | 0 rows with `SVC_DT >= PREDICTION_MONTH`; latest MMIT status feed per Period 202510-202610 is always before Period + 2 months (e.g. 202607 -> 2026-08-07, 202610 -> 2026-10-15); 12M lookback values recomputed exactly in all 6 traces | QC query 2, 6; notebook cell 27 (V10) | Feed for 202607 arrives after month end (Aug 7) but before c27 prediction month (Sep 1) |
| Q4 | Unified plan table `<STG>/unified_plan_month_access_v3_calibrated`: DRG 202301-202509 (33 months, 355,520 rows: 281,800 anchored, 73,720 mapped), MMIT 202510-202610 (13 months, 1,172,841 rows), 0 duplicate keys. `bronze_statuses` / `restrictions` / `pa_udf` Periods 202506-202610, last feed 2026-10-15; `bronze_iqvia_bridge` 202510-202610 (13); `bronze_derived_fields` 202511-202610. LAAD HCP x plan x month 457,926,268 rows, 202306-202608 | QC query 5 | Spine absent (V13); see section 5 |
| Q5 | 104 feature columns: volume/mix 5, parity 48, momentum 18, MMIT-only 15, relative 8, plan-count 3, geo + source 7; 0 unassigned. Types: 101 double, `ACCESS_DATA_SOURCE_MMIT` / `ACCESS_SOURCE_CODE` int, `ACCESS_SOURCE` string | QC query 2 | Matches feature dictionary (cell 34) |
| Q6 | 12 readiness rules compared, 7 match, 5 differ with a documented decision | Section 4 | |
| Q7 | See section 7. Plan-based source: 90.9% (c1) to 96.4% (c23); `none` 9.1% (c1) to 4.4% (c17), 0% from c18; `geo` 3.6-4.1% from c18 | QC query 3, 4 | Matches notebook cell 28 |
| Q8 | 752 xlsx: read failed ("request was invalid"). 44 rebuilt 3.0 features found in `<STG>/m1_nba30_drg_block` | QC query 7 | SHAP ranks not verified |
| Q9 | All 104 labelled at family level; all 44 3.0 features labelled preserved / replaced / dropped | Section 8 | |
| Q10 | 6 cases, every traced value equal to 4 decimals | QC query 6; section 9 | |
| Q11 | 0 violations on: [0,1] range for every `PCT_*`, `GEO_*`, improved / worsened / advantage feature; [-1,1] for every net-change and `_DIFF` feature; net = improved - worsened and improved + worsened <= 1 (3 drugs x L3M / L6M); unrestricted <= covered and tier groups sum to 1 (3 drugs); plan-mix sum <= 1; `ACCESS_N_PATIENTS` < 0, source `plans` <=> Kerendia covered not null, `geo` source without geo value, value without patients | QC query 2 | Matches V11 |
| Q12 | c19, 282,359 common non-null rows. Kerendia unrestricted: Spearman 0.502 (3.1 patient vs 3.0 plan), 0.678 (3.1 plan-count vs 3.0 plan-count); means 0.369 / 0.398 vs 0.270. Preferred: 0.480. Covered lookback: Spearman 0.069, 3.0 mean 0.022 and > 0 for 44.1% vs 3.1 mean 0.972 | QC query 8 | c19 (Nov 2025) is MMIT in 3.1 but DRG in the 3.0 block |
| Q13 | Output Delta history: v0 2026-11-26 16:45, v1 2026-11-27 07:26 (8,252,328 rows). Built from `<STG>/unified_plan_month_access_v3_calibrated` (07:20) and `<STG>/hcp_month_num_den_v3_calibrated` (07:24). The saved notebook writes Phase 2-3 tables to `<STG>/rebuild_nb/`, which holds only the 7 Phase 1a inputs (no unified, momentum, enhanced, geo or num/den tables). `rebuild_nb/laad_hcp_plan_month` was rewritten 2026-11-27 13:19, after the output | QC query 1, 5; directory listing of `<STG>` and `<STG>/rebuild_nb` | F3 |
| Q14 | No program groups in this block (N/A); replaced by feed / value-set drift: MMIT HPM value set changed 202607 (handled, DEC-11). Non-zero shift training vs testing > 20 pts: Jardiance `TIER_4_PLUS` 62.2 -> 12.4, Farxiga `TIER_4_PLUS` 73.3 -> 11.1, `HPM_APR` 0 -> 0 (holdout 86.2), Farxiga `WORSENED_L3M` 13.9 -> 64.1 (holdout 92.6), MMIT-only features by design | QC query 4 | F5-F7 |

## 4. Business rules (readiness vs notebook)

| Rule | Readiness says (section) | Notebook does (cell / decision) | Match |
| --- | --- | --- | --- |
| Unit | Patient-weighted: 1 per patient per HCP-month, split across plans (3.1, D1) | `PAT_WT` split equally across the patient's plans (DEC-01); traces confirm | Yes |
| Plan count | Kept only as parity reference (D1) | 3 `PCT_PLANS_KERENDIA_*` features (DEC-01) | Yes |
| Payer mapping | Bayer Payer Spine (D2) | `bronze_iqvia_bridge` + MASA (DEC-02) | No, documented (V13) |
| Switch month | DRG to 202509, MMIT from 202510 (D3) | Same (DEC-03); confirmed in unified table | Yes |
| Harmonised definitions | Covered, 3-level tier, tier number, unrestricted, PA-or-ST, QL (D4) | 8 flags incl. preferred and 3 tier groups (DEC-04) | Yes |
| Formulary as of month | SCD2 point-in-time on `silver_plan_dim` (D5) | Month-end lookup on `valid_from` / `valid_to` (DEC-05, cell 25) | Yes |
| Therapeutic class | CKD (D6) | CKD class + CKD indication (DEC-06) | Yes |
| Window | Last complete month before anchor; current month + 12M lookback (4) | `SVC_DT` month; 12M rolling `rangeBetween(-11, 0)` (cell 26) | Yes |
| Unmapped plans | Not stated | Left out of denominators; `PCT_PAT_ACCESS_MAPPED` as feature (DEC-07) | Documented addition |
| Momentum | From Silver change tables, within source (4.3) | From own plan-month score, > 0.5 change, within source (DEC-08, DEC-09) | Differs, documented |
| PA lab criteria / ARS | `bronze_pa_v2` eGFR / UACR; `PA_ARS_RATING_MEAN` (4.2) | `bronze_pa_udf` from 202511 (DEC-12); ARS as share rated R | Differs, documented |
| Geo fallback | ZIP, CBSA, state; HCP ZIP from MDM (4.4) | ZIP + state; ZIP from LAAD provider table (DEC-14) | Differs, documented |

## 5. Data sources (readiness vs notebook)

| Source | Readiness says | Notebook uses | Rows / dates found | Match |
| --- | --- | --- | --- | --- |
| DRG history | `ANLT_DRG_FRMLRY_HIST`, file month - 1, latest file | Same (cell 10) | Unified DRG 202301-202509, 33 months (202506 carried from 202505) | Yes |
| MMIT statuses + restrictions | `bronze_statuses`, `bronze_restrictions`, CKD, latest feed | Same; restrictions from the same snapshot as status (DEC-M04) | 202506-202610 in source; used 202510-202610 | Yes |
| MMIT PA / ST detail | `bronze_pa_v2`, `bronze_st` | Plus `bronze_pa_udf` for lab rules | `pa_udf` Periods 202506-202610 in source; feature filled from c19 | Differs (documented) |
| Bayer HPM | `bronze_derived_fields`, fix mapping | Both label sets mapped to 6 groups | 202511-202610 in source; feature filled from c21 | Yes |
| Payer mapping | Payer Spine; MMIT bridge only as cross-check | MMIT bridge as primary | Bridge 202510-202610 | No (V13) |
| MASA mapping | Fallback for DRG history | Used for DRG months | 3,680 plans -> 1,300 DRG plans | Yes |
| Silver plan_dim | SCD2 point-in-time | Used for geo fallback | Not row-counted in QC | Yes |
| MMIT geography | `bronze_states`, `bronze_cbsas`, `bronze_zip_code` | States + zip, no CBSA | Geo filled 97.9% (zip) / 99.9% (state) of rows from c18 | Partly |
| LAAD | All paid claims, no product filter | `laad_hcp_plan_month`, 202306-202608 | 457,926,268 rows | Yes |
| HCP universe | v5 (221,723) or v6, to confirm | `HCP_Universe_without_call_hcps` (294,726) | | Differs (NBA 3.1 universe) |

No write to the NBA 3.0 volume was found: all outputs and staging are under `<V31>`.

## 6. Features made (plan vs output)

| Plan family | Expected (readiness) | Output columns | Status |
| --- | --- | --- | --- |
| 1 DRG parity | 60-80: `PCT_PAT_<DRUG>_COVERED / UNRESTRICTED / PA_OR_ST / QL / PREFERRED / TIER_1_2 / TIER_3 / TIER_4_PLUS` + `_LOOKBACK` | 48 parity + 5 volume / plan mix + 3 plan-count = 56 | Done |
| 2 MMIT-enhanced | 20-30: step SGLT2, PA eGFR / UACR, ARS mean, MMIT ST, HPM groups | 15: MMIT_HAS_ST, MMIT_HAS_PA, STEP_REQUIRES_SGLT2, STEP_REQUIRES_ACEI_ARB, PA_ARS_RESTRICTIVE, PA_EGFR / UACR / K_REQ, 7 HPM groups | Done (ARS as share, not mean) |
| 3 Momentum | 12-18: improved / worsened / net, L3M / L6M | 18 (3 drugs x 6) | Done |
| 4 Geo fallback | 8-12: ZIP / CBSA / state, `ACCESS_SOURCE` | 7: 4 geo (ZIP, state) + 3 source flags | Done (no CBSA) |
| Relative | 6-10 | 8 | Done |
| Total | Selection target 40-70 | 104 before selection | Selection not yet run |

## 7. Fill rate

% null over all 8,252,328 rows. % zero and % non-zero are over non-null rows. Split columns = % of all rows that are non-null and non-zero (Train = c1-c24, Test = c25-c26, Holdout = c27-c28, c28 also shown). No sentinel values are used. Representative features; full 104-row table from QC query 4.

| Feature | % null | % zero | % non-zero | % sentinel | min / max | % non-zero train / test / holdout / c28 | Flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ACCESS_N_PATIENTS` | 4.9 | 0.0 | 100.0 | - | 1 / 5,122 | 94.9 / 96.7 / 96.6 / 96.5 | Null = no LAAD patient that month |
| `PCT_PAT_ACCESS_MAPPED` | 5.4 | 0.0 | 100.0 | - | 0.002 / 1 | 94.4 / 96.2 / 96.0 / 95.9 | |
| `PCT_PAT_MEDICAID` | 4.9 | 22.0 | 78.0 | - | 0 / 1 | 74.1 / 74.7 / 74.4 / 74.1 | |
| `PCT_PAT_KERENDIA_COVERED` | 5.4 | 0.1 | 99.9 | - | 0 / 1 | 94.3 / 96.1 / 95.9 / 95.8 | Near-constant > 0 |
| `PCT_PAT_KERENDIA_UNRESTRICTED` | 5.4 | 2.4 | 97.6 | - | 0 / 1 | 92.1 / 93.9 / 93.7 / 93.6 | |
| `PCT_PAT_KERENDIA_PA_OR_ST` | 5.4 | 1.1 | 98.9 | - | 0 / 1 | 93.4 / 94.9 / 94.7 / 94.5 | |
| `PCT_PAT_KERENDIA_TIER_4_PLUS` | 5.8 | 8.8 | 91.2 | - | 0 / 1 | 87.0 / 79.9 / 79.7 / 79.4 | Shift -7 pts |
| `PCT_PAT_JARDIANCE_TIER_4_PLUS` | 5.7 | 41.6 | 58.4 | - | 0 / 1 | 62.2 / 12.4 / 12.6 / 12.2 | Shift -50 pts (F5) |
| `PCT_PAT_FARXIGA_TIER_4_PLUS` | 5.8 | 31.3 | 68.7 | - | 0 / 1 | 73.3 / 11.1 / 15.0 / 15.1 | Shift -62 pts (F5) |
| `KERENDIA_ACCESS_IMPROVED_L3M` | 15.7 | 75.2 | 24.8 | - | 0 / 1 | 21.4 / 8.5 / 17.0 / 37.8 | Null c18-c20 by design |
| `KERENDIA_ACCESS_IMPROVED_L6M` | 26.0 | 59.9 | 40.1 | - | 0 / 1 | 28.0 / 38.3 / 39.5 / 42.4 | Null c18-c23 by design |
| `FARXIGA_ACCESS_WORSENED_L3M` | 15.7 | 72.6 | 27.4 | - | 0 / 1 | 13.9 / 64.1 / 92.6 / 92.2 | Real Farxiga deterioration (F7) |
| `PCT_PAT_KERENDIA_STEP_REQUIRES_SGLT2` | 62.2 | 8.4 | 91.6 | - | 0 / 1 | 26.1 / 85.4 / 85.4 / 85.4 | MMIT-only, from c18 |
| `PCT_PAT_KERENDIA_PA_EGFR_REQ` | 65.6 | 5.1 | 94.9 | - | 0 / 1 | 22.9 / 91.1 / 90.9 / 90.7 | From c19 |
| `PCT_PAT_KERENDIA_HPM_UNRESTRICTED` | 72.5 | 2.5 | 97.5 | - | 0 / 1 | 15.6 / 93.9 / 93.7 / 93.6 | From c21 |
| `PCT_PAT_KERENDIA_HPM_APR` | 72.5 | 77.6 | 22.4 | - | 0 / 1 | 0.0 / 0.0 / 86.2 / 86.0 | Non-zero only in holdout (F6) |
| `PCT_PAT_KERENDIA_HPM_PREFERRED` | 93.1 | 1.6 | 98.4 | - | 0 / 1 | 0.0 / 0.0 / 94.5 / 94.4 | New labels only (202607+) |
| `KERENDIA_VS_JARDIANCE_COVERED_DIFF` | 5.4 | 17.4 | 82.6 | - | -1 / 1 | 80.2 / 65.6 / 66.9 / 66.6 | Shift -15 pts |
| `PCT_PLANS_KERENDIA_UNRESTRICTED` | 5.4 | 2.4 | 97.6 | - | 0 / 1 | 92.1 / 93.9 / 93.7 / 93.6 | |
| `GEO_KERENDIA_UNRESTRICTED_ZIP` | 61.5 | 0.0 | 100.0 | - | 0 / 1 | 28.5 / 97.8 / 97.9 / 97.9 | MMIT months only |
| `ACCESS_DATA_SOURCE_MMIT` | 5.4 | 60.1 | 39.9 | - | 0 / 1 | 28.1 / 96.2 / 96.0 / 95.9 | By design |
| `ACCESS_SOURCE_CODE` | 0.0 | 3.9 | 96.1 | - | 0 / 2 | 95.5 / 100 / 100 / 100 | plans 7,808,213; geo 123,381; none 320,734 |

No feature is constant and none is > 99.5% zero. Train-vs-holdout changes > 5 pts are flagged above; MMIT-only, geo and source-flag shifts are expected because training starts in the DRG era.

## 8. NBA 3.0 vs NBA 3.1 feature map

SHAP ranks could not be read from the 752 file (Q8 OPEN). Mapping is by the 44 NBA 3.0 DRG features rebuilt in `<STG>/m1_nba30_drg_block`. Readiness section 1 quotes the best 3.0 feature `PCT_PLANS_KERENDIA_COVERED_LOOKBACK` at rank 25 and the 44 together at about 5% SHAP.

| NBA 3.0 feature | In 752? (SHAP rank, % SHAP) | NBA 3.1 feature | Status (preserved / replaced / dropped / new) | Reason |
| --- | --- | --- | --- | --- |
| `PCT_PLANS_<DRUG>_COVERED(_LOOKBACK)`, `_NOT_COVERED(_LOOKBACK)` | Yes (Kerendia covered lookback rank 25, per readiness) | `PCT_PAT_<DRUG>_COVERED(_LOOKBACK)`; plan-count `PCT_PLANS_KERENDIA_COVERED` | Replaced (patient-weighted) | D1; not-covered = 1 - covered |
| `PCT_PLANS_<DRUG>_UNRESTRICTED(_LOOKBACK)` | Yes (rank not verified) | `PCT_PAT_<DRUG>_UNRESTRICTED(_LOOKBACK)`; `PCT_PLANS_KERENDIA_UNRESTRICTED` | Replaced | D1 |
| `PCT_PLANS_<DRUG>_PREFERRED(_LOOKBACK)` | Yes (rank not verified) | `PCT_PAT_<DRUG>_PREFERRED(_LOOKBACK)` | Replaced | D1, DEC-18 |
| `PCT_PLANS_<DRUG>_NOT_PREFERRED(_LOOKBACK)` | Yes (rank not verified) | `PCT_PAT_<DRUG>_TIER_3`, `_TIER_4_PLUS` | Replaced | D4: DRG vs MMIT 5-level tier agrees only 60% |
| `PCT_PLANS_<DRUG>_COVERED_ST_OR_PA_ST(_LOOKBACK)`, `_COVERED_PA_WO_ST(_LOOKBACK)`, `_NOT_COVERED_ST(_LOOKBACK)` | Yes (rank not verified) | `PCT_PAT_<DRUG>_PA_OR_ST(_LOOKBACK)`; Kerendia `MMIT_HAS_ST`, `MMIT_HAS_PA` | Replaced / dropped split | D4: PA vs ST split agrees 67% |
| `PCT_PLANS_KERENDIA_SPECIALTY_LOOKBACK`, `_UNSPECIFIED_LOOKBACK` | Yes (rank not verified) | - | Dropped | Not a harmonised definition (D4); no reason recorded in notebook (F8) |
| - | - | QL, tier groups, momentum, MMIT-only, geo, relative, plan mix | New | Readiness families 1-4 |

## 9. HCP trace (step-by-step recompute)

Recomputed from `<STG>/laad_hcp_plan_month` (patients per HCP x plan x month) joined to `<STG>/unified_plan_month_access_v3_calibrated` (Kerendia flags), independently of `hcp_month_num_den`. Steps 1-2 = LAAD rows for the HCP (all months) and plans in the access month; 3-5 = filters are already applied in the staging table (paid claims, 202306-202608); 6 = access month and 12-month window; 7 = recomputed shares; 8 = output.

| Case | HCP / cohort / month | LAAD rows (all) / plans in month | Patients re / out | Mapped re / out | Kerendia covered re / out | Kerendia unrestricted re / out | Unrestricted lookback re / out | Match |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| High volume, test | 16142492 / c26 / 202606 | 3,458 / 279 | 3,389 / 3,389 | 0.8573 / 0.8573 | 0.9745 / 0.9745 | 0.4963 / 0.4963 | 0.4927 / 0.4927 | Yes |
| Training, DRG era | 20499027 / c1 / 202405 | 1,276 / 8 | 15 / 15 | 0.9667 / 0.9667 | 0.9248 / 0.9248 | 0.7821 / 0.7821 | 0.8137 / 0.8137 | Yes |
| Switch month | 10370641 / c18 / 202510 | 1,985 / 50 | 192 / 192 | 0.9062 / 0.9062 | 0.9598 / 0.9598 | 0.4655 / 0.4655 | 0.3811 / 0.3811 | Yes |
| Holdout, partly mapped | 11912097 / c28 / 202608 | 1,074 / 25 | 70 / 70 | 0.4643 / 0.4643 | 0.9385 / 0.9385 | 0.4462 / 0.4462 | 0.2697 / 0.2697 | Yes |
| Geo fallback | 14829569 / c25 / 202605 | 80 / 2 | 2 / 2 | null / null | null / null | null / null | 0.2308 / 0.2308 | Yes |
| No access data | 8734372 / c5 / 202409 | 139 / 1 | 1 / 1 | null / null | null / null | null / null | 0.3259 / 0.3259 | Yes |

Limit: the trace starts from the staging LAAD table, not from Snowflake raw claims, and covers Kerendia covered / unrestricted / mapped / patients / lookback only.

## 10. Findings and actions

| # | Finding | Severity (blocker / fix / doc / note) | Action / owner | Status |
| --- | --- | --- | --- | --- |
| F1 | Bayer Payer Spine not available; MMIT bridge + MASA used; Kerendia business rules (B8) not applied (V13) | fix | Swap in Spine when delivered, re-run V5 / V6 and this QC / Payer data support, NBA team | Open |
| F2 | 202609 Kerendia unrestricted -9.4 pts from formulary family 61825-61827 (V14) | doc | Confirm real payer vs MMIT coding change / Market Access | Open |
| F3 | Output cannot be reproduced from the saved notebook: Phase 2-3 cells write to `<STG>/rebuild_nb/`, but the output was built from `<STG>/*_v3_calibrated` tables in a dev session; `rebuild_nb` has only the 7 Phase 1a inputs, and many cells show "never executed" | fix | Align notebook paths with the tables used, run end-to-end once (agreed), compare to v1 output / NBA team | Open |
| F4 | 3.0 `PCT_PLANS_KERENDIA_COVERED_LOOKBACK` (mean 0.022, > 0 for 44%) is not like-for-like with 3.1 covered lookback (mean 0.972); Spearman 0.069 | doc | Confirm the 3.0 definition in the rebuilt block before using it in M1 / NBA team | Open |
| F5 | Jardiance / Farxiga `TIER_4_PLUS` non-zero share drops 50-62 pts from training to test: DRG and MMIT tier numbering differ for competitors | fix | Check the calibration of tier groups for competitors; consider dropping competitor tier features / NBA team | Open |
| F6 | `PCT_PAT_KERENDIA_HPM_APR` is non-zero only in holdout (new HPM label set from 202607), so it acts as a period marker | fix | Drop or merge APR into another group before training / NBA team | Open |
| F7 | Farxiga worsened L3M non-zero 13.9% train vs 92.6% holdout. Evidence (2026-11-30): MMIT CKD-class statuses (latest feed per Period), Farxiga MedId 580683 vs generic dapagliflozin 580680 / 580681. Farxiga preferred formularies 1,362 (Apr 2026) -> 860 (Oct 2026), not covered 106 -> 414; generic preferred 244 -> 959, generic not covered 447 -> 160. Formulary-level Apr vs Oct 2026 (2,051 formularies): Farxiga worsened on 606, of which 79.2% prefer the generic in Oct (384 newly) vs 46.5% of 1,399 unchanged. Timing matches FDA first generic approval 6 Apr 2026 and US launch 10 Apr 2026; Caremark FEP moved brand to non-preferred from 1 Oct 2026. Limits: 21% of downgrades without generic preferred; generic coverage rise in Jan 2026 unexplained; 5 mg / 10 mg combined | note | Evidence consistent with a real, generic-driven change (not a data error); keep Farxiga features. Market Access to confirm (client summary section 9.3, C1) | Open (evidence supports real change; awaiting Market Access confirmation) |
| F8 | 3.0 Specialty / Unspecified features dropped without a written reason in the notebook | doc | Add reason to decision log / NBA team | Open |
| F9 | MMIT ARS values with trailing space ("R ") not trimmed (notebook Phase 2 note) | fix | Trim and rebuild / NBA team | Open |
| F10 | G3 partial: family 2 alone +0.0029 AUC (below +0.01 bar); single seed | note | Re-test in full NBA 3.1 model with SHAP | Open |
| F11 | Phase 5 not done: no schedule; CONTROL.txt and formulary count monitors missing | note | Productionise / NBA team | Open |
| F12 | 752-feature file not readable from QC session | doc | Export SHAP ranks to CSV or a table and close Q8 / NBA team | Open |

## 11. Sign-off

| Item | Value |
| --- | --- |
| Checks passed | 10 / 14 (OPEN: Q8, Q12, Q14; FAIL: Q13) |
| QC by / date | Genie Code for the NBA team / 2026-11-30 |
| O5 and drift review (NBA team) / date | Pending (F5-F7) |
| Reviewed by / date | |
| Next | Fix F3 and F5 / F6, then re-run QC; swap in Payer Spine (F1) |
