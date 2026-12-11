# NBA 3.0 modelling features (752) vs NBA 3.1 Top-2000 features: overlap analysis

Written 2026-12-09. This study puts every feature from two lists into one of three groups:

* the 752 features of the final NBA 3.0 model
* the Top 2,000 features of NBA 3.1 Feature Selection Iteration 3 (single model, train c20-c24, SHAP on c25-c26)

It starts from the earlier name study [00_nba_3_0_752_features_in_3_1.md](../00_nba_3_0_752_features_in_3_1.md). That study had no MMIT features, so no NBA 3.0 DRG payer feature found a counterpart there. This study adds matching by meaning.

## 1. The three groups

| Group | Name | What it contains | NBA 3.0 features | NBA 3.1 Top-2000 features |
| --- | --- | --- | --- | --- |
| A | **Carried-Forward Core** | Signals in both lists: exact name, renamed, close substitute, nearby time window, rebuilt equivalent, or DRG→MMIT substitute | 346 | 261 (distinct) |
| B | **NBA 3.1 Net-New Signals** | Top-2000 features that are not the counterpart of any NBA 3.0 feature | – | 1,739 |
| C | **NBA 3.0 Legacy-Only** | NBA 3.0 features with no counterpart in the Top 2,000 | 406 | – |
| | **Total** | | **752** | **2,000** |

Why 346 vs 261: one 3.1 feature can stand in for several 3.0 features. For example, `FLD_INT_F2F_6M` is the counterpart of `TOTAL_F2F_IN_LAST_5_MONTH`, `TOTAL_F2F_IN_LAST_6_MONTH` and several F2F detail-call features.

### SHAP importance per group

| View | Group A | Other group |
| --- | --- | --- |
| NBA 3.0: share of 3.0 SHAP (752 features = 100%) | **57.67%** | C: 42.33% |
| NBA 3.1: % of total SHAP of all 3.1 candidates (Top 2,000 = 97.33%) | **10.27%** | B: 87.06% |

How to read this:

* NBA 3.1 keeps the NBA 3.0 signals that carried most of the 3.0 importance. Group A holds 58% of the 3.0 SHAP, and 31 of the 3.0 top 50 are in Group A.
* Most of the 3.1 model's importance comes from signals that were not in NBA 3.0. Group A is only about 10% of 3.1 SHAP, and only 4 of the 3.1 top 50 have a 3.0 counterpart.

| Top N | 3.1 Top-N features that are in Group A | 3.0 Top-N features that are in Group A |
| --- | --- | --- |
| 50 | 4 | 31 |
| 100 | 10 | 56 |
| 250 | 34 | 144 |
| 500 | 73 | 262 |

## 2. Matching rules

Each NBA 3.0 feature gets at most one **primary** counterpart in the Top 2,000. Other candidates are listed in `NBA31_SECONDARY_CANDIDATES`.

| Match type | Rule |
| --- | --- |
| Exact name | Same name in the Top 2,000 |
| Renamed | Naming rule from the 752 study (for example `PRODUCT_GROUP_` dropped, or `_RX`/`_DX`/`_PX` ending dropped) |
| Close substitute | Close substitutes from the 752 study (for example indication group `..._CVD` → `..._HF`), plus `CHANGE_IN_FREQ_*` → `LOGRATIO_FREQ_*` and `ACS_PCT_WHITE_ZC` → `ACS_PCT_WHITE_NONHISP_ZC` |
| Nearby time window | Same name once the time window is removed, and windows at most 4× apart (1↔3, 3↔12, 6↔12 months, RUNNING≈24 months ↔ 6/12 months). The closest window is the primary. |
| Rebuilt equivalent | Same business concept, built again in 3.1 under a new name (table below) |
| Cross-source substitute (DRG→MMIT) | DRG % of *plans* by coverage status mapped to MMIT % of the HCP's *patients* with the same status. Same drug. Same lookback flag where available. Complements (NOT_COVERED→COVERED, NOT_PREFERRED→PREFERRED) are matched and marked *inverse direction*. |

Rebuilt equivalents used:

