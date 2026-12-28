(function(){
'use strict';
const U = D.universe, CATS = D.cats, SUBS = D.subs, TIERS = D.tiers;

/* ---------- Definitions (single source for tooltips and footer) ---------- */
const DEF = {
  shap: 'Each feature’s mean absolute SHAP value as a share of the combo model’s total, measured on test cohorts C25 and C26 together.',
  tier: 'Strong: clearly above the best noise feature in both c25 and c26. Moderate: reliably above almost all noise. Weak: important for a very small population of HCPs. Tiers come from the candidate-pool model trained on all candidates; see the Methodology tab for the rules.',
  valid: 'HCPs whose value is neither null nor a sentinel code (such as 99 or 999). Mean and median are computed on these rows.',
  cov: 'Valid rows as a share of all writers or non-writers in the cohort.',
  fill: 'Share of HCPs with a value other than the default or fill value. Computed on training cohorts C1–C24.',
  top: 'Share of HCPs at the single most common value. Computed on training cohorts C1–C24.',
  rank: 'Rank in the combo model by mean absolute SHAP value, measured on C25 and C26 together.',
  conv: 'Selected features ÷ total features in the 17k inventory, for this category or sub-category.',
  inv: 'Features in the full feature inventory before selection, counted by the same categories and sub-categories as the selected features.',
  full: 'Features with no sentinel exclusions: every writer and non-writer in C25 and C26 has a valid value.',
  same: 'The same definition: exact name, a different time window, or renamed / rebuilt on a new source.',
  sig: 'The same entity and segment measured differently, such as count vs share, TRx vs NRx vs NBRx, frequency vs change vs number of patients, or DRG plans vs MMIT patients.',
  rel: 'The same signal family but a different slice, such as another age band, CKD stage or days-supply bucket, a molecule rolled into its class, or another channel.',
  m0: 'Same feature: the exact same name in NBA 3.1.', m1: 'Same feature: the same definition over a different time window.', m2: 'Same feature: renamed or rebuilt on a new source.',
  m3: 'Same signal: the same entity and segment, measured differently.', m4: 'Related cut: the same signal family, but a different slice.',
  m5: 'In the NBA 3.1 candidate pool, but not among the selected features.', m6: 'No counterpart in the NBA 3.1 candidate pool.',
  s0: 'The same feature as in NBA 3.0: exact name, another time window, or renamed / rebuilt.', s1: 'The same signal as an NBA 3.0 feature, measured differently.',
  s2: 'A deeper cut of a signal NBA 3.0 had, such as another segment, stage or channel.', s3: 'A signal NBA 3.0 did not have.',
  status30: 'How this feature relates to the NBA 3.0 model, classified feature by feature.',
  sgroup: 'Features that carry the same signal. Each group is classified as a whole: in both versions, only in NBA 3.0, or only in NBA 3.1.',
  lvl: 'The NBA 3.0 vs 3.1 tab classifies each feature on its own. The Signal groups tab classifies whole groups, so a few features count differently: related-cut matches reviewed as captured, and deeper cuts that sit in net-new groups.',
  share30: 'Share of the NBA 3.0 model’s SHAP importance; its 752 features add up to 100%. Not directly comparable with NBA 3.1 shares, which come from a different model.',
  
};

/* ---------- Rows ---------- */
const ROWS = D.rows.map(a => {
  const s = SUBS[a[3]];
  const o = {rank:a[0], rankAll:a[1], feature:a[2], sub:a[3], cat:s.cat, tier:a[4], prod:a[5], ind:a[6], tac:a[7],
    shap:a[8], pct:a[9], def:a[10], logic:a[11],
    w25:{mean:a[12], med:a[13], n:a[14]}, n25:{mean:a[15], med:a[16], n:a[17]},
    w26:{mean:a[18], med:a[19], n:a[20]}, n26:{mean:a[21], med:a[22], n:a[23]},
    wFill:a[24], wTop:a[25], nFill:a[26], nTop:a[27], s30:a[28], grp:a[29], c30:a[30], view:a[31], tab:a[32]};
  o.cov = {w25:o.w25.n/U.c25w, n25:o.n25.n/U.c25n, w26:o.w26.n/U.c26w, n26:o.n26.n/U.c26n};
  o.minCov = Math.min(o.cov.w25, o.cov.n25, o.cov.w26, o.cov.n26);
  o.full = o.w25.n === U.c25w && o.n25.n === U.c25n && o.w26.n === U.c26w && o.n26.n === U.c26n;
  o.hay = (o.feature + ' ' + o.feature.replace(/_/g, ' ') + ' ' + o.def).toLowerCase();
  return o;
}).sort((a,b) => a.rank - b.rank);
const BYRANK = new Map(ROWS.map(r => [r.rank, r]));
const VIEWS_L = D.views, TABS_L = D.tabs;
const CLAIMS_CATS = new Set(D.claimsCats.map(c => CATS.indexOf(c)));
const NA_TAC = D.tac.findIndex(t => /^N\/A/.test(t));

/* ---------- NBA 3.0 vs 3.1 comparison data ---------- */
const CM = D.cmp;
const MATCH = CM.match, ROLL = CM.roll, ST31 = CM.st31, GSTAT = CM.gstat, SCATS = CM.scats, CATS30 = CM.cats30, SUBS30 = CM.subs30;
const SGROUPS = CM.groups.map((a, i) => ({i, cat: a[0], name: a[1], st: a[2], f30: [], f31: []}));
const F30 = CM.f30.map((a, i) => ({i, name: a[0], share: a[1], cat: a[2], sub: a[3], match: a[4], cap: a[5], grp: a[6], cr: a[7], tier: a[8], nm: a[9]}));
F30.forEach(f => SGROUPS[f.grp].f30.push(f));
ROWS.forEach(r => SGROUPS[r.grp].f31.push(r));
SGROUPS.forEach(g => {
  g.f30.sort((a, b) => b.share - a.share || a.i - b.i); g.f31.sort((a, b) => a.rank - b.rank);
  g.n30 = g.f30.length; g.n31 = g.f31.length;
  g.s30 = g.f30.reduce((t, f) => t + f.share, 0); g.s31 = g.f31.reduce((t, r) => t + r.pct, 0);
  g.hay = [g.name, SCATS[g.cat], ...g.f30.map(f => f.name), ...g.f31.map(r => r.feature)].join(' ').toLowerCase().replace(/_/g, ' ');
  g.cand = []; g.invOnly = []; g.top = [];
});
const POOL = CM.pool, POOL_N = POOL.size;
POOL.cands.forEach(a => { const c = {g: a[0], name: a[1], rank: a[2], share: a[3], tier: a[4], sub: a[5], desc: a[6]}; (c.rank ? SGROUPS[c.g].cand : SGROUPS[c.g].invOnly).push(c); });
POOL.top.forEach(([g, ranks]) => { SGROUPS[g].top = ranks.map(r => BYRANK.get(r)); });
POOL.note.forEach(([g, t]) => { SGROUPS[g].note = t; });
POOL.label.forEach(([g, t]) => { SGROUPS[g].topLabel = t; });
POOL.related.forEach(([g, rg]) => { SGROUPS[g].rel = rg; });
POOL.none.forEach(([g, t]) => { SGROUPS[g].noneText = t; });
SGROUPS.forEach(g => {
  g.cand.sort((a, b) => a.rank - b.rank);
  const ranks = [...g.top.map(r => r.rank), ...g.cand.map(c => c.rank)];
  g.best = ranks.length ? Math.min(...ranks) : null;
  g.nListed = g.n30 + g.n31 + g.top.length + g.cand.length + g.invOnly.length;
  if (g.cand.length || g.invOnly.length) g.hay += ' ' + [...g.cand, ...g.invOnly].map(c => c.name).join(' ').toLowerCase().replace(/_/g, ' ');
});

/* ---------- Formatting ---------- */
const nf0 = new Intl.NumberFormat('en-US', {maximumFractionDigits:0});
const nf1 = new Intl.NumberFormat('en-US', {maximumFractionDigits:1});
const nf2 = new Intl.NumberFormat('en-US', {minimumFractionDigits:2, maximumFractionDigits:2});
const nf1f = new Intl.NumberFormat('en-US', {minimumFractionDigits:1, maximumFractionDigits:1});
const nfs3 = new Intl.NumberFormat('en-US', {maximumSignificantDigits:3});
const nfs4 = new Intl.NumberFormat('en-US', {maximumSignificantDigits:4});
function fmtVal(v){
  if (v == null || isNaN(v)) return '–';
  const a = Math.abs(v);
  if (a >= 1000) return nf0.format(v);
  if (a >= 100) return nf1.format(v);
  return nfs3.format(v);
}
function fmtPct(v){ // v already in percent units
  if (!v) return '0%';
  return (Math.abs(v) >= 0.0995 ? nf2.format(v) : nfs3.format(v)) + '%';
}
function fmtPct1(v){ return nf1f.format(v) + '%'; }
function fmtShare(f){ // fraction 0..1
  const p = f * 100;
  if (p === 0) return '0%';
  if (p >= 100) return '100%';
  if (p >= 99.95) return '>99.9%';
  if (p < 0.05) return '<0.1%';
  if (p < 0.5 || p > 99.5) return nf1f.format(p) + '%';
  return nf0.format(p) + '%';
}
const fmtInt = v => nf0.format(v);
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const rich = s => esc(s).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
const fname = s => esc(s).replace(/_/g, '_<wbr>');
const tables = s => s.split(/;\s*/).filter(Boolean);
const terms = q => q.trim().toLowerCase().replace(/_/g, ' ').split(/\s+/).filter(Boolean);
const matches = (r, ts) => ts.every(t => r.hay.includes(t));
const sum = (arr, f) => arr.reduce((t, r) => t + f(r), 0);
const $ = id => document.getElementById(id);
const tipAttr = k => ` data-tip="${esc(DEF[k])}" tabindex="0"`;

/* ---------- Tooltip ---------- */
const tip = $('tip');
function showTip(el){
  tip.textContent = el.getAttribute('data-tip');
  tip.classList.add('on');
  const r = el.getBoundingClientRect(), tw = tip.offsetWidth, th = tip.offsetHeight;
  let x = Math.min(Math.max(8, r.left), window.innerWidth - tw - 8);
  let y = r.top - th - 8; if (y < 8) y = r.bottom + 8;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}
function hideTip(){ tip.classList.remove('on'); }
document.addEventListener('mouseover', e => { const el = e.target.closest('[data-tip]'); if (el) showTip(el); });
document.addEventListener('mouseout', e => { if (e.target.closest('[data-tip]')) hideTip(); });
document.addEventListener('focusin', e => { const el = e.target.closest('[data-tip]'); if (el) showTip(el); });
document.addEventListener('focusout', hideTip);
window.addEventListener('scroll', hideTip, {passive:true});

/* ---------- Router ---------- */
const VIEWS = ['method','ablation','backtest','overview','pivot','explorer','cmp','groups','table'];
let current = null;
function show(v, opts){
  if (!VIEWS.includes(v)) v = 'method';
  current = v;
  document.querySelectorAll('.tab').forEach(t => t.setAttribute('aria-selected', String(t.dataset.view === v)));
  VIEWS.forEach(n => { $('view-' + n).hidden = n !== v; });
  try { if (location.hash.slice(1) !== v) history.replaceState(null, '', '#' + v); } catch (e) {}
  if (v === 'overview') drawCurve();
  if (v === 'explorer') renderExplorer();
  if (v === 'table') renderTable();
  if (v === 'groups') renderGroups();
  if (v === 'backtest') renderBacktest();
  
  if (!(opts && opts.keepScroll)) window.scrollTo(0, 0);
}
document.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => show(t.dataset.view)));
window.addEventListener('hashchange', () => { const v = location.hash.slice(1); if (v !== current) show(v); });

/* ---------- Overview ---------- */
const tot = {all: sum(ROWS, r => r.pct)};
const REST = 100 - tot.all > 0.05;   // the 2,200 carry all of the combo model's SHAP, so no remainder
const cum = []; { let c = 0; ROWS.forEach(r => { c += r.pct; cum.push(c); }); }
const cumAt = n => cum[Math.min(n, cum.length) - 1];
const INV_TOTAL = D.invTotal;
const invCat = i => sum(SUBS.filter(s => s.cat === i), s => s.inv);
function fmtConv(n, inv){ if (!inv) return '–'; const p = n / inv * 100; if (!p) return '0%'; return (p < 1 ? nf2.format(p) : nf1f.format(p)) + '%'; }
const SEL_CATS = CATS.map((_, i) => i).filter(i => ROWS.some(r => r.cat === i));
const SEL_SUBS = new Set(ROWS.map(r => r.sub));
const catAgg = CATS.map((name, i) => {
  const rs = ROWS.filter(r => r.cat === i);
  return {i, name, n: rs.length, all: sum(rs, r => r.pct), subs: SUBS.filter(s => s.cat === i).length};
});
const tierAgg = TIERS.map((name, i) => { const rs = ROWS.filter(r => r.tier === i); return {i, name, n: rs.length, pct: sum(rs, r => r.pct)}; });

