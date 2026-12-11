# NBA 3.1 feature combinations: baseline 2,000 vs Combo 1 (1,800) vs Combo 2 (2,200), backtest c27 and c28

_Generated 11 Dec 2026 by notebook `Iteration_4_feature_combinations/02_feature_combinations_analysis` from the saved outputs of `01_lgbm_feature_combinations_backtest` (10 Dec 2026 run; nothing retrained). Every model: LightGBM Tweedie, same settings as iteration 1, trained c1-c24, checked c25-c26, backtested c27 and c28._

## TLDR
* **The 2,200 list is the 1,800 list plus exactly 400 features** (200 claims + 200 non-claims); nothing in 1,800 is missing from 2,200. None of the 400 beats the noise bar in iteration 1 or iteration 5. Together they carry 1.32% of the 2,200 model's gain, and 65 of them are never used in a split.
* **The 200 extra claims features all come from the baseline** (iteration 1 ranks 1,394-1,631). The 200 extra non-claims features are the next ones by iteration 5 rank (567-789); only 18 of them are in the baseline.
* **Backtest: the three models are statistically the same on c27 and c28.** No top-K difference (NBRx or doctors, any group, any K, any pair of models) is larger than 2 x the square root of the baseline count, the rough count-noise band. The "best" model changes from K to K and from month to month.
* **Poisson deviance** (lower is better): c27 all doctors baseline 0.12646, 1,800 0.12625, 2,200 0.12598; c28 baseline 0.12629, 1,800 0.12660, 2,200 0.12631. Differences are in the 4th decimal.
* **Calibration is the clearest difference:** the combos forecast lower totals than the baseline (c28 all doctors: forecast / actual = baseline 0.981, 1,800 0.890, 2,200 0.925). 2,200 forecasts more than 1,800 in every month and group, and is closer to 1.0 than 1,800 in 5 of 6 month x group cells.
* **What it means:** Combo 2 drops 297 baseline features that are all below the noise bar in iteration 1 (290 of them claims) and adds 497 features that are not in the baseline (493 non-claims). Ranking quality stays the same while the business levers (market access, promotion, Veeva) get more room in the model, with no measurable cost. Between the two combos, 2,200 is not better at ranking than 1,800, but it is better calibrated.

## Methodology (how the lists were built)
Summary of `10_Feature_Selection/Review/03_iteration_comparison.md` and chapter 7 of `01_step1_feature_groups.md`.
* Five selection iterations (job 1021609739898059): 1 LightGBM all features (11,264, 555 above noise), 2 XGBoost all features, 3 claims only (9,690), 4 non-claims only (1,574, 259 above noise), 5 non-claims on top of a claims model (1,574, 91 above noise; measures only what claims do not already explain). Decisions on non-claims are based on iteration 5.
* **Baseline 2,000**: top 2,000 of iteration 1 by rank (1,686 claims + 314 non-claims).
* **Combo lists** (claims = Claims, Patient events, Rx market; payer split features count as Market access):
  * Claims: every claims feature above the noise bar in iteration 1, plus at least 5% of every claims sub-category, then the rest by iteration 1 rank. 1,200 for Combo 1, 1,400 for Combo 2.
  * Non-claims: iteration 5 above-noise, then iteration 4 above-noise, then iteration 1 above-noise, then a 5% floor per sub-category (best iteration 5 rank first), then the rest by iteration 5 rank. 600 for Combo 1, 800 for Combo 2.
  * Race features are blocked from every list.

## Analysis 1: features in 2,200 but not in 1,800
### By side
| SIDE | FEATURES | IN_BASELINE | ABOVE_NOISE_IT1 | ABOVE_NOISE_IT5 | RANK_IT1_MIN | RANK_IT1_MEDIAN | RANK_IT1_MAX | RANK_IT5_MIN | RANK_IT5_MEDIAN | RANK_IT5_MAX | GAIN_SHARE_PCT_IN_2200 | ZERO_SPLIT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claims | 200 | 200 | 0 | 0 | 1,394 | 1,513.500 | 1,631 |  |  |  | 0.99% | 7 |
| non-claims | 200 | 18 | 0 | 0 | 569 | 6,497.500 | 11,260 | 567 | 678.500 | 789 | 0.33% | 58 |

### By category and sub-category
| SIDE | CATEGORY | SUB_CATEGORY | FEATURES | IN_BASELINE | ABOVE_NOISE_IT1 | ABOVE_NOISE_IT5 | RANK_IT1_MIN | RANK_IT1_MAX | RANK_IT5_MIN | RANK_IT5_MAX | GAIN_SHARE_PCT_IN_2200 | ZERO_SPLIT |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| claims | Claims | Rx claims | 71 | 71 | 0 | 0 | 1,400 | 1,629 |  |  | 0.254% | 0 |
| claims | Claims | Monthly claims | 50 | 50 | 0 | 0 | 1,397 | 1,627 |  |  | 0.125% | 0 |
| claims | Patient events | RX (first occurrence, frequency, recency) | 25 | 25 | 0 | 0 | 1,396 | 1,630 |  |  | 0.060% | 0 |
| claims | Rx market | NBRX | 12 | 12 | 0 | 0 | 1,398 | 1,617 |  |  | 0.384% | 2 |
| claims | Rx market | NRX | 9 | 9 | 0 | 0 | 1,432 | 1,626 |  |  | 0.026% | 3 |
| claims | Rx market | TRX | 9 | 9 | 0 | 0 | 1,436 | 1,605 |  |  | 0.033% | 1 |
| claims | Claims | Eligible patients | 7 | 7 | 0 | 0 | 1,395 | 1,631 |  |  | 0.036% | 1 |
| claims | Claims | Rx NPS claims | 7 | 7 | 0 | 0 | 1,394 | 1,618 |  |  | 0.018% | 0 |
| claims | Claims | Dx claims | 4 | 4 | 0 | 0 | 1,500 | 1,588 |  |  | 0.019% | 0 |
| claims | Rx market | Competitor share | 3 | 3 | 0 | 0 | 1,540 | 1,596 |  |  | 0.009% | 0 |
| claims | Patient events | Add-on | 1 | 1 | 0 | 0 | 1,503 | 1,503 |  |  | 0.003% | 0 |
| claims | Patient events | LAB (first occurrence, frequency, recency) | 1 | 1 | 0 | 0 | 1,425 | 1,425 |  |  | 0.009% | 0 |
| claims | Rx market | Adoption | 1 | 1 | 0 | 0 | 1,495 | 1,495 |  |  | 0.013% | 0 |
| non-claims | Market access | Rx claims | 91 | 8 | 0 | 0 | 641 | 11,128 | 567 | 781 | 0.083% | 19 |
| non-claims | Promotional - non-personal | OE | 33 | 1 | 0 | 0 | 1,785 | 6,653 | 569 | 789 | 0.017% | 20 |
| non-claims | Promotional - non-personal | Digital paid media | 27 | 4 | 0 | 0 | 605 | 3,689 | 589 | 776 | 0.040% | 8 |
| non-claims | Market access | MMIT plan / geo access | 8 | 0 | 0 | 0 | 2,757 | 6,695 | 572 | 732 | 0.026% | 0 |
| non-claims | Promotional - personal | Samples | 5 | 1 | 0 | 0 | 964 | 8,078 | 609 | 722 | 0.008% | 1 |
| non-claims | Market access | NBRX | 4 | 0 | 0 | 0 | 8,445 | 8,452 | 577 | 746 | 0.009% | 1 |
| non-claims | Promotional - non-personal | HQ email | 4 | 0 | 0 | 0 | 3,799 | 3,806 | 665 | 762 | 0.002% | 0 |
| non-claims | Promotional - personal | Speaker programs | 4 | 1 | 0 | 0 | 1,937 | 8,117 | 570 | 782 | 0.006% | 2 |
| non-claims | Veeva Link | Activity and profile (T1 / T2) | 4 | 1 | 0 | 0 | 1,021 | 11,260 | 603 | 752 | 0.002% | 3 |
| non-claims | Market access | NRX | 3 | 1 | 0 | 0 | 1,453 | 8,857 | 600 | 694 | 0.003% | 0 |
| non-claims | Promotional - non-personal | High intent signals | 3 | 0 | 0 | 0 | 3,567 | 7,355 | 656 | 784 | 0.002% | 2 |
| non-claims | Promotional - personal | F2F calls + account calls | 3 | 1 | 0 | 0 | 569 | 2,827 | 596 | 773 | 0.007% | 0 |
| non-claims | Veeva Link | Vendor scores (T3, asof) + IDN / practice expert peers (asof) | 3 | 0 | 0 | 0 | 11,198 | 11,251 | 604 | 786 | 0.103% | 2 |
| non-claims | Market access | Prior writing | 2 | 0 | 0 | 0 | 3,058 | 3,861 | 686 | 740 | 0.002% | 0 |
| non-claims | Market access | TRX | 2 | 0 | 0 | 0 | 9,221 | 9,223 | 597 | 787 | 0.003% | 0 |
| non-claims | Static HCP | Physician attributes | 2 | 0 | 0 | 0 | 3,503 | 3,786 | 575 | 713 | 0.009% | 0 |
| non-claims | Promotional - personal | MSL | 1 | 0 | 0 | 0 | 3,054 | 3,054 | 747 | 747 | 0.007% | 0 |
| non-claims | Static HCP | Colocation / IDN | 1 | 0 | 0 | 0 | 3,523 | 3,523 | 721 | 721 | 0.000% | 0 |

