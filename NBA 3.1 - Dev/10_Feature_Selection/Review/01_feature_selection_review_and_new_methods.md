# NBA 3.1 Feature Selection: Review of What We Did, and Methods to Test Next

*Written: 9 December 2026. Read-only review: nothing was run for this file. All numbers are read from the plan files, analysis files and run output files named next to them.*

---

## 1. Short summary

* **One method family so far.** Every model-based run used the same idea: LightGBM Tweedie, mean absolute SHAP, and 500 shuffled "shadow" features as a noise bar. We changed the data (1,000 doctors -> 5% of empty months -> all rows; 5 -> 12 -> 24 months), the speed and the memory, but not the selection idea itself.
* **Few features beat the noise bar.** The strict rule (beat the best shadow in 3 of 5 doctor groups) gives 122 features on 5 months and 251 on 12 months. The one-model 24-month run gives 261 "Strong" and 368 "Moderate". The 1,500 target is only reached by also taking features that do no better than noise.
* **The Iteration 3 model uses the top 1,500** of the 24-month business-protected ranking. Of the top 100 per category, 311 of 749 are in the noise tier (Veeva Link, digital / DTC, rep calls, market access, doctor profile).
* **What worked:** the statistical clean-up (17,384 -> about 11,100 candidates), the doctor-grouped checks, Tweedie over Poisson, one combined model, and the speed fixes (236 -> 74 minutes on 5 months, same results).
* **What failed or was slow:** XGBoost on 24 months (out of memory), the first 5-fold runs (64 minutes lost to text doctor IDs), 24-month runs (3.5 h, about 500 GB), GPU LightGBM (not repeatable).
* **Main open question:** how to set the list size (the "1,500 rule"). The numbers show that the noise bar itself moves a lot (see section 3), so the size question cannot be settled with this method alone.
* **Proposal:** 4 separate notebooks on the same 10% doctor sample, each a different method: (A) stability selection, (B) grouped selection of near-copy families, (C) permutation importance on later months, (D) step-down elimination with a performance curve. Plus the current method as the baseline. All judged with the same final model and the same test months.

---

## 2. Where to find things

* Plan for the full-rows runs: `10_Feature_Selection/Iteration_3_all_HCPs/Strategy and Execution/05_nba_3_1_plan_full_rows_run.md`
* Funnel from 17,384 features to the final lists (5-month, 5% runs): `.../Strategy and Execution/Feature Selection Clean Up Process/feature_funnel_17k_to_final.md`
* 12-month method write-up: `.../Strategy and Execution/05_Feature_Selection_Methodology_12_Month_Cohorts.md`
* Time and cost of the 12 vs 24 month runs (5% runs): `.../Strategy and Execution/Feature Selection Latency Analysis.md`
* XGBoost single-model plan: `.../Strategy and Execution/06_Plan_XGBoost_Single_Model_SHAP_24_Cohorts_c25_c26.md`
* Client walkthrough: `.../Strategy and Execution/07_Client_Walkthrough_Model_Based_Feature_Selection.md`
* Iteration 1 (1,000 doctors): `10_Feature_Selection/Iteration_1_with_1000_HCPs/01_nba_3_0_method_shap_1000_hcps_readiness.md`
* Iteration 2 (10,000 doctors): `10_Feature_Selection/Iteration_2_with_10000_HCPs/00_feature_selection_story.md`
* Per-category runs (Sehar): `10_Feature_Selection/Iteration_3_all_hcps_sehar/feature_selection_by_category_readme.md`
* Top 1,500 used by the Iteration 3 model: `11_HCP_Level_Model/Iteration_3_top1500_24m_bp/Top100_per_category_24m_bp_feature_selection.md`
* Run output files ("FS" below) = `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/feature_selection/`

---

## 3. Iteration by iteration

For each run: **Read in** = taken from a file or notebook. **My reading** = my own conclusion, not written anywhere.

### 3.1 Iteration 1: NBA 3.0 method on 1,000 doctors (24 Nov)

