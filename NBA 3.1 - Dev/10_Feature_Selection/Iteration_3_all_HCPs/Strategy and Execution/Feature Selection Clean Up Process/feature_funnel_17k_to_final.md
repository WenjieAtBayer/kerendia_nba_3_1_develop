# NBA 3.1 Feature Selection – Iteration 3 (all HCPs): From 17,384 Features to the Final Lists

How the features go from the full Combine table to the final lists of each model, which features are removed at each step and why. Run `combined_2026_11_26_full`, sample `all_hcps_5_train_months` (294,726 HCPs, 5 training months c1-c24 per HCP + test months c25-c26).

Status on 2026-11-30: statistical clean-up v2 (254.4 minutes) and the full model-based run (job run 196860316383543) both finished successfully. This file covers the whole journey, including the full clean-up analysis.

---

## Where to find things

All paths start at `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/`.

| What | Where |
| --- | --- |
| Feature dictionary (17,384 features, with category) | `hcp_combined/kerendia_nba_3_1_hcp_feature_dictionary` |
| **One row per feature: what happened to it at every step** | `feature_selection_audit.csv`, in this folder (`Strategy and Execution/Feature Selection Clean Up Process/`) |
| Statistical clean-up outputs (step 2) | `feature_selection/_sample_all_hcps_5_train_months/statistical_v2/` |
| Model-based selection outputs (step 3) | `feature_selection/_sample_all_hcps_5_train_months/model_based/<writers, non_writers, all>/` |
| One model vs two models comparison (step 4) | `feature_selection/_sample_all_hcps_5_train_months/model_based/comparison/` |
| NBA 3.0 feature match | `00_nba_3_0_752_features_in_3_1.csv` (`Iteration_3_all_HCPs/Strategy and Execution/NBA 3.0 752 Feature List/`) |
| Rx product basket | `final_product_mapping/Kerendia_Rx_Final_Product_Mapping_2026_11_13.csv` (volume root) |

Columns of `feature_selection_audit.csv` (17,384 rows):

| Column | Content |
| --- | --- |
| `FEATURE`, `CATEGORY`, `FEATURE_FAMILY`, `SOURCE_NOTEBOOK` | Feature name, category, family (the dictionary sub-category, e.g. Rx claims, NBRX, DX frequency) and the notebook that builds it |
| `IN_CLEANUP_SCOPE` | True for Claims, Patient events, Rx market; False for pass-through categories |
| `NBA_3_0_PROTECTED`, `NBA_3_0_NAME` | Protected because it matches an NBA 3.0 final feature, and the 3.0 name |
| `WRITERS_STATUS` / `NON_WRITERS_STATUS` | kept, removed or pass_through |
| `..._REMOVED_AT`, `..._REASON` | The rule that removed it and a plain-language reason with the actual value (e.g. "Removed: low fill (non-default value in 0.83% of rows; limit 1%)") |
| `..._COPY_OF`, `..._RHO_WITH_COPY` | For near-copies: the kept feature it copies and their correlation |
| `..._FILL_SHARE`, `..._TOP_VALUE_SHARE` | Share of rows with a non-default value, share of the most common value |
| `..._FLAG_NO_SIGNAL`, `..._FLAG_UNSTABLE` | The two clean-up flags (nothing removed) |
| `KEPT_FOR` | both, writers only, non-writers only, or neither (removed for both) |
| `MODEL_RANK_<segment>_<loss>` | Full SHAP rank in each of the 6 models, ordered only by mean absolute SHAP (1 = most important; empty = not a candidate). No cap: every candidate has a rank |
| `MODEL_SHAP_PCT_<segment>_<loss>` | SHAP importance % = the feature's mean absolute SHAP / sum over all candidates x 100 (the 500 shadow features are not included). Adds up to 100% per model |
| `MODEL_SELECTED_<segment>_<loss>` | True if the feature beats the noise bar in at least 3 of 5 folds |

Counts in the file: kept for both 7,774, writers only 2,049, non-writers only 1,346, removed for both 6,215.

---

## The journey in one picture

| Step | Writers | Non-writers | All HCPs (one model) |
| --- | --- | --- | --- |
| 0. Combine table | 17,384 | 17,384 | 17,384 |
| 1. Split: clean-up scope / pass-through | 16,445 / 939 | 16,445 / 939 | |
| 2. After statistical clean-up (+ pass-through) | 9,823 | 9,120 | 11,169 (both lists combined) |
| 3. Selected by the model, Poisson | 106 | 144 | 135 |
| 3. Selected by the model, Tweedie | 105 | 77 | 198 |

Source: feature dictionary, `statistical_v2/funnel.csv`, `model_based/<segment>/feature_importance_<loss>.csv`; all counts rechecked in `feature_selection_audit.csv`.

