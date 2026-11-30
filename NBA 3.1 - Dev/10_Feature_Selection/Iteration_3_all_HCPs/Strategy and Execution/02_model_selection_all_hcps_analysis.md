# NBA 3.1 Feature Selection – Iteration 3: Model-Based Selection, Segment `all` (every HCP)

Analysis of the outputs of `03_nba_3_1_model_based_selection` with `SEGMENT = all` (one model for every HCP), and of the matching rows in `04_nba_3_1_model_comparison`. Run `combined_2026_11_26_full`, sample `all_hcps_5_train_months`, statistical list `statistical_v2`. Source folder: `.../feature_selection/_sample_all_hcps_5_train_months/model_based/all/` and `model_based/comparison/`. Run time: 65.6 minutes.

## 1. Method recap

* LightGBM, fixed parameters (learning rate 0.05, 63 leaves, max depth 7, min child samples 100, bagging 0.8, feature fraction 0.5, L1 = L2 = 1). No tuning in this step.
* Two losses: **Poisson** and **Tweedie**. The Tweedie variance power is picked on fold 1 from 1.1 / 1.3 / 1.5 by the lowest validation Poisson deviance.
* 5 folds split by doctor, with early stopping. Importance = mean absolute SHAP on validation rows (10,000 rows per fold).
* Noise bar = the highest importance among **500 shadow features** (shuffled copies of random candidates). A feature is **selected if it beats the bar in at least 3 of 5 folds**.
* Refit on all training rows (rounds = mean best iteration x 1.1) and score test months c25-c26. HCPs are ranked within each month.

## 2. Inputs and rows

* **Candidates: 11,169 features.** This is the union of the writer list (9,823) and the non-writer list (9,120) from the statistical clean-up.
* Rows without an NBRx are downsampled to 5% and weighted x20 (applies to writers and non-writers in this segment).

| Set | Rows | Doctors | Rows with NBRx | NBRx | Weighted rows | Writer rows |
| --- | --- | --- | --- | --- | --- | --- |
| Train, all rows | 1,473,630 | 294,726 | 25,861 | 39,323 | 7,073,424 | 112,574 |
| Train, used | 97,892 | 79,034 | 25,861 | 39,323 | 7,039,109 | 23,694 |
| Test c25-c26 | 589,452 | 294,726 | 13,291 | 19,684 | 589,452 | 56,817 |

All rows with an NBRx are kept, so the weighted NBRx total stays at 188,750. On the test months there are **3,809 new writers** (non-writer HCP-months with an NBRx) and **15,375 existing-writer NBRx**.

## 3. Tweedie power choice (fold 1)

| Power | Best iteration | Validation Poisson deviance |
| --- | --- | --- |
| 1.1 | 80 | 0.0997 |
| 1.3 | 115 | 0.0975 |
| **1.5 (chosen)** | 75 | **0.0972** |

The chosen power is at the top of the NBA 3.0 search range, and the gain over 1.3 is small.

## 4. Cross-validation by fold

| Loss | Fold | Best iteration | Val rows | Val NBRx | Val Poisson deviance | Shadow bar | Features beating bar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Poisson | 1 | 140 | 19,591 | 7,833 | 0.1040 | 0.0020 | 163 |
| Poisson | 2 | 154 | 19,605 | 7,998 | 0.0983 | 0.0028 | 142 |
| Poisson | 3 | 199 | 19,649 | 7,926 | 0.0992 | 0.0017 | 228 |
| Poisson | 4 | 178 | 19,590 | 7,939 | 0.0996 | 0.0021 | 199 |
| Poisson | 5 | 160 | 19,457 | 7,627 | 0.1000 | 0.0041 | 105 |
| Tweedie | 1 | 75 | 19,591 | 7,833 | 0.0972 | 0.0014 | 415 |
| Tweedie | 2 | 102 | 19,605 | 7,998 | 0.0915 | 0.0038 | 200 |
| Tweedie | 3 | 90 | 19,649 | 7,926 | 0.0925 | 0.0025 | 269 |
| Tweedie | 4 | 95 | 19,590 | 7,939 | 0.0929 | 0.0029 | 262 |
| Tweedie | 5 | 76 | 19,457 | 7,627 | 0.0925 | 0.0020 | 293 |

