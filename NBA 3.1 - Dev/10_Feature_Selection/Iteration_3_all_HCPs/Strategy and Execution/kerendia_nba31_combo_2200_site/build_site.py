#!/usr/bin/env python3
"""Build the Kerendia NBA 3.1 combo model results site (2,200 features).

Run from anywhere:  python build_site.py

Reads the input files in data/, applies the business rules described in README.md,
and writes one self-contained HTML file: output/feature_selection_results_combo_2200.html
"""
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA, SRC, OUT = ROOT / 'data', ROOT / 'src', ROOT / 'output'
OUT_NAME = 'feature_selection_results_combo_2200.html'
F_SHAP = DATA / 'shap_importance_combo_2200.xlsx'
SHAP_SHEET = '3.1 features (combo 2200)'
F_STATS = DATA / 'all2200_mean_median_writers_non_writers_c25_c26.csv'
F_INV = DATA / 'feature_inventory_17k_category_distribution.xlsx'
F_CMP = DATA / 'NBA3_0_vs_NBA_3_1_Feature_Comp_v3.xlsx'
CMP_31_SHEET = '3.1 features (combo 2200)'
POOL_SHEET = 'All features'     # the NBA 3.1 candidate-pool model (all candidates, plus 500 shadow features)
DOC_ABLATION = ROOT / 'docs' / '01_methodology_summary.md'      # Ablation method tab
DOC_BACKTEST = ROOT / 'docs' / '02_backtesting_results.md'      # Backtesting tab

# ---------------------------------------------------------------------------
# Business rules agreed for the site
# ---------------------------------------------------------------------------
# Features whose name contains one of these keywords move from Claims / Rx market
# to Market access. Their sub-category is unchanged.
MARKET_ACCESS_KEYWORDS = ['REVERSED', 'REJECTED', 'APPROVED', 'PAY_TYPE', 'MEDICARE', 'MEDICAID']
MARKET_ACCESS_FROM = ['Claims', 'Rx market']
# Combo model: claims features are these three categories (after the Market access rule); the rest are non-claims.
CLAIMS_CATEGORIES = ['Claims', 'Rx market', 'Patient events']
# Tiers come from the candidate-pool model ('All features' sheet). The former "Noise" tier is shown as "Weak".
TIER_RENAME = {'Noise': 'Weak'}
TIERS = ['Strong', 'Moderate', 'Weak']
# Inventory: ID / date columns (COHORT, SVC_DT) are not candidate features.
INVENTORY_EXCLUDE_CATEGORY = 'Not in dictionary'
CATEGORY_RENAME = {'Derived in combine': 'Calendar / launch timing'}
SUB_CATEGORY_RENAME = {('Calendar / launch timing', 'Calendar'): 'Calendar / launch timing'}
# Signal groups only in NBA 3.0 and not in NBA 3.1: race / ethnicity SDoH variables, excluded for compliance.
COMPLIANCE_GROUP_RULE = r'^SDoH (race|pov) '
COMPLIANCE_TEXT = 'Excluded from NBA 3.1 for compliance reasons'
# NBA 3.0 vs 3.1 comparison: source wording -> wording shown on the site (order = display order)
MATCH_TYPES = {
    '1. Same feature - exact name': 'Same feature – exact name',
    '2. Same feature - different time window': 'Same feature – different time window',
    '3. Same feature - renamed / re-engineered': 'Same feature – renamed / re-engineered',
    '4. Same signal - different construction': 'Same signal – different construction',
    '5. Related signal - different cut': 'Related signal – different cut',
    '6. Tested in 3.1, not retained': 'Tested in NBA 3.1, not retained',
    '7. Not carried into 3.1': 'Not carried into NBA 3.1'}
CAPTURE = {'Y': 'Captured in NBA 3.1', 'Partial': 'Partly captured – related cut only', 'N': 'Not captured'}
STATUS_31 = {
    '1. Carried over - same feature': 'Carried over – same feature',
    '2. Carried over - same signal': 'Carried over – same signal',
    '3. Incremental - deeper cut of a 3.0 signal': 'Incremental – deeper cut of a 3.0 signal',
    '4. Incremental - net-new signal': 'Incremental – net-new signal'}
