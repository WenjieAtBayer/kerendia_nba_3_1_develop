# Kerendia NBA 3.1: Model-Based Feature Selection - Client Walkthrough

## 1. Where this step sits

The NBA 3.1 model predicts how many **new-to-brand Kerendia prescriptions (NBRx)** a doctor (HCP) will write in the coming months.

Feature selection runs in two stages:

| Stage | What it does | Result |
| --- | --- | --- |
| 1. Statistical clean-up | Removes features that cannot help any model: constant or near-constant features, features with a very low fill rate (a real value in fewer than 1% of rows), and near-copies (rank correlation of 0.95 or more with a stronger feature) | About 17,400 features reduced to about **11,000 candidates** |
| 2. Model-based selection (this document) | Trains a model on all candidates and keeps only the features whose signal is clearly stronger than random noise on doctors the model has never seen | A short, stable list of features |

The statistical clean-up looks at each feature on its own. The model-based step looks at what each feature adds **when all features compete together**, which is how the final model will use them.

---

## 2. Model used: LightGBM

LightGBM is a gradient-boosted decision tree model. It builds many small decision trees one after another; each new tree corrects the errors of the trees before it.

Why it fits this problem:

* **Scales to many features.** It handles about 11,000 features and millions of doctor-month rows in one model.
* **Captures non-linear effects and interactions** (for example, a call frequency that only matters for doctors who already treat many CKD patients) without them having to be specified by hand.
* **Robust to the data as it is.** It needs no scaling and copes with skewed counts and missing values.
* **Exact feature contributions.** It supports exact SHAP values (TreeSHAP), which measure how much each feature moves each prediction.

Settings were fixed and kept the same across all models so that results are comparable. They were chosen to avoid over-fitting: a moderate learning rate (0.05), small trees (63 leaves, depth 7, at least 100 rows per leaf), 80% of rows and 50% of features sampled per tree, and L1 / L2 penalties. The number of trees is set by **early stopping** on held-out doctors: training stops when the error on unseen doctors stops improving.

---

## 3. How the selection works

1. **Add noise features ("shadows").** 500 real features are copied and their values shuffled across rows. Each shadow keeps the same distribution (same spread, same share of zeros) as the original but has no link to NBRx. Shadows show how important a feature can look **by pure chance**.
2. **Split the doctors into 5 groups.** All months of a doctor stay in the same group, so the model can never recognise a doctor it has already seen.
3. **Train 5 models.** Each model trains on 4 groups and is checked on the fifth. Every doctor is used for checking exactly once.
4. **Measure importance with SHAP on unseen doctors.** For each model, importance is the mean absolute SHAP value on a random sample of held-out rows. A feature the model never uses scores 0.
5. **Compare with the noise bar.** In each model the bar is the **highest** importance of any of the 500 shadows, so a real feature has to beat the luckiest noise feature, not the average one.
6. **Stability vote.** A feature is kept if it beats the noise bar in **at least 3 of the 5 models**. One model on its own can pass a feature by luck; a majority across five independent groups of doctors cannot.
7. **Rank and confirm.** Kept features are ranked by mean absolute SHAP across the 5 models. A final model is trained on the selected features and scored on later months (c25-c26) that were never used during selection.

---

## 4. Feature tiers: Strong, Moderate and Weak

Each feature is placed in one of **three tiers** by how clearly its importance stands above the shadow (noise) features from Section 3. The tiers come from one LightGBM Tweedie model trained on all candidates, with importance (mean absolute SHAP) measured on the test months c25-c26.

Two noise thresholds are used: the **noise bar** (the highest-scoring shadow) and the **P99** (the 99th percentile of shadows, slightly easier). To make sure a result is not luck, doctors are resampled 200 times; each time, importance and both thresholds are recomputed.

| Tier | Rule | Meaning |
| --- | --- | --- |
| **Strong** | Beats the noise bar in both c25 and c26, and in at least 95% of resamples | Clearly above the best noise, in both months |
| **Moderate** | Not Strong, but beats the P99 in at least 95% of resamples | Reliably above almost all noise |
| **Weak** | All other features | Not reliably above noise |

Every feature faces the same thresholds, including features kept for business reasons. Note that c25-c26 are new months for doctors the model has already seen, so a doctor's own history can look slightly stronger than it would for a brand-new doctor.

---

## 5. Loss functions tried: Poisson and Tweedie