* Mean validation deviance: **Poisson 0.1002, Tweedie 0.0933**. Tweedie is lower in every fold.
* Tweedie stops earlier (75-102 rounds vs 140-199) and more features beat the shadow bar in every fold.

## 5. Selected features

| | Poisson | Tweedie |
| --- | --- | --- |
| Selected (>= 3 of 5 folds) | **135** | **198** |
| Beating the bar in all 5 folds | 70 | 98 |
| NBA 3.0 protected among them | 13 | 19 |
| In both losses | 113 | 113 |

Category mix:

| Category | Poisson | Tweedie |
| --- | --- | --- |
| Claims | 54 | 77 |
| Rx market | 28 | 41 |
| Promotional - personal | 23 | 25 |
| Static HCP | 15 | 27 |
| Patient events | 9 | 15 |
| Promotional - non-personal | 5 | 10 |
| Veeva Link | 1 | 3 |
| **Total** | **135** | **198** |

The clean-up categories (Claims, Rx market, Patient events) give 91 of 135 (Poisson) and 133 of 198 (Tweedie). Market access has no selected feature.

### Top 20 features – Poisson

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | 5 | 0.2341 | No |
| 2 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | 5 | 0.1905 | Yes |
| 3 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.1859 | No |
| 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.1532 | No |
| 5 | MONTHS_SINCE_FIRST_KERENDIA_RX | Promotional - non-personal | 5 | 0.1405 | No |
| 6 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.1161 | No |
| 7 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims | 5 | 0.1087 | No |
| 8 | MIN_EVENT_TIME_KERENDIA_TIME_MIN | Patient events | 4 | 0.1028 | Yes |
| 9 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0896 | No |
| 10 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0763 | No |
| 11 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | 4 | 0.0578 | No |
| 12 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0569 | No |
| 13 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0399 | No |
| 14 | FLD_INT_TOTAL_3M | Promotional - personal | 5 | 0.0376 | No |
| 15 | FLD_INT_KER_PRIMARY_3M | Promotional - personal | 5 | 0.0308 | No |
| 16 | FLD_MAIN_REP_SHARE_12M | Promotional - personal | 5 | 0.0306 | No |
| 17 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0278 | No |
| 18 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH | Claims | 5 | 0.0265 | No |
| 19 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0241 | No |
| 20 | COLOC_PRAC_PEER_SHARE_3M | Static HCP | 5 | 0.0220 | No |

### Top 20 features – Tweedie (power 1.5)

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | KERENDIA_NBRX_IN_LAST_12_MONTH | Rx market | 5 | 0.3510 | No |
| 2 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.3034 | No |
| 3 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.2179 | No |
| 4 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.1539 | No |
| 5 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.1428 | No |
| 6 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0902 | No |
| 7 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0879 | No |
| 8 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0875 | No |
| 9 | KERENDIA_NBRX_IN_LAST_6_MONTH | Rx market | 5 | 0.0729 | Yes |
| 10 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0479 | No |
| 11 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims | 5 | 0.0458 | No |
| 12 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH | Claims | 5 | 0.0372 | No |
| 13 | COLOC_PRAC_PEER_SHARE_3M | Static HCP | 5 | 0.0360 | No |
| 14 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_1_MONTH | Claims | 5 | 0.0349 | No |
| 15 | FLD_INT_TOTAL_3M | Promotional - personal | 5 | 0.0337 | No |
| 16 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH | Claims | 5 | 0.0296 | No |
| 17 | FLD_INT_TOTAL_6M | Promotional - personal | 5 | 0.0266 | No |
| 18 | TOTAL_RX_CLAIMS_PATIENT_WITH_DX_GFR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0264 | No |
| 19 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS | Patient events | 5 | 0.0263 | Yes |
| 20 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0262 | No |

Both losses are led by past Kerendia activity (NBRx, claims, patient starts) and the days since the last field interaction (`FLD_DAYS_SINCE_LAST_INT`).

## 6. Refit and test metrics (c25-c26, 589,452 HCP-months)

| Loss | Features | Refit rounds | Test Poisson deviance |
| --- | --- | --- | --- |
| Poisson | 135 | 183 | 0.1273 |
| Tweedie | 198 | 96 | **0.1219** |