function renderOverviewStatic(){
  const strong = tierAgg[0];
  const selSubs = SUBS.filter((s, i) => SEL_SUBS.has(i));
  const views = new Set(ROWS.map(r => r.view)).size;
  const subNames = new Set(selSubs.map(s => s.name)).size;
  const cl = ROWS.filter(r => CLAIMS_CATS.has(r.cat));
  $('ov-lede').innerHTML =
    `The combo model uses <strong>${fmtInt(ROWS.length)}</strong> features: ${fmtInt(cl.length)} claims features (Claims, Rx market and Patient events) and ${fmtInt(ROWS.length - cl.length)} non-claims features, selected from an inventory of ${fmtInt(INV_TOTAL)}, a conversion rate of <strong>${fmtConv(ROWS.length, INV_TOTAL)}</strong>. ` +
    `The model uses only these features, so they carry all of its SHAP importance, measured on test cohorts C25 and C26 together. Claims features carry <strong>${fmtPct1(sum(cl, r => r.pct))}</strong>. ` +
    `Importance is concentrated: the top 100 features carry <strong>${fmtPct1(cumAt(100))}</strong>, and the ${fmtInt(strong.n)} Strong-tier features carry ${fmtPct1(strong.pct)}. ` +
    `They come from ${SEL_CATS.length} categories, ${subNames} sub-categories and ${views} feature views.`;
  $('ov-curve-note').textContent = `Rank on a log scale. SHAP measured on test cohorts C25 and C26 together.`;

  renderOvCats();

  // tiers
  const nTot = ROWS.length;
  const seg = (w, cls, label) => `<i class="${cls}" style="width:${w.toFixed(3)}%" title="${esc(label)}">${w >= 9 ? esc(label.split(': ')[1]) : ''}</i>`;
  let th = `<div class="tierbars"><span class="k">Features</span><div class="stack">` +
    tierAgg.map(t => seg(t.n / nTot * 100, 's' + t.i, `${t.name}: ${fmtPct1(t.n / nTot * 100)}`)).join('') +
    `</div><span class="k">SHAP share</span><div class="stack">` +
    tierAgg.map(t => seg(t.pct, 's' + t.i, `${t.name}: ${fmtPct1(t.pct)}`)).join('') +
    (REST ? `<i style="flex:1" title="Outside the selected features: ${fmtPct1(100 - tot.all)}"></i>` : '') + `</div></div>`;
  th += `<table class="mini"><thead><tr><th>Tier</th><th>Features</th><th>Share of features</th><th${tipAttr('shap')}>SHAP share</th></tr></thead><tbody>` +
    tierAgg.map(t => `<tr><td><span class="sw" style="background:var(--t${t.i})"></span>${esc(t.name)}</td><td>${fmtInt(t.n)}</td><td>${fmtPct1(t.n / nTot * 100)}</td><td>${fmtPct(t.pct)}</td></tr>`).join('') +
    (REST ? `<tr><td><span class="sw" style="background:var(--rest); border:1px solid var(--line)"></span>Outside the selected features</td><td>–</td><td>–</td><td>${fmtPct(100 - tot.all)}</td></tr>` : '') +
    `</tbody></table>`;
  $('ov-tiers').innerHTML = th;

  // top 20
  const top = ROWS.slice(0, 20), maxTop = top[0].pct;
  $('ov-top').innerHTML = top.map(r => `<li data-rank="${r.rank}" role="button" tabindex="0" aria-label="Show ${esc(r.feature)} in the feature explorer">
     <span class="rk">${r.rank}</span>
     <span class="fn" title="${esc(r.feature)}"><i class="dot" style="--dc:var(--c${r.cat})"></i>${esc(r.feature)}</span>
     <span class="hbar" style="--dc:var(--c${r.cat})"><i style="width:${(r.pct/maxTop*100).toFixed(2)}%"></i></span>
     <span class="v">${fmtPct(r.pct)}</span></li>`).join('');
  $('ov-top').querySelectorAll('li').forEach(el => {
    const go = () => { const r = BYRANK.get(+el.dataset.rank); openExplorer({cat: r.cat, sub: r.sub, focus: r.rank}); };
    el.addEventListener('click', go);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
}

const TOPNS = [10, 50, 100, 500, 1000, 1500, 2000, ROWS.length].filter((n, i, arr) => n <= ROWS.length && arr.indexOf(n) === i);
const ov = {n: ROWS.length, within: false};
function renderOvControls(){
  const s = $('ov-topn');
  s.innerHTML = TOPNS.map(n => `<option value="${n}">${n >= ROWS.length ? 'All ' + fmtInt(n) : 'Top ' + fmtInt(n)}</option>`).join('');
  s.value = ov.n;
  const lab = ov.n >= ROWS.length ? `all ${fmtInt(ROWS.length)}` : `top ${fmtInt(ov.n)}`;
  $('ov-measure').innerHTML = `<button class="chip" data-w="0" aria-pressed="${!ov.within}">Share of total SHAP</button><button class="chip" data-w="1" aria-pressed="${ov.within}">Share within ${lab}</button>`;
  $('ov-measure').querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => { ov.within = b.dataset.w === '1'; renderOvControls(); renderOvCats(); }));
}
$('ov-topn').addEventListener('change', e => { ov.n = +e.target.value; renderOvControls(); renderOvCats(); });
function renderOvCats(){
  const N = ov.n, all = N >= ROWS.length, sel = ROWS.filter(r => r.rank <= N);
  const T = {n: sel.length, all: sum(sel, r => r.pct)};
  const rows = CATS.map((name, i) => { const rs = sel.filter(r => r.cat === i); return {i, name, n: rs.length, all: sum(rs, r => r.pct)}; });
  rows.sort((x, y) => (y.n > 0) - (x.n > 0) || y.all - x.all || x.i - y.i);
  const val = (c, k) => ov.within ? (T[k] ? c[k] / T[k] * 100 : 0) : c[k];
  const maxAll = Math.max(1e-9, ...rows.map(c => c.all));
  const nLab = all ? `all ${fmtInt(N)}` : `top ${fmtInt(N)}`;
  $('ov-cats-note').textContent = (ov.within
      ? `Shares are of the SHAP carried by the ${nLab} features, so each column adds up to 100%. `
      : (all && !REST ? `The combo model uses only these ${fmtInt(N)} features, so together they carry all of its SHAP. ` : `${all ? 'All' : 'The top'} ${fmtInt(N)} features together carry ${fmtPct1(T.all)} of total SHAP. `)) +
    `Select a category to open ${all ? 'it' : `its top ${fmtInt(N)} features`} in the feature explorer.`;
  let h = `<div class="hd"><span class="l">Category</span><span class="l bar-col">Share of total SHAP</span><span${tipAttr('shap')}>SHAP share</span><span class="xn">Selected</span><span class="xt"${tipAttr('inv')}>Total features</span><span${tipAttr('conv')}>Conversion rate</span></div>`;
  rows.forEach(c => { c.inv = invCat(c.i); });
  rows.forEach(c => {
    if (!c.n) {
      h += `<div class="ov-row none"><div class="nm"><i class="dot" style="--dc:var(--c${c.i})"></i>${esc(c.name)}</div><div class="bar-col"></div>
        <div class="num">–</div><div class="num xn">0</div><div class="num xt">${fmtInt(c.inv)}</div><div class="num">${fmtConv(0, c.inv)}</div></div>`;
      return;
    }
    h += `<div class="ov-row" data-cat="${c.i}" role="button" tabindex="0" aria-label="Open ${esc(c.name)} in the feature explorer">
      <div class="nm"><i class="dot" style="--dc:var(--c${c.i})"></i>${esc(c.name)}</div>
      <div class="bar-col"><div class="hbar" style="--dc:var(--c${c.i})"><i style="width:${(c.all / maxAll * 100).toFixed(2)}%"></i></div></div>
      <div class="num"><strong>${fmtPct(val(c, 'all'))}</strong></div>
      <div class="num xn">${fmtInt(c.n)}</div><div class="num muted xt">${fmtInt(c.inv)}</div><div class="num"><strong>${fmtConv(c.n, c.inv)}</strong></div></div>`;
  });
  h += `<div class="ov-row total"><div class="nm">${all ? 'All ' + fmtInt(N) : 'Top ' + fmtInt(N)} total</div><div class="bar-col"></div>
    <div class="num">${ov.within ? '100%' : fmtPct(T.all)}</div><div class="num xn">${fmtInt(T.n)}</div><div class="num xt">${fmtInt(INV_TOTAL)}</div><div class="num">${fmtConv(T.n, INV_TOTAL)}</div></div>`;
  $('ov-cats').innerHTML = h;
  $('ov-cats').querySelectorAll('.ov-row[data-cat]').forEach(el => {
    const go = () => openExplorer({cat: +el.dataset.cat, topN: all ? null : N});
    el.addEventListener('click', go);
    el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
}

function drawCurve(){
  const svg = $('ov-curve'); const W = svg.parentNode.clientWidth; if (!W) return;
  const H = W < 600 ? 280 : 350, L = 50, R = 20, T = 46, B = 44, iw = W - L - R, ih = H - T - B;
  const N = ROWS.length, lmax = Math.log10(N);
  const x = r => L + Math.log10(r) / lmax * iw, y = v => T + ih - v / 100 * ih;
  let s = '';
  [0, 25, 50, 75, 100].forEach(v => {
    s += `<line x1="${L}" x2="${L+iw}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line-2)"/>`;
    s += `<text x="${L-8}" y="${y(v)+4}" text-anchor="end" font-size="12" fill="var(--ink-3)" font-family="var(--cond)">${v}%</text>`;
  });
  [1, 10, 100, 1000, N].forEach(r => {
    s += `<line x1="${x(r)}" x2="${x(r)}" y1="${T+ih}" y2="${T+ih+5}" stroke="var(--ink-3)"/>`;
    s += `<text x="${x(r)}" y="${T+ih+19}" text-anchor="middle" font-size="12" fill="var(--ink-3)" font-family="var(--cond)">${fmtInt(r)}</text>`;
  });
  s += `<text x="${L+iw/2}" y="${H-4}" text-anchor="middle" font-size="12.5" fill="var(--ink-2)" font-family="var(--sans)">Feature rank</text>`;
  // total ceiling
  s += `<line x1="${L}" x2="${L+iw}" y1="${y(tot.all)}" y2="${y(tot.all)}" stroke="var(--ink-3)" stroke-dasharray="3 4"/>`;
  let d = '', step = Math.max(1, Math.floor(N / Math.max(400, iw)));
  for (let i = 0; i < N; i++) { if (i < 200 || i % step === 0 || i === N - 1) d += (d ? 'L' : 'M') + x(i+1).toFixed(1) + ',' + y(cum[i]).toFixed(1); }
  s += `<path d="${d}L${x(N).toFixed(1)},${y(0)}L${x(1).toFixed(1)},${y(0)}Z" fill="var(--w-soft)" opacity=".7"/>`;
  s += `<path d="${d}" fill="none" stroke="var(--accent)" stroke-width="2.25" stroke-linejoin="round"/>`;
  [10, 100, 500, N].forEach(r => {
    const cx = x(r), cy = y(cumAt(r)), small = W < 600;
    s += `<circle cx="${cx}" cy="${cy}" r="4.5" fill="var(--surface)" stroke="var(--accent)" stroke-width="2"/>`;
    const lab = r === N ? `All ${fmtInt(N)}` : `Top ${fmtInt(r)}`;
    s += `<text x="${cx-9}" y="${cy-(small?20:24)}" text-anchor="end" font-size="${small?11.5:12.5}" fill="var(--ink-2)" font-family="var(--sans)">${lab}</text>`;
    s += `<text x="${cx-9}" y="${cy-(small?7:9)}" text-anchor="end" font-size="${small?13:15}" font-weight="600" fill="var(--ink)" font-family="var(--sans)">${fmtPct1(cumAt(r))}</text>`;
  });
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`); svg.setAttribute('height', H); svg.innerHTML = s;
}
let rz; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (current === 'overview') drawCurve(); }, 120); });

/* ---------- Pivot ---------- */
const pv = {tiers: new Set(), open: new Set(), sort: {key: 'all', dir: -1}};
function renderPivotTiers(){
  const el = $('pv-tiers');
  el.innerHTML = `<span class="lbl">Tier</span><button class="chip" data-t="-1" aria-pressed="${pv.tiers.size === 0}">All tiers</button>` +
    TIERS.map((t, i) => `<button class="chip" data-t="${i}" aria-pressed="${pv.tiers.has(i)}">${esc(t)} <span>${fmtInt(tierAgg[i].n)}</span></button>`).join('');
  el.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => {
    const t = +b.dataset.t;
    if (t < 0) pv.tiers.clear(); else { pv.tiers.has(t) ? pv.tiers.delete(t) : pv.tiers.add(t); if (pv.tiers.size === TIERS.length) pv.tiers.clear(); }
    renderPivotTiers(); renderPivot();
  }));
}
function renderPivot(){
  const rs = pv.tiers.size ? ROWS.filter(r => pv.tiers.has(r.tier)) : ROWS;
  const subAgg = SUBS.map((s, i) => ({i, cat: s.cat, name: s.name, inv: s.inv, n: 0, all: 0}));
  rs.forEach(r => { const a = subAgg[r.sub]; a.n++; a.all += r.pct; });
  subAgg.forEach(s => { s.conv = s.inv ? s.n / s.inv : 0; });
  const cats = CATS.map((name, i) => {
    const subs = subAgg.filter(s => s.cat === i && s.inv > 0);
    const c = {i, name, subs, n: sum(subs, s => s.n), inv: sum(subs, s => s.inv), all: sum(subs, s => s.all)};
    c.conv = c.inv ? c.n / c.inv : 0; return c;
  }).filter(c => c.inv > 0);
  const {key, dir} = pv.sort;
  const cmp = (a, b) => key === 'name' ? dir * a.name.localeCompare(b.name) : dir * (a[key] - b[key]);
  cats.sort(cmp); cats.forEach(c => c.subs.sort(cmp));
  const maxV = Math.max(0.0001, ...cats.map(c => c.all));
  const sb = (k, label) => `<button class="sortbtn" data-k="${k}" data-dir="${key === k ? dir : 0}">${label}</button>`;
  const caret = `<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;
  let h = `<thead><tr><th class="l"></th><th class="grp" colspan="4">Features</th><th></th><th></th></tr>
    <tr><th class="l">${sb('name', 'Category / sub-category')}</th><th>${sb('n', 'Selected')}</th><th data-tip="${esc(DEF.inv)}" tabindex="0">${sb('inv', 'Total features')}</th><th data-tip="${esc(DEF.conv)}" tabindex="0">${sb('conv', 'Conversion rate')}</th><th>% of ${fmtInt(ROWS.length)}</th>
    <th class="l" data-tip="${esc(DEF.shap)}" tabindex="0">${sb('all', 'Share of total SHAP')}</th><th></th></tr></thead><tbody>`;
  cats.forEach(c => {
    const open = pv.open.has(c.i);
    h += `<tr class="cat${c.n ? '' : ' zero'}" style="--dc:var(--c${c.i})"><td class="l"><div class="cl"><button class="caret" data-c="${c.i}" aria-expanded="${open}" aria-label="${open ? 'Collapse' : 'Expand'} ${esc(c.name)}">${caret}</button><i class="dot"></i>${esc(c.name)}<span class="subcount">${c.subs.length} sub-categor${c.subs.length === 1 ? 'y' : 'ies'}</span></div></td>
      <td>${fmtInt(c.n)}</td><td>${fmtInt(c.inv)}</td><td>${fmtConv(c.n, c.inv)}</td><td>${c.n ? fmtPct1(c.n / ROWS.length * 100) : '–'}</td>
      <td class="l barcell"><div class="bc"><span class="val">${c.n ? fmtPct(c.all) : '–'}</span><span class="trk"><i style="width:${(c.all / maxV * 100).toFixed(2)}%"></i></span></div></td>
      <td>${c.n ? `<button class="linkbtn explore-link" data-cat="${c.i}">Explore</button>` : ''}</td></tr>`;
    if (open) c.subs.forEach(s => {
      h += `<tr class="sub${s.n ? '' : ' zero'}"><td class="l">${esc(s.name)}</td><td>${fmtInt(s.n)}</td><td>${fmtInt(s.inv)}</td><td>${fmtConv(s.n, s.inv)}</td><td>${s.n ? fmtPct1(s.n / ROWS.length * 100) : '–'}</td>
        <td class="l barcell"><div class="bc"><span class="val">${s.n ? fmtPct(s.all) : '–'}</span><span class="trk"><i style="width:${(s.all / maxV * 100).toFixed(2)}%"></i></span></div></td>
        <td>${s.n ? `<button class="linkbtn explore-link" data-cat="${c.i}" data-sub="${s.i}">Explore</button>` : ''}</td></tr>`;
    });
  });
  const T = {n: sum(cats, c => c.n), all: sum(cats, c => c.all)};
  h += `</tbody><tfoot><tr><td class="l">${pv.tiers.size ? 'Total, selected tiers' : 'Total'}</td><td>${fmtInt(T.n)}</td><td>${fmtInt(INV_TOTAL)}</td><td>${fmtConv(T.n, INV_TOTAL)}</td><td>${fmtPct1(T.n / ROWS.length * 100)}</td><td class="l"><div class="bc"><span class="val">${fmtPct(T.all)}</span><span class="trk"></span></div></td><td></td></tr></tfoot>`;
  const tbl = $('pv-table'); tbl.innerHTML = h;
  tbl.querySelectorAll('.caret').forEach(b => b.addEventListener('click', () => { const i = +b.dataset.c; pv.open.has(i) ? pv.open.delete(i) : pv.open.add(i); renderPivot(); }));
  tbl.querySelectorAll('.sortbtn').forEach(b => b.addEventListener('click', () => {
    const k = b.dataset.k; pv.sort = {key: k, dir: pv.sort.key === k ? -pv.sort.dir : (k === 'name' ? 1 : -1)}; renderPivot();
  }));
  tbl.querySelectorAll('.explore-link').forEach(b => b.addEventListener('click', () => openExplorer({cat: +b.dataset.cat, sub: b.dataset.sub != null ? +b.dataset.sub : -1})));
}
$('pv-expand').addEventListener('click', () => { CATS.forEach((_, i) => pv.open.add(i)); renderPivot(); });
$('pv-collapse').addEventListener('click', () => { pv.open.clear(); renderPivot(); });

/* ---------- Explorer ---------- */
const PAGE = 25;
const ex = {cat: -1, sub: -1, q: '', sort: 'rank', prod: -1, ind: -1, tac: -1, s30: -1, topN: null, limit: PAGE, more: {prod: false, ind: false, tac: false, s30: false}, focus: null};
const inTop = r => ex.topN == null || r.rank <= ex.topN;
const FACETS = [{k: 'prod', label: 'Product market', vals: D.prod}, {k: 'ind', label: 'Target indication', vals: D.ind}, {k: 'tac', label: 'Channel / tactic', vals: D.tac}, {k: 's30', label: 'Status vs NBA 3.0', vals: ST31}];
function openExplorer(o){
  Object.assign(ex, {cat: -1, sub: -1, q: '', prod: -1, ind: -1, tac: -1, s30: -1, topN: null, limit: PAGE, focus: null, more: {prod: false, ind: false, tac: false, s30: false}}, o);
  $('ex-q').value = '';
  show('explorer');
}
function scopeRows(){ return ROWS.filter(r => inTop(r) && (ex.cat < 0 || r.cat === ex.cat) && (ex.sub < 0 || r.sub === ex.sub)); }
function filterRows(base, skip){
  const ts = terms(ex.q);
  return base.filter(r => matches(r, ts) && FACETS.every(f => f.k === skip || ex[f.k] < 0 || r[f.k] === ex[f.k]));
}
function fillExSelects(){
  const cs = $('ex-cat');
  const pool = ROWS.filter(inTop);
  cs.innerHTML = `<option value="-1">All categories (${fmtInt(pool.length)})</option>` + SEL_CATS.map(i => `<option value="${i}">${esc(CATS[i])} (${fmtInt(pool.filter(r => r.cat === i).length)})</option>`).join('');
  cs.value = ex.cat;
  const ss = $('ex-sub');
  if (ex.cat < 0) { ss.innerHTML = `<option value="-1">Choose a category first</option>`; ss.disabled = true; }
  else {
    ss.disabled = false;
    const subs = SUBS.map((s, i) => ({i, s, n: pool.filter(r => r.sub === i).length})).filter(o => o.s.cat === ex.cat && (o.n > 0 || o.i === ex.sub));
    ss.innerHTML = `<option value="-1">All sub-categories</option>` + subs.map(o => `<option value="${o.i}">${esc(o.s.name)} (${fmtInt(o.n)})</option>`).join('');
  }
  ss.value = ex.sub;
  $('ex-sort').value = ex.sort;
}
$('ex-cat').addEventListener('change', e => { Object.assign(ex, {cat: +e.target.value, sub: -1, prod: -1, ind: -1, tac: -1, s30: -1, limit: PAGE, focus: null}); renderExplorer(); });
$('ex-sub').addEventListener('change', e => { Object.assign(ex, {sub: +e.target.value, prod: -1, ind: -1, tac: -1, s30: -1, limit: PAGE, focus: null}); renderExplorer(); });
$('ex-sort').addEventListener('change', e => { ex.sort = e.target.value; ex.limit = PAGE; renderExplorer(); });
let qt; $('ex-q').addEventListener('input', e => { clearTimeout(qt); qt = setTimeout(() => { ex.q = e.target.value; ex.limit = PAGE; ex.focus = null; renderExplorer(); }, 150); });
$('ex-more').addEventListener('click', () => { ex.limit += PAGE; renderList(true); });

const arrow = `<svg width="34" height="14" viewBox="0 0 34 14" aria-hidden="true"><path d="M1 7h29M24 1.5L30.5 7 24 12.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;
function summaryHTML(rs, inv){
  const full = rs.filter(r => r.full).length;
  return `<div class="summary">
    <div class="s"><div class="k">Selected features</div><div class="v">${fmtInt(rs.length)}</div></div>
    <div class="s"><div class="k"${tipAttr('inv')}>Total features</div><div class="v">${fmtInt(inv)}</div></div>
    <div class="s"><div class="k"${tipAttr('conv')}>Conversion rate</div><div class="v">${fmtConv(rs.length, inv)}</div></div>
    <div class="s"><div class="k"${tipAttr('shap')}>Share of total SHAP</div><div class="v">${fmtPct(sum(rs, r => r.pct))} <small>C25–C26</small></div></div>
    <div class="s"><div class="k"${tipAttr('full')}>Full coverage</div><div class="v">${fmtInt(full)} <small>of ${fmtInt(rs.length)} features</small></div></div>
  </div>`;
}
function renderHead(){
  const scope = scopeRows();
  let h = '';
  if (ex.sub >= 0) {
    const s = SUBS[ex.sub];
    h += `<div class="lineage">
      <div class="lin-node lin-src"><div class="lin-k">Source tables and files</div><ul>${tables(s.tables).map(t => `<li>${esc(t)}</li>`).join('')}</ul></div>
      <div class="lin-arrow">${arrow}</div>
      <div class="lin-node lin-view"><div class="lin-k">Feature view${s.views.length > 1 ? 's' : ''}</div>${s.views.length > 1 ? `<ul class="lin-views">${s.views.map(([v, n]) => `<li><code>${esc(VIEWS_L[v])}</code> <span class="lin-n">${fmtInt(n)} feature${n === 1 ? '' : 's'}</span></li>`).join('')}</ul>` : `<code>${esc(s.view)}</code>`}</div>
      <div class="lin-arrow">${arrow}</div>
      <div class="lin-node lin-sub"><div class="lin-k">Sub-category</div><div class="lin-name">${esc(s.name)}</div><div class="lin-meta">${esc(CATS[s.cat])}</div></div>
    </div>` + summaryHTML(scope, s.inv);
  } else if (ex.cat >= 0) {
    h += `<h2 style="font-size:17px; margin-bottom:12px; display:flex; align-items:center"><i class="dot" style="--dc:var(--c${ex.cat})"></i>${esc(CATS[ex.cat])}</h2>` + summaryHTML(scope, invCat(ex.cat));
    const subs = SUBS.map((s, i) => ({i, s, rs: ROWS.filter(r => r.sub === i && inTop(r))})).filter(o => o.s.cat === ex.cat && o.s.inv > 0)
      .sort((a, b) => (b.rs.length > 0) - (a.rs.length > 0) || sum(b.rs, r => r.pct) - sum(a.rs, r => r.pct) || b.s.inv - a.s.inv);
    h += `<div class="sublist"><div class="hd"><span>Sub-category</span><span class="vw">Feature view</span><span class="num">Selected</span><span class="num tt"${tipAttr('inv')}>Total features</span><span class="num"${tipAttr('conv')}>Conversion rate</span><span class="num">SHAP share</span></div>` +
      subs.map(o => { const n = o.rs.length, live = n > 0;
        return `<div class="r${live ? '' : ' none'}" ${live ? `data-sub="${o.i}" role="button" tabindex="0" aria-label="Open ${esc(o.s.name)}"` : ''}><span class="nm">${esc(o.s.name)}</span><span class="vw"><code>${esc(o.s.view)}</code>${o.s.views.length > 1 ? ` <span class="muted-i">+${o.s.views.length - 1} more</span>` : ''}</span><span class="num">${fmtInt(n)}</span><span class="num tt">${fmtInt(o.s.inv)}</span><span class="num">${fmtConv(n, o.s.inv)}</span><span class="num">${live ? fmtPct(sum(o.rs, r => r.pct)) : '–'}</span></div>`; }).join('') + `</div>`;
  } else {
    h += `<h2 style="font-size:17px; margin-bottom:12px">${ex.topN != null ? `Top ${fmtInt(ex.topN)} features` : 'All features'}</h2>` + summaryHTML(scope, INV_TOTAL) +
      `<p class="note" style="margin:-4px 0 16px">Choose a category and sub-category to see the source tables and feature view the features come from.</p>`;
  }
  h += `<div class="facets">` + (ex.topN != null ? `<div class="facet"><div class="fk">SHAP rank</div><div class="chips"><button class="chip" id="ex-topn" aria-pressed="true" aria-label="Remove the top ${fmtInt(ex.topN)} filter">Top ${fmtInt(ex.topN)} only <span aria-hidden="true">✕</span></button></div></div>` : '') + FACETS.map(f => {
    const base = filterRows(scope, f.k), counts = new Map();
    base.forEach(r => counts.set(r[f.k], (counts.get(r[f.k]) || 0) + 1));
    if (ex[f.k] >= 0 && !counts.has(ex[f.k])) counts.set(ex[f.k], 0);
    const items = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0] - b[0]);
    const lim = ex.more[f.k] ? items.length : 8;
    let shown = items.slice(0, lim);
    if (ex[f.k] >= 0 && !shown.some(([v]) => v === ex[f.k])) shown.push(items.find(([v]) => v === ex[f.k]));
    return `<div class="facet"><div class="fk">${f.label}</div><div class="chips">` +
      shown.map(([v, n]) => `<button class="chip" data-f="${f.k}" data-v="${v}" aria-pressed="${ex[f.k] === v}">${esc(f.vals[v])} <span>${fmtInt(n)}</span></button>`).join('') +
      (items.length > 8 ? `<button class="linkbtn" data-more="${f.k}" style="font-size:13.5px; padding:5px 4px">${ex.more[f.k] ? 'Show fewer' : `Show all ${items.length}`}</button>` : '') +
      `</div></div>`;
  }).join('') + `</div>`;
  const el = $('ex-head'); el.innerHTML = h;
  const tn = $('ex-topn'); if (tn) tn.addEventListener('click', () => { ex.topN = null; ex.limit = PAGE; renderExplorer(); });
  el.querySelectorAll('.sublist .r[data-sub]').forEach(r => {
    const go = () => { Object.assign(ex, {sub: +r.dataset.sub, prod: -1, ind: -1, tac: -1, s30: -1, limit: PAGE}); renderExplorer(); };
    r.addEventListener('click', go);
    r.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  });
  el.querySelectorAll('.chip[data-f]').forEach(b => b.addEventListener('click', () => {
    const f = b.dataset.f, v = +b.dataset.v; ex[f] = ex[f] === v ? -1 : v; ex.limit = PAGE; ex.focus = null; renderHead(); renderList();
  }));
  el.querySelectorAll('[data-more]').forEach(b => b.addEventListener('click', () => { const f = b.dataset.more; ex.more[f] = !ex.more[f]; renderHead(); }));
}

function statsHTML(r){
  const coh = [['C25', r.w25, r.n25, r.cov.w25, r.cov.n25], ['C26', r.w26, r.n26, r.cov.w26, r.cov.n26]];
  const head2 = coh.map(() => `<th><i class="key w"></i>Writers</th><th><i class="key n"></i>Non-writers</th>`).join('<th class="gap"></th>');
  const line = (label, f, cls) => `<tr${cls ? ` class="${cls}"` : ''}><th scope="row">${label}</th>` + coh.map(c => `<td class="w">${f(c, 1)}</td><td>${f(c, 2)}</td>`).join('<td class="gap"></td>') + `</tr>`;
  const bar = (v, k) => `<div class="sbar ${k}"><span class="tr"><i style="width:${(v * 100).toFixed(1)}%"></i></span><b>${fmtShare(v)}</b></div>`;
  const narrow = coh.map(c => `<table class="wnw nar"><thead><tr><th>${c[0]}</th><th><i class="key w"></i>Writers</th><th><i class="key n"></i>Non-writers</th></tr></thead><tbody>
    <tr><th scope="row">Mean</th><td class="w">${fmtVal(c[1].mean)}</td><td>${fmtVal(c[2].mean)}</td></tr>
    <tr><th scope="row">Median</th><td class="w">${fmtVal(c[1].med)}</td><td>${fmtVal(c[2].med)}</td></tr>
    <tr><th scope="row"><span${tipAttr('valid')}>Valid rows</span></th><td class="w">${fmtInt(c[1].n)}</td><td>${fmtInt(c[2].n)}</td></tr>
    <tr class="cov"><th scope="row"><span${tipAttr('cov')}>Coverage</span></th><td class="w">${fmtShare(c[3])}</td><td>${fmtShare(c[4])}</td></tr></tbody></table>`).join('');
  return `<div class="statwrap"><table class="wnw wide">
    <thead><tr><th></th><th colspan="2">C25</th><th class="gap"></th><th colspan="2">C26</th></tr><tr><th></th>${head2}</tr></thead>
    <tbody>${line('Mean', (c, i) => fmtVal(c[i].mean))}${line('Median', (c, i) => fmtVal(c[i].med))}
    ${line(`<span${tipAttr('valid')}>Valid rows</span>`, (c, i) => fmtInt(c[i].n))}
    ${line(`<span${tipAttr('cov')}>Coverage</span>`, (c, i) => fmtShare(c[i + 2]), 'cov')}</tbody></table>
    <div class="wnw-narrow">${narrow}</div></div>
    <div class="shares"><div class="sh-head"><b>Value distribution</b><span>Training cohorts (C1–C24)</span></div>
      <div class="sh-grid"><span></span><span class="h"><i class="key w"></i>Writers</span><span class="h"><i class="key n"></i>Non-writers</span>
      <span class="lab"><span${tipAttr('fill')}>Fill share</span></span>${bar(r.wFill, 'w')}${bar(r.nFill, 'n')}
      <span class="lab"><span${tipAttr('top')}>Top-value share</span></span>${bar(r.wTop, 'w')}${bar(r.nTop, 'n')}</div></div>
    <div class="chartrow"><button class="linkbtn" data-chart="${r.rank}" aria-expanded="false">Show chart</button><div class="dotplot" hidden></div></div>`;
}
function dotSVG(r){
  const vals = [r.w25.mean, r.w25.med, r.n25.mean, r.n25.med, r.w26.mean, r.w26.med, r.n26.mean, r.n26.med];
  let lo = Math.min(0, ...vals), hi = Math.max(0, ...vals);
  if (hi === lo) hi = lo + 1;
  const pad = (hi - lo) * 0.05; if (lo < 0) lo -= pad; hi += pad;
  const W = 420, H = 112, L = 40, R = 14, x = v => L + (v - lo) / (hi - lo) * (W - L - R);
  let s = '';
  [['C25', r.w25, r.n25, 26], ['C26', r.w26, r.n26, 62]].forEach(([lab, w, n, y]) => {
    s += `<text x="0" y="${y + 4}" font-size="12.5" font-weight="600" fill="var(--ink)" font-family="var(--cond)">${lab}</text>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${y}" y2="${y}" stroke="var(--line)"/>`;
    s += `<line x1="${x(w.med)}" x2="${x(w.med)}" y1="${y - 13}" y2="${y - 3}" stroke="var(--w)" stroke-width="2.5"/>`;
    s += `<line x1="${x(n.med)}" x2="${x(n.med)}" y1="${y + 3}" y2="${y + 13}" stroke="var(--nw)" stroke-width="2.5"/>`;
    s += `<circle cx="${x(n.mean)}" cy="${y}" r="6" fill="var(--surface)" stroke="var(--nw)" stroke-width="2.25"><title>Non-writers mean ${esc(fmtVal(n.mean))}</title></circle>`;
    s += `<circle cx="${x(w.mean)}" cy="${y}" r="4.25" fill="var(--w)"><title>Writers mean ${esc(fmtVal(w.mean))}</title></circle>`;
  });
  const ay = 92; s += `<line x1="${L}" x2="${W - R}" y1="${ay}" y2="${ay}" stroke="var(--ink-3)"/>`;
  const ticks = [lo, hi]; if (lo < 0 && hi > 0) ticks.splice(1, 0, 0); else if (lo === 0) ticks[0] = 0;
  ticks.forEach((t, i) => {
    const anchor = i === 0 ? 'start' : (i === ticks.length - 1 ? 'end' : 'middle');
    s += `<line x1="${x(t)}" x2="${x(t)}" y1="${ay}" y2="${ay + 4}" stroke="var(--ink-3)"/><text x="${x(t)}" y="${ay + 16}" text-anchor="${anchor}" font-size="11.5" fill="var(--ink-3)" font-family="var(--cond)">${esc(fmtVal(t))}</text>`;
  });
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Mean and median for writers and non-writers in C25 and C26">${s}</svg>
    <div class="dp-legend"><span><i class="key w"></i>Writers mean</span><span><i class="key n"></i>Non-writers mean</span><span>Median: tick above the line for writers, below for non-writers</span></div>`;
}
function cardHTML(r, opt){
  opt = opt || {};
  const s = SUBS[r.sub], showSrc = opt.showSrc != null ? opt.showSrc : ex.sub < 0;
  const tac = D.tac[r.tac];
  return `<article class="fcard" id="${opt.idp || 'f'}-${r.rank}">
    <header class="fc-head"><span class="fc-rank"${tipAttr('rank')}>#${r.rank}</span><h3 class="fc-name">${fname(r.feature)}</h3><span class="tier t${r.tier}"${tipAttr('tier')}>${esc(TIERS[r.tier])}</span></header>
    <div class="fc-meta">
      <span class="fc-crumb"><i class="dot" style="--dc:var(--c${r.cat})"></i>${esc(CATS[r.cat])} › ${esc(s.name)}</span>
      <span class="fc-shap"><span${tipAttr('shap')}>SHAP share</span><span><b>${fmtPct(r.pct)}</b></span></span>
    </div>
    <div class="fc-body">
      <ul class="pointers">
        
        <li><span class="pk">Product market:</span><span class="pv">${esc(D.prod[r.prod])}</span></li>
        <li><span class="pk">Target indication:</span><span class="pv">${esc(D.ind[r.ind])}</span></li>
        <li><span class="pk">Channel / tactic:</span><span class="pv${r.tac === NA_TAC ? ' na' : ''}">${esc(tac)}</span></li>
        <li><span class="pk"${tipAttr('status30')}>vs NBA 3.0:</span><span class="pv">${esc(ST31[r.s30])}${r.c30 >= 0 ? `; closest NBA 3.0 feature <code>${fname(F30[r.c30].name)}</code>` : ''}. Signal group: <button class="linkbtn" data-og="${r.grp}">${esc(SGROUPS[r.grp].name)}</button></span></li>
        <li><span class="pk">Business definition:</span><span class="pv">${rich(r.def)}</span></li>
        <li><span class="pk">Business logic:</span><span class="pv logic">${rich(r.logic)}</span></li>
        ${showSrc || s.views.length > 1 ? `<li><span class="pk">Source:</span><code>${esc(VIEWS_L[r.view])}</code><span class="src-t">${tables(TABS_L[r.tab]).map(esc).join('; ')}</span></li>` : ''}
      </ul>
      <div class="fc-stats">${statsHTML(r)}</div>
    </div>
  </article>`;
}
let listRows = [];
function renderList(append){
  listRows = filterRows(scopeRows(), null);
  if (ex.sort === 'cov') listRows.sort((a, b) => a.minCov - b.minCov || a.rank - b.rank);
  if (ex.focus != null) {
    const idx = listRows.findIndex(r => r.rank === ex.focus);
    if (idx >= 0) ex.limit = Math.max(ex.limit, Math.ceil((idx + 1) / PAGE) * PAGE);
  }
  const shown = listRows.slice(0, ex.limit);
  const total = listRows.length;
  $('ex-count').innerHTML = total ? `<span>Showing <strong>${fmtInt(shown.length)}</strong> of <strong>${fmtInt(total)}</strong> feature${total === 1 ? '' : 's'}${ex.sort === 'cov' ? ', lowest coverage first' : ', by SHAP rank'}</span>` +
    (ex.q || ex.prod >= 0 || ex.ind >= 0 || ex.tac >= 0 || ex.s30 >= 0 || ex.topN != null ? `<button class="linkbtn" id="ex-clear">Clear search and filters</button>` : '') : '';
  const list = $('ex-list');
  if (!total) {
    list.innerHTML = `<div class="panel empty">No features match this search and these filters. <button class="linkbtn" id="ex-clear2">Clear search and filters</button></div>`;
  } else if (append) {
    const have = list.children.length;
    list.insertAdjacentHTML('beforeend', shown.slice(have).map(cardHTML).join(''));
  } else {
    list.innerHTML = shown.map(cardHTML).join('');
  }
  $('ex-more-wrap').hidden = shown.length >= total;
  $('ex-more').textContent = `Show ${fmtInt(Math.min(PAGE, total - shown.length))} more`;
  ['ex-clear', 'ex-clear2'].forEach(id => { const b = $(id); if (b) b.addEventListener('click', () => { Object.assign(ex, {q: '', prod: -1, ind: -1, tac: -1, s30: -1, topN: null, limit: PAGE, focus: null}); $('ex-q').value = ''; renderExplorer(); }); });
  if (ex.focus != null) {
    const el = $('f-' + ex.focus); ex.focus = null;
    if (el) requestAnimationFrame(() => { el.scrollIntoView({block: 'start'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2000); });
  }
}
document.addEventListener('click', e => {
  const b = e.target.closest('.fcard [data-chart]'); if (!b) return;
  const box = b.nextElementSibling, open = box.hidden;
  if (open && !box.innerHTML) box.innerHTML = dotSVG(BYRANK.get(+b.dataset.chart));
  box.hidden = !open; b.textContent = open ? 'Hide chart' : 'Show chart'; b.setAttribute('aria-expanded', String(open));
});
function renderExplorer(){ fillExSelects(); $('ex-q').value = ex.q; renderHead(); renderList(); }

/* ---------- Raw table ---------- */
const st = (coh, grp, key, label, kind) => ({id: `${coh}${grp}${key}`, label: `${coh.toUpperCase()} ${grp === 'w' ? 'writers' : 'non-writers'} ${label}`, g: 'stats', num: true, hidden: true,
  get: r => key === 'cov' ? r.cov[grp + coh.slice(1)] : r[grp + coh.slice(1)][key], fmt: kind});
const COLS = [
  {id: 'rank', label: 'Rank', g: 'id', num: true, get: r => r.rank, fmt: v => v, cls: 'stick1', lock: true},
  {id: 'feature', label: 'Feature', g: 'id', get: r => r.feature, cls: 'stick2 mono', lock: true},
  {id: 'cat', label: 'Category', g: 'id', get: r => CATS[r.cat], cls: 'short'},
  {id: 'sub', label: 'Sub-category', g: 'id', get: r => SUBS[r.sub].name, cls: 'short'},
  {id: 'tier', label: 'Tier', g: 'id', get: r => TIERS[r.tier], sortv: r => r.tier},
  {id: 'pct', label: 'SHAP share', g: 'shap', num: true, get: r => r.pct, fmt: fmtPct, first: true},
  {id: 'shap', label: 'Mean |SHAP|', g: 'shap', num: true, hidden: true, get: r => r.shap, fmt: v => nfs4.format(v)},
  {id: 'rankAll', label: 'Rank in the candidate-pool model', g: 'shap', num: true, hidden: true, get: r => r.rankAll, fmt: v => fmtInt(v)},
  {id: 'claims', label: 'Claims / non-claims', g: 'id', get: r => CLAIMS_CATS.has(r.cat) ? 'Claims' : 'Non-claims', cls: 'short', hidden: true},
  {id: 'prod', label: 'Product market', g: 'biz', get: r => D.prod[r.prod], cls: 'short', first: true},
  {id: 'ind', label: 'Target indication', g: 'biz', get: r => D.ind[r.ind], cls: 'short'},
  {id: 'tac', label: 'Channel / tactic', g: 'biz', get: r => D.tac[r.tac], cls: 'short'},
  {id: 'def', label: 'Business definition', g: 'biz', get: r => r.def, cls: 'txt', text: true},
  {id: 'logic', label: 'Business logic', g: 'biz', get: r => r.logic, cls: 'txt wide', text: true},
  {id: 'view', label: 'Feature view', g: 'lin', get: r => VIEWS_L[r.view], cls: 'mono short', first: true},
  {id: 'tables', label: 'Source tables and files', g: 'lin', get: r => TABS_L[r.tab], cls: 'txt', text: true},
  {id: 's30', label: 'Status vs NBA 3.0', g: 'cmp', get: r => ST31[r.s30], sortv: r => r.s30, cls: 'short', first: true},
  {id: 'c30', label: 'Closest NBA 3.0 feature', g: 'cmp', get: r => r.c30 >= 0 ? F30[r.c30].name : '', cls: 'mono short', hidden: true},
  {id: 'sgrp', label: 'Signal group', g: 'cmp', get: r => SGROUPS[r.grp].name, cls: 'short', hidden: true},
  {id: 'scat', label: 'Signal category', g: 'cmp', get: r => SCATS[SGROUPS[r.grp].cat], cls: 'short', hidden: true},
];
['c25', 'c26'].forEach(c => ['w', 'n'].forEach(g => {
  COLS.push(st(c, g, 'mean', 'mean', fmtVal), st(c, g, 'med', 'median', fmtVal), st(c, g, 'n', 'valid rows', fmtInt), st(c, g, 'cov', 'coverage', fmtShare));
}));
COLS.find(c => c.id === 'c25wmean').first = true;
COLS.push(
  {id: 'wFill', label: 'Writers fill share', g: 'dist', num: true, hidden: true, get: r => r.wFill, fmt: fmtShare, first: true},
  {id: 'wTop', label: 'Writers top-value share', g: 'dist', num: true, hidden: true, get: r => r.wTop, fmt: fmtShare},
  {id: 'nFill', label: 'Non-writers fill share', g: 'dist', num: true, hidden: true, get: r => r.nFill, fmt: fmtShare},
  {id: 'nTop', label: 'Non-writers top-value share', g: 'dist', num: true, hidden: true, get: r => r.nTop, fmt: fmtShare}
);
const GROUPS = [{g: 'id', label: 'Identification'}, {g: 'shap', label: 'SHAP importance'}, {g: 'biz', label: 'Business context'}, {g: 'lin', label: 'Lineage'}, {g: 'cmp', label: 'NBA 3.0 comparison'},
  {g: 'stats', label: 'Writer / non-writer statistics, C25 and C26'}, {g: 'dist', label: 'Value distribution, training cohorts (C1–C24)'}];
const tb = {q: '', cat: -1, sub: -1, tier: -1, prod: -1, ind: -1, tac: -1, s30: -1, sort: {id: 'rank', dir: 1}, page: 0, vis: new Set(COLS.filter(c => !c.hidden).map(c => c.id))};
const TB_PAGE = 50;
function opts(sel, items, allLabel, val){ sel.innerHTML = `<option value="-1">${allLabel}</option>` + items.map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join(''); sel.value = val; }
function fillTbSelects(){
  opts($('tb-cat'), SEL_CATS.map(i => [i, CATS[i]]), 'All', tb.cat);
  const dupNames = new Set(SUBS.map(s => s.name).filter((n, i, arr) => arr.indexOf(n) !== i));
  const subs = SUBS.map((s, i) => [i, tb.cat < 0 && dupNames.has(s.name) ? `${s.name} (${CATS[s.cat]})` : s.name, s.cat])
    .filter(o => SEL_SUBS.has(o[0]) && (tb.cat < 0 || o[2] === tb.cat)).sort((a, b) => a[1].localeCompare(b[1]));
  opts($('tb-sub'), subs, 'All', tb.sub);
  opts($('tb-tier'), TIERS.map((t, i) => [i, t]), 'All', tb.tier);
  opts($('tb-prod'), D.prod.map((p, i) => [i, p]).sort((a, b) => a[1].localeCompare(b[1])), 'All', tb.prod);
  opts($('tb-ind'), D.ind.map((p, i) => [i, p]), 'All', tb.ind);
  opts($('tb-tac'), D.tac.map((p, i) => [i, p]).sort((a, b) => a[1].localeCompare(b[1])), 'All', tb.tac);
  opts($('tb-s30'), ST31.map((p, i) => [i, p]), 'All', tb.s30);
}
['cat', 'sub', 'tier', 'prod', 'ind', 'tac', 's30'].forEach(k => $('tb-' + k).addEventListener('change', e => {
  tb[k] = +e.target.value; if (k === 'cat') { tb.sub = -1; fillTbSelects(); } tb.page = 0; renderTableBody();
}));
let tq; $('tb-q').addEventListener('input', e => { clearTimeout(tq); tq = setTimeout(() => { tb.q = e.target.value; tb.page = 0; renderTableBody(); }, 150); });
$('tb-clear').addEventListener('click', () => { Object.assign(tb, {q: '', cat: -1, sub: -1, tier: -1, prod: -1, ind: -1, tac: -1, s30: -1, page: 0}); $('tb-q').value = ''; fillTbSelects(); renderTableBody(); });
$('tb-prev').addEventListener('click', () => { tb.page--; renderTableBody(true); });
$('tb-next').addEventListener('click', () => { tb.page++; renderTableBody(true); });
function tbRows(){
  const ts = terms(tb.q);
  const rs = ROWS.filter(r => matches(r, ts) && (tb.cat < 0 || r.cat === tb.cat) && (tb.sub < 0 || r.sub === tb.sub) &&
    (tb.tier < 0 || r.tier === tb.tier) && (tb.prod < 0 || r.prod === tb.prod) && (tb.ind < 0 || r.ind === tb.ind) && (tb.tac < 0 || r.tac === tb.tac) && (tb.s30 < 0 || r.s30 === tb.s30));
  const col = COLS.find(c => c.id === tb.sort.id), f = col.sortv || col.get, d = tb.sort.dir;
  return rs.sort((a, b) => { const x = f(a), y = f(b); return (typeof x === 'string' ? x.localeCompare(y) : x - y) * d || a.rank - b.rank; });
}
const visCols = () => COLS.filter(c => tb.vis.has(c.id));
function renderColPanel(){
  const p = $('tb-colpanel');
  p.innerHTML = GROUPS.map(G => {
    const cs = COLS.filter(c => c.g === G.g), on = cs.filter(c => tb.vis.has(c.id)).length, lockOnly = cs.every(c => c.lock);
    return `<div class="colgroup"><div class="gh"><span>${G.label}</span>${lockOnly ? '' : `<button class="linkbtn" data-grp="${G.g}" style="font-size:13px">${on === cs.length ? 'Hide all' : 'Show all'}</button>`}</div>
      <div class="opts">${cs.map(c => `<label><input type="checkbox" data-col="${c.id}" ${tb.vis.has(c.id) ? 'checked' : ''} ${c.lock ? 'disabled' : ''}>${esc(c.label)}</label>`).join('')}</div></div>`;
  }).join('');
  $('tb-colsum').textContent = `Columns (${tb.vis.size} of ${COLS.length})`;
  p.querySelectorAll('input[data-col]').forEach(i => i.addEventListener('change', () => { i.checked ? tb.vis.add(i.dataset.col) : tb.vis.delete(i.dataset.col); renderColPanel(); renderTableHead(); renderTableBody(); }));
  p.querySelectorAll('[data-grp]').forEach(b => b.addEventListener('click', () => {
    const cs = COLS.filter(c => c.g === b.dataset.grp && !c.lock), allOn = cs.every(c => tb.vis.has(c.id));
    cs.forEach(c => allOn ? tb.vis.delete(c.id) : tb.vis.add(c.id)); renderColPanel(); renderTableHead(); renderTableBody();
  }));
}
document.addEventListener('click', e => { const d = $('tb-colpick'); if (d.open && !e.composedPath().includes(d)) d.open = false; });
let tableReady = false;
function renderTableHead(){
  const cols = visCols();
  let prevG = null;
  $('tb-table').innerHTML = `<thead><tr>${cols.map(c => {
    const gs = prevG !== null && c.g !== prevG; prevG = c.g;
    return `<th class="${c.num ? 'num ' : ''}${c.cls && c.cls.includes('stick') ? c.cls.split(' ').filter(x => x.startsWith('stick')).join(' ') : ''}${gs ? ' grpstart' : ''}"><button class="sortbtn" data-id="${c.id}" data-dir="${tb.sort.id === c.id ? tb.sort.dir : 0}">${esc(c.label)}</button></th>`;
  }).join('')}</tr></thead><tbody></tbody>`;
  $('tb-table').querySelectorAll('.sortbtn').forEach(b => b.addEventListener('click', () => {
    const id = b.dataset.id, col = COLS.find(c => c.id === id);
    tb.sort = {id, dir: tb.sort.id === id ? -tb.sort.dir : (col.num && id !== 'rank' && id !== 'rankAll' ? -1 : 1)}; tb.page = 0; renderTableHead(); renderTableBody();
  }));
}
function renderTableBody(scrollTop){
  const rs = tbRows(), cols = visCols(), pages = Math.max(1, Math.ceil(rs.length / TB_PAGE));
  tb.page = Math.min(Math.max(0, tb.page), pages - 1);
  const slice = rs.slice(tb.page * TB_PAGE, (tb.page + 1) * TB_PAGE);
  let prevG;
  const body = slice.map(r => `<tr>${cols.map((c, i) => {
    const gs = i > 0 && c.g !== cols[i - 1].g;
    const v = c.get(r), txt = c.fmt ? c.fmt(v) : v;
    const cls = [c.num ? 'num' : '', c.cls || '', gs ? 'grpstart' : ''].join(' ').trim();
    return `<td class="${cls}">${c.text ? `<div class="clamp">${c.id === 'logic' ? rich(txt) : esc(txt)}</div>` : (c.id === 'feature' ? fname(txt) : esc(txt))}</td>`;
  }).join('')}</tr>`).join('');
  $('tb-table').querySelector('tbody').innerHTML = body || `<tr><td colspan="${cols.length}" class="empty" style="text-align:left">No features match these filters.</td></tr>`;
  $('tb-count').innerHTML = rs.length ? `Rows <strong>${fmtInt(tb.page * TB_PAGE + 1)}–${fmtInt(tb.page * TB_PAGE + slice.length)}</strong> of <strong>${fmtInt(rs.length)}</strong>${rs.length < ROWS.length ? ` (filtered from ${fmtInt(ROWS.length)})` : ''}` : 'No rows';
  $('tb-page').textContent = `Page ${tb.page + 1} of ${pages}`;
  $('tb-prev').disabled = tb.page === 0; $('tb-next').disabled = tb.page >= pages - 1;
  if (scrollTop) $('tb-scroll').scrollTop = 0;
}
$('tb-table').addEventListener('click', e => { const c = e.target.closest('.clamp'); if (c) c.classList.toggle('open'); });
function renderTable(){
  if (!tableReady) { fillTbSelects(); renderColPanel(); renderTableHead(); tableReady = true; }
  renderTableBody();
}
$('tb-export').addEventListener('click', () => {
  const cols = visCols(), rs = tbRows();
  const cell = v => { const s = v == null ? '' : String(v); return /[",\n;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const csv = [cols.map(c => cell(c.label)).join(','), ...rs.map(r => cols.map(c => cell(c.get(r))).join(','))].join('\r\n');
  const blob = new Blob(['\ufeff' + csv], {type: 'text/csv;charset=utf-8'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'feature_selection_filtered.csv';
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
});


/* ---------- Shared CSV download ---------- */
function downloadCSV(name, header, rows){
  const cell = v => { const s = v == null ? '' : String(v); return /[",\n;]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s; };
  const csv = [header.map(cell).join(','), ...rows.map(r => r.map(cell).join(','))].join('\r\n');
  const blob = new Blob(['\ufeff' + csv], {type: 'text/csv;charset=utf-8'});
  const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = name;
  document.body.appendChild(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500);
}
const bindRowKeys = (root, sel, fn) => root.querySelectorAll(sel).forEach(el => {
  el.addEventListener('click', () => fn(el));
  el.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(el); } });
});

/* ---------- NBA 3.0 vs 3.1: shared drawing helpers ---------- */
const CAP_C = ['var(--t0)', 'var(--t2)', 'var(--nw)'];
const ST31_C = ['var(--t0)', 'var(--t1)', 'var(--o1)', 'var(--nw)'];
const GST_C = ['var(--t0)', 'var(--t2)', 'var(--t3)', 'var(--o1)', 'var(--nw)'];
const LIGHT_C = new Set(['var(--t2)', 'var(--t3)', 'var(--o1)']);
const onC = c => LIGHT_C.has(c) ? 'var(--ink)' : 'var(--accent-ink)';
function stackBar(parts, total, rest){
  return `<div class="stack">${parts.map(p => { const w = total ? p.v / total * 100 : 0;
    return `<i style="width:${w.toFixed(3)}%; background:${p.c}; color:${onC(p.c)}" title="${esc(p.title)}">${w >= 15 ? esc(p.txt) : ''}</i>`; }).join('')}${rest ? `<i style="flex:1" title="${esc(rest)}"></i>` : ''}</div>`;
}
const swatch = c => `<span class="sw" style="background:${c}"></span>`;
const spill = st => `<span class="spill" style="background:${GST_C[st]}; color:${onC(GST_C[st])}">${esc(GSTAT[st])}</span>`;

/* ---------- NBA 3.0 vs 3.1 summary tab (feature level) ---------- */
const cmw = {open: new Set()};
function renderCmp(){
  const n30 = F30.length, N = ROWS.length;
  const cap = ROLL.map((l, k) => { const fs = F30.filter(f => f.cap === k); return {k, l, n: fs.length, s: sum(fs, f => f.share)}; });
  const mt = MATCH.map((l, k) => { const fs = F30.filter(f => f.match === k); return {k, l, n: fs.length, s: sum(fs, f => f.share)}; });
  const st = ST31.map((l, k) => { const rs = ROWS.filter(r => r.s30 === k); return {k, l, n: rs.length, s: sum(rs, r => r.pct)}; });
  const car = {n: st[0].n + st[1].n, s: st[0].s + st[1].s}, inc = {n: st[2].n + st[3].n, s: st[2].s + st[3].s};
  const pf = (n, d) => fmtPct1(n / d * 100);
  const reviewed = F30.filter(f => f.cap === 0 && f.match === 4).length;
  const lede = `NBA 3.1’s ${fmtInt(N)} selected features were compared with the ${fmtInt(n30)} features of the NBA 3.0 model. ` +
    `<strong>${fmtInt(cap[0].n)}</strong> NBA 3.0 features, carrying <strong>${fmtPct1(cap[0].s)}</strong> of NBA 3.0 SHAP, are captured in NBA 3.1. ` +
    `Another ${fmtInt(cap[1].n)} (${fmtPct1(cap[1].s)}) are partly captured through a related cut, and only ${fmtInt(cap[2].n)} (${fmtPct1(cap[2].s)}) are not captured. ` +
    `On the NBA 3.1 side, ${fmtInt(car.n)} features carry over a 3.0 signal and ${fmtInt(inc.n)} are incremental, carrying ${fmtPct1(car.s)} and ${fmtPct1(inc.s)} of total SHAP.`;

  const panelA = `<div class="panel"><h2>How much of NBA 3.0 is in NBA 3.1</h2><p class="note">The ${fmtInt(n30)} NBA 3.0 model features, each classified on its own (feature level).</p>
    <div class="tierbars"><span class="k">Features</span>${stackBar(cap.map(c => ({v: c.n, c: CAP_C[c.k], title: `${c.l}: ${fmtInt(c.n)}`, txt: pf(c.n, n30)})), n30)}
      <span class="k">NBA 3.0 SHAP</span>${stackBar(cap.map(c => ({v: c.s, c: CAP_C[c.k], title: `${c.l}: ${fmtPct1(c.s)}`, txt: fmtPct1(c.s)})), 100)}</div>
    <table class="mini"><thead><tr><th>Status</th><th>Features</th><th>% of features</th><th data-tip="${esc(DEF.share30)}" tabindex="0">% of NBA 3.0 SHAP</th></tr></thead><tbody>` +
    cap.map(c => `<tr class="strong-row"><td>${swatch(CAP_C[c.k])}${esc(c.l)}</td><td>${fmtInt(c.n)}</td><td>${pf(c.n, n30)}</td><td>${fmtPct1(c.s)}</td></tr>`).join('') +
    `<tr class="subhead"><td colspan="4">By match type</td></tr>` +
    mt.map(m => `<tr><td class="ind"><span data-tip="${esc(DEF['m' + m.k])}" tabindex="0">${esc(m.l)}</span>${m.k >= 5 ? ' <button class="linkbtn mlink" data-sgst="2">View groups</button>' : ''}</td><td>${fmtInt(m.n)}</td><td>${pf(m.n, n30)}</td><td>${fmtPct1(m.s)}</td></tr>`).join('') +
    `<tr class="total-row"><td>Total</td><td>${fmtInt(n30)}</td><td>100%</td><td>100%</td></tr></tbody></table>
    <p class="note" style="margin-top:10px">${fmtInt(reviewed)} related-cut matches were reviewed by the team and counted as captured.</p></div>`;

  const panelB = `<div class="panel"><h2>What NBA 3.1 is made of</h2><p class="note">The ${fmtInt(N)} NBA 3.1 features, each classified on its own (feature level).</p>
    <div class="tierbars"><span class="k">Features</span>${stackBar(st.map(c => ({v: c.n, c: ST31_C[c.k], title: `${c.l}: ${fmtInt(c.n)}`, txt: pf(c.n, N)})), N)}
      <span class="k">SHAP share</span>${stackBar(st.map(c => ({v: c.s, c: ST31_C[c.k], title: `${c.l}: ${fmtPct1(c.s)}`, txt: fmtPct1(c.s)})), 100, REST ? `Outside the selected features: ${fmtPct1(100 - tot.all)}` : '')}</div>
    <table class="mini"><thead><tr><th>Status</th><th>Features</th><th>% of features</th><th${tipAttr('shap')}>Share of total SHAP</th></tr></thead><tbody>` +
    [[car, 'Carried over from NBA 3.0', [0, 1]], [inc, 'Incremental in NBA 3.1', [2, 3]]].map(([g, lab, ks]) =>
      `<tr class="strong-row"><td>${esc(lab)}</td><td>${fmtInt(g.n)}</td><td>${pf(g.n, N)}</td><td>${fmtPct1(g.s)}</td></tr>` +
      ks.map(k => `<tr><td class="ind">${swatch(ST31_C[k])}<span data-tip="${esc(DEF['s' + k])}" tabindex="0">${esc(st[k].l)}</span></td><td>${fmtInt(st[k].n)}</td><td>${pf(st[k].n, N)}</td><td>${fmtPct1(st[k].s)}</td></tr>`).join('')).join('') +
    `<tr class="total-row"><td>Total</td><td>${fmtInt(N)}</td><td>100%</td><td>${fmtPct1(tot.all)}</td></tr></tbody></table>
    <p class="note" style="margin-top:10px">Shares are of total SHAP, as elsewhere on this site, measured on test cohorts C25 and C26 together.</p></div>`;

  // NBA 3.0 coverage by NBA 3.0 category
  const c30 = CATS30.map((nm, i) => { const fs = F30.filter(f => f.cat === i), s = sum(fs, f => f.share);
    return {nm, n: fs.length, s, parts: ROLL.map((_, k) => { const g = fs.filter(f => f.cap === k); return {n: g.length, s: sum(g, f => f.share)}; })}; });
  const covRow = (c, cls) => `<tr${cls ? ` class="${cls}"` : ''}><td class="l">${esc(c.nm)}</td><td>${fmtInt(c.n)}</td><td>${fmtPct1(c.s)}</td>
    <td class="barcell">${stackBar(c.parts.map((p, k) => ({v: p.s, c: CAP_C[k], title: `${ROLL[k]}: ${fmtPct1(c.s ? p.s / c.s * 100 : 0)} of the category’s SHAP`, txt: ''})), c.s)}</td>` +
    c.parts.map(p => `<td>${fmtInt(p.n)}</td><td>${p.n ? fmtPct1(c.s ? p.s / c.s * 100 : 0) : '–'}</td>`).join('') + `</tr>`;
  const cTot = {nm: 'Total', n: n30, s: 100, parts: cap.map(c => ({n: c.n, s: c.s}))};
  const sec30 = `<div class="panel"><h2>NBA 3.0 coverage by NBA 3.0 category</h2><p class="note">How much of each NBA 3.0 category’s SHAP is captured in NBA 3.1 (feature level).</p>
    <div class="legend">${ROLL.map((l, k) => `<span>${swatch(CAP_C[k])}${esc(l)}</span>`).join('')}</div>
    <div class="tablewrap bdwrap"><table class="pivot bd cmpt"><thead>
      <tr><th class="l"></th><th></th><th></th><th></th>${ROLL.map(l => `<th class="grp" colspan="2">${esc(l)}</th>`).join('')}</tr>
      <tr><th class="l">NBA 3.0 category</th><th>Features</th><th data-tip="${esc(DEF.share30)}" tabindex="0">% of NBA 3.0 SHAP</th><th class="bl">Split of the category’s SHAP</th>${ROLL.map(() => '<th>Features</th><th>% of category SHAP</th>').join('')}</tr></thead>
      <tbody>${c30.map(c => covRow(c)).join('')}</tbody><tfoot>${covRow(cTot).replace('<tr>', '<tr>')}</tfoot></table></div></div>`;

  const secGroups = `<div class="panel"><h2>Signal groups by signal category</h2><p class="note">Features that carry the same signal form a signal group (group level). Select a row to open its groups in the Signal groups tab.</p>
    <div class="tablewrap bdwrap" id="cmp-sg"></div></div>`;
  const defs = `<div class="panel"><h2>How features were matched</h2><div class="mgrid3 cmpdefs">
    ${[['Same feature', DEF.same], ['Same signal', DEF.sig], ['Related cut', DEF.rel], ['Tested in NBA 3.1, not retained', DEF.m5], ['Not carried into NBA 3.1', DEF.m6], ['Feature level and group level', DEF.lvl]]
      .map(([h, p]) => `<div class="mcard"><h3>${esc(h)}</h3><p>${esc(p)}</p></div>`).join('')}</div></div>`;

  $('view-cmp').innerHTML = `<p class="lede">${lede}</p><div class="cmp2">${panelA}${panelB}</div>${sec30}
    <div class="panel"><div class="ph2"><div><h2>Where the NBA 3.1 signal sits</h2><p class="note">Selected features by category and sub-category, split by status vs NBA 3.0 (feature level). Shares are of total SHAP.</p></div>
      <div class="ph2-ctl"><button class="btn" id="cmw-expand">Expand all</button><button class="btn" id="cmw-collapse">Collapse all</button></div></div>
      <div class="legend"><span>${swatch('var(--t0)')}Carried over</span><span>${swatch('var(--o1)')}Deeper cut</span><span>${swatch('var(--nw)')}Net-new</span></div>
      <div class="tablewrap bdwrap" id="cmw"></div></div>${secGroups}${defs}`;
  renderCmpWhere(); renderCmpGroups();
  $('view-cmp').querySelectorAll('[data-sgst]').forEach(b => b.addEventListener('click', () => openGroups({st: +b.dataset.sgst})));
  $('cmw-expand').addEventListener('click', () => { SEL_CATS.forEach(i => cmw.open.add(i)); renderCmpWhere(); });
  $('cmw-collapse').addEventListener('click', () => { cmw.open.clear(); renderCmpWhere(); });
}
function renderCmpWhere(){
  const agg = rs => { const fam = [rs.filter(r => r.s30 <= 1), rs.filter(r => r.s30 === 2), rs.filter(r => r.s30 === 3)];
    return {n: rs.length, s: sum(rs, r => r.pct), fam: fam.map(g => ({n: g.length, s: sum(g, r => r.pct)}))}; };
  const FC = ['var(--t0)', 'var(--o1)', 'var(--nw)'], FL = ['Carried over', 'Deeper cut', 'Net-new'];
  const cats = SEL_CATS.map(i => ({i, name: CATS[i], ...agg(ROWS.filter(r => r.cat === i)),
    subs: SUBS.map((s, j) => ({j, name: s.name, cat: s.cat})).filter(o => o.cat === i && SEL_SUBS.has(o.j)).map(o => ({...o, ...agg(ROWS.filter(r => r.sub === o.j))})).sort((a, b) => b.s - a.s)}))
    .sort((a, b) => b.s - a.s);
  const caret = `<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;
  const cells = o => `<td>${fmtInt(o.n)}</td><td>${fmtPct(o.s)}</td><td class="barcell">${stackBar(o.fam.map((f, k) => ({v: f.s, c: FC[k], title: `${FL[k]}: ${fmtPct(f.s)}`, txt: ''})), o.s)}</td>` +
    o.fam.map(f => `<td>${fmtInt(f.n)}</td><td>${f.n ? fmtPct(f.s) : '–'}</td>`).join('');
  const T = agg(ROWS);
  let h = `<table class="pivot bd cmpt"><thead><tr><th class="l"></th><th></th><th></th><th></th>${FL.map(l => `<th class="grp" colspan="2">${l}</th>`).join('')}<th></th></tr>
    <tr><th class="l">Category / sub-category</th><th>Selected</th><th${tipAttr('shap')}>Share of total SHAP</th><th class="bl">Split of the row’s SHAP</th>${FL.map(() => '<th>Features</th><th>SHAP share</th>').join('')}<th></th></tr></thead><tbody>`;
  cats.forEach(c => {
    const open = cmw.open.has(c.i);
    h += `<tr class="cat" style="--dc:var(--c${c.i})"><td class="l"><div class="cl"><button class="caret" data-cw="${c.i}" aria-expanded="${open}" aria-label="${open ? 'Collapse' : 'Expand'} ${esc(c.name)}">${caret}</button><i class="dot"></i>${esc(c.name)}</div></td>${cells(c)}<td><button class="linkbtn explore-link" data-ec="${c.i}">Explore</button></td></tr>`;
    if (open) c.subs.forEach(s => { h += `<tr class="sub"><td class="l">${esc(s.name)}</td>${cells(s)}<td><button class="linkbtn explore-link" data-ec="${c.i}" data-es="${s.j}">Explore</button></td></tr>`; });
  });
  h += `</tbody><tfoot><tr><td class="l">Total</td>${cells(T)}<td></td></tr></tfoot></table>`;
  const el = $('cmw'); el.innerHTML = h;
  el.querySelectorAll('[data-cw]').forEach(b => b.addEventListener('click', () => { const i = +b.dataset.cw; cmw.open.has(i) ? cmw.open.delete(i) : cmw.open.add(i); renderCmpWhere(); }));
  el.querySelectorAll('[data-ec]').forEach(b => b.addEventListener('click', () => openExplorer({cat: +b.dataset.ec, sub: b.dataset.es != null ? +b.dataset.es : -1})));
}
function scatAgg(){
  return SCATS.map((nm, i) => { const gs = SGROUPS.filter(g => g.cat === i);
    return {i, nm, both: gs.filter(g => g.st === 0).length, only30: gs.filter(g => g.st === 1 || g.st === 2).length, only31: gs.filter(g => g.st >= 3).length,
      n30: sum(gs, g => g.n30), n31: sum(gs, g => g.n31), s30: sum(gs, g => g.s30), s31: sum(gs, g => g.s31), ng: gs.length}; });
}
function renderCmpGroups(){
  const rows = scatAgg().sort((a, b) => b.both - a.both || b.ng - a.ng || a.nm.localeCompare(b.nm));
  const T = rows.reduce((t, r) => { ['both', 'only30', 'only31', 'n30', 'n31', 's30', 's31'].forEach(k => t[k] += r[k]); return t; }, {both: 0, only30: 0, only31: 0, n30: 0, n31: 0, s30: 0, s31: 0});
  const cells = r => `<td>${fmtInt(r.both)}</td><td>${fmtInt(r.only30)}</td><td>${fmtInt(r.only31)}</td><td>${fmtInt(r.n30)}</td><td>${fmtInt(r.n31)}</td><td>${fmtPct(r.s30)}</td><td>${fmtPct(r.s31)}</td>`;
  const el = $('cmp-sg');
  el.innerHTML = `<table class="pivot bd cmpt"><thead><tr><th class="l"></th><th class="grp" colspan="3">Signal groups</th><th class="grp" colspan="2">Features</th><th class="grp" colspan="2">SHAP share</th></tr>
    <tr><th class="l">Signal category</th><th>In both</th><th>Only in NBA 3.0</th><th>Only in NBA 3.1</th><th>NBA 3.0</th><th>NBA 3.1</th><th data-tip="${esc(DEF.share30)}" tabindex="0">NBA 3.0</th><th${tipAttr('shap')}>NBA 3.1</th></tr></thead><tbody>` +
    rows.map(r => `<tr class="click" data-sc="${r.i}" role="button" tabindex="0" aria-label="Open ${esc(r.nm)} in the Signal groups tab"><td class="l">${esc(r.nm)}</td>${cells(r)}</tr>`).join('') +
    `</tbody><tfoot><tr><td class="l">Total</td>${cells(T)}</tr></tfoot></table>`;
  bindRowKeys(el, 'tr.click', tr => openGroups({cat: +tr.dataset.sc}));
}

