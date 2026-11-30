# NBA 3.1 Feature Selection – Iteration 3: Model-Based Selection, Segment `non_writers`

Analysis of the outputs of `03_nba_3_1_model_based_selection` with `SEGMENT = non_writers`, and of the matching rows in `04_nba_3_1_model_comparison`. Run `combined_2026_11_26_full`, sample `all_hcps_5_train_months`, statistical list `statistical_v2`. Source folder: `.../feature_selection/_sample_all_hcps_5_train_months/model_based/non_writers/` and `model_based/comparison/`. Run time: 38.0 minutes.

## 1. Method recap

The method is the same as for the other segments. LightGBM with fixed parameters, Poisson and Tweedie losses, Tweedie power chosen on fold 1 from 1.1 / 1.3 / 1.5, 5 doctor-level folds, mean absolute SHAP importance, 500 shadow features as the noise bar, selected = beats the bar in at least 3 of 5 folds, refit and scoring on c25-c26. **Every training row with an NBRx is kept, plus a random 5% of the rows without one, weighted x20.** For non-writers, any NBRx on the test months is a **new writer**, which is the main business target.

## 2. Inputs and rows

* **Candidates: 9,120 features** (`selected_features_non_writers.csv`: 8,181 kept by the clean-up + 939 pass-through).

| Set | Rows | Doctors | Rows with NBRx | NBRx | Weighted rows | Weighted NBRx |
| --- | --- | --- | --- | --- | --- | --- |
| Train, all rows | 1,361,056 | 286,102 | 6,718 | 7,583 | 6,533,069 | 36,398 |
| Train, used | 74,125 | 67,240 | 6,718 | 7,583 | 6,503,318 | 36,398 |
| Test c25-c26 | 532,635 | 267,602 | 3,809 | 4,309 | 532,635 | 4,309 |

Only 0.49% of training rows and 0.72% of test rows have an NBRx. The downsampling cuts the training rows by 95% and keeps the weighted totals almost unchanged (99.5% of weighted rows, 100% of weighted NBRx).

## 3. Tweedie power choice (fold 1)

| Power | Best iteration | Validation Poisson deviance |
| --- | --- | --- |
| 1.1 | 91 | 0.0460 |
| **1.3 (chosen)** | 148 | **0.0454** |
| 1.5 | 85 | 0.0457 |

The three powers are close (within 0.0006).

## 4. Cross-validation by fold

| Loss | Fold | Best iteration | Val rows | Val NBRx | Val Poisson deviance | Shadow bar | Features beating bar |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Poisson | 1 | 100 | 14,878 | 1,488 | 0.0464 | 0.0019 | 161 |
| Poisson | 2 | 92 | 14,853 | 1,583 | 0.0492 | 0.0012 | 224 |
| Poisson | 3 | 99 | 14,757 | 1,517 | 0.0482 | 0.0013 | 229 |
| Poisson | 4 | 85 | 14,814 | 1,577 | 0.0509 | 0.0010 | 261 |
| Poisson | 5 | 90 | 14,823 | 1,418 | 0.0458 | 0.0020 | 147 |
| Tweedie | 1 | 148 | 14,878 | 1,488 | 0.0454 | 0.0100 | 70 |
| Tweedie | 2 | 118 | 14,853 | 1,583 | 0.0482 | 0.0086 | 81 |
| Tweedie | 3 | 104 | 14,757 | 1,517 | 0.0472 | 0.0046 | 147 |
| Tweedie | 4 | 87 | 14,814 | 1,577 | 0.0496 | 0.0032 | 201 |
| Tweedie | 5 | 110 | 14,823 | 1,418 | 0.0445 | 0.0094 | 75 |

* Mean validation deviance: **Poisson 0.0481, Tweedie 0.0470**. Tweedie is lower in every fold.
* **The Tweedie shadow bar is much higher** (0.0032-0.0100 vs 0.0010-0.0020 for Poisson), so fewer features beat it (70-201 vs 147-261). This is why Tweedie selects about half as many features.
* Each validation fold has only about 1,400-1,600 NBRx, so the selection rests on a small number of positive events.