### Top 20 of the 400 by gain in the 2,200 model
| FEATURE | SIDE | CATEGORY | SUB_CATEGORY | RANK_IT1 | TIER_IT1 | RANK_IT5 | TIER_IT5 | IN_BASELINE | GAIN_SHARE_PCT_IN_2200 | GAIN_RANK_IN_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| TOTAL_HCP_NBRX_CLAIMS_KERENDIA_IN_LAST_6_MONTH | claims | Rx market | NBRX | 1,456 | Noise |  |  | True | 0.359% | 18 |
| veeva_score_age_months | non-claims | Veeva Link | Vendor scores (T3, asof) + IDN / practice expert peers (asof) | 11,251 | Noise | 640 | Noise | False | 0.103% | 50 |
| AVG_TREATMENT_PER_PATIENT_IN_LAST_3_MONTH | claims | Claims | Rx claims | 1,533 | Noise |  |  | True | 0.023% | 133 |
| TOTAL_HCP_NRX_CLAIMS_KERENDIA_IN_LAST_3_MONTH | claims | Rx market | NRX | 1,626 | Noise |  |  | True | 0.017% | 174 |
| PCT_TOTAL_RX_CLAIMS_PATIENT_WITH_GFR_STAGE_5_IN_LAST_6_MONTH | claims | Claims | Monthly claims | 1,478 | Noise |  |  | True | 0.016% | 184 |
| PCT_RX_PATIENTS_DM_TYPE_NONE_IN_LAST_12_MONTH | claims | Claims | Eligible patients | 1,404 | Noise |  |  | True | 0.016% | 186 |
| DIGITAL_CH_CUSTOM_EXPOSURE_3M | non-claims | Promotional - non-personal | Digital paid media | 605 | Noise | 607 | Noise | True | 0.014% | 208 |
| TOTAL_HCP_TRX_CLAIMS_KERENDIA_IN_LAST_12_MONTH | claims | Rx market | TRX | 1,520 | Noise |  |  | True | 0.014% | 209 |
| MIN_DAYS_TO_PRESCRIBE_FARXIGA_POST_FIRST_CKD_DIAGNOSIS_ANY_HCP | claims | Rx market | Adoption | 1,495 | Noise |  |  | True | 0.013% | 229 |
| PCT_TOTAL_RX_CLAIMS_GLP_1_AGE_GROUP_70_80_IN_LAST_12_MONTH | claims | Claims | Rx claims | 1,444 | Noise |  |  | True | 0.012% | 246 |
| PCT_TOTAL_RX_CLAIMS_DIURETIC_NON_MRA_90_DAYS_SUPPLY_IN_LAST_12_MONTH | claims | Claims | Rx claims | 1,505 | Noise |  |  | True | 0.010% | 301 |
| LOGRATIO_FREQ_EGFR_TEST_ALL_LOINC_VARIANTS_IN_LAST_3_MONTH | claims | Patient events | LAB (first occurrence, frequency, recency) | 1,425 | Noise |  |  | True | 0.009% | 345 |
| TOTAL_HCP_NBRX_CLAIMS_HYPERTENSION_FLAG_HTN_IN_LAST_3_MONTH | claims | Rx market | NBRX | 1,617 | Noise |  |  | True | 0.009% | 357 |
| RUNNING_TOTAL_DX_CLAIMS_STAGE_5 | claims | Claims | Dx claims | 1,549 | Noise |  |  | True | 0.009% | 363 |
| TOTAL_HCP_NBRX_CLAIMS_INDICATION_GROUP_T2D_AND_CKD_AND_HF_IN_LAST_12_MONTH | claims | Rx market | NBRX | 1,413 | Noise |  |  | True | 0.009% | 375 |
| PCT_TOTAL_RX_CLAIMS_GLP_1_M_IN_LAST_1_MONTH | claims | Claims | Rx claims | 1,415 | Noise |  |  | True | 0.008% | 402 |
| TOTAL_HCP_NBRX_CLAIMS_PAY_TYPE_MEDICAID_IN_LAST_1_MONTH | non-claims | Market access | NBRX | 8,452 | Noise | 746 | Noise | False | 0.008% | 409 |
| OE_BASIC_PRODUCT_INFO_COUNT_P12 | non-claims | Promotional - non-personal | OE | 1,785 | Noise | 619 | Noise | True | 0.008% | 429 |
| PCT_RX_PATIENTS_DM_TYPE_NONE_IN_LAST_1_MONTH | claims | Claims | Eligible patients | 1,395 | Noise |  |  | True | 0.007% | 432 |
| FLD_MSL_INTERACTION_12M | non-claims | Promotional - personal | MSL | 3,054 | Noise | 747 | Noise | False | 0.007% | 441 |

Full list: `analysis1_incremental_features_2200_vs_1800.csv`.

### Overlap of the three lists
| SEGMENT | claims | non-claims | TOTAL |
| --- | --- | --- | --- |
| in all three | 1,196 | 289 | 1,485 |
| baseline + 2,200 only | 200 | 18 | 218 |
| baseline only | 290 | 7 | 297 |
| both combos, not baseline | 4 | 311 | 315 |
| 2,200 only | 0 | 182 | 182 |

### Category mix per list
| SIDE | CATEGORY | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 2200_minus_1800 | 2200_minus_baseline | 1800_minus_baseline |
| --- | --- | --- | --- | --- | --- | --- | --- |
| claims | Claims | 1,024 | 700 | 839 | 139 | -185 | -324 |
| claims | Patient events | 341 | 259 | 286 | 27 | -55 | -82 |
| claims | Rx market | 321 | 241 | 275 | 34 | -46 | -80 |
| non-claims | Derived in combine | 1 | 1 | 1 | 0 | 0 | 0 |
| non-claims | Market access | 169 | 404 | 514 | 110 | 345 | 235 |
| non-claims | Promotional - non-personal | 45 | 63 | 130 | 67 | 85 | 18 |
| non-claims | Promotional - personal | 42 | 46 | 59 | 13 | 17 | 4 |
| non-claims | Static HCP | 47 | 63 | 66 | 3 | 19 | 16 |
| non-claims | Veeva Link | 10 | 23 | 30 | 7 | 20 | 13 |

### Baseline features dropped by both combos (by category)
| SIDE | CATEGORY | FEATURES | ABOVE_NOISE_IT1 | RANK_IT1_MIN | RANK_IT1_MEDIAN |
| --- | --- | --- | --- | --- | --- |
| claims | Claims | 185 | 0 | 1,633 | 1,815 |
| claims | Patient events | 59 | 0 | 1,634 | 1,811 |
| claims | Rx market | 46 | 0 | 1,644 | 1,817 |
| non-claims | Market access | 4 | 0 | 1,231 | 1,348.500 |
| non-claims | Promotional - non-personal | 3 | 0 | 595 | 700 |

