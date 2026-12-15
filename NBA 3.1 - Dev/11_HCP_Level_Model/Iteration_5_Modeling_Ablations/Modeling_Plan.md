# Kerendia NBA 3.1: Model Selection Methodology

_14 Dec 2026. Plan for the model comparison and hyperparameter tuning, which starts next week. It follows the feature selection agreed in Parts 1 to 3._

## TL;DR
* **What we will decide:** which model to put into production on the agreed feature pool. The pool is the 2,200 selected features plus calendar year, months since Kerendia launch and clickstream features.
* **Five approaches, one baseline:**
  * LightGBM Tweedie, the current model and the baseline
  * XGBoost Tweedie
  * CatBoost Tweedie
  * An average of LightGBM and XGBoost
  * A two-stage "hurdle" model that separates *whether* an HCP writes from *how much*
* **A fair comparison:** every approach uses the same features, the same training and test months, and the same scoring code. All approaches are first run like-for-like, then tuned with an equal budget.
* **Same yardstick as the backtest:** NBRx and new writers found in the top-ranked HCPs, with existing writers and non-writers ranked separately, plus model fit and calibration.
* **A high bar for change:** a challenger replaces the baseline only if it finds more NBRx or new writers by more than normal month-to-month noise, in both test months, *and* it changes who is at the top of the list. Otherwise we keep the simpler model.

---

## 1. The objective
The model ranks HCPs by their expected Kerendia new-to-brand prescriptions (NBRx) in the coming month. Reps act on that ranking, so the best model is the one that puts the right HCPs at the top:
* **Existing writers:** who will write the most NBRx. Judged by the NBRx found in the top K.
* **Non-writers:** who is most likely to write their first Kerendia prescription. Judged by the new writers found in the top K.

K is 5,000, 10,000, 15,000 and 20,000 HCPs, as in the backtest. Model fit and calibration matter as well, but they come second to the ranking.

## 2. Data and feature pool

| Item | Setting |
| --- | --- |
| Unit | One HCP in one month |
| Target | Kerendia NBRx in the month. About 1.8% of HCP-months have any NBRx, and a few HCPs write many. |
| Training data | 294,726 HCPs × 24 monthly snapshots (c1–c24), about 7.1 million HCP-months |
| Feature pool | The 2,200 features agreed in the feature selection (1,400 claims, 800 non-claims), plus calendar year, months since Kerendia launch and clickstream features, as requested |
| Importance measure | SHAP, the exact contribution of each feature to each prediction |

**The feature pool is locked before the comparison starts**, so every approach sees exactly the same features. We will also run the baseline with and without the three additions, so their contribution can be reported on its own.

## 3. Training and test months
The months follow the backtest already shared, so results can be compared directly.

| Purpose | Months | How they are used |
| --- | --- | --- |
| Training | c1–c24 | Every model learns from these months. |
| Early stopping and tuning | c23–c24 | Models train on c1–c22 and are checked on c23–c24 to set the number of trees and the tuning settings. The final model is then retrained on c1–c24. |
| Model selection | c25–c26 | Never used for training. Used to compare the approaches. |
| Final confirmation | c27–c28 | Never used for training. Used to confirm the choice. |

c27 and c28 were also used in the feature-list backtest. If a later month (c29 or after) becomes available, we will use it as an additional check that no part of this work has seen.

## 4. The five approaches

### 4.1 LightGBM Tweedie: the baseline
* **What it is:** the current NBA 3.1 model, a gradient-boosted tree model with a Tweedie loss.
* **Why:** it is the strongest and fastest single model for tabular data of this size. It handles count targets with many zeros, and its SHAP explanations are mature. It is also the model behind the feature selection already presented.
* **Role:** the reference point for every comparison, and the default production model.

### 4.2 XGBoost Tweedie
* **What it is:** a second gradient-boosted tree library with a Tweedie loss.
* **Why:** it finds splits and regularises differently from LightGBM, which makes it a genuine second opinion. It is also the natural partner for the averaged model in 4.4.
* **Set-up:** trees are grown leaf by leaf with the same maximum number of leaves as LightGBM, so the two are as comparable as the libraries allow. Settings that have no exact equivalent across the libraries are tuned rather than copied.

