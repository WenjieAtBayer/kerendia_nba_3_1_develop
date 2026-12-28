# F2F call optimization: NBA 3.0 vs NBA 3.1 (before and after)

*Folder:* `NBA 3.1 - Dev/12_Optimization_Shared` (3.1; renamed from `12_F2F_Optimization` on 17 Dec 2026) — copied from `NBA 3.0 Ops - Pipeline/04_F2F_Optimization` (3.0, Archive not copied).
*Written:* 7 Dec 2026. *Status:* all 10 notebooks built and tested end to end on the 1,000-doctor test model for C27 and C28 (see "Test runs" at the end). Not yet run on the real 3.1 model.

## What the optimization does (unchanged idea)

1. For every doctor, imagine three situations next month: **0, 1 or 2 face-to-face calls**.
2. Ask the model how many new Kerendia prescriptions the doctor would write in each situation.
3. Split doctors into **existing writers** (wrote Kerendia in the last 12 months) and **new writers** (have not; the model predicts they could start).
4. Give each doctor a territory, then let the optimizer choose 0, 1 or 2 calls per doctor so that total predicted prescriptions are as high as possible, without going over the call limits of each territory.
5. Turn the result into alert lists for the field and check them against what really happened (backtest).

## The big changes, in one table

| Topic | 3.0 | 3.1 |
| --- | --- | --- |
| Model | LightGBM, 752 features, run ID pasted into the notebook | XGBoost (Tweedie), 1,500 features; loaded automatically from the model folder, whichever job trained it |
| Doctors | ~221k doctors, one cohort (C26, "I01" anchor dates) | ~294k doctors (3.1 universe), cohort C27 or C28, chosen with one setting |
| Call features changed in the scenarios | 3.0 total F2F calls in the last 1 / 3 / 6 / 12 months | 3.1 F2F field-interaction calls in the last 1 / 3 / 6 / 12 months (all four are in the top 1,500) |
| Patient count used for doctor value | 3.0 patient journey tables | 3.1 lab and diagnosis pulls, 6 months up to each cohort's last data month |
| Who is an existing writer | Re-queried from the V6 prescription table | Same definition the model was trained on (target table), carried from step 02 |
| Prescription table for actuals | V6 | V7 (one setting; V6 still works) |
| Dates | One "I01" row of an anchor-date file | Each cohort's own lookback and prediction windows |
| Where results go | 3.0 volume, one folder, overwritten each time | 3.1 volume, one folder per run, model and cohort |
| Words | "non-writer" | "new writer" (a doctor the model predicts could start writing) |
| Shared code | Copied in several notebooks | Written once in three shared notebooks (settings, territory, optimizer) |

## Notebook by notebook

### 01 – Call scenarios
* **Before:** read the 3.0 inference table, made 3 copies of every doctor with 0 / 1 / 2 calls last month and moved the longer call windows by the same amount.
* **After:** same method on the 3.1 table for the chosen cohort, using exactly the model's 1,500 features in the model's order. Stops if a call feature is missing from the model (otherwise the scenarios would make no difference).
* **Checks added:** one row per doctor and scenario; longer windows never below last month; all other features identical across the 3 scenarios.

### 02 – Predictions per scenario and doctor value
* **Before:** loaded a LightGBM model by a hard-coded run ID; patient count from 3.0 journey tables.
* **After:** loads the XGBoost model and its feature list from the model folder; predicts the 3 scenarios; doctor value = prediction × kidney-disease patients of the doctor in the last 6 months (same rule as 3.0: lab stage GFR 3–4 or UACR 2–3, or diagnosis stage 3, 4 or unstaged).
* **Fixed from 3.0:** 3.0 calculated the 6-month limit for lab patients but did not apply it, so lab patients of any age were counted. 3.1 applies it to both lab and diagnosis.
* **Check added:** on the real model, the scenario with the doctor's real number of calls must give the same number as the backtest forecast; otherwise it stops.

### 03_01 – Existing writers: territory and fixed top group
* **Before:** found existing writers in the V6 table; gave each a territory (Kerendia target list first, otherwise address + ZIP-to-territory with specialty rules for the two field teams); kept only territories in the core roster; fixed the top 5,000 at 1 call.
* **After:** same territory rules and sources (now in one shared notebook), same roster and ZIP files (Nov 2026 roster, Q4 2026 ZIP file, Q2 2026 specialty map). Existing writers come from the model's own writer flag. The size of the fixed top group is a setting (5,000 by default).