GROUP_STATUS = {
    'Common - in both versions': 'In both versions',
    '3.0 only - related cut in 3.1': 'Only in NBA 3.0 – related cut in NBA 3.1',
    '3.0 only - not in 3.1': 'Only in NBA 3.0 – not in NBA 3.1',
    '3.1 only - deeper cut of a 3.0 signal': 'Only in NBA 3.1 – deeper cut of a 3.0 signal',
    '3.1 only - net-new signal': 'Only in NBA 3.1 – net-new signal'}


def to_market_access(frame):
    """Rows whose feature name contains a keyword and whose category is Claims or Rx market."""
    hit = frame.FEATURE.str.upper().apply(lambda s: any(k in s for k in MARKET_ACCESS_KEYWORDS))
    return hit & frame.CATEGORY.isin(MARKET_ACCESS_FROM)


def r(v, s=6):
    """Round to s significant digits to keep the embedded data small."""
    v = float(v)
    return 0 if v == 0 else float(f'{v:.{s}g}')


def rename_categories(frame):
    frame['CATEGORY'] = frame.CATEGORY.replace(CATEGORY_RENAME)
    for (cat, sub), new in SUB_CATEGORY_RENAME.items():
        frame.loc[(frame.CATEGORY == cat) & (frame.SUB_CATEGORY == sub), 'SUB_CATEGORY'] = new
    return frame


def compare(df):
    """NBA 3.0 vs 3.1 comparison from the team's workbook (feature level and signal-group level)."""
    f30 = pd.read_excel(F_CMP, sheet_name='3.0 features')
    f31 = pd.read_excel(F_CMP, sheet_name=CMP_31_SHEET)
    grp = pd.read_excel(F_CMP, sheet_name='Signal groups')
    assert len(f31) == len(df) and set(f31.FEATURE) == set(df.FEATURE), '3.1 sheet must list the same 2,000 features'
    assert grp['Signal group'].is_unique and f30.Feature.is_unique
    assert set(f30['Signal group']) | set(f31['Signal group']) <= set(grp['Signal group'])
    assert set(f30['Match type']) <= set(MATCH_TYPES) and set(f31['Status vs 3.0']) == set(STATUS_31)
    assert set(grp['Group status']) == set(GROUP_STATUS)
    assert f31['Closest 3.0 feature'].dropna().isin(f30.Feature).all()

    match_raw, st_raw, gst_raw, cap_raw = list(MATCH_TYPES), list(STATUS_31), list(GROUP_STATUS), list(CAPTURE)
    assert set(f30['Signal in 3.1?']) == set(CAPTURE)

    scats = sorted(grp['Signal category'].unique())
    groups = [[scats.index(g['Signal category']), g['Signal group'], gst_raw.index(g['Group status'])] for _, g in grp.iterrows()]
    gidx = {g['Signal group']: i for i, g in grp.iterrows()}

    f30 = f30.assign(SHARE=f30.Percentage / f30.Percentage.sum() * 100).sort_values('Mean_Abs_SHAP', ascending=False)
    cats30 = list(f30.groupby('Category').SHARE.sum().sort_values(ascending=False).index)
    subs30 = sorted(f30['Sub Category'].unique())
    name30 = list(f30.Feature)
    rank = dict(zip(df.FEATURE, df.RANK))
    rows30 = []
    for _, q in f30.iterrows():
        closest = q['Closest 3.1 feature']
        has = isinstance(closest, str)
        if has:
            assert rank[closest] == q['Closest 3.1 rank']
        tier = q['Best 3.1 tier among matches']
        tier = TIER_RENAME.get(tier, tier) if isinstance(tier, str) else None
        rows30.append([q.Feature, r(q.SHARE), cats30.index(q.Category), subs30.index(q['Sub Category']), match_raw.index(q['Match type']),
                       cap_raw.index(q['Signal in 3.1?']), gidx[q['Signal group']], int(q['Closest 3.1 rank']) if has else 0, TIERS.index(tier) if tier else -1,
                       int(q['# 3.1 matches']) if pd.notna(q['# 3.1 matches']) else 0])
    cmp_rows = {q.FEATURE: [st_raw.index(q['Status vs 3.0']), gidx[q['Signal group']],
                            name30.index(q['Closest 3.0 feature']) if isinstance(q['Closest 3.0 feature'], str) else -1]
                for _, q in f31.iterrows()}
    cap = f30['Signal in 3.1?'].value_counts()
    st = f31['Status vs 3.0'].value_counts()
    print(f"NBA 3.0 vs 3.1: {len(f30)} NBA 3.0 features (captured {cap.get('Y', 0)}, partly {cap.get('Partial', 0)}, not {cap.get('N', 0)}); "
          f"{len(groups)} signal groups; NBA 3.1 carried over {st.get(st_raw[0], 0) + st.get(st_raw[1], 0)}, incremental {st.get(st_raw[2], 0) + st.get(st_raw[3], 0)}")
    cmp = {'match': [MATCH_TYPES[m] for m in match_raw], 'roll': [CAPTURE[c] for c in cap_raw],
           'st31': [STATUS_31[s] for s in st_raw], 'gstat': [GROUP_STATUS[g] for g in gst_raw], 'scats': scats,
           'cats30': cats30, 'subs30': subs30, 'groups': groups, 'f30': rows30}
    return cmp, cmp_rows