/* ---------- Signal groups tab (group level) ---------- */
const SG_PAGE = 30;
const sg = {cat: -1, st: -1, q: '', sort: 's31', limit: SG_PAGE, open: new Set(), focus: null};
function openGroups(o){
  Object.assign(sg, {cat: -1, st: -1, q: '', limit: SG_PAGE, focus: null}, o);
  $('sg-q').value = sg.q; show('groups');
}
function openGroup(i){ sg.open.add(i); openGroups({cat: SGROUPS[i].cat, focus: i}); }
function sgBase(skipSt){
  const ts = terms(sg.q);
  return SGROUPS.filter(g => (sg.cat < 0 || g.cat === sg.cat) && (skipSt || sg.st < 0 || g.st === sg.st) && ts.every(t => g.hay.includes(t)));
}
function sgRows(){
  const rs = sgBase(false), k = sg.sort;
  const cmp = {s31: (a, b) => b.s31 - a.s31 || b.s30 - a.s30, s30: (a, b) => b.s30 - a.s30 || b.s31 - a.s31,
    n31: (a, b) => b.n31 - a.n31 || b.s31 - a.s31, n30: (a, b) => b.n30 - a.n30 || b.s30 - a.s30, name: (a, b) => a.name.localeCompare(b.name)}[k];
  return rs.sort(cmp);
}
function sgFly(){
  const rows = scatAgg().sort((a, b) => (b.s30 + b.s31) - (a.s30 + a.s31));
  const mx = Math.max(...rows.map(r => Math.max(r.s30, r.s31)));
  $('sg-fly').innerHTML = `<div class="fly"><div class="fly-h"><span class="r">NBA 3.0</span><span class="r">Share of NBA 3.0 SHAP</span><span class="c">Signal category</span><span>Share of total SHAP, NBA 3.1</span><span>NBA 3.1</span></div>` +
    rows.map(r => `<div class="fly-row${sg.cat === r.i ? ' sel' : ''}" data-fc="${r.i}" role="button" tabindex="0" aria-pressed="${sg.cat === r.i}">
      <span class="v r">${fmtPct(r.s30)}</span><span class="b l"><i style="width:${r.s30 ? `max(2px, ${(r.s30 / mx * 100).toFixed(2)}%)` : 0}"></i></span>
      <span class="c">${esc(r.nm)}</span>
      <span class="b"><i style="width:${r.s31 ? `max(2px, ${(r.s31 / mx * 100).toFixed(2)}%)` : 0}"></i></span><span class="v">${fmtPct(r.s31)}</span></div>`).join('') + `</div>`;
  bindRowKeys($('sg-fly'), '.fly-row', el => { const i = +el.dataset.fc; sg.cat = sg.cat === i ? -1 : i; sg.limit = SG_PAGE; renderGroupsBody(); });
}
const cbadge = '<span class="cbadge">Closest match</span>';
const subLabel = i => `${CATS[SUBS[i].cat]} › ${SUBS[i].name}`;
function sgSide31(g){
  if (g.n31) return `<span class="gl">NBA 3.1</span><span><b>${fmtInt(g.n31)}</b> feature${g.n31 === 1 ? '' : 's'}</span><span class="gv">${fmtPct(g.s31)}</span>`;
  if (g.top.length) return `<span class="gl">NBA 3.1</span><span>${esc(g.topLabel || 'Related features')}: <b>${fmtInt(g.top.length)}</b> in the top 2,000, best rank ${fmtInt(g.top[0].rank)}</span>`;
  if (g.cand.length) return `<span class="gl">NBA 3.1</span><span><b>0</b> in the top 2,000</span><span class="gpool">Candidate pool: <b>${fmtInt(g.cand.length)}</b> feature${g.cand.length === 1 ? '' : 's'}, best rank ${fmtInt(g.cand[0].rank)} of ${fmtInt(POOL_N)}</span>`;
  if (g.noneText) return `<span class="gl">NBA 3.1</span><span>${esc(g.noneText)}</span>`;
  return `<span class="gl">NBA 3.1</span><span><b>0</b> features</span><span class="gv">–</span>`;
}
function sgTopLine(g){
  const t30 = g.f30[0], t31 = g.f31[0];
  let right = t31 ? `<code>${fname(t31.feature)}</code>` : '–';
  if (!t31 && g.top.length) right = `<span class="gl2">closest NBA 3.1 feature</span><code>${fname(g.top[0].feature)}</code><span class="gl2">(rank ${fmtInt(g.top[0].rank)})</span>`;
  else if (!t31 && g.cand.length) right = `<span class="gl2">closest NBA 3.1 candidate</span><code>${fname(g.cand[0].name)}</code><span class="gl2">(rank ${fmtInt(g.cand[0].rank)})</span>`;
  return `<div class="gt"><span class="pk">Top features:</span><code>${t30 ? fname(t30.name) : '–'}</code><span class="ga" aria-label="to">→</span>${right}</div>`;
}
function sgRelLine(g){
  if (g.rel == null) return '';
  const r = SGROUPS[g.rel];
  return `<div class="grel"><span class="pk">Related signal in NBA 3.1:</span><button class="linkbtn" data-og="${r.i}">${esc(r.name)}</button><span>– ${fmtInt(r.n31)} feature${r.n31 === 1 ? '' : 's'} in the top 2,000${r.f31.length ? `, best rank ${fmtInt(r.f31[0].rank)}` : ''}</span></div>`;
}
function sgCard(g){
  const open = sg.open.has(g.i);
  const mx = Math.max(g.s30, g.s31), w = v => v ? `max(3px, ${(v / mx * 100).toFixed(2)}%)` : '0';
  return `<article class="gcard" id="sg-${g.i}"><div class="gh">${spill(g.st)}<h3>${esc(g.name)}</h3><span class="gcat">${esc(SCATS[g.cat])}</span></div>
    <div class="gm">
      <div class="gs l"><span class="gl">NBA 3.0</span><span><b>${fmtInt(g.n30)}</b> feature${g.n30 === 1 ? '' : 's'}</span><span class="gv">${g.n30 ? fmtPct(g.s30) : '–'}</span></div>
      <div class="gb l"><i style="width:${w(g.s30)}"></i></div><div class="gb r"><i style="width:${w(g.s31)}"></i></div>
      <div class="gs">${sgSide31(g)}</div>
    </div>
    ${sgTopLine(g)}${sgRelLine(g)}
    <button class="linkbtn" data-gx="${g.i}" aria-expanded="${open}">${open ? 'Hide features' : showLbl(g.nListed)}</button>
    <div class="gx"${open ? '' : ' hidden'}>${open ? sgMembers(g) : ''}</div></article>`;
}
const POOL_SHOW = 10;
const showLbl = n => n === 1 ? 'Show the feature' : `Show all ${fmtInt(n)} features`;
function sgMembers(g){
  const l30 = g.f30.length ? g.f30.map(f => `<li><code>${fname(f.name)}</code><span class="gmeta"><span><b>${fmtPct(f.share)}</b> of NBA 3.0 SHAP</span><span>${esc(MATCH[f.match])}</span></span></li>`).join('') : '<li class="none">None in NBA 3.0</li>';
  const row31 = (r, best) => `<li><button class="gfeat" data-gr="${r.rank}"><span class="grk">#${fmtInt(r.rank)}</span><code>${fname(r.feature)}</code></button>${best ? cbadge : ''}<span class="gmeta"><span><b>${fmtPct(r.pct)}</b> of total SHAP</span><span class="tier t${r.tier}">${esc(TIERS[r.tier])}</span><span>${esc(ST31[r.s30])}</span></span></li>`;
  let right;
  if (g.f31.length) right = `<h4>NBA 3.1 features (${fmtInt(g.n31)})</h4><ul>${g.f31.map(r => row31(r, false)).join('')}</ul>`;
  else {
    right = '';
    if (g.top.length) right += `<div class="gsec"><h4>${esc(g.topLabel || 'Related features')} in the NBA 3.1 top 2,000 (${fmtInt(g.top.length)})</h4><ul>${g.top.map(r => row31(r, r.rank === g.best)).join('')}</ul>${g.note ? `<p class="gnote">${esc(g.note)}</p>` : ''}</div>`;
    if (g.cand.length) right += `<div class="gsec pool"><h4>In the NBA 3.1 candidate pool, outside the top 2,000 (${fmtInt(g.cand.length)})</h4>
      <p class="gnote">Ranked out of ${fmtInt(POOL_N)} candidates. These features have no card on this site; hover a name for its definition.</p>
      <ul>${g.cand.map((c, k) => `<li class="${k >= POOL_SHOW ? 'xtra' : ''}"><span class="gfeat static"><span class="grk">#${fmtInt(c.rank)}</span><code${c.desc ? ` data-tip="${esc(c.desc)}" tabindex="0"` : ''}>${fname(c.name)}</code></span>${c.rank === g.best ? cbadge : ''}
        <span class="gmeta"><span><b>${c.share ? fmtPct(c.share) : '0%'}</b> of total SHAP</span><span class="tier t${c.tier}">${esc(TIERS[c.tier])}</span><span>${esc(subLabel(c.sub))}</span></span></li>`).join('')}</ul>
      ${g.cand.length > POOL_SHOW ? `<button class="linkbtn" data-gpm="${g.i}">Show all ${fmtInt(g.cand.length)}</button>` : ''}</div>`;
    if (g.invOnly.length) right += `<div class="gsec inv"><h4>In the inventory, removed in the statistical clean-up (${fmtInt(g.invOnly.length)})</h4>
      <ul>${g.invOnly.map(c => `<li><code${c.desc ? ` data-tip="${esc(c.desc)}" tabindex="0"` : ''}>${fname(c.name)}</code><span class="gmeta"><span>${esc(subLabel(c.sub))}</span></span></li>`).join('')}</ul></div>`;
    if (!right) right = `<h4>NBA 3.1</h4><ul><li class="none">${esc(g.noneText || 'None in NBA 3.1')}</li></ul>${g.rel != null ? `<p class="gnote">See the related signal above.</p>` : ''}`;
  }
  return `<div class="gcols"><div><h4>NBA 3.0 features (${fmtInt(g.n30)})</h4><ul>${l30}</ul></div><div>${right}</div></div>`;
}
function renderGroupsBody(){
  // category select
  const cs = $('sg-cat'), aggs = scatAgg();
  cs.innerHTML = `<option value="-1">All signal categories (${fmtInt(SGROUPS.length)})</option>` + aggs.slice().sort((a, b) => a.nm.localeCompare(b.nm)).map(r => `<option value="${r.i}">${esc(r.nm)} (${fmtInt(r.ng)})</option>`).join('');
  cs.value = sg.cat; $('sg-sort').value = sg.sort;
  sgFly();
  // status chips
  const base = sgBase(true), cnt = GSTAT.map((_, k) => base.filter(g => g.st === k).length);
  $('sg-stat').innerHTML = `<span class="lbl">Group status</span><button class="chip" data-gs="-1" aria-pressed="${sg.st < 0}">All <span>${fmtInt(base.length)}</span></button>` +
    GSTAT.map((l, k) => `<button class="chip" data-gs="${k}" aria-pressed="${sg.st === k}"><i class="sw" style="background:${GST_C[k]}"></i>${esc(l)} <span>${fmtInt(cnt[k])}</span></button>`).join('');
  $('sg-stat').querySelectorAll('[data-gs]').forEach(b => b.addEventListener('click', () => { const k = +b.dataset.gs; sg.st = sg.st === k || k < 0 ? -1 : k; sg.limit = SG_PAGE; renderGroupsBody(); }));
  sgList();
}
function sgList(append){
  const rs = sgRows();
  if (sg.focus != null) { const idx = rs.findIndex(g => g.i === sg.focus); if (idx >= 0) sg.limit = Math.max(sg.limit, Math.ceil((idx + 1) / SG_PAGE) * SG_PAGE); }
  const shown = rs.slice(0, sg.limit), total = rs.length, filtered = sg.cat >= 0 || sg.st >= 0 || sg.q;
  $('sg-count').innerHTML = total ? `<span>Showing <strong>${fmtInt(shown.length)}</strong> of <strong>${fmtInt(total)}</strong> signal group${total === 1 ? '' : 's'}</span>` +
    (filtered ? `<button class="linkbtn" data-sgclear="1">Clear filters</button>` : '') : '';
  const list = $('sg-list');
  if (!total) list.innerHTML = `<div class="panel empty">No signal groups match these filters. <button class="linkbtn" data-sgclear="1">Clear filters</button></div>`;
  else if (append) list.insertAdjacentHTML('beforeend', shown.slice(list.children.length).map(sgCard).join(''));
  else list.innerHTML = shown.map(sgCard).join('');
  $('sg-more-wrap').hidden = shown.length >= total;
  $('sg-more').textContent = `Show ${fmtInt(Math.min(SG_PAGE, total - shown.length))} more`;
  document.querySelectorAll('#view-groups [data-sgclear]').forEach(b => b.addEventListener('click', () => { Object.assign(sg, {cat: -1, st: -1, q: '', limit: SG_PAGE}); $('sg-q').value = ''; renderGroupsBody(); }));
  if (sg.focus != null) {
    const el = $('sg-' + sg.focus); sg.focus = null;
    if (el) requestAnimationFrame(() => { el.scrollIntoView({block: 'start'}); el.classList.add('flash'); setTimeout(() => el.classList.remove('flash'), 2000); });
  }
}
function renderGroups(){ $('sg-q').value = sg.q; renderGroupsBody(); }
$('sg-cat').addEventListener('change', e => { sg.cat = +e.target.value; sg.limit = SG_PAGE; renderGroupsBody(); });
$('sg-sort').addEventListener('change', e => { sg.sort = e.target.value; sg.limit = SG_PAGE; sgList(); });
let sgq; $('sg-q').addEventListener('input', e => { clearTimeout(sgq); sgq = setTimeout(() => { sg.q = e.target.value; sg.limit = SG_PAGE; renderGroupsBody(); }, 150); });
$('sg-more').addEventListener('click', () => { sg.limit += SG_PAGE; sgList(true); });
$('sg-list').addEventListener('click', e => {
  const x = e.target.closest('[data-gx]');
  if (x) { const i = +x.dataset.gx, g = SGROUPS[i], box = x.nextElementSibling, open = box.hidden;
    if (open) { sg.open.add(i); if (!box.innerHTML) box.innerHTML = sgMembers(g); } else sg.open.delete(i);
    box.hidden = !open; x.setAttribute('aria-expanded', String(open)); x.textContent = open ? 'Hide features' : showLbl(g.nListed); return; }
  const pm = e.target.closest('[data-gpm]');
  if (pm) { const ul = pm.previousElementSibling, all = !ul.classList.contains('all'); ul.classList.toggle('all', all); pm.textContent = all ? 'Show fewer' : `Show all ${fmtInt(SGROUPS[+pm.dataset.gpm].cand.length)}`; return; }
  const f = e.target.closest('[data-gr]');
  if (f) { const r = BYRANK.get(+f.dataset.gr); openExplorer({cat: r.cat, sub: r.sub, focus: r.rank}); }
});
$('sg-export').addEventListener('click', () => {
  downloadCSV('nba30_vs_nba31_signal_groups.csv',
    ['Signal category', 'Signal group', 'Group status', 'NBA 3.0 features', 'Share of NBA 3.0 SHAP (%)', 'NBA 3.1 features', 'Share of total SHAP, NBA 3.1 (%)', 'Top NBA 3.0 feature', 'Top NBA 3.1 feature', 'Closest NBA 3.1 candidate', 'Candidate rank'],
    sgRows().map(g => { const c = !g.n31 ? (g.top.length ? {name: g.top[0].feature, rank: g.top[0].rank} : g.cand[0]) : null;
      return [SCATS[g.cat], g.name, GSTAT[g.st], g.n30, g.s30, g.n31, g.s31, g.f30[0] ? g.f30[0].name : '', g.f31[0] ? g.f31[0].feature : '', c ? c.name : '', c ? c.rank : '']; }));
});
document.addEventListener('click', e => { const b = e.target.closest('[data-og]'); if (b) openGroup(+b.dataset.og); });
{
  const st = GSTAT.map((_, k) => SGROUPS.filter(g => g.st === k).length);
  $('sg-lede').innerHTML = `Features that carry the same signal form a <strong>signal group</strong>. There are ${fmtInt(SGROUPS.length)} groups across ${SCATS.length} signal categories: ` +
    `<strong>${fmtInt(st[0])}</strong> in both versions, ${fmtInt(st[1] + st[2])} only in NBA 3.0 and ${fmtInt(st[3] + st[4])} only in NBA 3.1. Groups are classified as a whole (group level), so a few features count differently here than in the NBA 3.0 vs 3.1 tab. ` +
    (POOL.lede || '');
}

