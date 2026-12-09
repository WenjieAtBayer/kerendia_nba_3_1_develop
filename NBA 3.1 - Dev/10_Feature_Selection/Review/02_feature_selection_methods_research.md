# NBA 3.1 Feature Selection: Research on Alternative Methods and Their Settings

*Written: 9 December 2026. Research only: nothing was run. Follows `01_feature_selection_review_and_new_methods.md` in this folder.*

---

## 1. Short summary

* **Our current method** = LightGBM Tweedie, mean absolute SHAP, a noise bar from the best of 500 shuffled features, and a vote over 5 doctor groups (or one model with tiers). It answers one question: "is this feature stronger than the luckiest noise feature?"
* **The research points to five other families**, each answering a different question:
  1. **Better noise tests**: repeat the shadow test many times and count wins (Boruta-SHAP), or shuffle the target instead of the features (null importance).
  2. **Stability selection**: how often is a feature picked when the doctors change?
  3. **Redundancy-aware selection**: treat near-copies as one family (clustering, mRMR).
  4. **Performance-based selection**: does the model get worse without the feature on later months (permutation), and how many features do we need (step-down elimination)?
  5. **A different model as a screen**: a sparse Tweedie regression (L1 / elastic net).
* **Recommendation:** 4 notebooks on the shared 10% sample, each covering one or two families (section 5), with a small grid of settings each. Expected runtime 1-2.5 hours per notebook on the current r6id.32xlarge job cluster (my estimates).
* **Why this mix:** the literature agrees that one SHAP ranking is not reliable when features are correlated. Recent work shows that under strong correlation no ranking can be faithful, stable and complete at the same time ([The Attribution Impossibility: No Feature Ranking Is Faithful, Stable, and Complete Under Collinearity](https://arxiv.org/abs/2605.21492?utm_source=openai)). Our 11,000 candidates are full of near-copies, so methods that repeat, group or measure loss of accuracy are the natural next step.

---

## 2. What our data needs from any method

These rules come from our own setup (file 01). Every method below must follow them.

* **Resample doctors, not rows.** Each doctor has up to 24 months. Any split, half-sample or bootstrap takes whole doctors. This is also the standard advice for stability selection on repeated measures: draw half of the clusters and keep all their rows ([Stability selection](https://stat.ethz.ch/Manuscripts/buhlmann/stabilityselection.pdf?utm_source=openai#page=1)).
* **Shuffle the target by doctor.** When a method shuffles NBRx (null importance), it should move whole doctor histories between doctors, so the month-to-month pattern stays.
* **Selection never sees c25-c26.** Selection uses c1-c24; methods that need later months use c23-c24 as their check. c25-c26 only score the final lists; c27-c28 stay untouched.
* **Same model settings** as 03c / 03d: learning rate 0.05, 63 leaves, depth 7, at least 100 rows per leaf, 80% rows, 50% features, L1 / L2 1.0, Tweedie 1.3, seed 42 (unless a method varies one of them on purpose).
* **The target is rare.** About 98% of doctor-months have no NBRx. In a 10% sample there are only about 380 new writers in c25-c26, so all methods need repeats and confidence ranges.

---

## 3. Method families: what they do, settings, cost

Runtime basis (my estimate): a 10% sample over 24 months is about 707,000 rows x 11,600 columns. Measured runs suggest one early-stopped LightGBM fit takes about 2-4 minutes on 64 threads at that size, and about 1-1.5 minutes on half of it.

### 3.1 Boruta-SHAP (repeated shadow test with a significance test)

**What it is.** Boruta compares each real feature with shuffled "shadow" features, counts a "hit" when the feature beats the shadow cut in a round, and after many rounds keeps or rejects features with a binomial test on the hits ([Boruta vignette](https://github.com/cran/Boruta/blob/master/vignettes/inahurry.Rnw?utm_source=openai)). BorutaPy lets the cut be a percentile of the shadow importances instead of the maximum ([boruta_py source](https://github.com/scikit-learn-contrib/boruta_py/blob/master/boruta/boruta_py.py?utm_source=openai)). BorutaShap does the same with SHAP importance, a percentile cut and a binomial test, with `n_trials` and `pvalue` as settings ([BorutaShap source](https://github.com/Ekeany/Boruta-Shap/blob/master/src/BorutaShap.py?utm_source=openai)).

**How it differs from ours.** We do one round per doctor group (5 rounds) with one fixed set of 500 shadows and the maximum as the bar. Boruta draws new shadows every round, uses many rounds, and decides with a test, so the result does not hang on one lucky shadow set. This fixes the problem we saw when adding 68 features moved Strong from 261 to 418.

**Settings to test**
* Shadow cut: maximum (= today), 99th, 95th percentile.
* Rounds: 30 (first try), 50 if many features are still undecided.
* Shadows per round: 500 new random shadows (cheaper) vs one shadow per candidate (classic Boruta, doubles the columns).
* Test: binomial, p = 0.05, with and without a Bonferroni correction for 11,000 features.
* Each round on a random 80% of doctors (new doctors every round); SHAP on the other 20%, training months only.
* Speed-up: drop rejected features after each round, so later rounds get faster.

**Needs.** The 03c loader and shadow code, a loop, a hit table.

**Expected runtime.** 30 rounds x 2-3 min, falling as features are rejected: about 45-75 minutes. Classic Boruta (one shadow per feature): about twice that.

**Watch-out.** With 11,000 features and rare NBRx, strict settings (maximum cut + Bonferroni) will again keep very few. The percentile cut is the main setting to relax ([Feature selection via the Boruta algorithm](https://pibieta.github.io/imbalanced_learning/notebooks/Feature%20selection%20methods.html?utm_source=openai)).

### 3.2 Null importance (shuffle the target, not the features)

**What it is.** The PIMP approach (Altmann et al.) shuffles the target, retrains the model many times and compares each feature's real importance with its own importance under the shuffled target. That gives a p-value per feature ([Utilizing stability criteria in choosing feature selection methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9787628/pdf/?utm_source=openai#page=4)). A well-known Kaggle version is "Feature Selection with Null Importances" ([Home Credit Default Risk kernels](https://www.kaggle.com/c/home-credit-default-risk/kernels?competitionId=9120&group=everyone&pageSize=20&sortBy=voteCount&utm_source=openai)).

**How it differs from ours.** Shadows give one shared bar for all features. Null importance gives each feature its own bar, which matters because features with many distinct values (counts, days since) can look important by chance more easily than flags. It is also the only method here that gives a real p-value per feature, so we can control the share of false picks (for example Benjamini-Hochberg at 5% or 10%).

**Settings to test**
* Null fits: 50 (first try), 100 if p-values near the cut are unstable.
* Shuffle: whole doctor histories between doctors, within writer group (so the writer / non-writer mix stays).
* Fixed number of trees in the null fits (for example the tree count of the real fit) to save time.
* Importance: mean absolute SHAP on held-out doctors (same as today) and LightGBM gain (cheaper).
* Score: empirical p-value, then Benjamini-Hochberg at 5% and 10%; also the ratio of real importance to the 75th / 95th percentile of its null.

**Needs.** One real fit and a loop of null fits; storage of 50-100 importance vectors (small).

**Expected runtime.** 50 fits x 2-3 min: about 1.5-2.5 hours. With gain instead of SHAP and fixed trees: about 1-1.5 hours.

### 3.3 Stability selection (complementary pairs)

**What it is.** Repeat a selection on many random halves of the data and keep features chosen in a high share of the runs ([Stability selection](https://stat.ethz.ch/Manuscripts/buhlmann/stabilityselection.pdf?utm_source=openai#page=1)). The complementary-pairs version splits the data into two halves each time, fits both, and gives tighter error bounds ([Variable selection with error control: Another look at Stability Selection](https://arxiv.org/abs/1105.5578?utm_source=openai)). Common defaults: half samples, about 50 pairs (or 100 subsamples), and a keep threshold between 0.6 and 0.9 ([stabs package](https://stat.ethz.ch/CRAN/web/packages/stabs/stabs.pdf?utm_source=openai#page=17)). It has also been used with gradient boosting ([Stability selection for component-wise gradient boosting in multiple dimensions](https://arxiv.org/abs/1611.10171?utm_source=openai)).

**How it differs from ours.** We use 5 fixed groups and one seed. Stability selection uses many random halves and gives every feature a selection share between 0 and 1. That share is a ranking with a confidence for every list size, which speaks directly to the 1,500 question.

**Error control (useful for the 1,500 discussion).** The original paper bounds the expected number of wrong picks by q² / ((2 x threshold - 1) x p), where q = features picked per run and p = candidates. Example with our sizes: q = 500, p = 11,111, threshold 0.9 gives at most about 28 wrong picks; threshold 0.75 gives about 45. The bound assumes conditions that SHAP top-K picking does not strictly meet, so treat it as a guide ([Stability selection - Using stabs](https://www.stat.ethz.ch/CRAN/web/packages/stabs/vignettes/Using_stabs.html?utm_source=openai)).

**Settings to test**
* Pairs: 25 (50 fits) first; 50 if shares near the threshold are noisy.
* Split: half of the doctors, stratified by writer group.
* Pick rule per fit: top q by SHAP, with q = 250, 500 and 1,000 (one run gives all three).
* Keep threshold: 0.6, 0.75, 0.9.
* Vary `feature_fraction` (0.3 / 0.5 / 0.8) and the seed across fits. Gradient boosting tends to give credit to whichever correlated feature it splits on first; changing these settings and averaging is the recommended fix ([First-Mover Bias in Gradient Boosting Explanations](https://arxiv.org/abs/2603.22346?utm_source=openai)).

**Needs.** A loop; a table of picks per fit.

**Expected runtime.** 50 fits on half of the 10% sample at about 1-1.5 min: about 60-90 minutes.

### 3.4 Redundancy-aware selection: correlation families

**What it is.** Cluster features by Spearman correlation (distance = 1 - |rho|), cut the tree at a chosen height, and treat each cluster as one unit. Then measure importance per cluster, or keep one feature per cluster. This is the approach in the scikit-learn guide for correlated features, which also warns that single-feature permutation can make every member of a correlated group look unimportant ([Permutation Importance with Multicollinear or Correlated Features](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html)). The same guide says the cut height is chosen by looking at the tree, not by a universal value.

**How it differs from ours.** Our clean-up removes only near-exact copies (rho 0.95 or more). Families at a lower level (0.7-0.9) still split credit, which is why so many features sit just under the noise bar. Grouping selects data signals ("Kerendia claim volume", "SGLT2 share") instead of single columns.

**Settings to test**
* Cut levels: |rho| 0.9, 0.8, 0.7.
* Linkage: average (robust); Ward as a check.
* Correlation on a 50,000-row sample of training rows, stratified by writer group.
* Family importance: sum of absolute SHAP of the members per row, then the mean; compare with shadow families made the same way (shuffle all members with the same row order).
* Inside each passing family: keep the 1, 2 or 3 strongest members.

**Needs.** Correlation and clustering code (Sehar's numba statistics can be reused); one model with SHAP.

**Expected runtime.** Correlation matrix for 11,000 features on 50,000 rows plus clustering: about 15-30 minutes; one model + SHAP: about 10 minutes.

### 3.5 Redundancy-aware selection: mRMR

**What it is.** mRMR (minimum redundancy, maximum relevance) picks features one by one: each step takes the feature with the best balance of "strong link to the target" and "weak link to features already picked". Uber tested eight variants for its marketing platform and put the simplest fast one (F-statistic for relevance, correlation for redundancy, "FCQ") into production ([Maximum Relevance and Minimum Redundancy Feature Selection Methods for a Marketing Machine Learning Platform](https://arxiv.org/abs/1908.05376)). The `mrmr_selection` package implements it, including a Spark interface ([smazzanti/mrmr](https://github.com/smazzanti/mrmr)).

**How it differs from ours.** It needs no model, so it is very fast, and its order directly gives a list of any size (K = 500, 1,000, 1,500). It is a good independent check: if a model-free method reaches the same test results with a list of 500, the 1,500 target is hard to defend.

**Settings to test**
* Relevance: F-statistic (Uber's choice) and weighted Spearman with NBRx (as in our clean-up).
* Redundancy: absolute Spearman correlation.
* K: 250, 500, 1,000, 1,500 (one run).
* Run on all doctors together, and separately for writers / non-writers, then merge.

**Expected runtime.** About 10-20 minutes (my estimate).

**Watch-out.** It looks at features one at a time against the target, so it misses features that only help in combination. Our Iteration 2 story showed this is common here (SHAP top 1,000 vs correlation top 1,000: only 86 in common). Use it as a comparator, not the final method.

### 3.6 Permutation importance on later months

**What it is.** Train on past months, then on later months shuffle one feature (or one family) at a time and measure how much the score drops. Because it is defined on held-out data with any scoring function, it can use a business measure such as top-10% capture ([Interpretable Machine Learning](https://originalstatic.aminer.cn/misc/pdf/Molnar-interpretable-machine-learning_compressed.pdf?utm_source=openai#page=165)). For time-ordered data it should be measured on later months only ([Feature Importance Explanations for Temporal Black-Box Models](https://cdn.aaai.org/ojs/20810/20810-13-24823-1-2-20220628.pdf?utm_source=openai#page=4)).

**How it differs from ours.** SHAP measures how much a feature moves predictions. Permutation measures whether the model gets worse without it, on months it has not seen, in the measure the business uses. SHAP should be used for explanation rather than as the only selector, and LightGBM gain should not be the final criterion either ([Interpretable Machine Learning](https://originalstatic.aminer.cn/misc/pdf/Molnar-interpretable-machine-learning_compressed.pdf?utm_source=openai#page=165), [lgb.importance](https://lightgbm.readthedocs.io/en/stable/R/reference/lgb.importance.html?utm_source=openai)).

**Pitfalls.** Shuffling one of several correlated features underestimates it, so run it on families as well ([Permutation Importance with Multicollinear or Correlated Features](https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html)). Unrestricted shuffling can also create impossible combinations of values ([Unrestricted Permutation forces Extrapolation](https://link.springer.com/content/pdf/10.1007/s11222-021-10057-z.pdf?utm_source=openai#page=1)).

**Settings to test**
* Train c1-c22, score c23-c24 (about 59,000 rows in a 10% sample).
* Scores: Poisson deviance; new-writer capture at top 10% and 20%; NBRx capture at top 10%.
* Repeats: 3 shuffles per feature (5 for the final shortlist).
* Scope: top 3,000 by SHAP (rest scored as 0); and all families from 3.4.
* Variant "drop and refit" (leave one family out and retrain) for about 50-100 data-source families only, since it needs one fit per family.

**Expected runtime.** One shuffled scoring of 59,000 rows is well under a second: 3,000 x 3 is about 30-60 minutes. Drop and refit for 80 families x 2-3 min: about 3-4 hours, so only for a short family list.

### 3.7 Step-down elimination with a performance curve (SHAP-RFE)

**What it is.** Train, drop the weakest share of features, retrain, and repeat while recording the score; then choose the smallest list within one standard error of the best score. Common settings: drop 10-20% per round on large feature sets, a minimum list size, group-aware checks, early stopping inside each fit ([RFECV](https://scikit-learn.org/stable/modules/generated/sklearn.feature_selection.RFECV.html?utm_source=openai)). Packages such as shap-hypetune combine SHAP-based elimination with gradient boosting ([shap-hypetune](https://github.com/cerlymarco/shap-hypetune?utm_source=openai)).

**How it differs from ours.** It decides the list size from accuracy, not from a noise rule. It is the most direct test of "1,500 vs 250-450".

**Settings to test**
* Start: top 4,000 by SHAP.
* Steps: drop 20% per round down to 500, then 10% down to 50.
* Check: c23-c24 (time) and one held-out doctor group; 3 seeds.
* Ranking inside each round: SHAP of that round's model (re-ranked each time).
* Choice: smallest size within 1 standard error of the best, on deviance and on new-writer capture at top 10%.

**Expected runtime.** About 25 rounds (faster as lists shrink) x 3 seeds: about 1.5-2 hours.

### 3.8 A different model as a screen: sparse Tweedie regression

**What it is.** An L1 or elastic-net Poisson / Tweedie regression keeps only features with non-zero weights. It is often suggested as a fast screen before a boosted model.

**How it differs from ours.** A completely different model, so agreement with LightGBM is strong evidence and disagreement shows features that only matter through interactions.

**Settings to test**
* Tweedie power 1.3, log link; features standardised (log1p for counts first).
* Penalty path of about 20 strengths, chosen by doctor-grouped check on c1-c24.
* Elastic-net mix 1.0 (pure L1) and 0.5.
* Python package `glum` supports Tweedie with elastic net (my knowledge; not checked on our cluster).

**Expected runtime.** About 30-60 minutes; memory about 30 GB for the dense table (my estimate).

**Watch-out.** Linear on the log scale; misses thresholds and interactions. Comparator only.

### 3.9 Considered but not recommended now

* **Model-X knockoffs** give formal control of false discoveries with correlated features ([Panning for Gold: Model-X Knockoffs](https://academic.oup.com/jrsssb/article/80/3/551/7048447?utm_source=openai)). But building valid knockoffs for 11,000 strongly correlated, skewed, zero-heavy features is costly and hard ([Can linear algebra create perfect knockoffs?](https://arxiv.org/abs/2502.02148?utm_source=openai)). Group knockoffs on the families from 3.4 could be a later step.
* **Conditional permutation importance** is better in theory for correlated features, but depends on a good model of each feature given the others, which is hard at our size ([Conditional feature importance for mixed data](https://link.springer.com/article/10.1007/s10182-023-00477-9?utm_source=openai)).
* **Gain or split counts only**: cheap, but tied to the training loss and biased toward features with many values ([lgb.importance](https://lightgbm.readthedocs.io/en/stable/R/reference/lgb.importance.html?utm_source=openai)). Kept only as a speed-up inside 3.2.

---

## 4. Side-by-side

* **Current (shadow, 3 of 5):** "stronger than the luckiest noise?" Strict; size moves with the shadow set; 74 min on all doctors, 5 months.
* **Boruta-SHAP:** "stronger than noise, again and again?" Fixes the lucky-shadow problem; 45-75 min.
* **Null importance:** "stronger than this feature under a shuffled target?" Per-feature p-values and false-pick control; 1-2.5 h.
* **Stability selection:** "picked again when the doctors change?" Share per feature, error guide; 60-90 min.
* **Correlation families:** "does the data signal matter?" Fixes split credit; 30-40 min.
* **mRMR:** "strong and not redundant, without a model?" Fast independent check; 10-20 min.
* **Permutation on later months:** "does the model get worse without it?" Business measure; 30-60 min.
* **Step-down elimination:** "how many features do we need?" Decides the size; 1.5-2 h.
* **Sparse Tweedie regression:** "does a simple model agree?" Comparator; 30-60 min.

---

## 5. Proposed 4 notebooks

All read the same saved 10% sample, candidate list, doctor groups and shadows (file 01, section 6), and write the same output files: `ranking.csv` (feature, score, selected yes / no for each setting), `run_summary.json`, `memory.csv`.

### Notebook 1: Better noise test
* Boruta-SHAP (3.1): cuts maximum / 99th / 95th; 30 rounds; binomial p 0.05 with and without Bonferroni.
* Null importance (3.2): 50 doctor-shuffled fits; Benjamini-Hochberg at 5% and 10%.
* Expected: about 2.5-3.5 hours together; can be split in two jobs.

### Notebook 2: Stability selection
* Complementary pairs (3.3): 25 pairs; q = 250 / 500 / 1,000; thresholds 0.6 / 0.75 / 0.9; `feature_fraction` 0.3 / 0.5 / 0.8 mixed across fits.
* Reports the selection share per feature and the error guide per setting.
* Expected: about 60-90 minutes.

### Notebook 3: Redundancy-aware
* Correlation families (3.4) at |rho| 0.9 / 0.8 / 0.7, family SHAP vs shadow families, 1-3 members per family.
* mRMR (3.5) with K = 250 / 500 / 1,000 / 1,500 as a model-free comparator.
* Also saves the family table for notebook 4.
* Expected: about 45-60 minutes.

### Notebook 4: Performance-based size
* Permutation on c23-c24 (3.6) for the top 3,000 and for all families from notebook 3.
* Step-down elimination (3.7) with the 1-standard-error rule, 3 seeds.
* Optional: sparse Tweedie regression (3.8) as a comparator.
* Expected: about 2-2.5 hours (plus about 1 hour if 3.8 is added).

### Baseline
* The current 03c rule (5 groups, 3 of 5) and the 03d tiers, run on the same 10% sample.

---

## 6. How each list is judged (summary of file 01, section 6)

* For every method and setting: its own list, plus fixed sizes 100 / 250 / 500 / 1,000 / 1,500 from its ranking.
* Same final LightGBM Tweedie model on the 10% sample (c1-c24), scored on c25-c26, 3 seeds.
* Measures: Poisson deviance; NBRx and new-writer capture at top 5% / 10% / 20%; the same split by writers and non-writers.
* Stability: top-K overlap between seeds and between methods; overlap with the 12-month 251 and the Iteration 3 top 1,500. Recent work recommends reporting this kind of overlap rather than one ranking ([Statistical Significance of Feature Importance Rankings](https://arxiv.org/abs/2401.15800?utm_source=openai)).
* Cost: run time and peak memory on the same machine.
* A method that wins on 10% is rerun once on all doctors before any change to the production list.

---

## 7. Open questions

1. **Which notebooks first?** My order would be 2 (stability) and 3 (families) first, since they are cheap and answer the 1,500 question most directly; then 4; then 1.
2. **Target shuffle for null importance:** shuffle whole doctor histories within writer group (my proposal), or across all doctors?
3. **Error budget:** what number of wrong picks is acceptable in the final list (for example 5% or 10% of the list)? This sets the thresholds in notebooks 1 and 2.
4. **Business measure for permutation and step-down:** new-writer capture at top 10% or top 20%, or NBRx capture? The choice changes which features win.
5. **Families as the final unit?** If notebook 3 works, should the final list be "families + 1-3 members each" instead of single features?
6. **Sparse Tweedie regression:** worth the extra hour as a comparator, and is `glum` allowed on the job cluster?
7. **Sample details from file 01** (24 vs 12 months, stratification, candidate source, Tweedie power) still apply and must be decided before building the shared sample.
