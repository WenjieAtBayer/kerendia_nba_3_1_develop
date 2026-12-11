# Databricks notebook source
# DBTITLE 1,Title
# MAGIC %md
# MAGIC # NBA 3.1 Single-Model SHAP Importance on the Test Months (c25-c26), feature view source + business-protected + MMIT features
# MAGIC
# MAGIC **Update 2026-12-10 (step 2).** New defaults: `FV_TABLE` = `kerendia_nba_3_1.fv_combined_physician_data_test` (base feature view + 44 step 2 features); `FV_DICTIONARY_PATH` = `combined_2026_12_10_step2_full/hcp_combined/kerendia_nba_3_1_hcp_feature_dictionary` (17,481 features). Outputs go to `OUT_RUN_NAME` (default `combined_2026_12_10_step2_full`; empty = `RUN_NAME`) while all inputs stay under `RUN_NAME` (`combined_2026_11_26_full`). With `STEP2_FEATURES_CSV` empty, the new non-MMIT feature-view features are added automatically as `step2_new` (protected). The 103 MMIT features now also count as `BUSINESS_PROTECTED` (`BP_INDICATION` = `MMIT`). Features in `BLOCK_FEATURES_CSV` (default `combined_2026_12_10_step2_full/feature_selection/block_race_features.csv`: 12 race features, TERR_SDOH_WHITE / HISPANIC, COUNTY_SDOH_WHITE and 9 ACS race / race-poverty shares) are removed from every candidate group before shadows are drawn; copy saved as `blocked_features.csv`. Expected candidates: 11,061 + 68 + 103 + 44 - 12 = **11,264**. To repeat the earlier run, type the base table, the `combined_2026_12_02_fv` dictionary, `combined_2026_11_26_full` and an empty block list into the boxes.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC **03d_fv (clone of `03d_bp`, 2026-12-08).** Features are read from the UC feature view `FV_TABLE` (default `ph-com-ai-us-prod-catalog-2553213839599380.kerendia_nba_3_1.fv_combined_physician_data`), with CATEGORY / SUB_CATEGORY from its dictionary `FV_DICTIONARY_PATH` (`combined_2026_12_02_fv`). The old sampled table is used **only for row keys** (`SPLIT`, `SAMPLE_GROUP`, `IS_EXISTING_WRITER`, `WEIGHT_*`), joined on `HCP_COHORT_ID`, so the rows are the same as in 03d / 03d_bp and the C27-C28 holdout is left out. Candidates = statistical candidates that exist in the feature view (24-month sample: 11,111 - 50 = 11,061) + business features not in that list (68) + the **103 MMIT features** (Market access / MMIT plan / geo access, new in the feature view, all protected) = **11,232**. The 50 statistical candidates the feature view lacks (SGLT2 / Farxiga / Jardiance NBRx count and share) are dropped and listed in `missing_from_fv_statistical_50.csv`. Output tag defaults to `_single_24m_fv` (must contain `_fv`); outputs add `MMIT_PROTECTED`, `SOURCE_GROUP`, `mmit_tier_counts.csv`, `candidate_counts_by_category.csv`, `candidate_features.csv`. Smoke test = first 200 candidates + every business and MMIT feature. Optional `TRAIN_COHORTS` (e.g. `c20,c21,c22,c23,c24`) limits the training cohorts; empty = all; the test months c25-c26 are unchanged.
# MAGIC
# MAGIC ---
# MAGIC
# MAGIC
# MAGIC **03d_bp (clone of `03d_nba_3_1_single_model_shap_test_months`, 2026-12-07).** Same method as 03d, but the candidates are the statistical lists **plus the business-protected HF / SGLT2 / T1D features** from `BUSINESS_PROTECT_CSV` (default `{STAT_DIR}business_protection/hf_t1d_sglt2_protect_candidates.csv`; 24-month sample: 11,111 statistical + 68 new = 11,179). Protected features still face the shadow noise bar. Output tag defaults to `_single_24m_bp` (must contain `_bp`); the importance output has `BUSINESS_PROTECTED`, `BP_NEW`, `BP_DRUG`, `BP_INDICATION`, and `business_tier_counts.csv`. The smoke test uses the first 200 candidates plus every business feature. Shadows are drawn from the new candidate list, so they differ from the `_single_24m` run.
# MAGIC
# MAGIC One LightGBM Tweedie model on **all HCPs and every training cohort** (default sample `all_hcps_24_train_months`, all rows, all statistical candidates + 500 shadow features), then **exact TreeSHAP on every c25-c26 row**. Output: one row per feature (and shadow) with SHAP importance and a shadow-based verdict.
# MAGIC
# MAGIC **Method** (data loading, shadows, LightGBM settings and doctor groups are taken from `03c_nba_3_1_model_based_selection_v3_fast`):
# MAGIC 1. Load the training rows and the candidates into the compact table; add 500 shadows (shuffled copies of random candidates, same seed and draws as 03c).
# MAGIC 2. Number of trees: early stopping with the fold-1 doctors of 03c's doctor split held out (20% of HCPs); then **one refit on all HCPs** with best iteration x 1.1. Tweedie power `TWEEDIE_POWER` (default 1.3, the 12-month winner).
# MAGIC 3. Save the model (`model.txt`) and log it to MLflow; reload it both ways and check identical predictions and SHAP. Also load the logged 12-month model and reproduce its saved test predictions.
# MAGIC 4. Load c25-c26 (all rows); test shadows = the source column shuffled across test rows (seed 43). SHAP of the **MLflow-reloaded** model in chunks of `SHAP_CHUNK` rows; keep only totals (overall, per cohort, per writer flag, per HCP).
# MAGIC 5. **Noise bar** = highest mean |SHAP| among the shadows (99th percentile also reported). 200 bootstrap resamples of HCPs give `P_BEATS_BAR`, `P_BEATS_P99` and 95% intervals.
# MAGIC    * **Strong**: beats the bar in c25 and in c26, and `P_BEATS_BAR` >= 0.95
# MAGIC    * **Moderate**: not Strong, `P_BEATS_P99` >= 0.95
# MAGIC    * **Weak**: not above, `P_BEATS_BAR` > 0 or `P_BEATS_P99` >= 0.5
# MAGIC    * **Noise**: the rest
# MAGIC
# MAGIC **Smoke test**: `SMOKE_TEST = true` or an `OUT_TAG` ending in `_smoke` runs everything on 2,000 random HCPs, the first 200 candidates, 50 shadows, at most 30 trees and 20 bootstraps.
# MAGIC
# MAGIC **Caveat**: c25-c26 are new months of HCPs the model trained on (not new HCPs); HCP-specific history can look stronger. Shadows face the same effect.
# MAGIC
# MAGIC Outputs: `feature_selection/_sample_<SAMPLE_NAME>/model_based<OUT_TAG>/all/`.

# COMMAND ----------

# DBTITLE 1,0. Install LightGBM (and scikit-learn>=1.6 for serverless)
# MAGIC %pip install lightgbm==4.7.0 "scikit-learn>=1.6"
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

# DBTITLE 1,1. Setup: parameters, paths and settings
import numpy as np, pandas as pd, json, os, time, gc, subprocess, warnings
import lightgbm as lgb
import mlflow
import scipy.sparse as sp
from sklearn.model_selection import GroupKFold
from pyspark.sql import functions as F

# Job-level parameters of job 1021609739898059 arrive as widgets of the same names
dbutils.widgets.text("RUN_NAME", "combined_2026_11_26_full")
dbutils.widgets.text("SAMPLE_NAME", "all_hcps_24_train_months")
dbutils.widgets.text("STAT_VERSION", "statistical_v2")
dbutils.widgets.text("NON_NBRX_SHARE", "1.0")
dbutils.widgets.dropdown("WRITE_OUTPUT", "true", ["true", "false"])
dbutils.widgets.dropdown("COMPACT_TYPES", "true", ["true", "false"])
dbutils.widgets.text("DS_BLOCK_COLS", "0")
dbutils.widgets.text("OUT_TAG", "_single_24m_fv")
dbutils.widgets.text("DEVICE", "cpu")
# 03d settings
dbutils.widgets.text("TWEEDIE_POWER", "1.3")
dbutils.widgets.dropdown("THREADS", "physical", ["physical", "all"])
dbutils.widgets.text("LOAD_CHUNK", "2000")
dbutils.widgets.dropdown("SMOKE_TEST", "false", ["true", "false"])
dbutils.widgets.text("N_BOOT", "200")
dbutils.widgets.text("SHAP_CHUNK", "20000")
# 03d_bp: business-protected features (HF / SGLT2 / T1D) added to the statistical candidates; empty = default path under STAT_DIR
dbutils.widgets.text("BUSINESS_PROTECT_CSV", "")
# 03d_fv: features come from the UC feature view; its own feature dictionary gives CATEGORY / SUB_CATEGORY
# 10 Dec 2026: default = the _test feature view (base table + the 44 step 2 features)
dbutils.widgets.text("FV_TABLE", "ph-com-ai-us-prod-catalog-2553213839599380.kerendia_nba_3_1.fv_combined_physician_data_test")
dbutils.widgets.text("FV_DICTIONARY_PATH", "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/"
                     "hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_10_step2_full/hcp_combined/kerendia_nba_3_1_hcp_feature_dictionary")