| NBA 3.0 concept | NBA 3.1 counterpart |
| --- | --- |
| `TOTAL_F2F_IN_LAST_N_MONTH`, F2F detail-only / group-detail calls | `FLD_INT_F2F_{1M,3M,6M}` (nearest window) |
| Samples overall / dropped / shipped (5-6 months) | `SMPL_RCVD_UNITS_12M` |
| Banner exposure (3 months, running), banner tactic exposure | `DIGITAL_CH_BANNER_EXPOSURE_12M` |
| HQ email exposure / light engagement | `HQ_EMAIL_SENT_12M` / `HQ_EMAIL_UNIQUE_OPENS_12M` |
| DTC Facebook + Instagram impressions / clicks | `DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_1M` / `DTC_SOCIAL_CLICKS_PER_1K_ADULTS_3M` |
| `AFFL_COUNT` | `AFFL_DISTINCT_ACCT_COUNT` |
| `TOTAL_HCP_RX_REJECTED_KERENDIA_CLAIMS_*` | `(RUNNING_)TOTAL_REJECTED_RX_CLAIMS_KERENDIA_*` |
| `..._ACE_INHIBITORS_AND_COMBOS`, `..._ANGIOTENSIN_II_RECEPTOR_ANTAGONISTS_AND_COMBOS`, `..._DIURETICS_AND_COMBOS` | `..._ACE`, `..._ARB`, `..._DIURETICS` |
| `..._SPEC_NEPHROLOGY` | `..._SPECIALTY_GROUP_NEPH` |
| `PERC_FARXIGA_NBRX_SHARE` (no window) | `PERC_FARXIGA_NBRX_SHARE_12M` (3M is the secondary) |

Not matched, on purpose: features where 3.1 only has a different entity or a narrower measure. Examples: BHO-team F2F, speaker programs, call duration, iRep email, the WebMD / Health Union / Sharecare / Healthline DTC publishers, specialty flags, mail-order channel claims, and `NUM_HCPS_IN_BUILDING`. 3.1 `COLOC_PRAC_HCP_COUNT` counts *Kerendia writers* in the practice, not all HCPs, so it is not the same thing.

## 3. Group A – Carried-Forward Core (346 NBA 3.0 → 261 NBA 3.1)

### By match type

| Match type | NBA 3.0 features | Distinct 3.1 features | NBA 3.0 SHAP % |
| --- | --- | --- | --- |
| Exact name | 141 | 141 | 19.65 |
| Nearby time window | 80 | 71 | 7.46 |
| Rebuilt equivalent | 47 | 24 | 15.74 |
| Cross-source substitute (DRG→MMIT) | 38 | 17 | 3.77 |
| Renamed | 27 | 27 | 8.72 |
| Close substitute | 13 | 10 | 2.32 |

The 176 features already matched in the 752 study (140 same name, 27 renamed, 9 close substitutes) are all still in Group A. There is one more exact match: `PCT_PLANS_KERENDIA_UNRESTRICTED` now exists in 3.1 Market access (3.1 rank 1,683). The other 169 come from the new matching by meaning.

"Rebuilt equivalent" is small in count (47) but carries 15.74% of 3.0 SHAP. That is because it holds the 3.0 F2F features: 3.0 rank 1 `TOTAL_F2F_IN_LAST_6_MONTH` and ranks 9, 13, 14 and 18 all map to `FLD_INT_F2F_*`.

### The NBA 3.0 top 10 that carry forward

| 3.0 rank | NBA 3.0 feature | NBA 3.1 counterpart | 3.1 rank |
| --- | --- | --- | --- |
| 1 | `TOTAL_F2F_IN_LAST_6_MONTH` | `FLD_INT_F2F_6M` | 93 |
| 2 | `TOTAL_HCP_NBRX_CLAIMS_PRODUCT_GROUP_KERENDIA_IN_LAST_12_MONTH` | `TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH` | 82 |
| 4 | `RUNNING_TOTAL_HCP_NBRX_CLAIMS_PRODUCT_GROUP_KERENDIA` | `RUNNING_TOTAL_HCP_NBRX_CLAIMS_KERENDIA` | 174 |
| 6 | `AFFL_COUNT` | `AFFL_DISTINCT_ACCT_COUNT` | 1,343 |
| 7 | `RUNNING_TOTAL_HCP_RX_REJECTED_KERENDIA_CLAIMS` | `RUNNING_TOTAL_REJECTED_RX_CLAIMS_KERENDIA` | 268 |
| 9 | `TOTAL_F2F_IN_LAST_5_MONTH` | `FLD_INT_F2F_6M` | 93 |