### 4.3 CatBoost Tweedie
* **What it is:** a third gradient-boosted tree library. It builds symmetric trees, applying the same split at every node of a level, and uses a training scheme called ordered boosting.
* **Why:** its design differs most from LightGBM and XGBoost. That gives it a different view of the data, and it could add value to an average of models.
* **Set-up:** comparable tree depth, with the same Tweedie loss. CatBoost is slower to train at this size, so the first run may use a sample of HCPs.

### 4.4 Average of LightGBM and XGBoost
* **What it is:** the two models from 4.1 and 4.2, trained separately, with their scores averaged.
* **Why:** averaging two strong models is the simplest way to get a steadier ranking, and it needs no extra training.
* **Set-up:**
  * The scores are averaged on the model's log scale. SHAP explanations then stay exact: they are the same average of the two models' explanations.
  * We use equal weights by default. Other weights are used only if they are chosen on c25–c26 and confirmed on c27–c28.
* **What to watch:** two tree models on the same features often agree closely. If they already rank nearly the same HCPs at the top, the average adds little.

### 4.5 Hurdle model (two stages)
* **What it is:** two models in sequence.
  * **Stage 1** predicts the probability that an HCP writes any Kerendia NBRx in the month.
  * **Stage 2** predicts how many NBRx the HCP writes in months when they write at least one.
  * **Final expected NBRx = probability of writing × expected NBRx when writing.**
* **Why:** with only about 1.8% of HCP-months non-zero, a single model has to learn two different things at once: *whether* and *how much*. Separating them lets each stage specialise.
* **Set-up:** a LightGBM classifier for Stage 1 and a LightGBM count model for Stage 2, starting from the baseline's settings.
* **What to expect:** for non-writers, the ranking is driven almost entirely by Stage 1. Any gain should therefore show up mainly in new writers found.
* **Explainability:** each stage has its own SHAP explanation. That gives a clear two-part story: what makes an HCP likely to start writing, and what drives volume once they do.

**Example: same score, different story** _(illustrative numbers)_

| HCP | Stage 1: probability of writing | Stage 2: NBRx when writing | Expected NBRx |
| --- | --- | --- | --- |
| A: very likely to write, usually one NBRx | 60% | 1.0 | 0.6 × 1.0 = 0.6 |
| B: unlikely to write, but writes many when they do | 10% | 6.0 | 0.1 × 6.0 = 0.6 |

A single model gives both HCPs the same 0.6. The hurdle model also shows why: HCP A is about likelihood, HCP B about volume.

### Approaches considered but not tested

| Approach | Why it is not in the comparison |
| --- | --- |
| Stacking with a second-level model | Adds training cost and makes explanations a "model of models", for little expected gain over a simple average |
| Linear count models (for example Poisson elastic net) | Not expected to match tree models on 2,200 correlated features. Could be run once as a sanity check. |
| Neural networks (MLP, TabNet, transformers for tables) | On large tables of numeric features, well-tuned boosted trees usually match or beat them, at a much lower tuning cost |
| Sequence models (for example LSTM) | 24 monthly snapshots are a short history, and the features already summarise past activity over several time windows |
| Survival models | Only needed if the target becomes "time to first NBRx". The monthly target already answers the business question. |
| Random forest, extra trees | Generally outperformed by gradient boosting on this kind of data |
| Bayesian hierarchical models | Do not scale well to about 7 million HCP-months |

## 5. How the comparison runs

### Round A: like-for-like
* **Settings:** every approach runs with comparable starting settings and early stopping, with no tuning (see Appendix A).
* **Order:** the three single models train in parallel. The averaged model and the hurdle model are built from their outputs.
* **Purpose:** a fast, fair first read, and to set aside any approach that is clearly behind.

