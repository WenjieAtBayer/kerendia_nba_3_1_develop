#!/usr/bin/env python3
"""Build the Kerendia NBA 3.1 feature selection results site.

Run from anywhere:  python build_site.py

Reads the input files in data/, applies the business rules described in README.md,
and writes two self-contained HTML files to output/:
  feature_selection_results.html            client version (no NBA 3.0 vs 3.1 comparison)
  feature_selection_results_internal.html   internal version (adds the two comparison tabs)
The internal version is only built when the files in data/overlap/ are present.
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA, SRC, OUT = ROOT / 'data', ROOT / 'src', ROOT / 'output'
F_SHAP = DATA / 'shap_importance_test_top2000_business_justification.csv'
F_STATS = DATA / 'top2000_mean_median_writers_non_writers_c25_c26.xlsx'
F_INV = DATA / 'feature_inventory_17k_category_distribution.xlsx'
F_GA = DATA / 'overlap' / 'overlap_group_a_carried_forward_core.csv'
F_GB = DATA / 'overlap' / 'overlap_group_b_nba31_net_new.csv'
F_GC = DATA / 'overlap' / 'overlap_group_c_nba30_legacy_only.csv'

# ---------------------------------------------------------------------------
# Business rules agreed for the site
# ---------------------------------------------------------------------------
# Features whose name contains one of these keywords move from Claims / Rx market
# to Market access. Their sub-category is unchanged.
MARKET_ACCESS_KEYWORDS = ['REVERSED', 'REJECTED', 'APPROVED', 'PAY_TYPE', 'MEDICARE', 'MEDICAID']
MARKET_ACCESS_FROM = ['Claims', 'Rx market']
# The former "Noise" tier is shown as "Weak".
TIER_RENAME = {'Noise': 'Weak'}
TIERS = ['Strong', 'Moderate', 'Weak']
# Inventory: ID / date columns (COHORT, SVC_DT) are not candidate features.
INVENTORY_EXCLUDE_CATEGORY = 'Not in dictionary'
INVENTORY_CATEGORY_RENAME = {'Derived in combine': 'Calendar / launch timing'}
# Client-friendly wording of the Group C (NBA 3.0 legacy-only) reasons.
REASON_LABEL = {
    'In 3.1 but outside Top 2,000': 'In NBA 3.1, ranked outside the Top 2,000',
    'Concept not rebuilt in 3.1 (no Top-2000 equivalent)': 'Concept not rebuilt in NBA 3.1',
    'Not in 3.1 – this window/measure was not rebuilt (no Top-2000 feature within window ratio 4)': 'Time window or measure not rebuilt in NBA 3.1',
    'Not in 3.1 – drug dropped from 3.1 event lists': 'Drug dropped from NBA 3.1 event lists'}
REF_MATCH = ['Same name', 'Renamed', 'Close substitute']


def to_market_access(frame):
    """Rows whose feature name contains a keyword and whose category is Claims or Rx market."""
    hit = frame.FEATURE.str.upper().apply(lambda s: any(k in s for k in MARKET_ACCESS_KEYWORDS))
    return hit & frame.CATEGORY.isin(MARKET_ACCESS_FROM)


def r(v, s=6):
    """Round to s significant digits to keep the embedded data small."""
    v = float(v)
    return 0 if v == 0 else float(f'{v:.{s}g}')


def prepare():
    # --- Top 2,000: SHAP importance + writer / non-writer statistics ---
    shap = pd.read_csv(F_SHAP)
    stats = pd.read_excel(F_STATS)
    df = shap.merge(stats.drop(columns=['FEATURE']), on='RANK', how='left', validate='1:1')
    assert (df.FEATURE.values == stats.set_index('RANK').loc[df.RANK, 'FEATURE'].values).all(), \
        'feature names differ between the two Top 2,000 files'
    assert df.C25_WRITERS_MEAN.notna().all()

    mv = to_market_access(df)
    df.loc[mv, 'CATEGORY'] = 'Market access'
    df['TIER'] = df.TIER.replace(TIER_RENAME)
    assert set(df.TIER) == set(TIERS)
    print(f'Top 2,000: {len(df)} features, {int(mv.sum())} moved to Market access')

    # --- NBA 3.0 vs 3.1 overlap (internal version only) ---
    overlap = F_GA.exists() and F_GB.exists() and F_GC.exists()
    if overlap:
        ga, gb, gc = pd.read_csv(F_GA), pd.read_csv(F_GB), pd.read_csv(F_GC)
        assert gb.NBA31_FEATURE.isin(df.FEATURE).all() and len(gb) + ga.NBA31_COUNTERPART.nunique() == len(df)
        assert not set(gb.NBA31_FEATURE) & set(ga.NBA31_COUNTERPART)
        assert not gc.REF_NBA31_NAME.dropna().isin(df.FEATURE).any()
        gbi = gb.set_index('NBA31_FEATURE')
        df['GRP_B'] = df.FEATURE.isin(gbi.index)
        df['THEME'] = df.FEATURE.map(gbi.THEME)
        df['SIB'] = df.FEATURE.map(gbi.SIBLING_OF_A).eq(True)
        # keep "Other (<category>)" themes in line with the reclassified category
        oth = df.THEME.isin(['Other (Claims)', 'Other (Rx market)']) & (df.CATEGORY == 'Market access')
        df.loc[oth, 'THEME'] = 'Other (Market access)'
        print(f'Overlap: {int(df.GRP_B.sum())} net-new (Group B), {len(gc)} legacy-only (Group C), {int(oth.sum())} themes relabelled')
    else:
        print('Overlap files not found in data/overlap/: building the client version only')

    # Cohort universe sizes: valid rows + sentinel rows add up to the same total for every feature
    universe = {'c25w': int(stats.C25_WRITERS_N_VALID.max()), 'c25n': int(stats.C25_NON_WRITERS_N_VALID.max()),
                'c26w': int(stats.C26_WRITERS_N_VALID.max()), 'c26n': int(stats.C26_NON_WRITERS_N_VALID.max())}
    valid = stats.C25_WRITERS_N_VALID + stats.C25_NON_WRITERS_N_VALID + stats.C26_WRITERS_N_VALID + stats.C26_NON_WRITERS_N_VALID
    assert ((valid + stats.SENTINEL_ROWS_EXCLUDED) == sum(universe.values())).all(), 'valid rows + sentinels must equal the universe'

    subs = df.groupby(['CATEGORY', 'SUB_CATEGORY']).agg(
        view=('SOURCE_VIEW', 'first'), tables=('SOURCE_TABLES_AND_FILES', 'first'),
        nv=('SOURCE_VIEW', 'nunique'), nt=('SOURCE_TABLES_AND_FILES', 'nunique')).reset_index()
    assert subs['nv'].max() == 1 and subs['nt'].max() == 1, 'each sub-category must have one source view'

    # --- Feature inventory (before selection), for total features and conversion rate ---
    inv = pd.read_excel(F_INV, sheet_name='Feature list')
    inv = inv[inv.CATEGORY != INVENTORY_EXCLUDE_CATEGORY].copy()
    imv = to_market_access(inv)
    inv.loc[imv, 'CATEGORY'] = 'Market access'
    inv['CATEGORY'] = inv.CATEGORY.replace(INVENTORY_CATEGORY_RENAME)
    chk = df[['FEATURE', 'CATEGORY', 'SUB_CATEGORY']].merge(
        inv[['FEATURE', 'CATEGORY', 'SUB_CATEGORY']], on='FEATURE', how='left', suffixes=('', '_I'))
    assert chk.CATEGORY_I.notna().all() and (chk.CATEGORY == chk.CATEGORY_I).all() and (chk.SUB_CATEGORY == chk.SUB_CATEGORY_I).all(), \
        'every selected feature must be in the inventory with the same category and sub-category'
    ic = inv.groupby(['CATEGORY', 'SUB_CATEGORY']).agg(
        inv=('FEATURE', 'size'),
        iview=('SOURCE_VIEW', lambda s: s.dropna().mode().iat[0] if s.notna().any() else '')).reset_index()
    subs = subs.merge(ic, on=['CATEGORY', 'SUB_CATEGORY'], how='outer', validate='1:1')
    assert subs['inv'].notna().all()
    subs['view'] = subs['view'].fillna(subs['iview'])
    subs['tables'] = subs['tables'].fillna('')
    print(f'Inventory: {len(inv)} features, {int(imv.sum())} moved to Market access, '
          f'{int(subs["nv"].isna().sum())} sub-categories with nothing selected')

    # --- Lookup tables and compact rows for the page ---
    cats = list(df.groupby('CATEGORY').PCT_IMPORTANCE.sum().sort_values(ascending=False).index)
    extra = inv[~inv.CATEGORY.isin(cats)].CATEGORY.value_counts()
    cats += sorted(extra.index, key=lambda c: (-int(extra[c]), c))
    subs['ci'] = subs['CATEGORY'].map({k: i for i, k in enumerate(cats)})
    subs = subs.sort_values(['ci', 'SUB_CATEGORY']).reset_index(drop=True)
    subidx = {(s['CATEGORY'], s['SUB_CATEGORY']): i for i, s in subs.iterrows()}

    def lookup(col):   # most frequent first; ties by name, so every pandas version gives the same order
        counts = df[col].value_counts()
        vals = sorted(counts.index, key=lambda v: (-int(counts[v]), v))
        return vals, {v: i for i, v in enumerate(vals)}
    prod, pi = lookup('PRODUCT_MARKET')
    ind, ii = lookup('TARGET_INDICATION')
    tac, ti = lookup('ATTRIBUTED_CHANNEL_TACTIC')

    if overlap:
        themes = list(df[df.GRP_B].groupby('THEME').PCT_IMPORTANCE.sum().sort_values(ascending=False).index)
        themes_i = {t: i for i, t in enumerate(themes)}

    rows = []
    for _, q in df.sort_values('RANK').iterrows():
        row = [int(q.RANK), int(q.RANK_ALL), q.FEATURE, subidx[(q.CATEGORY, q.SUB_CATEGORY)], TIERS.index(q.TIER),
               pi[q.PRODUCT_MARKET], ii[q.TARGET_INDICATION], ti[q.ATTRIBUTED_CHANNEL_TACTIC],
               r(q.MEAN_ABS_SHAP), r(q.PCT_IMPORTANCE), r(q.MEAN_ABS_SHAP_C25), r(q.PCT_IMPORTANCE_C25),
               r(q.MEAN_ABS_SHAP_C26), r(q.PCT_IMPORTANCE_C26),
               q.BUSINESS_DEFINITION, q.BUSINESS_LOGIC,
               r(q.C25_WRITERS_MEAN), r(q.C25_WRITERS_MEDIAN), int(q.C25_WRITERS_N_VALID),
               r(q.C25_NON_WRITERS_MEAN), r(q.C25_NON_WRITERS_MEDIAN), int(q.C25_NON_WRITERS_N_VALID),
               r(q.C26_WRITERS_MEAN), r(q.C26_WRITERS_MEDIAN), int(q.C26_WRITERS_N_VALID),
               r(q.C26_NON_WRITERS_MEAN), r(q.C26_NON_WRITERS_MEDIAN), int(q.C26_NON_WRITERS_N_VALID),
               r(q.WRITERS_FILL_SHARE, 5), r(q.WRITERS_TOP_VALUE_SHARE, 5),
               r(q.NON_WRITERS_FILL_SHARE, 5), r(q.NON_WRITERS_TOP_VALUE_SHARE, 5)]
        if overlap:
            row += [1 if q.GRP_B else 0, themes_i[q.THEME] if q.GRP_B else -1, 1 if q.SIB else 0]
        rows.append(row)

    data = {'universe': universe, 'cats': cats, 'tiers': TIERS,
            'subs': [{'cat': int(s['ci']), 'name': s['SUB_CATEGORY'], 'view': s['view'], 'tables': s['tables'], 'inv': int(s['inv'])}
                     for _, s in subs.iterrows()],
            'invTotal': int(len(inv)), 'prod': prod, 'ind': ind, 'tac': tac, 'rows': rows}

    if overlap:
        assert set(gc.C_REASON) == set(REASON_LABEL)
        reasons = list(REASON_LABEL)
        fams = list(gc.groupby('NBA30_FAMILY').NBA30_SHAP_SHARE_PCT.sum().sort_values(ascending=False).index)
        crow = []
        for _, q in gc.sort_values('NBA30_RANK').iterrows():
            has = isinstance(q.REF_NBA31_NAME, str)
            if has:
                assert q.REF_MATCH_CATEGORY in REF_MATCH and q.C_REASON == reasons[0]
            crow.append([q.NBA30_FEATURE, int(q.NBA30_RANK), fams.index(q.NBA30_FAMILY), r(q.NBA30_SHAP_SHARE_PCT),
                         reasons.index(q.C_REASON), REF_MATCH.index(q.REF_MATCH_CATEGORY) if has else -1,
                         q.REF_NBA31_NAME if has else '', int(q.NBA31_RANK_ALL_OF_REF) if has else 0])
        data['themes'] = themes
        data['gc'] = {'n30': int(len(ga) + len(gc)), 'fams': fams, 'reasons': [REASON_LABEL[k] for k in reasons],
                      'refm': REF_MATCH, 'rows': crow}
    return data, overlap


# Code and markup between these markers in src/ belong to the internal version only.
JS_BLOCK = re.compile(r'/\*@internal-start\*/.*?/\*@internal-end\*/', re.S)
HTML_BLOCK = re.compile(r'<!--@internal-start-->.*?<!--@internal-end-->\n?', re.S)


def render(data, internal):
    tpl = (SRC / 'template.html').read_text(encoding='utf-8')
    app = (SRC / 'app.js').read_text(encoding='utf-8')
    d = dict(data)
    if internal:
        app = app.replace('/*@internal-start*/', '').replace('/*@internal-end*/', '')
        tpl = tpl.replace('<!--@internal-start-->', '').replace('<!--@internal-end-->', '')
    else:   # client version: drop the comparison tabs, their code and their data
        app, tpl = JS_BLOCK.sub('', app), HTML_BLOCK.sub('', tpl)
        d.pop('themes', None)
        d.pop('gc', None)
        d['rows'] = [row[:32] for row in data['rows']]
    assert '@internal' not in app and '@internal' not in tpl
    payload = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return tpl.replace('/*__DATA__*/null', payload, 1).replace('/*__APP__*/', app, 1)


def main():
    data, overlap = prepare()
    OUT.mkdir(exist_ok=True)
    builds = [('feature_selection_results.html', False)]
    if overlap:
        builds.append(('feature_selection_results_internal.html', True))
    for name, internal in builds:
        html = render(data, internal)
        (OUT / name).write_text(html, encoding='utf-8')
        print(f'Wrote output/{name} ({len(html.encode("utf-8")) / 1e6:.2f} MB)')


if __name__ == '__main__':
    main()
