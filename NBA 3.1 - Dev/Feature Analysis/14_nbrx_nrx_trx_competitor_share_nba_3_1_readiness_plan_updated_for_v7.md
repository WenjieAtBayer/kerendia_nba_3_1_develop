# Kerendia NBRx / NRx / TRx and Competitor Share Features in NBA 3.1: Readiness Plan

**Group:** HCP-level claims features (prescription volume, competitor share)  
**Purpose:** one plan for how NBRx, NRx, TRx and competitor share features go into NBA 3.1: what we keep from 3.0, what we prune, what we add, from which data, in which order, how we test it, and when it is ready  
**Builds on:** the NBA 3.0 feature analysis (`11_nbrx_nrx_trx_and_competitor_share_features_analysis.md`), the NBA 3.1 change recommendations (`12_nbrx_nrx_trx_competitor_share_features_nba31_changes.md`), the product group mapping v4 (`Kerendia_Market_Basket_Product_Group_Mapping_and_Priority_v4.csv`), the V7 product mapping (`Kerendia_Market_Basket_Product_Group_Mapping_V7.csv`), the V7 switch/add-on mapping (`Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv`), the V7 product group priority table (`Kerendia_V7_Product_Group_Priority_2026_11_17.csv`), the V6 to V7 migration summary (`Product_Group_Mapping/Kerendia_V6_to_V7_Migration_Summary.md`), the final product mapping CSVs (`kerendia_nba_3_1_volume/final_product_mapping/`), and the cohort helper notebooks (`00_Helper_Notebooks/00_cohort_config` and `00_cohort_generation`)  
**Data source:** the V7 LAAD LRx table (`kerendia_laad_based_lrx_v7`, Dec 2021 onward). It replaces both NBA 3.0 sources (`KERENDIA_LAAD_BASED_LRX_FULL_DATA_STARTING_2021` for pre-2023 and `KERENDIA_LAAD_BASED_LRX_V6` for 2023+). No switch to raw claims.  
**Status:** draft for review with the NBA and data engineering teams  
**Date:** December 2, 2026 (updated for V7; previous V6 version November 4, 2026)

---

## 1. In short

* **NBA 3.0 produced ~1,337 columns per notebook from 11 pivot dimensions.** Three notebooks (26, 27, 28) each pivot the V6 table by 11 dimensions (PRODUCT_GROUP, SPECIALTY_GROUP, SWITCH_FROM, ADD_ON_TO, AGE_GROUP, PAY_TYPE, SOURCE_OF_BUSINESS, RX_CHANNEL, INDICATION_GROUP, HYPERTENSION_FLAG, GENDER) and apply 4 lag windows (1, 3, 6, 12 months) + running totals. The competitor share notebook (31) adds 4 SGLT2i share features with 12-month lag only.
* **NBA 3.1 moves to the V7 LAAD LRx table and pivots by 12 dimensions.** V7 (33 columns) keeps all 30 V6 columns and adds `SPECIALTY_GROUP_ALIGNED`, `PRODUCT_CLASS` and `INDICATION_GROUP_APP1`. The 12 dimensions are the 11 from NBA 3.0, with `SPECIALTY_GROUP` replaced by `SPECIALTY_GROUP_ALIGNED` and `INDICATION_GROUP` read from `INDICATION_GROUP_APP1`, plus a new `PRODUCT_CLASS` pivot. No switch to raw claims is needed.
* **What changes for NBA 3.1:** (1) use V7 `PRODUCT_GROUP` (67 groups, new names) and drop the 3 obsolete V7 groups (`BEXAGLIFLOZIN`, `TEKTURNA`, `TEKTURNA HCT`); (2) keep the v4 reclassifications on top of V7 (diuretics split into Loop/Thiazide/K-sparing; 3 HF and 11 T1D product groups); these need product-level data and are derived upstream from `kerendia_laad_based_lrx_v7_claims_stg`; (3) re-label `SWITCH_FROM` / `ADD_ON_TO` from V6-style names to V7 names with the switch/add-on mapping (73 values collapse to 46); (4) use `INDICATION_GROUP_APP1` as the indication dimension (16 values incl. 8 T1D groups, no CVD), which replaces the Dx-mapping T1D derivation; (5) apply V7 priority-based pruning to the PRODUCT_GROUP pivot only (8 groups at P5-P6 keep 1 and 12-month windows, no running totals); (6) replace `SPECIALTY_GROUP` with `SPECIALTY_GROUP_ALIGNED` and add a `PRODUCT_CLASS` pivot (22 classes); (7) update the competitor share notebook with Inpefa, MRA share, HF drug share, PROVIDER_ID key, 1/3/6/12-month windows and V7 product group names; (8) switch to the 28-cohort pipeline; (9) use the NBA 3.1 HCP universe (294,727 HCPs).
* **The other 8 pivot dimensions (AGE_GROUP, PAY_TYPE, SOURCE_OF_BUSINESS, RX_CHANNEL, HYPERTENSION_FLAG, GENDER, plus SWITCH_FROM / ADD_ON_TO after re-labelling) keep the NBA 3.0 pivot logic.** They use V7's pre-computed values.
* **Output is saved to the NBA 3.1 volume** at `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/notebook_output/hcp_features/`.

---

## 2. What we learned (the evidence behind this plan)

