# NBA 3.1 Feature Selection – Iteration 3: Model-Based Selection, Segment `writers` (existing writers)

Analysis of the outputs of `03_nba_3_1_model_based_selection` with `SEGMENT = writers`, and of the matching rows in `04_nba_3_1_model_comparison`. Run `combined_2026_11_26_full`, sample `all_hcps_5_train_months`, statistical list `statistical_v2`. Source folder: `.../feature_selection/_sample_all_hcps_5_train_months/model_based/writers/` and `model_based/comparison/`. Run time: 76.3 minutes.

## 1. Method recap

The method is the same as for the other segments. LightGBM with fixed parameters, Poisson and Tweedie losses, Tweedie power chosen on fold 1 from 1.1 / 1.3 / 1.5, 5 doctor-level folds, mean absolute SHAP importance, 500 shadow features as the noise bar, selected = beats the bar in at least 3 of 5 folds, refit and scoring on c25-c26. **This segment uses every training row (no downsampling).** Writers have NBRx in 17% of the training rows, so the row count is manageable.

## 2. Inputs and rows

* **Candidates: 9,823 features** (`selected_features_writers.csv`: 8,884 kept by the clean-up + 939 pass-through).

| Set | Rows | Doctors | Rows with NBRx | NBRx | Weighted rows |
| --- | --- | --- | --- | --- | --- |
| Train, all rows = used | 112,574 | 38,658 | 19,143 | 31,740 | 540,355 |
| Test c25-c26 | 56,817 | 29,693 | 9,482 | 15,375 | 56,817 |

The test months have no new writers by definition, so only existing-writer NBRx capture applies in this segment.

## 3. Tweedie power choice (fold 1)

| Power | Best iteration | Validation Poisson deviance |
| --- | --- | --- |
| **1.1 (chosen)** | 107 | **0.6691** |
| 1.3 | 78 | 0.6711 |
| 1.5 | 50 | 0.6807 |

The chosen power is the lowest in the range, so for writers the best Tweedie model is close to a Poisson model.

## 4. Cross-validation by fold

| Loss | Fold | Best iteration | Val rows | Val NBRx | Val Poisson deviance | Shadow bar | Features beating bar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Poisson | 1 | 257 | 22,557 | 6,267 | 0.6673 | 0.0016 | 201 |
| Poisson | 2 | 198 | 22,514 | 6,608 | 0.6739 | 0.0012 | 208 |
| Poisson | 3 | 286 | 22,360 | 6,210 | 0.6356 | 0.0042 | 74 |
| Poisson | 4 | 280 | 22,578 | 6,322 | 0.6595 | 0.0045 | 75 |
| Poisson | 5 | 253 | 22,565 | 6,333 | 0.6666 | 0.0021 | 142 |
| Tweedie | 1 | 107 | 22,557 | 6,267 | 0.6691 | 0.0022 | 161 |
| Tweedie | 2 | 103 | 22,514 | 6,608 | 0.6747 | 0.0012 | 267 |
| Tweedie | 3 | 142 | 22,360 | 6,210 | 0.6346 | 0.0048 | 76 |
| Tweedie | 4 | 147 | 22,578 | 6,322 | 0.6621 | 0.0038 | 101 |
| Tweedie | 5 | 117 | 22,565 | 6,333 | 0.6701 | 0.0022 | 161 |

* Mean validation deviance: **Poisson 0.6606, Tweedie 0.6621**. Poisson is lower in folds 1, 2, 4 and 5; Tweedie is lower in fold 3. The two losses are practically the same.
* The shadow bar varies about 4x between folds (0.0012-0.0048). In folds 3-4 only 74-101 features beat it, against 142-267 in the other folds. The 3-of-5 rule smooths this out.
* The deviance is much higher than in the other segments (about 0.66 vs 0.10 for `all`), because writers have about 10x more NBRx per weighted row (152,352 / 540,355 = 0.28 vs 188,750 / 7,039,109 = 0.027 for `all`). Deviances are not comparable across segments.

## 5. Selected features

| | Poisson | Tweedie |
| --- | --- | --- |
| Selected (>= 3 of 5 folds) | **106** | **105** |
| Beating the bar in all 5 folds | 50 | 51 |
| NBA 3.0 protected among them | 19 | 17 |
| In both losses | 87 | 87 |