## 5. Selected features

| | Poisson | Tweedie |
| --- | --- | --- |
| Selected (>= 3 of 5 folds) | **144** | **77** |
| Beating the bar in all 5 folds | 77 | 44 |
| NBA 3.0 protected among them | 9 | 1 |
| In both losses | 62 | 62 |

Category mix:

| Category | Poisson | Tweedie |
| --- | --- | --- |
| Claims | 60 | 29 |
| Promotional - personal | 23 | 11 |
| Rx market | 22 | 8 |
| Static HCP | 17 | 18 |
| Promotional - non-personal | 10 | 5 |
| Patient events | 10 | 3 |
| Veeva Link | 2 | 3 |
| **Total** | **144** | **77** |

* The pass-through categories (promotion, static HCP, Veeva Link) make up 52 of 144 (36%) for Poisson and 37 of 77 (48%) for Tweedie. This is the highest share of the three segments: field activity and HCP context matter more when there is no Kerendia history yet.
* Very few NBA 3.0 protected features are selected (9 / 1). The NBA 3.0 final list does not cover the non-writer drivers well.

### Top 20 features – Poisson

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.1528 | No |
| 2 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0673 | No |
| 3 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims | 5 | 0.0552 | No |
| 4 | FLD_MAIN_REP_SHARE_12M | Promotional - personal | 5 | 0.0522 | No |
| 5 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0353 | No |
| 6 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | 5 | 0.0277 | No |
| 7 | PCT_TOTAL_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH | Claims | 5 | 0.0275 | No |
| 8 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.0263 | No |
| 9 | FLD_INT_TOTAL_12M | Promotional - personal | 5 | 0.0257 | No |
| 10 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH | Claims | 5 | 0.0256 | No |
| 11 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0238 | No |
| 12 | RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M | Rx market | 5 | 0.0230 | No |
| 13 | FLD_INT_TOTAL_3M | Promotional - personal | 5 | 0.0229 | No |
| 14 | FLD_KER_PRIMARY_SHARE_12M | Promotional - personal | 5 | 0.0227 | No |
| 15 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M | Promotional - non-personal | 5 | 0.0223 | No |
| 16 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0217 | No |
| 17 | FLD_INT_KER_PRIMARY_3M | Promotional - personal | 5 | 0.0216 | No |
| 18 | COLOC_HQ_PEER_SHARE_3M | Static HCP | 5 | 0.0214 | No |
| 19 | COLOC_PRAC_PEER_SHARE_3M | Static HCP | 5 | 0.0210 | No |
| 20 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH | Claims | 5 | 0.0205 | No |

### Top 20 features – Tweedie (power 1.3)

| Rank | Feature | Category | Folds | Mean abs SHAP | NBA 3.0 protected |
| --- | --- | --- | --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_INT | Promotional - personal | 5 | 0.1741 | No |
| 2 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | 5 | 0.0702 | No |
| 3 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Claims | 5 | 0.0658 | No |
| 4 | FLD_MAIN_REP_SHARE_12M | Promotional - personal | 5 | 0.0650 | No |
| 5 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M | Promotional - non-personal | 5 | 0.0466 | No |
| 6 | FLD_INT_TOTAL_6M | Promotional - personal | 5 | 0.0460 | No |
| 7 | veeva_score_age_months | Veeva Link | 5 | 0.0396 | No |
| 8 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH | Claims | 5 | 0.0386 | No |
| 9 | COLOC_PRAC_PEER_SHARE_3M | Static HCP | 5 | 0.0366 | No |
| 10 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH | Claims | 5 | 0.0339 | No |
| 11 | COLOC_HQ_PEER_SHARE_3M | Static HCP | 5 | 0.0333 | No |
| 12 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Claims | 5 | 0.0333 | No |
| 13 | PCT_TOTAL_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH | Claims | 5 | 0.0308 | No |
| 14 | RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M | Rx market | 5 | 0.0307 | No |
| 15 | TERR_SDOH_HISPANIC | Static HCP | 5 | 0.0306 | No |
| 16 | FLD_INT_KER_PRIMARY_12M | Promotional - personal | 4 | 0.0287 | No |
| 17 | KERENDIA_WRITER_EVER_FLAG | Promotional - non-personal | 5 | 0.0279 | No |
| 18 | FLD_N_ACTIVE_MONTHS_12M | Promotional - personal | 5 | 0.0267 | No |
| 19 | TERR_SDOH_WHITE | Static HCP | 5 | 0.0265 | No |
| 20 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_UACR_STAGE_UNKNOWN_WITH_KERENDIA_IN_LAST_3_MONTH | Claims | 5 | 0.0263 | No |

