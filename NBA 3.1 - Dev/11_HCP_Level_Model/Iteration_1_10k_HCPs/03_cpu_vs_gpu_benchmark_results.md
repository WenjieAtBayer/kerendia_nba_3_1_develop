# NBA 3.1 - CPU vs GPU Benchmark Results (LightGBM Tweedie)

Source notebook: `03_nba_3_1_cpu_vs_gpu_benchmark`
Results folder: `/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/hcp_level_model/dev_pipeline/notebook_output/combined_2026_11_26_full/modelling/10k_hcps_top1500_from_all_hcps_5_train_months/benchmark_cpu_vs_gpu/`
(`results_cpu_4_cores.csv`, `results_gpu_nvidia_a10g.csv`, `gpu_memory_check_gpu_nvidia_a10g.csv`)

## Setup

* Training data: 240,000 rows (c1-c24) x 1,511 features; scoring on c25-c26
* Fixed 100 trees (no early stopping), NBA 3.0 settings
* Computes: Serverless CPU (4 cores) and Serverless GPU (NVIDIA A10G, 16 host cores)

## Latency per run (seconds)

| Compute | Library | Device | Data prep | Train (100 trees) | Predict | Total | Train speed vs LightGBM Serverless CPU | DBU per 1 hour | DBUs (total) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Serverless CPU (4 cores) | LightGBM | cpu | 42.2 | 134.8 | 4.69 | 181.7 | 1.00x (baseline) | in annual plan | in annual plan |
| Serverless CPU (4 cores) | XGBoost | cpu | 50.4 | 374.8 | 0.22 | 425.4 | 0.36x | in annual plan | in annual plan |
| Serverless GPU (A10G, 16 cores) | LightGBM | cpu | 14.3 | 39.6 | 0.06 | 54.0 | 3.40x | 20.0 | 0.300 |
| Serverless GPU (A10G, 16 cores) | XGBoost | cpu | 7.7 | 68.7 | 0.03 | 76.4 | 1.96x | 20.0 | 0.425 |
| Serverless GPU (A10G, 16 cores) | XGBoost | cuda | 7.3 | 5.1 | 0.14 | 12.5 | 26.4x | 20.0 | 0.070 |
| Serverless GPU (A10G, 16 cores) | LightGBM | gpu (OpenCL) | failed | failed | failed | - | No OpenCL device found | 20.0 | - |
| Serverless GPU (A10G, 16 cores) | LightGBM | cuda | failed | failed | failed | - | CUDA tree learner not enabled in the pip build | 20.0 | - |

Total = data prep + train + predict. DBUs = total seconds / 3600 x 20 DBU/hr (1x A10G). Serverless CPU is covered by the standard one-time annual plan, so $0 incremental. See the DBU and cost section below for rates and sources.

## Ranking agreement (validation months c25-c26)

| Compute | Library | Device | Corr vs LightGBM CPU | Top-10% overlap vs LightGBM CPU | New-writer capture at top 10% |
| --- | --- | --- | --- | --- | --- |
| Serverless CPU (4 cores) | LightGBM | cpu | 1.0000 | 1.000 | 0.2366 |
| Serverless CPU (4 cores) | XGBoost | cpu | 0.9925 | 0.923 | 0.2366 |
| Serverless GPU (A10G) | LightGBM | cpu | 1.0000 | 1.000 | 0.2366 |
| Serverless GPU (A10G) | XGBoost | cpu | 0.9925 | 0.923 | 0.2366 |
| Serverless GPU (A10G) | XGBoost | cuda | 0.9907 | 0.9225 | 0.2214 |

## GPU memory check at all-HCP size (XGBoost CUDA, 20 trees)

| Repeats | Rows | GPU peak (GB) | GPU total (GB) | Host peak (GB) | Data prep (s) | Train per 100 trees (s) |
| --- | --- | --- | --- | --- | --- | --- |
| 4 | 960,000 | 3.0 | 22.5 | 7.8 | 30.0 | 9.0 |
| 12 | 2,880,000 | 5.5 | 22.5 | 13.5 | 89.0 | 18.0 |
| 30 | 7,200,000 | 20.8 | 22.5 | 27.9 | 224.0 | 38.0 |

## Key findings

* Fastest training: XGBoost CUDA on A10G, 5.1 s per 100 trees: 26x faster than LightGBM on Serverless CPU, 7.8x faster than LightGBM on the 16 host cores, 13.5x faster than XGBoost CPU on the same machine.
* LightGBM GPU was not tested: the pip build of LightGBM 4.7.0 has neither OpenCL nor CUDA support on this compute.
* LightGBM CPU gives identical predictions on both computes (corr 1.0); the 3.4x gain on the GPU compute comes only from 16 vs 4 cores.
* XGBoost CUDA ranks almost the same as LightGBM CPU (corr 0.991, 92% top-10% overlap), but new-writer capture drops from 0.2366 to 0.2214.
* The full all-HCP training set (~7.2M rows x 1,511 features) fits on one A10G, but peak memory is 20.8 of 22.5 GB (little headroom); training takes about 38 s per 100 trees.

## DBU and cost calculation (from measured run time)

Workspace cloud: AWS.