Category mix:

| Category | Poisson | Tweedie |
| --- | --- | --- |
| Claims | 47 | 47 |
| Rx market | 27 | 25 |
| Patient events | 13 | 13 |
| Promotional - personal | 11 | 12 |
| Static HCP | 7 | 8 |
| Promotional - non-personal | 1 | 0 |
| **Total** | **106** | **105** |

The clean-up categories give 87 of 106 (Poisson) and 85 of 105 (Tweedie). No Veeva Link or Market access feature is selected. This segment has the highest share of NBA 3.0 protected features among the selected ones (17.9% Poisson, 16.2% Tweedie, against 9.6% for `all` and 1-6% for `non_writers`).

### Top 20 features – Poisson

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | 5 | 0.2326 | No |
| 2 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | 5 | 0.1792 | Yes |
| 3 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.0843 | No |
| 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.0764 | No |
| 5 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS | Patient events | 5 | 0.0715 | Yes |
| 6 | KERENDIA_NBRX_IN_LAST_3_MONTH | Rx market | 5 | 0.0504 | No |
| 7 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0501 | No |
| 8 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0414 | No |
| 9 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Rx market | 5 | 0.0401 | Yes |
| 10 | TOTAL_PATIENTS_START_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0356 | No |
| 11 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0344 | No |
| 12 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS | Patient events | 5 | 0.0280 | Yes |
| 13 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0250 | No |
| 14 | TOTAL_HCP_NBRX_CLAIMS_SOB_ADD_ON_IN_LAST_3_MONTH | Rx market | 5 | 0.0198 | Yes |
| 15 | TOTAL_NBRX_CLAIMS_HF_DRUG_IN_LAST_3_MONTH | Rx market | 5 | 0.0182 | No |
| 16 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Rx market | 5 | 0.0168 | Yes |
| 17 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS | Patient events | 5 | 0.0166 | Yes |
| 18 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0162 | No |
| 19 | TOTAL_HCP_NBRX_CLAIMS_SPECIALTY_GROUP_NEPH_IN_LAST_1_MONTH | Rx market | 5 | 0.0142 | No |
| 20 | FLD_INT_KER_ONLY_3M | Promotional - personal | 5 | 0.0139 | No |

### Top 20 features – Tweedie (power 1.1)

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | 5 | 0.2225 | No |
| 2 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | 5 | 0.1839 | Yes |
| 3 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.0875 | No |
| 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.0816 | No |
| 5 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS | Patient events | 5 | 0.0720 | Yes |
| 6 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Rx market | 5 | 0.0597 | Yes |
| 7 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0515 | No |
| 8 | KERENDIA_NBRX_IN_LAST_3_MONTH | Rx market | 5 | 0.0495 | No |
| 9 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0441 | No |
| 10 | TOTAL_PATIENTS_START_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0370 | No |
| 11 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0356 | No |
| 12 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS | Patient events | 5 | 0.0313 | Yes |
| 13 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0245 | No |
| 14 | TOTAL_NBRX_CLAIMS_HF_DRUG_IN_LAST_3_MONTH | Rx market | 5 | 0.0199 | No |
| 15 | MIN_EVENT_TIME_KERENDIA_TIME_MIN | Patient events | 5 | 0.0194 | Yes |
| 16 | TOTAL_HCP_NBRX_CLAIMS_SOB_ADD_ON_IN_LAST_3_MONTH | Rx market | 5 | 0.0186 | Yes |
| 17 | FLD_INT_KER_ONLY_3M | Promotional - personal | 5 | 0.0185 | No |
| 18 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0183 | No |
| 19 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Rx market | 5 | 0.0181 | Yes |
| 20 | TOTAL_HCP_NBRX_CLAIMS_SPECIALTY_GROUP_NEPH_IN_LAST_1_MONTH | Rx market | 5 | 0.0165 | No |

The top 5 are identical for both losses. The writer model is driven by **recent Kerendia NBRx and patient starts**, with several short-window (1-3 month) features in the top 20, plus field-interaction recency. Heart-failure NBRx and nephrology-specialty NBRx enter the top 20 only in this segment.

