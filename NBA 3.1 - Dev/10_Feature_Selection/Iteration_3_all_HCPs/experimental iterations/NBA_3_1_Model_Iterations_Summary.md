# Kerendia NBA 3.1: Model-Based Feature Selection, Summary of Five Model Iterations

_Prepared 2026-12-10._

**Status.** Iteration 1 has a completed full-scale run. Iterations 2-5 are built and passed a validation run on a 2,000-HCP sample; their full-scale runs are in progress. The worked example in Iteration 5 uses the validation run.

---

## Summary of the five iterations

| # | Iteration | Features | Question it answers | Status |
| --- | --- | --- | --- | --- |
| 1 | LightGBM, all features | 11,264 | Which features carry signal overall? | Full run complete |
| 2 | XGBoost, all features | 11,264 | Is the ranking robust to the algorithm? | Validated; full run in progress |
| 3 | Claims only | 9,690 | How much does prescribing history explain on its own? | Validated; full run in progress |
| 4 | Non-claims only | 1,574 | Which levers carry signal without claims? | Validated; full run in progress |
| 5 | Incremental (claims baseline + non-claims) | 9,690 + 1,574 | What do the levers add beyond claims? | Validated; full run in progress |

**Limits to keep in mind**
- Importance is association, not causation. Reps choose whom to call, so targeting bias remains; causal effects need uplift or experiment designs.
- The test months (c25-c26) are new months of HCPs seen in training, not new HCPs.
- Iteration 5 gives the shared signal to claims by design. Interactions between claims and levers are only partly captured.

---

## Common set-up (all iterations)

| Item | Setting |
| --- | --- |
| Goal | Predict monthly Kerendia NBRx per HCP and rank which features carry real signal |
| Source of features | Unified physician feature view (`fv_combined_physician_data_test`), 17,481 features |
| Candidate features | Statistical short-list + business-protected HF / SGLT2 / T1D features + 103 MMIT market-access features + 44 new step-2 features; race-related features excluded = **11,264 candidates** |
| Training months | Cohorts c20-c24 (5 monthly snapshots, 294,726 HCPs, 1,473,630 rows) |
| Test months | Cohorts c25-c26 (589,452 rows); never used for training |
| Target | Kerendia NBRx in the month (Tweedie distribution: many zeros, a long right tail) |
| Noise test | 500 "shadow" features: real features with their values shuffled, so they carry no signal. A feature has to beat the best shadow to count as signal |
| Importance | SHAP (exact contribution of each feature to each prediction) on the test months |
| Stability | 200 bootstrap resamples of HCPs |

**Feature tiers** (same in every iteration):
- **Strong**: beats the best shadow in both test months, in at least 95% of bootstraps
- **Moderate**: beats the 99th-percentile shadow in at least 95% of bootstraps
- **Weak**: occasionally beats the shadows
- **Noise**: never reliably beats the shadows

**Category rule from Iteration 2 onwards.** Features whose name contains REJECTED, REVERSED, APPROVED, PAY_TYPE, MEDICARE or MEDICAID describe payer and claim-status information. They are counted as **Market access** instead of Claims / Rx market. 908 features in the feature view match this rule. Among the model candidates, 573 match, and 569 of those moved from Claims / Rx market / Static HCP into Market access. All feature distribution tables below use these updated categories.

---

## Iteration 1: Original LightGBM model (all features)

### Feature distribution

| Category | Features |
| --- | --- |
| Claims | 4,316 |
| Patient events | 3,432 |
| Rx market | 1,942 |
| Market access (incl. 103 MMIT and payer / claim-status features) | 741 |
| Promotional - non-personal | 523 |
| Promotional - personal | 142 |
| Veeva Link | 86 |
| Static HCP | 79 |
| Derived (calendar) | 3 |
| **Total** | **11,264** |

### Model description