| Loss | Top share | New writers in top (of 3,809) | New-writer capture | Existing-writer NBRx capture | Overall NBRx capture |
| --- | --- | --- | --- | --- | --- |
| Poisson | 5% | 289 | 7.59% | 89.56% | 71.90% |
| Poisson | 10% | 1,143 | 30.01% | 98.22% | 83.77% |
| Poisson | 20% | 2,203 | 57.84% | 99.86% | 91.19% |
| Tweedie | 5% | 262 | 6.88% | 90.03% | 72.04% |
| Tweedie | 10% | 1,145 | 30.06% | 98.37% | 83.88% |
| Tweedie | 20% | 2,235 | 58.68% | 99.88% | 91.40% |

Existing writers are 9.6% of the test rows (56,817 of 589,452), and the one model ranks them at the top, so the top 5% holds very few new writers (289). Most of the new writers in the top 10% (854 of 1,143 for Poisson) sit between the 5% and 10% cuts.

## 7. Decile table (test months)

| Decile | Rows | NBRx (Poisson) | New writers (Poisson) | NBRx share (Poisson) | NBRx (Tweedie) | New writers (Tweedie) | NBRx share (Tweedie) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 58,944 | 16,489 | 1,143 | 83.77% | 16,511 | 1,145 | 83.88% |
| 2 | 58,946 | 1,460 | 1,060 | 7.42% | 1,480 | 1,090 | 7.52% |
| 3 | 58,944 | 599 | 526 | 3.04% | 628 | 562 | 3.19% |
| 4 | 58,946 | 354 | 333 | 1.80% | 363 | 339 | 1.84% |
| 5 | 58,946 | 261 | 249 | 1.33% | 255 | 244 | 1.30% |
| 6 | 58,944 | 213 | 204 | 1.08% | 195 | 189 | 0.99% |
| 7 | 58,946 | 119 | 114 | 0.60% | 116 | 113 | 0.59% |
| 8 | 58,944 | 89 | 86 | 0.45% | 76 | 69 | 0.39% |
| 9 | 58,946 | 73 | 67 | 0.37% | 43 | 41 | 0.22% |
| 10 | 58,946 | 27 | 27 | 0.14% | 17 | 17 | 0.09% |

Tweedie puts fewer NBRx in the bottom deciles (deciles 8-10: 136 vs 189 for Poisson), so it separates the low end slightly better.

## 8. Comparison with the two-model approach (notebook 04)

Same test rows. "Two models" = writer-model and non-writer-model predictions placed in one ranking. Lift is relative to **one model, Poisson**. `Keeps writers` = existing-writer NBRx capture not below the one-model Poisson value.

| Approach | Top share | New-writer capture | Lift vs one-model Poisson | Existing-writer NBRx capture | Keeps writers |
| --- | --- | --- | --- | --- | --- |
| One model, Poisson | 5% | 7.59% | – | 89.56% | Yes |
| One model, Tweedie | 5% | 6.88% | -9.3% | 90.03% | Yes |
| Two models, Poisson | 5% | 11.39% | +50.2% | 88.49% | No |
| Two models, Tweedie | 5% | 10.63% | +40.1% | 88.64% | No |
| One model, Poisson | 10% | 30.01% | – | 98.22% | Yes |
| One model, Tweedie | 10% | 30.06% | +0.2% | 98.37% | Yes |
| Two models, Poisson | 10% | 31.58% | +5.3% | 97.76% | No |
| Two models, Tweedie | 10% | 32.37% | +7.9% | 97.54% | No |
| One model, Poisson | 20% | 57.84% | – | 99.86% | Yes |
| One model, Tweedie | 20% | 58.68% | +1.5% | 99.88% | Yes |
| Two models, Poisson | 20% | 58.60% | +1.3% | 99.88% | Yes |
| Two models, Tweedie | 20% | 58.83% | +1.7% | 99.82% | No |

Feature-list overlap:

| Loss | `all` list | Writers ∪ non-writers lists | In both | Only in `all` | Only in the two-model lists |
| --- | --- | --- | --- | --- | --- |
| Poisson | 135 | 210 | 114 | 21 | 96 |
| Tweedie | 198 | 160 | 115 | 83 | 45 |

* **One model, Tweedie is the only approach that keeps writer capture at every top share** and does at least as well as one-model Poisson on new writers at 10% and 20%.
* The two-model approach finds clearly more new writers at the top 5% (+40-50%) and 10% (+5-8%), but loses 0.5-1.1 points of existing-writer NBRx capture there. At 20% all four approaches are within about 1 point.

## 9. Key takeaways