# Training cohorts to use, comma-separated (e.g. c20,c21,c22,c23,c24); empty = all training cohorts. Test months are unchanged.
dbutils.widgets.text("TRAIN_COHORTS", "")
# 10 Dec 2026 (feature selection step 2). Empty / default values = the earlier 03d_fv run, unchanged.
# STEP2_FEATURES_CSV: CSV with a FEATURE column; these new features are added to the candidates (like the MMIT group)
dbutils.widgets.text("STEP2_FEATURES_CSV", "")
# OUT_VERSION: appended to the output folder name, e.g. "_v2" -> .../model_based<OUT_TAG>/all_v2/
dbutils.widgets.text("OUT_VERSION", "")
# Model size: a lower learning rate gives more trees, a lower min_child_samples lets rare features split
dbutils.widgets.text("LEARNING_RATE", "0.05")
dbutils.widgets.text("MIN_CHILD_SAMPLES", "100")
# OUT_RUN_NAME: run folder for the outputs (inputs stay on RUN_NAME); empty = RUN_NAME
dbutils.widgets.text("OUT_RUN_NAME", "combined_2026_12_10_step2_full")
# BLOCK_FEATURES_CSV: CSV with a FEATURE column; these features are removed from every candidate group (race features); empty = no block
dbutils.widgets.text("BLOCK_FEATURES_CSV", "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/"
                     "hcp_level_model/dev_pipeline/notebook_output/combined_2026_12_10_step2_full/feature_selection/block_race_features.csv")

SEGMENT        = "all"
RUN_NAME       = dbutils.widgets.get("RUN_NAME").strip()
SAMPLE_NAME    = dbutils.widgets.get("SAMPLE_NAME").strip()
STAT_VERSION   = dbutils.widgets.get("STAT_VERSION").strip().strip("/")
NON_NBRX_SHARE = float(dbutils.widgets.get("NON_NBRX_SHARE") or 1.0)
WRITE_OUTPUT   = dbutils.widgets.get("WRITE_OUTPUT") == "true"
COMPACT_TYPES  = dbutils.widgets.get("COMPACT_TYPES") == "true"
DS_BLOCK_COLS  = int(dbutils.widgets.get("DS_BLOCK_COLS") or 0)
OUT_TAG        = dbutils.widgets.get("OUT_TAG").strip()
DEVICE         = dbutils.widgets.get("DEVICE").strip() or "cpu"
TWEEDIE_POWER  = float(dbutils.widgets.get("TWEEDIE_POWER") or 1.3)
THREADS_MODE   = dbutils.widgets.get("THREADS")
LOAD_CHUNK     = int(dbutils.widgets.get("LOAD_CHUNK") or 2000)
# Smoke test: widget, or an OUT_TAG ending in _smoke (lets the job switch it with the OUT_TAG job parameter)
SMOKE          = dbutils.widgets.get("SMOKE_TEST") == "true" or OUT_TAG.endswith("_smoke")
N_BOOT         = 20 if SMOKE else int(dbutils.widgets.get("N_BOOT") or 200)
SHAP_CHUNK     = int(dbutils.widgets.get("SHAP_CHUNK") or 20000)
STEP2_FEATURES_CSV = dbutils.widgets.get("STEP2_FEATURES_CSV").strip()
OUT_VERSION        = dbutils.widgets.get("OUT_VERSION").strip()
LEARNING_RATE      = float(dbutils.widgets.get("LEARNING_RATE") or 0.05)
MIN_CHILD_SAMPLES  = int(dbutils.widgets.get("MIN_CHILD_SAMPLES") or 100)
OUT_RUN_NAME       = dbutils.widgets.get("OUT_RUN_NAME").strip() or RUN_NAME
BLOCK_FEATURES_CSV = dbutils.widgets.get("BLOCK_FEATURES_CSV").strip()
assert 0 < LEARNING_RATE <= 0.3 and MIN_CHILD_SAMPLES >= 1 and (OUT_VERSION == "" or OUT_VERSION.startswith("_"))
assert DEVICE == "cpu" and OUT_TAG.startswith("_single") and "_fv" in OUT_TAG and 0 < NON_NBRX_SHARE <= 1 and 1.0 < TWEEDIE_POWER < 2.0
assert SHAP_CHUNK > 0 and LOAD_CHUNK > 0 and N_BOOT > 0

VOL31 = "/Volumes/ph-com-ai-us-prod-catalog-2553213839599380/kerendia_nba_3/kerendia_nba_3_1_volume/"
DEV   = VOL31 + "hcp_level_model/dev_pipeline/notebook_output/"
COMBINED_DIR    = f"{DEV}{RUN_NAME}/hcp_combined/_sample_{SAMPLE_NAME}/"
COMBINED_PATH   = COMBINED_DIR + "kerendia_nba_3_1_hcp_selected_features_data"
DICTIONARY_PATH = COMBINED_DIR + "kerendia_nba_3_1_hcp_feature_dictionary"
TARGET_PATH     = VOL31 + "notebook_output/target_variable/target_variable"
FS_DIR   = f"{DEV}{RUN_NAME}/feature_selection/_sample_{SAMPLE_NAME}/"
STAT_DIR = f"{FS_DIR}{STAT_VERSION}/"
BUSINESS_PROTECT_CSV = (dbutils.widgets.get("BUSINESS_PROTECT_CSV").strip()
                        or f"{STAT_DIR}business_protection/hf_t1d_sglt2_protect_candidates.csv")
FV_TABLE           = dbutils.widgets.get("FV_TABLE").strip()
FV_DICTIONARY_PATH = dbutils.widgets.get("FV_DICTIONARY_PATH").strip()
FV_TABLE_SQL       = ".".join(f"`{p}`" for p in FV_TABLE.split("."))
# The old sampled table is used ONLY for the row keys (which rows, SPLIT, writer flag, weights); features come from FV_TABLE
SAMPLE_KEYS_PATH   = COMBINED_PATH
SAMPLE_KEY_COLS    = ["HCP_COHORT_ID", "SPLIT", "SAMPLE_GROUP", "IS_EXISTING_WRITER", "WEIGHT_GROUP", "WEIGHT_MONTH", "WEIGHT"]
EXPECTED_SAMPLE_ROWS = {"all_hcps_24_train_months": 7_662_876}.get(SAMPLE_NAME)
MMIT_CATEGORY, MMIT_SUB_CATEGORY = "Market access", "MMIT plan / geo access"
TRAIN_COHORT_LIST = [c.strip().lower() for c in dbutils.widgets.get("TRAIN_COHORTS").split(",") if c.strip()]
assert len(TRAIN_COHORT_LIST) == len(set(TRAIN_COHORT_LIST)), "TRAIN_COHORTS has repeated cohorts"
# Outputs go under OUT_RUN_NAME; inputs (sample keys, dictionaries, statistical lists, business CSV) stay under RUN_NAME
OUT_FS_DIR = f"{DEV}{OUT_RUN_NAME}/feature_selection/_sample_{SAMPLE_NAME}/"
OUT_DIR  = f"{OUT_FS_DIR}model_based{OUT_TAG}/{SEGMENT}{OUT_VERSION}/"
assert OUT_DIR.startswith(VOL31) and "kerendia_nba_3_volume" not in OUT_DIR
EXPERIMENT = "/Users/patricio.guledjian.ext@bayer.com/kerendia_nba_3_1_model_based_selection"
# Logged 12-month model (03c v3c, _full_rows_c2) and its saved outputs, used for the load check
OLD_MODEL_URI = "models:/m-3075261c89354b4d8de7d70704227b6c"
OLD_DIR       = f"{DEV}{RUN_NAME}/feature_selection/_sample_all_hcps_12_train_months/model_based_full_rows_c2/all/"
OLD_COMBINED  = f"{DEV}{RUN_NAME}/hcp_combined/_sample_all_hcps_12_train_months/kerendia_nba_3_1_hcp_selected_features_data"

SEGMENT_GROUPS = {"all": ["writers", "non_writers"]}
WRITER_FLAG    = {"writers": True, "non_writers": False}
N_SHADOW   = 50 if SMOKE else 500
SMOKE_HCPS, SMOKE_FEATURES = 2000, 200
MAX_ROUNDS, EARLY_STOP, REFIT_ROUNDS_FACTOR = (30, 10, 1.1) if SMOKE else (3000, 100, 1.1)
PRED_CHUNK = 50000
TOP_SHARES = [0.05, 0.10, 0.20]
SEED = 42