One LightGBM gradient-boosted tree model with a Tweedie objective, trained on all HCPs and all candidate features at once.
- The number of trees is set by early stopping on 20% of HCPs held out.
- One final model is then refit on all HCPs, with 10% more trees than the early-stopping best.
- SHAP values on the two test months rank the features against the shadow bar.

**Problem it addresses:** a single, consistent importance ranking across all feature families, with a statistical noise test.

**Limitation that motivated the next iterations:** the claims-based families (Claims, Rx market, Patient events) take about 77% of the total SHAP importance. Promotional and access features look weak next to them, even where they may add real signal.

### Parameters

| Parameter | Value | Reason |
| --- | --- | --- |
| Objective | Tweedie, variance power 1.3 | Fits a count target with many zeros and a long tail; carried over from the earlier 12-month model |
| learning_rate | 0.05 | Small steps give a stable model; early stopping sets the number of trees |
| num_leaves | 63 | Enough leaves for interactions without memorising individual HCPs |
| max_depth | 7 | Caps tree depth to limit overfitting |
| min_child_samples | 100 | Each leaf needs at least 100 rows, so rare noise patterns cannot form leaves |
| bagging_fraction / bagging_freq | 0.8 / 1 | Each tree sees a random 80% of rows, which reduces variance |
| feature_fraction | 0.5 | Each tree sees a random 50% of features, so correlated features share credit |
| lambda_l1 (L1) | 1.0 | Mild penalty that pushes small leaf values to zero |
| lambda_l2 (L2) | 1.0 | Mild penalty that shrinks extreme leaf values |
| max_bin | 255 | Standard histogram resolution for numeric features |
| Early stopping | 100 rounds, at most 3,000 trees | Stops when the held-out error has not improved for 100 trees |
| Final trees | Best iteration x 1.1 | The final model trains on 25% more HCPs than the early-stopping model |
| Shadows / bootstraps | 500 / 200 | Noise bar and stability of the tiers |

---

## Iteration 2: XGBoost (all features)

### Feature distribution

| Category | Features |
| --- | --- |
| Claims | 4,316 |
| Patient events | 3,432 |
| Rx market | 1,942 |
| Market access (incl. payer / claim-status features) | 741 |
| Promotional - non-personal | 523 |
| Promotional - personal | 142 |
| Veeva Link | 86 |
| Static HCP | 79 |
| Derived (calendar) | 3 |
| **Total** | **11,264** |

### Model description

The same candidates, rows, noise test and tiers as Iteration 1, but trained with **XGBoost** instead of LightGBM.

**Problem it addresses:** checks that the feature ranking is a property of the data and not of one algorithm. Features that are Strong under both algorithms are the most reliable.

**Difference from Iteration 1:**
- The algorithm changes; the inputs do not.
- XGBoost limits leaf size by statistical weight (`min_child_weight`) instead of a minimum number of rows.

### Parameters

| Parameter | Value | Reason |
| --- | --- | --- |
| Objective | reg:tweedie, variance power 1.3 | Same target distribution as Iteration 1 |
| eta (learning rate) | 0.05 | Same as Iteration 1 |
| grow_policy / max_leaves | lossguide / 63 | Leaf-wise growth with the same number of leaves as LightGBM |
| max_depth | 7 | Same as Iteration 1 |
| min_child_weight | 1.0 | XGBoost's leaf-size control; it has no equivalent of min_child_samples = 100 |
| subsample | 0.8 | Same row sampling as Iteration 1 |
| colsample_bytree | 0.5 | Same feature sampling as Iteration 1 |
| reg_alpha (L1) | 1.0 | Same as Iteration 1 |
| reg_lambda (L2) | 1.0 | Same as Iteration 1 |
| tree_method | hist | Histogram-based training, the same approach as LightGBM |
| Early stopping / final trees | 100 rounds / best x 1.1 | Same as Iteration 1 |

---

## Iteration 3: Claims-only model

### Feature distribution

| Category | Features |
| --- | --- |
| Claims | 4,316 |
| Patient events | 3,432 |
| Rx market | 1,942 |
| **Total** | **9,690** |