---

## Step 1. Which features go through the clean-up

Only the three large, repetitive categories go through the statistical clean-up. The others are smaller and more varied, so they go straight to the model step ("pass-through").

| Category | Features | Path |
| --- | --- | --- |
| Claims | 8,458 | Clean-up |
| Patient events | 4,687 | Clean-up |
| Rx market | 3,300 | Clean-up |
| Promotional - non-personal | 520 | Pass-through |
| Static HCP | 142 | Pass-through |
| Promotional - personal | 128 | Pass-through |
| Veeva Link | 84 | Pass-through |
| Market access | 62 | Pass-through |
| Derived in combine | 3 | Pass-through |
| **Total** | **17,384** | 16,445 clean-up + 939 pass-through |

Source: feature dictionary, `CATEGORY`.

**NBA 3.0 protection.** 3.1 features that match an NBA 3.0 final feature ("Same name", "Renamed" or "Close substitute" in `00_nba_3_0_752_features_in_3_1.csv`) are never removed in the clean-up: 415 in the clean-up scope + 27 in the pass-through set = 442.

---

## Step 2. Statistical clean-up (run separately for writers and non-writers)

**Training data per group** (training months c1-c24, with sample weights)

| Group | Train rows | Train doctors | Weighted rows | Train NBRx | Rows with NBRx | Test rows (c25-c26) | Test rows with NBRx |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Writers | 112,574 | 38,658 | 540,355 | 31,740 | 19,143 (17.0%) | 56,817 | 9,482 |
| Non-writers | 1,361,056 | 286,102 | 6,533,069 | 7,583 | 6,718 (0.49%) | 532,635 | 3,809 |

Source: `statistical_v2/group_summary.csv`. Non-writers have 12x more rows but only about a quarter of the NBRx, so their target is very sparse.

**Rules and removals.** Four removal rules, applied in order, and two flags that do not remove anything:

| Rule | Type | Removes or flags a feature when | Writers | Non-writers |
| --- | --- | --- | --- | --- |
| 1 Constant | Removal | It has the same value in every row | 289 | 193 |
| 2 Near-constant | Removal | One value covers at least 99.5% of (weighted) rows | 1,619 | 2,725 |
| 3 Low fill | Removal | It is non-zero (non-default) in under 1% of rows | 705 | 930 |
| 4 Near-copy | Removal | Rank correlation at least 0.95 with a stronger feature that is kept (20,000-row sample) | 4,948 | 4,416 |
| **Removed** | | | **7,561 (46.0%)** | **8,264 (50.3%)** |
| **Kept** | | | **8,884** | **8,181** |
| 5 No signal | Flag only | Linear (weighted Spearman) and non-linear (correlation ratio, 10 bins) link to NBRx both below the noise bar | 1,287 | 1,351 |
| 6 Unstable | Flag only | Link to NBRx not repeated in both halves of the doctors | 115 | 65 |
| + Pass-through | | | 939 | 939 |
| **List for the model step** | | | **9,823** | **9,120** |

Source: `statistical_v2/funnel.csv`, `feature_stats_<group>.csv` (column `REMOVED_AT`).

Noise bar = 99th percentile of the links after shuffling NBRx between doctors: writers rho 0.0114 / eta 0.0160, non-writers rho 0.0037 / eta 0.0046 (source: `statistical_v2/run_summary.json`). Flagged features are not removed, because a feature with no single-feature link can still help in combination; the model step decides.

* **Most removals are near-copies** (step 4): the same measure in a neighbouring time window (1/3/6/12 months, running totals), a percentage version of a count, or LAAD TRx vs IQVIA claim counts. The kept feature carries the same information.
* **Non-writers lose more to steps 2-3** (3,655 vs 2,324): for doctors who never wrote Kerendia many claim and event features are almost always zero.

**Removals and results by category**

| Group | Category | Features | 1 Constant | 2 Near-constant | 3 Low fill | 4 Near-copy | Kept | Kept % | Flag no signal | Flag unstable |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Writers | Claims | 8,458 | 124 | 773 | 262 | 3,357 | 3,942 | 46.6% | 187 | 12 |
| Writers | Patient events | 4,687 | 23 | 425 | 313 | 785 | 3,141 | 67.0% | 984 | 100 |
| Writers | Rx market | 3,300 | 142 | 421 | 130 | 806 | 1,801 | 54.6% | 116 | 3 |
| Non-writers | Claims | 8,458 | 62 | 1,284 | 321 | 3,039 | 3,752 | 44.4% | 265 | 7 |
| Non-writers | Patient events | 4,687 | 21 | 804 | 473 | 626 | 2,763 | 59.0% | 915 | 57 |
| Non-writers | Rx market | 3,300 | 110 | 637 | 136 | 751 | 1,666 | 50.5% | 171 | 1 |