### Conversion rate per sub-category (selected / inventory, %)
| CATEGORY | SUB_CATEGORY | INVENTORY | n Baseline 2,000 | conv % Baseline 2,000 | n Combo 1 (1,800) | conv % Combo 1 (1,800) | n Combo 2 (2,200) | conv % Combo 2 (2,200) | SEL_2200_minus_1800 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Claims | Dx claims | 113 | 20 | 17.7 | 9 | 8.0 | 13 | 11.5 | 4 |
| Claims | Eligible patients | 217 | 46 | 21.2 | 31 | 14.3 | 38 | 17.5 | 7 |
| Claims | Lab claims | 143 | 9 | 6.3 | 8 | 5.6 | 8 | 5.6 | 0 |
| Claims | Monthly claims | 3,155 | 308 | 9.8 | 195 | 6.2 | 245 | 7.8 | 50 |
| Claims | Rx NPS claims | 163 | 64 | 39.3 | 54 | 33.1 | 61 | 37.4 | 7 |
| Claims | Rx claims | 3,865 | 577 | 14.9 | 403 | 10.4 | 474 | 12.3 | 71 |
| Derived in combine | Calendar | 3 | 1 | 33.3 | 1 | 33.3 | 1 | 33.3 | 0 |
| Market access | Copay | 39 | 0 | 0.0 | 2 | 5.1 | 2 | 5.1 | 0 |
| Market access | FTP | 30 | 0 | 0.0 | 2 | 6.7 | 2 | 6.7 | 0 |
| Market access | MMIT plan / geo access | 103 | 61 | 59.2 | 90 | 87.4 | 98 | 95.1 | 8 |
| Market access | NBRX | 25 | 7 | 28.0 | 18 | 72.0 | 22 | 88.0 | 4 |
| Market access | NRX | 25 | 3 | 12.0 | 8 | 32.0 | 11 | 44.0 | 3 |
| Market access | Prior writing | 18 | 5 | 27.8 | 9 | 50.0 | 11 | 61.1 | 2 |
| Market access | Rx claims | 810 | 92 | 11.4 | 264 | 32.6 | 355 | 43.8 | 91 |
| Market access | TRX | 25 | 1 | 4.0 | 11 | 44.0 | 13 | 52.0 | 2 |
| Patient events | Add-on | 40 | 15 | 37.5 | 13 | 32.5 | 14 | 35.0 | 1 |
| Patient events | DX (first occurrence, frequency, recency, hospitalization) | 1,804 | 98 | 5.4 | 91 | 5.0 | 91 | 5.0 | 0 |
| Patient events | LAB (first occurrence, frequency, recency) | 52 | 5 | 9.6 | 4 | 7.7 | 5 | 9.6 | 1 |
| Patient events | PX (first occurrence, frequency, recency, hospitalization) | 825 | 38 | 4.6 | 42 | 5.1 | 42 | 5.1 | 0 |
| Patient events | RX (first occurrence, frequency, recency) | 1,967 | 185 | 9.4 | 109 | 5.5 | 134 | 6.8 | 25 |
| Promotional - non-personal | DTC | 9 | 6 | 66.7 | 6 | 66.7 | 6 | 66.7 | 0 |
| Promotional - non-personal | Digital paid media | 145 | 19 | 13.1 | 26 | 17.9 | 53 | 36.6 | 27 |
| Promotional - non-personal | HQ email | 16 | 0 | 0.0 | 1 | 6.2 | 5 | 31.2 | 4 |
| Promotional - non-personal | High intent signals | 32 | 2 | 6.2 | 3 | 9.4 | 6 | 18.8 | 3 |
| Promotional - non-personal | OE | 321 | 18 | 5.6 | 27 | 8.4 | 60 | 18.7 | 33 |
| Promotional - personal | F2F calls + account calls | 57 | 33 | 57.9 | 36 | 63.2 | 39 | 68.4 | 3 |
| Promotional - personal | MSL | 2 | 1 | 50.0 | 1 | 50.0 | 2 | 100.0 | 1 |
| Promotional - personal | Messages | 3 | 0 | 0.0 | 1 | 33.3 | 1 | 33.3 | 0 |
| Promotional - personal | Samples | 30 | 4 | 13.3 | 4 | 13.3 | 9 | 30.0 | 5 |
| Promotional - personal | Speaker programs | 30 | 4 | 13.3 | 3 | 10.0 | 7 | 23.3 | 4 |
| Promotional - personal | iRep emails | 20 | 0 | 0.0 | 1 | 5.0 | 1 | 5.0 | 0 |
| Rx market | Adoption | 18 | 11 | 61.1 | 10 | 55.6 | 11 | 61.1 | 1 |
| Rx market | Competitor share | 183 | 24 | 13.1 | 20 | 10.9 | 23 | 12.6 | 3 |
| Rx market | NBRX | 1,005 | 112 | 11.1 | 85 | 8.5 | 97 | 9.7 | 12 |
| Rx market | NRX | 1,002 | 83 | 8.3 | 62 | 6.2 | 71 | 7.1 | 9 |
| Rx market | Prior writing | 6 | 3 | 50.0 | 3 | 50.0 | 3 | 50.0 | 0 |
| Rx market | TRX | 1,002 | 88 | 8.8 | 61 | 6.1 | 70 | 7.0 | 9 |
| Static HCP | Census / SDoH | 24 | 23 | 95.8 | 23 | 95.8 | 23 | 95.8 | 0 |
| Static HCP | Colocation / IDN | 17 | 10 | 58.8 | 13 | 76.5 | 14 | 82.4 | 1 |
| Static HCP | Comorbidity | 14 | 8 | 57.1 | 14 | 100.0 | 14 | 100.0 | 0 |
| Static HCP | Market events | 3 | 0 | 0.0 | 2 | 66.7 | 2 | 66.7 | 0 |
| Static HCP | Physician attributes | 22 | 6 | 27.3 | 11 | 50.0 | 13 | 59.1 | 2 |
| Veeva Link | Activity and profile (T1 / T2) | 65 | 5 | 7.7 | 15 | 23.1 | 19 | 29.2 | 4 |
| Veeva Link | Vendor scores (T3, asof) + IDN / practice expert peers (asof) | 21 | 5 | 23.8 | 8 | 38.1 | 11 | 52.4 | 3 |

## Analysis 2: backtest, c27 and c28 separately
Each group (existing writers, non-writers) is ranked on its own by the model forecast; "NBRx found" = actual Kerendia NBRx of the top K doctors. For non-writers, "doctors with NBRx" = new writers found. % columns = change vs the named model.

### c27

**c27, existing writers** (29,471 doctors, 8,162 NBRx, 5,031 doctors with NBRx)

NBRx found in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 2,255 | 2,247 | 2,254 | -0.35% | -0.04% | +0.31% | baseline_2000 |
| 2,500 | 3,724 | 3,697 | 3,708 | -0.73% | -0.43% | +0.30% | baseline_2000 |
| 5,000 | 5,135 | 5,157 | 5,140 | +0.43% | +0.10% | -0.33% | combo_1800 |
| 10,000 | 6,732 | 6,759 | 6,758 | +0.40% | +0.39% | -0.01% | combo_1800 |
| 15,000 | 7,538 | 7,534 | 7,528 | -0.05% | -0.13% | -0.08% | baseline_2000 |
| 20,000 | 7,946 | 7,935 | 7,939 | -0.14% | -0.09% | +0.05% | baseline_2000 |

Doctors with NBRx in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 806 | 805 | 812 | -0.12% | +0.74% | +0.87% | combo_2200 |
| 2,500 | 1,641 | 1,637 | 1,637 | -0.24% | -0.24% | +0.00% | baseline_2000 |
| 5,000 | 2,593 | 2,604 | 2,597 | +0.42% | +0.15% | -0.27% | combo_1800 |
| 10,000 | 3,792 | 3,819 | 3,815 | +0.71% | +0.61% | -0.10% | combo_1800 |
| 15,000 | 4,466 | 4,460 | 4,450 | -0.13% | -0.36% | -0.22% | baseline_2000 |
| 20,000 | 4,828 | 4,816 | 4,821 | -0.25% | -0.14% | +0.10% | baseline_2000 |

**c27, non-writers** (265,255 doctors, 2,333 NBRx, 2,058 doctors with NBRx)

NBRx found in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 202 | 194 | 197 | -3.96% | -2.48% | +1.55% | baseline_2000 |
| 2,500 | 373 | 403 | 377 | +8.04% | +1.07% | -6.45% | combo_1800 |
| 5,000 | 608 | 583 | 602 | -4.11% | -0.99% | +3.26% | baseline_2000 |
| 10,000 | 867 | 870 | 873 | +0.35% | +0.69% | +0.34% | combo_2200 |
| 15,000 | 1,047 | 1,051 | 1,042 | +0.38% | -0.48% | -0.86% | combo_1800 |
| 20,000 | 1,186 | 1,186 | 1,199 | +0.00% | +1.10% | +1.10% | combo_2200 |