* **Field interaction recency (`FLD_DAYS_SINCE_LAST_INT`) is the strongest driver for both losses**, more than twice the next feature.
* Earlier Kerendia claims seen in the claims data (12-month and running total), SGLT2 adoption (patient starts, claims share), rep coverage share, DTC search, and peer co-location (practice and HQ) follow.
* No NBA 3.0 protected feature is in either top 20.

## 6. Refit and test metrics (c25-c26, 532,635 non-writer HCP-months)

| Loss | Features | Refit rounds | Test Poisson deviance |
| --- | --- | --- | --- |
| Poisson | 144 | 103 | 0.0663 |
| Tweedie | 77 | 125 | **0.0657** |

Capture **within non-writers** (non-writers ranked only against other non-writers):

| Loss | Top share | Rows in top | New writers in top (of 3,809) | New-writer capture | NBRx capture |
| --- | --- | --- | --- | --- | --- |
| Poisson | 5% | 26,633 | 1,494 | 39.22% | 41.84% |
| Poisson | 10% | 53,264 | 2,064 | 54.19% | 56.93% |
| Poisson | 20% | 106,528 | 2,655 | 69.70% | 71.80% |
| Tweedie | 5% | 26,633 | 1,471 | 38.62% | 41.45% |
| Tweedie | 10% | 53,264 | 2,039 | 53.53% | 56.14% |
| Tweedie | 20% | 106,528 | 2,652 | 69.62% | 71.48% |

The top 5% of non-writers contain **7.8x** their share of new writers (39.2% vs 5%), and the top 10% contain more than half of them.

## 7. Decile table (test months, within non-writers)

| Decile | Rows | NBRx (Poisson) | New writers (Poisson) | NBRx share (Poisson) | NBRx (Tweedie) | New writers (Tweedie) | NBRx share (Tweedie) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 53,262 | 2,453 | 2,064 | 56.93% | 2,419 | 2,039 | 56.14% |
| 2 | 53,264 | 641 | 591 | 14.88% | 661 | 613 | 15.34% |
| 3 | 53,263 | 350 | 326 | 8.12% | 409 | 376 | 9.49% |
| 4 | 53,264 | 260 | 250 | 6.03% | 269 | 257 | 6.24% |
| 5 | 53,264 | 217 | 209 | 5.04% | 196 | 184 | 4.55% |
| 6 | 53,263 | 133 | 125 | 3.09% | 135 | 129 | 3.13% |
| 7 | 53,264 | 109 | 104 | 2.53% | 89 | 87 | 2.07% |
| 8 | 53,263 | 66 | 65 | 1.53% | 69 | 65 | 1.60% |
| 9 | 53,264 | 58 | 53 | 1.35% | 44 | 41 | 1.02% |
| 10 | 53,264 | 22 | 22 | 0.51% | 18 | 18 | 0.42% |

Poisson is slightly stronger in decile 1. Tweedie is slightly stronger in deciles 2-3 and puts fewer NBRx in the bottom deciles (8-10: 131 vs 146).

## 8. Role in the two-model approach (notebook 04)