* **Data:** 1,000 doctors picked by a fixed hash of the doctor ID, all 28 months. Training c1-c24 = 24,000 rows with 504 NBRx in 328 rows. Test c25-c26 = 2,000 rows, 68 NBRx. Read in: Iteration 1 readiness file.
* **Method:** 17,238 candidates, 786 constant dropped, 16,452 to the model. One LightGBM Poisson model, 250 trees, 31 leaves, at least 100 rows per leaf, no row or feature sampling, seed 42. SHAP on all training rows. Keep the top 1,000 by mean absolute SHAP. No noise bar.
* **Models compared:** none (one model).
* **Runtime and machine:** 12 minutes, standard serverless notebook (16 GB). Combine took 137 minutes before it.
* **Result:** 2,648 features with any SHAP; 1,000 kept. Train R2 0.979, test R2 0.377 (predicted 31 of 68 NBRx). Top 100-300 stable (median 5-14 splits); ranks 500-1,000 used about twice each.
* **Overlap:** SHAP top 1,000 vs the 1,000 features most correlated with NBRx: only 86 in common. Read in: Iteration 2 story, chapter 2.
* **My reading:** with 504 NBRx the list beyond rank about 300 is close to chance. This is the same problem we still have at rank 450-1,500.

### 3.2 Iteration 2: 10,000 doctors, statistical clean-up only (25 Nov)

* **Data:** 10,000 doctors in three groups with weights: 6,000 who wrote an NBRx in c1-c24 (weight 6.32), 1,000 lapsed writers (6.67), 3,000 never writers (83.38). 10 random training months per doctor (fixed seed) + c25-c26. 100,000 training rows, 12,468 NBRx. Read in: Iteration 2 story, chapters 6-7.
* **Method:** six statistical steps per group (writers / non-writers): constant, near-constant (99.5%), low fill (under 1%), near-copy (Spearman 0.95 or more), then two flags only (no signal vs shuffled target, unstable across two halves of doctors).
* **Runtime:** clean-up 19 minutes (job run 702321318330434); Combine on the sample 73 minutes.
* **Result:** writers 9,212 kept, non-writers 8,403, 10,824 in either. No model-based step was run here; the story lists Boruta, repeated SHAP, permutation importance, step-down elimination and group importance as next options (none was tried later).
* **Overlap with Iteration 1 top 1,000:** writers 742 kept (123 clean, 611 "no signal", 8 unstable), 258 removed as near-copies (their twin is kept).
* **My reading:** the clean-up is sound and cheap. The five methods listed at the end of this file were never tested; this review picks them up again.

### 3.3 Per-category runs on all doctors (Sehar, 27 Nov)

* **Data:** all 294,726 doctors, months c12-c24 (13 months), 3,831,438 rows, weight 1. Read in: per-category readme.
* **Method:** per category (claims, patient events, sales, promotional, static, comorbidity claims) and per group: the same clean-up, then one over-fitted LightGBM Poisson model (500 trees, no hold-out, on purpose), SHAP on every row. Plus a writers-vs-non-writers comparison (AUC-based discrimination). No shadow noise bar.
* **Runtime and machine:** 58-177 minutes per category; r5d / m5d job clusters, 16.4 LTS ML.
* **Result:** full SHAP rankings per category and group, no final cut. 90% of SHAP in the claims category needs about 1,000 features.
* **My reading:** useful for explaining each data source, but the in-sample model and the per-category split mean features never compete across categories. Not a selection method we can compare directly.

### 3.4 Iteration 3, statistical clean-up v2 (30 Nov - 1 Dec)

* **Data:** sample lists `all_hcps_5_train_months` (294,726 doctors, 5 training months each), plus 12 and 24 month lists (nested).
* **Method:** the same four removal rules and two flags as Iteration 2, run on full rows per group, with 442 NBA 3.0 features protected.
* **Runtime:** 5-month clean-up 254 minutes; 24-month clean-up 19.3 hours.
* **Result (5 months):** 17,384 -> writers 9,823, non-writers 9,120, union 11,169. 12 months: 11,114. 24 months: 11,111. Most removals are near-copies (writers 4,948, non-writers 4,416). Read in: funnel file; plan section A1.

### 3.5 Iteration 3, 5-fold shadow test with 5% of empty months (30 Nov - 1 Dec)