Doctors with NBRx in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 161 | 156 | 159 | -3.11% | -1.24% | +1.92% | baseline_2000 |
| 2,500 | 298 | 321 | 301 | +7.72% | +1.01% | -6.23% | combo_1800 |
| 5,000 | 489 | 472 | 485 | -3.48% | -0.82% | +2.75% | baseline_2000 |
| 10,000 | 709 | 712 | 712 | +0.42% | +0.42% | +0.00% | tie |
| 15,000 | 863 | 867 | 862 | +0.46% | -0.12% | -0.58% | combo_1800 |
| 20,000 | 987 | 986 | 993 | -0.10% | +0.61% | +0.71% | combo_2200 |

Calibration and deviance, c27

| LIST | COHORT | GROUP | HCPS | ACTUAL_NBRX | FORECAST_NBRX | FORECAST_TO_ACTUAL | POISSON_DEV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline 2,000 | c27 | all doctors | 294,726 | 10,495 | 10,732.777 | 1.023 | 0.12646 |
| Combo 1 (1,800) | c27 | all doctors | 294,726 | 10,495 | 9,915.915 | 0.945 | 0.12625 |
| Combo 2 (2,200) | c27 | all doctors | 294,726 | 10,495 | 10,123.778 | 0.965 | 0.12598 |
| Baseline 2,000 | c27 | existing writers | 29,471 | 8,162 | 8,841.947 | 1.083 | 0.64258 |
| Combo 1 (1,800) | c27 | existing writers | 29,471 | 8,162 | 8,100.903 | 0.993 | 0.64088 |
| Combo 2 (2,200) | c27 | existing writers | 29,471 | 8,162 | 8,271.860 | 1.013 | 0.63873 |
| Baseline 2,000 | c27 | non-writers | 265,255 | 2,333 | 1,890.830 | 0.810 | 0.06912 |
| Combo 1 (1,800) | c27 | non-writers | 265,255 | 2,333 | 1,815.012 | 0.778 | 0.06908 |
| Combo 2 (2,200) | c27 | non-writers | 265,255 | 2,333 | 1,851.918 | 0.794 | 0.06901 |

### c28

**c28, existing writers** (30,354 doctors, 9,069 NBRx, 5,463 doctors with NBRx)

NBRx found in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 2,503 | 2,533 | 2,528 | +1.20% | +1.00% | -0.20% | combo_1800 |
| 2,500 | 4,115 | 4,129 | 4,148 | +0.34% | +0.80% | +0.46% | combo_2200 |
| 5,000 | 5,764 | 5,773 | 5,773 | +0.16% | +0.16% | +0.00% | tie |
| 10,000 | 7,434 | 7,439 | 7,440 | +0.07% | +0.08% | +0.01% | combo_2200 |
| 15,000 | 8,289 | 8,299 | 8,288 | +0.12% | -0.01% | -0.13% | combo_1800 |
| 20,000 | 8,763 | 8,769 | 8,747 | +0.07% | -0.18% | -0.25% | combo_1800 |

Doctors with NBRx in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 813 | 814 | 822 | +0.12% | +1.11% | +0.98% | combo_2200 |
| 2,500 | 1,692 | 1,712 | 1,718 | +1.18% | +1.54% | +0.35% | combo_2200 |
| 5,000 | 2,770 | 2,755 | 2,758 | -0.54% | -0.43% | +0.11% | baseline_2000 |
| 10,000 | 4,050 | 4,053 | 4,053 | +0.07% | +0.07% | +0.00% | tie |
| 15,000 | 4,764 | 4,776 | 4,761 | +0.25% | -0.06% | -0.31% | combo_1800 |
| 20,000 | 5,186 | 5,191 | 5,172 | +0.10% | -0.27% | -0.37% | combo_1800 |

**c28, non-writers** (264,372 doctors, 2,189 NBRx, 1,892 doctors with NBRx)

NBRx found in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 209 | 205 | 209 | -1.91% | +0.00% | +1.95% | tie |
| 2,500 | 392 | 397 | 374 | +1.28% | -4.59% | -5.79% | combo_1800 |
| 5,000 | 574 | 566 | 582 | -1.39% | +1.39% | +2.83% | combo_2200 |
| 10,000 | 852 | 872 | 855 | +2.35% | +0.35% | -1.95% | combo_1800 |
| 15,000 | 1,065 | 1,041 | 1,060 | -2.25% | -0.47% | +1.83% | baseline_2000 |
| 20,000 | 1,194 | 1,185 | 1,193 | -0.75% | -0.08% | +0.68% | baseline_2000 |

Doctors with NBRx in the top K

| K | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | 1,800 vs base | 2,200 vs base | 2,200 vs 1,800 | BEST |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1,000 | 150 | 146 | 149 | -2.67% | -0.67% | +2.05% | baseline_2000 |
| 2,500 | 297 | 295 | 291 | -0.67% | -2.02% | -1.36% | baseline_2000 |
| 5,000 | 457 | 449 | 458 | -1.75% | +0.22% | +2.00% | combo_2200 |
| 10,000 | 690 | 698 | 688 | +1.16% | -0.29% | -1.43% | combo_1800 |
| 15,000 | 863 | 846 | 862 | -1.97% | -0.12% | +1.89% | baseline_2000 |
| 20,000 | 976 | 969 | 979 | -0.72% | +0.31% | +1.03% | combo_2200 |

Calibration and deviance, c28

| LIST | COHORT | GROUP | HCPS | ACTUAL_NBRX | FORECAST_NBRX | FORECAST_TO_ACTUAL | POISSON_DEV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Baseline 2,000 | c28 | all doctors | 294,726 | 11,258 | 11,038.882 | 0.981 | 0.12629 |
| Combo 1 (1,800) | c28 | all doctors | 294,726 | 11,258 | 10,022.339 | 0.890 | 0.12660 |
| Combo 2 (2,200) | c28 | all doctors | 294,726 | 11,258 | 10,417.615 | 0.925 | 0.12631 |
| Baseline 2,000 | c28 | existing writers | 30,354 | 9,069 | 9,147.458 | 1.009 | 0.65923 |
| Combo 1 (1,800) | c28 | existing writers | 30,354 | 9,069 | 8,233.285 | 0.908 | 0.66060 |
| Combo 2 (2,200) | c28 | existing writers | 30,354 | 9,069 | 8,571.463 | 0.945 | 0.65911 |
| Baseline 2,000 | c28 | non-writers | 264,372 | 2,189 | 1,891.423 | 0.864 | 0.06510 |
| Combo 1 (1,800) | c28 | non-writers | 264,372 | 2,189 | 1,789.053 | 0.817 | 0.06529 |
| Combo 2 (2,200) | c28 | non-writers | 264,372 | 2,189 | 1,846.152 | 0.843 | 0.06514 |

### Best model per K (count of the 6 K values)
| METRIC | COHORT | GROUP | Baseline 2,000 | Combo 1 (1,800) | Combo 2 (2,200) | tie |
| --- | --- | --- | --- | --- | --- | --- |
| TOPK_HCPS_WITH_NBRX | c27 | existing writers | 3 | 2 | 1 | 0 |
| TOPK_HCPS_WITH_NBRX | c27 | non-writers | 2 | 2 | 1 | 1 |
| TOPK_HCPS_WITH_NBRX | c28 | existing writers | 1 | 2 | 2 | 1 |
| TOPK_HCPS_WITH_NBRX | c28 | non-writers | 3 | 1 | 2 | 0 |
| TOPK_NBRX | c27 | existing writers | 4 | 2 | 0 | 0 |
| TOPK_NBRX | c27 | non-writers | 2 | 2 | 2 | 0 |
| TOPK_NBRX | c28 | existing writers | 0 | 3 | 2 | 1 |
| TOPK_NBRX | c28 | non-writers | 2 | 2 | 1 | 1 |

### Differences beyond count noise (|difference| > 2 x sqrt(baseline count))
| METRIC | 1800_vs_base_BEYOND_NOISE | 2200_vs_base_BEYOND_NOISE | 2200_vs_1800_BEYOND_NOISE | CELLS |
| --- | --- | --- | --- | --- |
| TOPK_HCPS_WITH_NBRX | 0 | 0 | 0 | 24 |
| TOPK_NBRX | 0 | 0 | 0 | 24 |

## Checks done
* Top-K NBRx and doctors recomputed from `predictions_c25_c28.parquet` with a rank method: 72 of 72 cells match `top_k_c25_c28.csv`.
* Top-K NBRx equals the existing `comparison_nbrx_top_k_c27_c28.csv`; pooled c27+c28 Poisson deviance equals `run_summary.csv`.
* 1,800 is a subset of 2,200 and the difference is exactly 200 claims + 200 non-claims.