def not_in_31(groups, f30, pool_names):
    """Signal groups only in NBA 3.0 and not in NBA 3.1: all are race / ethnicity SDoH variables excluded for compliance."""
    st = list(GROUP_STATUS).index('3.0 only - not in 3.1')
    only30 = [i for i, g in enumerate(groups) if g[2] == st]
    for i in only30:
        assert re.search(COMPLIANCE_GROUP_RULE, groups[i][1]), f'unexpected group only in NBA 3.0: {groups[i][1]}'
    names = set(groups[i][1] for i in only30)
    assert not f30.loc[f30['Signal group'].isin(names), 'Feature'].isin(pool_names).any(), 'excluded variables must not be in the pool'
    print(f'Signal groups only in NBA 3.0 and not in NBA 3.1: {len(only30)} (race / ethnicity SDoH, excluded for compliance)')
    lede = (f'The {len(only30)} groups only in NBA 3.0 and not in NBA 3.1 are race / ethnicity SDoH variables, '
            f'which were excluded from NBA 3.1 for compliance reasons.') if only30 else ''
    return {'size': 0, 'cands': [], 'top': [], 'note': [], 'label': [], 'related': [],
            'none': [[i, COMPLIANCE_TEXT] for i in only30], 'lede': lede}


def md_tables(path):
    """Every markdown table in a document, with the headings and bold label line above it."""
    out, h2, h3, label, lines = [], '', '', '', path.read_text(encoding='utf-8').splitlines()
    i = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith('## '):
            h2, h3, label = ln[3:].strip(), '', ''
        elif ln.startswith('### '):
            h3, label = ln[4:].strip(), ''
        elif ln.startswith('**') and not ln.startswith('|'):
            label = ln
        elif ln.startswith('|'):
            block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                block.append([c.strip() for c in lines[i].strip().strip('|').split('|')]); i += 1
            out.append({'h2': h2, 'h3': h3, 'label': label, 'header': block[0], 'rows': [b for b in block[2:]]})
            continue
        i += 1
    return out


def num(s):
    return float(re.sub(r'[^0-9.\-]', '', s.replace('**', '')))


def val_pct(s):
    m = re.match(r'([\d,]+)\s*\(([\d.]+)%\)', s)
    assert m, s
    return int(m.group(1).replace(',', '')), float(m.group(2))