### Model description

The Iteration 1 LightGBM model, restricted to the three claims-based families. These cover prescribing and patient history from claims, including the HF / SGLT2 / T1D business-protected features. The 500 shadows are drawn only from these features.

**Problem it addresses:** how much of the NBRx signal comes from prescribing history alone, and which claims features matter once promotional and access features are not competing with them.

### Parameters

The settings are identical to Iteration 1, so any difference comes from the features only.

| Parameter | Value | Reason |
| --- | --- | --- |
| Objective | Tweedie, variance power 1.3 | Same target distribution as Iteration 1 |
| learning_rate | 0.05 | Same as Iteration 1; early stopping sets the number of trees |
| num_leaves | 63 | Same as Iteration 1 |
| max_depth | 7 | Same as Iteration 1 |
| min_child_samples | 100 | Same as Iteration 1; stops rare claims patterns forming leaves |
| bagging_fraction / bagging_freq | 0.8 / 1 | Same row sampling as Iteration 1 |
| feature_fraction | 0.5 | Same feature sampling; correlated claims features share credit |
| lambda_l1 (L1) | 1.0 | Same as Iteration 1 |
| lambda_l2 (L2) | 1.0 | Same as Iteration 1 |
| max_bin | 255 | Same as Iteration 1 |
| Early stopping | 100 rounds, at most 3,000 trees | Same as Iteration 1 |
| Final trees | Best iteration x 1.1 | Same as Iteration 1 |
| Shadows / bootstraps | 500 / 200, shadows drawn from claims features only | The noise bar is measured within the same feature family |

---

## Iteration 4: Non-claims model (claims-free)

### Feature distribution

| Category | Features |
| --- | --- |
| Market access (incl. 103 MMIT and the payer / claim-status features) | 741 |
| Promotional - non-personal | 523 |
| Promotional - personal | 142 |
| Veeva Link | 86 |
| Static HCP | 79 |
| Derived (calendar) | 3 |
| **Total** | **1,574** |

### Model description

The Iteration 1 LightGBM model with **every claims-based feature removed**. It keeps promotion, market access, Veeva Link engagement, HCP profile and calendar features. The shadows are drawn from these features only.

**Problem it addresses:** which business levers (promotion, access, engagement) carry signal when claims are not there to dominate.

**Caveat:** without claims, some non-claims features look strong partly because they stand in for prescribing volume. For example, reps call high writers more often. Iteration 5 separates that borrowed signal from new signal.

### Parameters

The settings are identical to Iterations 1 and 3, so any difference comes from the features only.

| Parameter | Value | Reason |
| --- | --- | --- |
| Objective | Tweedie, variance power 1.3 | Same target distribution as Iteration 1 |
| learning_rate | 0.05 | Same as Iteration 1; early stopping sets the number of trees |
| num_leaves | 63 | Same as Iteration 1 |
| max_depth | 7 | Same as Iteration 1 |
| min_child_samples | 100 | Same as Iteration 1 |
| bagging_fraction / bagging_freq | 0.8 / 1 | Same row sampling as Iteration 1 |
| feature_fraction | 0.5 | Same feature sampling as Iteration 1 |
| lambda_l1 (L1) | 1.0 | Same as Iteration 1 |
| lambda_l2 (L2) | 1.0 | Same as Iteration 1 |
| max_bin | 255 | Same as Iteration 1 |
| Early stopping | 100 rounds, at most 3,000 trees | Same as Iteration 1 |
| Final trees | Best iteration x 1.1 | Same as Iteration 1 |
| Shadows / bootstraps | 500 / 200, shadows drawn from non-claims features only | The noise bar is measured within the same feature family |

---

## Iteration 5: Incremental model (claims baseline + non-claims on top)

### Feature distribution