The 3.0 features at ranks 3, 5, 8 and 10 are in Group C (section 5).

### By NBA 3.0 family

| NBA 3.0 family | Total | A | C | 3.0 SHAP % in A | 3.0 SHAP % in C |
| --- | --- | --- | --- | --- | --- |
| Rx claims (other products) | 294 | 105 | 189 | 14.18 | 20.39 |
| Kerendia prior writing (NBRx/NPS) | 110 | 71 | 39 | 17.98 | 4.89 |
| Lab claims | 97 | 29 | 68 | 1.93 | 4.53 |
| Market access / payer | 70 | 51 | 19 | 5.01 | 1.54 |
| Other / unmapped | 51 | 30 | 21 | 4.90 | 5.69 |
| Dx / comorbidity claims | 48 | 21 | 27 | 1.22 | 1.88 |
| Promotion - F2F/calls | 32 | 15 | 17 | 7.77 | 0.37 |
| Px claims | 27 | 14 | 13 | 2.32 | 0.72 |
| Promotion - digital/email | 13 | 7 | 6 | 0.74 | 0.27 |
| HCP profile / affiliation | 9 | 3 | 6 | 1.63 | 1.08 |
| Adoption speed | 1 | 0 | 1 | 0.00 | 0.96 |

* **Kerendia prior writing** carries forward best: 71 of 110 features and 18% of 3.0 SHAP.
* **Promotion F2F** loses many features (17 of 32 in C), but those are low-importance call subtypes. The F2F signal itself (7.77% of 3.0 SHAP) is kept.
* **Rx claims (other products)** is the largest leftover: 189 features and 20.39% of 3.0 SHAP are in C.

### Rank movement (3.0 rank → 3.1 rank of the counterpart)

The median 3.1 rank of the 261 Group A counterparts is 912.

Biggest risers:

