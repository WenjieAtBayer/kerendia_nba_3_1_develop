"""Shared constants for the NBA 3.1 HCP-level feature notebooks (03_HCP_Level_Features).

One place for values that several notebooks use, so they cannot drift apart:
  1. paths and source tables
  2. Product Basket loader (latest dated file in final_product_mapping/) and Dx code sets
  3. market events (LOE dates), FDA approval dates, date floors
  4. drug groups and claim type groups

Keep feature-specific choices (windows, column names, checks) in the notebooks.

OPS (2026-12-30): paths and source tables are NOT defined here any more. 00_Ops/00_config is the single source of
truth; a notebook loads it with %run, then calls cfg.use_ops_config(globals()) right after the import. Until then
every path below is None and product_mapping_path() stops.

Use in a notebook in this folder:
    import sys, os
    sys.path.insert(0, os.getcwd())          # notebook folder
    import hcp_features_config as cfg
    import importlib; importlib.reload(cfg)  # pick up edits without restarting
    cfg.use_ops_config(globals())            # OPS: paths from 00_Ops/00_config (loaded with %run before)
"""
import csv
import os
import re

# ============================================================
# 1. Paths and source tables
# ============================================================
# Filled by use_ops_config() from 00_Ops/00_config (no literal paths here).
CATALOG = None
VOL31 = None                 # 3.1 volume root (00_config V31)
VOL30 = None                 # 3.0 volume root (00_config V30), read only
HCP_UNIVERSE_PATH = None     # ops: the monthly universe VIEW (read it with hcp_universe_df() from 00_config)
COHORTS_DIR = None           # ops work/cohorts/claims (folder of cohorts.parquet)
PROMO_COHORTS_DIR = None     # ops work/cohorts/promotional
QUERY_OUTPUT_31 = None       # ops work/query_output (raw pulls of this run, e.g. 00_Write_HCP_Inputs_31)
NB_OUT_31 = None             # ops work/notebook_output
HCP_FEATURES_OUT_31 = None   # ops work/notebook_output/hcp_features
DX_EVENTS_PATH = None        # Dx event input of 01_Input_data_creation (INPUT_PATHS_31['dx_full_history'])
LRX_V7_TABLE = None          # 00_config SOURCE_TABLES['lrx_v7']
_OPS_CONFIGURED = False


def use_ops_config(conf):
    """Take every path / table from the 00_config globals of the calling notebook (pass globals())."""
    global CATALOG, VOL31, VOL30, HCP_UNIVERSE_PATH, COHORTS_DIR, PROMO_COHORTS_DIR, QUERY_OUTPUT_31, NB_OUT_31
    global HCP_FEATURES_OUT_31, DX_EVENTS_PATH, LRX_V7_TABLE, PRODUCT_MAPPING_DIR, PRODUCT_MAPPING_DATE, _OPS_CONFIGURED
    assert conf.get("_OPS_CONFIG_LOADED"), "run 00_Ops/00_config (%run) before cfg.use_ops_config(globals())"
    work = conf["OPS_WORK"]
    CATALOG = conf["CATALOG"]
    VOL31 = conf["V31"].rstrip("/")
    VOL30 = conf["V30"].rstrip("/")
    HCP_UNIVERSE_PATH = conf["HCP_UNIVERSE_VIEW"]
    COHORTS_DIR = os.path.dirname(conf["COHORT_FILES"]["claims"])
    PROMO_COHORTS_DIR = os.path.dirname(conf["COHORT_FILES"]["promotional"])
    QUERY_OUTPUT_31 = work["query_output"].rstrip("/")
    NB_OUT_31 = conf["WORK_NOTEBOOK_OUTPUT"].rstrip("/")
    HCP_FEATURES_OUT_31 = work["hcp_features"].rstrip("/")
    DX_EVENTS_PATH = work["input_data"].rstrip("/") + "/dx_input_claims_all_events_features_input"
    LRX_V7_TABLE = conf["SOURCE_TABLES"]["lrx_v7"]
    PRODUCT_MAPPING_DIR = conf["PRODUCT_MAPPING_DIR"].rstrip("/") + "/"
    PRODUCT_MAPPING_DATE = conf.get("PRODUCT_MAPPING_DATE")
    _OPS_CONFIGURED = True
    for _p in (QUERY_OUTPUT_31, NB_OUT_31, HCP_FEATURES_OUT_31, DX_EVENTS_PATH):
        assert _p.startswith(conf["WORK_DIR"].rstrip("/") + "/"), f"ops output outside the work folder: {_p}"
    print(f"hcp_features_config: ops paths from 00_config | work {conf['WORK_DIR']}")


