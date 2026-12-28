# Kerendia NBA 3.1: Feature Composition and Incremental Features, Baseline 2,000 vs 1,800 vs 2,200

_11 Dec 2026. Part 3 of 3. Part 1: [Methodology](01_methodology_summary.md). Part 2: [Backtesting results](02_backtesting_results.md)._

## TL;DR
* **Representation.** The baseline 2,000 leaves 8 sub-categories with fewer than 5% of their features selected. In the 1,800 and 2,200 lists every sub-category reaches at least 5%.
* **2,200 gives the business levers the most room.** It has 800 non-claims features against 314 in the baseline, with the largest gains in market access, digital paid media, OE, HQ email, samples, speaker programs and Veeva Link.
* **Claims signal is kept.** The non-claims share of total model importance rises from 28.5% (baseline) to 31.0% (2,200). Claims still carry 69.0%, because every claims feature above the noise bar is kept.
* **2,200 = 1,800 + 400 features** (200 claims + 200 non-claims). The extra features are the next-best candidates below the noise bar. Together they carry 1.32% of the model's gain: they broaden coverage without changing what drives the ranking.
* **Bottom line: we go with the 2,200-feature list.** Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.

**How to read the measures**
* **Features:** the number of features from that group in the list.
* **% importance:** the group's share of total SHAP importance in that list's own model, measured on months c25-c26. Each list sums to 100%.
* **Conversion rate:** features selected divided by all available features in that sub-category (the inventory).

## A. Features and importance by category

| Side | Category | Features: Baseline 2,000 | Features: 1,800 | Features: 2,200 | % importance: Baseline 2,000 | % importance: 1,800 | % importance: 2,200 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | Claims | 1,024 | 700 | 839 | 43.4% | 40.2% | 40.8% |
| Claims | Rx market | 321 | 241 | 275 | 19.5% | 18.4% | 19.3% |
| Claims | Patient events | 341 | 259 | 286 | 8.5% | 9.4% | 8.9% |
| Non-claims | Market access | 169 | 404 | 514 | 7.6% | 9.6% | 9.3% |
| Non-claims | Promotional - personal | 42 | 46 | 59 | 8.6% | 8.0% | 8.0% |
| Non-claims | Static HCP | 47 | 63 | 66 | 7.4% | 10.0% | 8.6% |
| Non-claims | Promotional - non-personal | 45 | 63 | 130 | 3.7% | 3.2% | 2.8% |
| Non-claims | Veeva Link | 10 | 23 | 30 | 1.1% | 1.2% | 2.3% |
| Non-claims | Calendar | 1 | 1 | 1 | 0.2% | 0.1% | 0.1% |
| **Claims total** | | **1,686** | **1,200** | **1,400** | **71.5%** | **68.0%** | **69.0%** |
| **Non-claims total** | | **314** | **600** | **800** | **28.5%** | **32.0%** | **31.0%** |

What this shows:
* **Claims carry about two-thirds of the importance in every list**, so prescribing history remains the backbone of the model.
* **Non-claims features gain about 2.5 to 3.5 points of importance.** The 2,200 list more than doubles the Veeva Link share (1.1% to 2.3%) and lifts market access from 7.6% to 9.3%.
* Promotional non-personal features almost triple in number (45 to 130), but their total importance stays small (2.8% to 3.7%). Individually these channels carry a modest signal. Including them lets the model use it where it exists.

## A. Conversion rate and importance by sub-category

Each cell shows features selected (conversion rate) and % importance. **Bold** marks a sub-category below 5% conversion.