### Round B: tuning with an equal budget
* **Equal budget:** each remaining single model gets the same tuning budget, the same number of trials or the same compute time, so no approach wins simply by being tuned more.
* **Tuning target:** Poisson deviance on c23–c24. Each search uses a sample of HCPs, keeping all of an HCP's months together, then the best settings are confirmed on the full data.
* **Final models:** the averaged model and the hurdle model are rebuilt from the tuned components.
* **What is tuned:** Appendix B lists, for each approach, the settings searched with their ranges, and the settings held fixed.

### One scoring pipeline
* **Stored predictions:** every approach stores its predictions for every HCP and month.
* **Shared scoring:** a single scoring script computes every measure for every approach. Results are therefore computed identically, and averaged or combined models can be checked without retraining.

## 6. How we measure

For every approach and every test month (c25–c28):

| Measure | What it shows | Role |
| --- | --- | --- |
| **NBRx found in the top K** (K = 5,000, 10,000, 15,000, 20,000) | How much of the month's NBRx the top-ranked HCPs actually wrote. Existing writers and non-writers are ranked separately, as in the backtest. | Primary |
| **HCPs with NBRx / new writers found in the top K** | How many of the top-ranked HCPs wrote at least one NBRx. For non-writers, these are new writers. | Primary |
| **Poisson deviance** | How well forecasts fit actual NBRx, for all HCPs, existing writers and non-writers. Lower is better. | Secondary |
| **Forecast / actual** | Forecast total NBRx divided by actual total. 1.00 is perfect. | Secondary |
| **Top-5% overlap with the baseline** | The share of the baseline's top 5% that the challenger also ranks in its top 5%, for writers and non-writers. This shows whether reps would see a different list. | Decision check |
| **Training and scoring time** | The running cost of each approach. | Cost |

**The noise band.** Monthly counts naturally vary by about 2 × the square root of the count. A difference smaller than that cannot be told apart from chance.

For example, in the feature-list backtest the top 20,000 non-writers ranked by the 2,200-feature list wrote 1,199 NBRx in c27. The noise band there is about ±69 NBRx, while a 1% improvement would be only about 12 NBRx. A challenger would need more than 5.8% more NBRx to clear the noise. So **a small percentage gain is not, on its own, evidence that a model is better.** As a second check, we will resample HCPs to put a confidence interval on each difference.

**How large a gain clears the noise.** NBRx found by the 2,200-feature list in the feature-list backtest, with the noise band and the gain a challenger would need to exceed it:

| HCPs | Top K | c27 NBRx | Noise band | Gain needed | c28 NBRx | Noise band | Gain needed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Existing writers | 5,000 | 5,140 | ±143 | 2.8% | 5,773 | ±152 | 2.6% |
| Existing writers | 10,000 | 6,758 | ±164 | 2.4% | 7,440 | ±173 | 2.3% |
| Existing writers | 15,000 | 7,528 | ±174 | 2.3% | 8,288 | ±182 | 2.2% |
| Existing writers | 20,000 | 7,939 | ±178 | 2.2% | 8,747 | ±187 | 2.1% |
| Non-writers | 5,000 | 602 | ±49 | 8.2% | 582 | ±48 | 8.3% |
| Non-writers | 10,000 | 873 | ±59 | 6.8% | 855 | ±58 | 6.8% |
| Non-writers | 15,000 | 1,042 | ±65 | 6.2% | 1,060 | ±65 | 6.1% |
| Non-writers | 20,000 | 1,199 | ±69 | 5.8% | 1,193 | ±69 | 5.8% |

Counts of new writers are smaller, so the bar is higher still. In c27, the top 20,000 non-writers included 993 new writers: a noise band of ±63, so a challenger would need more than 6.3% more.

### The scorecard
Results are shared as one scorecard, with one column per approach, for every test month and both HCP groups. It is filled in after Round A, after Round B and at confirmation.

| Measure, per test month | LightGBM (baseline) | XGBoost | CatBoost | Average | Hurdle |
| --- | --- | --- | --- | --- | --- |
| NBRx found in the top K (existing writers and non-writers, each K) | – | – | – | – | – |
| HCPs with NBRx / new writers found (existing writers and non-writers, each K) | – | – | – | – | – |
| Top-5% overlap with the baseline (writers and non-writers) | Reference | – | – | – | – |
| Poisson deviance (all HCPs, existing writers, non-writers) | – | – | – | – | – |
| Forecast / actual (all HCPs, existing writers, non-writers) | – | – | – | – | – |
| Training and scoring time | – | – | – | – | – |