## Files
In `.../modelling/feature_combinations/baseline_2000/` and in the workspace folder `11_HCP_Level_Model/Iteration_4_feature_combinations/`:
* `analysis1_incremental_features_2200_vs_1800.csv`
* `analysis1_incremental_summary_by_subcategory.csv`
* `analysis1_incremental_summary_by_side.csv`
* `analysis1_list_overlap.csv`
* `analysis1_list_membership_all_features.csv`
* `analysis1_category_mix.csv`
* `analysis1_conversion_by_subcategory.csv`
* `analysis1_baseline_features_dropped_by_both_combos.csv`
* `analysis2_backtest_c27_c28_long.csv`
* `analysis2_backtest_c27_c28_comparison.csv`
* `analysis2_backtest_c27_c28_wins.csv`
* `analysis2_backtest_c27_c28_calibration_deviance.csv`

## Analysis 3: promotional feature gaps and top 10 proposals per sub-category

_Added 11 Dec 2026 by notebook `Iteration_4_feature_combinations/03_promotional_feature_gap_analysis`. Source: feature dictionary `combined_2026_12_10_step2_full/hcp_combined/kerendia_nba_3_1_hcp_feature_dictionary` (17,481 features, the one used in feature selection), the source notebooks of each sub-category and the promotional data guide. Ranking is a business judgement only (no SHAP, no model run, no raw-data query)._

### TLDR
* **665 promotional features in 11 sub-categories** (142 personal, 523 non-personal), grouped into 272 windowed feature families.
* **The last-1-month window is the main gap.** 254 of 272 windowed families have no 1M (OE: no P1) window. Sub-categories with no short window at all: High intent signals, OE, MSL, Messages, Samples, Speaker programs, iRep emails. Only F2F (5 families), Digital (10), DTC (2) and HQ email (1) have any.
* **Many families exist at a single window** (e.g. Digital publisher engagement at 6M only, iRep content types at 6M only, speaker topics at 12M only), so recent changes in these channels are invisible to the model.
* **110 proposals (10 per sub-category)** from 119 candidates. Types: lag window 55, engagement quality 13, recency 10, trend 6, cross-channel 6, mix 4, history 3, consistency 3, intensity 3, flag 2, new signal 2, content 2, peer 1. None exists in the dictionary today.
* **Feasibility:** 89 need only a new window or ratio in the notebook that already builds the family, 18 need new logic or a cross-channel join, 3 need a source check (MSL topic, Messages materials).
* **Watch-outs:** Messages proposals depend on the key-message gate (V4 not passed; indication codes only from Jul 2025); DTC social data is missing from c26; iRep opens are affected by the open-tracking change; High intent proposals must stay promotional (that group already holds Rx-history flags).

### Method
1. Each feature name is split into a family (name without its window token) and a window (1M/3M/6M/12M, OE P3/P6/P9/P12). 37 features have no window (flags, days-since, history months).
2. Gaps: no short window (1M / P1), no 12M (P12), or a single window only.
3. Candidates: missing windows plus business additions (recency, engagement rate, trend, consistency, mix, cross-channel, history).
4. Score 1-3 on each of: actionable for field / brand, freshness (1M first), new information (not a near-copy of an existing window), feasibility. Top 10 by score per sub-category (ties: freshness, then actionability).
5. Checks: 110 rows, 10 per sub-category, no name already in the dictionary, no duplicates, all 161 referenced existing features exist.

### Window coverage per sub-category
| CATEGORY | SUB_CATEGORY | FEATURES | windowed families | with 1M/P1 | no 1M/P1 | no 12M/P12 | single window | no window |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Promotional - non-personal | DTC | 9 | 4 | 2 | 2 | 4 | 2 | 3 |
| Promotional - non-personal | Digital paid media | 145 | 103 | 10 | 93 | 90 | 87 | 5 |
| Promotional - non-personal | HQ email | 16 | 7 | 1 | 6 | 3 | 5 | 6 |
| Promotional - non-personal | High intent signals | 32 | 14 | 0 | 14 | 1 | 9 | 11 |
| Promotional - non-personal | OE | 321 | 81 | 0 | 81 | 1 | 1 | 0 |
| Promotional - personal | F2F calls + account calls | 57 | 22 | 5 | 17 | 5 | 7 | 5 |
| Promotional - personal | MSL | 2 | 1 | 0 | 1 | 0 | 0 | 0 |
| Promotional - personal | Messages | 3 | 2 | 0 | 2 | 2 | 2 | 1 |
| Promotional - personal | Samples | 30 | 10 | 0 | 10 | 0 | 1 | 3 |
| Promotional - personal | Speaker programs | 30 | 15 | 0 | 15 | 0 | 8 | 1 |
| Promotional - personal | iRep emails | 20 | 13 | 0 | 13 | 11 | 10 | 2 |

Family-level detail: `analysis3_promotional_window_coverage.csv`.

### Top 10 proposed features per sub-category
Score = actionable + fresh + new information + feasible (each 1-3, max 12).
List flags: every proposal is new, so it is in none of baseline_2000 / combo_1800 / combo_2200. The last three columns show k/n = k of the n existing features the proposal builds on are in that list.

#### Promotional - non-personal | DTC (9 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DTC_SEARCH_CTR_3M | engagement quality | Search clicks / search impressions in the doctor's area, 3 months | Patient-side search interest relative to spend | 11 | same source, new window | 2/2 | 2/2 | 2/2 |
| 2 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_1M | lag window | Search impressions per 1k adults, last month | Search clicks have 1M, impressions do not | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 3 | DTC_SOCIAL_CLICKS_PER_1K_ADULTS_1M | lag window | Social clicks per 1k adults, last month | Social impressions have 1M, clicks do not | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 4 | DTC_SEARCH_CLICKS_3M_VS_PRIOR_3M | trend | Search clicks per 1k adults, last 3 months minus the prior 3 | Rising local patient interest | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 5 | DTC_SOCIAL_CTR_3M | engagement quality | Social clicks / social impressions, 3 months | Patient-side social response relative to spend | 10 | same source, new window | 2/2 | 2/2 | 2/2 |
| 6 | DTC_ANY_CAMPAIGN_3M_FLAG | flag | Any DTC search or social campaign in the area, 3 months | Simple in-market flag for planning | 9 | same source, new window | 0/0 | 0/0 | 0/0 |
| 7 | DTC_SEARCH_CLICKS_PER_1K_ADULTS_6M | lag window | Search clicks per 1k adults, 6 months | No 6M / 12M windows exist in DTC | 9 | same source, new window | 1/1 | 1/1 | 1/1 |
| 8 | DTC_SEARCH_IMPRESSIONS_PER_1K_ADULTS_6M | lag window | Search impressions per 1k adults, 6 months | No 6M / 12M windows exist in DTC | 9 | same source, new window | 1/1 | 1/1 | 1/1 |
| 9 | DTC_SOCIAL_IMPRESSIONS_PER_1K_ADULTS_6M | lag window | Social impressions per 1k adults, 6 months | No 6M window | 8 | same source, new window | 1/1 | 1/1 | 1/1 |
| 10 | DTC_SEARCH_CLICKS_PER_1K_ADULTS_12M | lag window | Search clicks per 1k adults, 12 months | Longer-term local exposure | 8 | same source, new window | 1/1 | 1/1 | 1/1 |

Watch-outs: DTC social data missing for every doctor from c26 (source refresh needed)

