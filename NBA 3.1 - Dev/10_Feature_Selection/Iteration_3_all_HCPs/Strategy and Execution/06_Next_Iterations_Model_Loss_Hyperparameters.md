# NBA 3.1 Feature Selection: Next Iterations (Model, Loss, Distribution, Hyperparameters)

_Written 2026-12-10. This is guidance from general modelling practice and earlier results in this folder. None of it is a new test result._

## Current setup (baseline for comparison)

- **Notebook:** `03d_fv_nba_3_1_single_model_shap_feature_view`, run as task `single_model_shap_c20_c24_fv_step2` of job 1021609739898059 (full run 203549473985726).
- **Model:** LightGBM, Tweedie objective with power 1.3, one model for all HCPs.
- **Rows:** trained on cohorts c20-c24 (5 cohorts), SHAP measured on the test months c25-c26.
- **Candidates:** 11,264 = 11,049 statistical + 68 from the business-protection CSV + 103 MMIT + 44 step 2 features. 12 race features are blocked.
- **Selection rule:** SHAP importance against 500 shadow features, with Strong / Moderate / Weak / Noise tiers from a 200-sample doctor bootstrap.
- **Main settings:** `learning_rate` 0.05, `num_leaves` 63, `max_depth` 7, `min_child_samples` 100, `feature_fraction` 0.5, `bagging_fraction` 0.8, `lambda_l1` 1.0, `lambda_l2` 1.0, `max_bin` 255.
- **Evaluation:** Poisson deviance on c25-c26, plus NBRx capture and new-writer capture in the top 5%, 10% and 20% of HCPs.

---

## 1. Model choice: XGBoost or CatBoost?

| Option | Recommendation | Why |
| --- | --- | --- |
| LightGBM (current) | Keep as the main model | Fast on about 7.6M rows and 11,000+ features. Exact TreeSHAP already set up. |
| XGBoost | Use as a **cross-check**, not a replacement | Already built in `03e_nba_3_1_single_model_shap_test_months_xgboost`, and it reproduced the 12-month LightGBM model exactly. Keep features that beat the shadow bar in **both** models. This gives a list that depends less on one model's choices. |
| CatBoost | Not for the selection stage | Its strength is categorical features, and almost all features here are numeric. Much slower at this size. Worth trying for the final model only. |

**Iteration idea:** run 03e on the step 2 candidates (same rows, same 12-feature block) and build a consensus list: Strong or Moderate in both LightGBM and XGBoost.

---

## 2. Loss function: keep Poisson deviance?

Two different things:

- **Training objective (Tweedie 1.3):** the right family for NBRx counts that are mostly zero. Gamma or squared-error objectives do not suit this target.
- **Evaluation metric (Poisson deviance):** can be extended. Recommended additions:
  - NBRx capture in the top 5%, 10% and 20% (already in `test_metrics.csv`)
  - new-writer capture in the top 5%, 10% and 20% (already in `test_metrics.csv`)
  - lift or Gini on NBRx, by cohort and by writer group
  - calibration: predicted vs actual NBRx by decile

Business metrics should decide between model variants, because targeting uses the ranking, not the deviance.

**Alternative targets, one iteration each:**

| Option | What it is | When it helps |
| --- | --- | --- |
| Hurdle model | Classifier for P(NBRx > 0), then a count model on rows with NBRx > 0 | If drivers of "prescribes at all" differ from drivers of "how much". Gives two importance lists. |
| Ranking objective (`lambdarank`) | Learns to order HCPs within each cohort | If the final use is a ranked target list. |
| Binary classifier | Any NBRx in the month | Simple, and matches new-writer targeting. |

---

## 3. Poisson or Tweedie?

- Poisson is Tweedie with power 1.0, so it is one point on the same scale.
- Tweedie with power between 1 and 2 handles many zeros and over-dispersion better.
- Earlier results: on the 5-month sample the best Tweedie powers were 1.5 for all HCPs, 1.1 for writers and 1.3 for non-writers. On the 12-month sample the best was 1.3. The one-model Tweedie kept writer NBRx capture at every top share.