## 6. Refit and test metrics (c25-c26, 56,817 writer HCP-months)

| Loss | Features | Refit rounds | Test Poisson deviance |
| --- | --- | --- | --- |
| Poisson | 106 | 280 | 0.6488 |
| Tweedie | 105 | 136 | **0.6481** |

Capture **within writers** (writers ranked only against other writers):

| Loss | Top share | Rows in top | Writer NBRx in top (of 15,375) | Existing-writer NBRx capture |
| --- | --- | --- | --- | --- |
| Poisson | 5% | 2,841 | 5,383 | 35.01% |
| Poisson | 10% | 5,682 | 7,613 | 49.52% |
| Poisson | 20% | 11,364 | 10,327 | 67.17% |
| Tweedie | 5% | 2,841 | 5,341 | 34.74% |
| Tweedie | 10% | 5,682 | 7,631 | 49.63% |
| Tweedie | 20% | 11,364 | 10,274 | 66.82% |

These shares are lower than the 90-99% writer capture in the all-HCP ranking. This is expected: in the all-HCP ranking writers compete with low-scoring non-writers, while here they are ranked only against each other.

## 7. Decile table (test months, within writers)

| Decile | Rows | NBRx (Poisson) | NBRx share (Poisson) | Mean pred (Poisson) | NBRx (Tweedie) | NBRx share (Tweedie) | Mean pred (Tweedie) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 5,681 | 7,612 | 49.51% | 1.413 | 7,631 | 49.63% | 1.402 |
| 2 | 5,682 | 2,713 | 17.65% | 0.478 | 2,642 | 17.18% | 0.473 |
| 3 | 5,682 | 1,645 | 10.70% | 0.295 | 1,710 | 11.12% | 0.293 |
| 4 | 5,681 | 1,141 | 7.42% | 0.201 | 1,147 | 7.46% | 0.200 |
| 5 | 5,682 | 822 | 5.35% | 0.141 | 790 | 5.14% | 0.138 |
| 6 | 5,682 | 563 | 3.66% | 0.098 | 570 | 3.71% | 0.095 |
| 7 | 5,681 | 452 | 2.94% | 0.066 | 442 | 2.87% | 0.063 |
| 8 | 5,682 | 251 | 1.63% | 0.044 | 280 | 1.82% | 0.041 |
| 9 | 5,682 | 131 | 0.85% | 0.028 | 123 | 0.80% | 0.025 |
| 10 | 5,682 | 45 | 0.29% | 0.013 | 40 | 0.26% | 0.010 |

The NBRx share falls steadily from decile to decile. The top 3 deciles hold about 78% of writer NBRx for both losses (77.9%).

## 8. Role in the two-model approach (notebook 04)

In the two-model approach, this model scores the writers and the non-writer model scores the non-writers. Both predictions go into one ranking. Existing-writer NBRx capture in that combined ranking, compared with the one-model (`all`) Poisson ranking:

| Top share | One model, Poisson | One model, Tweedie | Two models, Poisson | Two models, Tweedie |
| --- | --- | --- | --- | --- |
| 5% | 89.56% | 90.03% | 88.49% | 88.64% |
| 10% | 98.22% | 98.37% | 97.76% | 97.54% |
| 20% | 99.86% | 99.88% | 99.88% | 99.82% |

Feature overlap:

| Comparison | Poisson | Tweedie |
| --- | --- | --- |
| Writer list size | 106 | 105 |
| Also selected by the non-writer model | 40 | 22 |
| Writer ∪ non-writer lists | 210 | 160 |
| Union also selected by the `all` model | 114 | 115 |
| Poisson vs Tweedie overlap (writers) | 87 | 87 |

* In the combined ranking, writers lose about 1 point of NBRx capture at the 5% cut and about 0.5-0.7 points at 10% compared with the one model. At 20% the difference is under 0.1 point.
* The writer model's predictions are on a much higher scale than the non-writer model's (top-decile mean prediction 1.41 vs 0.058), so writers still fill most of the top of the combined list.
* Only 40 (Poisson) / 22 (Tweedie) features are shared with the non-writer model, which confirms that the two groups need different drivers.

