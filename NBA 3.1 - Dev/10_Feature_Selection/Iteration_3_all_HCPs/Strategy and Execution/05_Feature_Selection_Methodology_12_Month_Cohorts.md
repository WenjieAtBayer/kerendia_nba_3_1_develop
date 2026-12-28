# Kerendia NBA 3.1: Feature Selection Methodology (12-Month Cohorts, All HCPs)

Run: `combined_2026_11_26_full`, sample `all_hcps_12_train_months`, notebook `03c_nba_3_1_model_based_selection_v3_fast` (v3c), output tag `_full_rows_c2`, job run 1083058467721880 (finished successfully, 3 December 2026).

All numbers in this document are read from the run's output files: `cv_folds.csv`, `rows_summary.csv`, `run_summary.json`, `refit.csv` and `feature_importance_tweedie.csv` in `.../feature_selection/_sample_all_hcps_12_train_months/model_based_full_rows_c2/all/`.

---

## 1. Purpose

The NBA 3.1 model predicts how many new Kerendia prescriptions (NBRx) a doctor will write in the next months. After the statistical clean-up there are still **11,114 candidate features**. That is too many to explain, maintain and refresh every month, and many are near-copies of each other or carry no real signal.

The model-based step answers one question: **which features carry a signal that holds up on doctors the model has never seen, and is clearly stronger than random noise?**

---

## 2. Data that goes in

| Item | Value |
| --- | --- |
| Doctors (HCPs) | 294,726 |
| Training months (cohorts) per doctor | 12 |
| Training rows (doctor x month) | 3,536,712 (exactly 12 per doctor) |
| Training rows with at least one NBRx | 62,562 |
| Training NBRx total | 94,989 |
| Candidate features | 11,114 |
| Noise (shadow) features added | 500 |
| Columns seen by each model | 11,614 |
| Test months (held out of everything) | c25-c26: 589,452 rows, 19,684 NBRx |

All training rows are kept (no down-sampling of zero-NBRx rows). Row weights are set so that every doctor has the same total weight (24) whatever the number of months, so a doctor with many months does not count more than another.

---

## 3. Method step by step

### Step 1: Add noise features ("shadows")

500 real features are picked at random and copied. In each copy, the values are **shuffled across rows**. The copy keeps the same distribution (same spread, same share of zeros) but has no link to NBRx left. These shadows show how important a feature can look **by pure chance**.

### Step 2: Split the doctors into 5 groups

The 294,726 doctors are split at random into 5 groups of about 59,000. **All 12 months of a doctor stay in the same group.** If the months of one doctor were split across training and checking, the model could recognise the doctor instead of learning a pattern, and that doctor's own history would look important.

### Step 3: Train 5 models, each one checked on unseen doctors

Each model trains on 4 groups and is checked on the fifth. Every doctor is checked exactly once and used for training four times.

| Group | Train HCPs | Train rows | Train NBRx | Held-out HCPs | Held-out rows | Held-out NBRx | Trees (early stopping) | Noise bar | Features beating the bar |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | 235,780 | 2,829,360 | 75,642 | 58,946 | 707,352 | 19,347 | 199 | 0.0018 | 422 |
| 2 | 235,781 | 2,829,372 | 75,684 | 58,945 | 707,340 | 19,305 | 226 | 0.0042 | 199 |
| 3 | 235,781 | 2,829,372 | 75,623 | 58,945 | 707,340 | 19,366 | 220 | 0.0033 | 261 |
| 4 | 235,781 | 2,829,372 | 76,599 | 58,945 | 707,340 | 18,390 | 213 | 0.0020 | 416 |
| 5 | 235,781 | 2,829,372 | 76,408 | 58,945 | 707,340 | 18,581 | 238 | 0.0027 | 317 |

Model: LightGBM with a **Tweedie loss** (suited to counts with many zeros). Learning rate 0.05, 63 leaves, depth 7, at least 100 rows per leaf, 80% of rows and 50% of features sampled per tree, L1 and L2 penalty 1.0. The number of trees is chosen by early stopping on the held-out group.

The Tweedie power is chosen on group 1 by comparing 1.1 and 1.3 on held-out doctors: **1.3** won (held-out Poisson deviance 0.09339 with 199 trees, against 0.09357 with 332 trees for 1.1).

### Step 4: Measure feature importance with SHAP

For each of the 5 models:

