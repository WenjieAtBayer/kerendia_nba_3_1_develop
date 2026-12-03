# NBA 3.1 Plan: full-rows feature selection and first model

*Last updated: December 3, 2026*

## 1. Summary

**Goal of this phase:** fix how we choose features, train a first NBA 3.1 model, and show that it is better than NBA 3.0.

**Deadlines:**
* Feature selection and first model: **Thursday, December 4**.
* Method agreed with **Wenjie next week**, before her leave.

**Where we are now:**
* The first full-rows run is done (5 months of training data, every row kept).
* We now use a faster copy of the notebook (03c). It gives exactly the same results as the original (03b).
* A second, faster version of 03c (run [376931974662273](/jobs/1021609739898059/runs/376931974662273)) gives exactly the same results and runs the all-doctors model in **74 minutes** instead of 192 (03b: 236). The ≤2 h target is met.
* Only **122 features** pass the noise test. That is far below the 1,500 target, so the list rule (step A6) needs a decision.

**Next steps:**
1. Finish the 12-month run (step A7, running now).
2. Decide the list rule (step A6).
3. Train the first model and compare it with NBA 3.0 (Part B).

---

## 2. Background: why this plan exists

The earlier feature-selection runs kept only **5% of the months without a new prescription** (`NON_NBRX_SHARE = 0.05`). For the 5-month list, that meant about 98,000 training rows. The analyses `02_model_selection_all_hcps_analysis.md`, `03_model_selection_writers_analysis.md` and `04_model_selection_non_writers_analysis.md` in this folder come from those runs.

This plan is for the **full-rows run**: every month of every doctor is kept (`NON_NBRX_SHARE = 1.0`), which is about 1.47 million training rows. The results go to separate folders (starting with `model_based_full_rows`), so the old 5% results stay untouched.

---

## 3. How feature selection works

The method is the same in every notebook version. Only the speed and memory use change.

1. **Start from the statistical clean-up.** It leaves 11,169 candidate features.
2. **Add 500 noise features.** These are shuffled copies of real features, so they carry no real signal.
3. **Split the doctors into 5 groups.** All months of one doctor stay in the same group.
4. **Train 5 LightGBM models.** Each one leaves out one group and checks itself on that group.
5. **Measure each feature's importance** (mean absolute SHAP value) in each of the 5 models.
6. **Keep a feature if it beats the best noise feature in at least 3 of the 5 models.**
7. **Train a final model** on the kept features and score the test months c25-c26 (July and August 2026).

We want to reach 1,500 features by giving the model more data (all rows, more months), not by taking features that do no better than noise. For reference, NBA 3.0 shipped with 752 features.

**Tweedie power** is the setting for how the model handles the many months with no prescription versus the few months with one.
* A test on 1/6 of the doctors with all rows showed that 1.1 and 1.3 fit best, and that 1.5 was clearly worse (about 8% more error).
* With only 5% of the empty months, 1.3 and 1.5 were close. That is why 1.5 kept winning before.
* NBA 3.0's tuned value was 1.42.
* The notebook tries several powers on the first group and keeps the best. In the full-rows run it picked **1.1**.

---

## 4. Part A: Feature selection, step by step

### A1. Check the inputs — Done (Dec 2)

**5-month list:**
* 294,726 doctors.
* 1,473,630 training rows (5 months) and 589,452 test rows (2 months).
* The earlier plan said "about 2 million training rows". The real number is 1.47 million.

**12-month list:** 3,536,712 training rows. The 5-month list sits fully inside it.

**Statistical clean-up:** the 5-month clean-up is finished and is reused. It keeps 9,823 features for prescribers and 9,120 for non-prescribers (11,169 together).

### A2. Keep all rows — Done (Dec 2)

* Setting `NON_NBRX_SHARE = 1.0`: every month of every doctor is kept. Before, only 5% of the empty months were kept, each counted 20 times.
* Output goes to a new folder (setting `OUT_TAG`).
* We stay on the 5-month list. The idea of a 6-month list was dropped, because it would need a new clean-up (about 5 hours).