def assert_31_output(*paths):
    """Stop if an output path is outside the 3.1 volume."""
    bad = [p for p in paths if "kerendia_nba_3_1_volume" not in p]
    assert not bad, f"never write outside the 3.1 volume: {bad}"


# ============================================================
# 2. Product Basket (same logic as product_mapping_path in 00_cohort_config)
# ============================================================
# One dated file per type: <stem>_YYYY_MM_DD.csv. To change a basket, upload a new dated file; the latest is used.
# PRODUCT_MAPPING_DATE pins a date (None = latest).
PRODUCT_MAPPING_DIR = None    # OPS: 00_config PRODUCT_MAPPING_DIR (dated static copy), set by use_ops_config()
PRODUCT_MAPPING_DATE = None
_DX_COLS = ["MATCH_TYPE", "MATCH_VALUE", "CLUB_ID", "DIAGNOSIS_DESCRIPTION", "CONDITION", "ACTIVE_STAGING", "CKD_STAGE",
            "CKD_SUBSTAGE", "DM_TYPE", "HF_TYPE", "FLAG", "IS_DEFINING", "IN_752_FEATURES", "PATIENTS_TOTAL", "NOTE"]
PRODUCT_MAPPING_FILES = {   # kind: (file name stem, required columns)
    "rx":  ("Kerendia_Rx_Final_Product_Mapping",
            ["MATCH_TYPE", "MATCH_VALUE", "CLUB_ID", "PRODUCT_GROUP", "TREATMENT_CATEGORY", "BRAND_LABEL", "STRENGTH",
             "CONDITION", "ACTIVE_JOURNEY", "PATIENTS_TOTAL", "IN_752_FEATURES", "NOTE"]),
    "px":  ("Kerendia_Px_Final_Product_Mapping",
            ["MATCH_TYPE", "MATCH_VALUE", "CLUB_ID", "PROCEDURE_DESCRIPTION", "PROC_CATEGORY", "CONDITION", "PX_GROUP",
             "ACTIVE_DIALYSIS", "IS_DEFINING", "IN_752_FEATURES", "PATIENTS_TOTAL", "NOTE"]),
    "dx":  ("Kerendia_Dx_Final_Product_Mapping", _DX_COLS),
    "lab": ("Kerendia_Lab_Final_Product_Mapping",
            ["MATCH_TYPE", "MATCH_VALUE", "TEST_TYPE", "ACTIVE", "ROLE", "PRIORITY", "UNITS", "VALID_MIN", "VALID_MAX",
             "STAGE_CUTOFFS", "TEST_FAMILY", "NOTE"]),
    "dx_flag_additions": ("Kerendia_Dx_Flag_Additions", _DX_COLS),
}


def product_mapping_dates(kind):
    """All dates (YYYY_MM_DD, sorted) of the product mapping files of this kind."""
    assert _OPS_CONFIGURED, "call cfg.use_ops_config(globals()) after %run 00_Ops/00_config"
    stem, _ = PRODUCT_MAPPING_FILES[kind]
    return sorted(m.group(1) for f in os.listdir(PRODUCT_MAPPING_DIR)
                  for m in [re.fullmatch(re.escape(stem) + r"_(\d{4}_\d{2}_\d{2})\.csv", f)] if m)


def product_mapping_path(kind, date=None):
    """Path of the product mapping file: the given date / PRODUCT_MAPPING_DATE, else the latest. Checks the columns."""
    stem, cols = PRODUCT_MAPPING_FILES[kind]
    found = product_mapping_dates(kind)
    assert found, f"No {stem}_<date>.csv in {PRODUCT_MAPPING_DIR}"
    _date = date or PRODUCT_MAPPING_DATE or found[-1]
    assert _date in found, f"{stem}_{_date}.csv not found; available dates: {found}"
    path = f"{PRODUCT_MAPPING_DIR}{stem}_{_date}.csv"
    with open(path, newline="", encoding="utf-8") as fh:
        header = next(csv.reader(fh))
    missing = [c for c in cols if c not in header]
    assert not missing, f"{path}: columns missing {missing}. Use the columns of the previous version."
    return path