/* ---------- Methodology ---------- */
// Frozen at the 2,000-feature iteration until updated methodology text is available.
const MF = {inv: 17437, n: 2000, tiers: [{i: 0, name: 'Strong', n: 312, pct: 74.34}, {i: 1, name: 'Moderate', n: 174, pct: 6.56}, {i: 2, name: 'Weak', n: 1514, pct: 16.43}]};
const M_CAND = 'about 11,000';
const mrng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const ill = '<span class="illus">Illustration</span>';
const MI = {
  flat: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true"><path d="M3 14l6-1 6 1 6-1 6 1 6-1 4 1" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
  sparse: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true">' + [0,1,2,3,4,5].map(i => `<rect x="${2 + i * 6.3}" y="8" width="5" height="10" rx="1" fill="${i === 4 ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.3"/>`).join('') + '</svg>',
  copy: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true"><path d="M3 18c6-12 10-12 16-4s10 6 18-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><path d="M3 22c6-12 10-12 16-4s10 6 18-8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity=".45"/></svg>',
  shield: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true"><path d="M20 2l9 3.5v6.5c0 6-4 10-9 12-5-2-9-6-9-12V5.5z" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"/><path d="M16 13l3 3 5-6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
  split: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true">' + [6, 10, 13, 16].map((h, i) => `<rect x="${4 + i * 9}" y="${22 - h}" width="6" height="${h}" rx="1" fill="currentColor" opacity="${.35 + i * .2}"/>`).join('') + '</svg>',
  dir: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true"><path d="M20 4v18M13 11l7-7 7 7" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" opacity=".45"/><path d="M8 13h24" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/><circle cx="20" cy="13" r="3" fill="currentColor"/></svg>',
  cal: '<svg width="40" height="26" viewBox="0 0 40 26" aria-hidden="true"><rect x="8" y="4" width="24" height="19" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8 10h24M14 2v4M26 2v4" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><rect x="21" y="14" width="6" height="5" rx="1" fill="currentColor"/></svg>'
};
const marrow = '<svg width="30" height="14" viewBox="0 0 30 14" aria-hidden="true"><path d="M1 7h25M20 1.5L26.5 7 20 12.5" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>';

function mFunnel(){
  // the funnel uses the combo model's live figures; the rest of the tab stays as it was
  const FUN = {inv: INV_TOTAL, cand: D.poolSize, n: ROWS.length, tiers: tierAgg};
  const N = FUN.n, maxN = FUN.inv, H = 176, cy = 100, bw = 74, cx = [125, 375, 625, 875];
  const hgt = n => Math.max(8, H * Math.sqrt(n / maxN)), bars = [FUN.inv, FUN.cand, N, N].map(hgt);
  let s = '';
  for (let i = 0; i < 3; i++) {
    const x1 = cx[i] + bw / 2, x2 = cx[i + 1] - bw / 2;
    s += `<polygon points="${x1},${cy - bars[i] / 2} ${x2},${cy - bars[i + 1] / 2} ${x2},${cy + bars[i + 1] / 2} ${x1},${cy + bars[i] / 2}" fill="var(--w-soft)"/>`;
  }
  ['var(--t3)', 'var(--t1)', 'var(--t0)'].forEach((f, i) => { s += `<rect x="${cx[i] - bw / 2}" y="${cy - bars[i] / 2}" width="${bw}" height="${bars[i]}" fill="${f}"/>`; });
  let y = cy - bars[3] / 2;
  FUN.tiers.forEach(t => { const h = bars[3] * t.n / N; s += `<rect x="${cx[3] - bw / 2}" y="${y}" width="${bw}" height="${h}" fill="var(--t${t.i})"/>`; y += h; });
  const stage = (num, nm, txt, link) => `<div class="fst"><div class="num">${num}</div><div class="nm">${nm}</div><p>${txt}</p>${link || ''}</div>`;
  const conn = t => `<div class="fconn"><span>${marrow}</span>${t}</div>`;
  return `<div class="funnel"><div class="flabels" aria-hidden="true"><span style="left:25%">Statistical clean-up</span><span style="left:50%">Model-based ranking</span><span style="left:75%">Tiering</span></div>
    <svg class="funnel-svg" viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true">${s}</svg></div>
    <div class="fstages">
      ${stage(fmtInt(FUN.inv), 'Feature inventory', 'Every engineered feature, before selection.', '<button class="linkbtn" data-mgo="pivot">Conversion by category</button>')}
      ${conn('Statistical clean-up')}
      ${stage(fmtInt(FUN.cand), 'Candidates', `<span class="shield-i">${MI.shield}</span>After the clean-up, including protected business features.`, '<button class="linkbtn" data-mjump="m-stages">How the clean-up works</button>')}
      ${conn('Model-based ranking')}
      ${stage(fmtInt(N), 'Selected features', 'The top-ranked features of one LightGBM Tweedie model, by importance on c25–c26.', '<button class="linkbtn" data-mgo="overview">See the results</button>')}
      ${conn('Tiering')}
      <div class="fst"><div class="tiers">${FUN.tiers.map(t => `<span><i class="sw" style="background:var(--t${t.i})"></i><b>${fmtInt(t.n)}</b> ${esc(t.name)}</span>`).join('')}</div>
        <div class="nm">Tiers</div><p>How clearly each feature stands above noise.</p><button class="linkbtn" data-mjump="m-tiers">How tiers are set</button></div>
    </div>`;
}
function mBoost(){
  const err = [74, 50, 33, 22, 15]; let s = '';
  for (let i = 0; i < 5; i++) {
    const x = 62 + i * 124, c = 'var(--t1)';
    const kids = [[x - 24, 62], [x + 24, 62]], leaves = [[x - 36, 94], [x - 12, 94], [x + 12, 94], [x + 36, 94]];
    kids.forEach(([kx, ky]) => { s += `<line x1="${x}" y1="30" x2="${kx}" y2="${ky}" stroke="${c}" stroke-width="1.6"/>`; });
    leaves.forEach(([lx, ly], j) => { const [kx, ky] = kids[j >> 1]; s += `<line x1="${kx}" y1="${ky}" x2="${lx}" y2="${ly}" stroke="${c}" stroke-width="1.4"/>`; });
    s += `<circle cx="${x}" cy="30" r="8" fill="var(--t0)"/>` + kids.map(([kx, ky]) => `<circle cx="${kx}" cy="${ky}" r="6.5" fill="${c}"/>`).join('') + leaves.map(([lx, ly]) => `<circle cx="${lx}" cy="${ly}" r="4.5" fill="var(--t2)"/>`).join('');
    s += `<text x="${x}" y="120" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">Tree ${i + 1}</text>`;
    s += `<rect x="${x - 15}" y="${214 - err[i]}" width="30" height="${err[i]}" rx="2" fill="var(--ink-3)" opacity=".55"/>`;
    if (i < 4) s += `<path d="M${x + 44} 62h34M${x + 72} 56l6 6-6 6" fill="none" stroke="var(--ink-3)" stroke-width="1.5"/>`;
  }
  s += `<line x1="20" x2="600" y1="214.5" y2="214.5" stroke="var(--line)"/>`;
  return `<svg viewBox="0 0 620 222" class="boost-svg" role="img" aria-label="Illustration: five trees in sequence, with the remaining error shrinking after each tree">${s}</svg>`;
}
const SH_REAL = [14, 0, 9, 3, 0, 11], SH_Y = [2, 0, 1, 0, 0, 1];
let shShadow = [0, 11, 3, 14, 9, 0];
const shRows = () => SH_REAL.map((v, i) => `<tr><th scope="row">Doctor ${'ABCDEF'[i]}</th><td class="${SH_Y[i] ? 'hit' : ''}">${v}</td><td class="shd">${shShadow[i]}</td><td class="${SH_Y[i] ? 'hit' : ''}">${SH_Y[i]}</td></tr>`).join('');
function mNoise(){
  const R = mrng(11), vals = Array.from({length: 500}, () => -Math.log(1 - R()));
  const srt = [...vals].sort((a, b) => a - b), bar = srt[499], p99 = srt[494];
  const xmax = bar * 1.3, W = 600, L = 14, Rm = 14, x = v => L + v / xmax * (W - L - Rm);
  let s = '';
  vals.forEach(v => { s += `<circle cx="${x(v).toFixed(1)}" cy="${(58 + R() * 52).toFixed(1)}" r="2.7" fill="var(--ink-3)" opacity=".42"/>`; });
  [[p99, 'P99'], [bar, 'Noise bar']].forEach(([v, l]) => {
    s += `<line x1="${x(v)}" x2="${x(v)}" y1="42" y2="176" stroke="var(--nw)" stroke-width="1.7" stroke-dasharray="5 4"/>`;
    s += `<text x="${x(v)}" y="34" text-anchor="middle" font-size="12.5" font-weight="600" fill="var(--ink)" font-family="var(--sans)">${l}</text>`;
  });
  [[bar * 1.15, 'A'], [(p99 + bar) / 2, 'B'], [p99 * 0.5, 'C']].forEach(([v, l]) => {
    const cx = x(v);
    s += `<path d="M${cx} 146 l8 8 -8 8 -8 -8z" fill="var(--accent)"/><text x="${cx}" y="139" text-anchor="middle" font-size="13" font-weight="600" fill="var(--ink)" font-family="var(--sans)">${l}</text>`;
  });
  s += `<line x1="${L}" x2="${W - Rm}" y1="176" y2="176" stroke="var(--line)"/><text x="${W - Rm}" y="193" text-anchor="end" font-size="12" fill="var(--ink-3)" font-family="var(--cond)">Importance (mean absolute SHAP) →</text>`;
  return `<svg viewBox="0 0 ${W} 198" class="noise-svg" role="img" aria-label="Illustration: 500 shadow features as grey dots, with the P99 and the noise bar marked, and three example features">${s}</svg>
    <div class="nlegend"><span><i class="dmd"></i><b>A</b> clears the noise bar</span><span><i class="dmd"></i><b>B</b> clears the P99 only</span><span><i class="dmd"></i><b>C</b> clears neither</span></div>`;
}
function mTicks(k){
  let s = '';
  for (let i = 0; i < 200; i++) s += `<rect x="${i * 3.8}" y="6" width="2.6" height="28" rx=".6" fill="${i < k ? 'var(--accent)' : 'var(--line)'}"/>`;
  s += `<line x1="${190 * 3.8 - .6}" x2="${190 * 3.8 - .6}" y1="0" y2="40" stroke="var(--ink)" stroke-width="1.6"/>`;
  return `<svg viewBox="0 0 760 40" class="ticks-svg" aria-hidden="true">${s}</svg>`;
}
function mTickVerdict(k){
  const ok = k >= 190;
  return `<b>${k} of 200</b> resamples (${nf0.format(k / 2)}%): <span class="${ok ? 'pass' : 'fail'}">${ok ? 'passes, at least 95%' : 'does not pass, needs 190 of 200'}</span>`;
}
function mUnits(){
  const R = mrng(5), on = new Set(); while (on.size < 18) on.add(Math.floor(R() * 1000));
  let s = '';
  for (let i = 0; i < 1000; i++) { const c = i % 40, r = Math.floor(i / 40); s += `<rect x="${c * 13}" y="${r * 13}" width="10" height="10" rx="1.5" fill="${on.has(i) ? 'var(--accent)' : 'var(--line)'}"/>`; }
  return `<svg viewBox="0 0 517 322" class="unit-svg" role="img" aria-label="Illustration: 1,000 squares, 18 of them highlighted">${s}</svg>`;
}
function mTweedie(){
  const tail = [100, 60, 38, 26, 18, 13, 10, 8, 6.4, 5.2, 4.4, 3.8, 3.3, 2.9];
  let s = `<rect x="34" y="20" width="46" height="170" rx="2" fill="var(--t3)"/><text x="57" y="208" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">0</text>
    <text x="57" y="14" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">≈98% of rows</text>`;
  s += `<line x1="112" x2="112" y1="16" y2="196" stroke="var(--line)" stroke-dasharray="3 4"/>`;
  tail.forEach((h, i) => { const x = 130 + i * 27; s += `<rect x="${x}" y="${190 - h * 1.6}" width="19" height="${h * 1.6}" rx="2" fill="var(--accent)" opacity="${1 - i * .045}"/>`; if (i < 9 || i === 13) s += `<text x="${x + 9.5}" y="208" text-anchor="middle" font-size="11.5" fill="var(--ink-3)" font-family="var(--cond)">${i === 13 ? '14+' : i + 1}</text>`; });
  s += `<text x="300" y="14" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">Rows with any NBRx, zoomed in</text>`;
  s += `<line x1="20" x2="520" y1="190.5" y2="190.5" stroke="var(--line)"/><text x="270" y="226" text-anchor="middle" font-size="12" fill="var(--ink-3)" font-family="var(--cond)">NBRx in a doctor-month</text>`;
  return `<svg viewBox="0 0 530 232" class="tw-svg" role="img" aria-label="Illustration: a spike at zero and a long right tail">${s}</svg>`;
}
function mChapter(id, no, title, lede, body){
  return `<section class="mchap" id="${id}" aria-labelledby="${id}-h"><div class="mh"><span class="no">${no}</span><h2 id="${id}-h">${title}</h2></div>${lede ? `<p class="mlede">${lede}</p>` : ''}${body}</section>`;
}
const M_CHAPTERS = [
  ['m-funnel', `From ${fmtInt(D.invTotal)} to ${fmtInt(D.rows.length)}`], ['m-stages', 'Two stages'], ['m-model', 'The model'], ['m-tiers', 'Tiers'],
  ['m-loss', 'Poisson vs Tweedie'], ['m-metric', 'Measuring performance'], ['m-zero', 'Zero-heavy data'], ['m-mind', 'Keep in mind']
];
function renderMethod(){
  const N = MF.n;
  const card = (ic, h, p, cls) => `<div class="mcard${cls ? ' ' + cls : ''}">${ic ? `<span class="ic">${ic}</span>` : ''}<h3>${h}</h3><p>${p}</p></div>`;
  const tcard = t => {
    const meaning = ['Clearly above the best noise, in both months.', 'Reliably above almost all noise.', 'Important for a very small population of HCPs.'][t.i];
    return `<div class="tcard" style="--tc:var(--t${t.i})"><div class="th"><span class="tier t${t.i}">${esc(t.name)}</span><span class="tm">${meaning}</span></div>
      <div class="tnums"><span><b>${fmtInt(t.n)}</b> features</span><span><b>${fmtPct(t.pct)}</b> of total SHAP</span></div>
      <button class="linkbtn" data-mtier="${t.i}">View ${esc(t.name)} in the Category pivot</button></div>`;
  };
  const pb = (lab, v, max, txt, win) => `<div class="pbar${win ? ' win' : ''}"><span>${lab}</span><span class="tr"><i style="width:${(v / max * 100).toFixed(1)}%"></i></span><b>${txt}</b></div>`;
  const why = (k, full, what, lim) => `<details class="whynot"><summary><span><b>${k}</b> <span class="wf">${full}</span></span><span class="q"><span class="o">Why not?</span><span class="c">Close</span></span></summary>
    <div class="body"><p><span class="pk">Measures:</span>${what}</p><p><span class="pk">Limitation on this data:</span>${lim}</p></div></details>`;

  const rail = `<nav class="mrail" aria-label="Methodology chapters"><ol>${M_CHAPTERS.map(([id, t], i) => `<li><button data-mch="${id}" aria-current="${i === 0}"><span class="n">${String(i + 1).padStart(2, '0')}</span>${t}</button></li>`).join('')}</ol></nav>`;

  const c1 = mChapter('m-funnel', '01', `From ${fmtInt(INV_TOTAL)} features to ${fmtInt(ROWS.length)}`,
    `The NBA 3.1 model predicts how many <strong>new-to-brand Kerendia prescriptions (NBRx)</strong> a doctor (HCP) will write in the coming months. Feature selection decides which signals the model gets to use.`, mFunnel());

  const c2 = mChapter('m-stages', '02', 'Two stages', 'Feature selection runs in two stages: a statistical clean-up, then a model-based ranking.',
    `<div class="stages">
      <div class="stage"><div class="sh"><h3>Stage 1: Statistical clean-up</h3><span class="res">${fmtInt(MF.inv)} → ${M_CAND} candidates</span></div>
        <p class="sp">Removes features that cannot help any model.</p>
        <div class="mgrid2">
          ${card(MI.flat, 'Constant or near-constant', 'Features that barely change cannot tell doctors apart.')}
          ${card(MI.sparse, 'Very low fill rate', 'A real value in fewer than 1% of rows.')}
          ${card(MI.copy, 'Near-copies', 'Rank correlation of 0.95 or more with a stronger feature. The stronger one stays.')}
          ${card(MI.shield, 'Reviewed and protected', 'The clean-up results were reviewed, and business-important features were kept even where a filter would have removed them.', 'protect')}
        </div></div>
      <div class="stage-arrow" aria-hidden="true">${marrow}</div>
      <div class="stage"><div class="sh"><h3>Stage 2: Model-based ranking</h3><span class="res">${M_CAND} → ${fmtInt(N)} features</span></div>
        <ol class="steps">
          <li><b>Train one model on all candidates.</b> A LightGBM Tweedie model learns from every candidate at once.</li>
          <li><b>Score every feature.</b> Importance is the mean absolute SHAP value on the test months c25–c26: how much the feature moves the model’s predictions.</li>
          <li><b>Rank and keep the top ${fmtInt(N)}.</b> Each selected feature is then placed in a tier by how clearly it stands above noise (chapter 04).</li>
        </ol></div>
    </div>
    <p class="callout">The statistical clean-up looks at each feature on its own. The model-based step looks at what each feature adds <strong>when all features compete together</strong>, which is how the final model will use them.</p>`);

  const c3 = mChapter('m-model', '03', 'The model: LightGBM', 'LightGBM is a gradient-boosted decision tree model. It builds many small decision trees one after another, and each new tree corrects the errors of the trees before it.',
    `<div class="mpanel boost"><div class="mph"><b>Boosting, tree by tree</b>${ill}</div>${mBoost()}<p class="note">Grey bars: the error that is left after each tree.</p></div>
    <h3 class="msub">Why it fits this problem</h3>
    <div class="mgrid4">
      ${card('', 'Scales to many features', `It handles ${M_CAND} features and millions of doctor-month rows in one model.`)}
      ${card('', 'Captures interactions', 'Non-linear effects, such as a call frequency that only matters for doctors who already treat many CKD patients, without specifying them by hand.')}
      ${card('', 'Robust to the data as it is', 'It needs no scaling and copes with skewed counts and missing values.')}
      ${card('', 'Exact feature contributions', 'Exact SHAP values (TreeSHAP) measure how much each feature moves each prediction.')}
    </div>
    <h3 class="msub">Settings</h3>
    <p class="note" style="margin-bottom:10px">Fixed and kept the same across runs so results are comparable, and chosen to avoid over-fitting.</p>
    <dl class="spec">
      <div><dt>Learning rate</dt><dd>0.05, moderate</dd></div>
      <div><dt>Tree size</dt><dd>63 leaves, depth 7, at least 100 rows per leaf</dd></div>
      <div><dt>Sampling per tree</dt><dd>80% of rows and 50% of features</dd></div>
      <div><dt>Penalties</dt><dd>L1 and L2</dd></div>
      <div><dt>Number of trees</dt><dd>Early stopping: training stops when the error on held-out doctors stops improving</dd></div>
    </dl>`);

  const c4 = mChapter('m-tiers', '04', 'Tiers: telling signal from noise', 'Each selected feature is placed in one of three tiers by how clearly its importance stands above features that are pure noise.',
    `<h3 class="msub">A · The noise yardstick: shadow features</h3>
    <p class="mtext">500 real features are copied and their values shuffled across rows. Each shadow keeps the same distribution as the original (same spread, same share of zeros) but has no link to NBRx. Shadows show how important a feature can look <strong>by pure chance</strong>.</p>
    <div class="mgrid-shadow">
      <div class="mpanel"><div class="mph"><b>One feature and its shadow</b>${ill}</div>
        <div class="statwrap"><table class="shtab"><thead><tr><th></th><th>Real feature</th><th>Shadow (shuffled)</th><th>NBRx</th></tr></thead><tbody id="m-shrows">${shRows()}</tbody></table></div>
        <div class="shfoot"><p class="note">The real values line up with the doctors who wrote. The shadow has the same values with no pattern.</p><button class="btn" id="m-shuffle">Shuffle the shadow</button></div></div>
      <div class="mpanel"><div class="mph"><b>Two thresholds from 500 shadows</b>${ill}</div>${mNoise()}
        <p class="note">The <b>noise bar</b> is the highest-scoring shadow. The <b>P99</b> is the 99th percentile of shadows, slightly easier to beat.</p></div>
    </div>
    <h3 class="msub">B · Checked 200 times</h3>
    <p class="mtext">To make sure a result is not luck, doctors are resampled 200 times. Each time, importance and both thresholds are recomputed. A feature has to beat its threshold in at least 95% of resamples.</p>
    <div class="mpanel"><div class="mph"><b>Try it</b>${ill}</div>
      <label class="tickctl" for="m-k">Resamples in which a feature beats the threshold <input type="range" id="m-k" min="150" max="200" value="196"></label>
      <div id="m-ticks">${mTicks(196)}</div><div class="tickfoot"><span id="m-kv">${mTickVerdict(196)}</span><span class="note">Line: 190 of 200 (95%)</span></div></div>
    <h3 class="msub">C · Three tiers</h3>
    <div class="flow">
      <div class="fq"><span class="qn">1</span><span>Beats the <b>noise bar</b> in both c25 and c26, and in at least 95% of resamples?</span></div>
      <div class="fyes"><span>Yes</span>${marrow}</div>${tcard(MF.tiers[0])}
      <div class="fno"><span>No</span></div>
      <div class="fq"><span class="qn">2</span><span>Beats the <b>P99</b> in at least 95% of resamples?</span></div>
      <div class="fyes"><span>Yes</span>${marrow}</div>${tcard(MF.tiers[1])}
      <div class="fno"><span>No</span></div>
      <div class="fq fq-end">All other features</div>
      <div class="fyes"><span></span>${marrow}</div>${tcard(MF.tiers[2])}
    </div>
    <p class="note" style="margin-top:14px">Tiers come from one LightGBM Tweedie model trained on all candidates, with importance (mean absolute SHAP) measured on the test months c25–c26. Every feature faces the same thresholds, including the business-protected features from stage 1.</p>`);

  const c5 = mChapter('m-loss', '05', 'Poisson vs Tweedie', 'The loss function is what the model minimises while it trains. NBRx is a count (0, 1, 2, …), so two count-friendly losses were tested, with everything else kept the same.',
    `<div class="mgrid2">
      <div class="mcard"><h3>Poisson</h3><p><span class="pk">Assumes:</span>counts, where zeros arise naturally at low rates.</p><p><span class="pk">Variance grows with:</span>the mean (power 1).</p></div>
      <div class="mcard win"><h3>Tweedie <span class="badge">Used for selection</span></h3><p><span class="pk">Assumes:</span>counts with a large spike at zero and a long right tail.</p><p><span class="pk">Variance grows with:</span>the mean to the power p, with 1 &lt; p &lt; 2. The power p was tuned between 1.1 and 1.5.</p></div>
    </div>
    <div class="score">
      <div class="srow"><div class="sk">Test deviance on c25–c26<small>Lower is better</small></div><div>${pb('Poisson', 0.1273, 0.14, '0.1273')}${pb('Tweedie', 0.1219, 0.14, '0.1219', true)}</div></div>
      <div class="srow"><div class="sk">New writers found in the top 10% of the ranked list<small>Higher is better</small></div><div>${pb('Poisson', 30.01, 100, '30.01%')}${pb('Tweedie', 30.06, 100, '30.06%', true)}</div></div>
      <div class="srow"><div class="sk">New writers found in the top 20% of the ranked list<small>Higher is better</small></div><div>${pb('Poisson', 57.84, 100, '57.84%')}${pb('Tweedie', 58.68, 100, '58.68%', true)}</div></div>
    </div>
    <p class="verdict">Tweedie has lower test deviance and at least matches Poisson on finding new writers, so it was used for selection.</p>`);

  const c6 = mChapter('m-metric', '06', 'Measuring performance', 'Selection and the final test were scored with <strong>Poisson deviance</strong>, not with MAE, RMSE or R².',
    `<div class="mgrid-metric">
      <div class="mpanel"><div class="mph"><b>Poisson deviance for one row</b></div>
        <div class="formula">2 × [ <i>y</i> × ln(<i>y</i> / <i>μ</i>) − (<i>y</i> − <i>μ</i>) ]</div>
        <p class="note"><i class="mv">y</i> is the actual count and <i class="mv">μ</i> the prediction. The first term is 0 when <i class="mv">y</i> = 0. The reported value is the average over rows.</p></div>
      <ul class="pointers mreasons">
        <li>It is the natural measure for counts, so it matches what the model is trying to predict.</li>
        <li>A missed prescription for a doctor predicted near zero counts more than the same miss for a doctor predicted to write many. That matches the business question of separating likely writers from the rest.</li>
        <li>The same metric can score both the Poisson and the Tweedie models, so the comparison is fair.</li>
      </ul>
    </div>
    <h3 class="msub">Why not MAE, RMSE or R²?</h3>
    <div class="mgrid3">
      ${why('MAE', 'mean absolute error', 'The average size of the error.', 'When almost all rows are 0, predicting 0 for everyone already gives a very small MAE, so it barely rewards finding the doctors who do write.')}
      ${why('RMSE', 'root mean squared error', 'Error, with large misses weighted more.', 'Dominated by a few high-volume prescribers, so it says little about the many low-volume doctors.')}
      ${why('R²', 'share of variance explained', 'How much of the spread the model explains.', 'Often looks low on rare-event counts even for a model that ranks doctors well, so it is easy to misread.')}
    </div>
    <p class="note" style="margin-top:14px">For the business use, ranking doctors, deviance is backed by <b>capture</b> metrics: the share of NBRx and of new writers found in the top 5%, 10% and 20% of the ranked list. MAE, RMSE and R² can be added to the test report as supporting measures if wanted.</p>`);

  const c7 = mChapter('m-zero', '07', 'Why Tweedie helps on zero-heavy data', 'The target is extremely zero-heavy. Only about <strong>1.8% of doctor-month rows</strong> have any NBRx, and among those a small number of doctors write many prescriptions.',
    `<div class="mgrid-zero">
      <div class="mpanel"><div class="mph"><b>18 in every 1,000 doctor-months have any NBRx</b>${ill}</div>${mUnits()}<p class="note">Each square is one doctor-month. About 98% are 0.</p></div>
      <div class="mpanel"><div class="mph"><b>The shape Tweedie is built for</b>${ill}</div>${mTweedie()}<p class="note">A spike at zero plus a long right tail: most doctors write nothing, a few write a lot.</p></div>
    </div>
    <div class="mgrid3" style="margin-top:16px">
      ${card('', 'Built for a spike at zero and a long tail', 'With power between 1 and 2, Tweedie is a compound Poisson-Gamma: the number of events is Poisson (often 0), and each event has a size.')}
      ${card('', 'Handles the spread of high prescribers', 'With Poisson the variance equals the mean. Tweedie lets the variance grow faster, so a few very high prescribers do not pull the model off for everyone else.')}
      ${card('', 'The zeros still carry signal', 'No zero-NBRx rows were removed or down-sampled. Learning from all of them helps tell “truly unlikely” doctors apart from “not yet, but close”.')}
      ${card('', 'Positive predictions on a log scale', 'Effects combine multiplicatively, which suits prescription counts and makes SHAP contributions comparable across features.')}
      ${card('', 'A cleaner basis for importance', 'Tweedie gave lower test deviance than Poisson (0.1219 vs 0.1273), so the importances it produces are a cleaner basis for selection.')}
    </div>`);

  const c8 = mChapter('m-mind', '08', 'Keep in mind', '',
    `<div class="mgrid3">
      ${card(MI.split, 'Near-copies share importance', 'The same measure over 1, 3, 6 and 12 months splits the credit, so each version can look weaker than the underlying signal.')}
      ${card(MI.dir, 'Importance is not direction', 'Mean absolute SHAP shows how much a feature moves predictions, not whether it raises or lowers them.')}
      ${card(MI.cal, 'c25–c26 are new months for known doctors', 'A doctor’s own history can look slightly stronger than it would for a brand-new doctor.')}
    </div>
    <div class="mnext"><button class="btn primary" data-mgo="overview">See the results in the Overview</button></div>`);

  $('view-method').innerHTML = `<div class="mt">${rail}<div class="mbody">${c1}${c2}${c3}${c4}${c5}${c6}${c7}${c8}</div></div>`;

  const root = $('view-method');
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const jump = id => { const el = $(id); if (el) el.scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'start'}); };
  const railBtns = [...root.querySelectorAll('[data-mch]')];
  const setCur = id => railBtns.forEach(b => b.setAttribute('aria-current', String(b.dataset.mch === id)));
  let lockUntil = 0;
  railBtns.forEach(b => b.addEventListener('click', () => { setCur(b.dataset.mch); lockUntil = Date.now() + 900; jump(b.dataset.mch); }));
  window.addEventListener('scroll', () => {
    if (current !== 'method' || Date.now() < lockUntil) return;
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) setCur(M_CHAPTERS[M_CHAPTERS.length - 1][0]);
  }, {passive: true});
  root.querySelectorAll('[data-mjump]').forEach(b => b.addEventListener('click', () => jump(b.dataset.mjump)));
  root.querySelectorAll('[data-mgo]').forEach(b => b.addEventListener('click', () => show(b.dataset.mgo)));
  root.querySelectorAll('[data-mtier]').forEach(b => b.addEventListener('click', () => {
    pv.tiers = new Set([+b.dataset.mtier]); renderPivotTiers(); renderPivot(); show('pivot');
  }));
  $('m-shuffle').addEventListener('click', () => {
    const prev = shShadow.join(); let a;
    do { a = [...SH_REAL]; for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } } while (a.join() === prev || a.join() === SH_REAL.join());
    shShadow = a; $('m-shrows').innerHTML = shRows();
  });
  $('m-k').addEventListener('input', e => { const k = +e.target.value; $('m-ticks').innerHTML = mTicks(k); $('m-kv').innerHTML = mTickVerdict(k); });
  if ('IntersectionObserver' in window) {
    const io = new IntersectionObserver(es => {
      if (Date.now() < lockUntil) return;
      es.forEach(en => { if (en.isIntersecting) setCur(en.target.id); });
    }, {rootMargin: '-90px 0px -65% 0px'});
    root.querySelectorAll('.mchap').forEach(s => io.observe(s));
  }
}