Source: `statistical_v2/category_summary.csv`. Claims has the most near-copies. Patient events keeps the highest share but carries most of the "no signal" and "unstable" flags: these are the weakest kept features.

**Near-copies**

| Group | Near-copies removed | Distinct kept "parents" | Median abs. rho |
| --- | --- | --- | --- |
| Writers | 4,948 | 3,407 | 0.98 |
| Non-writers | 4,416 | 3,120 | 0.983 |

| Group | Removed feature | Copy of (kept) | Rho |
| --- | --- | --- | --- |
| Writers | `TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH` | `KERENDIA_NBRX_IN_LAST_12_MONTH` | 0.974 |
| Writers | `KERENDIA_TRX_IN_LAST_3_MONTH` | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` | 1.000 |
| Non-writers | `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH` | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH` | 0.999 |

Source: `statistical_v2/near_copies_<group>.csv`. After step 4 the highest correlation between two kept features is just under the 0.95 cut (0.94996 writers, 0.94999 non-writers).

**Protected NBA 3.0 features**

| Group | Protected in scope | Kept although a rule would remove them | Would be removed at |
| --- | --- | --- | --- |
| Writers | 415 | 108 | near-copy 107, near-constant 1 |
| Non-writers | 415 | 106 | near-copy 98, constant 4, low fill 3, near-constant 1 |

Source: `feature_stats_<group>.csv` (`PROTECTED_WOULD_BE_REMOVED_AT`). Almost all are near-copies of another 3.1 feature (redundant, not empty). The 7 non-writer protected features that are constant or low fill cannot help the non-writer model and could be reviewed.

**Strongest single-feature signals (kept features, top 5)**

| Group | Feature | Rho | Eta |
| --- | --- | --- | --- |
| Writers | `KERENDIA_NBRX_IN_LAST_12_MONTH` | 0.393 | 0.430 |
| Writers | `TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH` | 0.387 | 0.427 |
| Writers | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | 0.381 | 0.412 |
| Writers | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS` | 0.380 | 0.410 |
| Writers | `KERENDIA_NBRX_IN_LAST_6_MONTH` | 0.379 | 0.426 |
| Non-writers | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH` | 0.094 | 0.086 |
| Non-writers | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` | 0.094 | 0.086 |
| Non-writers | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH` | 0.093 | 0.084 |
| Non-writers | `KERENDIA_NBRX_IN_LAST_12_MONTH` | 0.086 | 0.083 |
| Non-writers | `RUNNING_TOTAL_RX_CLAIMS_KERENDIA` | 0.086 | 0.076 |

Source: `feature_stats_<group>.csv` (`RHO`, `ETA`). Writers' links are far stronger than non-writers' (about 0.39 vs 0.09), because for non-writers NBRx is a rare first prescription. For non-writers the strongest signals are Kerendia claims seen before the HCP counts as a writer: early signs of adoption.

**Lists passed to the model step**

| List | Features |
| --- | --- |
| Writers | 9,823 (8,884 clean-up + 939 pass-through) |
| Non-writers | 9,120 (8,181 clean-up + 939 pass-through) |
| In both lists | 7,774 |
| Writers only / non-writers only | 2,049 / 1,346 |
| **All-HCP model (either list)** | **11,169** |

Source: `statistical_v2/selected_features_<group>.csv`.

---

## Step 3. Model-based selection

For each segment, LightGBM is trained with two loss functions (Poisson, Tweedie) on 5 folds split by doctor. 500 "fake" features (real features with shuffled values) are added. A feature is **selected when its SHAP importance is higher than the best of the 500 fake features in at least 3 of the 5 folds**.

| Model | Candidates | Used by the model at least a little | Beat the fake features in at least 1 fold | **Selected (3+ folds)** | NBA 3.0 features selected (of 442) |
| --- | --- | --- | --- | --- | --- |
| Writers, Poisson | 9,823 | 7,193 | 314 | **106** | 19 |
| Writers, Tweedie | 9,823 | 6,110 | 379 | **105** | 17 |
| Non-writers, Poisson | 9,120 | 4,330 | 461 | **144** | 9 |
| Non-writers, Tweedie | 9,120 | 5,067 | 272 | **77** | 1 |
| All HCPs, Poisson | 11,169 | 6,152 | 346 | **135** | 13 |
| All HCPs, Tweedie | 11,169 | 5,390 | 702 | **198** | 19 |

