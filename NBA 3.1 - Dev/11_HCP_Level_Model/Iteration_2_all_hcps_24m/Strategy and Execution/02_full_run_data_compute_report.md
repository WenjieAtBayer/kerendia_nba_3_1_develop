# NBA 3.1 HCP model, iteration 2 - full run: data, compute, cost and latency

* Job: `Kerendia NBA 3.1 - HCP model iteration 2 (all HCPs, XGBoost Tweedie, Optuna GPU)` (job_id 663256284644687)
* Full run: 1061922827925639 (started 2026-12-03; task `model_data`, then `xgb_optuna`)
* Model: one XGBoost Tweedie model for **all HCPs**, every row of writers and non-writers (`NON_NBRX_SHARE = 1`, weight 1), top 1,000 features by mean |SHAP| from the 12-month 5-model run (`_full_rows_c2`).

## 1. Data

### 1.1 What one record is

One record = **one HCP in one month (cohort)**, with 1,000 features describing the HCP's history up to that month and the target: Kerendia NBRx in that month's prediction window. All 294,726 HCPs appear in every month c1-c26, so nothing is sampled or removed (294,726 x 26 = 7,662,876 records). The backtest months c27-c28 are never loaded.

Each record also carries a writer status for that month (`IS_EXISTING_WRITER`, from the target table). It is used only to report results, never to filter rows:

* **Existing-writer record**: the HCP had already written Kerendia before that month.
* **Non-writer record**: the HCP had not written Kerendia so far.
* **New-writer record**: a non-writer record with NBRx > 0, i.e. the month an HCP writes Kerendia for the first time. It is a subset of non-writer records, not a third group.

The status belongs to the month, not the HCP: an HCP can be a non-writer for many months, become a new writer in one month, and be an existing writer in every month after.

### 1.2 How the months are used

The months are split in time, so the model is always judged on months it has not seen:

| Set | Cohorts | Used for | HCPs | Records |
| --- | --- | --- | --- | --- |
| Tuning fit | c1-c22 | Training each Optuna trial | 294,726 | 6,483,972 |
| Tuning score | c23-c24 | Early stopping, pruning and the score that picks the best trial | 294,726 | 589,452 |
| **Final training** | **c1-c24** | Refit of the best settings (= tuning fit + tuning score) | **294,726** | **7,073,424** |
| **Validation** | **c25-c26** | One final, untouched evaluation | **294,726** | **589,452** |

c25-c26 play no part in any choice (features, settings or number of trees), so the validation scores are an honest estimate for new months.

### 1.3 What is inside each set

| Set | Records | Existing-writer records | Non-writer records | of which new writers | Records with NBRx > 0 | from existing writers | from new writers | Total NBRx |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuning fit c1-c22 | 6,483,972 | 486,147 (7.5%) | 5,997,825 (92.5%) | 28,985 | 112,361 (1.73%) | 83,376 (74.2%) | 28,985 (25.8%) | 170,573 |
| Tuning score c23-c24 | 589,452 | 54,208 (9.2%) | 535,244 (90.8%) | 3,552 | 12,571 (2.13%) | 9,019 (71.7%) | 3,552 (28.3%) | 18,798 |
| **Final training c1-c24** | **7,073,424** | 540,355 (7.6%) | 6,533,069 (92.4%) | 32,537 | 124,932 (1.77%) | 92,395 (74.0%) | 32,537 (26.0%) | 189,371 |
| **Validation c25-c26** | **589,452** | 56,817 (9.6%) | 532,635 (90.4%) | 3,809 | 13,291 (2.25%) | 9,482 (71.3%) | 3,809 (28.7%) | 19,684 |
| Total c1-c26 | 7,662,876 | 597,172 (7.8%) | 7,065,704 (92.2%) | 36,346 | 138,223 (1.80%) | 101,877 (73.7%) | 36,346 (26.3%) | 209,055 |

Percentages: writer status as a share of records; NBRx records as a share of all records; "from existing / new writers" as a share of NBRx records.

### 1.4 What this means for the model