### A3. Choose the machine — Done (Dec 2)

The job [1021609739898059](/jobs/1021609739898059) now runs on a large CPU machine. Section 7 explains the choice in detail.
* **Main machine:** r6id.32xlarge, 128 cores, 1 TB memory, no graphics card. It trains the models.
* **Helper machine:** one i4i.8xlarge. It only helps load the data.
* **Software:** Databricks 18 LTS ML, Photon off.
* **Order of the models:** all doctors first, then prescribers, then non-prescribers. The last two are for reference only.

### A4. First full-rows run (all doctors, 5 months) — Done (Dec 2)

This run is also the time test the team asked for. It was done in three steps.

**A4.1. Notebook 03b (the original version 3).**
* The first try (run 127314904331514) failed after 46 minutes. The machine's software (Databricks 16.4 ML) had an old scikit-learn without the "shuffle" option that splits the doctors into 5 groups.
* Fixed by moving to Databricks 18 LTS ML and requiring scikit-learn 1.6 or newer. (A short restart on 16.4, run 517428673760334, was cancelled.)
* Restarted as run [83237725358441](/jobs/1021609739898059/runs/83237725358441). The all-doctors model finished in **236 minutes**.
* The rest of that run (prescribers, non-prescribers, comparison) was stopped on purpose, because 03c gives the same results faster.

**A4.2. Notebook 03c, version 1 (faster copy).**
* Run [508247805824262](/jobs/1021609739898059/runs/508247805824262), side by side with 03b on an identical machine.
* Finished in **192 minutes** (44 minutes faster).
* **Results identical to 03b:** same power (1.1); same 122 Tweedie and 137 Poisson features selected; same importance values (largest difference 0) and ranks; same test results.
* Peak memory: about 85 GB.

**A4.3. Notebook 03c, version 2 (all time fixes) — Done (Dec 3).**
* **Result (Dec 2-3): all-doctors model in 74 minutes** (version 1: 192). **Results identical to version 1:** power 1.1; same Tweedie result for each of the 5 groups; same 122 features with the same importance values (largest difference 0) and ranks; same final model (184 trees); same test results and the same prediction for every test row. Peak memory 94 GB (version 1: 84 GB, because of the bigger batches).
* **Prescriber model: 29 minutes.** Power 1.1, 105 features pass, final model 136 trees, peak memory 19 GB. Top 10% of prescribers finds 50% of their new prescriptions.
* **Non-prescriber model: 52 minutes.** Power 1.1, 85 features pass, final model 141 trees, peak memory 86 GB. Its top 10% of non-prescribers finds 54% of the new prescribers (top 20%: 70%).
* Run [376931974662273](/jobs/1021609739898059/runs/376931974662273): all doctors, then prescribers, then non-prescribers. Output folder `model_based_full_rows_c2/`. Poisson results are missing on purpose.
* The prescriber and non-prescriber models have no earlier full-rows result to compare with, so they were only checked for sensible numbers.

**Found during A4: one hidden slow step.** In both runs, about 64 minutes went into splitting the doctors into 5 groups. That step should take seconds.
* Cause: the doctor IDs are text. With text IDs, the splitting tool compares every row with every doctor of a group one by one (about 59,000 doctors x 1.47 million rows per group).
* Fix: turn the IDs into numbers first. This gives exactly the same groups in under 1 second.
* The Dec 1 runs had the same problem (about 57 minutes in the 24-month run).

### A5. Read the results — Next (Dec 3)

1. Count how many features pass the noise test.
2. Build two lists: the top 1,500, and all features that passed.
3. Compare with the old 5% run, which selected 198 Tweedie and 135 Poisson features.
4. Note the chosen Tweedie power, run time and memory.

First result on 5 months with all rows: **122 Tweedie features pass.**

### A6. Decide the list rule — Open (Dec 3-4)

**The original rule:** if 1,500 or more features pass, take the best 1,500. Only 122 pass, so we need to choose another rule.