* **Data:** only 5% of the months without an NBRx kept, each counted 20 times (`NON_NBRX_SHARE = 0.05`). All-doctors training rows: 5 months about 98,000; 12 months 236,079; 24 months 472,292.
* **Method:** 500 shadows; doctors split into 5 groups; 5 LightGBM models, each checked on the left-out group; SHAP on 10,000 left-out rows per model; keep a feature if it beats the best shadow in at least 3 of 5. Poisson and Tweedie (power 1.1 / 1.3 / 1.5 tried on group 1). Three segments: writers, non-writers, all doctors.
* **Runtime and machine:** Serverless GPU machine used as a 16-core CPU (A10G not used). 12 months 4.5 hours, 24 months 8.6 hours for the three segments. Read in: latency file.
* **Result (Tweedie / Poisson selected, all doctors):** 5 months 198 / 135; 12 months 234 / 171; 24 months 395 / 281. Writers 5 months 105 / 106; non-writers 77 / 144. Tweedie power picked: all doctors 1.5 (12 and 24 months), writers 1.1, non-writers 1.5 / 1.3.
* **Overlap:** all-doctors list vs the writers + non-writers union: 115 of 198 (Tweedie) and 114 of 135 (Poisson) in both. Read in: funnel file, `model_based/comparison/feature_overlap.csv`.
* **What was decided:** one combined model (two models find more new writers at top 10%, +5-8%, but cost 0.5-0.7% of writer NBRx); Tweedie only.
* **My reading:** dropping 95% of empty months shifted the Tweedie power (1.5 won for all doctors here, but was clearly worse on all rows) and likely let more features pass.

### 3.6 Iteration 3, 5-fold shadow test on all rows (2-3 Dec)

* **Data:** every row (`NON_NBRX_SHARE = 1.0`). 5 months: 1,473,630 training rows; 12 months: 3,536,712. Test c25-c26 = 589,452 rows.
* **Method:** same as 3.5, Tweedie only, powers 1.1 and 1.3. Notebook 03b -> 03c (same results, faster).
* **Runtime and machine:** r6id.32xlarge (128 cores, 1 TB) + one i4i.8xlarge helper, 18 LTS ML, Photon off. All doctors on 5 months: 03b 236 min, 03c v1 192 min, 03c v2 74 min (peak 94 GB). 12 months: 73 min, peak 238 GB. Read in: plan sections A4 and 5; 12-month method file.
* **Result:**
  * 5 months: power 1.1; 122 selected; writers 105, non-writers 85.
  * 12 months: power 1.3; 251 selected (119 in 5 of 5 groups, 55 in 4, 77 in 3). Each single group alone passed 199-422 features. Final model on 251 features: test deviance 0.1204 (5 months: 0.1211 with 122).
  * Ranking on 5 months: 56 beat noise in all 5 groups, 172 in 2 of 5, 338 in 1 of 5, about 450 reach a quarter of the bar, 7,787 used at all. Rank 1,500 has about 8% of the bar.
* **Overlap:** 99 of the 122 five-month features are in the twelve-month 251. Only 9 of the 442 NBA 3.0 features pass on 5 months.
* **My reading:** a single group decides 199-422 features, so one model on its own is very noisy at the edge. The 3-of-5 vote fixes this but is strict.

### 3.7 Iteration 3, one model on 24 months, SHAP on c25-c26 (03d family, 3-8 Dec)

