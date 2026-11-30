# NBA 3.1 Feature Selection – Iteration 3 (all HCPs): Statistical Clean-up Analysis

Analysis of the outputs of `02_nba_3_1_statistical_cleanup` (Section 4) for run `combined_2026_11_26_full`, sample `all_hcps_5_train_months`. All figures are read from the saved outputs in `.../feature_selection/_sample_all_hcps_5_train_months/statistical_v2/` (`run_summary.json`, `funnel.csv`, `group_summary.csv`, `category_summary.csv`, `feature_stats_<group>.csv`, `selected_features_<group>.csv`, `near_copies_<group>.csv`). Run time: 254.4 minutes.

## 1. Scope and protection

* The clean-up is run **separately for existing writers and non-writers**, on training months c1-c24 with the sample weights.
* Only three categories go through the removal stages: **Claims (8,458), Patient events (4,687), Rx market (3,300) = 16,445 features**.
* **939 features skip the clean-up** and go straight to model-based selection:

| Pass-through category | Features |
| --- | --- |
| Promotional - non-personal | 520 |
| Static HCP | 142 |
| Promotional - personal | 128 |
| Veeva Link | 84 |
| Market access | 62 |
| Derived in combine | 3 |
| **Total** | **939** |

* **NBA 3.0 final features are never removed.** 3.1 features matched to the NBA 3.0 final list as "Same name", "Renamed" or "Close substitute" (`00_nba_3_0_752_features_in_3_1.csv`) are protected: **415 protected features are in the clean-up scope** (Claims 275, Rx market 85, Patient events 55) and 27 more are in the pass-through set.

## 2. Rules and thresholds

| Step | Type | Rule |
| --- | --- | --- |
| 1 Constant | Removal | Same value in every row |
| 2 Near-constant | Removal | One value in at least 99.5% of (weighted) rows |
| 3 Low fill | Removal | Non-default value in under 1% of rows |
| 4 Near-copy | Removal | Absolute rank correlation at least 0.95 with a stronger kept feature (20,000-row sample) |
| 5 No signal | Flag only | Linear (weighted Spearman) and non-linear (correlation ratio, 10 bins) link to NBRx both below the noise bar |
| 6 Unstable | Flag only | Link to NBRx not repeated in both halves of the doctors (features with a signal only) |

Noise bar = 99th percentile of the links after shuffling NBRx between doctors (seed 42):

| Group | Linear bar (rho) | Non-linear bar (eta) |
| --- | --- | --- |
| Writers | 0.0114 | 0.0160 |
| Non-writers | 0.0037 | 0.0046 |

## 3. Training data per group

| Group | Train rows | Train doctors | Weighted rows | Train NBRx | Rows with NBRx | Test rows (c25-c26) | Test rows with NBRx |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Writers | 112,574 | 38,658 | 540,355 | 31,740 | 19,143 (17.0%) | 56,817 | 9,482 |
| Non-writers | 1,361,056 | 286,102 | 6,533,069 | 7,583 | 6,718 (0.49%) | 532,635 | 3,809 |

Non-writers have 12x more rows but only about a quarter of the NBRx, so their target is very sparse.

## 4. Removal funnel

| Stage | Writers removed | Writers left | Non-writers removed | Non-writers left |
| --- | --- | --- | --- | --- |
| 0 Start | – | 16,445 | – | 16,445 |
| 1 Constant | 289 | 16,156 | 193 | 16,252 |
| 2 Near-constant | 1,619 | 14,537 | 2,725 | 13,527 |
| 3 Low fill | 705 | 13,832 | 930 | 12,597 |
| 4 Near-copy | 4,948 | 8,884 | 4,416 | 8,181 |
| **Kept after stage 4** | **7,561 (46.0%)** | **8,884 (54.0%)** | **8,264 (50.3%)** | **8,181 (49.7%)** |
| + Pass-through | | 939 | | 939 |
| **List passed to Section 5** | | **9,823** | | **9,120** |

* **Near-copies (stage 4) are the largest removal in both groups** (30.1% of the clean-up features for writers, 26.9% for non-writers), showing the heavy redundancy of time-window variants (1/3/6/12 month, running totals, PCT_ versions, TRx vs claim counts).
* Non-writers lose more at stages 2-3 (3,655 vs 2,324) because many claim/event features are almost always zero for HCPs who have never written Kerendia.
* After stage 4 the highest correlation between two kept features is 0.94996 (writers) and 0.94999 (non-writers), just under the 0.95 cut, as expected.

