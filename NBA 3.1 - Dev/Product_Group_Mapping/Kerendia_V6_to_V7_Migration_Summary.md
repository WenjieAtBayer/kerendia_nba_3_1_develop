# Kerendia NBA 3.1 - LAAD-Based LRx Migration: V6 to V7

This document summarizes the move from `kerendia_laad_based_lrx_v6` to `kerendia_laad_based_lrx_v7` for the HCP Rx feature notebooks (26 NBRx, 27 NRx, 28 TRx). Detailed decisions are in `Kerendia_V7_Mapping_Decisions_2026_11_17.md`.

Supporting files:

| File | Purpose | Rows |
| --- | --- | --- |
| `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv` | Re-labels V6-style `SWITCH_FROM` / `ADD_ON_TO` values to V7 `PRODUCT_GROUP` names | 73 |
| `Kerendia_V7_Product_Group_Priority_2026_11_17.csv` | V7 product-group priorities and the resulting action (keep / prune / drop) | 67 |

## 1. Migration Summary

### 1.1 Additional columns

V6 has 30 columns; V7 has 33. All 30 V6 columns are retained in V7 with the same names. V7 adds three columns:

| New V7 column | Description |
| --- | --- |
| `SPECIALTY_GROUP_ALIGNED` | Aligned version of `SPECIALTY_GROUP` |
| `PRODUCT_CLASS` | Therapeutic class of the V7 `PRODUCT_GROUP` (`V7_PRODUCT_CLASS` in the V7 product mapping) |
| `INDICATION_GROUP_APP1` | V7 indication grouping including T1D. This is the indication column used for V7 (see 1.4) |

### 1.2 Product Group names changed in V7

V7 `PRODUCT_GROUP` uses a new naming convention, defined in `Kerendia_Market_Basket_Product_Group_Mapping_V7.csv` (`PRODUCT_NAME` -> `PRODUCT_GROUP_V6` -> `V7_PRODUCT_GROUP`). In the data from Sep 2025 onward, V6 has 70 distinct product groups and V7 has 63 (the V7 mapping defines 67 groups in total).

The main changes (from `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv`, `V7_TARGET_GROUPS`):

* **Class-level renames (shorter names):** `ACE INHIBITORS AND COMBOS` -> `ACE`; `ANGIOTENSIN II RECEPTOR ANTAGONISTS AND COMBOS` -> `ARB`; `BETA BLOCKERS AND COMBOS` -> `BB`; `CALCIUM CHANNEL BLOCKERS AND COMBOS` -> `CCB`; `CGM AND SUPPLIES` -> `CGM`; `ALISKIREN HEMIFUM` -> `ALISKIREN`.
* **Consolidation of brands into a class:**
  * DPP4 brands (`JANUVIA`, `TRADJENTA`, `ONGLYZA`, `NESINA`, `ZITUVIO`, ...) -> `DPP4`
  * `GLIMEPIRIDE`, `GLIPIZIDE`, `GLYBURIDE` and their combos -> `SULFONYLUREAS`
  * Phosphate binders, iron, ESAs, vitamin D analogs -> `CKD SUPPORTIVE`
  * Older oral agents (`ACARBOSE`, `ACTOS`, `CYCLOSET`, `MIGLITOL`, `PRANDIN`, `STARLIX`, ...) -> `OTHERS`
  * `BASAL (LONG-ACTING) INSULIN`, `INSULIN GLAR M SOL`, `REZVOGLAR KWIKPEN` -> `BASAL INSULIN`
  * `PRE-MIXED INSULIN`, `RAPID-ACTING INSULIN`, `SHORT-ACTING HUMAN INSULIN` -> `OTHER INSULIN`
* **Split of V6 groups into product-level groups:**
  * `MINERALOCORTICOID RECEPTOR ANTAGONISTS` -> `SPIRONOLACTONE`, `EPLERENONE`, `ALDACTONE`, `INSPRA`
  * `ENTRESTO` -> `ENTRESTO BRAND` and `ENTRESTO GENERIC` (generic is new in V7, `ADDED_IN_V7 = True`)
  * `EMPAGLIFLOZIN_JARDIANCE COMBOS` -> `SYNJARDY`, `SYNJARDY XR`, `TRIJARDY XR`
  * `CANAGLIFLOZIN_INVOKANA COMBOS` -> `INVOKAMET`, `INVOKAMET XR`
  * `DAPAGLIFLOZIN_FARXIGA COMBOS` -> `XIGDUO XR`, `DAPAGLIFLOZIN/METFORMIN H`, `QTERN`
  * `DIURETICS AND COMBOS` -> `DIURETICS` (plus small `SPIRONOLACTONE` and `ALDACTAZIDE` shares)
  * `OTHERS` -> `OTHERS`, `GLYXAMBI`, `SEGLUROMET`, `CAROSPIR`
  * `SYMLINPEN` -> `SYMLINPEN 60`, `SYMLINPEN 120`; `VICTOZA` -> `VICTOZA`, `LIRAGLUTIDE`; `BYETTA` -> `BYETTA`, `EXENATIDE`
  * `BYDUREON` -> `BYDUREON BCISE` (plus `BYDUREON PEN`, `BYDUREON`); `WEGOVY` -> `WEGOVY`, `WEGOVY HD`; `TEKTURNA` -> `TEKTURNA`, `TEKTURNA HCT`; `BRENZAVVY` -> `BRENZAVVY`, `BEXAGLIFLOZIN`