def ablation_data():
    t = md_tables(DOC_ABLATION)
    find = lambda first: next(x for x in t if x['header'][0] == first)
    setup = [[a, b] for a, b in find('Item')['rows']]
    cand = next(b for a, b in setup if a == 'Candidate features')
    m = re.match(r'([\d,]+), from a unified physician feature view of ([\d,]+) features', cand)
    assert m, cand
    runs = [{'n': int(r[0]), 'name': r[1], 'features': int(num(r[2])), 'question': r[3], 'above': int(num(r[4]))} for r in find('#')['rows']]
    ex = [{'hcp': r[0], 'profile': r[1], 'base': num(r[2]), 'mult': num(r[3]), 'final': num(r[4]), 'actual': int(num(r[5]))} for r in find('HCP')['rows']]
    for e in ex:
        assert abs(e['base'] * e['mult'] - e['final']) <= 0.002, e
    surv = [{'feature': r[0], 'without': num(r[1]), 'ontop': num(r[2]), 'ratio': num(r[3]), 'reading': r[4]} for r in find('Feature')['rows']]
    lift = [{'top': re.sub(r'\D', '', r[0]) + '%', 'claims': num(r[1]), 'both': num(r[2])} for r in find('Share of new prescribers found in the top ... of non-writers')['rows']]
    lists = [{'name': r[0], 'claims': int(num(r[1])), 'non': int(num(r[2])), 'total': int(num(r[3])), 'below5': int(num(r[4]))} for r in find('List')['rows']]
    for l in lists:
        assert l['claims'] + l['non'] == l['total'], l
    print(f"Ablation method: {len(setup)} set-up items, {len(runs)} runs, {len(ex)} example HCPs, {len(surv)} survival rows, "
          f"{len(lift)} lift rows, lists {[l['total'] for l in lists]}")
    return {'setup': setup, 'candidates': int(m.group(1).replace(',', '')), 'view': int(m.group(2).replace(',', '')),
            'runs': runs, 'example': ex, 'survive': surv, 'lift': lift, 'lists': lists}


def backtest_data():
    t = md_tables(DOC_BACKTEST)
    cells = []
    for x in t:
        mm = re.match(r'Backtest month (c\d+)', x['h2'])
        if not mm:
            continue
        g = re.match(r'\*\*(.+?)\*\*\s*\(([\d,]+) HCPs; ([\d,]+) NBRx; ([\d,]+) (HCPs with NBRx|new writers)\)', x['label'])
        assert g, x['label']
        tot = {'hcps': int(g.group(2).replace(',', '')), 'nbrx': int(g.group(3).replace(',', '')), 'with': int(g.group(4).replace(',', ''))}
        assert len(x['header']) == 7 and x['header'][0] == 'Top K'
        rows = []
        for r in x['rows']:
            k = int(num(r[0]))
            nb = [val_pct(c) for c in r[1:4]]
            hc = [val_pct(c) for c in r[4:7]]
            for v, pc in nb:
                assert abs(v / tot['nbrx'] * 100 - pc) <= 0.06, (x['label'], k, v, pc)
            for v, pc in hc:
                assert abs(v / tot['with'] * 100 - pc) <= 0.06, (x['label'], k, v, pc)
            rows.append({'k': k, 'nbrx': [v for v, _ in nb], 'with': [v for v, _ in hc]})
        cells.append({'month': mm.group(1), 'group': g.group(1), 'withLabel': x['header'][4].split(':')[0], **tot, 'rows': rows})
    gaps_t = next(x for x in t if x['header'][0] == 'Group')
    gaps = []
    for r in gaps_t['rows']:
        grp = r[0]
        gm = re.match(r'([\d,]+) NBRx \((c\d+), top ([\d,]+)\)', r[1])
        bm = re.match(r'([\d,]+) to ([\d,]+) NBRx', r[2])
        assert gm and bm, r
        mine = [(max(row['nbrx']) - min(row['nbrx']), c['month'], row['k']) for c in cells if c['group'] == grp for row in c['rows']]
        best = max(mine)
        assert best[0] == int(gm.group(1).replace(',', '')) and best[1] == gm.group(2) and best[2] == int(gm.group(3).replace(',', '')), (grp, best, r[1])
        bands = [2 * v ** 0.5 for c in cells if c['group'] == grp for row in c['rows'] for v in row['nbrx']]
        assert abs(min(bands) - num(bm.group(1))) < 1 and abs(max(bands) - num(bm.group(2))) < 1, (grp, min(bands), max(bands))
        gaps.append({'group': grp, 'gap': best[0], 'month': best[1], 'k': best[2], 'lo': int(num(bm.group(1))), 'hi': int(num(bm.group(2)))})
    fit_t = next(x for x in t if x['header'][0] == 'Month')
    fit = [{'month': r[0], 'group': r[1], 'dev': [num(c) for c in r[2:5]], 'cal': [num(c) for c in r[5:8]]} for r in fit_t['rows']]
    hdr = next(x for x in t if x['h2'].startswith('Backtest month'))['header']
    lists = [h.split(':', 1)[1].strip() for h in hdr[1:4]]
    print(f'Backtesting: {len(cells)} month-group tables, {sum(len(c["rows"]) for c in cells)} K rows, gaps and noise bands reproduced, {len(fit)} fit rows; lists {lists}')
    return {'lists': lists, 'cells': cells, 'gaps': gaps, 'fit': fit}