## 9. Key takeaways

1. From 9,823 candidates the writer model keeps **106 (Poisson) / 105 (Tweedie)** features, with 87 in common.
2. **Poisson and Tweedie are equivalent for writers.** The chosen Tweedie power is 1.1 (almost Poisson), CV deviance is 0.6606 vs 0.6621, and test deviance is 0.6488 vs 0.6481, with capture within 0.5 points. Either loss is fine. Poisson is the simpler choice.
3. Writer NBRx is driven by recent Kerendia activity (NBRx, patient starts, claims in the last 1-12 months), field-interaction recency, and NBA 3.0 features (19 / 17 protected features selected).
4. In the two-model setup this model costs about 1 point of writer NBRx capture at the 5% cut. That is the price for the gain in new-writer capture described in the non-writer and all-HCP analyses.

## 10. Top 1,500 features by category

The top 1,500 features by mean absolute SHAP (`RANK` 1-1,500 in `feature_importance_<loss>.csv`) for each loss, grouped by `CATEGORY`. The list includes features that were not selected; every selected feature (106 / 105) is inside the top 1,500. Categories are ordered by their share of the total SHAP in the top 1,500.

### Poisson (rank 1,500 has mean abs SHAP 0.00027)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 802 | 53.5% | 39.3% | 47 | 77 | 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA<br>PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_3_MONTH<br>PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_6_MONTH<br>TOTAL_PATIENTS_START_KERENDIA_IN_LAST_1_MONTH<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_1_MONTH |
| Rx market | 175 | 11.7% | 32.9% | 27 | 27 | 1 | KERENDIA_NBRX_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_6_MONTH<br>KERENDIA_NBRX_IN_LAST_3_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_SOB_ADD_ON_IN_LAST_3_MONTH |
| Patient events | 366 | 24.4% | 14.9% | 13 | 21 | 5 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS<br>MIN_EVENT_TIME_KERENDIA_TIME_MIN<br>SKEWNESS_TIME_90_DAYS_RX |
| Promotional - personal | 46 | 3.1% | 8.4% | 11 | 0 | 3 | FLD_DAYS_SINCE_LAST_INT<br>FLD_INT_KER_ONLY_3M<br>FLD_INT_KER_PRIMARY_3M<br>FLD_INT_TOTAL_1M<br>FLD_INT_F2F_3M |
| Static HCP | 73 | 4.9% | 3.6% | 7 | 19 | 26 | TOTAL_NBRX_SGLT2_CKD_IN_LAST_12_MONTH<br>TOTAL_NBRX_SGLT2_CKD_IN_LAST_3_MONTH<br>COLOC_HQ_PEER_SHARE_3M<br>TOTAL_NBRX_SGLT2_ALL_IN_LAST_3_MONTH<br>ACS_PCT_WHITE_NONHISP_ZC |
| Promotional - non-personal | 33 | 2.2% | 0.8% | 1 | 0 | 90 | MONTHS_SINCE_FIRST_KERENDIA_RX<br>DIGITAL_ENGAGEMENT_RATE_3M<br>DIGITAL_ENGAGEMENT_RATE_6M<br>DIGITAL_ENGAGEMENT_RATE_12M<br>DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_3M |
| Veeva Link | 3 | 0.2% | 0.0% | 0 | 0 | 849 | veeva_pub_months_since_last<br>veeva_industry_engagement<br>veeva_idn_expert_share |
| Market access | 1 | 0.1% | 0.0% | 0 | 0 | 969 | FTP_DAYS_SINCE_LAST_FILL |
| Derived in combine | 1 | 0.1% | 0.0% | 0 | 1 | 1323 | CALENDAR_MONTH |