## 5. Results by category

| Group | Category | Features | Kept after stage 4 | Kept % | Flag no signal | Flag unstable | No flag |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Writers | Claims | 8,458 | 3,942 | 46.6% | 187 | 12 | 3,743 |
| Writers | Patient events | 4,687 | 3,141 | 67.0% | 984 | 100 | 2,057 |
| Writers | Rx market | 3,300 | 1,801 | 54.6% | 116 | 3 | 1,682 |
| Non-writers | Claims | 8,458 | 3,752 | 44.4% | 265 | 7 | 3,480 |
| Non-writers | Patient events | 4,687 | 2,763 | 59.0% | 915 | 57 | 1,791 |
| Non-writers | Rx market | 3,300 | 1,666 | 50.5% | 171 | 1 | 1,494 |

Removals by stage and category:

| Group | Category | 1 Constant | 2 Near-constant | 3 Low fill | 4 Near-copy |
| --- | --- | --- | --- | --- | --- |
| Writers | Claims | 124 | 773 | 262 | 3,357 |
| Writers | Patient events | 23 | 425 | 313 | 785 |
| Writers | Rx market | 142 | 421 | 130 | 806 |
| Non-writers | Claims | 62 | 1,284 | 321 | 3,039 |
| Non-writers | Patient events | 21 | 804 | 473 | 626 |
| Non-writers | Rx market | 110 | 637 | 136 | 751 |

* **Claims** has the most near-copies (3,357 / 3,039): many claim counts are almost the same as other claim counts in a neighbouring window.
* **Patient events** keeps the highest share but also carries most of the "no signal" flags (984 writers, 915 non-writers) and most of the "unstable" flags (100 / 57). These are the weakest kept features.

## 6. Flags 5-6 (not removed)

| Group | Kept after stage 4 | Flag 5 no signal | Flag 6 unstable | No flag |
| --- | --- | --- | --- | --- |
| Writers | 8,884 | 1,287 (14.5%) | 115 (1.3%) | 7,482 (84.2%) |
| Non-writers | 8,181 | 1,351 (16.5%) | 65 (0.8%) | 6,765 (82.7%) |

The flags are kept for information only, because a feature with no single-feature link can still help in combination with others. Model-based selection (shadow features) decides whether they are kept.

## 7. Protected NBA 3.0 features

| Group | Protected in scope | Kept although a stage would remove them | Would be removed at |
| --- | --- | --- | --- |
| Writers | 415 | 108 | 4 near-copy: 107; 2 near-constant: 1 |
| Non-writers | 415 | 106 | 4 near-copy: 98; 1 constant: 4; 3 low fill: 3; 2 near-constant: 1 |

* Almost all protected "would-be-removed" features are near-copies of another feature. They are redundant with other 3.1 features rather than empty.
* For non-writers, 4 protected features are constant and 3 have under 1% fill. These cannot help the non-writer model and could be reviewed.
* Among the kept protected features, 5 (writers) and 9 (non-writers) are flagged no signal, and 1 (writers) is flagged unstable.

## 8. Strongest single-feature signals (kept features)

Signal score = link to NBRx relative to the noise bar. Writers' links (rho about 0.36-0.39) are far stronger than non-writers' (rho about 0.08-0.09). This is expected, because for non-writers NBRx is a rare first prescription.

**Writers – top 10**

| # | Feature | Category | Protected | Rho | Eta |
| --- | --- | --- | --- | --- | --- |
| 1 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | No | 0.393 | 0.430 |
| 2 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Rx market | Yes | 0.387 | 0.427 |
| 3 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS | Patient events | Yes | 0.381 | 0.412 |
| 4 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS | Patient events | Yes | 0.380 | 0.410 |
| 5 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | Yes | 0.379 | 0.426 |
| 6 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | No | 0.376 | 0.413 |
| 7 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS | Patient events | Yes | 0.373 | 0.405 |
| 8 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | No | 0.373 | 0.396 |
| 9 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_1_MONTH | Claims | No | 0.371 | 0.415 |
| 10 | TOTAL_HCP_NRX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Rx market | No | 0.368 | 0.404 |