def read_product_mapping(kind, date=None):
    """Product mapping as a list of dicts, one row per real code (LIST rows split on '|'), values stripped."""
    path = product_mapping_path(kind, date)
    with open(path, newline="", encoding="utf-8") as fh:
        raw = [{k: (v or "").strip() for k, v in r.items()} for r in csv.DictReader(fh)]
    rows = []
    for r in raw:
        for code in r["MATCH_VALUE"].split("|"):
            rows.append({**r, "CODE": code.strip().upper()})
    return rows


def dx_codes(condition=None, ckd_stage=None, ckd_substage=None, flag=None, dm_type=None, exclude_dm_type=None,
             defining_only=False, date=None):
    """Sorted Dx codes from the latest Dx basket matching every given filter.
    Each filter takes one value or a list, e.g. dx_codes(condition="CKD", ckd_stage=3)."""
    def _set(v):
        return None if v is None else {str(x).upper() for x in (v if isinstance(v, (list, tuple, set)) else [v])}
    want = {"CONDITION": _set(condition), "CKD_STAGE": _set(ckd_stage), "CKD_SUBSTAGE": _set(ckd_substage),
            "FLAG": _set(flag), "DM_TYPE": _set(dm_type)}
    excl = _set(exclude_dm_type) or set()
    out = set()
    for r in read_product_mapping("dx", date):
        if any(v is not None and r[k].upper() not in v for k, v in want.items()):
            continue
        if r["DM_TYPE"].upper() in excl or (defining_only and r["IS_DEFINING"] != "Y"):
            continue
        out.add(r["CODE"])
    return sorted(out)


def dx_code_sets(date=None):
    """CKD code sets used by the HCP feature notebooks, built from the Dx basket columns (no code lists).
      ST3 / ST4  : CONDITION = CKD and CKD_STAGE = 3 / 4
      ESRD       : CKD_SUBSTAGE = ESRD; plus stage 5 combination codes (not N18.x, e.g. hypertensive CKD I12 / I13,
                   where the code does not separate stage 5 from ESRD); plus staged dialysis codes
                   (CONDITION = DIALYSIS with a CKD_STAGE, i.e. Z99.2). Current 3.1 rule; open decision on the
                   unstaged Z49 dialysis codes and on treating I12.0 / I13.11 / I13.2 as ESRD.
      CKD        : CONDITION = CKD, IS_DEFINING = Y, DM_TYPE not OTHER, minus ESRD          (09_claim_comorbidity)
      CKD_ANY    : CONDITION = CKD, DM_TYPE not OTHER (incl. D63.1 anemia in CKD), plus ESRD (11_adoption_features)
    """
    rows = read_product_mapping("dx", date)
    ckd = [r for r in rows if r["CONDITION"] == "CKD"]
    esrd = ({r["CODE"] for r in ckd if r["CKD_SUBSTAGE"] == "ESRD"}
            | {r["CODE"] for r in ckd if r["CKD_STAGE"] == "5" and not r["CODE"].startswith("N18")}
            | {r["CODE"] for r in rows if r["CONDITION"] == "DIALYSIS" and r["CKD_STAGE"] != ""})
    not_other = [r for r in ckd if r["DM_TYPE"] != "OTHER"]
    return {
        "ST3": sorted({r["CODE"] for r in ckd if r["CKD_STAGE"] == "3"}),
        "ST4": sorted({r["CODE"] for r in ckd if r["CKD_STAGE"] == "4"}),
        "ESRD": sorted(esrd),
        "CKD": sorted({r["CODE"] for r in not_other if r["IS_DEFINING"] == "Y"} - esrd),
        "CKD_ANY": sorted({r["CODE"] for r in not_other} | esrd),
    }


# ICD-10 prefix rules (09_claim_comorbidity); code starts with any of the prefixes
DX_PREFIXES = {"T2D": ["E11"], "T1D": ["E10"], "HF": ["I50"], "HF_SYS": ["I50.2"], "HF_DIA": ["I50.3"]}