#### Promotional - non-personal | Digital paid media (145 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | DIGITAL_ENGAGEMENT_1M_VS_PRIOR_3M_AVG | trend | Digital engagement last month / average monthly engagement in months 2-4 | Fresh change in digital interest; only 3M-vs-prior-3M exists | 12 | same source, new window | 0/2 | 1/2 | 1/2 |
| 2 | DIGITAL_ENGAGEMENT_RATE_1M | engagement quality | Digital engagement / exposure, last month | Rate exists for 3/6/12M only | 10 | same source, new window | 1/3 | 0/3 | 3/3 |
| 3 | DIGITAL_CH_BANNER_DAYS_SINCE_LAST_ENGAGEMENT | recency | Days since the last banner engagement | 3P email and custom have channel recency, banner does not | 10 | same source, new window | 0/0 | 0/0 | 0/0 |
| 4 | DIGITAL_IND_CKD_EXPOSURE_1M | lag window | CKD-indication digital exposure, last month | Indication exposure exists at 3M/6M only | 10 | same source, new window | 0/1 | 0/1 | 1/1 |
| 5 | DIGITAL_IND_CKD_ENGAGEMENT_3M | lag window | CKD-indication digital engagement, 3 months | Indication engagement exists at 6M only | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 6 | DIGITAL_IND_HF_ENGAGEMENT_3M | lag window | HF-indication digital engagement, 3 months | Indication engagement exists at 6M only | 10 | same source, new window | 0/1 | 1/1 | 1/1 |
| 7 | DIGITAL_ENGAGEMENT_AFTER_F2F_30D | cross-channel | Digital engagement within 30 days after an F2F call (flag, 6 months) | Digital reinforcing the field visit | 10 | new logic / join | 1/2 | 1/2 | 2/2 |
| 8 | DIGITAL_N_ACTIVE_MONTHS_3M | consistency | Months with digital exposure among the last 3 | Only 6M/12M exist | 9 | same source, new window | 1/2 | 1/2 | 1/2 |
| 9 | DIGITAL_PLC_DOXIMITY_DOCNEWS_ENGAGEMENT_3M | lag window | Doximity DocNews engagement, 3 months | Publisher engagement exists at 6M only | 9 | same source, new window | 0/1 | 0/1 | 1/1 |
| 10 | DIGITAL_PLC_MEDSCAPE_BANNER_ENGAGEMENT_3M | lag window | Medscape banner engagement, 3 months | Publisher engagement exists at 6M only | 9 | same source, new window | 0/1 | 0/1 | 0/1 |

#### Promotional - non-personal | HQ email (16 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | HQ_EMAIL_UNIQUE_OPENS_1M | lag window | Unique HQ email opens, last month | Only 'sent' has a 1M window | 11 | same source, new window | 0/2 | 0/2 | 0/2 |
| 2 | HQ_EMAIL_UNIQUE_CLICKS_1M | lag window | Unique HQ email clicks, last month | Freshest HQ email intent | 11 | same source, new window | 0/1 | 0/1 | 1/1 |
| 3 | HQ_EMAIL_UNIQUE_CLICKS_3M | lag window | Unique HQ email clicks, 3 months | Clicks exist at 12M only | 10 | same source, new window | 0/1 | 0/1 | 1/1 |
| 4 | HQ_EMAIL_OPEN_RATE_3M | engagement quality | Unique opens / sent, 3 months | Rates exist at 6M only | 10 | same source, new window | 0/1 | 0/1 | 1/1 |
| 5 | HQ_EMAIL_CLICK_RATE_3M | engagement quality | Unique clicks / sent, 3 months | Rates exist at 6M only | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 6 | HQ_EMAIL_OPENED_AFTER_CALL_7D | cross-channel | HQ email opened within 7 days after a rep call (flag, 6 months) | Non-personal reinforcing personal promotion | 10 | new logic / join | 1/2 | 1/2 | 1/2 |
| 7 | HQ_EMAIL_CLICKS_3M_VS_PRIOR_3M | trend | Unique clicks last 3 months minus the prior 3 | Only an opens trend exists | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 8 | HQ_EMAIL_N_ACTIVE_OPEN_MONTHS_12M | consistency | Months with at least one open among the last 12 | Habitual readers vs one-off opens | 9 | same source, new window | 0/1 | 0/1 | 0/1 |
| 9 | HQ_EMAIL_UNIQUE_OPENS_6M | lag window | Unique HQ email opens, 6 months | Fills the 3M-12M gap | 8 | same source, new window | 0/2 | 0/2 | 0/2 |
| 10 | HQ_EMAIL_OPEN_RATE_12M | engagement quality | Unique opens / sent, 12 months | Long-term responsiveness | 8 | same source, new window | 0/1 | 0/1 | 1/1 |

Watch-outs: Emailable flag counts doctors with no HQ event as emailable (decision D7)

#### Promotional - non-personal | High intent signals (32 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | RAR_COUNT_1M | lag window | Request-a-Rep requests in the last month | A fresh request is the strongest hand-raise; no 1M today | 11 | same source, new window | 0/3 | 0/3 | 0/3 |
| 2 | HIS_RAR_OR_SMS_1M | lag window | Any RAR or SMS engagement in the last month (flag) | Combined fresh hand-raise; only 3M/12M exist | 11 | same source, new window | 0/2 | 0/2 | 0/2 |
| 3 | SMS_ENGAGED_1M_FLAG | lag window | SMS engagement in the last month (flag) | Fresh SMS response; only 3M/12M exist | 11 | same source, new window | 0/1 | 0/1 | 0/1 |
| 4 | RAR_OPEN_DAYS | recency | Days an open request has gone without follow-up | Directly actionable: unanswered hand-raise | 11 | new logic / join | 0/2 | 0/2 | 1/2 |
| 5 | SMS_SENT_1M | lag window | SMS sent in the last month | Recent SMS effort | 10 | same source, new window | 0/2 | 0/2 | 0/2 |
| 6 | RAR_CALL_COUNT_3M | lag window | RAR requests for a rep call, 3 months | RAR by channel exists at 12M only | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 7 | RAR_SAMPLE_COUNT_3M | lag window | RAR requests for samples, 3 months | RAR by channel exists at 12M only | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 8 | RAR_IREP_COUNT_3M | lag window | RAR requests for iRep email, 3 months | RAR by channel exists at 12M only | 9 | same source, new window | 0/1 | 0/1 | 0/1 |
| 9 | RAR_FOLLOWED_BY_CALL_14D_RATE_12M | engagement quality | Share of RAR requests followed by a rep call within 14 days, 12 months | Service level on hand-raises | 9 | new logic / join | 1/2 | 1/2 | 1/2 |
| 10 | SMS_ENGAGEMENT_RATE_12M | engagement quality | SMS engaged / SMS sent, 12 months | Responsiveness independent of send volume | 9 | same source, new window | 0/2 | 0/2 | 0/2 |

Watch-outs: Keep promotional: High intent already holds Rx-history flags (NEW_WRITER_*, KERENDIA_WRITER_EVER_FLAG)

#### Promotional - non-personal | OE (321 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | OE_ENGAGEMENT_TOUCHPOINT_P1 | lag window | OE engagement touchpoints, last month | OE has no 1-month window at all (P3 is the shortest) | 11 | same source, new window | 0/1 | 0/1 | 0/1 |
| 2 | OE_ACTION_TOUCHPOINT_P1 | lag window | OE action touchpoints, last month | Strongest OE intent, freshest window | 11 | same source, new window | 0/1 | 0/1 | 0/1 |
| 3 | OE_ACCESS_COVERAGE_COUNT_P1 | lag window | Access / coverage content touches, last month | Access is a key lever; P3 shortest today | 11 | same source, new window | 0/1 | 0/1 | 0/1 |
| 4 | OE_DAYS_SINCE_LAST_ENGAGEMENT | recency | Days since the last OE engagement | No OE recency feature exists | 11 | new logic / join | 0/0 | 0/0 | 0/0 |
| 5 | OE_ENGAGEMENT_RATE_P3 | engagement quality | OE engagement touchpoints / exposure touchpoints, 3 months | Responsiveness independent of exposure volume | 11 | same source, new window | 1/2 | 1/2 | 1/2 |
| 6 | OE_ACTION_RATE_P6 | engagement quality | OE action touchpoints / exposure touchpoints, 6 months | Depth of OE response | 11 | same source, new window | 0/2 | 1/2 | 1/2 |
| 7 | OE_EXPOSURE_TOUCHPOINT_P1 | lag window | OE exposure touchpoints, last month | No 1-month OE window | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 8 | OE_IND_CKD_I_P1 | lag window | CKD-indication OE '_I' touches, last month | Fresh CKD content interest | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 9 | OE_IND_HF_I_P1 | lag window | HF-indication OE '_I' touches, last month | Fresh HF content interest | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 10 | OE_ENGAGEMENT_P3_VS_PRIOR_P3 | trend | OE engagement touchpoints last 3 months minus the prior 3 | No OE trend feature exists | 10 | same source, new window | 0/2 | 0/2 | 1/2 |

Watch-outs: Check that event dates (not only period counts) are kept in the OE pull