**Non-writers – top 10**

| # | Feature | Category | Protected | Rho | Eta |
| --- | --- | --- | --- | --- | --- |
| 1 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | No | 0.094 | 0.086 |
| 2 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | No | 0.094 | 0.086 |
| 3 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | No | 0.093 | 0.084 |
| 4 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | No | 0.086 | 0.083 |
| 5 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims | No | 0.086 | 0.076 |
| 6 | TOTAL_RX_CLAIMS_KERENDIA_30_DAYS_SUPPLY_IN_LAST_12_MONTH | Claims | No | 0.086 | 0.079 |
| 7 | TOTAL_REJECTED_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | No | 0.085 | 0.079 |
| 8 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | Yes | 0.084 | 0.083 |
| 9 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | No | 0.084 | 0.078 |
| 10 | TOTAL_RX_CLAIMS_KERENDIA_30_DAYS_SUPPLY_IN_LAST_6_MONTH | Claims | No | 0.084 | 0.078 |

For non-writers the strongest signals are Kerendia claims (including rejected claims) seen in the claims data even though the HCP is not yet an existing writer in the target definition. These are early signs of adoption.

The top-signal features are stable: for each feature in the two top-10 lists, the test-month correlation (`RHO_TEST`) is close to the training value (for example 0.394 vs 0.393 for the writer #1 feature).

## 9. Near-copies

| Group | Near-copies removed | Distinct kept "parents" | Median abs. rho |
| --- | --- | --- | --- |
| Writers | 4,948 | 3,407 | 0.98 |
| Non-writers | 4,416 | 3,120 | 0.983 |

Examples of the strongest-signal features removed as copies:

| Group | Removed feature | Copy of (kept) | Rho |
| --- | --- | --- | --- |
| Writers | TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH | KERENDIA_NBRX_IN_LAST_12_MONTH | 0.974 |
| Writers | KERENDIA_IN_LAST_12_MONTH | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | 0.989 |
| Writers | KERENDIA_TRX_IN_LAST_3_MONTH | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | 1.000 |
| Non-writers | KERENDIA_TRX_IN_LAST_6_MONTH | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | 0.999 |
| Non-writers | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | 0.999 |
| Non-writers | KERENDIA_TRX_IN_LAST_12_MONTH | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | 0.998 |

* LAAD-based TRx counts (Rx market) and IQVIA claim counts (Claims) for Kerendia are practically identical, so only one of each pair is kept.
* The features with the most copies removed are general Rx-claim counts (for example `RUNNING_TOTAL_RX_CLAIMS_PATIENT_WITH_NO_NEW_TREATMENT`: 22 copies in writers, 23 in non-writers; `TOTAL_RX_CLAIMS_GLP_1_NEW_PRESCRIPTION_IN_LAST_6_MONTH`: 27 in writers).
* Stage 4 uses the absolute correlation, so strongly negative pairs are also removed as copies.

## 10. Lists passed to model-based selection

| List | Features |
| --- | --- |
| Writers (`selected_features_writers.csv`) | 9,823 (8,884 clean-up + 939 pass-through) |
| Non-writers (`selected_features_non_writers.csv`) | 9,120 (8,181 clean-up + 939 pass-through) |
| In both lists | 7,774 (6,835 clean-up + 939 pass-through) |
| Writers only | 2,049 |
| Non-writers only | 1,346 |
| Union (candidates for the `all` segment) | 11,169 |

## 11. Key takeaways

1. The clean-up roughly **halves the 16,445 clean-up features** (54% kept for writers, 50% for non-writers). Most of the reduction comes from redundancy (near-copies), not from empty features.
2. **Non-writers have a much weaker and sparser signal** (0.49% of training rows with an NBRx; best rho about 0.09 vs 0.39 for writers). This supports modelling the two groups separately or with group-specific feature lists.
3. The writer and non-writer lists differ by 3,395 features, so the `all` model starts from a wider candidate set (11,169) than either segment.
4. **NBA 3.0 protection keeps 108 / 106 features that a rule would remove.** Almost all of them are near-copies. The 7 non-writer protected features that are constant or low fill are candidates for review.
5. About 15-17% of the kept features have no single-feature signal (mostly Patient events). They are left for the shadow-feature test in the model-based step.