Source: `model_based/<segment>/feature_importance_<loss>.csv` (`MEAN_ABS_SHAP`, `FOLDS_BEATING_SHADOWS`, `SELECTED`, `PROTECTED_3_0`), `run_summary.json`.

**Why the lists are much shorter than NBA 3.0 (752).** NBA 3.0 kept a fixed number of top features by SHAP (the method takes the top 1,000), so a feature could be kept for its rank even if it adds little. Here a feature must beat random noise, and the bar is the *best* of 500 fake features, repeated across folds. The models use thousands of features a little, but only 77-198 per model are clearly above noise. Similar features also split the credit: the model leans on one of them, and the others look weak.

**Selected features by category**

| Model | Claims | Rx market | Patient events | Promotional - personal | Promotional - non-personal | Static HCP | Veeva Link |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Writers, Poisson | 47 | 27 | 13 | 11 | 1 | 7 | 0 |
| Writers, Tweedie | 47 | 25 | 13 | 12 | 0 | 8 | 0 |
| Non-writers, Poisson | 60 | 22 | 10 | 23 | 10 | 17 | 2 |
| Non-writers, Tweedie | 29 | 8 | 3 | 11 | 5 | 18 | 3 |
| All HCPs, Poisson | 54 | 28 | 9 | 23 | 5 | 15 | 1 |
| All HCPs, Tweedie | 77 | 41 | 15 | 25 | 10 | 27 | 3 |

No Market access feature is selected by any model.

**Top 5 selected features**

| Model | Top 5 (by SHAP rank) |
| --- | --- |
| Writers (both losses) | `KERENDIA_NBRX_IN_LAST_12_MONTH`, `KERENDIA_NBRX_IN_LAST_6_MONTH`, `FLD_DAYS_SINCE_LAST_INT`, `RUNNING_TOTAL_PATIENTS_START_KERENDIA`, `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` |
| Non-writers, Poisson | `FLD_DAYS_SINCE_LAST_INT`, `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH`, `RUNNING_TOTAL_RX_CLAIMS_KERENDIA`, `FLD_MAIN_REP_SHARE_12M`, `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` |
| Non-writers, Tweedie | `FLD_DAYS_SINCE_LAST_INT`, `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH`, `RUNNING_TOTAL_RX_CLAIMS_KERENDIA`, `FLD_MAIN_REP_SHARE_12M`, `DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M` |
| All HCPs, Poisson | `KERENDIA_NBRX_IN_LAST_12_MONTH`, `KERENDIA_NBRX_IN_LAST_6_MONTH`, `FLD_DAYS_SINCE_LAST_INT`, `RUNNING_TOTAL_PATIENTS_START_KERENDIA`, `MONTHS_SINCE_FIRST_KERENDIA_RX` |
| All HCPs, Tweedie | `KERENDIA_NBRX_IN_LAST_12_MONTH`, `RUNNING_TOTAL_PATIENTS_START_KERENDIA`, `FLD_DAYS_SINCE_LAST_INT`, `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH`, `PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH` |

Writers are driven by their own Kerendia history; non-writers by early Kerendia claims and rep contact (`FLD_DAYS_SINCE_LAST_INT`, `FLD_MAIN_REP_SHARE_12M`).

**Overlap between the lists**

| | Poisson | Tweedie |
| --- | --- | --- |
| Writers and non-writers both | 40 | 22 |
| Two-model union (writers or non-writers) | 210 | 160 |
| All-HCP list also in the two-model union | 114 | 115 |
| Only in the all-HCP list | 21 | 83 |
| Only in the two-model union | 96 | 45 |

Source: `model_based/comparison/feature_overlap.csv`.

---

**Full ranking and SHAP importance %**

Every candidate now has a full rank and a SHAP % in `feature_selection_audit.csv`, with no top-N cap. The rank follows mean absolute SHAP only. (The `RANK` in `feature_importance_<loss>.csv` puts selected features first, so it is not a pure importance order: 31-91 non-selected features per model have a higher SHAP than the weakest selected feature.)

How many features carry the importance:

| Model | Features with SHAP > 0 | Features for 50% | 80% | 90% | 95% | 99% | Share in selected features | Share in top 1,500 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Writers, Poisson | 7,193 | 71 | 1,255 | 2,535 | 3,683 | 5,565 | 53.6% | 82.5% |
| Writers, Tweedie | 6,110 | 74 | 1,110 | 2,225 | 3,241 | 4,923 | 53.3% | 84.3% |
| Non-writers, Poisson | 4,330 | 54 | 588 | 1,396 | 2,188 | 3,513 | 63.7% | 90.8% |
| Non-writers, Tweedie | 5,067 | 157 | 1,104 | 1,977 | 2,773 | 4,121 | 40.0% | 85.4% |
| All HCPs, Poisson | 6,152 | 25 | 387 | 1,287 | 2,351 | 4,407 | 70.6% | 91.3% |
| All HCPs, Tweedie | 5,390 | 55 | 629 | 1,521 | 2,443 | 4,102 | 66.7% | 89.9% |