| Category | Sub-category | Inventory | Baseline 2,000 | 1,800 | 2,200 |
| --- | --- | --- | --- | --- | --- |
| Claims | Rx claims | 3,865 | 577 (14.9%), 25.35% | 403 (10.4%), 22.89% | 474 (12.3%), 23.40% |
| Claims | Monthly claims | 3,155 | 308 (9.8%), 8.66% | 195 (6.2%), 8.23% | 245 (7.8%), 8.52% |
| Claims | Rx NPS claims | 163 | 64 (39.3%), 7.05% | 54 (33.1%), 6.77% | 61 (37.4%), 6.55% |
| Claims | Eligible patients | 217 | 46 (21.2%), 1.42% | 31 (14.3%), 1.51% | 38 (17.5%), 1.43% |
| Claims | Lab claims | 143 | 9 (6.3%), 0.72% | 8 (5.6%), 0.66% | 8 (5.6%), 0.67% |
| Claims | Dx claims | 113 | 20 (17.7%), 0.22% | 9 (8.0%), 0.15% | 13 (11.5%), 0.23% |
| Patient events | RX (first occurrence, frequency, recency) | 1,967 | 185 (9.4%), 4.62% | 109 (5.5%), 4.45% | 134 (6.8%), 4.40% |
| Patient events | DX (first occurrence, frequency, recency, hospitalization) | 1,804 | 98 (5.4%), 1.80% | 91 (5.0%), 2.43% | 91 (5.0%), 2.21% |
| Patient events | PX (first occurrence, frequency, recency, hospitalization) | 825 | **38 (4.6%)**, 0.86% | 42 (5.1%), 0.99% | 42 (5.1%), 0.82% |
| Patient events | Add-on | 40 | 15 (37.5%), 1.16% | 13 (32.5%), 1.39% | 14 (35.0%), 1.33% |
| Patient events | LAB (first occurrence, frequency, recency) | 52 | 5 (9.6%), 0.10% | 4 (7.7%), 0.11% | 5 (9.6%), 0.11% |
| Rx market | NBRX | 1,005 | 112 (11.1%), 5.56% | 85 (8.5%), 4.68% | 97 (9.7%), 4.93% |
| Rx market | TRX | 1,002 | 88 (8.8%), 3.88% | 61 (6.1%), 4.27% | 70 (7.0%), 3.95% |
| Rx market | NRX | 1,002 | 83 (8.3%), 3.74% | 62 (6.2%), 3.48% | 71 (7.1%), 3.59% |
| Rx market | Adoption | 18 | 11 (61.1%), 2.28% | 10 (55.6%), 2.20% | 11 (61.1%), 2.36% |
| Rx market | Competitor share | 183 | 24 (13.1%), 2.09% | 20 (10.9%), 1.92% | 23 (12.6%), 2.14% |
| Rx market | Prior writing | 6 | 3 (50.0%), 1.99% | 3 (50.0%), 1.89% | 3 (50.0%), 2.36% |
| Market access | MMIT plan / geo access | 103 | 61 (59.2%), 5.17% | 90 (87.4%), 4.80% | 98 (95.1%), 4.57% |
| Market access | Rx claims | 810 | 92 (11.4%), 2.15% | 264 (32.6%), 4.06% | 355 (43.8%), 4.01% |
| Market access | NBRX | 25 | 7 (28.0%), 0.09% | 18 (72.0%), 0.21% | 22 (88.0%), 0.28% |
| Market access | TRX | 25 | **1 (4.0%)**, 0.08% | 11 (44.0%), 0.28% | 13 (52.0%), 0.19% |
| Market access | NRX | 25 | 3 (12.0%), 0.02% | 8 (32.0%), 0.13% | 11 (44.0%), 0.12% |
| Market access | Prior writing | 18 | 5 (27.8%), 0.07% | 9 (50.0%), 0.11% | 11 (61.1%), 0.11% |
| Market access | Copay | 39 | **0 (0.0%)**, 0.00% | 2 (5.1%), 0.00% | 2 (5.1%), 0.00% |
| Market access | FTP | 30 | **0 (0.0%)**, 0.00% | 2 (6.7%), 0.00% | 2 (6.7%), 0.00% |
| Promotional - personal | F2F calls + account calls | 57 | 33 (57.9%), 8.16% | 36 (63.2%), 7.56% | 39 (68.4%), 7.64% |
| Promotional - personal | Samples | 30 | 4 (13.3%), 0.24% | 4 (13.3%), 0.24% | 9 (30.0%), 0.24% |
| Promotional - personal | Speaker programs | 30 | 4 (13.3%), 0.12% | 3 (10.0%), 0.11% | 7 (23.3%), 0.11% |
| Promotional - personal | MSL | 2 | 1 (50.0%), 0.05% | 1 (50.0%), 0.04% | 2 (100.0%), 0.04% |
| Promotional - personal | Messages | 3 | **0 (0.0%)**, 0.00% | 1 (33.3%), 0.00% | 1 (33.3%), 0.00% |
| Promotional - personal | iRep emails | 20 | **0 (0.0%)**, 0.00% | 1 (5.0%), 0.00% | 1 (5.0%), 0.00% |
| Promotional - non-personal | DTC | 9 | 6 (66.7%), 2.39% | 6 (66.7%), 1.74% | 6 (66.7%), 1.45% |
| Promotional - non-personal | Digital paid media | 145 | 19 (13.1%), 0.74% | 26 (17.9%), 0.59% | 53 (36.6%), 0.71% |
| Promotional - non-personal | OE | 321 | 18 (5.6%), 0.34% | 27 (8.4%), 0.43% | 60 (18.7%), 0.29% |
| Promotional - non-personal | High intent signals | 32 | 2 (6.2%), 0.22% | 3 (9.4%), 0.34% | 6 (18.8%), 0.34% |
| Promotional - non-personal | HQ email | 16 | **0 (0.0%)**, 0.00% | 1 (6.2%), 0.05% | 5 (31.2%), 0.03% |
| Static HCP | Colocation / IDN | 17 | 10 (58.8%), 3.20% | 13 (76.5%), 3.18% | 14 (82.4%), 3.06% |
| Static HCP | Census / SDoH | 24 | 23 (95.8%), 2.27% | 23 (95.8%), 2.33% | 23 (95.8%), 2.26% |
| Static HCP | Physician attributes | 22 | 6 (27.3%), 1.61% | 11 (50.0%), 2.11% | 13 (59.1%), 1.94% |
| Static HCP | Market events | 3 | **0 (0.0%)**, 0.00% | 2 (66.7%), 1.91% | 2 (66.7%), 0.92% |
| Static HCP | Comorbidity | 14 | 8 (57.1%), 0.35% | 14 (100.0%), 0.44% | 14 (100.0%), 0.38% |
| Veeva Link | Vendor scores (T3, asof) + IDN / practice expert peers (asof) | 21 | 5 (23.8%), 0.61% | 8 (38.1%), 0.78% | 11 (52.4%), 1.86% |
| Veeva Link | Activity and profile (T1 / T2) | 65 | 5 (7.7%), 0.49% | 15 (23.1%), 0.44% | 19 (29.2%), 0.39% |
| Calendar | Calendar | 3 | 1 (33.3%), 0.15% | 1 (33.3%), 0.09% | 1 (33.3%), 0.08% |