| Category | Step 1: claims baseline | Step 2: non-claims on top |
| --- | --- | --- |
| Claims | 4,316 | - |
| Patient events | 3,432 | - |
| Rx market | 1,942 | - |
| Market access (incl. MMIT and payer / claim-status) | - | 741 |
| Promotional - non-personal | - | 523 |
| Promotional - personal | - | 142 |
| Veeva Link | - | 86 |
| Static HCP | - | 79 |
| Derived (calendar) | - | 3 |
| **Total** | **9,690** (no shadows) | **1,574** (+ 500 shadows) |

### Model description

Two models in sequence.

**Step 1: claims baseline.** A model on the claims features only. Its prediction is the expected NBRx from prescribing and patient history alone.

**Step 2: non-claims on top.** A model on the non-claims features only. It starts from the Step 1 prediction, so it can only learn what claims did not already explain. Because the model works on a log scale, the two steps multiply:

**final expected NBRx = claims baseline x non-claims multiplier**

#### Worked example: three HCPs in one month

_Real HCPs and values from the validation run (2,000-HCP sample, at most 30 trees per model). The model is deliberately small, so the predicted levels are low; the mechanism is the same as in the full model. The SHAP values were recomputed from the saved validation models and add up exactly to the saved predictions._

##### Step 1: claims baseline

| HCP | What claims show | Baseline expected NBRx | Actual NBRx |
| --- | --- | --- | --- |
| A | Existing Kerendia writer (HCP 26287560, c25) | 0.699 | 2 |
| B | Not yet a writer (HCP 8202706, c26) | 0.006 | 1 |
| C | Not yet a writer, a claims profile like B (HCP 11911, c26) | 0.005 | 0 |

Claims rank A far above B and C. On prescribing history alone, they cannot tell B from C: the baselines are almost the same.

##### Step 2: non-claims adjustment

| HCP | Step 2 raw adjustment | Multiplier | Final expected NBRx |
| --- | --- | --- | --- |
| A | +0.07 | x1.07 | 0.699 x 1.07 = **0.748** |
| B | +0.67 | x1.95 | 0.006 x 1.95 = **0.012** |
| C | -2.10 | x0.12 | 0.005 x 0.12 = **0.001** |

The final model now separates B, who wrote, from C, who did not. B's expected NBRx roughly doubles, and C's drops by about 88%. Both moves come only from the non-claims levers that differ between them. A barely moves, because claims already describe A well.

##### SHAP of the Step 2 model

The Step 2 adjustment = base value (-0.86, the same for every HCP) + the sum of all feature SHAP values.

| HCP | `COLOC_PRAC_PEER_SHARE_3M` (peer writers in the practice) | `COLOC_HQ_PEER_SHARE_3M` (peer writers at HQ) | `ACCESS_N_PATIENTS` (MMIT access) | `PCT_PAT_KERENDIA_PREFERRED` (formulary) | All other features | Sum incl. base = adjustment |
| --- | --- | --- | --- | --- | --- | --- |
| A | +0.47 | +0.03 | +0.03 | +0.04 | +0.36 | +0.07 (x1.07) |
| B | +0.49 (x1.63) | +0.25 (x1.28) | +0.03 | -0.07 | +0.83 | +0.67 (x1.95) |
| C | -0.05 | -0.03 | -0.24 (x0.79) | -0.13 (x0.88) | -0.79 | -2.10 (x0.12) |

Reading it:
- **For B**, the share of peer Kerendia writers in the same practice raises expected NBRx by about 63%, and peer writers at the practice HQ add about 28%, **beyond what claims predicted**.
- **For C**, the market-access features lower the expectation: the MMIT access patient count by about 21% and the Kerendia-preferred formulary share by about 12%.

##### The same HCPs in a claims-free model

Without claims, the model has to explain A's NBRx from non-claims features only, so the peer-writer feature takes extra credit:

| HCP | `COLOC_PRAC_PEER_SHARE_3M` SHAP, claims-free model | Same feature, incremental model |
| --- | --- | --- |
| A | +0.85 (partly a proxy for "already a writer") | +0.47 |
| B | +0.78 | +0.49 |
| C | -0.04 | -0.05 |