#### Promotional - personal | F2F calls + account calls (57 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FLD_INT_1M_VS_PRIOR_3M_AVG | trend | Interactions last month / average monthly interactions in months 2-4 | Detects a rep ramp-up or drop-off right before the prediction month | 12 | same source, new window | 1/2 | 1/2 | 1/2 |
| 2 | FLD_DAYS_SINCE_LAST_F2F | recency | Days since the last face-to-face interaction | F2F is the strongest field lever; only all-channel recency exists today | 12 | same source, new window | 1/1 | 1/1 | 1/1 |
| 3 | FLD_DAYS_SINCE_LAST_KER_PRIMARY | recency | Days since the last Kerendia-primary interaction | How long since Kerendia was the main message; actionable for call planning | 12 | same source, new window | 0/0 | 0/0 | 0/0 |
| 4 | FLD_INT_KER_PRIMARY_1M | lag window | Kerendia-primary interactions in the last month | Most recent detail where Kerendia led; 1M exists for total/F2F but not for Kerendia-primary | 11 | same source, new window | 3/3 | 3/3 | 3/3 |
| 5 | FLD_F2F_SHARE_6M | mix | F2F interactions / all interactions, 6 months | Channel mix (in person vs remote) independent of volume | 11 | same source, new window | 2/2 | 2/2 | 2/2 |
| 6 | FLD_INT_KER_CODETAIL_1M | lag window | Kerendia co-detail interactions in the last month | Recent co-detail vs solo detail; 1M missing | 10 | same source, new window | 0/3 | 0/3 | 1/3 |
| 7 | FLD_ACCT_OFFICE_1M | lag window | Account / office calls in the last month | Recent office-level access work; 1M missing | 10 | same source, new window | 1/3 | 3/3 | 3/3 |
| 8 | FLD_ORG_COLLEAGUE_INT_1M | lag window | Interactions with colleagues at the same organisation, last month | Recent practice-level coverage; only 3M/6M exist | 10 | same source, new window | 0/2 | 1/2 | 2/2 |
| 9 | FLD_ACCT_DIRECT_CALL_1M | lag window | Account direct calls in the last month | Recent account-direct activity; 1M missing | 10 | same source, new window | 0/3 | 0/3 | 0/3 |
| 10 | FLD_REMOTE_SHARE_6M | mix | Remote interactions / all interactions, 6 months | Remote-heavy coverage is a different engagement pattern | 10 | same source, new window | 1/2 | 1/2 | 1/2 |

#### Promotional - personal | MSL (2 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FLD_MSL_DAYS_SINCE_LAST | recency | Days since the last Finerenone MSL interaction | Recency of medical contact; daily CALL_DATE already pulled | 12 | same source, new window | 1/2 | 1/2 | 2/2 |
| 2 | FLD_MSL_FIRST_CONTACT_6M | new signal | First-ever MSL contact (since Jun 2023) falls in the last 6 months | A new medical relationship is a typical pre-adoption step | 11 | same source, new window | 1/1 | 1/1 | 1/1 |
| 3 | FLD_MSL_INTERACTION_1M | lag window | Any MSL interaction in the last month (flag) | Fresh medical contact before the prediction month; WINDOWS has only 6/12M | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 4 | FLD_MSL_INTERACTION_3M | lag window | Any MSL interaction in the last 3 months (flag) | Quarter-level medical contact; one line in WINDOWS | 10 | same source, new window | 1/1 | 1/1 | 1/1 |
| 5 | FLD_MSL_AND_REP_30D | cross-channel | MSL interaction within 30 days of a Kerendia rep interaction (flag, 6 months) | Coordinated medical + commercial contact | 10 | new logic / join | 2/2 | 2/2 | 2/2 |
| 6 | FLD_MSL_COUNT_6M | intensity | Number of MSL interactions, 6 months | Mid-term depth of medical contact | 9 | same source, new window | 1/1 | 1/1 | 1/1 |
| 7 | FLD_MSL_COUNT_12M | intensity | Number of MSL interactions, 12 months (count, not flag) | Depth of medical engagement; existing features are flags only | 9 | same source, new window | 0/1 | 0/1 | 1/1 |
| 8 | FLD_MSL_INTERACTION_EVER | history | Any MSL interaction since Jun 2023 (flag) | Long-term medical relationship | 9 | same source, new window | 0/1 | 0/1 | 1/1 |
| 9 | FLD_ORG_MSL_COLLEAGUE_12M | peer | A colleague at the same organisation had an MSL interaction, 12 months | Practice-level medical exposure | 8 | new logic / join | 0/1 | 0/1 | 0/1 |
| 10 | FLD_MSL_TOPIC_HF_12M | mix | MSL interactions with an HF topic, 12 months | HF vs CKD medical interest; topic not in the current pull | 7 | needs source check | 0/1 | 0/1 | 1/1 |

Watch-outs: Thin source: MSL is Finerenone-only, about 7k doctors a year; Thin source: MSL is Finerenone-only, about 7k doctors a year; topic column needs a source check

#### Promotional - personal | Messages (3 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | FLD_DAYS_SINCE_LAST_HF_FIRST | recency | Days since the last HF-first interaction | Recency of the HF indication message (newer indication) | 11 | new logic / join | 0/1 | 0/1 | 0/1 |
| 2 | FLD_INT_CKD_FIRST_3M | lag window | Interactions with CKD in message position 1, last 3 months (count) | Planned M1 feature, not built; recent CKD messaging volume | 10 | new logic / join | 0/1 | 1/1 | 1/1 |
| 3 | FLD_INT_HF_FIRST_3M | lag window | Interactions with HF in message position 1, last 3 months (count) | Planned M1 feature, not built; recent HF messaging volume | 10 | new logic / join | 0/1 | 0/1 | 0/1 |
| 4 | FLD_CKD_FIRST_SHARE_1M | lag window | Share of Kerendia interactions with CKD first, last month | Latest message focus; sparse because of low monthly call counts | 8 | new logic / join | 0/1 | 1/1 | 1/1 |
| 5 | FLD_CKD_FIRST_SHARE_3M | lag window | Share of Kerendia interactions with CKD first, 3 months | Shorter window of the existing share | 8 | new logic / join | 0/1 | 1/1 | 1/1 |
| 6 | FLD_HF_FIRST_SHARE_3M | lag window | Share of Kerendia interactions with HF first, 3 months | Shorter window of the existing share | 8 | new logic / join | 0/1 | 0/1 | 0/1 |
| 7 | FLD_MAT_ACCESS_PA_6M | content | Interactions showing access / PA materials, 6 months | Planned M2 feature: access message is a key lever | 8 | needs source check | 0/1 | 0/1 | 0/1 |
| 8 | FLD_HF_SHARE_6M | mix | Share of interactions with any HF code (any position), 6 months | Planned M1 feature, not built | 8 | new logic / join | 0/1 | 0/1 | 0/1 |
| 9 | FLD_ANY_HF_MSG_6M | flag | Any HF-coded interaction in 6 months | Coarse fallback named in the readiness plan | 7 | new logic / join | 0/1 | 0/1 | 0/1 |
| 10 | FLD_MAT_PATIENT_PROFILE_6M | content | Interactions showing patient-profile materials, 6 months | Planned M2 feature | 7 | needs source check | 0/1 | 0/1 | 0/1 |

Watch-outs: V4 key-message gate not passed; indication codes only from Jul 2025 (11 of 24 training cohorts); V4 key-message gate not passed; indication codes only from Jul 2025 (11 of 24 training cohorts); needs an agreed material grouping (PN-7)

#### Promotional - personal | Samples (30 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SMPL_FIRST_RCVD_3M_FLAG | new signal | First-ever sample received falls in the last 3 months | First sampling is a classic trial signal before a first NBRx | 12 | same source, new window | 1/1 | 1/1 | 1/1 |
| 2 | SMPL_RCVD_UNITS_1M | lag window | Sample units received in the last month | Most recent trial supply; no 1M today | 11 | same source, new window | 1/3 | 2/3 | 3/3 |
| 3 | SMPL_RCVD_CALLS_1M | lag window | Sample calls in the last month | Most recent sampling contact; no 1M today | 11 | same source, new window | 1/3 | 0/3 | 1/3 |
| 4 | SMPL_RCVD_UNITS_3M_VS_PRIOR_3M | trend | Sample units last 3 months minus the 3 months before | Rising sampling = growing trial interest | 11 | same source, new window | 1/2 | 1/2 | 2/2 |
| 5 | SMPL_RCVD_WITH_F2F_3M | cross-channel | Months in the last 3 with both a sample and an F2F call | Sample left during a real detail vs drop-off only | 10 | new logic / join | 1/2 | 1/2 | 1/2 |
| 6 | SMPL_UNITS_PER_CALL_6M | intensity | Sample units / sample calls, 6 months | Depth of sampling per visit | 10 | same source, new window | 1/2 | 1/2 | 1/2 |
| 7 | SMPL_PENDING_UNITS_1M | lag window | Pending sample units, last month | Recent unfulfilled request | 9 | same source, new window | 0/1 | 0/1 | 0/1 |
| 8 | SMPL_40MG_RCVD_3M | lag window | 40mg sample units, 3 months | Recent HF-dose sampling; only 6M/12M exist | 9 | same source, new window | 0/2 | 0/2 | 0/2 |
| 9 | SMPL_N_ACTIVE_MONTHS_12M | consistency | Months with samples received among the last 12 | Steady vs one-off sampling | 9 | same source, new window | 1/1 | 0/1 | 1/1 |
| 10 | SMPL_RCVD_EVER_FLAG | history | Any sample ever received | Never-sampled doctors are a distinct segment | 9 | same source, new window | 1/1 | 1/1 | 1/1 |