| NBA 3.0 feature | 3.0 rank | NBA 3.1 counterpart | 3.1 rank | Match type |
| --- | --- | --- | --- | --- |
| `TOTAL_F2F_AND_DETAIL_ONLY_IN_LAST_6_MONTH` | 721 | `FLD_INT_F2F_6M` | 93 | Rebuilt equivalent |
| `TOTAL_F2F_AND_DETAIL_ONLY_IN_LAST_2_MONTH` | 736 | `FLD_INT_F2F_3M` | 115 | Rebuilt equivalent |
| `KERENDIA_NBRX_IN_LAST_5_MONTH` | 610 | `KERENDIA_NBRX_IN_LAST_6_MONTH` | 8 | Nearby time window |
| `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_30_DAYS_RX` | 723 | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_KERENDIA_IN_LAST_90_DAYS` | 129 | Nearby time window |
| `KERENDIA_NBRX_IN_LAST_6_MONTH` | 504 | `KERENDIA_NBRX_IN_LAST_6_MONTH` | 8 | Exact name |
| `TOTAL_RX_CLAIMS_SGLT2_AGE_GROUP_70_80_IN_LAST_6_MONTH` | 626 | same | 133 | Exact name |

Biggest fallers (still in the Top 2,000, but near the bottom):

| NBA 3.0 feature | 3.0 rank | NBA 3.1 counterpart | 3.1 rank | Match type |
| --- | --- | --- | --- | --- |
| `PCT_PLANS_KERENDIA_UNRESTRICTED` | 28 | same | 1,683 | Exact name |
| `PERC_HOSPITALIZED_HCP_CLAIMS_FOR_ALL_PROCEDURES_IN_LAST_12_MONTH_PX` | 94 | `..._IN_LAST_6_MONTH` | 1,794 | Nearby time window |
| `RUNNING_TOTAL_HCP_NBRX_CLAIMS_PAY_TYPE_MEDICAID` | 98 | `TOTAL_HCP_NBRX_CLAIMS_PAY_TYPE_MEDICAID_IN_LAST_12_MONTH` | 1,778 | Nearby time window |
| `PCT_TOTAL_RX_CLAIMS_DIURETIC_NON_MRA_M_IN_LAST_12_MONTH` | 104 | same | 1,780 | Exact name |
| `PCT_TOTAL_RX_CLAIMS_METFORMIN_AGE_GROUP_60_70_IN_LAST_1_MONTH` | 121 | same | 1,991 | Exact name |
| `TOTAL_EVENTS_TIME_180_DAYS_PX` | 196 | same | 1,993 | Exact name |
| `PCT_PLANS_JARDIANCE_NOT_COVERED` | 219 | `PCT_PAT_JARDIANCE_COVERED` | 1,917 | DRG→MMIT |

## 4. Group B – NBA 3.1 Net-New Signals (1,739 features, 87.06% of 3.1 SHAP)

### By NBA 3.1 category (all Top 2,000)

| 3.1 category | Top 2,000 | A | B | % SHAP in A | % SHAP in B |
| --- | --- | --- | --- | --- | --- |
| Claims | 1,147 | 135 | 1,012 | 2.90 | 47.20 |
| Patient events | 325 | 26 | 299 | 1.34 | 5.98 |
| Rx market | 322 | 56 | 266 | 4.51 | 15.93 |
| Market access | 60 | 18 | 42 | 0.44 | 1.44 |
| Static HCP | 51 | 17 | 34 | 0.54 | 3.66 |
| Promotional - non-personal | 47 | 5 | 42 | 0.10 | 2.97 |
| Promotional - personal | 37 | 4 | 33 | 0.43 | 8.75 |
| Veeva Link | 11 | 0 | 11 | 0.00 | 1.14 |

### New concepts vs new windows of carried-forward concepts

| Group B type | Features | % of 3.1 SHAP | In the 3.1 top 100 |
| --- | --- | --- | --- |
| New concept (no Group A feature with the same name stem) | 1,638 | 79.59 | 82 |
| Other window of a Group A concept (for example `KERENDIA_NBRX_IN_LAST_12_MONTH`; the 6M version is in A) | 101 | 7.47 | 8 |

### Themes in Group B

Themes are assigned by name prefix and stored in column `THEME`.

| Theme | Features | % of 3.1 SHAP | Best 3.1 rank |
| --- | --- | --- | --- |
| Rx claim shares (`PCT_TOTAL_RX_*`) | 563 | 25.59 | 4 |
| Running totals | 198 | 11.98 | 2 |
| Field activity (`FLD_*`) | 30 | 8.71 | 1 |
| Other (Claims), e.g. `PCT_TOTAL_PATIENTS_START_*` | 171 | 8.35 | 5 |
| HCP NBRx/NRx/TRx counts | 157 | 6.70 | 18 |
| Rx claim counts | 161 | 5.87 | 16 |
| Other (Rx market) | 28 | 4.62 | 3 |
| SDOH (territory/county) | 7 | 1.66 | 14 |
| Co-location peers (`COLOC_*`) | 9 | 1.62 | 31 |
| Other (Patient events) | 26 | 1.55 | 33 |
| DTC search/social (DMA-normalised) | 3 | 1.40 | 9 |
| Log-ratio trend | 97 | 1.36 | 128 |
| Patient counts | 69 | 1.34 | 146 |
| OE / OptimizeRx (`OE_*`) | 23 | 1.15 | 47 |
| Veeva Link | 11 | 1.14 | 13 |
| First occurrence | 65 | 1.12 | 145 |
| MMIT patient-weighted access (`PCT_PAT_*`) | 27 | 0.76 | 113 |
| Other (Market access) | 15 | 0.68 | 77 |
| Recency (time-min) | 44 | 0.61 | 149 |
| Other (Static HCP) | 12 | 0.31 | 140 |
| Other (Promotional - non-personal) | 2 | 0.23 | 104 |
| Digital channel | 13 | 0.18 | 557 |
| ACS ZIP demographics | 4 | 0.07 | 433 |
| Samples (`SMPL_*`) | 3 | 0.04 | 651 |
| HQ email | 1 | 0.01 | 1,061 |

Main new signal families:

* **Kerendia patient-start and claim-share features**, e.g. `RUNNING_TOTAL_PATIENTS_START_KERENDIA` (rank 2) and `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` (rank 4).
* **Field-activity recency and intensity**, e.g. `FLD_DAYS_SINCE_LAST_INT` (rank 1, 4.74% of SHAP).
* **DTC search per 1k adults**.
* **Veeva Link network features**.
* **Territory SDOH**.
* **Co-location peer writing**.
* **MMIT patient-weighted access** that has no DRG counterpart, e.g. `KERENDIA_VS_FARXIGA_ACCESS_DISADVANTAGE` and `GEO_KERENDIA_UNRESTRICTED_STATE`.

### Group B top 25

| 3.1 rank | NBA 3.1 feature | Category | % SHAP |
| --- | --- | --- | --- |
| 1 | `FLD_DAYS_SINCE_LAST_INT` | Promotional - personal | 4.74 |
| 2 | `RUNNING_TOTAL_PATIENTS_START_KERENDIA` | Claims | 3.04 |
| 3 | `KERENDIA_NBRX_IN_LAST_12_MONTH` | Rx market | 2.53 |
| 4 | `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` | Claims | 1.74 |
| 5 | `PCT_TOTAL_PATIENTS_START_KERENDIA_IN_LAST_12_MONTH` | Claims | 1.65 |
| 6 | `PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_12_MONTH` | Claims | 1.61 |
| 7 | `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_12_MONTH` | Claims | 1.40 |
| 9 | `DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_3M` | Promotional - non-personal | 1.04 |
| 10 | `RUNNING_TOTAL_RX_CLAIMS_KERENDIA` | Claims | 0.94 |
| 11 | `PCT_TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH` | Claims | 0.90 |
| 12 | `PCT_TOTAL_PATIENTS_START_SGLT2_IN_LAST_6_MONTH` | Claims | 0.85 |
| 13 | `veeva_network_breadth` | Veeva Link | 0.82 |
| 14 | `TERR_SDOH_WHITE` | Static HCP | 0.81 |
| 15 | `PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_NO_NEW_TREATMENT_IN_LAST_12_MONTH` | Claims | 0.77 |
| 16 | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_3_MONTH` | Claims | 0.76 |
| 17 | `RUNNING_TOTAL_HCP_TRX_CLAIMS_CHANNEL_M` | Rx market | 0.75 |
| 18 | `TOTAL_HCP_TRX_CLAIMS_SOB_ADD_ON_IN_LAST_1_MONTH` | Rx market | 0.73 |
| 19 | `TOTAL_RX_CLAIMS_GLP_1_NEW_PRESCRIPTION_IN_LAST_12_MONTH` | Claims | 0.73 |
| 20 | `PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_NO_NEW_TREATMENT_IN_LAST_6_MONTH` | Claims | 0.72 |
| 21 | `PCT_TOTAL_RX_CLAIMS_SGLT2_WO_INVOKANA_300MG_IN_LAST_3_MONTH` | Claims | 0.72 |
| 22 | `RUNNING_TOTAL_HCP_NRX_CLAIMS_CHANNEL_M` | Rx market | 0.70 |
| 23 | `PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_DX_GFR_STAGE_3_WITH_SGLT2_IN_LAST_3_MONTH` | Claims | 0.70 |
| 24 | `TOTAL_RX_CLAIMS_KERENDIA_IN_LAST_6_MONTH` | Claims | 0.68 |
| 25 | `TERR_SDOH_HISPANIC` | Static HCP | 0.66 |