/* ---------- Ablation method (from docs/01_methodology_summary.md) ---------- */
const ABL = D.abl, BT = D.bt;
const DECISION = `<div class="dec"><span class="dec-k">Decision</span><p><strong>We go with the 2,200-feature list.</strong> Every feature sub-category is well represented (at least 5% of its features selected), and its NBRx capture is comparable to the baseline and to the 1,800 list.</p></div>`;
const LIST_C = ['var(--ink-3)', 'var(--o1)', 'var(--accent)'];
const LIST_NAMES = ['Baseline 2,000', '1,800', '2,200'];
const A_CHAPTERS = [['a-question', 'The question'], ['a-setup', 'Common set-up'], ['a-runs', 'Five selection runs'], ['a-two', 'Two-stage selection'],
  ['a-lift', 'What the levers add'], ['a-lists', 'Three candidate lists'], ['a-test', 'A fair test'], ['a-bottom', 'Bottom line and limits']];
function aChapter(id, no, title, lede, body){
  return `<section class="mchap" id="${id}" aria-labelledby="${id}-h"><div class="mh"><span class="no">${no}</span><h2 id="${id}-h">${title}</h2></div>${lede ? `<p class="mlede">${lede}</p>` : ''}${body}</section>`;
}
function renderAblation(){
  const L = ABL.lists, maxAbove = Math.max(...ABL.runs.map(r => r.above));
  const rail = `<nav class="mrail" aria-label="Ablation method chapters"><ol>${A_CHAPTERS.map(([id, t], i) => `<li><button data-ach="${id}" aria-current="${i === 0}"><span class="n">${String(i + 1).padStart(2, '0')}</span>${t}</button></li>`).join('')}</ol></nav>`;
  const chain = [[fmtInt(ABL.view), 'features in the unified physician feature view'], [fmtInt(ABL.candidates), 'candidate features (race-related features excluded)'],
    ['5', 'feature-selection runs'], ['3', 'candidate lists'], [fmtInt(L[2].total), 'features chosen']]
    .map(([n, t], i) => `<div class="ch-step${i === 4 ? ' on' : ''}"><b>${n}</b><span>${t}</span></div>`).join(`<span class="ch-arr" aria-hidden="true">${marrow}</span>`);
  const c1 = aChapter('a-question', '01', 'The business question',
    'The model ranks HCPs by their expected Kerendia new-to-brand prescriptions (NBRx) in the coming month. This ablation tested which feature list to use.',
    `${DECISION}<div class="chain">${chain}</div>
    <h3 class="msub">Feature selection has two aims</h3>
    <div class="mgrid2">
      <div class="mcard"><span class="aim">1</span><h3>Keep the signal, drop the noise</h3><p>Keep the features that genuinely help the prediction and drop the rest.</p></div>
      <div class="mcard"><span class="aim">2</span><h3>Represent the business levers fairly</h3><p>Rep visits, digital and email, market access, peer influence and HCP profile should be fairly represented next to prescribing history.</p></div>
    </div>
    <p class="callout">The second aim is why a simple “rank everything together” approach was not enough.</p>`);
  const c2 = aChapter('a-setup', '02', 'Common set-up', 'Every run used the same set-up.',
    `<dl class="spec">${ABL.setup.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>
    <div class="mcard noisebar"><h3>The noise bar</h3><p>500 “shadow” features, real features with their values shuffled, show how important a feature can look by chance. A feature counts as signal when it is <strong>above the noise bar</strong>: Strong or Moderate. <button class="linkbtn" data-ago="m-tiers">How shadows and tiers work</button></p></div>`);
  const c3 = aChapter('a-runs', '03', 'Five selection runs', `Each run answers a different question about which of the ${fmtInt(ABL.candidates)} candidates carry signal.`,
    `<div class="runs">${ABL.runs.map(r => `<div class="mcard run"><div class="run-h"><span class="run-n">${r.n}</span><h3>${esc(r.name)}</h3></div>
      <p class="run-q">${esc(r.question)}</p>
      <div class="run-m"><span>${fmtInt(r.features)} features</span></div>
      <div class="run-b"><span class="tr"><i style="width:${(r.above / maxAbove * 100).toFixed(1)}%"></i></span><b>${fmtInt(r.above)}</b></div>
      <span class="run-k">above the noise bar</span></div>`).join('')}</div>
    <div class="mgrid2" style="margin-top:14px">
      <div class="mcard"><h3>Runs 1 and 2: is the ranking robust?</h3><p>LightGBM and XGBoost share 54% of their top 2,000 features and have almost the same mix by category. For example, both select about 1,000 Claims features and about 320 Rx market features. Most differences are near-identical versions of the same information, or features too weak to tell apart from noise. The models agree on what kind of information matters.</p></div>
      <div class="mcard"><h3>Why runs 1 to 3 are not enough</h3><p>When all features compete together, claims-based features take about <strong>77%</strong> of total importance. Promotional and access features look weak next to them, even where they carry real signal.</p></div>
    </div>`);
  const ex = ABL.example;
  const hcpCard = e => { const up = e.mult >= 1;
    return `<div class="hcp"><div class="hcp-h"><span class="hcp-id">${esc(e.hcp)}</span><span class="hcp-p">${esc(e.profile)}</span></div>
      <dl><div><dt>Claims baseline</dt><dd>${e.base.toFixed(3)}</dd></div>
      <div class="s2"><dt>Non-claims multiplier</dt><dd class="${up ? 'up' : 'down'}">×${e.mult.toFixed(2)}</dd></div>
      <div class="s2"><dt>Final expected NBRx</dt><dd><b>${e.final.toFixed(3)}</b></dd></div>
      <div class="s2"><dt>Actual NBRx</dt><dd>${fmtInt(e.actual)}</dd></div></dl></div>`; };
  const sMax = Math.max(...ABL.survive.map(s => Math.max(s.without, s.ontop))) * 1.08;
  const dpRow = s => { const x = v => (v / sMax * 100).toFixed(2);
    const lo = Math.min(s.without, s.ontop), hi = Math.max(s.without, s.ontop);
    const cls = s.ratio >= 1.5 ? 'gain' : s.ratio >= 0.7 ? 'keep' : s.ratio >= 0.4 ? 'half' : 'lose';
    return `<div class="dp-r"><span class="dp-f">${esc(s.feature)}</span>
      <span class="dp-t"><i class="dp-l" style="left:${x(lo)}%; width:${(x(hi) - x(lo)).toFixed(2)}%"></i><i class="dp-a" style="left:${x(s.without)}%" title="Without claims: ${s.without}"></i><i class="dp-b" style="left:${x(s.ontop)}%" title="On top of claims: ${s.ontop}"></i></span>
      <span class="dp-v">${s.without.toFixed(3)} → <b>${s.ontop.toFixed(3)}</b></span><span class="dp-x ${cls}">×${s.ratio}</span><span class="dp-rd">${esc(s.reading)}</span></div>`; };
  const c4 = aChapter('a-two', '04', 'Two-stage incremental selection', 'The core of the method measures what promotion, market access, HCP profile and Veeva engagement add <strong>on top of</strong> claims. This gives a fair, conservative read of the business levers.',
    `<div class="mgrid2">
      <div class="mcard"><span class="tagline">Iteration 4</span><h3>The levers without claims</h3><p>The same model with every claims feature removed. It shows which levers carry signal when claims are not there to dominate.</p><p><span class="pk">Why it overstates the levers:</span>without claims, some features look strong partly because they stand in for prescribing volume. Reps call high writers more often, so call volume partly reflects “already a writer”.</p></div>
      <div class="mcard win"><span class="tagline">Iteration 5</span><h3>The levers on top of claims</h3><p><span class="pk">Step 1, claims baseline:</span>a model on claims features only predicts the expected NBRx from prescribing and patient history.</p><p><span class="pk">Step 2, non-claims adjustment:</span>a model on non-claims features starts from the Step 1 prediction, so it can only learn what claims did not already explain.</p></div>
    </div>
    <div class="formula2" aria-label="Final expected NBRx equals claims baseline times non-claims multiplier">
      <div class="f2b"><span>Step 1</span><b>Claims baseline</b></div><span class="f2o">×</span>
      <div class="f2b"><span>Step 2</span><b>Non-claims multiplier</b></div><span class="f2o">=</span>
      <div class="f2b on"><span>Result</span><b>Final expected NBRx</b></div>
    </div>
    <p class="callout"><strong>Safeguard.</strong> HCPs are split into 5 groups, and each group’s claims baseline comes from a model that never saw those HCPs. Step 2 therefore starts from a realistic baseline, not an over-fitted one, and still has real signal left to find.</p>
    <h3 class="msub">Worked example: three real HCPs</h3>
    <div class="seg ex-steps" role="group" aria-label="Worked example step"><button class="chip" data-exs="1" aria-pressed="false">Step 1: claims baseline</button><button class="chip" data-exs="2" aria-pressed="true">Step 2: apply the levers</button></div>
    <div class="hcps step2" id="a-hcps">${ex.map(hcpCard).join('')}</div>
    <ul class="pointers ex-notes">
      <li>Claims alone cannot tell B from C; their baselines are almost the same.</li>
      <li>The non-claims levers separate them. For B, the share of peer Kerendia writers in the same practice raises expected NBRx by about 63%, and peer writers at the practice HQ add about 28%. For C, weaker market access (MMIT access and Kerendia-preferred formulary share) lowers it.</li>
      <li>A barely moves, because claims already describe A well.</li>
    </ul>
    <p class="note">Small validation model.</p>
    <h3 class="msub">What survives once claims are known</h3>
    <div class="mpanel"><div class="dp-legend2"><span><i class="dp-a"></i>Importance without claims</span><span><i class="dp-b"></i>Importance on top of claims</span></div>
      <div class="dp">${ABL.survive.map(dpRow).join('')}</div>
      <p class="note">A feature that keeps its importance adds information claims do not have. A feature that loses most of it was mainly repeating prescribing history. Validation run.</p></div>
    <p class="callout"><strong>Why lever decisions are based on Iteration 5.</strong> Iteration 1 understates the levers and Iteration 4 overstates them. Iteration 5 answers the business question directly: given what claims already tell us about an HCP, how much do promotion, access and engagement change expected NBRx?</p>`);
  const c5 = aChapter('a-lift', '05', 'What the levers add', 'Adding the levers on top of claims finds clearly more new prescribers among non-writers (test months c25–c26).',
    `<div class="mpanel"><div class="mph"><b>Share of new prescribers found in the top … of non-writers</b></div>
      <div class="lift">${ABL.lift.map(l => `<div class="lift-r"><span class="lift-k">Top ${esc(l.top)}</span>
        <div class="lift-bars"><div class="pbar"><span>Claims only</span><span class="tr"><i style="width:${l.claims}%"></i></span><b>${nf1f.format(l.claims)}%</b></div>
        <div class="pbar win"><span>Claims + non-claims</span><span class="tr"><i style="width:${l.both}%"></i></span><b>${nf1f.format(l.both)}%</b></div></div>
        <span class="lift-d">+${nf1f.format(l.both - l.claims)} pts</span></div>`).join('')}</div>
      <p class="note">For existing writers the levers change almost nothing, because their prescribing history already says most.</p></div>
    <h3 class="msub">The strongest incremental levers</h3>
    <div class="levers">${['Recency and volume of rep visits (face-to-face calls)', 'Peer prescribing in the practice and building', 'Market access: formulary coverage, restrictions, access advantage versus competitors', 'HCP type (nurse practitioner or PA)', 'Veeva network breadth'].map(t => `<span class="lever">${esc(t)}</span>`).join('')}</div>
    <p class="mtext" style="margin-top:12px">The decision list holds <strong>73 non-claims features</strong>: the top 15 per group, keeping only those above the noise bar.</p>`);
  const maxT = Math.max(...L.map(l => l.total));
  const c6 = aChapter('a-lists', '06', 'Three candidate lists', 'Three lists were built, then trained and tested the same way.',
    `<div class="mpanel lists">${L.map((l, i) => `<div class="lst${i === 2 ? ' on' : ''}"><div class="lst-h"><b>${esc(l.name)}</b><span>${fmtInt(l.total)} features</span>${i === 2 ? '<span class="badge">Chosen</span>' : ''}</div>
      <div class="lst-bar" style="width:${(l.total / maxT * 100).toFixed(1)}%"><i class="cl" style="width:${(l.claims / l.total * 100).toFixed(2)}%">${fmtInt(l.claims)} claims</i><i class="nc">${fmtInt(l.non)} non-claims</i></div>
      <span class="lst-5 ${l.below5 ? 'bad' : 'ok'}">${l.below5 ? `${fmtInt(l.below5)} sub-categories below 5% selected` : 'Every sub-category at least 5% selected'}</span></div>`).join('')}</div>
    <div class="mgrid2" style="margin-top:14px">
      <div class="mcard"><h3>Baseline</h3><p>The top 2,000 features of Iteration 1, ranked purely by importance.</p>
        <h3 style="margin-top:12px">Claims side of the combos</h3><p>Every claims feature above the noise bar is kept, plus at least 5% of every claims sub-category. The rest is filled by Iteration 1 rank. Only the weakest, below-noise claims features make room.</p></div>
      <div class="mcard"><h3>Non-claims side of the combos</h3><p style="margin-bottom:10px">Features are taken in this order, so the added non-claims features come mainly from Iterations 5 and 4:</p>
        <ol class="steps">${['Iteration 5 above-noise', 'Iteration 4 above-noise', 'Iteration 1 above-noise', 'A 5% floor per sub-category', 'The rest by Iteration 5 rank'].map(s => `<li><b>${esc(s)}</b></li>`).join('')}</ol></div>
    </div>
    <p class="note" style="margin-top:10px">Race-related features are excluded from every list.</p>`);
  const c7 = aChapter('a-test', '07', 'A fair test of the three lists', '',
    `<div class="mgrid4">
      ${[['Identical settings', 'All three lists use the same model settings (Iteration 1 LightGBM settings).'], ['Training', 'Months c1–c24. The number of trees is set by early stopping on c23–c24, and the final model is trained on c1–c24.'],
         ['One check', 'On months c25–c26.'], ['Backtest', 'On two unseen months, c27 and c28. Existing writers and non-writers are ranked separately; the NBRx written by the top 5k, 10k, 15k and 20k HCPs are counted.']]
        .map(([h, t]) => `<div class="mcard"><h3>${h}</h3><p>${t}</p></div>`).join('')}
    </div>
    <div class="mnext"><button class="btn primary" data-agotab="backtest">See the backtesting results</button></div>`);
  const c8 = aChapter('a-bottom', '08', 'Bottom line and limits', '',
    `${DECISION}<div class="mgrid3">
      <div class="mcard"><h3>Representation</h3><p>Every sub-category has at least 5% of its features selected; the baseline leaves 8 sub-categories below 5%. Business levers (market access, promotion, Veeva Link) get far more room: 800 non-claims features against 314 in the baseline.</p></div>
      <div class="mcard"><h3>Performance</h3><p>NBRx capture in the top K is statistically the same as the baseline and the 1,800 list in both backtest months. Every difference is within normal month-to-month count noise.</p></div>
      <div class="mcard"><h3>Versus 1,800</h3><p>2,200 ranks just as well, and its forecast totals are closer to actual NBRx.</p></div>
    </div>
    <h3 class="msub">Limits to keep in mind</h3>
    <div class="mgrid3">
      <div class="mcard"><h3>Association, not causation</h3><p>Importance is association, not causation. Reps choose whom to call, so targeting bias remains; causal effects need uplift or experiment designs.</p></div>
      <div class="mcard"><h3>Conservative view of the levers</h3><p>The incremental view gives all shared signal to claims by design. Interactions between claims and levers are only partly captured.</p></div>
      <div class="mcard"><h3>New months, not new HCPs</h3><p>The test months are new months of HCPs seen in training, not new HCPs.</p></div>
    </div>`);
  $('view-ablation').innerHTML = `<div class="mt">${rail}<div class="mbody">${c1}${c2}${c3}${c4}${c5}${c6}${c7}${c8}</div></div>`;
  const root = $('view-ablation');
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const btns = [...root.querySelectorAll('[data-ach]')];
  const setCur = id => btns.forEach(b => b.setAttribute('aria-current', String(b.dataset.ach === id)));
  const secs = [...root.querySelectorAll('.mchap')];
  let lock = 0, ticking = false;
  const sync = () => {
    ticking = false;
    if (current !== 'ablation' || Date.now() < lock) return;
    let id = secs[0].id;
    secs.forEach(s => { if (s.getBoundingClientRect().top <= 140) id = s.id; });
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) id = secs[secs.length - 1].id;
    setCur(id);
  };
  btns.forEach(b => b.addEventListener('click', () => {
    setCur(b.dataset.ach); lock = Date.now() + 900;
    $(b.dataset.ach).scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'start'});
    setTimeout(sync, 950);
  }));
  window.addEventListener('scroll', () => { if (!ticking) { ticking = true; requestAnimationFrame(sync); } }, {passive: true});
  root.querySelectorAll('[data-exs]').forEach(b => b.addEventListener('click', () => {
    const s = b.dataset.exs; $('a-hcps').classList.toggle('step2', s === '2');
    root.querySelectorAll('[data-exs]').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.exs === s)));
  }));
  root.querySelectorAll('[data-ago]').forEach(b => b.addEventListener('click', () => { const id = b.dataset.ago; show('method'); requestAnimationFrame(() => { const el = $(id); if (el) el.scrollIntoView({block: 'start'}); }); }));
  root.querySelectorAll('[data-agotab]').forEach(b => b.addEventListener('click', () => show(b.dataset.agotab)));
}