1. From 11,169 candidates the shadow test keeps **135 (Poisson) / 198 (Tweedie)** features. About 98% of the candidates do not beat the noise bar.
2. **Tweedie (power 1.5) is better on fit**: lower validation deviance in every fold (0.0933 vs 0.1002) and lower test deviance (0.1219 vs 0.1273), with similar or slightly better capture.
3. The one-model ranking is dominated by existing writers: 98% of their NBRx is in the top 10%, but only about 30% of new writers are.
4. If the goal is new writers at the very top of the list, the two-model approach is stronger. If writer coverage must not drop at all, one model with Tweedie is the safest choice. The final pick depends on how much writer capture loss is acceptable at the 5-10% cut.
5. Promotional and static HCP features that skipped the clean-up (for example `FLD_DAYS_SINCE_LAST_INT`, `COLOC_PRAC_PEER_SHARE_3M`) rank in the top 20, so passing them straight to this step was worthwhile.

## 10. Top 1,500 features by category

The top 1,500 features by mean absolute SHAP (`RANK` 1-1,500 in `feature_importance_<loss>.csv`) for each loss, grouped by `CATEGORY`. The list includes features that were not selected; every selected feature (135 / 198) is inside the top 1,500. Categories are ordered by their share of the total SHAP in the top 1,500.

### Poisson (rank 1,500 has mean abs SHAP 0.00021)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 804 | 53.6% | 46.1% | 54 | 77 | 4 | RUNNING_TOTAL_PATIENTS_START_KERENDIA<br>PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>RUNNING_TOTAL_RX_CLAIMS_KERENDIA<br>PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH |
| Rx market | 284 | 18.9% | 21.8% | 28 | 32 | 1 | KERENDIA_NBRX_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_6_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M<br>TOTAL_HCP_NRX_CLAIMS_KERENDIA_IN_LAST_3_MONTH |
| Promotional - personal | 52 | 3.5% | 13.0% | 23 | 0 | 3 | FLD_DAYS_SINCE_LAST_INT<br>FLD_INT_TOTAL_3M<br>FLD_INT_KER_PRIMARY_3M<br>FLD_MAIN_REP_SHARE_12M<br>FLD_INT_TOTAL_6M |
| Patient events | 227 | 15.1% | 8.3% | 9 | 20 | 8 | MIN_EVENT_TIME_KERENDIA_TIME_MIN<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS<br>PCT_OF_PATIENTS_THE_HCP_STARTED_ON_SGLT2_IN_LAST_90_DAYS_RX<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_360_DAYS |
| Promotional - non-personal | 53 | 3.5% | 6.0% | 5 | 0 | 5 | MONTHS_SINCE_FIRST_KERENDIA_RX<br>DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M<br>KERENDIA_WRITER_EVER_FLAG<br>DTC_SEARCH_CLICKS_PER_1K_ADULTS_3M<br>DIGITAL_HISTORY_MONTHS |
| Static HCP | 65 | 4.3% | 4.3% | 15 | 14 | 20 | COLOC_PRAC_PEER_SHARE_3M<br>COLOC_HQ_PEER_SHARE_3M<br>TOTAL_NBRX_SGLT2_CKD_IN_LAST_12_MONTH<br>DAYS_SINCE_ENTRESTO_LOE<br>TERR_SDOH_HISPANIC |
| Veeva Link | 11 | 0.7% | 0.5% | 1 | 0 | 51 | veeva_score_age_months<br>veeva_network_breadth<br>veeva_industry_engagement<br>veeva_best_decile<br>veeva_cl_decile_htn |
| Derived in combine | 2 | 0.1% | 0.0% | 0 | 2 | 433 | MONTHS_SINCE_KER_LAUNCH<br>CALENDAR_YEAR |
| Market access | 2 | 0.1% | 0.0% | 0 | 0 | 582 | CPY_DAYS_SINCE_LAST_FILL<br>FTP_PAT_AGE_65_74_SHARE_12M |

