# Kerendia NBA 3.1: Feature Selection Methodology and Final Feature List

_11 Dec 2026. Part 1 of 3. Part 2: [Backtesting results](02_backtesting_results.md). Part 3: [Feature composition and incremental features](03_feature_composition_and_incremental_features.md)._

## TL;DR
* We ran five feature-selection models to find which of 11,264 candidate features carry real signal for predicting monthly Kerendia NBRx per HCP. Every feature had to beat a statistical noise bar.
* The core of the method is a **two-stage incremental model** (Iteration 5). It first predicts NBRx from claims, then measures what promotion, market access, HCP profile and Veeva engagement add **on top of** claims. This gives a fair, conservative read of the business levers.
* The levers add real information. Among HCPs who have not yet prescribed, the top 10% now holds **55% of new prescribers instead of 53%**.
* We built three candidate feature lists: a 2,000 baseline, 1,800 and 2,200. Each list was trained with identical model settings and tested on two unseen months.
* **Bottom line: we go with the 2,200-feature list.** Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.

## 1. The business question
The model ranks HCPs by their expected Kerendia new-to-brand prescriptions (NBRx) in the coming month. Feature selection has two aims:
1. Keep the features that genuinely help the prediction and drop the noise.
2. Make sure the business levers are fairly represented next to prescribing history: rep visits, digital and email, market access, peer influence and HCP profile.

The second aim is why a simple "rank everything together" approach was not enough.

## 2. Common set-up

| Item | Setting |
| --- | --- |
| Unit | One HCP in one month |
| Target | Kerendia NBRx in the month. Most HCPs have zero and a few have many, so we use a Tweedie model built for this kind of count. |
| Candidate features | 11,264, from a unified physician feature view of 17,481 features (race-related features excluded) |
| Feature families | Claims, Patient events, Rx market (together: "claims"); Market access, Promotional personal, Promotional non-personal, Veeva Link, Static HCP (together: "non-claims") |
| Selection training months | 5 monthly snapshots (c20-c24), 294,726 HCPs |
| Selection test months | c25-c26, never used for training |
| Importance measure | SHAP: the exact contribution of each feature to each prediction |
| Algorithm | LightGBM gradient-boosted trees with the same settings in every run |

**The noise bar.** We add 500 "shadow" features. These are real features with their values shuffled, so they carry no information. A feature only counts as signal if it beats the best shadows consistently across 200 resamples of HCPs:
* **Strong**: beats the best shadow in both test months, in at least 95% of resamples
* **Moderate**: beats the 99th-percentile shadow in at least 95% of resamples
* **Weak or Noise**: does not reliably beat the shadows

"Above the noise bar" means Strong or Moderate.

## 3. The five selection runs

| # | Run | Features | Question it answers | Features above the noise bar |
| --- | --- | --- | --- | --- |
| 1 | LightGBM, all features | 11,264 | Which features carry signal overall? | 555 |
| 2 | XGBoost, all features | 11,264 | Is the ranking robust to the algorithm? | 867 |
| 3 | Claims only | 9,690 | How much does prescribing history explain on its own? | 764 |
| 4 | Non-claims only (claims-free) | 1,574 | Which levers carry signal without claims? | 259 |
| 5 | Incremental: non-claims on top of claims | 1,574 | What do the levers add beyond claims? | 91 |

**Runs 1 and 2: is the ranking robust?** LightGBM and XGBoost share 54% of their top 2,000 features and have almost the same mix by category. For example, both select about 1,000 Claims features and about 320 Rx market features. Most differences are near-identical versions of the same information, or features too weak to tell apart from noise. The models agree on *what kind* of information matters.

**Why runs 1 to 3 are not enough.** When all features compete together, claims-based features take about 77% of total importance. Promotional and access features look weak next to them, even where they carry real signal.

## 4. Two-stage incremental selection (Iterations 4 and 5)

### Iteration 4: the levers without claims
The same model with every claims feature removed. It keeps promotion, market access, Veeva Link, HCP profile and calendar features.
* **What it shows:** which levers carry signal when claims are not there to dominate.
* **Why it overstates the levers:** without claims, some features look strong partly because they stand in for prescribing volume. For example, reps call high writers more often, so call volume partly reflects "already a writer".

### Iteration 5: the levers on top of claims
Two models in sequence:
1. **Step 1, claims baseline.** A model on claims features only predicts the expected NBRx from prescribing and patient history.
2. **Step 2, non-claims adjustment.** A model on non-claims features starts from the Step 1 prediction, so it can only learn what claims did not already explain.

The two steps multiply:

**Final expected NBRx = claims baseline x non-claims multiplier**

**Safeguard.** HCPs are split into 5 groups, and each group's claims baseline comes from a model that never saw those HCPs. Step 2 therefore starts from a realistic baseline, not an over-fitted one, and still has real signal left to find.

**Worked example (three real HCPs, small validation model)**

| HCP | Profile | Claims baseline | Non-claims multiplier | Final expected NBRx | Actual NBRx |
| --- | --- | --- | --- | --- | --- |
| A | Existing Kerendia writer | 0.699 | x1.07 | 0.748 | 2 |
| B | Not yet a writer | 0.006 | x1.95 | 0.012 | 1 |
| C | Not yet a writer, claims profile like B | 0.005 | x0.12 | 0.001 | 0 |