### Tweedie (rank 1,500 has mean abs SHAP 0.00030)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 820 | 54.7% | 40.4% | 47 | 81 | 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA<br>PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_3_MONTH<br>PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_6_MONTH<br>TOTAL_PATIENTS_START_KERENDIA_IN_LAST_1_MONTH<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH |
| Rx market | 186 | 12.4% | 32.1% | 25 | 34 | 1 | KERENDIA_NBRX_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_6_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_3_MONTH<br>TOTAL_NBRX_CLAIMS_HF_DRUG_IN_LAST_3_MONTH |
| Patient events | 350 | 23.3% | 14.9% | 13 | 19 | 5 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS<br>MIN_EVENT_TIME_KERENDIA_TIME_MIN<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS<br>SKEWNESS_TIME_90_DAYS_RX |
| Promotional - personal | 43 | 2.9% | 8.1% | 12 | 0 | 3 | FLD_DAYS_SINCE_LAST_INT<br>FLD_INT_KER_ONLY_3M<br>FLD_INT_KER_PRIMARY_3M<br>FLD_INT_F2F_3M<br>SMPL_DAYS_SINCE_LAST_RCVD |
| Static HCP | 60 | 4.0% | 3.4% | 8 | 15 | 30 | TOTAL_NBRX_SGLT2_CKD_IN_LAST_12_MONTH<br>TOTAL_NBRX_SGLT2_CKD_IN_LAST_3_MONTH<br>COUNTY_SDOH_WHITE<br>TOTAL_NBRX_SGLT2_ALL_IN_LAST_3_MONTH<br>COLOC_PRAC_PEER_SHARE_3M |
| Promotional - non-personal | 37 | 2.5% | 1.0% | 0 | 0 | 130 | MONTHS_SINCE_FIRST_KERENDIA_RX<br>DIGITAL_ENGAGEMENT_RATE_12M<br>OE_ACCESS_COVERAGE_COUNT_P9<br>DIGITAL_ENGAGEMENT_RATE_3M<br>DIGITAL_ENGAGEMENT_RATE_6M |
| Veeva Link | 3 | 0.2% | 0.1% | 0 | 0 | 640 | veeva_pub_months_since_last<br>veeva_best_decile<br>veeva_cl_decile_htn |
| Derived in combine | 1 | 0.1% | 0.0% | 0 | 1 | 363 | CALENDAR_MONTH |

### Poisson vs Tweedie

1,047 of the 1,500 features are in both lists (69.8%).

| Category | Poisson features | Tweedie features | Difference | Poisson SHAP share | Tweedie SHAP share |
| --- | --- | --- | --- | --- | --- |
| Claims | 802 | 820 | +18 | 39.3% | 40.4% |
| Rx market | 175 | 186 | +11 | 32.9% | 32.1% |
| Patient events | 366 | 350 | -16 | 14.9% | 14.9% |
| Promotional - personal | 46 | 43 | -3 | 8.4% | 8.1% |
| Static HCP | 73 | 60 | -13 | 3.6% | 3.4% |
| Promotional - non-personal | 33 | 37 | +4 | 0.8% | 1.0% |
| Veeva Link | 3 | 3 | +0 | 0.0% | 0.1% |
| Market access | 1 | 0 | -1 | 0.0% | 0.0% |
| Derived in combine | 1 | 1 | +0 | 0.0% | 0.0% |

### Reading the category view

* **Rx market is the most concentrated category**: about 12% of the 1,500 features carry about 32-33% of the SHAP, led by Kerendia NBRx in the last 3, 6 and 12 months.
* **Patient events matters more for writers than in the other segments** (23-24% of the features, 14.9% of the SHAP), mostly through patients prescribed Kerendia in the last 90-360 days.
* Promotional - personal is small but strong (about 3% of the features, 8% of the SHAP). Non-personal promotion, Veeva Link, Market access and calendar features are close to zero.
* **The two losses agree closely**: 69.8% of the top 1,500 is shared (the highest of the three segments), and no category's SHAP share moves by more than 1.1 points.

### Top-100 feature lists

The top 100 features per category (all features for categories with fewer than 100 in the top 1,500), for both losses, are in `top100_by_category_writers.csv` (901 rows) in `.../feature_selection/_sample_all_hcps_5_train_months/model_based/top100_by_category/`. Columns: `ITERATION`, `LOSS`, `CATEGORY`, `RANK_IN_CATEGORY`, `FEATURE`, `SUB_CATEGORY`, `OVERALL_RANK`, `MEAN_ABS_SHAP`, `FOLDS_BEATING_SHADOWS`, `SELECTED`, `PROTECTED_3_0`.