* **One-to-one renames of single products:** `FARXIGA GENERICS` -> `FARXIGA GENERIC`; `ERTUGLIFLOZIN_STEGLATRO COMBOS` -> `STEGLUJAN`; `SOLIQUA` -> `SOLIQUA 100/33`; `XULTOPHY` -> `XULTOPHY 100/3.6`
* **New in V7:** `BAXFENDY` (new launch, no V6 history).

### 1.3 SWITCH_FROM and ADD_ON_TO keep the V6 naming convention

Only `PRODUCT_GROUP` was renamed in V7. `SWITCH_FROM` and `ADD_ON_TO` still carry the V6 product-group names (e.g. `ACE INHIBITORS AND COMBOS`, `MINERALOCORTICOID RECEPTOR ANTAGONISTS`, `ENTRESTO`). In the data from Sep 2025 onward, V7 has 70 distinct `SWITCH_FROM` values and 69 `ADD_ON_TO` values, all V6-style names; the only non-V6 value is `BAXFENDY`, the new V7 product.

As a result, the switch and add-on features did not line up with the product-group features. Section 2 describes how they were re-labelled to V7 names.

### 1.4 Indications in V6 vs V7

For V7, the indication column used is `INDICATION_GROUP_APP1`. Notebooks 26/27/28 read it as their indication column (16 values, no merging).

| | V6 `INDICATION_GROUP` | V7 `INDICATION_GROUP_APP1` |
| --- | --- | --- |
| Number of values | 16 | 16 |
| Diseases combined | T2D, CKD, HF, CVD | T2D, CKD, HF, T1D |
| Catch-all group | `ALL_OTHERS` | `OTHERS` |
| T1D groups | None | 8 |

V6 `INDICATION_GROUP` values:

* Without CVD: `T2D`, `CKD`, `HF`, `T2D + CKD`, `T2D + HF`, `CKD + HF`, `T2D + CKD + HF`
* With CVD: `CVD`, `T2D + CVD`, `CKD + CVD`, `CVD + HF`, `T2D + CKD + CVD`, `T2D + CVD + HF`, `CKD + CVD + HF`, `T2D + CKD + CVD + HF`
* Catch-all: `ALL_OTHERS`

V7 `INDICATION_GROUP_APP1` values:

* Without T1D: `T2D`, `CKD`, `HF`, `T2D + CKD`, `T2D + HF`, `CKD + HF`, `T2D + CKD + HF`, `OTHERS`
* With T1D: `T1D`, `T1D + CKD`, `T1D + HF`, `T1D + CKD + HF`, `T1D + T2D`, `T1D + T2D + CKD`, `T1D + T2D + HF`, `T1D + T2D + CKD + HF`

**Has the T1D indication been added? Yes.** V7 `INDICATION_GROUP_APP1` adds 8 T1D groups. CVD is no longer an indication dimension (the 8 V6 CVD combinations are gone), and `ALL_OTHERS` is renamed `OTHERS`. The value count stays at 16, but the groups are different, so indication features are not directly comparable between V6 and V7.

## 2. SWITCH_FROM / ADD_ON_TO alignment

Every V6-style value was looked up as `PRODUCT_GROUP_V6` in the V7 product mapping, which gives the V7 group(s) its products now belong to. All 73 values found a match.

Each value was assigned with the first rule that applies:

| Rule | When it applies | Decision | Values |
| --- | --- | --- | --- |
| R1 | All products map to one V7 group | Use that V7 group | 58 |
| R2 | One V7 group holds at least 80% of the V6 group's TRx (or the targets have no TRx and one target has the same name) | Use the dominant V7 group | 10 |
| R3 | Below 80%, but all targets are the same brand family or molecule | Use the largest V7 group | 3 |
| R4 | No V7 group is a fair label | Keep a combined label | 2 |

Result: the 73 V6-style values collapse to 46 aligned values. The switch/add-on data only records a group name, not the product, so a V6 group that splits into several V7 groups cannot be divided exactly. Rules R2-R4 choose the least misleading single label.

Values that are not one-to-one:

