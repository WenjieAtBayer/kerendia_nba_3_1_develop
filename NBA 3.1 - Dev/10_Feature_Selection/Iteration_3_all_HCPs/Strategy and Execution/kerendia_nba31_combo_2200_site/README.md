# Kerendia NBA 3.1 – Feature selection results site: combo model (2,200 features)

An interactive, single-file HTML site that presents the NBA 3.1 combo model's features: the methodology, the ablation that chose the 2,200-feature list and its backtest, the 2,200 features by SHAP importance, category and sub-category breakdowns, feature-level business context, writer / non-writer statistics, and the comparison with the NBA 3.0 model. This folder contains the finished HTML, every input file, and the script that rebuilds the HTML from those inputs.

The combo model uses 1,400 claims features (Claims, Rx market and Patient events) and 800 non-claims features. SHAP importance was calculated on test cohorts C25 and C26 together.

## Contents

```
kerendia_nba31_combo_2200_site/
├── output/
│   └── feature_selection_results_combo_2200.html
├── data/
│   ├── shap_importance_combo_2200.xlsx                 Combo model: 2,200 features, SHAP and business context
│   ├── all2200_mean_median_writers_non_writers_c25_c26.csv
│   ├── feature_inventory_17k_category_distribution.xlsx
│   └── NBA3_0_vs_NBA_3_1_Feature_Comp_v3.xlsx          NBA 3.0 vs 3.1 comparison; candidate pool ("All features")
├── docs/
│   ├── 01_methodology_summary.md                       Ablation method tab (tables read by the build)
│   ├── 02_backtesting_results.md                       Backtesting tab (tables read by the build)
│   └── 07_Client_Walkthrough_Model_Based_Feature_Selection.md
├── src/
│   ├── template.html                                   Page layout and styles
│   └── app.js                                          Page behaviour (tabs, charts, filters, export)
├── build_site.py                                       Rebuilds output/ from data/ and src/
├── requirements.txt
└── README.md
```

## Opening the results

Open `output/feature_selection_results_combo_2200.html` in a web browser (Chrome, Edge, Firefox or Safari). No server, installation or internet connection is needed: all data and code are inside the file. When online, the page loads the IBM Plex fonts from Google Fonts; offline, it falls back to system fonts and works the same.

Tabs: Methodology, Ablation method, Backtesting, Overview, Category pivot, Feature explorer, NBA 3.0 vs 3.1, Signal groups and Raw table.

**Full screen:** use the button at the right of the tab bar, or press **F**. Press **Esc** to exit. Where the browser does not allow full screen, the same button switches to a presentation layout inside the window.

The Methodology tab is unchanged from the 2,000-feature iteration until updated methodology text is available, except for its opening diagram, which shows the current inventory (17,481), candidates (11,264), the 2,200 features and their tiers.

## Rebuilding the HTML

Requirements: Python 3.10 or later, with pandas, numpy and openpyxl. Tested with Python 3.12, pandas 2.2.3 and 3.0.6, and openpyxl 3.1.5.

```bash
pip install -r requirements.txt
python build_site.py
```

The script writes `output/feature_selection_results_combo_2200.html`, replacing the file there. The build is deterministic: the same inputs give a byte-identical file on the pandas versions above. It checks the data as it goes and stops with an error if a check fails.

## What the build does

1. **Joins the combo files.** The SHAP workbook and the writer / non-writer statistics are joined on feature name, and their ranks must agree.
2. **Takes tiers and candidate-pool rank from the candidate-pool model** (the `All features` sheet of the comparison workbook). The tier "Noise" is shown as **Weak**, leaving Strong, Moderate and Weak.
3. **Moves payer-related features to Market access.** Features in Claims or Rx market whose name contains `REVERSED`, `REJECTED`, `APPROVED`, `PAY_TYPE`, `MEDICARE` or `MEDICAID` move to Market access, keeping their sub-category (412 of the 2,200). After this, Claims, Rx market and Patient events hold the 1,400 claims features.
4. **Prepares the feature inventory** for Total features and Conversion rate:
   - The 17k inventory, excluding the two `Not in dictionary` ID / date columns (`COHORT`, `SVC_DT`).
   - Plus the 44 step-2 features built for the NBA 3.1 candidate pool after the inventory snapshot (10 of them are among the 2,200), with categories from the files. The inventory then has 17,481 features.
   - The same Market access rule, and `Derived in combine` shown as **Calendar / launch timing**.
5. **Builds sub-category lineage.** Most sub-categories have one feature view. Where a sub-category has more than one (step-2 features are combine-derived), the Feature explorer lists each view with its feature count.
6. **Derives the cohort sizes** used for coverage: for every feature, valid rows plus sentinel rows add up to the same total.
7. **Builds the NBA 3.0 vs 3.1 comparison** from the `3.0 features`, `3.1 features (combo 2200)` and `Signal groups` sheets: the NBA 3.0 vs 3.1 tab at feature level, the Signal groups tab at group level. NBA 3.0 shares are shares of NBA 3.0 SHAP; NBA 3.1 shares are shares of the combo model's SHAP. Reviewer notes and comments are not used. The 9 groups only in NBA 3.0 and not in NBA 3.1 are race / ethnicity SDoH variables, which were excluded from NBA 3.1 for compliance reasons; their cards say so.
8. **Reads the ablation documents.** The tables in `docs/01_methodology_summary.md` (set-up, the five selection runs, the worked example, what survives once claims are known, the lift for non-writers, the three candidate lists) and `docs/02_backtesting_results.md` (top-K capture by month and group, largest gaps, model fit and calibration) feed the Ablation method and Backtesting tabs. The script checks them: every percentage must match its count and group total, the largest gaps and noise bands must reproduce from the cell values, and the worked example's baseline × multiplier must give its final value.
9. **Writes the HTML.** A compact copy of the data and the page code are embedded into one HTML file.

All of these rules are set at the top of `build_site.py`.

## Input files

| File | Used for |
| --- | --- |
| `shap_importance_combo_2200.xlsx` (sheet `3.1 features (combo 2200)`) | The 2,200 features: rank, mean absolute SHAP and SHAP share (C25 and C26 together), category, sub-category, business definition and logic, product market, indication, channel / tactic, source view and source tables |
| `all2200_mean_median_writers_non_writers_c25_c26.csv` | Valid rows, mean and median for writers and non-writers in C25 and C26; fill share and top-value share |
| `feature_inventory_17k_category_distribution.xlsx` (sheet `Feature list`) | Total features per category and sub-category |
| `NBA3_0_vs_NBA_3_1_Feature_Comp_v3.xlsx` (sheets `3.0 features`, `3.1 features (combo 2200)`, `Signal groups`, `All features`) | NBA 3.0 vs 3.1 and Signal groups tabs; Status vs NBA 3.0; tiers, candidate-pool rank and step-2 inventory features from `All features` |

## Editing the page

- **Layout and styles:** `src/template.html`. Colours are defined once as variables at the top, with a dark-mode set below them.
- **Behaviour:** `src/app.js`, with one section per tab.
- **Wording of definitions and tooltips:** the `DEF` object near the top of `src/app.js`. The Definitions section at the bottom of the page uses the same text.

Run `python build_site.py` after any change.