# ============================================================
# 3. Market events, approval dates, date floors
# ============================================================
# status: build = used for features; defer = known event, not built in 3.1
MARKET_EVENTS = [
    {"event_id": "FARXIGA_LOE",           "event_date": "2026-04-06", "status": "build", "note": "Farxiga generic launch"},
    {"event_id": "ENTRESTO_LOE",          "event_date": "2025-07-01", "status": "build", "note": "Entresto amorphous generic, Jul 2025; exact day to confirm (Q6)"},
    {"event_id": "ENTRESTO_FULL_GENERIC", "event_date": None,         "status": "defer", "note": "Full generic expected 2027"},
    {"event_id": "BAXFENDY_LAUNCH",       "event_date": None,         "status": "defer", "note": "Too few post-event cohorts for NBA 3.1"},
    {"event_id": "EASI_KIDNEY_READOUT",   "event_date": None,         "status": "defer", "note": "Too few post-event cohorts for NBA 3.1"},
    {"event_id": "GLP1_GUIDELINES",       "event_date": None,         "status": "defer", "note": "Too few post-event cohorts for NBA 3.1"},
]


def event_date(event_id):
    """Date (YYYY-MM-DD) of a market event; stops if unknown or without a date."""
    hit = [e for e in MARKET_EVENTS if e["event_id"] == event_id]
    assert hit and hit[0]["event_date"], f"No date for market event {event_id}"
    return hit[0]["event_date"]


FARXIGA_LOE_DATE = event_date("FARXIGA_LOE")
ENTRESTO_LOE_DATE = event_date("ENTRESTO_LOE")

# FDA approval dates (confirm with Medical); no entry = feature not built
APPROVAL_DATES = {"INVOKANA": "2013-03-29", "FARXIGA": "2014-01-08", "JARDIANCE": "2014-08-01", "ENTRESTO": "2015-07-07",
                  "KERENDIA": "2021-07-09"}   # Kerendia: first FDA approval (CKD with T2D)
# NBA 3.0 date floors: Dx and Rx on or after the CKD-indication approval
DATE_FLOORS = {"INVOKANA": "2019-10-01", "FARXIGA": "2021-04-01"}

# ============================================================
# 4. Drug groups and claim types
# ============================================================
# Rx_01_new PRODUCT_NAME groups (11_adoption_features)
ENTRESTO_BRAND_PRODUCTS = ["ENTRESTO"]
ENTRESTO_PRODUCTS = ENTRESTO_BRAND_PRODUCTS + ["SACUBITRIL/VALSARTAN", "SACUBITRIL/VALSART"]   # LAAD generic names (from 2024-11-27)
RX01_DRUG_GROUPS = {
    "INVOKANA":      ["INVOKANA"],
    "FARXIGA":       ["FARXIGA"],
    "JARDIANCE":     ["JARDIANCE"],
    "STEROIDAL_MRA": ["SPIRONOLACTONE", "EPLERENONE"],
    "ENTRESTO":      ENTRESTO_PRODUCTS,
    "KERENDIA":      ["KERENDIA"],      # in Rx_01_new since the 2026-12-04 re-pull (00_Write_HCP_Inputs_31), rejected claims kept
}
# Drug groups that Rx_01_new does not hold, with the Rx input to read them from (group -> Delta path). Empty: every
# group is in Rx_01_new. Note: the 3.1 Rx event input (rx_input_claims_total_events_and_first_occ_features_input)
# holds paid claims only, so it is not used for adoption features.
RX01_EXTRA_SOURCES = {}

# LRx V7 PRODUCT_GROUP groups (31_Competitor_drugs_NBRX_share, 36_market_event_features)
V7_DRUG_GROUPS = {
    "FARXIGA_BRAND":   ["FARXIGA BRAND"],
    "FARXIGA_GENERIC": ["FARXIGA GENERIC"],
    "JARDIANCE":       ["JARDIANCE"],
    "INVOKANA":        ["INVOKANA"],
    "STEGLATRO":       ["STEGLATRO"],
    "GLP1":            ["OZEMPIC", "WEGOVY", "WEGOVY HD", "RYBELSUS", "MOUNJARO", "ZEPBOUND"],
}
V7_FARXIGA_GROUPS = V7_DRUG_GROUPS["FARXIGA_BRAND"] + V7_DRUG_GROUPS["FARXIGA_GENERIC"]
V7_SMRA_CLASS = "sMRA"   # STEROIDAL_MRA = every V7 product with PRODUCT_CLASS sMRA
# Open decision: steroidal MRA and SGLT2 lists differ between 11, 31 and 31_..._nba31 (dev/nbrx-nrx-trx-features).

# Claim types (10_kerendia_prior_writing): PD paid, RJ rejected, RV reversed; approved = paid + reversed
APPROVED_CLAIM_TYPES = ["PD", "RV"]