A list of 1,500 features covers 82-91% of the total importance in each model.

SHAP importance % by category:

| Category | Writers P | Writers T | Non-writers P | Non-writers T | All HCPs P | All HCPs T |
| --- | --- | --- | --- | --- | --- | --- |
| Claims | 41.3% | 42.0% | 45.8% | 45.7% | 46.9% | 52.2% |
| Rx market | 30.4% | 29.9% | 11.5% | 13.3% | 21.4% | 20.6% |
| Patient events | 16.7% | 16.5% | 8.4% | 12.1% | 9.5% | 7.8% |
| Promotional - personal | 7.1% | 6.9% | 20.0% | 12.0% | 11.9% | 9.6% |
| Promotional - non-personal | 1.3% | 1.3% | 5.6% | 4.8% | 5.7% | 2.6% |
| Static HCP | 3.1% | 3.1% | 7.5% | 9.9% | 4.0% | 6.4% |
| Veeva Link | 0.1% | 0.1% | 1.2% | 2.0% | 0.5% | 0.8% |
| Market access | 0.1% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| Derived in combine | 0.0% | 0.0% | 0.0% | 0.1% | 0.0% | 0.0% |

P = Poisson, T = Tweedie. Example: `KERENDIA_NBRX_IN_LAST_12_MONTH` is rank 1 in the all-HCP Tweedie model with 6.9% of the importance.

Source: `model_based/<segment>/feature_importance_<loss>.csv` (`MEAN_ABS_SHAP`, mean over the 5 folds).

## Step 4. One model vs two models (test months c25-c26)

3,809 non-writers became new writers in the test months.

| Approach | New writers in top 10% | Change vs one model Poisson | Existing-writer NBRx in top 10% | New writers in top 5% |
| --- | --- | --- | --- | --- |
| One model, Poisson | 30.0% | – | 98.2% | 289 |
| One model, Tweedie | 30.1% | +0.2% | 98.4% | 262 |
| Two models, Poisson | 31.6% | +5.2% | 97.8% | 434 |
| Two models, Tweedie | 32.4% | +7.9% | 97.5% | 405 |

Source: `model_based/comparison/comparison.csv`; the top-10% numbers were recomputed independently from `test_predictions.parquet` and match.

Two models find more new writers (+5-8% at the top 10%, +40-50% at the top 5%) at a small cost in existing-writer NBRx (0.5-0.7% at the top 10%, about 1% at the top 5%). This is one test period of 2 months only.

---

## Heart-failure drugs: where they drop out

**Background.** In the Rx product basket (`Kerendia_Rx_Final_Product_Mapping_2026_11_13.csv`) the MRA group holds spironolactone, Aldactone, Carospir, eplerenone and Inspra. **Inpefa, Verquvo and Corlanor have no product group of their own; they are mapped to `OTHERS`.** Entresto brand is in `ACE/ ARB`. Claims features are built per product group, so there is **no Inpefa claims feature** and Inpefa is **not part of the MRA features**. Inpefa features exist only in Rx market (LAAD NBRx / NRx / TRx and competitor share, 54 features) and Patient events (7), 61 in total.

Inpefa is also a very small drug in the data: 1,099 patients in the product basket (`PATIENTS_TOTAL`), against 5,349,989 for spironolactone and 494,207 for Entresto brand.

| Drug | Features | Writers: removed by clean-up (near-constant / low fill / near-copy) | Writers: kept | Non-writers: removed (near-constant / low fill / near-copy) | Non-writers: kept | Selected by any model |
| --- | --- | --- | --- | --- | --- | --- |
| Inpefa | 61 | 17 / 19 / 7 | 18 | 52 / 9 / 0 | **0** | **none** |
| Verquvo | 57 | 18 / 7 / 11 | 21 | 33 / 5 / 9 | 10 | none |
| Entresto (brand, generic, sacubitril/valsartan) | 90 | 0 / 0 / 29 | 61 | 0 / 0 / 29 | 61 | 1 (non-writers both losses; all HCPs both losses) |
| Spironolactone (incl. Aldactone, Carospir) | 472 | 97 / 22 / 247 | 106 | 120 / 17 / 263 | 72 | 1 (non-writers Poisson) |
| Eplerenone / Inspra | 56 | 24 / 4 / 11 | 17 | 28 / 0 / 11 | 17 | 1 (non-writers both losses), 2 (all HCPs Tweedie) |
| Steroidal MRA group | 9 | 0 / 0 / 1 (+2 pass-through) | 8 | 0 / 0 / 2 (+2 pass-through) | 7 | none |
| HF drug group (`..._HF_DRUG...`) | 9 | 0 / 0 / 1 | 8 | 4 constant / 0 / 2 | 3 | writers 4 (Poisson) and 2 (Tweedie), non-writers 1 (Poisson), all HCPs 4 / 3 |