**What the ranking looks like** (all-doctors model, 5 months, all rows, 11,169 candidates):
* Beat the noise in all 5 groups: 56 features.
* Beat it in at least 3 of 5 groups (current rule): 122.
* Beat it in at least 2 of 5: 172.
* Beat it in at least 1 of 5: 338.
* Average importance at least half of the noise bar: 252.
* Average importance at least a quarter of the noise bar: about 450.
* Used by the model at all (importance above 0): 7,787.

**What this means:**
* The feature ranked 1,500th has about 8% of the noise bar's importance and does not beat the noise in any group. So the order between roughly rank 450 and 1,500 is mostly chance and would likely change with other months.
* The top 1,500 hold 89% of all importance, but the first 122 already hold 56%.
* Only 9 of NBA 3.0's 442 features pass the test; 145 are in the top 1,500.
* The prescriber model shows the same pattern (105 pass; rank 1,500 has about 8% of the bar).

**Why so few pass:**
* The noise bar is the strongest of 500 shuffled features, which is a strict bar.
* Many features are near-copies (for example the same claims measure over different time windows). Copies share the importance, so each one looks weaker than the family really is.

**The options:**
1. **Strict list (122).** Very safe, but probably too small, and it drops almost all NBA 3.0 features.
2. **Relaxed test:** "beats the noise in 2 of 5 groups" (172), or "at least a quarter of the noise bar" (about 450). Still based on evidence, with a more realistic size.
3. **Top 1,500 by importance, in three tiers:** passed, passed the relaxed test, and weak (marked). Meets the target, but about 1,000 features are no better than noise.
4. **More months first.** On Dec 1 (5% of rows) the number passing grew with history: 198 Tweedie features with 5 months, 234 with 12 months, 395 with 24 months. The 12-month full-rows run (A7) will probably raise the 122.
5. **Merge near-copies first:** group strongly related features, keep the best one of each group, then run the noise test again. Needs extra work.

**Recommendation: let the model results decide.**
1. Run 12 months first (A7, running now, about 2.5-3 hours).
2. In B1, train the 10K model three times: on the passed list, on the relaxed list (about 450), and on the top 1,500.
3. Compare them on the test months: new prescribers and prescriptions found in the top 10% and 20%.
4. If the top 1,500 does not beat the relaxed list, that is strong evidence for the smaller list, and a clear point for the review with Wenjie.

Caution: with only 10,000 doctors, the smaller lists may look better than they would on all doctors.

### A7. Run 12 months — Running (started Dec 3)

* Run [1083058467721880](/jobs/1021609739898059/runs/1083058467721880): notebook 03c version 2, all-doctors model only (no prescriber / non-prescriber models for 12 and 24 months). Output folder `_sample_all_hcps_12_train_months/model_based_full_rows_c2/all/`.
* Same setup on the 12-month list (3.54 million training rows; the earlier plan said 2.9 million).
* Candidates: the 12-month statistical clean-up (`statistical_v2`, 11,114 features). About 95% of them are the same as in the 5-month list.
* Expected: about 2.5-3 hours (2.4 times the rows of 5 months), peak memory about 230 GB.
* When it finishes: check how much the feature list changes compared with 5 months, and how many more features pass the noise test.

### A8. Run 24 months — This week or next (open)

* About 7.07 million training rows.
* Memory estimate: about 650 GB. It fits in 1 TB, but would not fit in 512 GB.
* Run only if the 12-month time shows it fits the timeline.

---

## 5. Where the time goes (all doctors, 5 months, all rows)

Minutes per step, measured on Dec 2 on the same machine:

| Step | 03b | 03c version 1 | 03c version 2 |
| --- | --- | --- | --- |
| Machine start-up | about 4 | about 6 | about 4 |
| Load the data (version 2: 2,000 columns at a time) | about 46 | 47.8 | 38.3 |
| Add noise features, build LightGBM's data copy | 5.6 | 6.1 | 5.9 |
| Split the doctors into 5 groups | about 64 | about 64 | under 1 |
| Choose the Tweedie power | 17.3 | about 8 | about 8 |
| Poisson, 5 groups | about 67 | 41.9 | dropped |
| Tweedie, groups 2-5 | not measured | 18.4 | 17.9 |
| Final model, test months, saving | not measured | 2.8 | 2.4 |
| **Total (notebook run time)** | **236** | **192** | **74** |

