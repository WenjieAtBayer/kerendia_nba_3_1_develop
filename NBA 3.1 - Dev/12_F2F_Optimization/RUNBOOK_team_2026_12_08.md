# Runbook for the team – 8 Dec 2026: new model, then F2F optimization (C27 and C28)

Everything below is already set up. Nothing needs to be built; only the jobs need to be started with the right settings.

## Step 1 – Train the model on the new feature list (Iteration 2 took about 40 minutes on 4 L40S GPUs)

The model data (all doctors, top 1,500 features from the 24-month business-protected selection) is **already built** in
`.../combined_2026_11_26_full/modelling/all_hcps_top1500_from_all_hcps_24_train_months/`
(files: the 1,500-feature list, the top-100-per-category file, and the model data table). Do **not** rerun the model-data step.

**Option A – your Iteration 2 job** (run only training, then the backtest):

| Step | Setting | Value |
| --- | --- | --- |
| Training | MODEL_SAMPLE | `all_hcps_top1500_from_all_hcps_24_train_months` |
| Training | EXPERIMENT | a new experiment path (otherwise the model is logged in the Iteration 2 experiment) |
| Backtest | MODEL_DIR | `.../modelling/all_hcps_top1500_from_all_hcps_24_train_months/xgb_tweedie_optuna_v1/` |

**Option B – the Iteration 3 job** “Kerendia NBA 3.1 - HCP model iteration 3 …” (job 523043400854644): run only the training and backtest tasks (model data is done). It is already set to the folder above.

**If no GPU starts** (AWS had no g6e / g6 capacity on 7 Dec, 7 failed starts): in the Iteration 3 job, switch the training task to the CPU cluster and set the training setting `REQUIRE_GPU = false`. Expect many hours for 60 trials; 20 trials is a reasonable fallback (note it in the results).

**Check after training:** the model folder contains `model.ubj` and `feature_name_map.csv`; the backtest finished for c27 and c28.

## Step 2 – Compare with Iteration 2 and choose the model
Use the backtest summary of both models (top 10% capture of new prescriptions and of new writers, c27 and c28).

## Step 3 – Run the F2F optimization job (time on all ~294k doctors not measured yet; the test run took 17 minutes)
Job: **“Kerendia NBA 3.1 - F2F optimization (scenarios, predictions, optimizer, alerts, backtest) c27 + c28”** (job 76904572586914). C27 and C28 run side by side.

| Setting | Default | Change when |
| --- | --- | --- |
| MODEL_DIR | the Iteration 3 model folder (Step 1) | you chose another model: put its folder (must contain `model.ubj` and `feature_name_map.csv`) |
| RUN_NAME | `combined_2026_11_26_full` | never for this round |
| LRX_TABLE | V7 prescription table | only to compare with V6 |
| TOP_FIXED_EXISTING_WRITERS | 5000 | business asks for another fixed group size |
| SMOKE_HCPS | 0 | only for a quick test (see below) |

Outputs: `.../combined_2026_11_26_full/f2f_optimization/<model folder>/<model name>/c27/` and `/c28/`.

**What to check (each notebook stops itself on a failed check):**
1. 02 – the real-calls scenario equals the backtest forecast (this check runs only when the backtest of that model exists, so run Step 1's backtest first).
2. 03_02 / 04_02 – no territory above its call limit (40 existing writers, 6 new writers); look at how many doctors got 0 / 1 / 2 calls.
3. 03_03 – capped existing-writer list (35 per territory) and the called / not-called summary.
4. 04_04 – conversion of predicted new writers, called vs not called.
5. 05 – combined rows = existing-writer rows + new-writer rows.

**Quick test (about 20 minutes)** with the 1,000-doctor test model: MODEL_DIR = `.../all_hcps_top1500_from_all_hcps_24_train_months_smoke/xgb_tweedie_optuna_v1/`, SMOKE_HCPS = 1000, TOP_FIXED_EXISTING_WRITERS = 20. This passed on 7 Dec (job run 70102047392050, all 20 tasks).

## What changed from 3.0
See `F2F_Optimization_3_0_vs_3_1_before_after.md` in this folder (plain-language, notebook by notebook, with the open points).

## Feature views (separate)
The 7 Dec refresh of the claims feature views (job 1010893614518587, run 284601335708194, old stage rule 3.0): for the lab view the new data was written (5,165,985 rows, 199,117 doctors, 28 cohorts, key kept), but the step after the write failed with “no MANAGE permission” because the feature tables are owned by Sehar. The other views were still running on the evening of 7 Dec and will most likely stop at the same step. Either Sehar runs that job, or ownership / MANAGE is granted to the person running it; then repair the failed tasks of that run with HCP_ALLOW_OVERWRITE = true. NB07 (cohort sets) only runs after NB01–NB06 succeed.