In the two-model approach this model scores the non-writers and the writer model scores the writers. Both go into one ranking on the same test rows as the one-model (`all`) approach. New-writer capture in that combined ranking:

| Top share | One model, Poisson | One model, Tweedie | Two models, Poisson | Two models, Tweedie |
| --- | --- | --- | --- | --- |
| 5% | 7.59% | 6.88% | **11.39% (+50.2%)** | 10.63% (+40.1%) |
| 10% | 30.01% | 30.06% (+0.2%) | 31.58% (+5.3%) | **32.37% (+7.9%)** |
| 20% | 57.84% | 58.68% (+1.5%) | 58.60% (+1.3%) | **58.83% (+1.7%)** |

Lift is against one model, Poisson. In the combined ranking, existing-writer NBRx capture drops by 0.9-1.1 points at 5% and by 0.5-0.7 points at 10% (see the writers analysis).

Feature overlap:

| Comparison | Poisson | Tweedie |
| --- | --- | --- |
| Non-writer list size | 144 | 77 |
| Also selected by the writer model | 40 | 22 |
| Poisson vs Tweedie overlap (non-writers) | 62 | 62 |
| Selected only by the two segment models, not by `all` | 96 | 45 |

* The two-model approach differs from the one model only in how non-writers and writers are scored separately. Its gain in new-writer capture at the top 5-10% shows that the dedicated non-writer model ranks new writers higher in the combined list than the one model does.
* The one model's own new-writer capture inside the top 10% (about 30%) is much lower than this model's within-segment capture (54%), but the two numbers use different rankings and are not directly comparable.

## 9. Key takeaways

1. From 9,120 candidates the non-writer model keeps **144 (Poisson) / 77 (Tweedie)** features. Only 62 are shared, so the list for this segment depends strongly on the loss.
2. **Tweedie (power 1.3) fits slightly better** (CV 0.0470 vs 0.0481, test 0.0657 vs 0.0663) with half the features, while **Poisson captures slightly more new writers at the top** (39.2% vs 38.6% at 5%; 54.2% vs 53.5% at 10%).
3. New writers are predicted mainly by **field-engagement recency and intensity**, earlier Kerendia claims, SGLT2 adoption, DTC exposure and peer co-location. Very few NBA 3.0 features are selected (9 / 1), so the 3.1 features add the most value here.
4. Inside the two-model approach, this model raises new-writer capture at the top 5% of all HCPs by 40-50% compared with the one model, at a cost of about 1 point of writer NBRx capture.
5. The signal rests on about 6,700 training rows with an NBRx (1,418-1,583 NBRx per validation fold), so the selected list should be checked for stability (for example by repeating with another seed) before it is frozen.

## 10. Top 1,500 features by category

The top 1,500 features by mean absolute SHAP (`RANK` 1-1,500 in `feature_importance_<loss>.csv`) for each loss, grouped by `CATEGORY`. The list includes features that were not selected; every selected feature (144 / 77) is inside the top 1,500. Categories are ordered by their share of the total SHAP in the top 1,500.