| V6 value | Aligned value | Rule | Why |
| --- | --- | --- | --- |
| `MINERALOCORTICOID RECEPTOR ANTAGONISTS` | `SPIRONOLACTONE` | R2 | Spironolactone 97% of TRx; eplerenone 3% |
| `DAPAGLIFLOZIN_FARXIGA COMBOS` | `XIGDUO XR` | R2 | Xigduo XR 82%; dapagliflozin/metformin generic 18% |
| `DIURETICS AND COMBOS` | `DIURETICS` | R2 | Diuretics 99.6%; spironolactone combos under 0.5% |
| `OTHERS` | `OTHERS` | R2 | Others 97%; Glyxambi 2% |
| `BYETTA` | `BYETTA` | R2 | Byetta 83%; generic exenatide 17% |
| `BYDUREON` | `BYDUREON BCISE` | R2 | Bcise holds about 100% |
| `BRENZAVVY`, `WEGOVY`, `TEKTURNA` | same name | R2 | Each holds 99-100% |
| `ADLYXIN` | `ADLYXIN` | R2 | No TRx in either target; kept the same-name group |
| `CANAGLIFLOZIN_INVOKANA COMBOS` | `INVOKAMET` | R3 | Invokamet 55%, Invokamet XR 45%; same brand family |
| `VICTOZA` | `LIRAGLUTIDE` | R3 | Generic liraglutide 70%, Victoza 30%; same molecule |
| `SYMLINPEN` | `SYMLINPEN 60` | R3 | 60 pen 68%, 120 pen 32%; same product |
| `ENTRESTO` | `ENTRESTO` (combined) | R4 | Brand 52% vs generic 48%; brand vs generic matters commercially, so neither label is used |
| `EMPAGLIFLOZIN_JARDIANCE COMBOS` | `EMPAGLIFLOZIN_JARDIANCE COMBOS` (kept) | R4 | Synjardy XR 58%, Synjardy 28%, Trijardy XR 14%; different brands, no fair single label |

`ENTRESTO` and `EMPAGLIFLOZIN_JARDIANCE COMBOS` are the only two aligned values that are not V7 `PRODUCT_GROUP` names (`IN_V7_PRODUCT_GROUP = False`). The full value-by-value mapping is in `Kerendia_V7_Switch_AddOn_Mapping_2026_11_17.csv` (`V6_VALUE` -> `V7_ALIGNED_VALUE`).

## 3. V7 priorities and pruning

The v4 pruning rule is: product groups with priority above 4 keep only their 1 and 12-month windows (3-month, 6-month and running-total columns are dropped). The v4 priority file is keyed on V6 group names, so a new priority table was built for the V7 groups.

1. Join v4 to the V7 mapping on `PRODUCT_NAME`. A V7 group's priority is the **lowest (most important) priority** among its products. Used for most groups.
2. If none of a V7 group's products appear in v4, use the lowest v4 priority of its `PRODUCT_GROUP_V6` group(s).
3. If neither exists, decide manually (only `BAXFENDY`).

`SOURCE` in `Kerendia_V7_Product_Group_Priority_2026_11_17.csv` records which step was used for each group. Taking the lowest priority means a group that contains any important product keeps its full windows.

Decisions:

* **BAXFENDY:** new in V7 with no v4 history. Assigned priority 3 so a new launch keeps its full 1/3/6/12-month windows.
* **VERQUVO and CCB (user decision, 2026-11-17):** v4 gives both priority 5. Overridden to priority 4 so they keep all windows.
* **BASAL INSULIN (user decision, 2026-11-17):** left at its derived priority 2 (not pruned).
* **Dropped groups:** `BEXAGLIFLOZIN`, `TEKTURNA` and `TEKTURNA HCT` stay dropped (current `DROP_GROUPS`), regardless of priority.
* **v4 priorities are otherwise used as-is.**

Result (67 V7 groups):

| Action | Groups |
| --- | --- |
| `KEEP_ALL_WINDOWS` (priority 1-4) | 56 |
| `PRUNE_3M_6M_RT` (priority 5-6) | 8 |
| `DROP` | 3 |

Pruned groups: `BB`, `CGM`, `METFORMIN`, `OTHER INSULIN`, `SULFONYLUREAS`, `SYMLINPEN 120`, `SYMLINPEN 60`, `ZEPBOUND`.

Differences from the V6 pruning (V6 pruned 16 groups):

* **VERQUVO** was pruned in V6; now kept with all windows (user decision).
* **CCB** keeps all windows (user decision), as in V6.
* **ZEPBOUND** (priority 6) is pruned, as in V6.
* **BASAL INSULIN** is no longer pruned (V6 pruned `BASAL_LONG_ACTING_INSULIN`); the V7 group includes products with v4 priority 2.
* Alogliptin combos were pruned in V6; they are now part of `DPP4` (priority 2, not pruned).