* **NBRx is rare**: only about 1.8% of HCP-months have any NBRx. This is why the model uses a Tweedie loss (many zeros, a few positive counts) and is judged on ranking metrics such as top-10% capture, not only on error size.
* **Most months are non-writer months** (about 92%), but most NBRx comes from existing writers (about 74% of NBRx records). New writers, the conversion events that matter most for targeting, are about a quarter of NBRx records: 32,537 in training and 3,809 in validation.
* **New writing is very rare among non-writers**: 0.50% of non-writer months in training and 0.72% in validation turn into a first NBRx.
* **The later months are slightly richer**: validation has more existing writers (9.6% vs 7.6% of records) and more NBRx records (2.25% vs 1.77%) than training, consistent with Kerendia writing growing over time. The tuning score months c23-c24 are already close to validation (9.2% and 2.13%), so the trials are scored on months that look like the validation months.
* **The sets add up**: existing-writer + non-writer records = all records; NBRx records = from existing writers + from new writers; tuning fit + tuning score = final training; final training + validation = total.

## 2. Hyperparameter tuning

### 2.1 The study

| Item | Value |
| --- | --- |
| Trials in the study | **60** (smoke test: 4) |
| Trials at a time | 4, one per L40S GPU (about 15 rounds of 4) |
| Sampler | Optuna TPE, seed 42, searches the parameters jointly (`multivariate=True`); the first 10 trials are random to explore the space |
| Pruner | Median pruner: after the first 8 completed trials, a trial is stopped if it is worse than the median of earlier trials at the same round; never before round 300, checked every 25 rounds |
| Each trial | Trains on c1-c22, early-stops on c23-c24 (up to 3,000 trees, stops after 100 rounds without improvement) |
| Trial score (minimised) | Poisson deviance on c23-c24 (comparable across Tweedie powers) |
| Final model | Best trial's parameters, refit on c1-c24 with 1.1 x the best number of trees, scored once on c25-c26 |
| Failed trials | GPU / XGBoost errors are recorded and skipped; at least half of the trials must complete |

### 2.2 Hyperparameters in the current run

Tuned by Optuna:

| Hyperparameter | Range | Scale | What it controls |
| --- | --- | --- | --- |
| `eta` (learning rate) | 0.01 - 0.1 | log | Step size per tree; lower means more trees |
| `max_depth` | 4 - 10 | integer | Maximum depth of a tree |
| `max_leaves` | 31 - 255 | integer | Maximum leaves per tree (leaf-wise growth) |
| `min_child_weight` | 1 - 200 | log | Minimum hessian weight (data volume) in a leaf; higher means simpler trees |
| `subsample` | 0.5 - 1.0 | linear | Share of rows used per tree |
| `colsample_bytree` | 0.3 - 1.0 | linear | Share of the 1,000 features used per tree |
| `reg_alpha` (L1) | 0.001 - 10 | log | L1 penalty on leaf values |
| `reg_lambda` (L2) | 0.001 - 10 | log | L2 penalty on leaf values |
| `tweedie_variance_power` | 1.1 - 1.9 | linear | Tweedie shape: near 1 behaves like Poisson counts, near 2 like Gamma |

Number of trees: not searched directly; set by early stopping (up to 3,000, patience 100).

Fixed:

| Setting | Value |
| --- | --- |
| `objective` | `reg:tweedie` |
| `eval_metric` | `poisson-nloglik` (on c23-c24, for early stopping and pruning) |
| `tree_method` / `grow_policy` | `hist` / `lossguide` |
| `max_bin` | 256 |
| `device` | `cuda:0` to `cuda:3` |
| `seed` | 42 |

### 2.3 Other potential hyperparameters (not in the current run)

| Hyperparameter | Suggested range | Why it could help | Priority |
| --- | --- | --- | --- |
| `max_delta_step` | 0 - 5 (0 = off) | Caps how far one tree can move a leaf. With about 98% zero months and a log link, leaves can jump to extreme values; XGBoost turns it on (0.7) for Poisson but not for Tweedie. Helps stability and calibration. | High |
| `gamma` (`min_split_loss`) | 0 - 5 (log, 0 allowed) | Minimum gain needed to split; stops splits that only fit noise across 1,000 features and few positive months. | High |
| `colsample_bynode` | 0.3 - 1.0 | Feature sampling at each split on top of `colsample_bytree`; decorrelates trees when many features are the same signal over different look-back windows. | High |
| `sampling_method` | `uniform` / `gradient_based` | GPU only. `gradient_based` keeps rows with large gradients (mostly NBRx months) and samples the many zero months, so a low `subsample` keeps the rare events and trials run faster. | High |
| `subsample` (wider) | 0.1 - 1.0 with `gradient_based`; 0.5 - 1.0 with `uniform` | Goes with `sampling_method`. | High (with the above) |
| `grow_policy` | `lossguide` / `depthwise` | Leaf-wise (LightGBM-style, with `max_leaves`) or level-wise (XGBoost default, with `max_depth`, often more stable). If added, tune `max_leaves` only for `lossguide` and `max_depth` only for `depthwise`. | Medium |
| `eta` (wider) | 0.005 - 0.1 | Lower rates often generalise better but need more trees; the tree cap would rise from 3,000 to about 5,000. | Medium |
| `max_bin` | 256 / 512 | Finer split points for counts and day-based features; about 2x memory and time. | Low |

