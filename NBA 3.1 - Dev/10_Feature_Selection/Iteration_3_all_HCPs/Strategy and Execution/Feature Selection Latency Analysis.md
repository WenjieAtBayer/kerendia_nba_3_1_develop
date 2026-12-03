# NBA 3.1 Feature Selection (Iteration 3, all HCPs) - Latency and Cost Analysis: 12 vs 24 Cohorts per HCP

Job: Kerendia NBA 3.1 - Model-based feature selection on Serverless GPU (job 1021609739898059)

| Iteration | Job run ID | SAMPLE_NAME | Model notebook | Result |
| --- | --- | --- | --- | --- |
| 12 cohorts per HCP | 192575674837607 | all_hcps_12_train_months | 03_nba_3_1_model_based_selection | SUCCESS |
| 24 cohorts per HCP | 695146869752069 | all_hcps_24_train_months | 03b_nba_3_1_model_based_selection_v3 (memory-lean, COMPACT_TYPES=true) | SUCCESS |

Compute:

* Model tasks (writers, non_writers, all): Serverless GPU, 1x A10G (16 cores, 66.6 GB RAM), environment databricks_ai_v6, run one after another.
* DEVICE=cpu: LightGBM 4.7.0 trained on the 16 CPU cores of the GPU machine; the A10G itself was not used for training.
* compare task: standard Serverless (CPU).

Sources: `jobs get-run` task durations; `run_summary.json`, `memory.csv`, `rows_summary.csv` in `feature_selection/_sample_all_hcps_{12,24}_train_months/model_based/{writers,non_writers,all}/`.

## 1. Data size per model

| Model | Iteration | Candidate features | Train rows used | Test rows (c25-c26) | Best Tweedie power | Selected (Poisson / Tweedie) |
| --- | --- | --- | --- | --- | --- | --- |
| Writers | 12 cohorts | 9,818 | 270,178 | 56,817 | 1.1 | 88 / 99 |
| Writers | 24 cohorts | 9,816 | 540,355 | 56,817 | 1.1 | 134 / 138 |
| Non-writers | 12 cohorts | 9,103 | 178,780 | 532,635 | 1.5 | 239 / 199 |
| Non-writers | 24 cohorts | 9,123 | 357,300 | 532,635 | 1.3 | 490 / 139 |
| All HCPs | 12 cohorts | 11,114 | 236,079 | 589,452 | 1.5 | 171 / 234 |
| All HCPs | 24 cohorts | 11,111 | 472,292 | 589,452 | 1.5 | 281 / 395 |

Train rows used double from 12 to 24 cohorts for every model (non-writer rows are sampled at NON_NBRX_SHARE = 0.05).

## 2. Latency per task

| Iteration | Task | Compute | Setup (s) | Execution (s) | Execution (min) | DBU per 1 hour | DBUs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12 cohorts | model_writers | Serverless GPU (A10G) | 7 | 6,196 | 103.3 | 20.0 | 34.42 |
| 12 cohorts | model_non_writers | Serverless GPU (A10G) | 3 | 4,151 | 69.2 | 20.0 | 23.06 |
| 12 cohorts | model_all_hcps | Serverless GPU (A10G) | 36 | 5,925 | 98.8 | 20.0 | 32.92 |
| 12 cohorts | compare | Serverless CPU | 3 | 34 | 0.6 | in annual plan | in annual plan |
| 24 cohorts | model_writers | Serverless GPU (A10G) | 5 | 11,273 | 187.9 | 20.0 | 62.63 |
| 24 cohorts | model_non_writers | Serverless GPU (A10G) | 5 | 7,982 | 133.0 | 20.0 | 44.34 |
| 24 cohorts | model_all_hcps | Serverless GPU (A10G) | 7 | 11,544 | 192.4 | 20.0 | 64.13 |
| 24 cohorts | compare | Serverless CPU | 3 | 40 | 0.7 | in annual plan | in annual plan |

DBUs = execution seconds / 3600 x 20 DBU/hr (1x A10G).

## 3. Run totals

| Iteration | Job run wall time | GPU task time | GPU DBUs | Cost low ($0.07/DBU) | Cost high ($0.40/DBU) |
| --- | --- | --- | --- | --- | --- |
| 12 cohorts | 272.7 min (4.5 h) | 16,272 s (271.2 min, 4.52 h) | 90.40 | $6.33 | $36.16 |
| 24 cohorts | 514.4 min (8.6 h) | 30,799 s (513.3 min, 8.56 h) | 171.11 | $11.98 | $68.44 |
| 24 vs 12 | 1.89x | 1.89x | 1.89x | 1.89x | 1.89x |

Per model cost:

| Model | 12 cohorts DBUs | 12 cohorts cost | 24 cohorts DBUs | 24 cohorts cost | 24 vs 12 time |
| --- | --- | --- | --- | --- | --- |
| Writers | 34.42 | $2.41 - $13.77 | 62.63 | $4.38 - $25.05 | 1.82x |
| Non-writers | 23.06 | $1.61 - $9.22 | 44.34 | $3.10 - $17.74 | 1.92x |
| All HCPs | 32.92 | $2.30 - $13.17 | 64.13 | $4.49 - $25.65 | 1.95x |