## 7. Decision rules

1. **Better means beyond the noise.** A challenger counts as better only if it finds more NBRx or new writers than the baseline by more than the noise band, in both test months, for the group that matters most: non-writers. The resampled confidence interval must also exclude zero.
2. **It must change the list.** If a challenger's top 5% overlaps the baseline's by more than 95%, reps would see essentially the same HCPs, so there is no operational benefit.
3. **Ties go to the baseline.** Where approaches are statistically equal, we keep LightGBM: it is the simplest and fastest, and it is already explained to the business.
4. **Averaged and hurdle models must earn their place.** Each goes to production only if it beats the best single model beyond the noise. The hurdle model reuses LightGBM components, so it is cheap to adopt if it wins.
5. **Calibration is secondary.** Forecast totals can be rescaled if absolute volumes are needed. The ranking drives targeting.

**Worked scenarios** _(illustrative)_. A challenger is checked against rules 1, 2 and 4 in that order, and the first rule it fails keeps the baseline in place.

| Scenario | Rule 1: beyond the noise | Rule 2: changes the list | Rule 4: beats the best single model | Outcome |
| --- | --- | --- | --- | --- |
| Finds 1% more NBRx among non-writers in both test months | Fails: 1% sits well inside the noise band | Not reached | Not reached | LightGBM stays |
| Clears the noise band in one test month but not the other | Fails: it must clear the noise band in both test months | Not reached | Not reached | LightGBM stays |
| Clears the noise band in both test months, but 97% of its top 5% are also in the baseline's top 5% | Passes | Fails: reps would see essentially the same HCPs | Not reached | LightGBM stays |
| A single model clears the noise band in both test months, with 88% top-5% overlap | Passes | Passes: reps would see a different list | Not needed: applies only to the averaged and hurdle models | Replaces LightGBM, once confirmed on c27–c28 |

## 8. Explainability
Every approach can still be explained feature by feature:

| Approach | How it is explained |
| --- | --- |
| LightGBM, XGBoost, CatBoost | Exact SHAP values for each prediction |
| Average of LightGBM and XGBoost | The same average of the two models' SHAP values, because scores are averaged on the log scale |
| Hurdle model | Separate SHAP explanations for Stage 1 (likelihood of writing) and Stage 2 (volume when writing) |

## 9. Points to watch
* **Calendar year and months since Kerendia launch.** Both increase steadily over time, so the test months contain values the model has never seen in training. Tree models cannot extrapolate: they treat such values like the latest values they did see. We will check how the model uses these two features and compare results with and without them before relying on them.
* **Clickstream features.** Digital activity data is often sparse, with many HCPs having no activity. We will check how complete these features are and how much they add, using the same signal-versus-noise check as the rest of the feature pool.
* **Comparable settings across libraries.** The three libraries do not have identical settings. Round A therefore matches settings as closely as the libraries allow, and Round B gives each library the same tuning budget.
* **Test months.** c27–c28 were used in the feature-list backtest. Any later month that becomes available will serve as an additional untouched check.

## 10. Plan and deliverables

| Step | What happens | Output |
| --- | --- | --- |
| 1 | Lock the feature pool, including the three additions. Run the baseline with and without them. | Final feature list; effect of the additions |
| 2 | Round A: like-for-like run of all five approaches | First scorecard; approaches carried forward |
| 3 | Round B: tuning with an equal budget; rebuild the averaged and hurdle models | Tuned scorecard on c25–c26 |
| 4 | Confirm on c27–c28 (and any later month); apply the decision rules | Recommended production model, with SHAP explanations |

We will share the scorecard after each round, and the final recommendation at the end.

---

## Appendix A. Starting settings (Round A)