/* ---------- Backtesting (from docs/02_backtesting_results.md) ---------- */
const bts = {month: BT.cells[0].month, group: BT.cells[0].group, measure: 'nbrx'};
const BT_MONTHS = [...new Set(BT.cells.map(c => c.month))], BT_GROUPS = [...new Set(BT.cells.map(c => c.group))];
const btCell = () => BT.cells.find(c => c.month === bts.month && c.group === bts.group);
function renderBacktestStatic(){
  const nw = BT.cells.find(c => c.month === BT_MONTHS[0] && c.group === 'Non-writers'), r20 = nw.rows[nw.rows.length - 1];
  $('bt-lede').innerHTML = `All three feature lists were trained with identical model settings on months c1–c24 and tested on two unseen months, ${BT_MONTHS.join(' and ')}. ` +
    `<strong>NBRx capture is statistically the same for all three lists</strong>, for existing writers and non-writers, at every K and in both months. For example, the top ${fmtInt(r20.k)} non-writers ranked by the 2,200 model wrote ${fmtInt(r20.nbrx[2])} NBRx in ${nw.month} (${fmtPct1(r20.nbrx[2] / nw.nbrx * 100)} of all non-writer NBRx), against ${fmtInt(r20.nbrx[0])} (${fmtPct1(r20.nbrx[0] / nw.nbrx * 100)}) for both the baseline and the 1,800 list.`;
  $('bt-dec').innerHTML = DECISION;
  const seg = (id, items, key, lab) => { $(id).innerHTML = `<span class="lbl">${lab}</span>` + items.map(([v, t]) => `<button class="chip" data-bk="${key}" data-bv="${esc(v)}" aria-pressed="${bts[key] === v}">${esc(t)}</button>`).join(''); };
  seg('bt-month', BT_MONTHS.map(m => [m, `Month ${m}`]), 'month', 'Backtest month');
  seg('bt-group', BT_GROUPS.map(g => [g, g]), 'group', 'HCPs');
  $('bt-legend').innerHTML = BT.lists.map((l, i) => `<span><i class="sw" style="background:${LIST_C[i]}"></i>${esc(l)}</span>`).join('');
  $('bt-cal-legend').innerHTML = $('bt-legend').innerHTML + '<span><i class="sw" style="background:none; border-left:2px dashed var(--ink-3); border-radius:0"></i>1.00 = forecast equals actual</span>';
  $('bt-gaps').innerHTML = `<table class="mini"><thead><tr><th>Group</th><th>Largest gap between lists (NBRx found)</th><th>Noise band (approx.)</th></tr></thead><tbody>` +
    BT.gaps.map(g => `<tr><td>${esc(g.group)}</td><td>${fmtInt(g.gap)} NBRx (${g.month}, top ${fmtInt(g.k)})</td><td>${fmtInt(g.lo)} to ${fmtInt(g.hi)} NBRx</td></tr>`).join('') + `</tbody></table>`;
  const head = `<tr><th class="l">Month</th><th class="l">Group</th>${BT.lists.map(l => `<th>${esc(l)}</th>`).join('')}</tr>`;
  $('bt-dev').innerHTML = `<table class="pivot bd btt"><thead><tr><th class="l"></th><th class="l"></th><th class="grp" colspan="3">Poisson deviance (lower is better)</th></tr>${head}</thead><tbody>` +
    BT.fit.map(f => `<tr><td class="l">${esc(f.month)}</td><td class="l">${esc(f.group)}</td>${f.dev.map(v => `<td>${v.toFixed(5)}</td>`).join('')}</tr>`).join('') + `</tbody></table>`;
  const lo = 0.75, hi = 1.12, x = v => ((v - lo) / (hi - lo) * 100).toFixed(2);
  $('bt-cal').innerHTML = `<div class="cal">${BT.fit.map(f => `<div class="cal-r"><span class="cal-k">${esc(f.month)} · ${esc(f.group)}</span><span class="cal-t"><i class="cal-one" style="left:${x(1)}%"></i>` +
    f.cal.map((v, i) => `<i class="cal-d" style="left:${x(v)}%; background:${LIST_C[i]}" title="${esc(BT.lists[i])}: ${v.toFixed(3)}"></i>`).join('') + `</span>
    <span class="cal-v">${f.cal.map((v, i) => `<span style="color:${i === 2 ? 'var(--ink)' : 'var(--ink-2)'}">${v.toFixed(3)}</span>`).join('')}</span></div>`).join('')}
    <div class="cal-ax"><span style="left:${x(0.8)}%">0.80</span><span style="left:${x(0.9)}%">0.90</span><span class="one" style="left:${x(1)}%">1.00</span><span style="left:${x(1.1)}%">1.10</span></div></div>`;
}
function renderBacktest(){
  const c = btCell(), key = bts.measure, tot = key === 'nbrx' ? c.nbrx : c.with;
  const mLab = key === 'nbrx' ? 'NBRx found' : c.withLabel;
  $('bt-measure').innerHTML = `<span class="lbl">Measure</span>` + [['nbrx', 'NBRx found'], ['with', c.withLabel]].map(([v, t]) => `<button class="chip" data-bk="measure" data-bv="${v}" aria-pressed="${bts.measure === v}">${esc(t)}</button>`).join('');
  $('bt-month').querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.bv === bts.month)));
  $('bt-group').querySelectorAll('.chip').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.bv === bts.group)));
  $('bt-tot').innerHTML = `<b>${esc(c.group)}, month ${esc(c.month)}:</b> ${fmtInt(c.hcps)} HCPs; ${fmtInt(c.nbrx)} NBRx; ${fmtInt(c.with)} ${c.group === 'Non-writers' ? 'new writers' : 'HCPs with NBRx'}. Percentages are shares of the group’s total that month.`;
  $('bt-cap-h').textContent = `${mLab} in the top K HCPs`;
  $('bt-gap-h').textContent = `Gap from the baseline, against the noise band`;
  // capture chart (grouped bars, % of group total)
  const el = $('bt-cap'), W = Math.max(320, el.clientWidth), H = W < 600 ? 250 : 290, Lm = 44, R = 10, T = 26, B = 40, iw = W - Lm - R, ih = H - T - B;
  const vals = c.rows.map(r => r[key].map(v => v / tot * 100)), top = Math.min(100, Math.ceil(Math.max(...vals.flat()) / 10) * 10 + 5);
  const y = v => T + ih - v / top * ih, gw = iw / c.rows.length, bw = Math.min(38, gw / 4.2), narrow = W < 480;
  const kLab = k => narrow ? `${k / 1000}k` : `Top ${fmtInt(k)}`;
  let s = '';
  for (let v = 0; v <= top; v += top > 60 ? 20 : 10) s += `<line x1="${Lm}" x2="${Lm + iw}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line-2)"/><text x="${Lm - 8}" y="${y(v) + 4}" text-anchor="end" font-size="11.5" fill="var(--ink-3)" font-family="var(--cond)">${v}%</text>`;
  c.rows.forEach((r, i) => {
    const cx = Lm + gw * i + gw / 2;
    vals[i].forEach((v, j) => { const x0 = cx + (j - 1.5) * bw + j * 2;
      s += `<rect x="${x0}" y="${y(v)}" width="${bw}" height="${T + ih - y(v)}" rx="2" fill="${LIST_C[j]}"><title>${esc(BT.lists[j])}: ${fmtInt(r[key][j])} (${nf1f.format(v)}%)</title></rect>`;
      if (!narrow) s += `<text x="${x0 + bw / 2}" y="${y(v) - 5}" text-anchor="middle" font-size="${W < 600 ? 9.5 : 11}" fill="var(--ink-2)" font-family="var(--cond)">${nf1f.format(v)}</text>`; });
    s += `<text x="${cx}" y="${T + ih + 18}" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">${kLab(r.k)}</text>`;
  });
  el.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="${esc(mLab)} in the top K for the three lists">${s}</svg>`;
  // gap chart: each list minus baseline, with the noise band of ±2·sqrt(baseline count)
  const g = $('bt-gap'), GW = Math.max(320, g.clientWidth), GH = W < 600 ? 230 : 250, gl = 52, gt = 18, gb = 40, giw = GW - gl - R, gih = GH - gt - gb;
  const bands = c.rows.map(r => 2 * Math.sqrt(r[key][0])), gm = Math.ceil(Math.max(...bands) * 1.15 / 10) * 10;
  const gy = v => gt + gih / 2 - v / gm * gih / 2, ggw = giw / c.rows.length;
  let q = `<line x1="${gl}" x2="${gl + giw}" y1="${gy(0)}" y2="${gy(0)}" stroke="var(--ink-3)"/>`;
  [-gm, -gm / 2, gm / 2, gm].forEach(v => { q += `<line x1="${gl}" x2="${gl + giw}" y1="${gy(v)}" y2="${gy(v)}" stroke="var(--line-2)"/><text x="${gl - 8}" y="${gy(v) + 4}" text-anchor="end" font-size="11.5" fill="var(--ink-3)" font-family="var(--cond)">${v > 0 ? '+' : ''}${fmtInt(v)}</text>`; });
  q += `<text x="${gl - 8}" y="${gy(0) + 4}" text-anchor="end" font-size="11.5" fill="var(--ink-3)" font-family="var(--cond)">0</text>`;
  c.rows.forEach((r, i) => {
    const cx = gl + ggw * i + ggw / 2, b = bands[i], bw2 = Math.min(90, ggw * 0.7);
    q += `<rect x="${cx - bw2 / 2}" y="${gy(b)}" width="${bw2}" height="${gy(-b) - gy(b)}" rx="3" fill="var(--w-soft)" opacity=".85"><title>Noise band: ±${fmtInt(b)}</title></rect>`;
    [1, 2].forEach(j => { const d = r[key][j] - r[key][0], dx = cx + (j === 1 ? -bw2 / 5 : bw2 / 5);
      q += `<circle cx="${dx}" cy="${gy(d)}" r="6" fill="${LIST_C[j]}" stroke="var(--surface)" stroke-width="1.5"><title>${esc(BT.lists[j])} vs baseline: ${d > 0 ? '+' : ''}${fmtInt(d)}</title></circle>`; });
    q += `<text x="${cx}" y="${gt + gih + 18}" text-anchor="middle" font-size="12" fill="var(--ink-2)" font-family="var(--cond)">${GW < 480 ? `${r.k / 1000}k` : `Top ${fmtInt(r.k)}`}</text>`;
  });
  g.innerHTML = `<svg viewBox="0 0 ${GW} ${GH}" width="${GW}" height="${GH}" role="img" aria-label="Gap of each list from the baseline, inside the noise band">${q}</svg>`;
  // table
  $('bt-table').innerHTML = `<table class="pivot bd btt"><thead><tr><th class="l">Top K</th>${BT.lists.map((l, i) => `<th><i class="sw" style="background:${LIST_C[i]}"></i>${esc(l)}</th>`).join('')}<th data-tip="About 2 × the square root of the baseline count. A difference smaller than this cannot be told apart from chance." tabindex="0">Noise band (±)</th></tr></thead><tbody>` +
    c.rows.map((r, i) => `<tr><td class="l">${fmtInt(r.k)}</td>${r[key].map(v => `<td>${fmtInt(v)} <span class="muted-i">(${nf1f.format(v / tot * 100)}%)</span></td>`).join('')}<td>${fmtInt(bands[i])}</td></tr>`).join('') + `</tbody></table>`;
}
$('view-backtest').addEventListener('click', e => {
  const b = e.target.closest('[data-bk]'); if (!b) return;
  bts[b.dataset.bk] = b.dataset.bv; renderBacktest();
});
window.addEventListener('resize', () => { if (current === 'backtest') renderBacktest(); });

/* ---------- Full screen ---------- */
const FS_ICON = {on: '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>',
  off: '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"><path d="M6 2v4H2M10 2v4h4M14 10h-4v4M2 10h4v4" fill="none" stroke="currentColor" stroke-width="1.7"/></svg>'};
const fsRoot = document.documentElement;
const fsCan = () => !!((fsRoot.requestFullscreen || fsRoot.webkitRequestFullscreen) && (document.fullscreenEnabled || document.webkitFullscreenEnabled));
const isFs = () => !!(document.fullscreenElement || document.webkitFullscreenElement);
let presenting = false;
function fsSync(){
  const on = isFs() || presenting;
  document.body.classList.toggle('present', on);
  const b = $('fs-btn');
  b.innerHTML = (on ? FS_ICON.off : FS_ICON.on) + `<span>${on ? 'Exit full screen' : 'Full screen'}</span>`;
  b.setAttribute('aria-pressed', String(on)); b.title = on ? 'Exit full screen (Esc)' : 'Full screen (F)';
  requestAnimationFrame(() => { if (current === 'overview') drawCurve(); });
}
async function fsToggle(){
  if (isFs()) { try { await (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch (e) {} return; }
  if (presenting) { presenting = false; fsSync(); return; }
  if (fsCan()) {
    try { await (fsRoot.requestFullscreen ? fsRoot.requestFullscreen() : fsRoot.webkitRequestFullscreen()); return; } catch (e) {}
  }
  presenting = true; fsSync();
}
$('fs-btn').addEventListener('click', fsToggle);
['fullscreenchange', 'webkitfullscreenchange'].forEach(ev => document.addEventListener(ev, () => { presenting = false; fsSync(); }));
document.addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const el = e.target, typing = el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
  if ((e.key === 'f' || e.key === 'F') && !typing) { e.preventDefault(); fsToggle(); }
  else if (e.key === 'Escape' && presenting && !isFs()) { presenting = false; fsSync(); }
});
fsSync();

/* ---------- Definitions ---------- */
$('defs').innerHTML = [
  ['SHAP share', DEF.shap + ` The combo model uses only these ${fmtInt(ROWS.length)} features, so together they account for ${fmtPct1(tot.all)}.`],
  ['Tier', DEF.tier],
  ['Valid rows', DEF.valid],
  ['Coverage', DEF.cov + ` Cohort sizes: C25 has ${fmtInt(U.c25w)} writers and ${fmtInt(U.c25n)} non-writers; C26 has ${fmtInt(U.c26w)} writers and ${fmtInt(U.c26n)} non-writers.`],
  ['Fill share', DEF.fill],
  ['Top-value share', DEF.top],
  ['Total features', DEF.inv + ` The inventory has ${fmtInt(INV_TOTAL)} features: the 17k feature inventory, excluding two ID and date columns, plus the step-2 features built for the NBA 3.1 candidate pool after it.`],
  ['Claims and non-claims', `Claims features are those in Claims, Rx market and Patient events; all other features are non-claims.`],
  ['Conversion rate', DEF.conv],
  ['Status vs NBA 3.0', DEF.status30],
  ['Same feature', DEF.same],
  ['Same signal', DEF.sig],
  ['Related cut', DEF.rel],
  ['Signal group', DEF.sgroup],
  ['NBA 3.0 SHAP share', DEF.share30],
  
].map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('');

/* ---------- Init ---------- */
renderOvControls();
renderOverviewStatic();
renderPivotTiers(); renderPivot();
renderMethod();
renderAblation();
renderBacktestStatic();
renderCmp();
show(location.hash.slice(1) || 'method', {keepScroll: true});
})();