3.1 rank 8 is `KERENDIA_NBRX_IN_LAST_6_MONTH`, which is in Group A.

## 5. Group C – NBA 3.0 Legacy-Only (406 features, 42.33% of 3.0 SHAP)

| Reason | Features | NBA 3.0 SHAP % | Best 3.0 rank |
| --- | --- | --- | --- |
| In 3.1 but outside the Top 2,000 (3.1 RANK_ALL 2,015-11,093, median 7,787) | 195 | 19.52 | 3 |
| Concept not rebuilt in 3.1 (no Top-2000 equivalent) | 146 | 17.23 | 8 |
| Not in 3.1: this window/measure was not rebuilt | 56 | 4.40 | 22 |
| Not in 3.1: drug dropped from the 3.1 event lists | 9 | 1.18 | 20 |

### Group C top 25 (by 3.0 rank)

| 3.0 rank | NBA 3.0 feature | Family | 3.0 SHAP % | Reason | 3.1 RANK_ALL of the 3.1 name |
| --- | --- | --- | --- | --- | --- |
| 3 | `KERENDIA_RX_TIME_MIN` | Kerendia prior writing | 1.95 | In 3.1, outside Top 2,000 | 2,423 |
| 5 | `MONTHS_SINCE_KER_LAUNCH` | Other / unmapped | 1.56 | In 3.1, outside Top 2,000 | 4,847 |
| 8 | `NUM_HCPS_IN_BUILDING` | Other / unmapped | 1.25 | Concept not rebuilt | |
| 10 | `TOTAL_HCP_RX_MAIL_ORDER_CHANNEL_CLAIMS_IN_LAST_12_MONTH` | Rx claims | 1.18 | Concept not rebuilt | |
| 15 | `TIME_TO_ADOPT_FARXIGA` | Adoption speed | 0.96 | In 3.1, outside Top 2,000 | 3,361 |
| 16 | `CALENDAR_MONTH` | Other / unmapped | 0.91 | In 3.1, outside Top 2,000 | 2,600 |
| 20 | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_LISINOPRIL_HCTZ_IN_LAST_360_DAYS_RX` | Rx claims | 0.65 | Drug dropped | |
| 21 | `TOTAL_RX_CLAIMS_PATIENT_WITH_1_ACTIVE_TREATMENT_IN_LAST_1_MONTH` | Rx claims | 0.61 | In 3.1, outside Top 2,000 | 10,258 |
| 22 | `FREQ_ALBUMIN__URINE_EG_MICROALBUMIN_QUANTITATIVE_IN_LAST_12_MONTH_PX` | Lab claims | 0.61 | Window/measure not rebuilt | |
| 30 | `RUNNING_TOTAL_RX_CLAIMS_GLP_1_30_DAYS_SUPPLY` | Rx claims | 0.50 | In 3.1, outside Top 2,000 | 7,606 |
| 32 | `DTC_PROMOTION_HEALTH_UNION_TOTAL_IMPRESSIONS` | Other / unmapped | 0.48 | Concept not rebuilt | |
| 35 | `RUNNING_TOTAL_HCP_TRX_CLAIMS_INDICATION_GROUP_CVD` | Rx claims | 0.48 | Concept not rebuilt | |
| 38 | `TOTAL_HCP_RX_REVERSED_KERENDIA_CLAIMS_IN_LAST_6_MONTH` | Kerendia prior writing | 0.46 | Concept not rebuilt | |
| 40 | `SYNJARDY_XR_RX_FIRST_OCCURRENCE` | Rx claims | 0.44 | In 3.1, outside Top 2,000 | 4,544 |
| 41 | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_HYDROCHLOROTHIAZIDE_IN_LAST_360_DAYS_RX` | Rx claims | 0.44 | In 3.1, outside Top 2,000 | 2,581 |
| 42 | `TOTAL_HCP_NRX_CLAIMS_ADD_ON_TO_GLIPIZIDE_IN_LAST_6_MONTH` | Rx claims | 0.43 | Concept not rebuilt | |
| 46 | `BUILDING_COLOCATION_FLAG` | HCP profile | 0.41 | Concept not rebuilt | |
| 49 | `NUM_OF_PATIENTS_THE_HCP_PRESCRIBED_WITH_RYBELSUS_IN_LAST_30_DAYS_RX` | Rx claims | 0.40 | Window/measure not rebuilt | |
| 50 | `HCP_SPECIALTY_NEPH` | HCP profile | 0.38 | Concept not rebuilt | |
| 51 | `TOTAL_HCP_TRX_CLAIMS_INDICATION_GROUP_ALL_OTHERS_IN_LAST_12_MONTH` | Rx claims | 0.37 | In 3.1, outside Top 2,000 | 9,074 |
| 54 | `TOTAL_HCP_RX_BETA_BLOCKERS_MAIL_ORDER_CHANNEL_CLAIMS_IN_LAST_6_MONTH` | Rx claims | 0.36 | Concept not rebuilt | |
| 58 | `RUNNING_TOTAL_HCP_TRX_CLAIMS_SPEC_NEPHROLOGY` | Rx claims | 0.35 | Concept not rebuilt | |
| 60 | `TELMISARTAN_HCTZ_RX_FIRST_OCCURRENCE` | Rx claims | 0.33 | Drug dropped | |
| 62 | `FREQ_ENTRESTO_IN_LAST_12_MONTH_RX` | Rx claims | 0.32 | Window/measure not rebuilt | |
| 63 | `GFR_LAB_DATA_FIRST_OCCURRENCE` | Lab claims | 0.32 | Window/measure not rebuilt | |