Source: `feature_selection_audit.csv`, `statistical_v2/feature_stats_<group>.csv`, `model_based/<segment>/feature_importance_<loss>.csv`. Feature counts by name match on the feature dictionary. "Kept" for Entresto includes 1 pass-through feature (Static HCP market event).

**What this means for Inpefa**

* **Non-writers: all 61 Inpefa features are removed for low fill.** 52 are near-constant and 9 are under 1% fill. The highest share of non-zero rows of any Inpefa feature is 0.96% for non-writers (2.9% for writers).
* **Writers: 18 are kept, but none is selected by the model.** The best Inpefa feature ranks 2,990th (Tweedie) and 4,601st (Poisson) by SHAP. In the all-HCP model the best rank is 1,331st. None of them beats the fake features.
* **The 7 Inpefa near-copies are copies of other Inpefa features**, not of MRA features. For example `RUNNING_INPEFA` copies `RUNNING_TOTAL_HCP_NBRX_CLAIMS_INPEFA` (correlation 1.000).
* So Inpefa is not removed because of correlation with MRA. It is removed because very few doctors prescribe it, so the features are almost always zero and carry little signal.

**What this means for spironolactone**

* **Most spironolactone near-copies are copies of MRA-class features.** Writers: 214 of 247 near-copies copy an MRA-class feature (156 different MRA features, median correlation 0.972); the other 33 copy another spironolactone feature. Non-writers: 248 of 263 (170 MRA features, median correlation 0.983); the other 15 copy spironolactone.
* Example: `PCT_TOTAL_PATIENTS_START_SPIRONOLACTONE_MRA_IN_LAST_3_MONTH` is a copy of `PCT_TOTAL_PATIENTS_START_MRA_IN_LAST_3_MONTH` (correlation 0.971). The most common MRA "parents" are `TOTAL_RX_CLAIMS_MRA_IN_LAST_3_MONTH` and `RUNNING_TOTAL_RX_CLAIMS_MRA`.
* This is expected: spironolactone is 97% of MRA patients in the product basket (5,349,989 of 5,503,427; eplerenone 151,533, Aldactone 1,082, Inspra 442, Carospir 381). **Spironolactone is represented by the MRA-class features.**
* None of these MRA "parent" features is selected by any model either. So spironolactone / MRA is present after the clean-up, but the models rank it low.

**Other HF drugs.** For Inpefa, Verquvo, Entresto, eplerenone / Inspra and the steroidal MRA group, every near-copy is a copy of another feature of the same drug, not of a broader class.

**Why SGLT2 shows up more.** SGLT2 drugs (Farxiga, Jardiance, Invokana and the SGLT2 class) have 2,730 features, and each model selects 16-32 of them (writers 22 / 24, non-writers 28 / 16, all HCPs 22 / 32 for Poisson / Tweedie). HF drugs are a much smaller set and are selected 0-2 times per drug.

**Summary per drug**

| Drug | Built? | Removed by the clean-up because | Represented through a broader feature? | In the model |
| --- | --- | --- | --- | --- |
| Inpefa | Yes, Rx market and Patient events only; no claims feature (product group `OTHERS`) | Low fill (all non-writer features; 36 writer features) | No | Not selected |
| Verquvo | Yes, same as Inpefa (`OTHERS`) | Mostly low fill; near-copies of other Verquvo features | No | Not selected |
| Spironolactone | Yes (472 features) | Mostly near-copies of MRA-class features | Yes, MRA class | Kept, but ranked low (1 selected) |
| Entresto | Yes (90 features) | Near-copies of other Entresto features only | No | 1 selected |
| Eplerenone / Inspra | Yes (56 features) | Near-constant; near-copies of other eplerenone features | Part of MRA class (3% of MRA patients) | 1-2 selected |

**What the `HF_DRUG` group contains**