Version 1 and 2 figures come from `memory.csv` of each run; 03b figures are from the live run and partly estimated.

**What each version 2 change saved:**
* Doctor split from number codes: about 64 minutes.
* Poisson dropped: about 42 minutes.
* 2,000 columns per read: about 9 minutes (peak memory 94 GB instead of 84 GB).

---

## 6. Notebook versions

Every version uses the method in section 3. Each new version only changes how the work is done, and each one was checked to give the same results as the one before it.

### Version 03 (called "version 2" inside the notebook)

* **Notebook:** `03_nba_3_1_model_based_selection`.
* **How it works:** holds the training table as full 4-byte numbers. LightGBM also keeps a raw copy of the rows for every group. Tries Poisson and Tweedie, with powers 1.1, 1.3 and 1.5.
* **Status:** reference only. Not run on full rows (it needs about twice the memory of 03b).

### Version 03b (version 3, Dec 1)

* **Notebook:** `03b_nba_3_1_model_based_selection_v3`.
* **What changed:**
  1. Each column is stored in the smallest exact type (1, 2 or 4 bytes). The table is about 55% of the size.
  2. LightGBM's data copy is built from this compact table.
  3. No raw copy of the rows per group.
* **Why:** the 12-month prescriber model ran out of memory (32 GB) with 03. 03b cut it from 35 GB to about 16 GB.
* **Check:** on Dec 1, on real data (prescribers, 5 months): same table values, same trees, predictions and SHAP values.
* **Status:** reference only. It cannot be edited ("no permission", even with manage rights), so we work in a copy (03c).

### Version 03c, version 1 (Dec 2)

* **Notebook:** `03c_nba_3_1_model_based_selection_v3_fast`, an exact copy of 03b plus two changes:
  1. Tweedie powers 1.1 and 1.3 only (setting `TWEEDIE_POWERS`). 1.5 was clearly worse on full rows, so one model fit fewer.
  2. One LightGBM thread per physical core: 64 instead of 128 (setting `THREADS`). LightGBM runs faster this way.
* **Check:** ran side by side with 03b. Results identical (see A4.2). 44 minutes faster.

### Version 03c, version 2 (Dec 2 evening) — the version we use now

* **Three more changes:**
  1. The doctors are split into groups using number codes instead of text IDs. This gives the same 5 groups (checked on the real doctor IDs) and saves about 64 minutes.
  2. Tweedie only (setting `LOSSES`). Tweedie beat Poisson in the 12- and 24-month runs and needs fewer trees. The notebook still makes the random draws Poisson would have used, so Tweedie measures importance on the same rows as before.
  3. 2,000 columns per read instead of 500 (setting `LOAD_CHUNK`). The values are the same, just read in fewer pieces.
* **Check:** done. Same results as version 1, 74 minutes instead of 192 (see A4.3).

**Going back to the 03b behaviour:** set `TWEEDIE_POWERS = 1.1,1.3,1.5`, `THREADS = all`, `LOSSES = poisson,tweedie` and `LOAD_CHUNK = 500`. The number-code split has no setting, because it gives the same groups.

---

## 7. Machine and software in detail

### What we use (from Dec 2)

* **Main machine:** r6id.32xlarge, 128 cores, 1 TB memory, no graphics card. It does all the training. 1 TB is enough for 5, 12 and 24 months (estimates about 140 / 330 / 650 GB; measured on 5 months: 85 GB).
* **Helper machine:** one i4i.8xlarge (32 cores, 256 GB). It only helps load the data at the start. It is needed because the Job Compute policy does not allow a one-machine cluster. A teammate suggested it.
* **Software:** Databricks 18 LTS ML, the newest long-term-support version. Photon is off, because it only speeds up Spark and most of our work is outside Spark.
* **Libraries:** LightGBM 4.7.0 (installed by the notebook, same as on Dec 1). scikit-learn 1.6 or newer (required by the job, to split the doctors into groups).
* **Price:** checked on the compute page. It is within the team range (50-100 DBU per hour).