What this shows:
* **The baseline misses whole channels.** Eight sub-categories are below 5%, and six of them have no feature at all: copay, FTP, HQ email, messages, iRep emails and market events.
* **2,200 has the highest conversion of the three lists in every non-claims sub-category, or ties for it.** The largest jumps over 1,800 are in:
  * digital paid media: 17.9% to 36.6%
  * OE: 8.4% to 18.7%
  * HQ email: 6.2% to 31.2%
  * samples: 13.3% to 30.0%
  * speaker programs: 10.0% to 23.3%
  * market access Rx claims: 32.6% to 43.8%
* **Claims coverage recovers in 2,200.** The 1,800 list has lower conversion in the large claims sub-categories, for example Rx claims 10.4% and Monthly claims 6.2%. In 2,200 these move back toward baseline levels: 12.3% and 7.8%.

## B. What 2,200 adds over 1,800
The 2,200 list contains all of the 1,800 list plus exactly 400 more features. Nothing in 1,800 is missing from 2,200.

| Side | Added features | Already in baseline 2,000 | Where they come from | Share of gain in the 2,200 model | Never used in a split |
| --- | --- | --- | --- | --- | --- |
| Claims | 200 | 200 | Next claims features by Iteration 1 rank (ranks 1,394-1,631) | 0.99% | 7 |
| Non-claims | 200 | 18 | Next non-claims features by Iteration 5 incremental rank (ranks 567-789) | 0.33% | 58 |
| **Total** | **400** | **218** | | **1.32%** | **65** |

None of the 400 is above the noise bar in Iteration 1 or Iteration 5. They are the next-best candidates after all signal features were taken.

**Where the 400 land**

| Side | Sub-category | Added features |
| --- | --- | --- |
| Claims | Rx claims | 71 |
| Claims | Monthly claims | 50 |
| Claims | Patient events: RX (first occurrence, frequency, recency) | 25 |
| Claims | Rx market NBRX / NRX / TRX | 12 / 9 / 9 |
| Claims | Other claims sub-categories (eligible patients, Rx NPS, Dx, competitor share, add-on, lab, adoption) | 24 |
| Non-claims | Market access: Rx claims | 91 |
| Non-claims | Promotional: OE | 33 |
| Non-claims | Promotional: Digital paid media | 27 |
| Non-claims | Market access: MMIT plan / geo access | 8 |
| Non-claims | Promotional: Samples / Speaker programs / HQ email / High intent signals | 5 / 4 / 4 / 3 |
| Non-claims | Veeva Link (activity, vendor scores) | 7 |
| Non-claims | Other (market access NBRX / NRX / TRX / prior writing, F2F calls, MSL, physician attributes, colocation) | 18 |

**Top 20 of the 400 by gain in the 2,200 model**