**Iteration idea: power sweep 1.0 (Poisson), 1.1, 1.3, 1.5.**
- Deviance is **not comparable across powers**. Choose the winner on the business metrics in section 2.
- Compare the Strong-tier lists between powers. Features that are Strong at every power are the most reliable.

---

## 4. Hyperparameters (L1, L2 and others)

| Parameter | Current | Suggested range | Effect on feature selection |
| --- | --- | --- | --- |
| `lambda_l1` (L1) | 1.0 | 0, 1, 5, 10 | Higher values concentrate importance on fewer features. Too high pushes weaker real signals below the shadow bar. |
| `lambda_l2` (L2) | 1.0 | 1, 5, 10 | Smooths leaf values. SHAP rankings become more stable between runs. |
| `feature_fraction` | 0.5 | 0.3, 0.5 | **Most useful change.** With many correlated features, lower values spread credit across them instead of one feature taking it all. |
| `learning_rate` | 0.05 | 0.02 to 0.03 | More trees, smoother importance. Needs more rounds (MAX_ROUNDS 3,000 with early stopping). |
| `min_child_samples` | 100 | 50, 100, 200 | Lower values let rare features split. Higher values are more stable. Already a widget. |
| `num_leaves` / `max_depth` | 63 / 7 | 31 to 127 / 6 to 8 | Interaction depth. Deeper trees give more credit to interaction features. |
| `min_gain_to_split` | 0 | 0 to 0.1 | Stops very small splits on noise features. |
| `extra_trees` | false | true | Random split points. Reduces overfitting to high-cardinality features. |

- **Tuning approach:** Optuna, fitting on c1-c22 or c20-c22 and validating on c23-c24, as in job 663256284644687. Keep c25-c26 untouched for the final SHAP.
- Shadows get the same settings as real features, so the shadow bar stays a fair comparison under any setting.

---

## 5. Other iterations

| # | Iteration | What it checks |
| --- | --- | --- |
| 1 | **Seed / shadow stability:** 3 to 5 runs with different seeds and shadow draws | Keep features that are Strong in most runs. |
| 2 | **Time stability:** train on earlier cohorts (e.g. c15-c19), test on c20-c21 | Does the ranking hold over time? |
| 3 | **Correlation pruning:** group features with rank correlation of 0.9 or more, keep one per group | Removes near-duplicates such as the same metric over 3, 6 and 12 months. |
| 4 | **Top-N refit curve:** refit on the top 250, 500, 1,000 and 1,500 features | Where does test performance stop improving? Sets the final list size. |
| 5 | **Writers vs non-writers:** compare SHAP importance between the two groups (already in `MEAN_ABS_SHAP_WRITERS` / `_NON_WRITERS`) | Features that matter only for new-writer targeting. |
| 6 | **Step 2 review:** tiers of the 44 new features (`step2_tier_counts.csv`) | Do the denser derived features add value? |
| 7 | **Business-protected review:** tiers of the 203 business-protected features (HF / SGLT2 / T1D + MMIT) | Which protected features still fall below the shadow bar? |
| 8 | **Monotone constraints** on a few business features | Model direction matches business logic, which makes SHAP easier to explain. |

---

## 6. Suggested order

1. **Tweedie power sweep** (1.0 / 1.1 / 1.3 / 1.5), judged on business metrics.
2. **XGBoost consensus check** (03e) on the step 2 candidates.
3. **One regularisation variant:** `feature_fraction` 0.3, `lambda_l1` 5, `lambda_l2` 5.
4. **Seed stability** (3 seeds) on the winning setup.
5. **Correlation pruning and top-N refit curve** to set the final feature list.

Each iteration can reuse the notebook boxes added on 10 Dec 2026: use `OUT_TAG` / `OUT_VERSION` for a separate output folder and `LEARNING_RATE` / `MIN_CHILD_SAMPLES` for model size. Tweedie power is already a box. New boxes would be needed for `lambda_l1`, `lambda_l2` and `feature_fraction`.