| Setting | LightGBM (baseline) | XGBoost | CatBoost |
| --- | --- | --- | --- |
| Loss | Tweedie, power 1.3 | Tweedie, power 1.3 | Tweedie, power 1.3 |
| Learning rate | 0.05 | 0.05 | 0.05 |
| Tree size | 63 leaves, depth 7 | Grown leaf by leaf, 63 leaves, depth 7 | Symmetric trees, depth 7 |
| Minimum data per leaf | 100 rows | Tuned (this library limits a different quantity) | Library default |
| Rows sampled per tree | 80% | 80% | Library default |
| Features sampled per tree | 50% | 50% | 50% where supported |
| L1 / L2 penalty | 1.0 / 1.0 | 1.0 / 1.0 | L2 1.0 |
| Number of trees | Early stopping on c23–c24 | Early stopping on c23–c24 | Early stopping on c23–c24 |

The averaged model uses the trained LightGBM and XGBoost models. The hurdle model uses a LightGBM classifier for Stage 1 and a LightGBM count model for Stage 2, with the baseline's settings as the starting point.

## Appendix B. Settings tuned in Round B

### B.1 Rules for every search
* **Target:** Poisson deviance on c23–c24, with models trained on c1–c22. The two stages of the hurdle model each have their own target (B.6), and their combined forecast is then checked against this one.
* **Budget:** each approach that is searched gets the same number of trials or the same compute time.
* **Sample:** each search uses a sample of HCPs, keeping all of an HCP's months together. The best settings are then confirmed on the full data.
* **Learning rate:** held at 0.05 during tuning. The final models may use 0.02 to 0.03, with more trees.
* **Number of trees:** set by early stopping on c23–c24, not searched.
* **Log scale:** used for settings whose useful values span several orders of magnitude. Its low end is 0.001 rather than 0, which is effectively no penalty.
* **Missing values:** each library's own handling is kept as it is: LightGBM and XGBoost learn a direction for missing values at each split, and CatBoost places them below the lowest value.

### B.2 LightGBM Tweedie (baseline)

| Setting | Parameter | Range | Scale |
| --- | --- | --- | --- |
| Tweedie power | `tweedie_variance_power` | 1.1 to 1.5 | Linear |
| Leaves per tree | `num_leaves` | 31 to 255, and no more than 2^`max_depth` | Log, whole numbers |
| Maximum tree depth | `max_depth` | 6 to 12 | Linear, whole numbers |
| Minimum rows per leaf | `min_data_in_leaf` | 50 to 1,000 | Log, whole numbers |
| Features sampled per tree | `feature_fraction` | 0.3 to 0.8 | Linear |
| Rows sampled per tree | `bagging_fraction` | 0.6 to 0.9 | Linear |
| L1 penalty | `lambda_l1` | 0.001 to 10 | Log |
| L2 penalty | `lambda_l2` | 0.001 to 10 | Log |

**Held fixed:** `objective = tweedie`; `learning_rate = 0.05`; `bagging_freq = 1`, which LightGBM needs for row sampling to take effect; missing values with the defaults (`use_missing = true`, `zero_as_missing = false`).

### B.3 XGBoost Tweedie

| Setting | Parameter | Range | Scale |
| --- | --- | --- | --- |
| Tweedie power | `tweedie_variance_power` | 1.1 to 1.5 | Linear |
| Leaves per tree | `max_leaves` | 31 to 255, and no more than 2^`max_depth` | Log, whole numbers |
| Maximum tree depth | `max_depth` | 6 to 12 | Linear, whole numbers |
| Minimum weight per leaf | `min_child_weight` | 0.01 to 100 | Log |
| Features sampled per tree | `colsample_bytree` | 0.3 to 0.8 | Linear |
| Rows sampled per tree | `subsample` | 0.6 to 0.9 | Linear |
| L1 penalty | `reg_alpha` | 0.001 to 10 | Log |
| L2 penalty | `reg_lambda` | 0.001 to 10 | Log |

**Held fixed:** `objective = reg:tweedie`; `tree_method = hist`; `grow_policy = lossguide`, so trees grow leaf by leaf like LightGBM; `learning_rate = 0.05`; `missing = NaN`.