### Poisson (rank 1,500 has mean abs SHAP 0.00017)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 781 | 52.1% | 45.0% | 60 | 73 | 2 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>RUNNING_TOTAL_RX_CLAIMS_KERENDIA<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH<br>TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH<br>PCT_TOTAL_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH |
| Promotional - personal | 48 | 3.2% | 21.9% | 23 | 0 | 1 | FLD_DAYS_SINCE_LAST_INT<br>FLD_MAIN_REP_SHARE_12M<br>FLD_INT_TOTAL_12M<br>FLD_INT_TOTAL_3M<br>FLD_KER_PRIMARY_SHARE_12M |
| Rx market | 237 | 15.8% | 10.8% | 22 | 26 | 12 | RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M<br>KERENDIA_NBRX_IN_LAST_12_MONTH<br>TOTAL_HCP_TRX_CLAIMS_CKD_SUPPORTIVE_IN_LAST_6_MONTH<br>TOTAL_HCP_NBRX_CLAIMS_SPECIALTY_GROUP_NEPH_IN_LAST_1_MONTH<br>RUNNING_TOTAL_HCP_NRX_CLAIMS_INDICATION_GROUP_OTHERS |
| Static HCP | 72 | 4.8% | 8.1% | 17 | 18 | 18 | COLOC_HQ_PEER_SHARE_3M<br>COLOC_PRAC_PEER_SHARE_3M<br>DAYS_SINCE_ENTRESTO_LOE<br>ACS_PCT_WHITE_NONHISP_ZC<br>COLOC_BLDG_PEER_WRITERS_3M |
| Patient events | 280 | 18.7% | 6.8% | 10 | 20 | 32 | PCT_OF_PATIENTS_THE_HCP_STARTED_ON_SGLT2_IN_LAST_90_DAYS_RX<br>MAX_EVENT_TIME_ECHO_TESTS_FIRST_OCCURRENCE<br>LOGRATIO_FREQ_LOSARTAN_POTASSIUM_IN_LAST_3_MONTH<br>MAX_EVENT_TIME_MIXED_HYPERLIPIDEMIA_FIRST_OCCURRENCE<br>LOGRATIO_FREQ_CREATININE_OTHER_SOURCE_IN_LAST_3_MONTH |
| Promotional - non-personal | 68 | 4.5% | 5.9% | 10 | 0 | 15 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M<br>MONTHS_SINCE_FIRST_KERENDIA_RX<br>KERENDIA_WRITER_EVER_FLAG<br>DIGITAL_DAYS_SINCE_LAST_EXPOSURE<br>DTC_SEARCH_CLICKS_PER_1K_ADULTS_3M |
| Veeva Link | 13 | 0.9% | 1.3% | 2 | 0 | 26 | veeva_score_age_months<br>veeva_network_breadth<br>veeva_cov_not_in_veeva<br>veeva_idn_n_peers<br>veeva_fa_decile_max_inscope |
| Derived in combine | 1 | 0.1% | 0.0% | 0 | 1 | 474 | CALENDAR_MONTH |

### Tweedie (rank 1,500 has mean abs SHAP 0.00050)

| Category | Features | Share of 1,500 | Share of SHAP | Selected | NBA 3.0 protected | Best rank | Top 5 features |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | 815 | 54.3% | 44.3% | 29 | 75 | 2 | TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH<br>RUNNING_TOTAL_RX_CLAIMS_KERENDIA<br>PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH<br>PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH<br>RUNNING_TOTAL_PATIENTS_START_KERENDIA |
| Promotional - personal | 38 | 2.5% | 13.9% | 11 | 0 | 1 | FLD_DAYS_SINCE_LAST_INT<br>FLD_MAIN_REP_SHARE_12M<br>FLD_INT_TOTAL_6M<br>FLD_INT_KER_PRIMARY_12M<br>FLD_N_ACTIVE_MONTHS_12M |
| Rx market | 233 | 15.5% | 12.6% | 8 | 22 | 14 | RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M<br>RUNNING_TOTAL_HCP_NRX_CLAIMS_SPECIALTY_GROUP_CARD<br>KERENDIA_NBRX_IN_LAST_12_MONTH<br>MIN_DAYS_TO_PRESCRIBE_FARXIGA_POST_FIRST_CKD_DIAGNOSIS_ANY_HCP<br>TOTAL_HCP_TRX_CLAIMS_CKD_SUPPORTIVE_IN_LAST_6_MONTH |
| Static HCP | 75 | 5.0% | 11.4% | 18 | 19 | 9 | COLOC_PRAC_PEER_SHARE_3M<br>COLOC_HQ_PEER_SHARE_3M<br>TERR_SDOH_HISPANIC<br>TERR_SDOH_WHITE<br>DAYS_SINCE_ENTRESTO_LOE |
| Patient events | 282 | 18.8% | 9.9% | 3 | 19 | 38 | PCT_OF_PATIENTS_THE_HCP_STARTED_ON_SGLT2_IN_LAST_90_DAYS_RX<br>MAX_EVENT_TIME_OTHER_CARDIOMYOPATHIES_FIRST_OCCURRENCE<br>NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_EPLERENONE_IN_LAST_360_DAYS<br>MAX_EVENT_TIME_MIXED_HYPERLIPIDEMIA_FIRST_OCCURRENCE<br>LOGRATIO_FREQ_NEBIVOLOL_HYDROCHLORIDE_IN_LAST_3_MONTH |
| Promotional - non-personal | 45 | 3.0% | 5.4% | 5 | 0 | 5 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M<br>KERENDIA_WRITER_EVER_FLAG<br>DTC_SEARCH_CLICKS_PER_1K_ADULTS_3M<br>MONTHS_SINCE_FIRST_KERENDIA_RX<br>DIGITAL_DAYS_SINCE_LAST_EXPOSURE |
| Veeva Link | 9 | 0.6% | 2.3% | 3 | 0 | 7 | veeva_score_age_months<br>veeva_network_breadth<br>veeva_practice_n_peers<br>veeva_industry_engagement<br>veeva_pay_log_total_3y |
| Derived in combine | 3 | 0.2% | 0.1% | 0 | 3 | 202 | CALENDAR_YEAR<br>CALENDAR_MONTH<br>MONTHS_SINCE_KER_LAUNCH |

