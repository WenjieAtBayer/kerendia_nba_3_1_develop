# Kerendia NBA 3.1 – Feature selection results site

An interactive, single-file HTML site that presents the NBA 3.1 feature selection results: the methodology, the Top 2,000 features by SHAP importance, category and sub-category breakdowns, feature-level business context and writer / non-writer statistics. This folder contains the finished HTML, every input file, and the script that rebuilds the HTML from those inputs.

## Contents

```
kerendia_nba31_feature_selection_site/
├── output/
│   ├── feature_selection_results.html            Client version
│   └── feature_selection_results_internal.html   Internal version (adds the NBA 3.0 vs 3.1 comparison tabs)
├── data/
│   ├── shap_importance_test_top2000_business_justification.csv
│   ├── top2000_mean_median_writers_non_writers_c25_c26.xlsx
│   ├── feature_inventory_17k_category_distribution.xlsx
│   └── overlap/                                   NBA 3.0 vs 3.1 overlap analysis (internal version only)
│       ├── overlap_group_a_carried_forward_core.csv
│       ├── overlap_group_b_nba31_net_new.csv
│       ├── overlap_group_c_nba30_legacy_only.csv
│       └── overlap_nba30_vs_top2000_master.csv    Reference only; not read by the build
├── docs/
│   ├── 07_Client_Walkthrough_Model_Based_Feature_Selection.md
│   └── 01_nba_3_0_vs_3_1_top2000_overlap_analysis.md
├── src/
│   ├── template.html                              Page layout and styles
│   └── app.js                                     Page behaviour (tabs, charts, filters, export)
├── build_site.py                                  Rebuilds output/ from data/ and src/
├── requirements.txt
└── README.md
```

## Opening the results

Open either file in `output/` in a web browser (Chrome, Edge, Firefox or Safari). No server, installation or internet connection is needed: all data and code are inside the file. When online, the page loads the IBM Plex fonts from Google Fonts; offline, it falls back to system fonts and works the same.

| File | Tabs |
| --- | --- |
| `feature_selection_results.html` | Methodology, Overview, Category pivot, Feature explorer, Raw table |
| `feature_selection_results_internal.html` | The same, plus NBA 3.1 net-new and NBA 3.0 legacy-only |

The client version does not contain the NBA 3.0 vs 3.1 comparison data at all, not only the tabs.

**Full screen:** use the button at the right of the tab bar, or press **F**. Press **Esc** to exit. Where the browser does not allow full screen, the same button switches to a presentation layout inside the window.

## Rebuilding the HTML

Requirements: Python 3.10 or later, with pandas, numpy and openpyxl. Tested with Python 3.12, pandas 2.2.3 and 3.0.6, and openpyxl 3.1.5.

```bash
pip install -r requirements.txt
python build_site.py
```

The script writes both files to `output/`, replacing the ones there. If `data/overlap/` is missing, only the client version is built. The build is deterministic: the same inputs give byte-identical files on the pandas versions above.

The script checks the data as it goes (for example, that the two Top 2,000 files list the same features in the same order, and that every selected feature is in the inventory with the same category). It stops with an error if a check fails.

## What the build does

1. **Joins the Top 2,000 files.** The SHAP importance file and the writer / non-writer statistics file are joined on `RANK`.
2. **Moves payer-related features to Market access.** Features in Claims or Rx market whose name contains `REVERSED`, `REJECTED`, `APPROVED`, `PAY_TYPE`, `MEDICARE` or `MEDICAID` move to the Market access category. Their sub-category is unchanged. This moves 141 of the 2,000 features.
3. **Renames the tiers.** The tier labelled `Noise` in the source data is shown as **Weak**, leaving three tiers: Strong, Moderate and Weak.
4. **Prepares the feature inventory** (17,437 features before selection), used for Total features and Conversion rate:
   - The same Market access rule is applied, moving 903 inventory features.
   - The two `Not in dictionary` columns (`COHORT`, `SVC_DT`) are excluded, since they are an ID and a date, not candidate features.
   - The `Derived in combine` category is shown as **Calendar / launch timing**.
5. **Derives the cohort sizes.** For every feature, valid rows plus sentinel rows add up to the same total, which gives the writer and non-writer universe of each cohort. These sizes are used for the coverage percentages.
6. **Builds the internal comparison data** (internal version only):
   - Group B (NBA 3.1 net-new) themes and types are attached to the Top 2,000.
   - Themes named "Other (Claims)" or "Other (Rx market)" are shown as "Other (Market access)" for features moved in step 2.
   - Group C (NBA 3.0 legacy-only) reasons get client-friendly wording.
7. **Writes the HTML.** A compact copy of the data and the page code are embedded into one HTML file. For the client version, the code and markup between the `@internal-start` / `@internal-end` markers in `src/` are removed, along with the comparison data.

All of these rules are set at the top of `build_site.py`.

## Input files

| File | Used for |
| --- | --- |
| `shap_importance_test_top2000_business_justification.csv` | Top 2,000 features: rank, mean absolute SHAP and SHAP share (all cohorts, C25, C26), tier, category, sub-category, business definition and logic, product market, indication, channel / tactic, source view and source tables |
| `top2000_mean_median_writers_non_writers_c25_c26.xlsx` | Valid rows, mean and median for writers and non-writers in C25 and C26; fill share and top-value share |
| `feature_inventory_17k_category_distribution.xlsx` (sheet `Feature list`) | Total features per category and sub-category |
| `data/overlap/overlap_group_*.csv` | NBA 3.0 vs 3.1 comparison tabs (internal version only) |

## Editing the page

- **Layout and styles:** `src/template.html`. Colours are defined once as variables at the top, with a dark-mode set below them.
- **Behaviour:** `src/app.js`, with one section per tab.
- **Wording of definitions and tooltips:** the `DEF` object near the top of `src/app.js`. The Definitions section at the bottom of the page uses the same text.

Run `python build_site.py` after any change.