Not recommended: `scale_pos_weight` (classification only), `num_parallel_tree` (random-forest hybrid), `colsample_bylevel` (mostly redundant with `colsample_bynode`), `base_score` (set from the data automatically).

Adding the four high-priority parameters takes the search from 9 to 12 dimensions; about **80 trials** would be needed for similar coverage. `gradient_based` sampling should make each trial faster and offset part of the extra time.

## 3. Cluster configuration

| Setting | Value |
| --- | --- |
| Policy | Job Compute (`00087C363DF8BC86`); `sats-databricks-prod-cluster-policy-usdsaaprd-us` is not visible to the job owner |
| Driver | g6e.12xlarge: 4 x NVIDIA L40S (48 GB each), 48 vCPU, 384 GB RAM, on-demand |
| Workers | 1 x i4i.4xlarge (16 vCPU, 128 GB), fixed, spot with fallback |
| Runtime | Databricks 18 LTS ML (GPU), Scala 2.13, standard engine |
| Availability zone | us-east-1b (us-east-1a had no g6e.12xlarge capacity) |
| Access mode | Single user |
| Parallelism | 4 Optuna trials at a time, one per GPU |

## 4. Expected latency (estimate)

| Step | Expected time | Basis |
| --- | --- | --- |
| Cluster start | ~6 min | Measured: 5.8 min setup on this run |
| 01: feature CSV + model table (7.66M x 1,000) | 15-30 min | Estimate |
| 02: load 7.66M x 1,000 into memory | 15-25 min | Estimate (smoke: 0.6 min for 52K rows) |
| 02: build 4 GPU copies of the tuning matrices | 5-15 min | Estimate |
| 02: 60 Optuna trials, 4 in parallel | 60-120 min | Scaled from the XGBoost A10G benchmark (5.1 s / 100 trees on 240K x 1,511) to 6.5M x 1,000 on L40S; not measured |
| 02: refit c1-c24, metrics, SHAP on 589K rows, saving | 15-30 min | Estimate |
| **Total** | **~2-3.5 h** | |

## 5. Expected cost (estimate)

Billing tables (`system.billing`) are not accessible to the job owner, so DBU rates are derived from the compute-page quotes shared earlier (i4i.8xlarge about 11.25 DBU/h; g6e.48xlarge driver about 39.5 DBU/h):

| Node | DBU/h (estimate) |
| --- | --- |
| g6e.12xlarge driver (one quarter to one half of g6e.48xlarge) | ~10-20 |
| 1 x i4i.4xlarge worker (half of i4i.8xlarge) | ~5.6 |
| **Cluster** | **~15.5-25.5** |

| Run time | DBUs (estimate) |
| --- | --- |
| 2 h | ~31-51 |
| 3.5 h | ~54-89 |

* AWS EC2 is billed separately: g6e.12xlarge on-demand roughly a quarter of the g6e.48xlarge list price ($30.13/h), about $7-8/h, plus the spot worker; about $15-30 for the run (estimate).
* For comparison, the two quoted configurations (2-6 i4i.8xlarge workers) were 54-99 DBU/h (r6id.32xlarge driver) and 62-107 DBU/h (g6e.48xlarge driver).
* Actual DBUs and run time will be taken from the run once it finishes (or from the billing tables by someone with access).

## 6. Smoke test (passed)

Run 887498986887016: 2,000 HCPs (52,000 records), 1,000 features, 4 trials (one per GPU, all complete), reload checks 0 difference, SHAP additivity 1.9e-6, validation metrics recomputed from saved predictions matched.