The **loss function** is what the model minimises while it trains. Because NBRx is a count (0, 1, 2, ...), two count-friendly losses were tested, with everything else kept the same:

| Loss | Assumption about the target | Variance grows with the mean as |
| --- | --- | --- |
| Poisson | Counts; zeros arise naturally at low rates | mean (power 1) |
| Tweedie | Counts with a large spike at zero and a long right tail | mean to the power p, with 1 < p < 2 |

The Tweedie power p was tuned on held-out doctors between 1.1 and 1.5.

**Result: Tweedie performed better.**

| Comparison | Poisson | Tweedie |
| --- | --- | --- |
| Mean validation deviance on held-out doctors (5 models, lower is better) | 0.1002 | **0.0933** (lower in every one of the 5 models) |
| Test deviance on months c25-c26 (lower is better) | 0.1273 | **0.1219** |
| Trees needed before early stopping | 140 to 199 | 75 to 102 |
| Share of new writers found in the top 10% / 20% of the ranked list | 30.01% / 57.84% | 30.06% / 58.68% |

Tweedie fits better on unseen doctors, converges with fewer trees, separates the low end of the list slightly better, and at least matches Poisson on finding new writers. Tweedie was therefore used for selection.

---

## 6. How performance was measured (and why not MAE, RMSE or R²)

We checked this point explicitly. The selection and the final test were scored with **Poisson deviance**, not with MAE, RMSE or R². Those three metrics were **not** used in this step.

**Poisson deviance** compares each predicted count with the actual count on the scale that suits count data. For one row with actual count y and prediction μ it is 2 x [y x ln(y / μ) - (y - μ)] (the first term is 0 when y = 0); the reported value is the average over rows.

* It is the natural measure for counts, so it matches what the model is trying to predict.
* A missed prescription for a doctor predicted near zero counts more than the same miss for a doctor predicted to write many, which matches the business question of separating likely writers from the rest.
* The same metric can score both the Poisson and the Tweedie models, so the comparison is fair.

Why the other metrics are less suitable here:

| Metric | What it measures | Limitation on this data |
| --- | --- | --- |
| MAE (mean absolute error) | Average size of the error | When almost all rows are 0, predicting 0 for everyone already gives a very small MAE, so it barely rewards finding the doctors who do write |
| RMSE (root mean squared error) | Error with large misses weighted more | Dominated by a few high-volume prescribers; says little about the many low-volume doctors |
| R² (share of variance explained) | How much of the spread the model explains | Often looks low on rare-event counts even for a model that ranks doctors well, so it is easy to misread |

For the business use (ranking doctors), the deviance results are backed by **capture** metrics: the share of NBRx and of new writers found in the top 5%, 10% and 20% of the ranked list (Section 5).

MAE, RMSE and R² can be added to the test report as supporting measures if the client wants them.

---

## 7. Why Tweedie helps on zero-heavy data

The target is extremely zero-heavy: only about **1.8% of doctor-month rows have any NBRx** (about 98% are 0), and among the rest a small number of doctors write many prescriptions.

* **It is built for a spike at zero plus a long tail.** A Tweedie distribution with power between 1 and 2 is a compound Poisson-Gamma: the number of "events" is Poisson (often 0), and each event has a size. That shape matches "most doctors write nothing; a few write a lot".
* **It handles the spread of high prescribers.** With Poisson, the variance equals the mean. Counts like NBRx, where a few doctors write far more than the rest, usually vary more than that (over-dispersion). Tweedie lets the variance grow faster than the mean, so a few very high prescribers do not pull the model off for everyone else.
* **The zeros still carry signal.** No zero-NBRx rows were removed or down-sampled. Tweedie learns from all of them, which helps it tell "truly unlikely" doctors apart from "not yet, but close".
* **Predictions stay positive and are on a log scale.** Effects combine multiplicatively, which suits prescription counts and makes SHAP contributions comparable across features.
* **More stable importance.** In our runs Tweedie needed fewer trees and gave lower deviance in every model, so the feature importances it produces are a cleaner basis for selection.

---

## 8. Points to keep in mind

* **Near-copies share importance.** The same measure over 1, 3, 6 and 12 months splits the credit, so each version can look weaker than the underlying signal.
* **Importance is not direction.** Mean absolute SHAP shows how much a feature moves predictions, not whether it raises or lowers them.
* **The 5 models are only used to choose features.** The model that goes forward is trained afterwards on the selected features and checked on months never used during selection.