### How this compares with the Dec 1 runs (12 and 24 months)

* Dec 1 ran on a Serverless GPU server: 16 cores, about 66 GB memory and an A10G graphics card.
* **The Dec 1 runs did not use the graphics card either.** They trained on the 16 processor cores (`DEVICE = cpu`). So dropping the graphics card does not change how features are chosen.
* What changes: 8 times more cores, about 15 times more memory, and newer software.
* Changing the number of cores does not change the results. On Dec 1, a 16-core test gave exactly the same features, importances and metrics as a 4-core test.
* Results still differ from Dec 1, because now we keep all rows and use 5 months. That is the purpose of the run, not an effect of the machine.

### Why we do not use a graphics card for feature selection

1. **Not repeatable:** the graphics-card version of LightGBM gave slightly different results between runs (about 6% of the top-10% features changed). Feature selection must give the same list every time.
2. **Not much faster:** in the Dec 1 test it was only 1.5-2 times faster than 16 cores (for example 46 seconds vs 98 seconds on about 1 million rows).
3. **Our graphics-card build of LightGBM only works on the A10G.** The suggested g4dn.16xlarge (T4 card) would need a new build, and it has only 256 GB of memory.

The graphics card stays an option for later model training (step C3), where speed matters more than exact repeatability.

### What was not checked

The exact versions of other libraries (for example pandas and numpy) on Dec 1 vs Dec 2 were not recorded. If a difference matters, it shows up as an early error, as happened with scikit-learn on Databricks 16.4.

---

## 8. Part B: First model and comparison with NBA 3.0

### B1. Train the first model — Dec 3-4

1. Rerun the 10K sample notebook `11_HCP_Level_Model/Iteration_1_10k_HCPs/01_nba_3_1_model_sample_10k` with the new feature ranking (about 2 minutes). It was built on Nov 30 from `combined_2026_11_26_full` and already includes FTP, Copay and Veeva (10,000 doctors x 28 months).
2. Train the model on the 10,000 doctors.
3. If the "top 1,500" list and the "passed the test" list differ a lot, train both (a few minutes each) and let the results help decide A6.

### B2. Compare with NBA 3.0 — Dec 4-5

* Same doctors, same test months (c25-c26 = July and August 2026), same measures.
* For the top 5%, 10% and 20% of each ranking: prescriptions found, new prescribers found, doctors reached, ranking quality.

### B3. Score NBA 3.0 — start in parallel (open)

* Run NBA 3.0's live model (MLflow run `f583bcbc9d56477fae983d44c16f8c70`, trained Sep 18, 2025, Tweedie power about 1.42) on the same test months.
* **Checked: no overlap.** NBA 3.0 never saw these months, so the comparison is fair.
* This still needs to be built and is the tightest item. The B2 comparison is only as good as this scoring.

**Model shape (decided):** one combined model for prescribers and non-prescribers. At the top 10-20% it does as well as two separate models; it only loses on very short top-5% lists. Revisit only if the business needs top-5% lists.

**Comparison notebook (04):** compares one model vs two and Poisson vs Tweedie. Not run for the full-rows run: both questions are decided, and with Tweedie only there is no Poisson to compare.

---

## 9. Part C: After the review with Wenjie (next week)

1. **C1. Review with Wenjie:** go through the chosen features and the NBA 3.0 comparison, and agree on the final feature-selection method.
2. **C2. Rebuild the model sample:** the 10K (and later 100K) sample on the final feature list.
3. **C3. Scale up:** 100,000 doctors, then tuning, then all doctors (about 295,000 x full history). Keep the version 3 memory savings. A graphics card may help here (training only).
4. **C4. Final check:** months c27-c28 (September and October 2026), never used before. New prescribers found vs NBA 3.0 and vs random.
5. **C5. Save the model:** register it in MLflow for the operations notebooks.