**Why `min_child_weight` has its own range:** it limits the sum of the loss curvature (hessian) in a leaf, not the number of rows. With a Tweedie loss that sum depends on the predictions, so it cannot be copied from LightGBM's row count and is searched on a wide log scale instead.

### B.4 CatBoost Tweedie

| Setting | Parameter | Range | Scale |
| --- | --- | --- | --- |
| Tweedie power | `variance_power`, set in `loss_function = "Tweedie:variance_power=..."` | 1.1 to 1.5 | Linear |
| Tree depth | `depth` | 6 to 10 | Linear, whole numbers |
| L2 penalty | `l2_leaf_reg` | 0.001 to 10 | Log |
| Features sampled per split | `rsm` | 0.3 to 0.8 | Linear |
| Rows sampled per tree | `subsample` | 0.6 to 0.9 | Linear |

**Held fixed:** `grow_policy = SymmetricTree`; `bootstrap_type = Bernoulli`, so that `subsample` applies; `learning_rate = 0.05`; `nan_mode = Min`, the default.

**Not available for CatBoost:**
* **L1 penalty:** CatBoost has no L1 setting.
* **Minimum rows per leaf:** `min_data_in_leaf` works only with depthwise or leaf-wise growth, not with symmetric trees.
* **Feature sampling on GPU:** `rsm` works on CPU only, so if CatBoost runs on GPU this setting is left out of its search.

### B.5 Average of LightGBM and XGBoost
* **No search of its own,** and it uses no tuning budget. It is rebuilt from the tuned LightGBM and XGBoost models.
* **Blend weight:** equal by default. Another weight is used only if it is chosen on c25–c26 and confirmed on c27–c28, as set out in section 4.4.

### B.6 Hurdle model
The two stages share one budget, the same as a single model's, so the hurdle model is not tuned more than the other approaches.

| | Stage 1: probability of writing | Stage 2: NBRx when writing |
| --- | --- | --- |
| Model | LightGBM classifier, `objective = binary` | LightGBM count model, `objective = tweedie` |
| Training rows | All HCP-months; target = 1 if the HCP writes any NBRx in the month | Only HCP-months with at least one NBRx, about 1.8% of rows |
| Tuning target on c23–c24 | Binary log loss | Poisson deviance on HCP-months with at least one NBRx |
| Settings searched | `num_leaves`, `max_depth`, `min_data_in_leaf`, `feature_fraction`, `bagging_fraction`, `lambda_l1`, `lambda_l2`, with the LightGBM ranges in B.2 | The same settings, plus `tweedie_variance_power` (1.1 to 1.5); `min_data_in_leaf` searched from 20 to 500, because this stage trains on far fewer rows |
| Held fixed | `is_unbalance = false`, so Stage 1 returns true probabilities for the multiplication | `bagging_freq = 1` |

**Final check:** the combined forecast, probability of writing × NBRx when writing, is scored with Poisson deviance on c23–c24, the same target as every other approach.

## Appendix C. Glossary

| Term | Meaning |
| --- | --- |
| NBRx | New-to-brand prescription of Kerendia |
| Existing writer / non-writer | An HCP who has / has not previously written Kerendia |
| Gradient-boosted trees | A model built from many small decision trees, each correcting the errors of the ones before it |
| Tweedie loss | A training objective built for counts with many zeros and a long tail of high values |
| Hurdle model | A two-stage model: first *whether* the HCP writes, then *how much* when they do |
| SHAP | A method that gives each feature's exact contribution to each prediction |
| Poisson deviance | A measure of how well forecast counts fit actual counts; lower is better |
| Forecast / actual | Forecast total NBRx divided by the actual total; 1.00 is perfect |
| Top-K capture | The NBRx (or new writers) found among the K highest-ranked HCPs |
| Top-5% overlap | The share of the baseline's top 5% that a challenger also ranks in its top 5% |
| Noise band | About 2 × the square root of a count; differences smaller than this are indistinguishable from chance |
| Early stopping | Stopping training when results on held-out months stop improving, to avoid over-fitting |