### Poisson vs Tweedie

895 of the 1,500 features are in both lists (59.7%).

| Category | Poisson features | Tweedie features | Difference | Poisson SHAP share | Tweedie SHAP share |
| --- | --- | --- | --- | --- | --- |
| Claims | 781 | 815 | +34 | 45.0% | 44.3% |
| Promotional - personal | 48 | 38 | -10 | 21.9% | 13.9% |
| Rx market | 237 | 233 | -4 | 10.8% | 12.6% |
| Static HCP | 72 | 75 | +3 | 8.1% | 11.4% |
| Patient events | 280 | 282 | +2 | 6.8% | 9.9% |
| Promotional - non-personal | 68 | 45 | -23 | 5.9% | 5.4% |
| Veeva Link | 13 | 9 | -4 | 1.3% | 2.3% |
| Derived in combine | 1 | 3 | +2 | 0.0% | 0.1% |

### Reading the category view

* **Promotional - personal is the second-largest category by SHAP** (21.9% Poisson, 13.9% Tweedie) with only 38-48 features (about 3% of the list). It is the strongest signal for non-writers.
* **Rx market and Patient events are weaker than for writers** (Rx market 10.8-12.6% of the SHAP vs about 32% for writers). The leading patient-event features are SGLT2 starts and first occurrences of comorbidities, not Kerendia history.
* **Static HCP and Veeva Link count more here** than in the other segments (Static HCP 8.1-11.4% of the SHAP; Veeva Link 1.3-2.3%), driven by peer co-location, territory SDOH and the Veeva score age.
* **Tweedie moves weight away from field promotion** (-8.0 points of SHAP for Promotional - personal) to Static HCP (+3.3), Patient events (+3.1), Rx market (+1.8) and Veeva Link (+1.0). Only 59.7% of the top 1,500 is shared between the two losses.

### Top-100 feature lists

The top 100 features per category (all features for categories with fewer than 100 in the top 1,500), for both losses, are in `top100_by_category_non_writers.csv` (972 rows) in `.../feature_selection/_sample_all_hcps_5_train_months/model_based/top100_by_category/`. Columns: `ITERATION`, `LOSS`, `CATEGORY`, `RANK_IN_CATEGORY`, `FEATURE`, `SUB_CATEGORY`, `OVERALL_RANK`, `MEAN_ABS_SHAP`, `FOLDS_BEATING_SHADOWS`, `SELECTED`, `PROTECTED_3_0`.