Things to review:

* **3.0 rank 3 `KERENDIA_RX_TIME_MIN`.** Its 3.1 name `MIN_EVENT_TIME_KERENDIA_TIME_MIN` ranks 2,423 in 3.1, just outside the cut.
* **Specialty and building features.** `HCP_SPECIALTY_NEPH`, `NUM_HCPS_IN_BUILDING` and `BUILDING_COLOCATION_FLAG` have no direct 3.1 counterpart in the Top 2,000. 3.1 has nephrology NBRx counts and Kerendia-writer co-location instead.
* **Mail-order channel claims and the CVD indication group** were not rebuilt in 3.1.

## 6. Output files

All CSVs are single files in `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/feature_selection/_sample_all_hcps_24_train_months/model_based_single_c20_c24_fv/all/`.

| File | Rows | Content |
| --- | --- | --- |
| `overlap_nba30_vs_top2000_master.csv` | 2,752 | Every feature of both lists (752 NBA 3.0 + 2,000 NBA 3.1) with `LIST`, `GROUP` and `GROUP_NAME`. Group A 3.1 rows list their 3.0 counterparts in `NBA30_COUNTERPARTS`. |
| `overlap_group_a_carried_forward_core.csv` | 346 | One row per NBA 3.0 feature: 3.0 rank, family, SHAP; match type; 3.1 counterpart, rank, % SHAP, category, definition; secondary candidates; justification |
| `overlap_group_b_nba31_net_new.csv` | 1,739 | 3.1 rank, SHAP, tier, category, definition, `THEME`, `SIBLING_OF_A` |
| `overlap_group_c_nba30_legacy_only.csv` | 406 | 3.0 rank, family, SHAP, `C_REASON`, reference 3.1 name and its RANK_ALL among all 3.1 candidates |

## 7. Caveats

* **Matching uses names and definitions only.** Values were not compared or correlated. Rebuilt and cross-source matches have the same meaning, but their values can differ.
* **DRG→MMIT matches (38) are cross-vendor.** They also have a different unit: DRG is % of plans, MMIT is % of patients. Inverse-direction pairs are marked in `JUSTIFICATION`.
* **The window rule allows windows up to 4× apart.** This includes RUNNING ↔ 6/12 months. The 80 nearby-window matches are rule-based and were not reviewed one by one. As a spot-check, 16 non-exact matches were compared with their 3.1 `BUSINESS_DEFINITION`: 4 each of close substitute, DRG→MMIT, nearby window and rebuilt. All 16 were consistent.
* **3.0 SHAP and 3.1 SHAP come from different models, samples and scales.** Compare them only within each list.
* **Group B includes other windows of carried-forward concepts** (101 features). Section 4 counts these separately from truly new concepts.