* Built in `31_Competitor_drugs_NBRx_share_nba31` from `kerendia_laad_based_lrx_v7`: **Kerendia, Entresto brand, Entresto generic, Verquvo, Inpefa, Farxiga (brand + generic) and Jardiance**. All these names exist in the V7 table, so none is silently missing from the total.
* **By NBRx volume the group is mostly SGLT2.** NBRx in the V7 table: Jardiance 9,126,898, Farxiga 5,599,877 (brand 4,098,446 + generic 1,501,431), Entresto 2,527,573 (brand 1,845,648 + generic 681,925), Kerendia 403,857, Verquvo 40,474, Inpefa 6,612. So Jardiance + Farxiga are 83% of the group total, Entresto 14%, and Verquvo + Inpefa under 0.3%. These are NBRx for every indication, not only heart failure.
* That is why, for non-writers, two `HF_DRUG` totals are removed as near-copies of the SGLT2i totals (`RUNNING_TOTAL_NBRX_CLAIMS_HF_DRUG` ~ `RUNNING_TOTAL_NBRX_CLAIMS_SGLT2I`, correlation 0.953; `TOTAL_NBRX_CLAIMS_HF_DRUG_IN_LAST_12_MONTH` ~ `TOTAL_NBRX_CLAIMS_SGLT2I_IN_LAST_12_MONTH`, 0.954).
* The 4 Kerendia HF share features (`PERC_KERENDIA_HF_DRUG_SHARE_1M/3M/6M/12M`) are constant for non-writers. This is expected: non-writers have no Kerendia NBRx in the lookback, so their Kerendia share is always 0.
* The selected `HF_DRUG` features (writers 4 / 2, non-writers 1 / 0, all HCPs 4 / 3 for Poisson / Tweedie) therefore mostly carry SGLT2 volume, not a heart-failure signal.

---

## Protecting HF, SGLT2 and T1D features (proposal, 2026-12-07)

**Goal.** Bring back heart-failure (HF), SGLT2 and type-1-diabetes (T1D) drug features that the statistical clean-up removed, because they help explain the model for HF-prescribing HCPs. They are **protected in the clean-up only**: no removal rule drops them, but the model step still decides with the usual noise bar. Nothing is force-included in the final list.

**Candidate list:** `feature_selection/_sample_all_hcps_5_train_months/statistical_v2/business_protection/hf_t1d_sglt2_protect_candidates.csv` (volume, run `combined_2026_11_26_full`), 100 features. Columns: feature, drug, indication, `PATIENTS_TOTAL`, category, family, writer and non-writer status / removal rule / fill %, best model rank, any model selection, `PARENT_AT_RISK`, `LOW_FILL_WARNING`.

**Scope**

* **Threshold:** `PATIENTS_TOTAL` of at least 1,000 in the Rx product basket. Club members share one count, so each club is counted once.
* **HF (HF-specific drugs):** spironolactone, Aldactone, eplerenone, Entresto brand and generic (sacubitril/valsartan), ivabradine, Corlanor, Verquvo, Inpefa, isosorbide dinitrate/hydralazine, plus the MRA class features. Loop diuretics and beta-blockers are not included.
* **SGLT2:** Farxiga brand, Farxiga generic (dapagliflozin) and Jardiance. Combination products (dapagliflozin/metformin, empagliflozin combos) and other SGLT2 drugs are not included.
* **T1D:** CGM (FreeStyle Libre, Dexcom), insulin pumps (Omnipod, Tandem, iLet), glucagon (Baqsimi, Gvoke, glucagon kit), rapid-acting insulin (Humalog, Novolog, Fiasp, Admelog, Lyumjev, Apidra). Also four procedure-code (PX) class groups that are not in the Rx basket and so have no patient count: CGM supplies, insulin pump supplies, glucagon injection, rapid-onset insulin. Basal and mixed insulin are not included.
* **Excluded as under 1,000 patients:** Inspra 442, Carospir 381, BiDil 120, Symlin 688 / 171, Medtronic Guardian 294, Eversense 276.
* **Not MRA:** `DIURETIC_NON_MRA` and `..._NO_MRA` features (436) contain the MRA token but are not MRA drugs, so they are left out of the MRA class.

**Which features are protected.** A feature is a candidate if it was removed in at least one group, was not constant, and was not a near-copy of a feature of the same drug (that kept feature already carries it). For each drug and feature family (Rx claims, monthly claims, NBRx / NRx / TRx, competitor share, patient first occurrence / recency / frequency), up to 2 are taken: the 12-month / 365-day window first, then running total or first occurrence, then the highest fill share. 863 candidates give 100 protected features.