### 03_02 – Optimizer for existing writers
* **Before:** optimizer copied inside the notebook; at most 40 calls per territory and 15,000 in total.
* **After:** same optimizer and same limits (both are settings), from the shared optimizer notebook. Results checked: one choice per doctor per territory, territory limit never exceeded.
* **Kept from 3.0, worth knowing:** the 15,000 total is applied inside each group of territories that is solved together, not across all of them, so in practice only the 40-per-territory limit binds. A doctor aligned to two territories that fall in different groups keeps one row per territory.

### 03_03 – Existing-writer alerts (35 per territory) and backtest
* **Before:** added actual prescriptions (V6), flagged existing and new writers, checked earlier Kerendia history, capped at 35 doctors per territory, compared called and not-called doctors. **The final save was switched off**, so the capped list was not written by the current code.
* **After:** same steps, with V7 and the cohort's own windows; **the capped list and a summary table are saved**.
* **Changed:** 3.0 moved the "I01" dates one month back for its backtest; C27 and C28 already have their own backtest windows (the same as the model's target), so no shift.

### 04_01 – New writers: threshold and territory
* **Before:** non-writers from V6; kept if any scenario predicts more than 0.01 prescriptions; same territory rules.
* **After:** same threshold (a setting) and rules; new writers come from the model's own writer flag; outputs renamed from "non writers" to "new writers".

### 04_02 – Optimizer for new writers
* **Before / after:** same as 03_02 but with 6 calls per territory and 3,000 in total, and no fixed top group (all settings).

### 04_03 – New-writer alerts
* **Before:** added actual prescriptions and per-territory counts. **The save was switched off**, although 04_04 reads this table — 04_04 could only read a table left from an older run.
* **After:** same steps with V7; **the list and a per-territory table are saved**, so 04_04 always reads this run's results.

### 04_04 – Call backtest for new writers
* **Before:** for new writers with a recommended call: were they really called, did they write Kerendia, were they reactivated (wrote before) or brand new; conversion rates for called vs not called. The "wrote before" date was hard-coded (30 Jul 2025).
* **After:** same grid, saved as a table; "wrote before" uses each cohort's lookback end; an extra doctor-ID matching step was dropped because the 3.1 results already carry both IDs.

### 05 – Snapshot before optimization
* **Before:** combined existing- and new-writer inputs and saved a CSV, plus a dated snapshot that was CSV text with a .parquet name.
* **After:** combined table plus a real parquet snapshot named with cohort and date, in the run / model / cohort folder.

## What stayed exactly the same
* The optimizer itself (the maths), its objective (maximise predicted prescriptions) and all limits: 40 / 15,000 for existing writers, 6 / 3,000 for new writers, 35-per-territory cap, top 5,000 fixed, 0.01 threshold.
* Territory sources and rules, roster and ZIP files, call data and "wrote before" queries.
* The doctor-value rule (prediction × patients).

## Open points for the team
1. **Model:** the real run needs the 3.1 model trained on the new feature list (Iteration 2 job with the new settings, or the Iteration 3 job).
2. **Budget per group of territories** (3.0 behaviour): keep, or apply the total budget across all territories?
3. **Objective:** 3.0 maximises predicted prescriptions; the doctor value (× patients) is calculated but not used by the optimizer. Keep?
4. **Universe:** the 3.0 doctor-ID mapping covers 294,572 of the 294,727 3.1 doctors; the rest cannot get a territory.
5. **Test-model observation:** some existing writers got 0 calls because the test model predicted slightly more with 0 calls. Check on the real model whether more calls always help.

## Test runs (1,000-doctor test model, 7 Dec 2026)

These numbers only prove the pipeline runs end to end; they say nothing about model quality.

| Step | C27 | C28 |
| --- | --- | --- |
| Scenarios (doctors x 3) | 3,000 | 3,000 |
| Existing-writer rows with a roster territory | 291 | 309 |
| Fixed top group (set to 20 for the test) | 20 | 20 |
| Existing-writer optimizer result rows | 97 | 103 |
| Capped existing-writer list (35 per territory) | 73 | 78 |
| New-writer rows with a roster territory | 513 | 513 |
| New-writer optimizer result rows | 171 | 171 |
| Combined pre-optimization rows (= existing + new) | 804 | 822 |

The full job (job 76904572586914) also ran on the test model with all 20 tasks successful (run 70102047392050, 17 minutes including cluster start).