def prepare():
    # --- Combo 2,200: SHAP importance (C25 and C26 together) + writer / non-writer statistics ---
    shap = pd.read_excel(F_SHAP, sheet_name=SHAP_SHEET)
    stats = pd.read_csv(F_STATS)
    assert shap.FEATURE.is_unique and len(shap) == len(stats) and set(shap.FEATURE) == set(stats.FEATURE)
    df = shap.merge(stats.drop(columns=['RANK']), on='FEATURE', how='left', validate='1:1')
    assert (stats.set_index('FEATURE').RANK.reindex(df.FEATURE).values == df.RANK.values).all(), 'ranks differ between files'
    assert df.C25_WRITERS_MEAN.notna().all()

    # Tiers and candidate-pool rank from the candidate-pool model
    pool = pd.read_excel(F_CMP, sheet_name=POOL_SHEET)
    real = pool[~pool.IS_SHADOW.astype(bool)].copy()
    assert real.RANK.is_unique and df.FEATURE.isin(real.FEATURE).all()
    pidx = real.set_index('FEATURE')
    df['TIER'] = df.FEATURE.map(pidx.TIER).replace(TIER_RENAME)
    df['POOL_RANK'] = df.FEATURE.map(pidx.RANK).astype(int)
    assert set(df.TIER) == set(TIERS)

    raw_cat = df[['FEATURE', 'CATEGORY', 'SUB_CATEGORY']].copy()
    mv = to_market_access(df)
    df.loc[mv, 'CATEGORY'] = 'Market access'
    df = rename_categories(df)
    claims = df.CATEGORY.isin(CLAIMS_CATEGORIES)
    print(f'Combo: {len(df)} features ({int(claims.sum())} claims, {int((~claims).sum())} non-claims), '
          f'{int(mv.sum())} moved to Market access; SHAP shares add up to {df.PCT_IMPORTANCE.sum():.2f}%')

    universe = {'c25w': int(stats.C25_WRITERS_N_VALID.max()), 'c25n': int(stats.C25_NON_WRITERS_N_VALID.max()),
                'c26w': int(stats.C26_WRITERS_N_VALID.max()), 'c26n': int(stats.C26_NON_WRITERS_N_VALID.max())}
    valid = stats.C25_WRITERS_N_VALID + stats.C25_NON_WRITERS_N_VALID + stats.C26_WRITERS_N_VALID + stats.C26_NON_WRITERS_N_VALID
    assert ((valid + stats.SENTINEL_ROWS_EXCLUDED) == sum(universe.values())).all(), 'valid rows + sentinels must equal the universe'

    # --- Feature inventory (before selection) + NBA 3.1 step-2 features built after the inventory snapshot ---
    inv = pd.read_excel(F_INV, sheet_name='Feature list')
    inv = inv[inv.CATEGORY != INVENTORY_EXCLUDE_CATEGORY].copy()
    add = real.loc[~real.FEATURE.isin(inv.FEATURE), ['FEATURE', 'CATEGORY', 'SUB_CATEGORY']].copy()
    sraw = raw_cat.set_index('FEATURE')
    both = add[add.FEATURE.isin(sraw.index)]
    assert (both.CATEGORY.values == sraw.loc[both.FEATURE, 'CATEGORY'].values).all() and \
           (both.SUB_CATEGORY.values == sraw.loc[both.FEATURE, 'SUB_CATEGORY'].values).all(), 'pool and combo categories differ'
    add['SOURCE_VIEW'] = add.FEATURE.map(shap.set_index('FEATURE').SOURCE_VIEW)
    add['DESCRIPTION'] = add.FEATURE.map(shap.set_index('FEATURE').BUSINESS_DEFINITION)
    inv = pd.concat([inv, add], ignore_index=True)
    imv = to_market_access(inv)
    inv.loc[imv, 'CATEGORY'] = 'Market access'
    inv = rename_categories(inv)
    chk = df[['FEATURE', 'CATEGORY', 'SUB_CATEGORY']].merge(
        inv[['FEATURE', 'CATEGORY', 'SUB_CATEGORY']], on='FEATURE', how='left', suffixes=('', '_I'))
    assert chk.CATEGORY_I.notna().all() and (chk.CATEGORY == chk.CATEGORY_I).all() and (chk.SUB_CATEGORY == chk.SUB_CATEGORY_I).all(), \
        'every selected feature must be in the inventory with the same category and sub-category'
    print(f'Inventory: {len(inv)} features ({len(add)} step-2 features added, {int(len(both))} of them selected), '
          f'{int(imv.sum())} moved to Market access')

    # --- Sub-categories: source views (one or more), source tables, inventory counts ---
    views = sorted(set(df.SOURCE_VIEW.dropna()) | set(inv.SOURCE_VIEW.dropna()))
    vidx = {v: i for i, v in enumerate(views)}
    tabs = sorted(set(df.SOURCE_TABLES_AND_FILES.fillna('')))
    tidx = {t: i for i, t in enumerate(tabs)}
    sel = {}
    for key, g in df.groupby(['CATEGORY', 'SUB_CATEGORY']):
        vc = g.SOURCE_VIEW.value_counts()
        seen = []
        for t in g.SOURCE_TABLES_AND_FILES.fillna('').tolist():
            for part in [x for x in re.split(r';\s*', t) if x]:
                if part not in seen:
                    seen.append(part)
        sel[key] = {'views': [[vidx[v], int(n)] for v, n in vc.items()], 'view': vc.index[0], 'tables': '; '.join(seen)}
    ic = inv.groupby(['CATEGORY', 'SUB_CATEGORY']).agg(
        inv=('FEATURE', 'size'),
        iview=('SOURCE_VIEW', lambda s: s.dropna().mode().iat[0] if s.notna().any() else '')).reset_index()
    assert set(sel) <= set(zip(ic.CATEGORY, ic.SUB_CATEGORY))
    multi = {k: v for k, v in sel.items() if len(v['views']) > 1}
    print(f'Sub-categories: {len(ic)} ({len(sel)} with selected features, {len(multi)} with more than one source view)')

    cats = list(df.groupby('CATEGORY').PCT_IMPORTANCE.sum().sort_values(ascending=False).index)
    extra = inv[~inv.CATEGORY.isin(cats)].CATEGORY.value_counts()
    cats += sorted(extra.index, key=lambda c: (-int(extra[c]), c))
    ic['ci'] = ic['CATEGORY'].map({k: i for i, k in enumerate(cats)})
    ic = ic.sort_values(['ci', 'SUB_CATEGORY']).reset_index(drop=True)
    subs, subidx = [], {}
    for i, s in ic.iterrows():
        key = (s['CATEGORY'], s['SUB_CATEGORY'])
        subidx[key] = i
        info = sel.get(key)
        view = info['view'] if info else (s['iview'] or '')
        if view and view not in vidx:
            vidx[view] = len(views); views.append(view)
        subs.append({'cat': int(s['ci']), 'name': s['SUB_CATEGORY'], 'view': view,
                     'views': info['views'] if info else ([[vidx[view], 0]] if view else []),
                     'tables': info['tables'] if info else '', 'inv': int(s['inv'])})

    def lookup(col):   # most frequent first; ties by name, so every pandas version gives the same order
        counts = df[col].value_counts()
        vals = sorted(counts.index, key=lambda v: (-int(counts[v]), v))
        return vals, {v: i for i, v in enumerate(vals)}
    prod, pi = lookup('PRODUCT_MARKET')
    ind, ii = lookup('TARGET_INDICATION')
    tac, ti = lookup('ATTRIBUTED_CHANNEL_TACTIC')

    cmp, cmp_rows = compare(df)

    rows = []
    for _, q in df.sort_values('RANK').iterrows():
        row = [int(q.RANK), int(q.POOL_RANK), q.FEATURE, subidx[(q.CATEGORY, q.SUB_CATEGORY)], TIERS.index(q.TIER),
               pi[q.PRODUCT_MARKET], ii[q.TARGET_INDICATION], ti[q.ATTRIBUTED_CHANNEL_TACTIC],
               r(q.MEAN_ABS_SHAP), r(q.PCT_IMPORTANCE), q.BUSINESS_DEFINITION, q.BUSINESS_LOGIC,
               r(q.C25_WRITERS_MEAN), r(q.C25_WRITERS_MEDIAN), int(q.C25_WRITERS_N_VALID),
               r(q.C25_NON_WRITERS_MEAN), r(q.C25_NON_WRITERS_MEDIAN), int(q.C25_NON_WRITERS_N_VALID),
               r(q.C26_WRITERS_MEAN), r(q.C26_WRITERS_MEDIAN), int(q.C26_WRITERS_N_VALID),
               r(q.C26_NON_WRITERS_MEAN), r(q.C26_NON_WRITERS_MEDIAN), int(q.C26_NON_WRITERS_N_VALID),
               r(q.WRITERS_FILL_SHARE, 5), r(q.WRITERS_TOP_VALUE_SHARE, 5),
               r(q.NON_WRITERS_FILL_SHARE, 5), r(q.NON_WRITERS_TOP_VALUE_SHARE, 5)]
        rows.append(row + cmp_rows[q.FEATURE] + [vidx[q.SOURCE_VIEW], tidx[q.SOURCE_TABLES_AND_FILES if isinstance(q.SOURCE_TABLES_AND_FILES, str) else '']])

    f30 = pd.read_excel(F_CMP, sheet_name='3.0 features')
    cmp['pool'] = not_in_31(cmp['groups'], f30, set(real.FEATURE))
    cmp['pool']['size'] = int(len(real))
    data = {'universe': universe, 'cats': cats, 'tiers': TIERS, 'subs': subs, 'views': views, 'tabs': tabs,
            'invTotal': int(len(inv)), 'prod': prod, 'ind': ind, 'tac': tac, 'rows': rows,
            'claimsCats': CLAIMS_CATEGORIES, 'poolSize': int(len(real)), 'cmp': cmp,
            'abl': ablation_data(), 'bt': backtest_data()}
    return data


def render(data):
    tpl = (SRC / 'template.html').read_text(encoding='utf-8')
    app = (SRC / 'app.js').read_text(encoding='utf-8')
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return tpl.replace('/*__DATA__*/null', payload, 1).replace('/*__APP__*/', app, 1)


def main():
    data = prepare()
    OUT.mkdir(exist_ok=True)
    html = render(data)
    (OUT / OUT_NAME).write_text(html, encoding='utf-8')
    print(f'Wrote output/{OUT_NAME} ({len(html.encode("utf-8")) / 1e6:.2f} MB)')


if __name__ == '__main__':
    main()