#### Promotional - personal | Speaker programs (30 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | SPKR_DAYS_SINCE_INVITED | recency | Days since the last invitation | Only attendance recency exists today | 12 | same source, new window | 0/1 | 0/1 | 1/1 |
| 2 | SPKR_ATTENDED_1M | lag window | Speaker programs attended in the last month | Fresh education event right before the prediction month | 11 | same source, new window | 0/3 | 0/3 | 1/3 |
| 3 | SPKR_INVITED_1M | lag window | Speaker program invitations in the last month | Recent targeting by the field | 11 | same source, new window | 0/3 | 0/3 | 1/3 |
| 4 | SPKR_ATTENDED_CKD_CV_6M | lag window | CKD / CV-topic programs attended, 6 months | Topic features exist at 12M only | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 5 | SPKR_ATTENDED_HF_6M | lag window | HF-topic programs attended, 6 months | Topic features exist at 12M only; HF is the newer indication | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 6 | SPKR_ATTENDED_AFTER_F2F_30D | cross-channel | Program attended within 30 days after an F2F call (flag, 6 months) | Call-to-event follow-through | 10 | new logic / join | 1/2 | 1/2 | 1/2 |
| 7 | SPKR_ATTENDANCE_RATE_12M | engagement quality | Programs attended / programs invited, 12 months | Responsiveness to invitations, independent of how often invited | 10 | same source, new window | 0/2 | 0/2 | 1/2 |
| 8 | SPKR_ATTENDED_REMOTE_6M | lag window | Remote programs attended, 6 months | Format preference over a shorter window; 12M only today | 9 | same source, new window | 0/1 | 0/1 | 0/1 |
| 9 | SPKR_N_TALKS_6M | lag window | Talks given as a Kerendia speaker, 6 months | Recent advocacy activity; 12M only today | 9 | same source, new window | 0/1 | 0/1 | 0/1 |
| 10 | SPKR_ATTENDED_EVER_FLAG | history | Any speaker program ever attended | Long-term education exposure | 9 | same source, new window | 0/1 | 0/1 | 1/1 |

#### Promotional - personal | iRep emails (20 features today)

| RANK | PROPOSED_FEATURE | TYPE | DEFINITION | BUSINESS_RATIONALE | SCORE | FEASIBILITY | base in baseline_2000 | base in combo_1800 | base in combo_2200 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | IREP_DAYS_SINCE_OPENED | recency | Days since the last opened iRep email | Only delivery recency exists today | 12 | same source, new window | 0/1 | 1/1 | 1/1 |
| 2 | IREP_DAYS_SINCE_CLICKED | recency | Days since the last clicked iRep email | Click is the strongest email intent signal | 12 | same source, new window | 0/0 | 0/0 | 0/0 |
| 3 | IREP_CLICKED_1M | lag window | iRep emails clicked in the last month | Freshest email intent; no 1M today | 11 | same source, new window | 0/3 | 0/3 | 0/3 |
| 4 | IREP_OPENED_1M | lag window | iRep emails opened in the last month | No 1M today | 11 | same source, new window | 0/2 | 0/2 | 0/2 |
| 5 | IREP_DELIVERED_1M | lag window | iRep emails delivered in the last month | Recent rep email effort; no 1M today | 11 | same source, new window | 0/3 | 0/3 | 0/3 |
| 6 | IREP_OPEN_RATE_6M | engagement quality | Opened / delivered, 6 months | Responsiveness independent of send volume | 11 | same source, new window | 0/2 | 0/2 | 0/2 |
| 7 | IREP_CLICK_RATE_6M | engagement quality | Clicked / delivered, 6 months | Responsiveness independent of send volume | 11 | same source, new window | 0/2 | 0/2 | 0/2 |
| 8 | IREP_ACCESS_PA_3M | lag window | Access / PA-content iRep emails, 3 months | Content types exist at 6M only; access is a key lever | 10 | same source, new window | 0/1 | 0/1 | 0/1 |
| 9 | IREP_OPENED_AFTER_CALL_7D | cross-channel | iRep email opened within 7 days after a call (flag, 6 months) | Follow-up email working with the visit | 10 | new logic / join | 1/2 | 1/2 | 1/2 |
| 10 | IREP_CKD_CONTENT_3M | lag window | CKD-content iRep emails, 3 months | Content types exist at 6M only | 9 | same source, new window | 0/1 | 0/1 | 0/1 |

Watch-outs: Open metrics affected by the open-tracking change (IREP_OPEN_TRACKING_CHANGE_FLAG)

Full list with all score parts and the existing features each proposal builds on: `analysis3_promotional_feature_candidates_top10.csv`.

### Inclusion flags: baseline_2000, combo_1800, combo_2200
Flag = 1 if the feature is in that model's feature list (`feature_combinations/<list>_features.csv`). The 110 proposed features are new, so none of them is in any list; for them the flags count how many of the existing features they build on (`BASED_ON_EXISTING`) are in each list.

**Existing promotional features per list**
| CATEGORY | SUB_CATEGORY | FEATURES | IN_BASELINE_2000 | IN_COMBO_1800 | IN_COMBO_2200 | IN_NONE | IN_ALL_3 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Promotional - non-personal | DTC | 9 | 6 | 6 | 6 | 3 | 6 |
| Promotional - non-personal | Digital paid media | 145 | 19 | 26 | 53 | 91 | 14 |
| Promotional - non-personal | HQ email | 16 | 0 | 1 | 5 | 11 | 0 |
| Promotional - non-personal | High intent signals | 32 | 2 | 3 | 6 | 26 | 2 |
| Promotional - non-personal | OE | 321 | 18 | 27 | 60 | 259 | 15 |
| Promotional - personal | F2F calls + account calls | 57 | 33 | 36 | 39 | 18 | 32 |
| Promotional - personal | MSL | 2 | 1 | 1 | 2 | 0 | 1 |
| Promotional - personal | Messages | 3 | 0 | 1 | 1 | 2 | 0 |
| Promotional - personal | Samples | 30 | 4 | 4 | 9 | 21 | 3 |
| Promotional - personal | Speaker programs | 30 | 4 | 3 | 7 | 23 | 3 |
| Promotional - personal | iRep emails | 20 | 0 | 1 | 1 | 19 | 0 |

**Proposals: existing features they build on that are in each list**
| SUB_CATEGORY | BASE_FEATURES_CHECKED | BASE_IN_BASELINE_2000 | BASE_IN_COMBO_1800 | BASE_IN_COMBO_2200 |
| --- | --- | --- | --- | --- |
| DTC | 11 | 11 | 11 | 11 |
| Digital paid media | 14 | 3 | 4 | 10 |
| F2F calls + account calls | 21 | 9 | 12 | 14 |
| HQ email | 13 | 1 | 1 | 5 |
| High intent signals | 17 | 1 | 1 | 2 |
| MSL | 12 | 7 | 7 | 11 |
| Messages | 10 | 0 | 3 | 3 |
| OE | 12 | 2 | 3 | 4 |
| Samples | 18 | 8 | 7 | 11 |
| Speaker programs | 16 | 1 | 1 | 6 |
| iRep emails | 17 | 1 | 2 | 2 |

Per-feature flags: `analysis3_promotional_features_list_flags.csv` (665 rows). Per-family windows in each list: columns `IN_*_WINDOWS` in `analysis3_promotional_window_coverage.csv`. Per-proposal counts: columns `BASE_IN_*` and `IN_*` in `analysis3_promotional_feature_candidates_top10.csv`.