* Claims alone cannot tell B from C; their baselines are almost the same.
* The non-claims levers separate them. For B, the share of peer Kerendia writers in the same practice raises expected NBRx by about 63%, and peer writers at the practice HQ add about 28%. For C, weaker market access (MMIT access and Kerendia-preferred formulary share) lowers it.
* A barely moves, because claims already describe A well.

**What survives once claims are known (validation run)**

| Feature | Importance without claims | Importance on top of claims | Ratio | Reading |
| --- | --- | --- | --- | --- |
| Peer writers at practice HQ | 0.049 | 0.048 | 0.98 | Fully new information |
| Peer writers in the practice | 0.081 | 0.060 | 0.74 | Mostly new information |
| Digital exposure, 12 months | 0.125 | 0.059 | 0.47 | About half repeats claims |
| Digital active months, 12 months | 0.078 | 0.017 | 0.22 | Largely repeats claims |
| Commercial patient share | 0.028 | 0.058 | 2.10 | More useful once claims are known |
| Kerendia-preferred formulary share | 0.003 | 0.051 | 18.5 | Access matters where claims already show potential |

A feature that keeps its importance adds information claims do not have. A feature that loses most of it was mainly repeating prescribing history.

### Why we base lever decisions on Iteration 5
Iteration 1 understates the levers and Iteration 4 overstates them. Iteration 5 answers the business question directly: *given what claims already tell us about an HCP, how much do promotion, access and engagement change expected NBRx?*

Adding the levers on top of claims finds clearly more new prescribers (non-writers, test months c25-c26):

| Share of new prescribers found in the top ... of non-writers | Claims only | Claims + non-claims |
| --- | --- | --- |
| 5% | 37.8% | 41.4% |
| 10% | 52.6% | 55.4% |
| 20% | 69.5% | 72.8% |

For existing writers the levers change almost nothing, because their prescribing history already says most.

The strongest incremental levers are:
* recency and volume of rep visits (face-to-face calls)
* peer prescribing in the practice and building
* market access (formulary coverage, restrictions, access advantage versus competitors)
* HCP type (nurse practitioner or PA)
* Veeva network breadth

The decision list holds **73 non-claims features**: the top 15 per group, keeping only those above the noise bar.

## 5. Building the three candidate lists

| List | Claims | Non-claims | Total | Sub-categories with fewer than 5% of their features selected |
| --- | --- | --- | --- | --- |
| Baseline | 1,686 | 314 | 2,000 | 8 |
| Combo 1 | 1,200 | 600 | 1,800 | 0 |
| Combo 2 | 1,400 | 800 | 2,200 | 0 |

* **Baseline:** the top 2,000 features of Iteration 1, ranked purely by importance.
* **Claims side of the combos:** every claims feature above the noise bar is kept, plus at least 5% of every claims sub-category. The rest is filled by Iteration 1 rank. Only the weakest, below-noise claims features make room.
* **Non-claims side of the combos:** features are taken in this order:
  1. Iteration 5 above-noise
  2. Iteration 4 above-noise
  3. Iteration 1 above-noise
  4. A 5% floor per sub-category
  5. The rest by Iteration 5 rank

  The added non-claims features therefore come mainly from Iterations 5 and 4.
* Race-related features are excluded from every list.

## 6. A fair test of the three lists
* **Identical model settings** for all three lists (Iteration 1 LightGBM settings).
* **Training:** months c1-c24. The number of trees is set by early stopping on c23-c24, and the final model is trained on c1-c24.
* **One check** on c25-c26.
* **Backtest on two unseen months, c27 and c28.** In each month we rank existing writers and non-writers separately by forecast. We then count the NBRx the top 5k, 10k, 15k and 20k HCPs actually wrote.

Results are in [Part 2](02_backtesting_results.md).

## 7. Bottom line
**We go with the 2,200-feature list.**
* **Representation:** every sub-category has at least 5% of its features selected. The baseline leaves 8 sub-categories below 5%. Business levers (market access, promotion, Veeva Link) get far more room: 800 non-claims features against 314 in the baseline.
* **Performance:** NBRx capture in the top K is statistically the same as the baseline and the 1,800 list in both backtest months. Every difference is within normal month-to-month count noise.
* **Versus 1,800:** 2,200 ranks just as well and its forecast totals are closer to actual NBRx.

## 8. Limits to keep in mind
* Importance is association, not causation. Reps choose whom to call, so targeting bias remains; causal effects need uplift or experiment designs.
* The incremental view gives all shared signal to claims by design. It is the conservative view of the levers, and interactions between claims and levers are only partly captured.
* The test months are new months of HCPs seen in training, not new HCPs.

## Sources
* `10_Feature_Selection/Iteration_3_all_HCPs/experimental iterations/NBA_3_1_Model_Iterations_Summary.md`
* `10_Feature_Selection/Review/03_iteration_comparison.md`
* `11_HCP_Level_Model/Iteration_4_feature_combinations/feature_combinations_analysis_c27_c28.md`