Formulas:

* DBUs = run seconds / 3600 x DBU/hr
* Cost (USD) = DBUs x $/DBU

### Rates used

| Compute | DBU/hr | $/DBU | $/hr | Basis |
| --- | --- | --- | --- | --- |
| Serverless CPU (notebooks, 4 cores) | metered, not published | included | $0.00 incremental | Covered by the standard one-time annual plan (per team), so these runs add no extra cost |
| Serverless GPU, 1x A10G (low estimate) | 20.0 | $0.07 | $1.40 | 20 DBU/hr for 1x A10G and $0.07/DBU from the Databricks Model Serving pricing page |
| Serverless GPU, 1x A10G (high estimate) | 20.0 | $0.40 | $8.00 | 20 DBU/hr with the Databricks starting list price for interactive workloads ($0.40/DBU) |

The actual GPU $/DBU on this account sits in `system.billing.list_prices` or the contract (the current user has no access to `system.billing`). The low and high columns give the likely range.

### Per run (data prep + train + predict)

| Compute | Library / device | Run time (s) | DBUs | Cost low ($0.07/DBU) | Cost high ($0.40/DBU) |
| --- | --- | --- | --- | --- | --- |
| Serverless CPU (4 cores) | LightGBM cpu | 181.7 | in annual plan | $0.00 | $0.00 |
| Serverless CPU (4 cores) | XGBoost cpu | 425.4 | in annual plan | $0.00 | $0.00 |
| Serverless GPU (A10G) | LightGBM cpu | 54.0 | 0.300 | $0.021 | $0.120 |
| Serverless GPU (A10G) | XGBoost cpu | 76.4 | 0.425 | $0.030 | $0.170 |
| Serverless GPU (A10G) | XGBoost cuda | 12.5 | 0.070 | $0.005 | $0.028 |
| Serverless GPU (A10G) | All 3 benchmark runs | 142.9 | 0.794 | $0.056 | $0.318 |

### Training only (100 trees)

| Compute | Library / device | Train (s) | DBUs | Cost low ($0.07/DBU) | Cost high ($0.40/DBU) |
| --- | --- | --- | --- | --- | --- |
| Serverless CPU (4 cores) | LightGBM cpu | 134.8 | in annual plan | $0.00 | $0.00 |
| Serverless CPU (4 cores) | XGBoost cpu | 374.8 | in annual plan | $0.00 | $0.00 |
| Serverless GPU (A10G) | LightGBM cpu | 39.6 | 0.220 | $0.015 | $0.088 |
| Serverless GPU (A10G) | XGBoost cpu | 68.7 | 0.382 | $0.027 | $0.153 |
| Serverless GPU (A10G) | XGBoost cuda | 5.1 | 0.028 | $0.002 | $0.011 |

### GPU memory check runs (data prep + 20 trees)

| Rows | Run time (s) | DBUs | Cost low ($0.07/DBU) | Cost high ($0.40/DBU) |
| --- | --- | --- | --- | --- |
| 960,000 | 31.8 | 0.177 | $0.012 | $0.071 |
| 2,880,000 | 92.6 | 0.514 | $0.036 | $0.206 |
| 7,200,000 | 231.6 | 1.287 | $0.090 | $0.515 |
| Total | 356.0 | 1.978 | $0.138 | $0.791 |

### Totals and projections

| Item | Run time | DBUs | Cost low ($0.07/DBU) | Cost high ($0.40/DBU) |
| --- | --- | --- | --- | --- |
| All Serverless CPU benchmark runs | 607.1 s | in annual plan | $0.00 | $0.00 |
| All GPU runs in this benchmark (benchmark + memory check) | 498.9 s | 2.772 | $0.194 | $1.109 |
| Full all-HCP XGBoost CUDA fit, 1,000 trees (projected: 224 s data + 380 s train) | 604 s | 3.36 | $0.235 | $1.342 |
| 1 hour of an open Serverless GPU session (incl. idle) | 1 h | 20.0 | $1.40 | $8.00 |

### Takeaways

* Serverless CPU runs add no extra cost (annual plan), so CPU stays the default for routine training and scoring.
* The GPU is a pay-as-you-go cost, but small per model: about $0.005 to $0.03 for the 100-tree benchmark fit and about $0.24 to $1.34 for a full all-HCP 1,000-tree fit.
* The main GPU cost risk is session time, not training time: an idle GPU session costs $1.40 to $8.00 per hour. Detach or stop the GPU compute when done.
* GPU is worth paying for only when speed matters (e.g. the full 7.2M-row all-HCP set or hyperparameter searches); for the 10k-HCP sample, LightGBM on Serverless CPU (\~3 min, $0 incremental) is enough.

### Caveats

* Only the timed code is counted. Billing also includes compute startup, package install, and idle time, so billed GPU DBUs will be higher.
* The 20 DBU/hr A10G rate comes from the Model Serving pricing page; the Serverless GPU (AI Runtime) SKU may be priced differently on this account.
* To replace these estimates with billed figures, query `system.billing.usage` filtered on `usage_metadata.notebook_id = '534849951718809'` joined to `system.billing.list_prices` on `sku_name` (needs access to `system.billing`).