| Topic | Finding | Consequence for NBA 3.1 | Source |
| --- | --- | --- | --- |
| NBA 3.0 model | NBRx/NRx/TRx notebooks produce ~1,337 columns each from 11 pivot dimensions; competitor share adds 4 features | Keep the 11 dimensions (with the V7 substitutions below) and add PRODUCT_CLASS; apply 3.1 changes to PRODUCT_GROUP, SWITCH_FROM / ADD_ON_TO and competitor share | `11_...` Analysis 1-5 |
| V6 product groups | 74 groups including obsolete products (Bexagliflozin, Adlyxin, Cycloset, Tekturna, etc.) | Superseded by V7 product groups (next row) | `12_...` section 2.4 |
| V7 schema | 33 columns: all 30 V6 columns plus `SPECIALTY_GROUP_ALIGNED`, `PRODUCT_CLASS`, `INDICATION_GROUP_APP1`; covers Dec 2021 onward | V7 is the only source; no separate pre-2023 table | V7 table schema; `Kerendia_V6_to_V7_Migration_Summary.md` 1.1 |
| V7 product groups | 67 groups with new names (e.g. `ACE`, `ARB`, `BB`, `CCB`, `DPP4`, `SULFONYLUREAS`, `CKD SUPPORTIVE`, `SPIRONOLACTONE`, `ENTRESTO BRAND` / `ENTRESTO GENERIC`); ADLYXIN, CYCLOSET, MIGLITOL, ACTOS are folded into `OTHERS`; `BAXFENDY` is new | Pivot V7 `PRODUCT_GROUP`; drop `BEXAGLIFLOZIN`, `TEKTURNA`, `TEKTURNA HCT` | `Kerendia_V7_Product_Group_Priority_2026_11_17.csv` |
| V7 SWITCH_FROM / ADD_ON_TO | Still carry V6-style group names (e.g. `ACE INHIBITORS AND COMBOS`, `MINERALOCORTICOID RECEPTOR ANTAGONISTS`), so they do not line up with V7 `PRODUCT_GROUP` | Re-label with `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv` (73 values -> 46; rules R1-R4) | `Kerendia_V6_to_V7_Migration_Summary.md` section 2 |
| V6 INDICATION_GROUP | 16 values (T2D, CKD, HF, CVD and combinations) but no T1D | Superseded by V7 `INDICATION_GROUP_APP1` (next row) | `12_...` section 2.2 |
| V7 INDICATION_GROUP_APP1 | 16 values: T2D, CKD, HF combinations, `OTHERS`, and 8 T1D groups (`T1D`, `T1D + CKD`, `T1D + HF`, `T1D + CKD + HF`, `T1D + T2D`, `T1D + T2D + CKD`, `T1D + T2D + HF`, `T1D + T2D + CKD + HF`); no CVD | Use as the indication dimension; no Dx-mapping T1D derivation needed. V6 and V7 indication features are not comparable | `Kerendia_V6_to_V7_Migration_Summary.md` 1.4 |
| V7 SPECIALTY_GROUP_ALIGNED | 7 values (PCP, CARD, ENDO, NEPH, OTHERS, HOS, HOSPITALIST); NP/PA prescribers are assigned to the specialty they work with | Replaces `SPECIALTY_GROUP` as the specialty pivot | V7 table profile (Sep 2025+) |
| V7 PRODUCT_CLASS | 22 drug classes (e.g. GLP1, SGLT2, sMRA, INSULIN, CGM, DPP4, ENTRESTO BRAND, ENTRESTO GENERICS, KERENDIA) | New pivot dimension at class level | V7 table profile (Sep 2025+) |
| V6 diuretics | Single `DIURETICS AND COMBOS` group dilutes HF signal from loop diuretics | Split into LOOP / THIAZIDE / K-SPARING (v4 already defines the split) | `12_...` section 3.3 |
| V6 HF drugs | Ivabradine, hydralazine/isosorbide and other HF-GDMT drugs hidden in OTHERS | Reclassify into dedicated HF RATE CONTROL, HF VASODILATORS groups | `12_...` section 2.5 |
| V6 / V7 insulin/CGM/pumps | Insulin products, CGM systems and insulin pumps not separate groups in V6; V7 has only `BASAL INSULIN`, `OTHER INSULIN` and `CGM` | Add 11 new T1D product groups from v4 mapping | `12_...` section 2.3 |
| Competitor share (3.0) | Only 4 SGLT2i competitors (Farxiga, Invokana, Jardiance, Steglatro); 12-month lag only; uses NPI_NUMBER | Add Inpefa (SGLT2i for HF), MRA share, HF drug share; add 1/3/6-month windows; switch to PROVIDER_ID | `11_...` Analysis 4, `12_...` section 5 |
| Product group priority | v4 priorities are keyed on V6 group names, so they do not match V7 names | Use the V7 priority table: priority = lowest v4 priority of the group's products (else of its V6 group(s); BAXFENDY set manually to 3); VERQUVO and CCB overridden to 4; result 56 keep / 8 prune / 3 drop | `Kerendia_V7_Product_Group_Priority_2026_11_17.csv`; `Kerendia_V6_to_V7_Migration_Summary.md` section 3 |
| Pivot dimensions | NBA 3.0: 11 dimensions pre-computed in V6. V7 has the same 11 plus `SPECIALTY_GROUP_ALIGNED`, `PRODUCT_CLASS`, `INDICATION_GROUP_APP1` | 12 dimensions: the 11 with SPECIALTY_GROUP_ALIGNED and INDICATION_GROUP_APP1 substituted, plus PRODUCT_CLASS; no raw claims switch needed | NBA 3.0 notebook 26; V7 table schema |
| step2_fill_missing | NBA 3.0 fills missing months per PROVIDER_ID using `step2_fill_missing` from `00_step23_function` | Keep using step2_fill_missing; same function, same approach | NBA 3.0 notebook 26, cell 49 |
| step3_lag | NBA 3.0 creates lag features using `step3_lag` from `00_step23_function` with `last_i_month_list = [1, 3, 6, 12]` | Keep using step3_lag; add priority-based pruning after step3_lag (drop P5-P6 running totals and 3/6-month columns) | NBA 3.0 notebook 26, cell 53 |
| HCP universe | NBA 3.0: ~222K HCPs; NBA 3.1: 294,727 HCPs with C1-C5 cohort flags | Expanded scope includes T1D and HF prescribers | `12_...` section 1 (#13) |
| Cohorts | NBA 3.0: single COHORT_MONTH parameter; NBA 3.1: 28 cohorts (c1-c28) via CohortGenerator | Same notebook produces features for all training/testing/holdout cohorts | `12_...` section 6 |
| Product mapping | V7 PRODUCT_GROUP and PRODUCT_CLASS are pre-computed; the V7 product mapping links `PRODUCT_NAME` -> `PRODUCT_GROUP_V6` -> `V7_PRODUCT_GROUP`; merged CSVs add TREATMENT_CATEGORY, CKD_STAGE, volume metrics | V7 is the primary source; V7 and v4 mappings used for priority, re-labelling and the v4 reclassifications; merged CSVs used for competitor share grouping | `12_...` section 2; `Kerendia_Market_Basket_Product_Group_Mapping_V7.csv` |
| v4 reclassifications on V7 | Diuretics split, HF drugs out of OTHERS and T1D insulin/CGM/pump groups need product-level detail; the V7 LRx table has only PRODUCT_GROUP and PRODUCT_CLASS | Derive them upstream from `kerendia_laad_based_lrx_v7_claims_stg` (NDC_CD, PRODUCT_GROUP_V6) joined to the v4 mapping | V7 claims staging table schema |

---

## 3. Decisions taken (from the analysis)

| # | Decision | Effect on the plan |
| --- | --- | --- |
| 1 | Use V7 `PRODUCT_GROUP` (67 groups) and drop the 3 groups marked DROP in the V7 priority table (`BEXAGLIFLOZIN`, `TEKTURNA`, `TEKTURNA HCT`) | Filter the V7 query to exclude DROP groups before pivoting. The other v4 DROP products (ADLYXIN, CYCLOSET, MIGLITOL, ACTOS) are already folded into V7 `OTHERS` and can only be removed with product-level data (see #2-#4) |
| 2 | Split V7 `DIURETICS` into LOOP / THIAZIDE / K-SPARING (v4 reclassification kept on top of V7) | Derive from `kerendia_laad_based_lrx_v7_claims_stg` (NDC_CD -> v4 mapping), then replace the V7 `DIURETICS` pivot values |
| 3 | Add 3 HF drug groups (HF RATE CONTROL, HF VASODILATORS, CARDIAC GLYCOSIDES) on top of V7 | Reclassify out of V7 `OTHERS` using the v4 mapping on the claims staging table |
| 4 | Add 11 T1D product groups (insulin families, CGM, pumps, glucagon rescue, T1D disease-modifying) on top of V7 | Split V7 `BASAL INSULIN`, `OTHER INSULIN`, `CGM` and `OTHERS` using the v4 mapping on the claims staging table |
| 5 | Use V7 `INDICATION_GROUP_APP1` as the indication dimension (16 values incl. 8 T1D groups) | Read `INDICATION_GROUP_APP1 AS INDICATION_GROUP`; the Dx-mapping T1D derivation is retired |
| 6 | Drop running totals for P5-P6 groups, using the V7 priority table | After lag step, remove `RUNNING_TOTAL_HCP_<METRIC>_CLAIMS_<value>` columns for the 8 pruned groups (`BB`, `CGM`, `METFORMIN`, `OTHER INSULIN`, `SULFONYLUREAS`, `SYMLINPEN 120`, `SYMLINPEN 60`, `ZEPBOUND`) |
| 7 | Reduce to 1 and 12-month windows for P5-P6 groups, using the V7 priority table | Drop 3 and 6-month columns for the same 8 groups. BAXFENDY = 3, VERQUVO and CCB overridden to 4, BASAL INSULIN kept at 2 (not pruned). New v4 reclassified groups (#2-#4) take their v4 priority |
| 8 | Add Inpefa to the SGLT2i competitor set (5 competitors) | V7 groups: `FARXIGA BRAND` + `FARXIGA GENERIC`, `INVOKANA`, `JARDIANCE`, `STEGLATRO`, `INPEFA`; share = Kerendia / 5-competitor total |
| 9 | Add MRA competitor share (Kerendia vs spironolactone vs eplerenone) | V7 groups: `SPIRONOLACTONE`, `EPLERENONE`, `ALDACTONE`, `INSPRA`, `CAROSPIR` (the V7 `sMRA` class minus the spironolactone/HCTZ combo `ALDACTAZIDE`); share = Kerendia NBRx / total MRA NBRx |
| 10 | Add HF drug share (Kerendia, Entresto, Verquvo, Inpefa, Farxiga, Jardiance) | V7 groups: `ENTRESTO BRAND` + `ENTRESTO GENERIC`, `VERQUVO`, `INPEFA`, `FARXIGA BRAND` + `FARXIGA GENERIC`, `JARDIANCE`; share = Kerendia NBRx / total HF drug NBRx |
| 11 | Switch competitor notebook from NPI_NUMBER to PROVIDER_ID | Aligns with notebooks 26/27/28; avoids NPI mapping in combine step |
| 12 | Add 1, 3, 6-month windows to competitor share (currently only 12-month) | 4 share features x 4 windows x 3 share groups = 48 features (up from 4) |
| 13 | Use the updated NBA 3.1 HCP universe (294,727 HCPs) | Inner-join on PROVIDER_ID |
| 14 | Pivot by 12 V7 dimensions: PRODUCT_GROUP, SPECIALTY_GROUP_ALIGNED, SWITCH_FROM, ADD_ON_TO, AGE_GROUP, PAY_TYPE, SOURCE_OF_BUSINESS, RX_CHANNEL, INDICATION_GROUP_APP1, HYPERTENSION_FLAG, GENDER, PRODUCT_CLASS | V7 has all 12 pre-computed; no raw claims switch needed |
| 15 | Use the NBA 3.1 claims-type cohorts (28 cohorts, c1-c28) | Join on HCP_COHORT_ID; filter claims to each cohort's lookback window |
| 16 | Use the final product mapping from `kerendia_nba_3_1_volume/final_product_mapping/` | Supplements V7 with merged CSVs for competitor share grouping and volume filters |
| 17 | Keep using `step2_fill_missing` and `step3_lag` from `00_step23_function` | Same computation engine as NBA 3.0; apply V7 priority-based pruning after step3_lag |
| 18 | Use V7 as the only data source | Replaces `..._FULL_DATA_STARTING_2021` (pre-2023) and V6 (2023+); V7 covers Dec 2021 onward; all 12 pivot dimensions available |
| 19 | Save output to `kerendia_nba_3_1_volume/notebook_output/hcp_features/` | All feature outputs in the NBA 3.1 volume |
| 20 | Re-label `SWITCH_FROM` / `ADD_ON_TO` from V6-style names to V7 names | Load `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv`; replace each value with `V7_ALIGNED_VALUE` before pivoting (73 -> 46 values; unmapped values kept unchanged). `ENTRESTO` and `EMPAGLIFLOZIN_JARDIANCE COMBOS` stay combined labels |
| 21 | Replace `SPECIALTY_GROUP` with `SPECIALTY_GROUP_ALIGNED` | Pivot the 7 aligned values (PCP, CARD, ENDO, NEPH, OTHERS, HOS, HOSPITALIST); NP/PA no longer a separate column |
| 22 | Add `PRODUCT_CLASS` as a new pivot dimension | Pivot the 22 V7 classes with all 4 windows and running totals (no priority pruning) |

---

## 4. Target design: what we build

All notebooks share these rules: **V7 as the only data source**; **PROVIDER_ID** as HCP key; **12 V7 pivot dimensions**; `SWITCH_FROM` / `ADD_ON_TO` re-labelled to V7 names before pivoting; lag windows (1, 3, 6, 12 months) via `step3_lag` from `00_step23_function`; `step2_fill_missing` to fill missing months; running totals only for P1-P4 PRODUCT_GROUP groups from the V7 priority table (all other 11 dimensions keep running totals for all values).

### 4.1 Overview: 12 pivot dimensions (V7)

Column counts are values x 5 (4 windows + running total), except pruned PRODUCT_GROUP groups (2 windows, no running total). Reference: the V7 run with SPECIALTY_GROUP, no PRODUCT_CLASS and no v4 reclassifications produced 1,033 columns per Rx table (run 976066249765064).

| # | Pivot dimension | V7 column | 3.1 changes | Columns (approx.) |
| --- | --- | --- | --- | --- |
| 1 | PRODUCT_GROUP | `PRODUCT_GROUP` | V7 67 groups; DROP 3; v4 reclassifications on top (split diuretics; add 3 HF + 11 T1D groups); V7 priority pruning (8 groups) | ~375 (V7 as-is: 240 window + 56 running total) |
| 2 | PRODUCT_CLASS | `PRODUCT_CLASS` | New pivot (22 classes); no priority pruning | ~110 |
| 3 | SPECIALTY_GROUP_ALIGNED | `SPECIALTY_GROUP_ALIGNED` | Replaces `SPECIALTY_GROUP` (7 values + UNKNOWN) | ~40 |
| 4 | SWITCH_FROM | `SWITCH_FROM` | Re-labelled to V7 names (up to 46 values) | ~230 |
| 5 | ADD_ON_TO | `ADD_ON_TO` | Re-labelled to V7 names (up to 46 values) | ~230 |
| 6 | AGE_GROUP | `AGE_GROUP` | None — kept as-is | ~40 |
| 7 | PAY_TYPE | `PAY_TYPE` | None — kept as-is | ~25 |
| 8 | SOURCE_OF_BUSINESS | `SOURCE_OF_BUSINESS` | None — kept as-is | ~30 |
| 9 | RX_CHANNEL | `RX_CHANNEL` | None — kept as-is | ~25 |
| 10 | INDICATION_GROUP | `INDICATION_GROUP_APP1` | Read APP1 (16 values incl. 8 T1D groups, no CVD) | ~80 |
| 11 | HYPERTENSION_FLAG | `HYPERTENSION_FLAG` | None — kept as-is | ~10 |
| 12 | GENDER | `GENDER` | None — kept as-is | ~15 |
| | | | **Total per notebook** | **~1,230 (per-row values are rounded; see 4.2)** |

### 4.2 NBRx / NRx / TRx notebooks (26, 27, 28)

Changes are measured against the V7 run reference (1,033 columns per notebook, run 976066249765064).

| Area | Change | Columns added | Columns removed | Net |
| --- | --- | --- | --- | --- |
| Drop product groups (#1) | Filter out the 3 V7 DROP groups (`BEXAGLIFLOZIN`, `TEKTURNA`, `TEKTURNA HCT`) | 0 | already excluded in reference | 0 |
| Diuretics split (#2) | V7 `DIURETICS` -> LOOP / THIAZIDE / K-SPARING (from claims staging) | ~15 | ~5 | +10 |
| HF drug groups (#3) | Add HF RATE CONTROL, HF VASODILATORS, CARDIAC GLYCOSIDES out of V7 `OTHERS` | ~15 | 0 | +15 |
| T1D product groups (#4) | Add 11 groups split from V7 `BASAL INSULIN`, `OTHER INSULIN`, `CGM`, `OTHERS` | ~55 | 0 | +55 |
| Running total pruning (#6) | Drop running totals for the 8 V7 P5-P6 groups | 0 | already applied in reference (8) | 0 |
| Lag window reduction (#7) | Keep only 1 and 12-month for the 8 V7 P5-P6 groups | 0 | already applied in reference (16) | 0 |
| SWITCH_FROM / ADD_ON_TO re-labelling (#20) | 73 V6-style values -> up to 46 V7 values | 0 | already applied in reference | 0 |
| SPECIALTY_GROUP_ALIGNED (#21) | Replace SPECIALTY_GROUP (6 + null) with 7 aligned values + UNKNOWN | ~40 | ~35 | +5 |
| PRODUCT_CLASS (#22) | New pivot, 22 classes x 5 | ~110 | 0 | +110 |
| INDICATION_GROUP_APP1 (#5) | 16 APP1 values (already used in reference) | 0 | 0 | 0 |
| Other 6 dimensions (#14) | AGE_GROUP, PAY_TYPE, SOURCE_OF_BUSINESS, RX_CHANNEL, HYPERTENSION_FLAG, GENDER kept unchanged | 0 | 0 | 0 |
| **Total per notebook** | | | | **~+195 (~1,230 total)** |

**Column naming convention (same as NBA 3.0):**
- PRODUCT_GROUP: `TOTAL_HCP_{METRIC}_CLAIMS_{PRODUCT_GROUP}_IN_LAST_{1,3,6,12}_MONTH`
- SPECIALTY_GROUP_ALIGNED: `TOTAL_HCP_{METRIC}_CLAIMS_SPECIALTY_GROUP_ALIGNED_{value}_IN_LAST_{1,3,6,12}_MONTH`
- SWITCH_FROM: `TOTAL_HCP_{METRIC}_CLAIMS_SWITCH_FROM_{value}_IN_LAST_{1,3,6,12}_MONTH`
- ADD_ON_TO: `TOTAL_HCP_{METRIC}_CLAIMS_ADD_ON_TO_{value}_IN_LAST_{1,3,6,12}_MONTH`
- AGE_GROUP: `TOTAL_HCP_{METRIC}_CLAIMS_AGE_GROUP_{value}_IN_LAST_{1,3,6,12}_MONTH`
- PAY_TYPE: `TOTAL_HCP_{METRIC}_CLAIMS_PAY_TYPE_{value}_IN_LAST_{1,3,6,12}_MONTH`
- SOURCE_OF_BUSINESS: `TOTAL_HCP_{METRIC}_CLAIMS_SOB_{value}_IN_LAST_{1,3,6,12}_MONTH`
- RX_CHANNEL: `TOTAL_HCP_{METRIC}_CLAIMS_CHANNEL_{value}_IN_LAST_{1,3,6,12}_MONTH`
- INDICATION_GROUP: `TOTAL_HCP_{METRIC}_CLAIMS_INDICATION_GROUP_{value}_IN_LAST_{1,3,6,12}_MONTH`
- HYPERTENSION_FLAG: `TOTAL_HCP_{METRIC}_CLAIMS_{...}_HYPERTENSION_FLAG_{value}_IN_LAST_{1,3,6,12}_MONTH`
- GENDER: `TOTAL_HCP_{METRIC}_CLAIMS_{...}_GENDER_{value}_IN_LAST_{1,3,6,12}_MONTH`
- PRODUCT_CLASS: `TOTAL_HCP_{METRIC}_CLAIMS_PRODUCT_CLASS_{value}_IN_LAST_{1,3,6,12}_MONTH`
- SWITCH_FROM / ADD_ON_TO `{value}` is the V7-aligned value (`V7_ALIGNED_VALUE`), not the raw V6-style name
- Running totals: `RUNNING_TOTAL_HCP_{METRIC}_CLAIMS_{value}` (built by `step3_lag` as `RUNNING_{col_base}`; the NBA 3.0 `_RUNNING_TOTAL` suffix match never removed them). P1-P4 PRODUCT_GROUP only; all other 11 dimensions keep running totals

### 4.4 Competitor share notebook (31)

| Area | Change | Features added | Features removed | Net |
| --- | --- | --- | --- | --- |
| SGLT2i set (#8) | Add Inpefa (5 competitors); V7 groups `FARXIGA BRAND` + `FARXIGA GENERIC`, `INVOKANA`, `JARDIANCE`, `STEGLATRO`, `INPEFA` | +1 | -4 (old 4) | -3 |
| MRA share (#9) | New: Kerendia / (Kerendia + V7 `SPIRONOLACTONE`, `EPLERENONE`, `ALDACTONE`, `INSPRA`, `CAROSPIR`) | +4 (4 windows) | 0 | +4 |
| HF drug share (#10) | New: Kerendia / (Kerendia + V7 `ENTRESTO BRAND` + `ENTRESTO GENERIC`, `VERQUVO`, `INPEFA`, `FARXIGA BRAND` + `FARXIGA GENERIC`, `JARDIANCE`) | +4 (4 windows) | 0 | +4 |
| Key column (#11) | NPI_NUMBER -> PROVIDER_ID | 0 | 0 | 0 |
| Lag windows (#12) | Add 1, 3, 6-month (currently only 12) | +35 (3 windows x 3 share groups + SGLT2i) | 0 | +35 |
| **Total** | | | | **+40** |

### 4.3 INDICATION_GROUP derivation (#5)

V6's INDICATION_GROUP was pre-computed (T2D, CKD, HF, CVD and combinations) without T1D. V7's `INDICATION_GROUP_APP1` already includes T1D, so the notebooks read `INDICATION_GROUP_APP1 AS INDICATION_GROUP` (16 values, no merging) and the Dx-mapping T1D derivation is retired:

| Group | INDICATION_GROUP_APP1 values |
| --- | --- |
| Without T1D | `T2D`, `CKD`, `HF`, `T2D + CKD`, `T2D + HF`, `CKD + HF`, `T2D + CKD + HF`, `OTHERS` |
| With T1D | `T1D`, `T1D + CKD`, `T1D + HF`, `T1D + CKD + HF`, `T1D + T2D`, `T1D + T2D + CKD`, `T1D + T2D + HF`, `T1D + T2D + CKD + HF` |

Compared with V6: the 8 CVD combinations are gone, 8 T1D groups are added, and `ALL_OTHERS` becomes `OTHERS`. The NBA 3.0 cleanup `'ALL OTHERS'` -> `'ALL_OTHERS'` no longer applies. Side effect: `SELECT DISTINCT` de-duplicates on APP1, which keeps ~0.01% more rows than the INDICATION_GROUP version.

---

## 5. Data readiness

| Data | Location | Coverage / key | Status | Gap / action | Owner |
| --- | --- | --- | --- | --- | --- |
| V7 LAAD LRx table | `kerendia_laad_based_lrx.kerendia_laad_based_lrx_v7` | 33 columns; 12 pivot dimensions pre-computed (incl. `SPECIALTY_GROUP_ALIGNED`, `PRODUCT_CLASS`, `INDICATION_GROUP_APP1`); PROVIDER_ID; NBRX, NRX, TRX; PERIOD_ID and WEEK_ENDING_DATE as DATE; Dec 2021 onward | **Ready** | Primary and only data source (replaces V6 and the pre-2023 table). Filter PRODUCT_GROUP to exclude the 3 DROP groups. | NBA team |
| V7 claims staging table | `kerendia_laad_based_lrx.kerendia_laad_based_lrx_v7_claims_stg` | Claim level: NDC_CD, PRODUCT_GROUP_V6, PRIORITY, PROVIDER_ID, SVC_DT | **Needs work** | Source for the v4 reclassifications on top of V7 (diuretics split, HF and T1D groups); confirm with data engineering how these flow into the LRx aggregates | Data engineering |
| V7 product mapping | `Product_Group_Mapping/Kerendia_Market_Basket_Product_Group_Mapping_V7.csv` | PRODUCT_NAME, PRODUCT_GROUP_V6, V7_PRODUCT_CLASS, V7_PRODUCT_GROUP, ADDED_IN_V7, TRx volume | **Ready** | Links V6 and V7 group names; input to the two tables below | NBA team |
| V7 switch/add-on mapping | `Product_Group_Mapping/Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv` | 73 rows: V6_VALUE -> V7_ALIGNED_VALUE (46 values), RULE (R1-R4), IN_V7_PRODUCT_GROUP | **Ready** | Replace SWITCH_FROM / ADD_ON_TO values before pivoting | NBA team |
| V7 product group priority | `Product_Group_Mapping/Kerendia_V7_Product_Group_Priority_2026_11_17.csv` | 67 V7 groups: PRIORITY, ACTION (56 KEEP_ALL_WINDOWS, 8 PRUNE_3M_6M_RT, 3 DROP), SOURCE | **Ready** | Use as the priority map for PRODUCT_GROUP lag pruning | NBA team |
| step23 function helper | `00_Helper_Notebooks/00_step23_function` | step2_fill_missing, step3_lag functions | **Ready** | Load via %run; same as NBA 3.0 | NBA team |
| Connection helper | `00_Helper_Notebooks/00_connection` | Spark session, imports | **Ready** | Load via %run | NBA team |
| Config helper | `00_Helper_Notebooks/00_config` | Global config, date parameters | **Ready** | Load via %run | NBA team |
| Product group mapping v4 | `Product_Group_Mapping/Kerendia_Market_Basket_Product_Group_Mapping_and_Priority_v4.csv` | 487 products -> 85 groups; KEEP (340), RECLASSIFY (70), DROP (19), ADD (3); P1-P6 | **Ready** | Source of product-level priorities for the V7 priority table and of the RECLASSIFY rules applied on top of V7 | NBA team |
| Final product mapping | `kerendia_nba_3_1_volume/final_product_mapping/` | 5 merged CSVs: Rx (367 rows/18 cols), Dx (240/19), Px (145/16), Lab (28/15), Dx Flag Additions (116/15) | **Ready** | Use for competitor share grouping and volume filters | NBA team |
| HCP universe | `kerendia_nba_3_1_volume/HCP_Universe_without_call_hcps/` | 294,727 HCPs; PROVIDER_ID; C1-C5 flags | **Ready** | Inner-join on PROVIDER_ID | NBA team |
| Claims cohorts | `kerendia_nba_3_1_volume/cohorts/claims/cohorts.parquet` | 28 cohorts (c1-c28); cohort_id, prediction_month, lookback_start_date, lookback_end_date | **Ready** | Cross-join with HCP universe; filter claims to each cohort's lookback window | NBA team |
| Cohort helper notebooks | `00_Helper_Notebooks/00_cohort_config`, `00_cohort_generation` | Parameters, CohortGenerator API | **Ready** | Load via %run in feature notebooks | NBA team |
| TREATMENT_CATEGORY | `Kerendia_Rx_Final_Product_Mapping.csv` column | Drug class per product (SGLT2, MRA, ACE/ARB, etc.) | **Ready** | Use for competitor share grouping (#8-#10) | NBA team |
| DM_TYPE / HF_TYPE | `Kerendia_Dx_Final_Product_Mapping.csv` columns | T1D, T2D, OTHER per diagnosis code; HFPEF_PROXY, HFREF_PROXY per HF code | **Not needed for indications** | `INDICATION_GROUP_APP1` already includes T1D (#5); keep for future HF-type features | NBA team |
| CKD staging | `Kerendia_Dx_Final_Product_Mapping.csv` columns | CKD_STAGE (0-5), CKD_SUBSTAGE (3a, 3b) | **Ready** | Enables stage-specific features (not yet a recommendation; future enhancement) | NBA team |
| Lab staging | `Kerendia_Lab_Final_Product_Mapping.csv` columns | STAGE_CUTOFFS for eGFR and UACR | **Ready** | Enables lab-based CKD staging (future enhancement) | NBA team |
| Volume metrics | `Kerendia_Rx_Final_Product_Mapping.csv` columns | providers_total, nbrx_total per product | **Ready** | Use for filtering low-volume products before pivoting | NBA team |

---

## 6. Work plan

Each phase ends with a gate (section 8). Phases 2 and 3 can run in parallel with phase 1.

| Phase | Content | Main tasks | Experiments | Depends on |
| --- | --- | --- | --- | --- |
| **0. Foundations** | Set up helpers, mappings, and cohort pipeline | %run 00_connection, 00_config, 00_step23_function; load V7 table (single source); load v4 mapping, V7 product mapping, V7 switch/add-on mapping, V7 priority table and final product mapping CSVs; load HCP universe and 28 cohorts; cross-join HCP universe with cohorts | E0, E1 | Helpers loaded; mappings reviewed |
| **1. PRODUCT_GROUP pivot update** | Apply all 3.1 changes to PRODUCT_GROUP pivot only | Use V7 PRODUCT_GROUP; drop the 3 V7 DROP groups; apply v4 reclassifications on top of V7 from the claims staging table (split diuretics; HF drugs out of OTHERS; 11 T1D product groups); apply V7 priority-based running total and lag window pruning after step3_lag | E2, E3 | Phase 0; claims staging derivation agreed with data engineering |
| **2. V7 dimension changes** | INDICATION_GROUP_APP1, SPECIALTY_GROUP_ALIGNED, PRODUCT_CLASS, SWITCH/ADD_ON re-labelling | Read `INDICATION_GROUP_APP1 AS INDICATION_GROUP`; replace SPECIALTY_GROUP with SPECIALTY_GROUP_ALIGNED; add PRODUCT_CLASS pivot; replace SWITCH_FROM / ADD_ON_TO with `V7_ALIGNED_VALUE` | E4, E4b, E4c | Phase 0 (parallel with phase 1) |
| **3. Competitor share update** | Update notebook 31 | Move to V7 group names; add Inpefa to SGLT2i set (5 competitors); add MRA share; add HF drug share (Entresto brand + generic); switch NPI_NUMBER to PROVIDER_ID; add 1/3/6-month windows; use step2_fill_missing and step3_lag | E5, E6 | Phase 0 (parallel with phase 1) |
| **4. All 12 pivots + cohort integration** | Wire all 12 pivot dimensions and 28-cohort pipeline | Pivot by all 12 V7 dimensions; combine into df_spine; call step2_fill_missing; call step3_lag with [1, 3, 6, 12]; apply priority pruning to PRODUCT_GROUP columns; for each cohort, select features at cohort lookback_end_date; join with HCP x cohort; save keyed on HCP_COHORT_ID | E7, E8 | Phases 1, 2, 3 |
| **5. Freeze** | Final block and documentation | Feature list frozen in config; inference run reproduces training columns; documentation updated | G5 | Phase 4 |

---

## 7. How NBRx/NRx/TRx and competitor share fit in the model

| | NBRx/NRx/TRx (notebooks 26/27/28) | Competitor share (notebook 31) |
| --- | --- | --- |
| What it measures | HCP's prescription volume per dimension (product group, aligned specialty, switch, add-on, age, pay type, source of business, channel, indication (APP1), hypertension, gender, product class) | Kerendia's market share vs competitors (SGLT2i, MRA, HF drugs) |
| Grain | PROVIDER_ID x SVC_DT_M (month level) -> joined to HCP_COHORT_ID | PROVIDER_ID x SVC_DT_M -> joined to HCP_COHORT_ID |
| Pivot dimensions | 12 (all from V7) | 1 (V7 PRODUCT_GROUP for competitor grouping) |
| Lag windows | 1, 3, 6, 12 months (P1-P4); 1, 12 months (P5-P6, PRODUCT_GROUP only) | 1, 3, 6, 12 months (all share groups) |
| Running totals | P1-P4 only (PRODUCT_GROUP, V7 priority table); all values (other 11 dimensions) | Not applicable (share is a ratio) |
| Computation engine | step2_fill_missing + step3_lag from 00_step23_function | step2_fill_missing + step3_lag from 00_step23_function |
| Output size | ~1,230 columns per notebook | ~24 share features |
| Key to model | PROVIDER_ID -> HCP_COHORT_ID (cross-join with cohorts) | PROVIDER_ID -> HCP_COHORT_ID |
| Output path | `kerendia_nba_3_1_volume/notebook_output/hcp_features/{nbrx,nrx,trx}_features/` | `kerendia_nba_3_1_volume/notebook_output/hcp_features/competitor_share_features/` |

---

## 8. Experiments and readiness gates

All experiments use the NBA 3.1 HCP-level model, target and validation split; only the NBRx/NRx/TRx and competitor share block changes.

| Exp. | Block | Question |
| --- | --- | --- |
| E0 | NBA 3.0 block (V6, 11 dimensions, 74 groups, ~1,337 cols per notebook, 4 competitor features) | Baseline |
| E1 | V7 block: V7 PRODUCT_GROUP with 3 DROP groups removed, SWITCH_FROM / ADD_ON_TO re-labelled, INDICATION_GROUP_APP1 (reference run, 1,033 cols) | Effect of moving from V6 to V7 |
| E2 | E1 + v4 reclassifications on top of V7 (diuretics split + T1D/HF new product groups) | Does disease-specific grouping add value? |
| E3 | E2 + V7 P5-P6 running total and lag window pruning | Does reducing low-priority columns improve or hurt? |
| E4 | E1 with INDICATION_GROUP_APP1 vs V7 without T1D groups | Does T1D distinction add value? |
| E4b | E1 with SPECIALTY_GROUP_ALIGNED instead of SPECIALTY_GROUP | Does assigning NP/PA to their specialty help? |
| E4c | E1 + PRODUCT_CLASS pivot | Do class-level features add value beyond product groups? |
| E5 | E0 competitor block on V7 names + Inpefa + MRA share + HF drug share | Do new competitor shares add value? |
| E6 | E5 + 1/3/6-month windows + PROVIDER_ID key | Do shorter windows and key alignment improve? |
| E7 | Best NBRx/NRx/TRx + best competitor share, all 28 cohorts, all 12 dimensions | Does the cohort pipeline reproduce training columns? |
| E8 | Best so far, trained on different cohort splits | Is importance stable across time folds? |

**Measures:** NBA 3.1 validation metric; SHAP share of NBRx/NRx/TRx families; rank of the best NBRx and competitor share features; number of features kept; stability of importance across time folds; and, for each kept feature, whether it maps to a product group, drug class or share group the business recognises.

| Gate | Ready when |
| --- | --- |
| G0 | V7 table loaded; v4, V7 product, switch/add-on and priority mappings reviewed; V7 DROP groups excluded; final_product_mapping CSVs loaded; CohortGenerator configured; E0 and E1 run |
| G1 | V7 priority pruning and v4 reclassifications applied to all 3 notebooks; diuretics split verified against claims staging; T1D/HF groups added; E2 and E3 compared with E1 |
| G2 | INDICATION_GROUP_APP1 read (16 values); SPECIALTY_GROUP_ALIGNED and PRODUCT_CLASS pivoted; SWITCH_FROM / ADD_ON_TO re-labelled (all values in the 46 aligned set); E4, E4b, E4c run |
| G3 | Competitor share notebook updated with Inpefa, MRA share, HF drug share; PROVIDER_ID key; 1/3/6-month windows; E5 and E6 run |
| G4 | All 28 cohorts wired; per-cohort output verified; training columns reproduced at inference; E7 run |
| **G5 (freeze)** | E8 run; stability checked; final feature list frozen in config; documentation updated |

---

## 9. Roles

| Area | NBA team | Data engineering | Brand team |
| --- | --- | --- | --- |
| V7 table, claims staging, helpers, step2/step3 | Uses V7; helpers as-is from 3.0 | Maintains V7 and claims staging |  |
| Product mapping v4, V7 mappings (switch/add-on, priority), DROP/RECLASSIFY rules | Builds and applies | Reviews |  |
| Final product mapping CSVs | Uses for T1D and competitor grouping | Maintains in volume |  |
| T1D/HF product group additions | Builds the new pivot columns |  | Confirms clinical relevance |
| INDICATION_GROUP_APP1, SPECIALTY_GROUP_ALIGNED, PRODUCT_CLASS | Pivots from V7 | Maintains the V7 columns |  |
| Competitor share updates (Inpefa, MRA, HF) | Builds the new share features |  | Confirms competitor set |
| Cohort pipeline integration | Implements CohortGenerator cross-join | Configures cohort parameters |  |
| Experiments, gates, freeze | Owns | Reviews | Reviews results |

---

## 10. Risks

| Risk | Effect | Mitigation |
| --- | --- | --- |
| T1D product groups are sparse (insulin/CGM/pumps) | Many near-zero columns in PRODUCT_GROUP pivot | Let feature selection drop them; P4 priority ensures they get full lag windows |
| New product groups and PRODUCT_CLASS increase columns | ~+195 columns per notebook vs the V7 reference (~1,230 total) | V7 priority pruning on PRODUCT_GROUP; let feature selection drop sparse classes and groups |
| v4 reclassifications need product-level data that the V7 LRx table lacks | Diuretics split, HF and T1D groups cannot be derived from V7 PRODUCT_GROUP alone | Derive from `kerendia_laad_based_lrx_v7_claims_stg` (NDC_CD -> v4 mapping); agree with data engineering; if not feasible, fall back to V7 PRODUCT_GROUP as-is |
| V6 and V7 indication and product features are not comparable | INDICATION_GROUP_APP1 has T1D groups and no CVD; product groups are renamed or split | Compare against the V7 reference (E1), not the V6 baseline (E0), for V7 changes |
| Two switch/add-on aligned labels are not V7 PRODUCT_GROUP names | `ENTRESTO` and `EMPAGLIFLOZIN_JARDIANCE COMBOS` columns do not match product group columns | Documented as combined labels (rule R4); keep as-is |
| Competitor share with 5 SGLT2i is unstable for small HCPs | Inflated or zero share | Apply minimum volume threshold (e.g., total NBRx >= 10) before computing share |
| Cohort cross-join produces ~8.25M rows (294K x 28) | Memory and compute pressure | Process per-cohort in a loop; save intermediate parquet per cohort |
| Product mapping CSVs use LIST type with pipe-separated values | Requires parsing to expand clubbed products | Parse at load time; join on CLUB_ID for clubbed rows and MATCH_VALUE for NAME rows |
| V7 table is very large | Compute pressure | Filter to HCP universe early; process per-cohort |

---

## 11. Next actions

| # | Action | Owner |
| --- | --- | --- |
| 1 | Review this plan with the NBA and data engineering teams | NBA team |
| 2 | Load helpers: 00_connection, 00_config, 00_step23_function, 00_cohort_config | NBA team |
| 3 | Load V7 table (single source) and exclude the 3 V7 DROP groups from PRODUCT_GROUP | NBA team |
| 4 | Split V7 DIURETICS into LOOP / THIAZIDE / K-SPARING using the v4 mapping on the V7 claims staging table | NBA team, data engineering |
| 5 | Add 11 T1D product groups and 3 HF drug groups from the v4 mapping on top of V7 PRODUCT_GROUP | NBA team, data engineering |
| 6 | Apply V7 priority-based running total and lag window pruning to PRODUCT_GROUP (`Kerendia_V7_Product_Group_Priority_2026_11_17.csv`) | NBA team |
| 7 | Read `INDICATION_GROUP_APP1 AS INDICATION_GROUP`; replace SPECIALTY_GROUP with SPECIALTY_GROUP_ALIGNED; add PRODUCT_CLASS; re-label SWITCH_FROM / ADD_ON_TO with `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv` | NBA team |
| 8 | Pivot by all 12 V7 dimensions; combine into df_spine; call step2_fill_missing and step3_lag | NBA team |
| 9 | Update competitor share notebook: V7 group names, add Inpefa, MRA share, HF drug share, PROVIDER_ID, 1/3/6-month windows | NBA team |
| 10 | Wire all 4 notebooks to the 28-cohort pipeline via CohortGenerator | NBA team |
| 11 | Save output to `kerendia_nba_3_1_volume/notebook_output/hcp_features/` | NBA team |
| 12 | Run E0-E8 experiments and compare with NBA 3.0 baseline | NBA team |
| 13 | Freeze final feature list in config and update documentation | NBA team |

---

## 12. Spark Connect compatibility: code patterns and fixes (learned during job runs)

The NBA 3.1 notebooks run on serverless compute with Spark Connect, which differs from classic Spark in several ways. The following errors were encountered and fixed during the job pipeline test and full universe runs. **When regenerating notebooks from this plan, apply all of these patterns to avoid repeating the same failures.**

### 12.1 %run must be one per cell

**Error:** `Failed to parse %run command: string matching regex '$[\w_]+' expected but '%' found`

**Cause:** Databricks `%run` cell magic only supports ONE notebook per cell. Multiple `%run` commands in the same cell cause a parse error.

**Fix:** Put each `%run` in its own cell, as the very first line of that cell (no comments before it). Example:

```
Cell 1: %run "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_connection"
Cell 2: %run "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_config"
Cell 3: %run "/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_step23_function"
Cell 4: # Configuration cell (imports, constants, widgets)
```

### 12.2 StorageLevel import

**Error:** `ImportError: cannot import name 'StorageLevel' from 'pyspark.sql'`

**Cause:** In Spark Connect, `StorageLevel` is not available in `pyspark.sql`.

**Fix:** Import from `pyspark.storagelevel`:
```python
from pyspark.storagelevel import StorageLevel
```

### 12.3 HCP universe is parquet, not Delta

**Error:** `DELTA_MISSING_TRANSACTION_LOG: Incompatible format detected`

**Cause:** The HCP universe at `HCP_Universe_without_call_hcps/` is stored as parquet files, not as a Delta table.

**Fix:** Use `spark.read.parquet(HCP_UNIVERSE_PATH)`, not `spark.read.format("delta").load(HCP_UNIVERSE_PATH)`.

### 12.4 PERIOD_ID is a DATE column

**V7 note:** in V7 both `PERIOD_ID` and `WEEK_ENDING_DATE` are DATE columns. The current notebooks format them with `date_format(..., 'yyyyMMdd')` in the SELECT so the downstream NBA 3.0 code is unchanged, and filter with `WEEK_ENDING_DATE >= DATE'2023-01-01'`.

**Error:** `CAST_INVALID_INPUT: The value '20200101' of the type STRING cannot be cast to DATE` and `CANNOT_PARSE_TIMESTAMP: Text '2023-10-27' could not be parsed at index 4`

**Cause:** The V6 table's `PERIOD_ID` column is a DATE type (stored as `2023-10-27`), not a string in `yyyyMMdd` format. The NBA 3.0 code used `substring('PERIOD_ID', 1, 4)` which passed a literal string instead of a column reference, and `F.to_date(F.unix_timestamp(...).cast('timestamp'))` which fails in Spark Connect.

**Fix:** Use `F.trunc()` directly on the DATE column:
```python
hcp_lrx_claims = hcp_lrx_claims.withColumn("SVC_DT_M", F.trunc(col("PERIOD_ID"), 'month'))
```
Do NOT use:
- `substring('PERIOD_ID', 1, 4)` (passes a literal string, not a column)
- `F.to_date(F.unix_timestamp(col, 'yyyyMMdd').cast('timestamp'))` (fails in Spark Connect)
- `F.to_date(col('PERIOD_ID').cast('string'), 'yyyyMMdd')` (PERIOD_ID is already a DATE, not yyyyMMdd string)

Also, do NOT add `WHERE PERIOD_ID >= '20200101'` to the SQL query -- this causes a cast error because PERIOD_ID is a DATE and '20200101' is not a valid date string.

### 12.5 Python sum() intercepted by Spark Connect

**Error:** `PySparkTypeError: Argument 'col' should be Column or str, got generator`

**Cause:** In Spark Connect, the built-in `sum()` function is intercepted as `F.sum()` (Spark SQL aggregate function), which expects a single Column or str, not a generator of columns. The NBA 3.0 competitor notebook used `sum(when(col(c).isNotNull(), col(c)).otherwise(0) for c in col_list)` for row-wise column addition.

**Fix:** Use `reduce()` with `+` and `F.coalesce()`:
```python
from functools import reduce
df = df.withColumn('TOTAL', reduce(lambda a, b: a + b, [F.coalesce(col(c), F.lit(0)) for c in col_list]))
```

### 12.6 Do not unpersist cached DataFrames before all downstream uses

**Error:** `CACHE_DATAFRAME_ACCESS_AFTER_UNCACHE: This DataFrame, or a DataFrame it was derived from, has been uncached and can no longer be accessed`

**Cause:** The NBA 3.1 code called `hcp_lrx_claims.unpersist()` after building `df_spine` from pivot DataFrames derived from `hcp_lrx_claims`. When `step2_fill_missing(df_spine, ...)` later tried to materialize `df_spine`, it needed to recompute from `hcp_lrx_claims` lineage, which was already uncached.

**Fix:** Do NOT call `unpersist()` on a cached DataFrame until ALL downstream DataFrames derived from it have been fully materialized (written to disk). Simply remove the `unpersist()` call -- the cache is cleaned up when the notebook ends.

### 12.7 Clean column names after pivot (Delta compatibility)

**Error:** `DELTA_INVALID_CHARACTERS_IN_COLUMN_NAMES: Found invalid character(s) among ' ,;{}()\n\t=' in the column names`

**Cause:** Pivot column names from V6's `PRODUCT_GROUP` dimension contain spaces (e.g., `CANAGLIFLOZIN_INVOKANA COMBOS`, `MINERALOCORTICOID RECEPTOR ANTAGONISTS`). After `step3_lag` processes these, the lag columns inherit the spaces (e.g., `CANAGLIFLOZIN_INVOKANA COMBOS_IN_LAST_1_MONTH`). Delta does not allow spaces in column names.

**Fix:** Apply a `clean_col_name()` function to all pivot column names immediately after pivoting, before any downstream processing:
```python
def clean_col_name(c):
    return c.replace(", ", " ").replace("+", "and").replace("/", " or ").replace("-", "_").replace(" ", "_").replace("__", "_").replace("(", "").replace(")", "").replace("&", "").upper()

df_pivot = df_pivot.select([F.col(c).alias(clean_col_name(c)) if c not in index_cols else col(c) for c in df_pivot.columns])
```
Also clean the competitor group names used for column matching:
```python
cleaned_groups = [clean_col_name(c) for c in all_competitor_groups]
cols = [c for c in df.columns if any(cg in c for cg in cleaned_groups)]
```

### 12.8 Helper notebook paths

The NBA 3.0 helper notebooks are used as-is (they are not copied to the 3.1 dev folder):

| Helper | Path |
| --- | --- |
| 00_connection | `/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_connection` |
| 00_config | `/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_config` |
| 00_step23_function | `/Workspace/Users/wenjie.chen@bayer.com/kerendia_nba_3_0_develop/NBA 3.0 Ops - Pipeline/00_Helper_Notebooks/00_step23_function` |

The `00_cohort_config` notebook is NOT needed for the feature notebooks -- cohorts are loaded directly from `cohorts.parquet` at `kerendia_nba_3_1_volume/cohorts/claims/cohorts.parquet`.

### 12.9 Summary table: errors and fixes

| # | Error | Root cause | Fix |
| --- | --- | --- | --- |
| 1 | `Failed to parse %run command` | Multiple %run in one cell | One %run per cell |
| 2 | `ImportError: StorageLevel from pyspark.sql` | Wrong import path | `from pyspark.storagelevel import StorageLevel` |
| 3 | `DELTA_MISSING_TRANSACTION_LOG` | HCP universe is parquet, not Delta | `spark.read.parquet()` |
| 4 | `CAST_INVALID_INPUT: '20200101' cannot be cast to DATE` | PERIOD_ID is DATE type; substring on literal string | `F.trunc(col("PERIOD_ID"), 'month')` |
| 5 | `PySparkTypeError: sum() got generator` | Spark Connect intercepts sum() as F.sum() | `reduce(lambda a, b: a + b, [...])` |
| 6 | `CACHE_DATAFRAME_ACCESS_AFTER_UNCACHE` | unpersist() called before downstream use | Remove unpersist() call |
| 7 | `DELTA_INVALID_CHARACTERS_IN_COLUMN_NAMES` | Spaces in pivot column names | Apply clean_col_name() after pivot |
| 8 | `File not found: 00_cohort_config` | Not needed; cohorts loaded from parquet | Remove %run 00_cohort_config |