Rates:

* Serverless GPU 1x A10G: 20 DBU/hr (Databricks published A10G rate, Model Serving pricing page). $/DBU range: $0.07 (Model Serving page) to $0.40 (starting list price for interactive workloads), i.e. $1.40 - $8.00 per hour.
* Serverless CPU (compare task): covered by the standard one-time annual plan, $0 incremental.
* Actual billed rates were not available (no access to `system.billing`); these are estimates from task execution time.

## 4. Where the time goes (minutes from task start, from memory.csv)

| Iteration | Model | Data loaded | LightGBM data built | Cross-validation (5 folds x Poisson + Tweedie, incl. Tweedie power search) | Final models + test scoring | End | Peak memory (GB of 66.6) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 12 cohorts | Writers | 16.6 | 19.9 | 80.6 | 1.1 | 101.6 | 35.0 |
| 12 cohorts | Non-writers | 11.5 | 13.9 | 51.5 | 2.0 | 67.5 | 23.7 |
| 12 cohorts | All HCPs | 9.1 | 12.7 | 82.6 | 2.1 | 97.4 | 34.9 |
| 24 cohorts | Writers | 11.6 | 17.6 | 166.3 | 2.3 | 186.4 | 41.6 |
| 24 cohorts | Non-writers | 8.5 | 12.1 | 116.9 | 2.4 | 131.6 | 33.9 |
| 24 cohorts | All HCPs | 10.8 | 18.3 | 169.4 | 3.0 | 191.0 | 44.1 |

Data loaded and LightGBM data built are cumulative minutes; cross-validation and final-model columns are durations.

## 5. Key findings

* Doubling the cohorts per HCP (2x train rows) cost 1.89x the time and DBUs: 4.5 h / 90 DBUs for 12 cohorts vs 8.6 h / 171 DBUs for 24 cohorts. Scaling is close to linear.
* Cross-validation is 76-89% of every model's time (76-85% at 12 cohorts, 89% at 24 cohorts); data loading and LightGBM data building take 12-20 min per model and barely grow with rows (03b's compact types made the 24-cohort writers load faster than the 12-cohort one: 11.6 vs 16.6 min).
* The all-HCPs and writers models are the most expensive (about 1.7 h each at 12 cohorts, 3.1-3.2 h at 24); non-writers is about 30% cheaper.
* Memory peaks rose from 35 GB to 44 GB (all HCPs), still within the 66.6 GB machine; the job description points to this memory need (35 GB for 12-cohort writers with notebook 03) as the reason for using the GPU machine.
* The GPU is billed but idle: with DEVICE=cpu, LightGBM uses only the 16 CPU cores, so the 20 DBU/hr A10G rate pays mainly for cores and RAM.
* Estimated cost per full run: $6 - $36 (12 cohorts) and $12 - $68 (24 cohorts); the compare step adds no incremental cost.

## 6. Options to reduce latency and cost

* DEVICE=cuda with the GPU LightGBM wheel (hcp_level_model/dev_pipeline/wheels/) would actually use the A10G; in the CPU vs GPU benchmark the GPU (XGBoost CUDA) trained 7.8x faster than LightGBM on the same 16 cores. Validate that selected features match before switching.
* Run the three model tasks in parallel, if the notebook confirms they do not read each other's outputs (not checked here; the job currently chains them on purpose, "Model steps run one after another"): wall time would drop to the slowest task (about 1.7 h at 12 cohorts, 3.2 h at 24) at about the same total DBUs, using three GPU machines at once.
* Fewer cross-validation folds or a smaller Tweedie power grid cut the dominant stage directly.

## 7. Top-100 features per category outputs

Built with the same method as the 5-month example (top 1,500 features by overall rank per loss, then the top 100 inside each CATEGORY; the method reproduces the 5-month files exactly). Columns: ITERATION, LOSS, CATEGORY, RANK_IN_CATEGORY, FEATURE, SUB_CATEGORY, OVERALL_RANK, MEAN_ABS_SHAP, FOLDS_BEATING_SHADOWS, SELECTED, PROTECTED_3_0.

| Iteration | File | Rows (Poisson + Tweedie) |
| --- | --- | --- |
| 12 cohorts | `_sample_all_hcps_12_train_months/model_based/top100_by_category/top100_by_category_all_hcps.csv` | 968 |
| 12 cohorts | `.../top100_by_category_writers.csv` | 915 |
| 12 cohorts | `.../top100_by_category_non_writers.csv` | 968 |
| 24 cohorts | `_sample_all_hcps_24_train_months/model_based/top100_by_category/top100_by_category_all_hcps.csv` | 971 |
| 24 cohorts | `.../top100_by_category_writers.csv` | 941 |
| 24 cohorts | `.../top100_by_category_non_writers.csv` | 983 |

SELECTED = True counts in these files can be lower than the run's selected totals, because selected features outside the top 100 of their category (or outside the top 1,500) are not listed.