* **Method:** one LightGBM Tweedie model (power 1.3 fixed) on all doctors and all training months, trees set by early stopping on 20% of doctors, then refit on all. Exact SHAP on every c25-c26 row. Tiers against 500 shadows with 200 doctor bootstraps: Strong (beats the best shadow in c25 and c26, and in 95% of bootstraps), Moderate (beats the 99th percentile of shadows in 95%), Weak, Noise. Read in: 03d notebook header cell.
* **Runs (read in `run_summary.json` and `test_metrics.csv` under FS `_sample_all_hcps_24_train_months/`):**
  * `model_based_single_24m` (03d): 7,073,424 rows, 11,111 candidates. 340 trees. Strong 261, Moderate 368, Weak 4, Noise 10,478. 5 of 500 shadows are Moderate. 207.5 min, peak 508 GB. Test deviance 0.1193; new writers in top 10% 33.1%, top 20% 61.5%.
  * `model_based_single_24m_bp` (03d_bp, +68 business-protected HF / SGLT2 / T1D features): 11,179 candidates. Strong 418, Moderate 698, Weak 10, Noise 10,053. Of the 100 business features: 2 Strong, 5 Moderate. 198.6 min, 434 GB. Test deviance 0.1193; new writers top 10% 32.9%.
  * `model_based_single_c20_c24_fv` (03d_fv, feature view, only c20-c24, + 103 MMIT): 1,473,630 rows, 11,232 candidates. Strong 312, Moderate 174. MMIT: 10 Strong, 7 Moderate. 68.9 min, 115 GB. Test deviance 0.1204; new writers top 10% 30.2%.
  * `model_based_single_24m_fv`: folder exists but has no `run_summary.json`, so no finished result.
* **Used downstream:** the Iteration 3 model takes the top 1,500 of the 24-month business-protected ranking. In its top 100 per category: 342 Strong, 95 Moderate, 1 Weak, 311 Noise. Read in: Top100 file in `11_HCP_Level_Model/Iteration_3_top1500_24m_bp/`.
* **Overlap 12 vs 24 months:** the file `FS/compare_12m_vs_24m/feature_selection_12m_vs_24m_chosen.csv` has a `CHOSEN_IN` column (Both / one side), but no written count. I did not count it, because this review was read-only.
* **My reading:**
  * Adding 68 features (mostly noise) moved the noise bar from 0.0034 to 0.0021 and Strong from 261 to 418. The shadows are drawn at random from the candidate list, so the "best of 500" bar depends on which features were copied. The list size moves by 60% for a reason that has nothing to do with the signal.
  * The Moderate rule lets 1% of shadows through (5 of 500). The same rate on about 11,000 real features means about 110 Moderate features could be noise.
  * SHAP is measured on c25-c26 for doctors the model trained on, and the final test also uses c25-c26. The test months are therefore not fully clean for a model built on this list.

### 3.8 Iteration 3, XGBoost single model (03e, 3 Dec)

* **Plan:** the same as 03d with XGBoost, 24 months, on r6id.32xlarge.
* **Result:** run 482871909802552 was stopped for lack of memory about 4 minutes into training (peak 537 GB). A memory test showed about 1.5-1.8 TB would be needed. XGBoost was dropped for selection.

---

## 4. What worked, what failed or was slow

### Worked

* Statistical clean-up: removes about a third of the features with simple, explainable rules, and keeps near-copy parents.
* Doctor-grouped splits: all months of a doctor in one group, so a doctor's own history cannot look important by memory.
* Tweedie over Poisson: lower deviance in every group, fewer trees.
* One combined model.
* Speed and memory work on 03b / 03c: compact data types, number-coded doctor IDs, Tweedie only, larger read chunks. Same results every time.
* 03d's built-in checks (reload, additivity, bootstraps).

### Failed or slow

* First full-rows run: old scikit-learn on 16.4 ML (46 minutes lost).
* Text doctor IDs in the group split: about 64 minutes per run until fixed.
* XGBoost on 24 months: out of memory even with 1 TB.
* GPU LightGBM: about 6% of the top 10% changed between runs; only 1.5-2x faster.
* 24-month runs: 3.3-3.5 hours and 430-510 GB each; 24-month clean-up 19.3 hours.
* Loading the data is now the largest cost for small runs (the 5-month 03d_fv run spent about 9 of 69 minutes on modelling).

### Not tried yet

* Repeated runs with different seeds or halves of doctors (stability).
* Selecting near-copy families as a group.
* Importance measured as loss of accuracy (permutation), not as SHAP size.
* A performance curve by list size (how many features are really needed).

---

## 5. Four methods to test on 10% of the doctors