---

## 10. Decisions and open points

### Decided

* **One combined model** for all doctors. Prescriber and non-prescriber models still run after it, for reference only.
* **Tweedie only** (Dec 2). Poisson is dropped.
* **Tweedie power** is not fixed. The notebook tries 1.1 and 1.3 each run (1.1 chosen on 5 months).
* **Notebook:** 03c, version 2.
* **Machine:** r6id.32xlarge plus one i4i.8xlarge helper, Databricks 18 LTS ML, Photon off, price checked.
* **No graphics card for feature selection** (not repeatable, not much faster). Kept as an option for model training (C3).
* **Month split:** c1-c24 for training, c25-c26 for testing, c27-c28 for the final check. Unchanged.
* **Earlier 5/12/24-month runs (5% of rows):** kept as reference and replaced by the full-rows runs.

### Open

* **Feature list size:** the 1,500 target is agreed in principle. The exact rule depends on A5/A6, and only 122 features pass so far.
* **NBA 3.0 scoring (B3):** not started.
* **Inpefa:** does it need its own product group? Needed before C2.
* **Notebook 03b editing:** still "no permission", but no longer blocking because we work in 03c.

### Things to keep in mind

* The 12- and 24-month memory figures are still estimates.
* The 02 / 03 / 04 analysis files in this folder are from the 5% runs. Full-rows analyses will be written as new files.

---

## 11. Change log

* **Dec 2, 2026:** plan created. A1-A3 done; A4 started (run 127314904331514).
* **Dec 2, 2026:** A4 first try failed (old scikit-learn on the new machine); scikit-learn 1.6.1 added to the three model steps; A4 restarted (run 517428673760334).
* **Dec 2, 2026:** run 517428673760334 cancelled; machine moved to Databricks 18 LTS ML (scikit-learn >= 1.6); A4 restarted (run 83237725358441).
* **Dec 2, 2026:** A3 machine decisions written out in detail (machine, software, why no graphics card, comparison with the Dec 1 runs).
* **Dec 2, 2026:** notebook 03c created (03b + powers 1.1/1.3 + threads per physical core) and started alone as task `model_all_hcps_c` (run 508247805824262) to compare speed and results with A4.
* **Dec 2, 2026 (evening):** 03b reference run 83237725358441 stopped after its all-doctors model (prescriber model cancelled about 30 min in; non-prescriber model and comparison skipped). Reason: 03b and 03c give identical results and 03b is slower; the prescriber / non-prescriber models now come from the 03c chain, Tweedie only. Not produced: Poisson lists for prescribers / non-prescribers and the one-vs-two comparison (both already decided).
* **Dec 2, 2026 (evening):** all-doctors results of 03b and 03c identical (03c 44 min faster). Cause of the 64-min gap found (text doctor IDs). 03c updated (number codes, Tweedie only, 2,000 columns per read) and started as a 3-step chain (run 376931974662273).
* **Dec 2, 2026 (evening):** section "Notebook versions: 03 -> 03b -> 03c -> 03c (version 2)" added; stale lines updated (A4 status, Tweedie power text, open points, comparison step).
* **Dec 2, 2026 (evening):** whole file restructured for easier reading: summary first, method explained in plain steps, each plan step as its own short section (A4c / A4d became A4.2 / A4.3), only one small table (time per step). No facts removed.
* **Dec 3, 2026 (00:10 UTC):** 03c version 2 all-doctors model done in 74 min, results identical to version 1; prescriber model done (29 min, 105 features); non-prescriber model running.
* **Dec 3, 2026:** A6 list rule options written out (ranking numbers, 5 options, recommendation to decide with the 12-month run and three B1 models).
* **Dec 3, 2026:** non-prescriber model done (52 min, 85 features); A4.3 complete. 12-month all-doctors run started with 03c version 2 (run 1083058467721880).