### Tweedie (rank 1,500 has mean abs SHAP 0.00038)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 836 | 55.7% | 51.7% | 77 | 80 | 2 | RUNNING_TOTAL_PATIENTS_START_KERENDIA<br>PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH<br>PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH<br>PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH |
| Rx market | 279 | 18.6% | 21.0% | 41 | 34 | 1 | KERENDIA_NBRX_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_6_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>KERENDIA_NBRX_IN_LAST_3_MONTH<br>RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M |
| Promotional - personal | 39 | 2.6% | 10.7% | 25 | 0 | 3 | FLD_DAYS_SINCE_LAST_INT<br>FLD_INT_TOTAL_3M<br>FLD_INT_TOTAL_6M<br>FLD_INT_KER_PRIMARY_3M<br>FLD_KER_PRIMARY_SHARE_12M |
| Static HCP | 69 | 4.6% | 6.9% | 27 | 16 | 13 | COLOC_PRAC_PEER_SHARE_3M<br>TERR_SDOH_HISPANIC<br>TERR_SDOH_WHITE<br>COLOC_HQ_PEER_SHARE_3M<br>COUNTY_SDOH_LT_HS |
| Patient events | 221 | 14.7% | 6.0% | 15 | 22 | 19 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS<br>PCT_OF_PATIENTS_THE_HCP_STARTED_ON_SGLT2_IN_LAST_90_DAYS_RX<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_180_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_LISINOPRIL_OR_HYDROCHLOROTHI_IN_LAST_360_DAYS<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_METFORMIN_HYDROCHLORIDE_E_IN_LAST_360_DAYS |
| Promotional - non-personal | 44 | 2.9% | 2.7% | 10 | 0 | 21 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M<br>MONTHS_SINCE_FIRST_KERENDIA_RX<br>DTC_SEARCH_CLICKS_PER_1K_ADULTS_1M<br>DIGITAL_DAYS_SINCE_LAST_EXPOSURE<br>DTC_SEARCH_CLICKS_PER_1K_ADULTS_3M |
| Veeva Link | 10 | 0.7% | 0.9% | 3 | 0 | 26 | veeva_score_age_months<br>veeva_network_breadth<br>veeva_practice_n_peers<br>veeva_industry_engagement<br>veeva_pay_log_total_3y |
| Derived in combine | 2 | 0.1% | 0.0% | 0 | 2 | 624 | MONTHS_SINCE_KER_LAUNCH<br>CALENDAR_YEAR |

### Poisson vs Tweedie

814 of the 1,500 features are in both lists (54.3%).

| Category | Poisson features | Tweedie features | Difference | Poisson SHAP share | Tweedie SHAP share |
| --- | --- | --- | --- | --- | --- |
| Claims | 804 | 836 | +32 | 46.1% | 51.7% |
| Rx market | 284 | 279 | -5 | 21.8% | 21.0% |
| Promotional - personal | 52 | 39 | -13 | 13.0% | 10.7% |
| Patient events | 227 | 221 | -6 | 8.3% | 6.0% |
| Promotional - non-personal | 53 | 44 | -9 | 6.0% | 2.7% |
| Static HCP | 65 | 69 | +4 | 4.3% | 6.9% |
| Veeva Link | 11 | 10 | -1 | 0.5% | 0.9% |
| Derived in combine | 2 | 2 | +0 | 0.0% | 0.0% |
| Market access | 2 | 0 | -2 | 0.0% | 0.0% |

### Reading the category view

* **Claims dominates by count** (54-56% of the 1,500) but holds a lower share of the SHAP than of the count under Poisson (46.1%). Many claim features are long-tail variants with small individual importance.
* **Promotional - personal is the most efficient category**: only 39-52 features (under 4% of the list) carry 10.7-13.0% of the SHAP, and about half of them are selected (23 / 25).
* **Rx market** carries about 21% of the SHAP with under 19% of the features, led by Kerendia NBRx history.
* Tweedie moves weight towards Claims (+5.6 points of SHAP) and Static HCP (+2.6 points), away from promotional features (-5.6 points across both promotional categories).
* Veeva Link, Market access and calendar features (Derived in combine) are almost absent from the top 1,500.

### Top-100 feature lists

The top 100 features per category (all features for categories with fewer than 100 in the top 1,500), for both losses, are in `top100_by_category_all_hcps.csv` (949 rows) in `.../feature_selection/_sample_all_hcps_5_train_months/model_based/top100_by_category/`. Columns: `ITERATION`, `LOSS`, `CATEGORY`, `RANK_IN_CATEGORY`, `FEATURE`, `SUB_CATEGORY`, `OVERALL_RANK`, `MEAN_ABS_SHAP`, `FOLDS_BEATING_SHADOWS`, `SELECTED`, `PROTECTED_3_0`.