Common basis for all four (details in section 6): the same 10% doctor sample, the same candidates, the same LightGBM settings as 03c / 03d (learning rate 0.05, 63 leaves, depth 7, at least 100 rows per leaf, 80% rows, 50% features, L1 / L2 1.0, Tweedie 1.3, seed 42).

Runtime estimates are mine, scaled from measured runs: one early-stopped fit plus refit took about 44 min on 7.07M rows (03d 24 months) and 6 min on 1.47M rows (03d_fv). A 10% sample over 24 months is about 707,000 rows, so one fit is about 2-4 minutes on 64 threads. They assume the 10% sample is saved once and loaded in minutes.

### Method A: Stability selection (repeated SHAP on random halves)

* **Why:** our biggest problem is that the edge of the list moves with luck (one group: 199-422 features; new shadows: 261 -> 418 Strong). Repeating the fit many times gives each feature a selection probability instead of a yes / no.
* **How:** 30 fits, each on a random half of the doctors with a different seed. Each fit: SHAP on the other half (training months only). Record whether the feature is in the top K (for K = 250, 500, 1,000, 1,500) and whether it beats a shadow bar. Keep features selected in at least 60-70% of fits.
* **What it needs:** the 10% sample; the 03c data loader and shadow code; a loop and one results table.
* **Expected runtime:** about 30 x 2-3 min = 60-90 minutes; under 100 GB memory.
* **How it differs:** many random halves and seeds instead of 5 fixed groups and one seed. Gives a ranking with a confidence for every list size, which speaks directly to the 1,500 question.

### Method B: Grouped selection of near-copy families