| Indication | Drug | Patients | Protected | Already kept (both) | Already kept (one group) | Low fill < 1% | Parent at risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HF | Spironolactone | 5,349,989 | 15 | 58 | 57 | 0 | 15 |
| HF | Aldactone | 1,082 | 13 | 0 | 0 | 9 | 0 |
| HF | Inpefa | 1,099 | 12 | 0 | 13 | 4 | 0 |
| HF | Verquvo | 8,715 | 8 | 9 | 9 | 4 | 0 |
| HF | MRA class | – | 6 | 197 | 66 | 0 | 6 |
| HF | Entresto brand | 494,207 | 3 | 8 | 6 | 0 | 3 |
| HF | Entresto (brand + generic) | 600,638 | 1 | 37 | 2 | 0 | 1 |
| HF | Entresto generic | 600,638 | 0 | 5 | 10 | 0 | 0 |
| HF | Eplerenone | 151,533 | 0 | 13 | 8 | 0 | 0 |
| HF | Ivabradine | 70,576 | 0 | 4 | 3 | 0 | 0 |
| HF | Corlanor | 2,504 | 0 | 5 | 2 | 0 | 0 |
| HF | Isosorbide dinitrate/hydralazine | 4,402 | 0 | 6 | 0 | 0 | 0 |
| SGLT2 | Farxiga (brand + generic) | 1,362,835 | 8 | 196 | 105 | 0 | 6 |
| SGLT2 | Farxiga brand | 1,362,835 | 6 | 27 | 3 | 0 | 6 |
| SGLT2 | Farxiga generic | 1,073,510 | 1 | 44 | 4 | 0 | 0 |
| SGLT2 | Jardiance | 3,861,300 | 4 | 231 | 100 | 2 | 0 |
| T1D | Insulin pump class (PX) | – | 4 | 41 | 12 | 3 | 0 |
| T1D | Rapid insulin class (PX) | – | 4 | 0 | 0 | 4 | 0 |
| T1D | iLet pump | 2,239 | 4 | 0 | 2 | 0 | 0 |
| T1D | Tandem pump | 2,856 | 4 | 0 | 3 | 0 | 0 |
| T1D | CGM class (PX) | – | 3 | 55 | 8 | 1 | 0 |
| T1D | Glucagon class (PX) | – | 3 | 1 | 2 | 1 | 0 |
| T1D | FreeStyle Libre CGM | 611,925 | 1 | 4 | 1 | 0 | 1 |
| T1D | Dexcom, Omnipod, Baqsimi, Gvoke, glucagon kit, Humalog, Novolog, Fiasp, Admelog, Lyumjev, Apidra | 1,156 – 300,181 | 0 | 4 – 7 each | 0 – 2 each | 0 | 0 |
| **Total** | | | **100** (HF 58, SGLT2 19, T1D 23) | | | **28** | **38** |

Source: `feature_selection_audit.csv`, Rx product basket `Kerendia_Rx_Final_Product_Mapping_2026_11_13.csv`. "Already kept" features need no protection.

* **Most T1D drugs need nothing.** Their features are already kept; protection matters for the small pumps (Tandem, iLet) and the PX class groups.
* **Low fill.** 28 protected features are non-zero in under 1% of rows (Aldactone, Inpefa, Verquvo, rapid-onset insulin). Protection keeps them as candidates, but the model will probably rank them low. They are flagged `LOW_FILL_WARNING` for review.

**What this cannot say yet (near-copies).** 38 protected features were removed as near-copies of a feature of another drug or class, mostly spironolactone (15), Farxiga (12) and MRA class (6); the parent of each is listed in `PARENT_AT_RISK`. The clean-up places protected features first at the near-copy stage, so in a re-run the unprotected parent (column `PARENT_AT_RISK`) may be removed instead of the protected feature. The counts above come from the saved clean-up statistics. Exact lists and model ranks need a re-run.

**How to apply it (next step, not done).**

1. In `02_nba_3_1_statistical_cleanup`, read the `FEATURE` column of the candidate CSV as a second protected list (next to `PROTECT_CSV` for the NBA 3.0 features) and add it to the protected set. Record it as a separate reason so the two lists can be told apart.
2. Re-run the clean-up (task `statistical_cleanup` in job `Kerendia NBA 3.1 - Feature selection pipeline by sample`), then model-based selection.
3. Check which `PARENT_AT_RISK` features were removed, and whether any protected feature beats the noise bar.

---

## Open points

1. **Inpefa / Verquvo / Corlanor in `OTHERS`.** If the business wants an Inpefa claims feature, it needs its own product group in the Rx product basket, then the claims features rebuilt. Given the small patient numbers, the feature would likely still be near-empty.
2. **Length of the final list.** The noise rule (best of 500 fake features, in at least 3 of 5 folds) gives 77-198 features per model. A looser rule (beat the fake features in at least 1 fold) would give 272-702. To decide with the team.
3. **One model vs two.** Two models give +5-8% new writers at the top 10% for a 0.5-0.7% drop in existing-writer NBRx. The team needs to agree whether this drop is acceptable and which top % matters.