def usable_cores():
    n = len(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else (os.cpu_count() or 1)
    try:
        quota, period = open("/sys/fs/cgroup/cpu.max").read().split()
        if quota != "max":
            n = min(n, max(1, int(int(quota) // int(period))))
    except Exception:
        pass
    return max(1, n)
def threads_per_core():
    try:
        info = open("/proc/cpuinfo").read().splitlines()
        sib = next(int(l.split(":")[1]) for l in info if l.startswith("siblings"))
        cores = next(int(l.split(":")[1]) for l in info if l.startswith("cpu cores"))
        return max(1, sib // max(1, cores))
    except Exception:
        return 1
LOGICAL_CORES = usable_cores()
THREADS_PER_CORE = threads_per_core()
N_THREADS = max(1, LOGICAL_CORES // THREADS_PER_CORE) if THREADS_MODE == "physical" else LOGICAL_CORES
# Same fixed parameters as 03c
# learning_rate / min_child_samples from the widgets (defaults 0.05 / 100 = 03c)
BASE_PARAMS = dict(learning_rate=LEARNING_RATE, num_leaves=63, max_depth=7, min_child_samples=MIN_CHILD_SAMPLES, bagging_fraction=0.8,
                   bagging_freq=1, feature_fraction=0.5, lambda_l1=1.0, lambda_l2=1.0, max_bin=255, force_col_wise=True,
                   verbosity=-1, seed=SEED, num_threads=N_THREADS, device_type=DEVICE)
PARAMS = dict(BASE_PARAMS, objective="tweedie", metric="tweedie", tweedie_variance_power=TWEEDIE_POWER)
KEY_COLS = ["HCP_COHORT_ID", "PROVIDER_ID", "COHORT_ID", "SPLIT", "IS_EXISTING_WRITER", "WEIGHT"]

def _proc_gb(field):
    for line in open("/proc/self/status"):
        if line.startswith(field):
            return int(line.split()[1]) / 1e6
    return float("nan")
def _memory_limit_gb():
    try:
        v = open("/sys/fs/cgroup/memory.max").read().strip()
        if v != "max":
            return int(v) / 1e9
    except Exception:
        pass
    return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
MEM_LIMIT_GB = _memory_limit_gb()
MEM_LOG, T_START = [], time.time()
def mem(step):
    gc.collect()
    r = {"step": step, "memory_gb": round(_proc_gb("VmRSS:"), 1), "peak_memory_gb": round(_proc_gb("VmHWM:"), 1),
         "minutes": round((time.time() - T_START) / 60, 1)}
    MEM_LOG.append(r)
    print(f"  [memory] {step}: {r['memory_gb']} GB now, peak {r['peak_memory_gb']} GB of {MEM_LIMIT_GB:.0f} GB ({r['minutes']} min)")

print(f"SMOKE={SMOKE}  SAMPLE_NAME={SAMPLE_NAME}  TWEEDIE_POWER={TWEEDIE_POWER}  N_SHADOW={N_SHADOW}  N_BOOT={N_BOOT}  "
      f"MAX_ROUNDS={MAX_ROUNDS}  NON_NBRX_SHARE={NON_NBRX_SHARE}  WRITE_OUTPUT={WRITE_OUTPUT}")
print(f"LEARNING_RATE={LEARNING_RATE}  MIN_CHILD_SAMPLES={MIN_CHILD_SAMPLES}  STEP2_FEATURES_CSV={STEP2_FEATURES_CSV or '-'}")
print(f"machine: {LOGICAL_CORES} logical cores -> {N_THREADS} LightGBM threads, {MEM_LIMIT_GB:.0f} GB, lightgbm {lgb.__version__}")
print("Lists :", STAT_DIR)
print("Output:", OUT_DIR)
print("Block :", BLOCK_FEATURES_CSV or "-")
mem("start")

# COMMAND ----------

# DBTITLE 1,2. Candidate features: statistical lists in the feature view + business-protected + MMIT features
# Features: the UC feature view. Row keys (which rows, SPLIT, writer flag, weights): the old sampled table, joined on HCP_COHORT_ID.
FEATURE_SOURCE = spark.table(FV_TABLE_SQL)          # load_matrix reads feature columns from here (rows chosen by HCP_COHORT_ID)
FV_COLUMNS = set(FEATURE_SOURCE.columns)
assert not set(SAMPLE_KEY_COLS[1:]) & FV_COLUMNS, "a sample key column is also in the feature view"
sample_keys = spark.read.format("delta").load(SAMPLE_KEYS_PATH).select(*SAMPLE_KEY_COLS)
combined = FEATURE_SOURCE.join(sample_keys, "HCP_COHORT_ID", "inner")   # keys + features, sample rows only (no C27-C28 holdout)
n_rows, n_ids = combined.count(), combined.select("HCP_COHORT_ID").distinct().count()
assert n_rows == n_ids == sample_keys.count(), "sample rows missing from the feature view, or repeated"
if EXPECTED_SAMPLE_ROWS:
    assert n_rows == EXPECTED_SAMPLE_ROWS, f"{n_rows:,} rows, expected {EXPECTED_SAMPLE_ROWS:,}"
print(f"feature view {FV_TABLE}: {len(FV_COLUMNS):,} columns; {n_rows:,} sample rows matched")
dictionary = spark.read.format("delta").load(FV_DICTIONARY_PATH).toPandas().set_index("FEATURE_NAME")
old_dictionary = spark.read.format("delta").load(DICTIONARY_PATH).select("FEATURE_NAME").toPandas()
assert dictionary.index.is_unique
lists = {g: pd.read_csv(f"{STAT_DIR}selected_features_{g}.csv") for g in SEGMENT_GROUPS[SEGMENT]}
for g, l in lists.items():
    assert l.FEATURE.is_unique, f"{g}: repeated features in the statistical list"
in_list = pd.DataFrame({g: pd.Series(True, index=l.FEATURE.values) for g, l in lists.items()}).fillna(False).astype(bool)
N_STAT_LISTED = len(in_list)
# Statistical candidates the feature view does not have (dropped; listed in missing_from_fv_statistical_50.csv)
STAT_MISSING_FROM_FV = sorted(set(in_list.index) - FV_COLUMNS)
in_list = in_list[in_list.index.isin(FV_COLUMNS)]
N_STAT_CANDIDATES = len(in_list)
STAT_CANDIDATES = set(in_list.index)
# Business-protected features (HF / SGLT2 / T1D): added to the candidates even if the clean-up removed them
BP = pd.read_csv(BUSINESS_PROTECT_CSV)
assert BP.FEATURE.is_unique and len(BP) > 0, "business list empty or with repeated features"
BP_CSV_SET = set(BP.FEATURE)                 # the business-protection CSV only (HF / SGLT2 / T1D)
BUSINESS_PROTECTED = set(BP_CSV_SET)         # MMIT features are added below (10 Dec 2026)
BP_DRUG = dict(zip(BP.FEATURE, BP.DRUG)); BP_INDICATION = dict(zip(BP.FEATURE, BP.INDICATION))
BP_NEW = sorted(BUSINESS_PROTECTED - set(in_list.index))   # not in the statistical lists
# Features in the feature view's dictionary but not in the old sample dictionary
NEW_IN_FV = set(dictionary.index[dictionary.index.isin(FV_COLUMNS)]) - set(old_dictionary.FEATURE_NAME)
# Step 2 new features (10 Dec 2026): from STEP2_FEATURES_CSV when given; when empty, every new feature-view feature
# that is not MMIT, not statistical and not in the business CSV (auto). All protected (always candidates).
STEP2_SOURCE = "csv" if STEP2_FEATURES_CSV else "auto"
STEP2_NEW = set(pd.read_csv(STEP2_FEATURES_CSV).FEATURE) if STEP2_FEATURES_CSV else set()
assert STEP2_NEW <= NEW_IN_FV, f"step 2 features not new in the feature view: {sorted(STEP2_NEW - NEW_IN_FV)[:10]}"
# MMIT market-access features: the other new features, all in the MMIT sub-category; all protected
_nm = dictionary.loc[sorted(NEW_IN_FV - STEP2_NEW)]
MMIT_PROTECTED = set(_nm.index[(_nm.CATEGORY == MMIT_CATEGORY) & (_nm.SUB_CATEGORY == MMIT_SUB_CATEGORY)])
if STEP2_SOURCE == "auto":
    STEP2_NEW = NEW_IN_FV - MMIT_PROTECTED - STAT_CANDIDATES - BP_CSV_SET
# New features that are neither MMIT nor step 2 are left out (only possible with a step 2 CSV)
NEW_LEFT_OUT = sorted(NEW_IN_FV - STEP2_NEW - MMIT_PROTECTED - STAT_CANDIDATES - BP_CSV_SET)
assert len(MMIT_PROTECTED) > 0 and (STEP2_FEATURES_CSV or not NEW_LEFT_OUT), \
    f"a new feature-view feature is not an MMIT market-access feature: {NEW_LEFT_OUT[:10]}"
assert not MMIT_PROTECTED & (STAT_CANDIDATES | BP_CSV_SET)
assert not STEP2_NEW & (STAT_CANDIDATES | BP_CSV_SET | MMIT_PROTECTED)
# 10 Dec 2026: MMIT features count as business-protected (MMIT_PROTECTED and SOURCE_GROUP=mmit are kept)
BUSINESS_PROTECTED = BP_CSV_SET | MMIT_PROTECTED
BP_DRUG.update({f: "MMIT" for f in MMIT_PROTECTED}); BP_INDICATION.update({f: "MMIT" for f in MMIT_PROTECTED})
# 10 Dec 2026: blocked features (race) are removed from every group, protected ones included, before shadows are drawn
if BLOCK_FEATURES_CSV:
    _blk = pd.read_csv(BLOCK_FEATURES_CSV)
    assert len(_blk) > 0 and _blk.FEATURE.is_unique, "block list empty or with repeated features"
    BLOCKED = set(_blk.FEATURE)
else:
    BLOCKED = set()
assert BLOCKED <= set(dictionary.index) and BLOCKED <= FV_COLUMNS, \
    f"blocked feature not in the dictionary or the feature view: {sorted(BLOCKED - (set(dictionary.index) & FV_COLUMNS))}"
N_BLOCKED = len(BLOCKED & (STAT_CANDIDATES | BUSINESS_PROTECTED | STEP2_NEW))
N_EXPECTED = N_STAT_CANDIDATES + len(BP_NEW) + len(MMIT_PROTECTED) + len(STEP2_NEW) - N_BLOCKED
STAT_CANDIDATES -= BLOCKED; BUSINESS_PROTECTED -= BLOCKED; MMIT_PROTECTED -= BLOCKED; STEP2_NEW -= BLOCKED
BP_NEW = [f for f in BP_NEW if f not in BLOCKED]
in_list = in_list[~in_list.index.isin(BLOCKED)]
N_STAT_CANDIDATES = len(STAT_CANDIDATES)
print(f"blocked ({BLOCK_FEATURES_CSV or '-'}): {len(BLOCKED)} listed, {N_BLOCKED} removed from the candidates: {sorted(BLOCKED)}")
in_list = in_list.reindex(sorted(STAT_CANDIDATES | BUSINESS_PROTECTED | MMIT_PROTECTED | STEP2_NEW), fill_value=False)
CANDIDATES = sorted(in_list.index)
assert set(CANDIDATES) <= FV_COLUMNS and set(CANDIDATES) <= set(dictionary.index), "candidate not in the feature view or its dictionary"
assert len(CANDIDATES) == N_STAT_CANDIDATES + len(BP_NEW) + len(MMIT_PROTECTED) + len(STEP2_NEW) == N_EXPECTED
assert not BLOCKED & set(CANDIDATES), "a blocked feature is still a candidate"
SOURCE_GROUP = {f: ("step2_new" if f in STEP2_NEW else "mmit" if f in MMIT_PROTECTED else "business_new" if f in BP_NEW
                    else "statistical") for f in CANDIDATES}
print(f"step 2 new features (protected, {STEP2_SOURCE}): {len(STEP2_NEW)}; new features left out: {len(NEW_LEFT_OUT)} {NEW_LEFT_OUT}")
CAND_DF = pd.DataFrame({"FEATURE": CANDIDATES,
                        "CATEGORY": dictionary.CATEGORY.reindex(CANDIDATES).values,
                        "SUB_CATEGORY": dictionary.SUB_CATEGORY.reindex(CANDIDATES).values,
                        "SOURCE_GROUP": [SOURCE_GROUP[f] for f in CANDIDATES],
                        "IN_WRITERS_LIST": in_list.writers.values, "IN_NON_WRITERS_LIST": in_list.non_writers.values,
                        "BUSINESS_PROTECTED": [f in BUSINESS_PROTECTED for f in CANDIDATES],
                        "MMIT_PROTECTED": [f in MMIT_PROTECTED for f in CANDIDATES],
                        "STEP2_NEW": [f in STEP2_NEW for f in CANDIDATES]})
COUNTS_DF = (CAND_DF.assign(statistical=CAND_DF.SOURCE_GROUP.eq("statistical"), business_new=CAND_DF.SOURCE_GROUP.eq("business_new"),
                            mmit=CAND_DF.SOURCE_GROUP.eq("mmit"), step2_new=CAND_DF.SOURCE_GROUP.eq("step2_new"), total=1)
             .groupby(["CATEGORY", "SUB_CATEGORY"])[["statistical", "business_new", "mmit", "step2_new", "total", "IN_WRITERS_LIST", "IN_NON_WRITERS_LIST", "BUSINESS_PROTECTED"]]
             .sum().astype(int).reset_index())
avail = dictionary[dictionary.index.isin(FV_COLUMNS)].groupby(["CATEGORY", "SUB_CATEGORY"]).size().rename("available_in_fv").reset_index()
COUNTS_DF = COUNTS_DF.merge(avail, on=["CATEGORY", "SUB_CATEGORY"], how="left").sort_values(["CATEGORY", "SUB_CATEGORY"]).reset_index(drop=True)
old_full = spark.read.format("delta").load(DICTIONARY_PATH).toPandas().set_index("FEATURE_NAME")
MISSING_DF = pd.DataFrame({"FEATURE": STAT_MISSING_FROM_FV,
                           "CATEGORY": old_full.CATEGORY.reindex(STAT_MISSING_FROM_FV).values,
                           "SUB_CATEGORY": old_full.SUB_CATEGORY.reindex(STAT_MISSING_FROM_FV).values,
                           "SOURCE_TABLE": old_full.SOURCE_TABLE.reindex(STAT_MISSING_FROM_FV).values,
                           "IN_WRITERS_LIST": [f in set(lists["writers"].FEATURE) for f in STAT_MISSING_FROM_FV],
                           "IN_NON_WRITERS_LIST": [f in set(lists["non_writers"].FEATURE) for f in STAT_MISSING_FROM_FV]})
PROTECTED_3_0 = set().union(*[set(l.FEATURE[l.PROTECTED.astype(bool)]) for l in lists.values()])
N_CANDIDATES_FULL = len(CANDIDATES)
if SMOKE:
    # first SMOKE_FEATURES candidates plus every business feature, so the smoke run tests the new features too
    CANDIDATES = sorted(set(CANDIDATES[:SMOKE_FEATURES]) | BUSINESS_PROTECTED | MMIT_PROTECTED | STEP2_NEW)
print(f"statistical: {N_STAT_LISTED:,} listed, {len(STAT_MISSING_FROM_FV)} not in the feature view (dropped), "
      f"{N_STAT_CANDIDATES:,} used; MMIT (protected): {len(MMIT_PROTECTED)}")
print(f"business list {BUSINESS_PROTECT_CSV}: {len(BP_CSV_SET)} features, {len(BP_NEW)} new; "
      f"business-protected incl. MMIT (after the block): {len(BUSINESS_PROTECTED)}")
CPOS    = {f: j for j, f in enumerate(CANDIDATES)}
FEAT_ID = {f: f"f{j:05d}" for j, f in enumerate(CANDIDATES)}   # LightGBM names (some real names contain '<')
P = len(CANDIDATES)
print({g: len(l) for g, l in lists.items()}, f"-> {N_CANDIDATES_FULL:,} candidates, {P:,} used")
display(pd.Series(dictionary.CATEGORY.reindex(CANDIDATES).values).value_counts().rename_axis("CATEGORY").reset_index(name="candidates"))

# COMMAND ----------

# DBTITLE 1,3. Rows: all training rows and the test months c25-c26
target = (spark.read.format("delta").load(TARGET_PATH)
          .select("HCP_COHORT_ID", F.col("KERENDIA_NBRX").cast("double").alias("TARGET_NBRX")))
keys = (combined.select(*KEY_COLS).join(target, "HCP_COHORT_ID", "left").toPandas()
        .sort_values("HCP_COHORT_ID").reset_index(drop=True))
keys.attrs = {}
assert keys.HCP_COHORT_ID.is_unique and keys.TARGET_NBRX.notna().all(), "duplicate rows or rows without a target"
keys = keys[keys.IS_EXISTING_WRITER.isin([WRITER_FLAG[g] for g in SEGMENT_GROUPS[SEGMENT]])].reset_index(drop=True)

rng = np.random.default_rng(SEED)   # same generator and first draw as 03c
tr = keys[keys.SPLIT == "train"].reset_index(drop=True)
if TRAIN_COHORT_LIST:   # 03d_fv: only the listed training cohorts
    have = set(tr.COHORT_ID.str.lower())
    missing = [c for c in TRAIN_COHORT_LIST if c not in have]
    assert not missing, f"TRAIN_COHORTS not found among the training cohorts: {missing}"
    tr = tr[tr.COHORT_ID.str.lower().isin(TRAIN_COHORT_LIST)].reset_index(drop=True)
    print(f"training cohorts limited to {TRAIN_COHORT_LIST}: {len(tr):,} rows")
has_nbrx = tr.TARGET_NBRX.values > 0
keep = has_nbrx | (rng.random(len(tr)) < NON_NBRX_SHARE)
tr["W"] = tr.WEIGHT * np.where(has_nbrx, 1.0, 1.0 / NON_NBRX_SHARE)
TRAIN = tr[keep].reset_index(drop=True)
TEST  = keys[keys.SPLIT == "test"].reset_index(drop=True)
if SMOKE:   # 2,000 random HCPs (own generator, so the main-run draws are not affected)
    smoke_ids = np.random.default_rng(SEED + 7).choice(np.sort(TRAIN.PROVIDER_ID.unique()), SMOKE_HCPS, replace=False)
    TRAIN = TRAIN[TRAIN.PROVIDER_ID.isin(smoke_ids)].reset_index(drop=True)
    TEST  = TEST[TEST.PROVIDER_ID.isin(smoke_ids)].reset_index(drop=True)
TEST = TEST.sort_values(["PROVIDER_ID", "COHORT_ID"]).reset_index(drop=True)

def describe(df, name, wcol):
    return {"rows": name, "n": len(df), "doctors": df.PROVIDER_ID.nunique(), "rows_with_nbrx": int((df.TARGET_NBRX > 0).sum()),
            "nbrx": float(df.TARGET_NBRX.sum()), "weighted_rows": float(df[wcol].sum()),
            "weighted_nbrx": float((df[wcol] * df.TARGET_NBRX).sum()), "writer_rows": int(df.IS_EXISTING_WRITER.sum())}
rows_summary = pd.DataFrame([describe(TRAIN, "train, used", "W"), describe(TEST, "test c25-c26", "WEIGHT")])
TEST_COHORTS = sorted(TEST.COHORT_ID.unique())
assert len(TEST_COHORTS) == 2, TEST_COHORTS
print("test cohorts:", TEST_COHORTS, " training cohorts:", TRAIN.COHORT_ID.nunique())
display(rows_summary)

# COMMAND ----------

# DBTITLE 1,4. Load the training data, add shadow features, build LightGBM's data copy and the fold-1 doctor split
# Compact table, LightGBM data copy and loader: copied from 03c (version 3) without change.
warnings.filterwarnings("ignore", message="Overriding the parameters from Reference Dataset")

class CompactMatrix:
    """Table held in blocks; each column in the smallest type that keeps every value exactly (uint8 / int16 / float32)."""
    TYPES = (np.uint8, np.int16, np.float32)
    def __init__(self, n_rows, n_cols):
        self.shape = (n_rows, n_cols)
        self.blocks = []
        self.where = np.full((n_cols, 2), -1, np.int64)
    def _put(self, arr, cols):
        self.blocks.append((arr, np.asarray(cols, np.int64)))
        self.where[cols] = np.c_[np.full(len(cols), len(self.blocks) - 1), np.arange(len(cols))]
    def add(self, cols, X, compact=True):
        cols = np.asarray(cols, np.int64)
        if compact:
            isint = np.all(X == np.rint(X), axis=0)
            mn, mx = X.min(axis=0), X.max(axis=0)
            kind = np.where(isint & (mn >= 0) & (mx <= 255), 0, np.where(isint & (mn >= -32768) & (mx <= 32767), 1, 2))
        else:
            kind = np.full(len(cols), 2)
        for k, dt in enumerate(self.TYPES):
            sel = np.flatnonzero(kind == k)
            if len(sel):
                self._put(np.ascontiguousarray(X[:, sel].astype(dt)), cols[sel])
    def dtype_of(self, j):
        return self.blocks[self.where[j, 0]][0].dtype
    def reserve(self, cols, like):
        cols, like = np.asarray(cols), np.asarray(like)
        dts = np.array([self.dtype_of(j) for j in like])
        for dt in self.TYPES:
            sel = np.flatnonzero(dts == np.dtype(dt))
            if len(sel):
                self._put(np.zeros((self.shape[0], len(sel)), dt), cols[sel])
    def column(self, j):
        b, p = self.where[j]
        return self.blocks[b][0][:, p].astype(np.float32)
    def set_column(self, j, values):
        b, p = self.where[j]
        self.blocks[b][0][:, p] = values
    def rows(self, idx, cols=None):
        cols = np.arange(self.shape[1]) if cols is None else np.asarray(cols)
        out = np.empty((len(idx), len(cols)), np.float32)
        inv = np.full(self.shape[1], -1, np.int64)
        inv[cols] = np.arange(len(cols))
        for arr, cs in self.blocks:
            m = np.flatnonzero(inv[cs] >= 0)
            if len(m):
                out[:, inv[cs[m]]] = arr[idx] if len(m) == len(cs) else arr[idx][:, m]
        return out
    def cols(self, js):
        return self.rows(np.arange(self.shape[0]), js)
    def __len__(self):
        return self.shape[0]
    @property
    def nbytes(self):
        return sum(a.nbytes for a, _ in self.blocks)
    def check_complete(self):
        assert (self.where[:, 0] >= 0).all(), "columns missing in the compact table"

class CompactRows(lgb.Sequence):
    batch_size = 4096
    def __init__(self, cm, cols=None):
        self.cm, self.cols = cm, (np.arange(cm.shape[1]) if cols is None else np.asarray(cols))
    def __len__(self):
        return len(self.cm)
    def __getitem__(self, idx):
        if isinstance(idx, slice):
            return self.cm.rows(np.arange(*idx.indices(len(self.cm))), self.cols)
        return self.cm.rows(np.array([idx]), self.cols)[0]

class CompactDataset(lgb.Dataset):
    def get_params(self):
        return dict(self.params) if self.params else {}
    def _Dataset__sample(self, *, seqs, total_nrow):
        seq = seqs[0]
        indices = self._create_sample_indices(total_nrow=total_nrow)
        S = seq.cm.rows(indices, seq.cols).astype(np.float64)
        rr = np.arange(len(indices), dtype=np.int32)
        out, out_idx = [], []
        for t in range(S.shape[1]):
            col = S[:, t]
            keep = (np.abs(col) > 1e-35) | np.isnan(col)
            out.append(np.ascontiguousarray(col[keep]))
            out_idx.append(rr[keep])
        return out, out_idx

def build_dataset(cm, label, weight, names, params, block_cols=0):
    if not block_cols or block_cols >= cm.shape[1]:
        return CompactDataset([CompactRows(cm)], label=label, weight=weight, feature_name=names, free_raw_data=False,
                              params=params).construct()
    D = None
    for s in range(0, cm.shape[1], block_cols):
        cols = np.arange(s, min(s + block_cols, cm.shape[1]))
        d = CompactDataset([CompactRows(cm, cols)], label=label, weight=weight, feature_name=[names[c] for c in cols],
                           free_raw_data=False, params=params).construct()
        if D is None:
            D = d
        else:
            D.add_features_from(d)
            del d
    D.data = [CompactRows(cm)]
    return D

def load_matrix(rows, cols, extra=0, source=None):
    """Compact table of `cols` for `rows` (same order), read LOAD_CHUNK columns at a time; `extra` columns added later."""
    source = FEATURE_SOURCE if source is None else source   # 03d_fv: feature view; rows picked by the HCP_COHORT_ID join below
    pos = spark.createDataFrame(pd.DataFrame({"HCP_COHORT_ID": rows.HCP_COHORT_ID.values,
                                              "_POS": np.arange(len(rows), dtype=np.int32)}))
    src = source.join(F.broadcast(pos), "HCP_COHORT_ID")
    X = CompactMatrix(len(rows), len(cols) + extra)
    t0 = time.time()
    for s in range(0, len(cols), LOAD_CHUNK):
        cs = cols[s:s + LOAD_CHUNK]
        pdf = src.select("_POS", *[F.col(f"`{c}`") for c in cs]).toPandas()
        assert len(pdf) == len(rows) and pdf["_POS"].nunique() == len(rows), "rows missing or repeated in the combined table"
        B = np.empty((len(rows), len(cs)), dtype=np.float32)
        B[pdf["_POS"].to_numpy()] = pdf[cs].to_numpy(dtype=np.float32)
        del pdf
        assert not np.isnan(B).any(), "empty values in the combined table"
        X.add(np.arange(s, s + len(cs)), B, compact=COMPACT_TYPES)
        del B
        print(f"  loaded {s + len(cs):,}/{len(cols):,} columns for {len(rows):,} rows ({(time.time() - t0) / 60:.1f} min, "
              f"table {X.nbytes / 1e9:.2f} GB)")
    return X

n_shadow = min(N_SHADOW, P)
XA = load_matrix(TRAIN, CANDIDATES, extra=n_shadow)
mem("training data loaded")
y, w, groups = TRAIN.TARGET_NBRX.values, TRAIN.W.values, TRAIN.PROVIDER_ID.values
# Shadows: same draws as 03c (random candidates, values shuffled across training rows)
shadow_of = np.sort(rng.choice(P, size=n_shadow, replace=False))
XA.reserve(P + np.arange(n_shadow), like=shadow_of)
for i, j in enumerate(shadow_of):
    XA.set_column(P + i, XA.column(j)[rng.permutation(len(XA))])
XA.check_complete()
NAMES     = CANDIDATES + [f"SHADOW_{i:03d}_{CANDIDATES[j]}" for i, j in enumerate(shadow_of)]
LGB_NAMES = [FEAT_ID[f] for f in CANDIDATES] + [f"s{i:03d}" for i in range(n_shadow)]
NF = len(LGB_NAMES)
DS_PARAMS = {"max_bin": BASE_PARAMS["max_bin"], "verbosity": -1, "seed": SEED, "device_type": DEVICE}
t0 = time.time()
DS = build_dataset(XA, y, w, LGB_NAMES, DS_PARAMS, DS_BLOCK_COLS)
assert DS.num_data() == len(y) and DS.num_feature() == NF and DS.get_feature_name() == LGB_NAMES
print(f"LightGBM data copy built in {(time.time() - t0) / 60:.1f} min")
mem("model's copy of the training data built")

# Doctor split as in 03c; only fold 1 is used (its doctors are held out for early stopping)
group_codes = np.unique(groups, return_inverse=True)[1].astype(np.int64)
FOLD1_TRAIN, FOLD1_VAL = [(np.sort(a), np.sort(b)) for a, b in
                          GroupKFold(n_splits=5, shuffle=True, random_state=SEED).split(np.zeros(len(y)), y, group_codes)][0]
assert not set(groups[FOLD1_TRAIN]) & set(groups[FOLD1_VAL]), "a doctor is in training and validation"
TABLE_GB = XA.nbytes / 1e9
print(f"training table {XA.shape[0]:,} rows x {NF:,} columns ({P:,} candidates + {n_shadow} shadows), {TABLE_GB:.1f} GB; "
      f"fold-1 validation: {len(FOLD1_VAL):,} rows, {len(set(groups[FOLD1_VAL])):,} doctors")

# COMMAND ----------

# DBTITLE 1,5. Train: early stopping on fold-1 doctors, then one refit on all HCPs; save, log and reload the model
def poisson_deviance(yt, mu, wt):
    mu = np.clip(mu, 1e-9, None)
    d = 2 * (np.where(yt > 0, yt * np.log(np.where(yt > 0, yt, 1) / mu), 0) - (yt - mu))
    return float((wt * d).sum() / wt.sum())

def predict_rows(bst, X, idx, **kw):
    return np.concatenate([bst.predict(X.rows(idx[s:s + PRED_CHUNK]), **kw) for s in range(0, len(idx), PRED_CHUNK)])

# Step 1: number of trees from early stopping, fold-1 doctors held out (c25-c26 not used)
t0 = time.time()
dtr, dva = DS.subset(FOLD1_TRAIN), DS.subset(FOLD1_VAL)
dtr.free_raw_data = dva.free_raw_data = True
dtr.construct(); dva.construct()
bst_es = lgb.train(PARAMS, dtr, MAX_ROUNDS, valid_sets=[dva], callbacks=[lgb.early_stopping(EARLY_STOP, verbose=False)])
BEST_ITERATION = int(bst_es.best_iteration or bst_es.current_iteration())
ES_MINUTES = round((time.time() - t0) / 60, 1)
VAL_DEVIANCE = poisson_deviance(y[FOLD1_VAL], predict_rows(bst_es, XA, FOLD1_VAL, num_iteration=BEST_ITERATION), w[FOLD1_VAL])
bst_es.free_dataset(); del dtr, dva, bst_es
mem("early-stopping fit done")
REFIT_ROUNDS = max(1, int(round(BEST_ITERATION * REFIT_ROUNDS_FACTOR)))
print(f"early stopping: best iteration {BEST_ITERATION}, fold-1 Poisson deviance {VAL_DEVIANCE:.5f} ({ES_MINUTES} min) "
      f"-> refit rounds {REFIT_ROUNDS}")

# Step 2: one model on all HCPs and all training cohorts
t0 = time.time()
bst = lgb.train(PARAMS, DS, REFIT_ROUNDS)
REFIT_MINUTES = round((time.time() - t0) / 60, 1)
bst.free_dataset()
assert bst.num_trees() == REFIT_ROUNDS and bst.num_feature() == NF and bst.feature_name() == LGB_NAMES
print(f"refit on {len(y):,} rows: {REFIT_ROUNDS} trees in {REFIT_MINUTES} min")
# The training table and LightGBM's copy are not needed any more (SHAP is on the test months)
DS = None
del XA
mem("final model trained, training data released")

# Step 3: save to the volume and log to MLflow, then load it back both ways
os.makedirs(OUT_DIR, exist_ok=True)
MODEL_FILE = OUT_DIR + "model.txt"
# UC volumes do not support append mode (LightGBM appends a line after writing): save locally, then copy
import shutil, tempfile
LOCAL_MODEL = os.path.join(tempfile.mkdtemp(), "model.txt")
bst.save_model(LOCAL_MODEL)
shutil.copyfile(LOCAL_MODEL, MODEL_FILE)
assert os.path.getsize(MODEL_FILE) == os.path.getsize(LOCAL_MODEL)
mlflow.set_experiment(EXPERIMENT)
with mlflow.start_run(run_name=f"all | {SAMPLE_NAME} | 03d single model SHAP" + (" (smoke)" if SMOKE else "")) as run:
    RUN_ID = run.info.run_id
    mlflow.set_tags({"segment": SEGMENT, "sample_name": SAMPLE_NAME, "run_name": RUN_NAME, "notebook_version": "03d",
                     "smoke_test": str(SMOKE), "out_tag": OUT_TAG})
    mlflow.log_params({"tweedie_variance_power": TWEEDIE_POWER, "best_iteration": BEST_ITERATION, "refit_rounds": REFIT_ROUNDS,
                       "candidates": P, "shadows": n_shadow, "train_rows": len(y), "test_rows": len(TEST)})
    mlflow.log_metric("fold1_val_poisson_deviance", VAL_DEVIANCE)
    MODEL_URI = mlflow.lightgbm.log_model(bst, name="model").model_uri
bst_mlflow = mlflow.lightgbm.load_model(MODEL_URI)
bst_file   = lgb.Booster(model_file=MODEL_FILE)
for name, m in [("mlflow", bst_mlflow), ("file", bst_file)]:
    assert isinstance(m, lgb.Booster), f"{name}: not a LightGBM Booster"
    assert m.num_feature() == NF and m.num_trees() == REFIT_ROUNDS and m.feature_name() == LGB_NAMES, f"{name}: model differs"
print(f"model saved to {MODEL_FILE}, logged as {MODEL_URI} (MLflow run {RUN_ID}); both copies load: {NF:,} features, {REFIT_ROUNDS} trees")

# COMMAND ----------

# DBTITLE 1,6. Model load checks: identical predictions and SHAP, additivity, and the logged 12-month model
# Test table: all candidates for the c25-c26 rows, plus test shadows (source column shuffled across test rows, seed 43)
XT = load_matrix(TEST, CANDIDATES, extra=n_shadow)
rng_test = np.random.default_rng(SEED + 1)
XT.reserve(P + np.arange(n_shadow), like=shadow_of)
for i, j in enumerate(shadow_of):
    XT.set_column(P + i, XT.column(j)[rng_test.permutation(len(XT))])
XT.check_complete()
mem("test data loaded")

CHECKS = {}
idx = np.arange(min(len(TEST), 2000))
Xc = XT.rows(idx)
preds = {k: m.predict(Xc) for k, m in [("memory", bst), ("mlflow", bst_mlflow), ("file", bst_file)]}
shaps = {k: m.predict(Xc, pred_contrib=True) for k, m in [("memory", bst), ("mlflow", bst_mlflow), ("file", bst_file)]}
for k in ("mlflow", "file"):
    CHECKS[f"max_pred_diff_{k}"] = float(np.abs(preds[k] - preds["memory"]).max())
    CHECKS[f"max_shap_diff_{k}"] = float(np.abs(shaps[k] - shaps["memory"]).max())
raw = bst_mlflow.predict(Xc, raw_score=True)
CHECKS["max_additivity_error"] = float(np.abs(shaps["mlflow"].sum(axis=1) - raw).max())
CHECKS["check_rows"] = len(idx)
assert shaps["mlflow"].shape == (len(idx), NF + 1)
assert max(CHECKS[f"max_pred_diff_{k}"] for k in ("mlflow", "file")) <= 1e-12, CHECKS
assert max(CHECKS[f"max_shap_diff_{k}"] for k in ("mlflow", "file")) <= 1e-12, CHECKS
assert CHECKS["max_additivity_error"] <= 1e-6, CHECKS
del Xc, preds, shaps, raw

# Logged 12-month model: load it and reproduce its saved test predictions for 2,000 c25-c26 rows
old = mlflow.lightgbm.load_model(OLD_MODEL_URI)
old_map = pd.read_csv(OLD_DIR + "feature_name_map.csv").set_index("LGB_NAME").FEATURE
old_feats = [old_map[n] for n in old.feature_name()]
old_pred = pd.read_parquet(OLD_DIR + "test_predictions.parquet").sort_values("HCP_COHORT_ID").head(2000).reset_index(drop=True)
Xo = load_matrix(old_pred, old_feats, source=spark.read.format("delta").load(OLD_COMBINED)).rows(np.arange(len(old_pred)))
CHECKS["old_model_features"] = old.num_feature()
CHECKS["old_model_trees"] = old.num_trees()
CHECKS["old_model_max_pred_diff"] = float(np.abs(old.predict(Xo) - old_pred.PRED_TWEEDIE.values).max())
assert CHECKS["old_model_max_pred_diff"] <= 1e-9, CHECKS
del Xo, old
print(json.dumps(CHECKS, indent=1))
print("model load checks passed")

# COMMAND ----------

# DBTITLE 1,7. SHAP of the logged model on every c25-c26 row (chunks; totals only)
SHAP_MODEL = bst_mlflow   # the model as loaded back from MLflow
N_TEST = len(TEST)
coh = (TEST.COHORT_ID.values == TEST_COHORTS[1]).astype(np.int64)   # 0 = first test cohort, 1 = second
writ = TEST.IS_EXISTING_WRITER.astype(bool).values.astype(np.int64)  # 0 = non-writer, 1 = writer
hcp_code, HCP_IDS = pd.factorize(TEST.PROVIDER_ID, sort=True)
N_HCP = len(HCP_IDS)
HCP_ROWS = np.bincount(hcp_code, minlength=N_HCP).astype(np.float64)

ABS_SUM  = np.zeros(NF)
SGN_SUM  = np.zeros(NF)
ABS_COH  = np.zeros((2, NF))
ABS_WRIT = np.zeros((2, NF))
H = np.zeros((N_HCP, NF), np.float32)   # per-HCP sum of |SHAP| (for the doctor bootstrap)
RAW = np.empty(N_TEST)
BASE = None
n_done, t0 = 0, time.time()
for s in range(0, N_TEST, SHAP_CHUNK):
    idx = np.arange(s, min(s + SHAP_CHUNK, N_TEST))
    C = SHAP_MODEL.predict(XT.rows(idx), pred_contrib=True)
    assert C.shape == (len(idx), NF + 1)
    BASE = float(C[0, -1]) if BASE is None else BASE
    RAW[idx] = C.sum(axis=1)                 # contributions + base value = raw score (log scale)
    C = C[:, :NF]
    A = np.abs(C)
    ABS_SUM += A.sum(axis=0)
    SGN_SUM += C.sum(axis=0)
    for k in (0, 1):
        ABS_COH[k]  += A[coh[idx] == k].sum(axis=0)
        ABS_WRIT[k] += A[writ[idx] == k].sum(axis=0)
    u, inv = np.unique(hcp_code[idx], return_inverse=True)
    M = sp.csr_matrix((np.ones(len(idx)), (inv, np.arange(len(idx)))), shape=(len(u), len(idx)))
    H[u] += np.asarray(M @ A, dtype=np.float32)
    n_done += len(idx)
    del C, A, M
    if (s // SHAP_CHUNK) % 5 == 0 or n_done == N_TEST:
        el = time.time() - t0
        print(f"  SHAP {n_done:,}/{N_TEST:,} rows ({el / 60:.1f} min, {n_done / max(el, 1e-9):,.0f} rows/s)")
SHAP_MINUTES = round((time.time() - t0) / 60, 1)
assert n_done == N_TEST and np.isfinite(ABS_SUM).all()
assert np.allclose(H.sum(axis=0, dtype=np.float64), ABS_SUM, rtol=1e-4), "per-HCP totals do not add up"
assert np.allclose(ABS_COH.sum(axis=0), ABS_SUM) and np.allclose(ABS_WRIT.sum(axis=0), ABS_SUM)
N_COH  = np.bincount(coh, minlength=2).astype(np.float64)
N_WRIT = np.bincount(writ, minlength=2).astype(np.float64)
print(f"SHAP on {N_TEST:,} rows ({N_HCP:,} HCPs; {TEST_COHORTS[0]}: {int(N_COH[0]):,}, {TEST_COHORTS[1]}: {int(N_COH[1]):,}) "
      f"in {SHAP_MINUTES} min")
mem("SHAP done")

# COMMAND ----------

# DBTITLE 1,8. Shadow noise bar, doctor bootstrap, tiers and the importance dataframe
SH = slice(P, NF)   # shadow columns
MEAN_ABS  = ABS_SUM / N_TEST
MEAN_SGN  = SGN_SUM / N_TEST
MEAN_COH  = ABS_COH / N_COH[:, None]
MEAN_WRIT = ABS_WRIT / np.where(N_WRIT > 0, N_WRIT, np.nan)[:, None]
BAR, P99 = float(MEAN_ABS[SH].max()), float(np.percentile(MEAN_ABS[SH], 99))
BAR_COH  = MEAN_COH[:, SH].max(axis=1)

# Doctor bootstrap: resample HCPs with replacement; each resample has its own bar and 99th percentile
rng_boot = np.random.default_rng(SEED + 2)
BOOT_MEANS = np.empty((N_BOOT, NF), np.float32)
BOOT_BAR, BOOT_P99 = np.empty(N_BOOT), np.empty(N_BOOT)
t0, BATCH = time.time(), 10
for s in range(0, N_BOOT, BATCH):
    nb = min(BATCH, N_BOOT - s)
    Wb = np.stack([np.bincount(rng_boot.integers(0, N_HCP, N_HCP), minlength=N_HCP) for _ in range(nb)]).astype(np.float32)
    m = (Wb @ H) / (Wb.astype(np.float64) @ HCP_ROWS)[:, None]
    BOOT_MEANS[s:s + nb] = m
    BOOT_BAR[s:s + nb] = m[:, SH].max(axis=1)
    BOOT_P99[s:s + nb] = np.percentile(m[:, SH], 99, axis=1)
BOOT_MINUTES = round((time.time() - t0) / 60, 1)
P_BEATS_BAR = (BOOT_MEANS > BOOT_BAR[:, None]).mean(axis=0)
P_BEATS_P99 = (BOOT_MEANS > BOOT_P99[:, None]).mean(axis=0)
CI_LOW, CI_HIGH = np.percentile(BOOT_MEANS, [2.5, 97.5], axis=0)
print(f"{N_BOOT} doctor bootstraps in {BOOT_MINUTES} min")

beats_c = MEAN_COH > BAR_COH[:, None]
strong   = beats_c[0] & beats_c[1] & (P_BEATS_BAR >= 0.95)
moderate = ~strong & (P_BEATS_P99 >= 0.95)
weak     = ~strong & ~moderate & ((P_BEATS_BAR > 0) | (P_BEATS_P99 >= 0.5))
TIER = np.select([strong, moderate, weak], ["Strong", "Moderate", "Weak"], "Noise")

is_shadow = np.r_[np.zeros(P, bool), np.ones(n_shadow, bool)]
source = CANDIDATES + [CANDIDATES[j] for j in shadow_of]
try:
    sel12 = pd.read_csv(OLD_DIR + "selected_features_tweedie.csv")
    SELECTED_12M = set(sel12["FEATURE"] if "FEATURE" in sel12 else sel12.iloc[:, 0])
except Exception as e:
    print("12-month selected list not read:", e)
    SELECTED_12M = set()
c0, c1 = TEST_COHORTS[0].upper(), TEST_COHORTS[1].upper()
IMP = pd.DataFrame({
    "FEATURE": NAMES, "LGB_NAME": LGB_NAMES, "IS_SHADOW": is_shadow, "SHADOW_OF": np.where(is_shadow, source, None),
    "CATEGORY": dictionary.CATEGORY.reindex(source).values, "SUB_CATEGORY": dictionary.SUB_CATEGORY.reindex(source).values,
    "MEAN_ABS_SHAP": MEAN_ABS, "MEAN_SHAP": MEAN_SGN,
    f"MEAN_ABS_SHAP_{c0}": MEAN_COH[0], f"MEAN_ABS_SHAP_{c1}": MEAN_COH[1],
    "MEAN_ABS_SHAP_NON_WRITERS": MEAN_WRIT[0], "MEAN_ABS_SHAP_WRITERS": MEAN_WRIT[1],
    "SHAP_VS_BAR": MEAN_ABS / BAR if BAR > 0 else np.nan,
    "BEATS_BAR": MEAN_ABS > BAR, f"BEATS_BAR_{c0}": beats_c[0], f"BEATS_BAR_{c1}": beats_c[1],
    "P_BEATS_BAR": P_BEATS_BAR, "P_BEATS_P99": P_BEATS_P99, "CI_LOW": CI_LOW, "CI_HIGH": CI_HIGH, "TIER": TIER,
    "PROTECTED_3_0": [(not s) and f in PROTECTED_3_0 for f, s in zip(NAMES, is_shadow)],
    "IN_12M_SELECTED": [(not s) and f in SELECTED_12M for f, s in zip(NAMES, is_shadow)],
    "BUSINESS_PROTECTED": [(not s) and f in BUSINESS_PROTECTED for f, s in zip(NAMES, is_shadow)],
    "BP_NEW": [(not s) and f in set(BP_NEW) for f, s in zip(NAMES, is_shadow)],
    "BP_DRUG": [None if s else BP_DRUG.get(f) for f, s in zip(NAMES, is_shadow)],
    "BP_INDICATION": [None if s else BP_INDICATION.get(f) for f, s in zip(NAMES, is_shadow)],
    "MMIT_PROTECTED": [(not s) and f in MMIT_PROTECTED for f, s in zip(NAMES, is_shadow)],
    "STEP2_NEW": [(not s) and f in STEP2_NEW for f, s in zip(NAMES, is_shadow)],
    "SOURCE_GROUP": ["shadow" if s else SOURCE_GROUP[f] for f, s in zip(NAMES, is_shadow)],
})
IMP["RANK_ALL"] = IMP.MEAN_ABS_SHAP.rank(ascending=False, method="first").astype(int)
IMP["RANK"] = IMP.MEAN_ABS_SHAP.where(~IMP.IS_SHADOW).rank(ascending=False, method="first")
IMP = IMP.sort_values("RANK_ALL").reset_index(drop=True)

SHADOW_BAR = pd.DataFrame([
    {"bar": "max shadow, all test rows", "value": BAR},
    {"bar": "99th percentile shadow, all test rows", "value": P99},
    {"bar": f"max shadow, {TEST_COHORTS[0]}", "value": float(BAR_COH[0])},
    {"bar": f"max shadow, {TEST_COHORTS[1]}", "value": float(BAR_COH[1])},
    {"bar": "bootstrap max shadow, mean", "value": float(BOOT_BAR.mean())},
    {"bar": "bootstrap max shadow, 2.5%", "value": float(np.percentile(BOOT_BAR, 2.5))},
    {"bar": "bootstrap max shadow, 97.5%", "value": float(np.percentile(BOOT_BAR, 97.5))},
])
TIERS = (IMP.groupby(["IS_SHADOW", "TIER"]).size().unstack(fill_value=0)
         .reindex(columns=["Strong", "Moderate", "Weak", "Noise"], fill_value=0))
display(SHADOW_BAR)
display(TIERS)
BP_TIERS = (IMP[IMP.BUSINESS_PROTECTED].groupby(["BP_INDICATION", "TIER"]).size().unstack(fill_value=0)
            .reindex(columns=["Strong", "Moderate", "Weak", "Noise"], fill_value=0))
display(BP_TIERS)
MMIT_TIERS = (IMP[IMP.MMIT_PROTECTED].groupby("SUB_CATEGORY").TIER.value_counts().unstack(fill_value=0)
              .reindex(columns=["Strong", "Moderate", "Weak", "Noise"], fill_value=0))
display(MMIT_TIERS)
STEP2_TIERS = (IMP[IMP.STEP2_NEW].groupby("SUB_CATEGORY").TIER.value_counts().unstack(fill_value=0)
               .reindex(columns=["Strong", "Moderate", "Weak", "Noise"], fill_value=0))
if STEP2_NEW:
    display(STEP2_TIERS)
display(IMP.head(30))

# COMMAND ----------

# DBTITLE 1,9. Test metrics, checks, save outputs and log to MLflow
PRED = TEST[["HCP_COHORT_ID", "PROVIDER_ID", "COHORT_ID", "IS_EXISTING_WRITER", "TARGET_NBRX"]].copy()
PRED["PRED_TWEEDIE"] = np.exp(RAW)   # Tweedie log link: prediction = exp(raw score)
chk = np.arange(min(N_TEST, 2000))
assert np.allclose(PRED.PRED_TWEEDIE.values[chk], SHAP_MODEL.predict(XT.rows(chk)), rtol=1e-9), "exp(sum of SHAP) != prediction"
yt = PRED.TARGET_NBRX.values
writer, rank_ = PRED.IS_EXISTING_WRITER.astype(bool).values, PRED.groupby("COHORT_ID").PRED_TWEEDIE.rank(ascending=False, method="first").values
size = PRED.groupby("COHORT_ID").PRED_TWEEDIE.transform("size").values
new_writer = ~writer & (yt > 0)
metrics = [{"metric": "test_poisson_deviance", "value": poisson_deviance(yt, PRED.PRED_TWEEDIE.values, np.ones(N_TEST))}]
for s_ in TOP_SHARES:
    top = rank_ <= np.ceil(size * s_)
    metrics += [{"metric": f"nbrx_capture_top{int(s_ * 100)}", "value": yt[top].sum() / max(yt.sum(), 1e-9)},
                {"metric": f"new_writer_capture_top{int(s_ * 100)}", "value": (new_writer & top).sum() / max(new_writer.sum(), 1)}]
TEST_METRICS = pd.DataFrame(metrics)
display(TEST_METRICS)

# Checks
assert len(IMP) == NF == P + n_shadow and IMP.FEATURE.is_unique
assert IMP.MEAN_ABS_SHAP.notna().all() and IMP["P_BEATS_BAR"].between(0, 1).all()
assert not (IMP.IS_SHADOW & (IMP.TIER == "Strong")).any(), "a shadow is Strong"
assert int(N_COH.sum()) == N_TEST and n_done == N_TEST
assert int(IMP.BUSINESS_PROTECTED.sum()) == len(BUSINESS_PROTECTED), "a business feature is missing from the output"
assert int(IMP.MMIT_PROTECTED.sum()) == len(MMIT_PROTECTED), "an MMIT feature is missing from the output"
assert int(IMP.STEP2_NEW.sum()) == len(STEP2_NEW), "a step 2 feature is missing from the output"
if not SMOKE:
    assert P == N_CANDIDATES_FULL and n_shadow == 500
mem("end")

summary = {"notebook_version": "03d_fv", "smoke_test": SMOKE, "run_name": RUN_NAME, "sample_name": SAMPLE_NAME,
           "stat_version": STAT_VERSION, "segment": SEGMENT, "out_tag": OUT_TAG, "candidates": P, "shadows": n_shadow,
           "train_rows": int(len(y)), "train_hcps": int(TRAIN.PROVIDER_ID.nunique()), "train_cohorts": int(TRAIN.COHORT_ID.nunique()),
           "test_rows": N_TEST, "test_hcps": N_HCP, "test_cohorts": TEST_COHORTS, "tweedie_variance_power": TWEEDIE_POWER,
           "best_iteration": BEST_ITERATION, "refit_rounds": REFIT_ROUNDS, "fold1_val_poisson_deviance": VAL_DEVIANCE,
           "early_stopping_minutes": ES_MINUTES, "refit_minutes": REFIT_MINUTES, "shap_minutes": SHAP_MINUTES,
           "bootstrap_minutes": BOOT_MINUTES, "n_boot": N_BOOT, "shap_chunk": SHAP_CHUNK, "bar": BAR, "p99": P99,
           "tiers_features": IMP[~IMP.IS_SHADOW].TIER.value_counts().to_dict(),
           "tiers_shadows": IMP[IMP.IS_SHADOW].TIER.value_counts().to_dict(), "model_uri": MODEL_URI, "mlflow_run_id": RUN_ID,
           "model_file": MODEL_FILE, "load_checks": CHECKS, "minutes": round((time.time() - T_START) / 60, 1),
           "peak_memory_gb": max(r["peak_memory_gb"] for r in MEM_LOG), "threads": N_THREADS, "lightgbm_version": lgb.__version__,
           "base_params": BASE_PARAMS,
           "business_protect_csv": BUSINESS_PROTECT_CSV, "statistical_candidates": N_STAT_CANDIDATES,
           "business_features": len(BUSINESS_PROTECTED), "business_features_new": len(BP_NEW),
           "candidates_full": N_CANDIDATES_FULL,
           "tiers_business": IMP[IMP.BUSINESS_PROTECTED].TIER.value_counts().to_dict(),
           "tiers_business_new": IMP[IMP.BP_NEW].TIER.value_counts().to_dict(),
           "feature_view": FV_TABLE, "fv_dictionary": FV_DICTIONARY_PATH, "sample_keys": SAMPLE_KEYS_PATH,
           "statistical_listed": N_STAT_LISTED, "statistical_missing_from_fv": len(STAT_MISSING_FROM_FV),
           "train_cohort_list": sorted(TRAIN.COHORT_ID.unique().tolist()),
           "mmit_features": len(MMIT_PROTECTED), "tiers_mmit": IMP[IMP.MMIT_PROTECTED].TIER.value_counts().to_dict(),
           "step2_features_csv": STEP2_FEATURES_CSV, "step2_features": len(STEP2_NEW), "new_features_left_out": NEW_LEFT_OUT,
           "tiers_step2": IMP[IMP.STEP2_NEW].TIER.value_counts().to_dict(), "out_version": OUT_VERSION,
           "learning_rate": LEARNING_RATE, "min_child_samples": MIN_CHILD_SAMPLES,
           "fv_table": FV_TABLE, "output_run_name": OUT_RUN_NAME, "step2_source": STEP2_SOURCE,
           "block_features_csv": BLOCK_FEATURES_CSV, "blocked_features": sorted(BLOCKED), "n_blocked": N_BLOCKED}
if WRITE_OUTPUT:
    IMP.to_parquet(OUT_DIR + "shap_importance_test.parquet", index=False)
    IMP.to_csv(OUT_DIR + "shap_importance_test.csv", index=False)
    SHADOW_BAR.to_csv(OUT_DIR + "shadow_bar.csv", index=False)
    TEST_METRICS.to_csv(OUT_DIR + "test_metrics.csv", index=False)
    TIERS.reset_index().to_csv(OUT_DIR + "tier_counts.csv", index=False)
    BP_TIERS.reset_index().to_csv(OUT_DIR + "business_tier_counts.csv", index=False)
    MMIT_TIERS.reset_index().to_csv(OUT_DIR + "mmit_tier_counts.csv", index=False)
    STEP2_TIERS.reset_index().to_csv(OUT_DIR + "step2_tier_counts.csv", index=False)
    # Model inputs (same files as written before the run): counts by category / sub-category, candidates, the 50 dropped
    COUNTS_DF.to_csv(OUT_DIR + "candidate_counts_by_category.csv", index=False)
    CAND_DF.to_csv(OUT_DIR + "candidate_features.csv", index=False)
    MISSING_DF.to_csv(OUT_DIR + "missing_from_fv_statistical_50.csv", index=False)
    # 10 Dec 2026: copy of the block list used for this run
    (pd.read_csv(BLOCK_FEATURES_CSV) if BLOCK_FEATURES_CSV else pd.DataFrame({"FEATURE": []})).to_csv(OUT_DIR + "blocked_features.csv", index=False)
    pd.DataFrame(MEM_LOG).to_csv(OUT_DIR + "memory.csv", index=False)
    PRED.to_parquet(OUT_DIR + "test_predictions.parquet", index=False)
    with open(OUT_DIR + "run_summary.json", "w") as fh:
        json.dump(summary, fh, indent=2, default=str)
    with mlflow.start_run(run_id=RUN_ID):
        mlflow.log_metrics({"test_poisson_deviance": float(TEST_METRICS.value[0]), "shap_minutes": SHAP_MINUTES,
                            "n_strong": int((IMP.TIER[~IMP.IS_SHADOW] == "Strong").sum()),
                            "peak_memory_gb": summary["peak_memory_gb"],
                            "n_business_features": len(BUSINESS_PROTECTED), "n_business_new": len(BP_NEW),
                            "n_business_strong": int((IMP.TIER[IMP.BUSINESS_PROTECTED] == "Strong").sum())})
        for fn in ["shap_importance_test.csv", "shadow_bar.csv", "test_metrics.csv", "tier_counts.csv", "business_tier_counts.csv", "mmit_tier_counts.csv", "candidate_counts_by_category.csv",
                   "missing_from_fv_statistical_50.csv", "blocked_features.csv", "memory.csv", "run_summary.json"]:
            mlflow.log_artifact(OUT_DIR + fn)
    print("outputs written to", OUT_DIR)
print(json.dumps({k: v for k, v in summary.items() if k != "base_params"}, indent=1, default=str))