* **Why:** near-copies (same measure over 1 / 3 / 6 / 12 months, counts and percentages) split the importance, so each copy looks weak. This was option 5 in step A6 and was never built.
* **How:** group the candidates into families by rank correlation (for example 0.7 or more, hierarchical clustering on a 50,000-row sample). One model; family importance = sum of absolute SHAP of its members per row, then the mean; compare with shadow families built the same way. Keep families that pass; within each, keep the 1-3 strongest members.
* **What it needs:** a correlation step (the numba code in Sehar's core notebook can be reused); a family table; one model with SHAP.
* **Expected runtime:** correlation about 15-30 min; model + SHAP about 10 min; total about 45 min.
* **How it differs:** selects data signals, not single columns. Probably raises the number of features with real signal and gives a cleaner story by data source.

### Method C: Permutation importance on later months

* **Why:** SHAP says how much a feature moves predictions, not whether the model gets worse without it. Iteration 1 showed a train-to-test gap; 03d measures SHAP on months it also tests on.
* **How:** train on c1-c22, then on c23-c24 shuffle one feature (or one family from method B) at a time and measure the increase in Poisson deviance and the drop in new-writer capture at top 10% and 20%. 3 shuffles per feature. Only the top 3,000 by SHAP are tested; the rest count as zero.
* **What it needs:** a model and a scoring loop; c25-c26 not touched.
* **Expected runtime:** scoring 59,000 rows is well under a second per shuffle; 3,000 x 3 shuffles is about 30-60 minutes.
* **How it differs:** measures usefulness on unseen months, in the metric the business uses. A feature can be large in SHAP and still add nothing (a copy carries the same information).

### Method D: Step-down elimination with a performance curve

* **Why:** the real question is "how many features do we need before accuracy stops improving". Today the answer (122, 251, 450, 1,500) depends on a noise rule, not on accuracy.
* **How:** start from the top 4,000 by SHAP; train, score on c23-c24, drop the weakest 20% (by SHAP of that model), retrain; repeat down to about 50. Plot deviance and new-writer capture against list size; pick the smallest size within a small margin of the best. Repeat with 3 seeds.
* **What it needs:** a loop; no shadows.
* **Expected runtime:** about 15 rounds x 2-3 min x 3 seeds = 90-130 minutes.
* **How it differs:** decides the list size from performance. Directly tests whether 1,500 beats about 250-450.

### Baseline (to keep)

* Method 0: the current 03c rule (5 groups, 3 of 5) on the same 10% sample, and the 03d single-model tiers. Without it, we cannot tell whether a new method is better or whether the 10% sample just behaves differently.

---

## 6. How to compare them fairly

**Same sample**
* One 10% doctor sample (about 29,500 doctors), drawn once by a fixed hash of the doctor ID and stratified by writer group, saved as one table with a `FOLD` column (doctor groups as number codes).
* The same candidate list for all (the 24-month statistical list, or the feature-view list; to decide), and the same 500 shadows saved once, so the noise bar does not change between methods.

**Same split**
* Selection uses only c1-c24 (method C and D use c23-c24 as their check months).
* c25-c26 are used only for the final scoring of each list. c27-c28 stay untouched.

**Same final model**
* For each method, take its own list and also fixed sizes (100, 250, 500, 1,000, 1,500). Train the same LightGBM Tweedie model on the 10% sample, c1-c24, and score c25-c26.
* Repeat with 3 seeds and report the spread.

**Same measures**
* Poisson deviance on c25-c26.
* NBRx captured in the top 5%, 10% and 20%.
* New writers captured in the top 5%, 10% and 20% (the business measure).
* The same, split by existing writers and non-writers.
* Stability: overlap of lists between seeds; overlap with the current 12-month 251 and the Iteration 3 top 1,500.
* Run time and peak memory from `memory.csv`, on the same machine.

**Watch-outs**
* 10% of the doctors holds only about 380 new writers in c25-c26 (3,809 in total). Differences of 1-2 points at top 10% may be noise; use the 3 seeds and doctor bootstraps.
* Small samples favour short lists. A method that wins on 10% should be checked once on all doctors before we change the production list.

---

## 7. Open questions

**From the plan files**

1. **The 1,500 list rule (plan step A6).** The options written in the plan were:
   * strict list (122 on 5 months, 251 on 12 months);
   * relaxed: beat noise in 2 of 5 groups (172) or at least a quarter of the bar (about 450);
   * top 1,500 in three tiers (passed / relaxed / weak);
   * more months first (passes grew 122 -> 251, and on 5% runs 198 -> 234 -> 395);
   * merge near-copies first.
   The plan recommended deciding by training three 10K models (passed / about 450 / top 1,500). The Iteration 3 model used the top 1,500 of the 24-month business-protected ranking; I did not find a written comparison of the three lists. Methods B and D test this question directly.
2. **Market access:** no market access feature reaches the top 1,500 (best rank 2,331); not checked whether this comes from the data or from how the features are built.
3. **Inpefa / Verquvo / Corlanor** are in product group `OTHERS`, so there is no claims feature for them. Does Inpefa need its own product group?
4. **Business-protected HF / SGLT2 / T1D features:** protected in clean-up only; of 100, 2 Strong and 5 Moderate in the 24-month run. Keep them in the candidate list for the new tests?
5. **NBA 3.0 scoring on the same months (plan step B3):** listed as not started in the plan.
6. **One vs two models:** decided (one), but the plan says to revisit if the business needs top-5% lists.

**From this review**

7. **Noise bar stability:** the best-of-500 shadow bar moved from 0.0034 to 0.0021 when 68 candidates were added. Should the new notebooks use a fixed shadow set, or a percentile bar (for example the 95th or 99th) instead of the maximum?
8. **Test months used twice:** 03d measures SHAP on c25-c26 and the final model is also tested there. Use c23-c24 for selection in the new notebooks, as proposed?
9. **The 24-month feature-view run** (`model_based_single_24m_fv`) has no summary file. Did it fail or is it still to run?
10. **12 vs 24 month overlap:** the comparison file exists but the count is not written down. I can count it in a minute once running is OK.
11. **10% sample design:** 24 training months (about 707,000 rows) or 12 (about 354,000)? Plain random or stratified by writer group (and with weights or not)?
12. **Candidate source:** the old combined table (11,111 candidates) or the feature view (11,232, with MMIT, but 50 SGLT2 / Farxiga / Jardiance NBRx features missing)?
13. **Tweedie power:** fixed at 1.3 for all methods (12-month winner), or re-checked on the 10% sample (5 months picked 1.1)?
14. **Machine:** run all four on the same r6id.32xlarge job cluster, or on a smaller one? With a 10% sample, about 128-256 GB should be enough (my estimate).