The peer-writer effect is about 40% smaller once claims are in the model (44% for A, 38% for B). That part of its claims-free importance is borrowed from prescribing history.

##### Feature ranking: claims-free vs incremental (validation run)

| Feature | Mean abs SHAP, claims-free model | Mean abs SHAP, incremental model | Ratio | Interpretation |
| --- | --- | --- | --- | --- |
| `DIGITAL_CH_CUSTOM_EXPOSURE_12M` | 0.125 | 0.059 | 0.47 | About half of its signal repeats claims; the rest is new |
| `DIGITAL_N_ACTIVE_MONTHS_6M` | 0.114 | 0.044 | 0.39 | Mostly a stand-in for prescribing activity |
| `COLOC_PRAC_PEER_SHARE_3M` | 0.081 | 0.060 | 0.74 | Mostly new information beyond claims; top incremental feature |
| `DIGITAL_N_ACTIVE_MONTHS_12M` | 0.078 | 0.017 | 0.22 | Largely repeats what claims say |
| `AFFL_NEPH_ACCT_COUNT` | 0.065 | 0.022 | 0.33 | Largely repeats what claims say |
| `COLOC_HQ_PEER_SHARE_3M` | 0.049 | 0.048 | 0.98 | Keeps all of its importance: fully new information |
| `PCT_PAT_COMMERCIAL` | 0.028 | 0.058 | 2.10 | More useful once claims are known |
| `PCT_PAT_KERENDIA_PREFERRED` | 0.003 | 0.051 | 18.5 | Noise without claims, Strong with them: access matters for HCPs whose claims already show potential |

A feature that **keeps its importance** (ratio near 1 or above) adds information claims do not have. A feature that **loses most of it** (low ratio) was mainly repeating what claims already say. These ratios come from the small validation sample and will be confirmed by the full run.

#### What problem it addresses

The business question is **"given what claims already tell us about an HCP, how much do promotion, access and engagement change the expected NBRx?"** Iteration 1 under-states these levers, because claims take most of the splits. Iteration 4 over-states them, because without claims they stand in for prescribing volume.

**Key safeguard: out-of-fold baseline.**
- HCPs are split into 5 groups. Each group's baseline comes from a claims model that never saw those HCPs, so Step 2 starts from a realistic baseline and not an over-fitted one.
- In the validation run, the out-of-fold baseline error was 0.153, against 0.113 for an in-sample baseline. Without this step, Step 2 would see almost nothing left to learn.
- The test months use a claims model trained on all training HCPs.

**How to read it.**
- Step 2 SHAP values are the **incremental** importance of each non-claims feature, measured against the same shadow bar and tiers.
- A feature that keeps its importance here adds information claims do not have.
- A feature that loses most of its importance mainly repeated what claims say.
- This is association beyond claims, not a causal effect. The claims side receives all shared signal by design, so this is the conservative view of the levers.

### Parameters

| Parameter | Value | Reason |
| --- | --- | --- |
| LightGBM settings (both steps) | As Iteration 1 (Tweedie 1.3, learning_rate 0.05, 63 leaves, depth 7, min_child_samples 100, bagging 0.8, feature_fraction 0.5, L1 = L2 = 1.0) | Results stay directly comparable with Iterations 1, 3 and 4 |
| Out-of-fold groups (Step 1) | 5 HCP groups | Each training row gets a baseline from a model that never saw that HCP |
| Trees per fold model | Best iteration from early stopping | Each fold model trains on 80% of HCPs, the same as the early-stopping model |
| Step 1 shadows | None | A baseline does not need a noise test |
| Step 2 starting point (`init_score`) | Step 1 raw score (log of the baseline) | Step 2 learns only the adjustment on top of claims |
| Step 2 shadows / bootstraps | 500 / 200 | Same noise bar and tiers as the other iterations |