1. **10,000 rows are drawn at random from the held-out group** (about 1.4% of its 707,000 rows), so importance is measured on doctors the model did not train on.
2. **SHAP values** (LightGBM's exact TreeSHAP) split every prediction into one contribution per feature. They are on the model's log scale.
3. **Importance = mean absolute SHAP value** over the 10,000 rows. The absolute value stops pushes up and pushes down from cancelling out. A feature the model never uses scores 0.

### Step 5: Compare with the noise bar

In each model, the **noise bar is the highest importance among the 500 shadows**. It is the maximum, not the average, so a real feature has to beat the luckiest noise feature. The bar differs between groups (0.0018 to 0.0042), so the number of features passing differs too (199 to 422).

### Step 6: Selection rule (stability vote)

A feature is **selected if it beats the noise bar in at least 3 of the 5 models**. One model on its own can pass a feature by chance; a majority across five independent groups of doctors cannot.

| Models in which the feature beats the noise | Features |
| --- | --- |
| 5 of 5 | 119 |
| 4 of 5 | 55 |
| 3 of 5 | 77 |
| **Selected (3 or more)** | **251** |
| 2 of 5 | 108 |
| 1 of 5 | 353 |
| 0 of 5 | 10,402 |

A single model would have returned anywhere from 199 to 422 features depending only on which doctors happened to be held out. The vote removes that luck.

### Step 7: Ranking

Features are ranked by selection first, then by **mean absolute SHAP over the 5 models** (`MEAN_ABS_SHAP`). `MEAN_SHAP_VS_BAR` (importance divided by the noise bar, averaged over the 5 models) shows how far above or below noise a feature is.

### Step 8: Final model and test

One final model is trained on **all 3,536,712 rows with the 251 selected features** (241 trees) and scored on the test months c25-c26, which were never used above. Test error (Poisson deviance): **0.1204**, slightly better than the 5-month run (0.1211 with 122 features).

The 5 group models are only used to **choose** features. The final model is the one that goes forward.

---

## 4. Why 5 models

* **Honest check:** importance is always measured on unseen doctors.
* **Stability:** a feature must win repeatedly, not once.
* **Each doctor is used once for checking**, so the result does not depend on one particular group.
* **Cost and strength balance:** each model still trains on 80% of doctors (about 236,000). 5 groups give a clear majority vote. The whole 12-month run took 73 minutes (about 238 GB peak memory). 10 groups would double the time for little gain; 3 groups would give fewer, noisier votes.

---

## 5. Points to keep in mind

* **Near-copies split importance.** For example, the same claims measure over 1, 3, 6 and 12 months shares the credit, so each copy looks weaker than the underlying signal.
* **SHAP is measured on a 10,000-row sample** per model, so features close to the bar can move between runs.
* **Importance is not direction.** Mean absolute SHAP says how much a feature moves predictions, not whether it raises or lowers them.
* **12 months vs 5 months:** the same doctors with 2.4 times more rows let more features pass (251 vs 122); 99 of the 122 features from the 5-month list are also in the 12-month list.

---

## 6. Top features by category (top 1,500 by rank)

The top 1,500 features by overall rank are grouped by category. The CSV with the top 100 per category is:

`/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/feature_selection/_sample_all_hcps_12_train_months/model_based_full_rows_c2/top100_by_category/top100_by_category_all_hcps.csv`

(461 rows: up to 100 per category; categories with fewer than 100 features in the top 1,500 list all of them. 249 of the 251 selected features are in the file; the other 2 are Claims features ranked below 100th within Claims, since 102 Claims features are selected.)

### 6.1 Summary

| Category | Candidates | In top 1,500 | Selected (of 251) | Best rank | Share of top-1,500 importance |
| --- | --- | --- | --- | --- | --- |
| Claims | 4,793 | 817 | 102 | 2 | 47.8% |
| Rx market | 1,969 | 306 | 62 | 3 | 18.4% |
| Static HCP | 142 | 70 | 33 | 8 | 11.5% |
| Promotional - personal | 128 | 38 | 20 | 1 | 9.4% |
| Patient events | 3,413 | 216 | 22 | 80 | 7.5% |
| Promotional - non-personal | 520 | 42 | 8 | 11 | 3.5% |
| Veeva Link | 84 | 8 | 3 | 14 | 1.7% |
| Derived in combine | 3 | 3 | 1 | 113 | 0.2% |
| Market access | 62 | 0 | 0 | - | 0.0% |

Only 711 of the top 1,500 beat the noise bar in at least one model; below about rank 700 the features are no stronger than noise in any model.

### 6.2 Claims (best rank 2)

Main sub-categories in the top 1,500: Rx claims 500, Monthly claims 187, Rx NPS claims 64, Eligible patients 44, Lab claims 12, Dx claims 10.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 2 | RUNNING_TOTAL_PATIENTS_START_KERENDIA | Rx NPS claims | 0.1288 | 5 |
| 4 | PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH | Rx NPS claims | 0.0691 | 5 |
| 5 | RUNNING_TOTAL_RX_CLAIMS_KERENDIA | Rx claims | 0.0607 | 5 |
| 6 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Rx claims | 0.0549 | 5 |
| 9 | PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH | Rx NPS claims | 0.0420 | 5 |
| 12 | PCT_TOTAL_RX_CLAIMS_NEW_PRESCRIPTION_IN_LAST_1_MONTH | Rx claims | 0.0390 | 5 |
| 15 | PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Rx claims | 0.0373 | 5 |
| 16 | PCT_TOTAL_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH | Rx claims | 0.0372 | 5 |

Reading: a doctor's own Kerendia history (patients started, claims, recent share) and SGLT2 use are the strongest signals.

### 6.3 Rx market (best rank 3)

Sub-categories: NBRX 109, NRX 85, TRX 81, Competitor share 21, Adoption 6, Prior writing 4.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 3 | KERENDIA_NBRX_IN_LAST_12_MONTH | Prior writing | 0.0712 | 5 |
| 20 | TOTAL_HCP_NRX_CLAIMS_SPECIALTY_GROUP_CARD_IN_LAST_12_MONTH | NRX | 0.0345 | 5 |
| 29 | RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M | TRX | 0.0250 | 5 |
| 38 | KERENDIA_NBRX_IN_LAST_6_MONTH (NBA 3.0 feature) | Prior writing | 0.0215 | 5 |
| 42 | RUNNING_TOTAL_HCP_TRX_CLAIMS_SPECIALTY_GROUP_NP_OR_PA | TRX | 0.0198 | 5 |
| 46 | TOTAL_HCP_TRX_CLAIMS_SOB_ADD_ON_IN_LAST_1_MONTH | TRX | 0.0190 | 5 |
| 55 | RUNNING_TOTAL_HCP_NRX_CLAIMS_CHANNEL_M | NRX | 0.0157 | 5 |
| 56 | RUNNING_TOTAL_NBRX_CLAIMS_MRA | Competitor share | 0.0152 | 5 |

Reading: past Kerendia writing, cardiology volume, and MRA competitor activity matter most.

### 6.4 Static HCP (best rank 8)

Sub-categories: Census / SDoH 29, Competitor NBRx share 15, Colocation / IDN 11, Physician attributes 8, Comorbidity 5, Market events 2.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 8 | TERR_SDOH_HISPANIC | Census / SDoH | 0.0426 | 5 |
| 10 | TERR_SDOH_WHITE | Census / SDoH | 0.0418 | 5 |
| 13 | COLOC_PRAC_HCP_COUNT | Colocation / IDN | 0.0382 | 5 |
| 19 | COLOC_PRAC_PEER_SHARE_3M | Colocation / IDN | 0.0348 | 5 |
| 23 | COLOC_HQ_PEER_SHARE_3M | Colocation / IDN | 0.0282 | 5 |
| 24 | DAYS_SINCE_ENTRESTO_LOE | Market events | 0.0272 | 5 |
| 43 | HCP_GENDER_F | Physician attributes | 0.0197 | 5 |
| 48 | AFFL_CARD_ACCT_COUNT | Physician attributes | 0.0183 | 5 |

Reading: territory demographics, practice size and peer writing in the same practice are strong context signals.

### 6.5 Promotional - personal (best rank 1)

Sub-categories: F2F calls + account calls 32, Samples 4, Speaker programs 1, MSL 1.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_INT | F2F calls + account calls | 0.1349 | 5 |
| 7 | FLD_INT_TOTAL_3M | F2F calls + account calls | 0.0433 | 5 |
| 18 | FLD_INT_TOTAL_6M | F2F calls + account calls | 0.0350 | 5 |
| 34 | FLD_MAIN_REP_SHARE_12M | F2F calls + account calls | 0.0225 | 5 |
| 40 | FLD_INT_KER_PRIMARY_3M | F2F calls + account calls | 0.0212 | 5 |
| 45 | FLD_KER_PRIMARY_SHARE_12M | F2F calls + account calls | 0.0192 | 5 |
| 52 | FLD_N_ACTIVE_MONTHS_6M | F2F calls + account calls | 0.0175 | 5 |
| 58 | FLD_N_ACTIVE_MONTHS_12M | F2F calls + account calls | 0.0148 | 5 |

Reading: the single strongest feature is how recently the field team last interacted with the doctor; recent call volume and Kerendia-primary calls follow.

### 6.6 Promotional - non-personal (best rank 11)

Sub-categories: Digital paid media 18, OE 12, DTC 7, High intent signals 4, HQ email 1.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 11 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M | DTC | 0.0416 | 5 |
| 31 | KERENDIA_WRITER_EVER_FLAG | High intent signals | 0.0229 | 5 |
| 39 | MONTHS_SINCE_FIRST_KERENDIA_RX | High intent signals | 0.0213 | 5 |
| 104 | DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_1M | DTC | 0.0073 | 5 |
| 119 | MMX_HISTORY_MONTHS | High intent signals | 0.0062 | 4 |
| 127 | DIGITAL_HISTORY_MONTHS | Digital paid media | 0.0056 | 4 |
| 154 | DIGITAL_DAYS_SINCE_LAST_EXPOSURE | Digital paid media | 0.0046 | 4 |
| 162 | DTC_SEARCH_CLICKS_PER_1K_ADULTS_1M | DTC | 0.0043 | 4 |

Reading: DTC search exposure in the territory is the strongest non-personal channel.

### 6.7 Veeva Link (best rank 14)

Sub-categories: Activity and profile (T1 / T2) 5, Vendor scores (T3, asof) 2, IDN / practice expert peers (asof) 1.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 14 | veeva_score_age_months | Vendor scores (T3, asof) | 0.0377 | 5 |
| 28 | veeva_practice_n_peers | IDN / practice expert peers (asof) | 0.0252 | 5 |
| 129 | veeva_network_breadth | Activity and profile (T1 / T2) | 0.0054 | 4 |
| 456 | veeva_industry_engagement | Activity and profile (T1 / T2) | 0.0016 | 1 |
| 1241 | veeva_pay_n_companies_3y | Activity and profile (T1 / T2) | 0.0006 | 0 |
| 1261 | veeva_cl_decile_htn | Vendor scores (T3, asof) | 0.0005 | 0 |
| 1423 | veeva_pub_months_since_last | Activity and profile (T1 / T2) | 0.0005 | 0 |
| 1474 | veeva_pay_log_total_3y | Activity and profile (T1 / T2) | 0.0005 | 0 |

### 6.8 Patient events (best rank 80)

Main sub-categories: RX frequency 64, DX frequency 25, RX recency 21, PX frequency 19, DX recency 19, RX first occurrence 18.

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 80 | PCT_OF_PATIENTS_THE_HCP_STARTED_ON_SGLT2_IN_LAST_90_DAYS_RX | Add-on | 0.0107 | 5 |
| 85 | NUM_OF_PATIENTS_THE_HCP_DID_PROCEDURE_ALBUMIN_URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_360_DAYS | PX frequency | 0.0096 | 4 |
| 88 | NUM_OF_PATIENTS_THE_HCP_DIAGNOSED_WITH_CARDIOMYOPATHY_UNSPECIFIED_IN_LAST_360_DAYS | DX frequency | 0.0092 | 4 |
| 96 | MAX_EVENT_TIME_TELMISARTAN_FIRST_OCCURRENCE | RX first occurrence | 0.0079 | 5 |
| 98 | NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS (NBA 3.0 feature) | RX frequency | 0.0078 | 5 |
| 100 | PCT_OF_PATIENTS_IN_HCP_PANEL_WITH_DIABETIC_CKD_IN_LAST_365_DAYS_PATIENT | Add-on | 0.0075 | 4 |
| 107 | MAX_EVENT_TIME_DILATED_CARDIOMYOPATHY_FIRST_OCCURRENCE | DX first occurrence | 0.0069 | 4 |
| 128 | MAX_EVENT_TIME_CARDIOMYOPATHY_UNSPECIFIED_FIRST_OCCURRENCE | DX first occurrence | 0.0055 | 5 |

Reading: patient-panel signals (SGLT2 starts, UACR testing, cardiomyopathy, diabetic CKD) add detail on top of the claims totals, but each one is weaker because the signal is spread over 3,413 candidates.

### 6.9 Derived in combine (best rank 113)

| Rank | Feature | Sub-category | Mean abs SHAP | Models beating noise |
| --- | --- | --- | --- | --- |
| 113 | CALENDAR_MONTH | Calendar | 0.0065 | 5 |
| 823 | MONTHS_SINCE_KER_LAUNCH | Calendar | 0.0009 | 0 |
| 938 | CALENDAR_YEAR | Calendar | 0.0008 | 1 |

### 6.10 Market access

None of the 62 market access candidates reaches the top 1,500.

---

## 7. CSV columns

| Column | Meaning |
| --- | --- |
| ITERATION, LOSS | `all_hcps`, `tweedie` |
| CATEGORY, RANK_IN_CATEGORY | Category and rank within it (1 = strongest) |
| FEATURE, SUB_CATEGORY | Feature name and sub-category |
| OVERALL_RANK | Rank among all 11,114 candidates |
| MEAN_ABS_SHAP | Mean absolute SHAP over the 5 models |
| MEAN_SHAP_VS_BAR | Importance divided by the noise bar, averaged over the 5 models (above 1 = stronger than the best noise feature) |
| FOLDS_BEATING_SHADOWS | Number of the 5 models in which the feature beats the noise bar |
| SELECTED | True if it beats the noise in at least 3 of 5 models |
| PROTECTED_3_0 | True if it is an NBA 3.0 final feature |