| # | Feature | Side | Sub-category | Share of gain | Gain rank in 2,200 |
| --- | --- | --- | --- | --- | --- |
| 1 | TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | Claims | Rx market NBRX | 0.359% | 18 |
| 2 | veeva_score_age_months | Non-claims | Veeva Link vendor scores | 0.103% | 50 |
| 3 | AVG_TREATMENT_PER_PATIENT_IN_LAST_3_MONTH | Claims | Rx claims | 0.023% | 133 |
| 4 | TOTAL_HCP_NRX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | Claims | Rx market NRX | 0.017% | 174 |
| 5 | PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_GFR_STAGE_5_IN_LAST_6_MONTH | Claims | Monthly claims | 0.016% | 184 |
| 6 | PCT_RX_PATIENTS_DM_TYPE_NONE_IN_LAST_12_MONTH | Claims | Eligible patients | 0.016% | 186 |
| 7 | DIGITAL_CH_CUSTOM_EXPOSURE_3M | Non-claims | Digital paid media | 0.014% | 208 |
| 8 | TOTAL_HCP_TRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | Claims | Rx market TRX | 0.014% | 209 |
| 9 | MIN_DAYS_TO_PRESCRIBE_FARXIGA_POST_FIRST_CKD_DIAGNOSIS_ANY_HCP | Claims | Rx market adoption | 0.013% | 229 |
| 10 | PCT_TOTAL_RX_CLAIMS_GLP_1_AGE_GROUP_70_80_IN_LAST_12_MONTH | Claims | Rx claims | 0.012% | 246 |
| 11 | PCT_TOTAL_RX_CLAIMS_DIURETIC_NON_MRA_90_DAYS_SUPPLY_IN_LAST_12_MONTH | Claims | Rx claims | 0.010% | 301 |
| 12 | LOGRATIO_FREQ_EGFR_TEST_ALL_LOINC_VARIANTS_IN_LAST_3_MONTH | Claims | Patient events LAB | 0.009% | 345 |
| 13 | TOTAL_HCP_NBRX_CLAIMS_HYPERTENSION_FLAG_HTN_IN_LAST_3_MONTH | Claims | Rx market NBRX | 0.009% | 357 |
| 14 | RUNNING_TOTAL_DX_CLAIMS_STAGE_5 | Claims | Dx claims | 0.009% | 363 |
| 15 | TOTAL_HCP_NBRX_CLAIMS_INDICATION_GROUP_T2D_AND_CKD_AND_HF_IN_LAST_12_MONTH | Claims | Rx market NBRX | 0.009% | 375 |
| 16 | PCT_TOTAL_RX_CLAIMS_GLP_1_M_IN_LAST_1_MONTH | Claims | Rx claims | 0.008% | 402 |
| 17 | TOTAL_HCP_NBRX_CLAIMS_PAY_TYPE_MEDICAID_IN_LAST_1_MONTH | Non-claims | Market access NBRX | 0.008% | 409 |
| 18 | OE_BASIC_PRODUCT_INFO_COUNT_P12 | Non-claims | OE | 0.008% | 429 |
| 19 | PCT_RX_PATIENTS_DM_TYPE_NONE_IN_LAST_1_MONTH | Claims | Eligible patients | 0.007% | 432 |
| 20 | FLD_MSL_INTERACTION_12M | Non-claims | MSL | 0.007% | 441 |

What this shows:
* The 400 extras are a **coverage layer**. Individually they are weak (none above the noise bar; 1.32% of gain combined), and they do not change what drives the ranking.
* Two extras stand out:
  * Kerendia NBRx over the last 6 months: gain rank 18 in the 2,200 model
  * Veeva score age: gain rank 50
* The non-claims half brings channels that were thin or missing into the model. These include OE, digital paid media, HQ email, samples, speaker programs and MSL. This is what lifts conversion in most non-claims sub-categories in Part A.

## How the three lists overlap

| Segment | Claims | Non-claims | Total |
| --- | --- | --- | --- |
| In all three lists | 1,196 | 289 | 1,485 |
| Baseline and 2,200 only | 200 | 18 | 218 |
| Baseline only (dropped by both combos) | 290 | 7 | 297 |
| Both combos, not in baseline | 4 | 311 | 315 |
| 2,200 only | 0 | 182 | 182 |

Compared with the baseline, 2,200 drops 297 features. All of them are below the noise bar in Iteration 1, and 290 are claims. It adds 497 features, 493 of them non-claims. Ranking quality is unchanged (see [Part 2](02_backtesting_results.md)).

## Bottom line
**We go with the 2,200-feature list.** Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.
* It has the highest conversion rate of the three lists in every non-claims sub-category, or ties for it, and no sub-category is below 5%.
* It keeps every claims feature that carries signal, so claims still provide about two-thirds of the importance.
* The 400 features it adds over 1,800 widen channel coverage at no measurable cost to NBRx capture.

## Sources
* SHAP importance per list: `shap_importance_c25_c26.csv` in `combined_2026_12_10_step2_full/modelling/feature_combinations/{baseline_2000, combo_1800, combo_2200}/`, aggregated by category and sub-category
* `11_HCP_Level_Model/Iteration_4_feature_combinations/feature_combinations_analysis_c27_c28.md` (Analysis 1: conversion rate, overlap, incremental features)
* `analysis1_incremental_features_2200_vs_1800.csv` (full list of the 400)
