(function(){
'use strict';
const U = D.universe, CATS = D.cats, SUBS = D.subs, TIERS = D.tiers;

/* ---------- Definitions (single source for tooltips and footer) ---------- */
const DEF = {
  shap: 'Each feature’s mean absolute SHAP value as a share of the total across all model features.',
  tier: 'Strong: clearly above the best noise feature in both c25 and c26. Moderate: reliably above almost all noise. Weak: important for a very small population of HCPs. See the Methodology tab for the rules.',
  valid: 'HCPs whose value is neither null nor a sentinel code (such as 99 or 999). Mean and median are computed on these rows.',
  cov: 'Valid rows as a share of all writers or non-writers in the cohort.',
  fill: 'Share of HCPs with a value other than the default or fill value. Computed on training cohorts C1–C24.',
  top: 'Share of HCPs at the single most common value. Computed on training cohorts C1–C24.',
  rank: 'Rank by mean absolute SHAP value across all cohorts.',
  conv: 'Selected features ÷ total features in the 17k inventory, for this category or sub-category.',
  inv: 'Features in the full feature inventory before selection, counted by the same categories and sub-categories as the selected features.',
  full: 'Features with no sentinel exclusions: every writer and non-writer in C25 and C26 has a valid value.',
  /*@internal-start*/
  grpA: 'NBA 3.0 model features with a counterpart in the NBA 3.1 Top 2,000: the same name, a renamed or rebuilt version, a close substitute, a nearby time window, or an MMIT substitute for a DRG payer feature.',
  grpB: 'Top 2,000 features that are not the counterpart of any NBA 3.0 model feature.',
  grpC: 'NBA 3.0 model features with no counterpart in the NBA 3.1 Top 2,000.',
  match: 'Groups are based on feature names and business definitions only; feature values were not compared.',
  sib: 'Another time window of a concept that carried forward from NBA 3.0. For example, the 12-month version of a feature whose 6-month version has an NBA 3.0 counterpart.',
  newshare: 'Net-new features’ share of the SHAP carried by the Top 2,000 features in this row.',
  share30: 'NBA 3.0 SHAP shares come from the NBA 3.0 model, where its 752 features add up to 100%. They are not comparable with NBA 3.1 SHAP shares, which come from a different model and sample.',
  rank30: 'Rank in the NBA 3.0 model by SHAP importance (1 to 752).',
  r0: 'A feature with this name, or a renamed or close-substitute version of it, exists among the NBA 3.1 candidates but ranked below 2,000.',
  r1: 'No NBA 3.1 feature in the Top 2,000 measures the same business concept.',
  r2: 'NBA 3.1 has the concept, but no Top 2,000 feature uses a time window or measure close to this one (windows at most 4 times apart, such as 1 and 3 months or 6 and 12 months).',
  r3: 'The drug in this feature is not in the NBA 3.1 event lists.'
  /*@internal-end*/
};

/* ---------- Rows ---------- */
const ROWS = D.rows.map(a => {
  const s = SUBS[a[3]];
  const o = {rank:a[0], rankAll:a[1], feature:a[2], sub:a[3], cat:s.cat, tier:a[4], prod:a[5], ind:a[6], tac:a[7],
    shap:a[8], pct:a[9], shap25:a[10], pct25:a[11], shap26:a[12], pct26:a[13], def:a[14], logic:a[15],
    w25:{mean:a[16], med:a[17], n:a[18]}, n25:{mean:a[19], med:a[20], n:a[21]},
    w26:{mean:a[22], med:a[23], n:a[24]}, n26:{mean:a[25], med:a[26], n:a[27]},
    wFill:a[28], wTop:a[29], nFill:a[30], nTop:a[31]/*@internal-start*/, grpB:a[32] === 1, theme:a[33], sib:a[34] === 1/*@internal-end*/};
  o.cov = {w25:o.w25.n/U.c25w, n25:o.n25.n/U.c25n, w26:o.w26.n/U.c26w, n26:o.n26.n/U.c26n};
  o.minCov = Math.min(o.cov.w25, o.cov.n25, o.cov.w26, o.cov.n26);
  o.full = o.w25.n === U.c25w && o.n25.n === U.c25n && o.w26.n === U.c26w && o.n26.n === U.c26n;
  o.hay = (o.feature + ' ' + o.feature.replace(/_/g, ' ') + ' ' + o.def).toLowerCase();
  return o;
}).sort((a,b) => a.rank - b.rank);
const BYRANK = new Map(ROWS.map(r => [r.rank, r]));
const NA_TAC = D.tac.findIndex(t => /^N\/A/.test(t));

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
  return (Math.abs(v) >= 0.1 ? nf2.format(v) : nfs3.format(v)) + '%';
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
const VIEWS = ['method','overview','pivot','explorer',/*@internal-start*/'netnew','legacy',/*@internal-end*/'table'];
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
  /*@internal-start*/if (v === 'netnew') renderNB();
  if (v === 'legacy') renderLC();/*@internal-end*/
  if (!(opts && opts.keepScroll)) window.scrollTo(0, 0);
}
document.querySelectorAll('.tab').forEach(t => t.addEventListener('click', () => show(t.dataset.view)));
window.addEventListener('hashchange', () => { const v = location.hash.slice(1); if (v !== current) show(v); });

/* ---------- Overview ---------- */
const tot = {all: sum(ROWS, r => r.pct), c25: sum(ROWS, r => r.pct25), c26: sum(ROWS, r => r.pct26)};
const cum = []; { let c = 0; ROWS.forEach(r => { c += r.pct; cum.push(c); }); }
const cumAt = n => cum[Math.min(n, cum.length) - 1];
const INV_TOTAL = D.invTotal;
const invCat = i => sum(SUBS.filter(s => s.cat === i), s => s.inv);
function fmtConv(n, inv){ if (!inv) return '–'; const p = n / inv * 100; if (!p) return '0%'; return (p < 1 ? nf2.format(p) : nf1f.format(p)) + '%'; }
const SEL_CATS = CATS.map((_, i) => i).filter(i => ROWS.some(r => r.cat === i));
const SEL_SUBS = new Set(ROWS.map(r => r.sub));
const catAgg = CATS.map((name, i) => {
  const rs = ROWS.filter(r => r.cat === i);
  return {i, name, n: rs.length, all: sum(rs, r => r.pct), c25: sum(rs, r => r.pct25), c26: sum(rs, r => r.pct26), subs: SUBS.filter(s => s.cat === i).length};
});
const tierAgg = TIERS.map((name, i) => { const rs = ROWS.filter(r => r.tier === i); return {i, name, n: rs.length, pct: sum(rs, r => r.pct)}; });

function renderOverviewStatic(){
  const same = fmtPct1(tot.all) === fmtPct1(tot.c25) && fmtPct1(tot.all) === fmtPct1(tot.c26);
  const strong = tierAgg[0];
  const selSubs = SUBS.filter((s, i) => SEL_SUBS.has(i));
  const views = new Set(selSubs.map(s => s.view)).size;
  const subNames = new Set(selSubs.map(s => s.name)).size;
  $('ov-lede').innerHTML =
    `The ${fmtInt(ROWS.length)} features were selected from an inventory of ${fmtInt(INV_TOTAL)}, a conversion rate of <strong>${fmtConv(ROWS.length, INV_TOTAL)}</strong>. They account for <strong>${fmtPct1(tot.all)}</strong> of the model’s total SHAP importance` +
    (same ? `, and the same share in C25 and C26 individually. ` : ` (C25 ${fmtPct1(tot.c25)}, C26 ${fmtPct1(tot.c26)}). `) +
    `Importance is concentrated: the top 100 features carry <strong>${fmtPct1(cumAt(100))}</strong>, and the ${fmtInt(strong.n)} Strong-tier features carry ${fmtPct1(strong.pct)}. ` +
    `They come from ${SEL_CATS.length} categories, ${subNames} sub-categories and ${views} feature views.`;

  // cohort agreement note
  let maxCatDiff = 0; catAgg.forEach(c => { maxCatDiff = Math.max(maxCatDiff, Math.abs(c.c25 - c.c26)); });
  $('ov-curve-note').textContent = `Rank on a log scale. Curve shown for all cohorts; C25 and C26 category shares differ by at most ${nf2.format(maxCatDiff)} percentage points.`;

  renderOvCats();

  // tiers
  const nTot = ROWS.length;
  const seg = (w, cls, label) => `<i class="${cls}" style="width:${w.toFixed(3)}%" title="${esc(label)}">${w >= 9 ? esc(label.split(': ')[1]) : ''}</i>`;
  let th = `<div class="tierbars"><span class="k">Features</span><div class="stack">` +
    tierAgg.map(t => seg(t.n / nTot * 100, 's' + t.i, `${t.name}: ${fmtPct1(t.n / nTot * 100)}`)).join('') +
    `</div><span class="k">SHAP share</span><div class="stack">` +
    tierAgg.map(t => seg(t.pct, 's' + t.i, `${t.name}: ${fmtPct1(t.pct)}`)).join('') +
    `<i style="flex:1" title="Outside the top 2,000: ${fmtPct1(100 - tot.all)}"></i></div></div>`;
  th += `<table class="mini"><thead><tr><th>Tier</th><th>Features</th><th>Share of features</th><th${tipAttr('shap')}>SHAP share</th></tr></thead><tbody>` +
    tierAgg.map(t => `<tr><td><span class="sw" style="background:var(--t${t.i})"></span>${esc(t.name)}</td><td>${fmtInt(t.n)}</td><td>${fmtPct1(t.n / nTot * 100)}</td><td>${fmtPct(t.pct)}</td></tr>`).join('') +
    `<tr><td><span class="sw" style="background:var(--rest); border:1px solid var(--line)"></span>Outside the top 2,000</td><td>–</td><td>–</td><td>${fmtPct(100 - tot.all)}</td></tr>` +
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

const TOPNS = [10, 50, 100, 500, 1000, 1500, ROWS.length];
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
  const T = {n: sel.length, all: sum(sel, r => r.pct), c25: sum(sel, r => r.pct25), c26: sum(sel, r => r.pct26)};
  const rows = CATS.map((name, i) => { const rs = sel.filter(r => r.cat === i); return {i, name, n: rs.length, all: sum(rs, r => r.pct), c25: sum(rs, r => r.pct25), c26: sum(rs, r => r.pct26)}; });
  rows.sort((x, y) => (y.n > 0) - (x.n > 0) || y.all - x.all || x.i - y.i);
  const val = (c, k) => ov.within ? (T[k] ? c[k] / T[k] * 100 : 0) : c[k];
  const maxAll = Math.max(1e-9, ...rows.map(c => c.all));
  const nLab = all ? `all ${fmtInt(N)}` : `top ${fmtInt(N)}`;
  $('ov-cats-note').textContent = (ov.within
      ? `Shares are of the SHAP carried by the ${nLab} features, so each column adds up to 100%. `
      : `${all ? 'All' : 'The top'} ${fmtInt(N)} features together carry ${fmtPct1(T.all)} of total SHAP. `) +
    `Select a category to open ${all ? 'it' : `its top ${fmtInt(N)} features`} in the feature explorer.`;
  let h = `<div class="hd"><span class="l">Category</span><span class="l bar-col">All cohorts</span><span>All</span><span class="cc">C25</span><span class="cc">C26</span><span class="xn">Selected</span><span class="xt"${tipAttr('inv')}>Total features</span><span${tipAttr('conv')}>Conversion rate</span></div>`;
  rows.forEach(c => { c.inv = invCat(c.i); });
  rows.forEach(c => {
    if (!c.n) {
      h += `<div class="ov-row none"><div class="nm"><i class="dot" style="--dc:var(--c${c.i})"></i>${esc(c.name)}</div><div class="bar-col"></div>
        <div class="num">–</div><div class="num cc">–</div><div class="num cc">–</div><div class="num xn">0</div><div class="num xt">${fmtInt(c.inv)}</div><div class="num">${fmtConv(0, c.inv)}</div></div>`;
      return;
    }
    h += `<div class="ov-row" data-cat="${c.i}" role="button" tabindex="0" aria-label="Open ${esc(c.name)} in the feature explorer">
      <div class="nm"><i class="dot" style="--dc:var(--c${c.i})"></i>${esc(c.name)}</div>
      <div class="bar-col"><div class="hbar" style="--dc:var(--c${c.i})"><i style="width:${(c.all / maxAll * 100).toFixed(2)}%"></i></div></div>
      <div class="num"><strong>${fmtPct(val(c, 'all'))}</strong></div><div class="num cc">${fmtPct(val(c, 'c25'))}</div><div class="num cc">${fmtPct(val(c, 'c26'))}</div>
      <div class="num xn">${fmtInt(c.n)}</div><div class="num muted xt">${fmtInt(c.inv)}</div><div class="num"><strong>${fmtConv(c.n, c.inv)}</strong></div></div>`;
  });
  h += `<div class="ov-row total"><div class="nm">${all ? 'All ' + fmtInt(N) : 'Top ' + fmtInt(N)} total</div><div class="bar-col"></div>
    <div class="num">${ov.within ? '100%' : fmtPct(T.all)}</div><div class="num cc">${ov.within ? '100%' : fmtPct(T.c25)}</div><div class="num cc">${ov.within ? '100%' : fmtPct(T.c26)}</div><div class="num xn">${fmtInt(T.n)}</div><div class="num xt">${fmtInt(INV_TOTAL)}</div><div class="num">${fmtConv(T.n, INV_TOTAL)}</div></div>`;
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
  const subAgg = SUBS.map((s, i) => ({i, cat: s.cat, name: s.name, inv: s.inv, n: 0, all: 0, c25: 0, c26: 0}));
  rs.forEach(r => { const a = subAgg[r.sub]; a.n++; a.all += r.pct; a.c25 += r.pct25; a.c26 += r.pct26; });
  subAgg.forEach(s => { s.conv = s.inv ? s.n / s.inv : 0; });
  const cats = CATS.map((name, i) => {
    const subs = subAgg.filter(s => s.cat === i && s.inv > 0);
    const c = {i, name, subs, n: sum(subs, s => s.n), inv: sum(subs, s => s.inv), all: sum(subs, s => s.all), c25: sum(subs, s => s.c25), c26: sum(subs, s => s.c26)};
    c.conv = c.inv ? c.n / c.inv : 0; return c;
  }).filter(c => c.inv > 0);
  const {key, dir} = pv.sort;
  const cmp = (a, b) => key === 'name' ? dir * a.name.localeCompare(b.name) : dir * (a[key] - b[key]);
  cats.sort(cmp); cats.forEach(c => c.subs.sort(cmp));
  const maxV = Math.max(0.0001, ...cats.map(c => c.all));
  const sb = (k, label) => `<button class="sortbtn" data-k="${k}" data-dir="${key === k ? dir : 0}">${label}</button>`;
  const caret = `<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M4 2l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>`;
  let h = `<thead><tr><th class="l"></th><th class="grp" colspan="4">Features</th><th class="grp" colspan="3" data-tip="${esc(DEF.shap)}" tabindex="0">Share of total SHAP</th><th></th></tr>
    <tr><th class="l">${sb('name', 'Category / sub-category')}</th><th>${sb('n', 'Selected')}</th><th data-tip="${esc(DEF.inv)}" tabindex="0">${sb('inv', 'Total features')}</th><th data-tip="${esc(DEF.conv)}" tabindex="0">${sb('conv', 'Conversion rate')}</th><th>% of ${fmtInt(ROWS.length)}</th>
    <th class="l">${sb('all', 'All cohorts')}</th><th>${sb('c25', 'C25')}</th><th>${sb('c26', 'C26')}</th><th></th></tr></thead><tbody>`;
  cats.forEach(c => {
    const open = pv.open.has(c.i);
    h += `<tr class="cat${c.n ? '' : ' zero'}" style="--dc:var(--c${c.i})"><td class="l"><div class="cl"><button class="caret" data-c="${c.i}" aria-expanded="${open}" aria-label="${open ? 'Collapse' : 'Expand'} ${esc(c.name)}">${caret}</button><i class="dot"></i>${esc(c.name)}<span class="subcount">${c.subs.length} sub-categor${c.subs.length === 1 ? 'y' : 'ies'}</span></div></td>
      <td>${fmtInt(c.n)}</td><td>${fmtInt(c.inv)}</td><td>${fmtConv(c.n, c.inv)}</td><td>${c.n ? fmtPct1(c.n / ROWS.length * 100) : '–'}</td>
      <td class="l barcell"><div class="bc"><span class="val">${c.n ? fmtPct(c.all) : '–'}</span><span class="trk"><i style="width:${(c.all / maxV * 100).toFixed(2)}%"></i></span></div></td>
      <td>${c.n ? fmtPct(c.c25) : '–'}</td><td>${c.n ? fmtPct(c.c26) : '–'}</td><td>${c.n ? `<button class="linkbtn explore-link" data-cat="${c.i}">Explore</button>` : ''}</td></tr>`;
    if (open) c.subs.forEach(s => {
      h += `<tr class="sub${s.n ? '' : ' zero'}"><td class="l">${esc(s.name)}</td><td>${fmtInt(s.n)}</td><td>${fmtInt(s.inv)}</td><td>${fmtConv(s.n, s.inv)}</td><td>${s.n ? fmtPct1(s.n / ROWS.length * 100) : '–'}</td>
        <td class="l barcell"><div class="bc"><span class="val">${s.n ? fmtPct(s.all) : '–'}</span><span class="trk"><i style="width:${(s.all / maxV * 100).toFixed(2)}%"></i></span></div></td>
        <td>${s.n ? fmtPct(s.c25) : '–'}</td><td>${s.n ? fmtPct(s.c26) : '–'}</td><td>${s.n ? `<button class="linkbtn explore-link" data-cat="${c.i}" data-sub="${s.i}">Explore</button>` : ''}</td></tr>`;
    });
  });
  const T = {n: sum(cats, c => c.n), all: sum(cats, c => c.all), c25: sum(cats, c => c.c25), c26: sum(cats, c => c.c26)};
  h += `</tbody><tfoot><tr><td class="l">${pv.tiers.size ? 'Total, selected tiers' : 'Total'}</td><td>${fmtInt(T.n)}</td><td>${fmtInt(INV_TOTAL)}</td><td>${fmtConv(T.n, INV_TOTAL)}</td><td>${fmtPct1(T.n / ROWS.length * 100)}</td><td class="l"><div class="bc"><span class="val">${fmtPct(T.all)}</span><span class="trk"></span></div></td><td>${fmtPct(T.c25)}</td><td>${fmtPct(T.c26)}</td><td></td></tr></tfoot>`;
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
const ex = {cat: -1, sub: -1, q: '', sort: 'rank', prod: -1, ind: -1, tac: -1, topN: null, limit: PAGE, more: {prod: false, ind: false, tac: false}, focus: null};
const inTop = r => ex.topN == null || r.rank <= ex.topN;
const FACETS = [{k: 'prod', label: 'Product market', vals: D.prod}, {k: 'ind', label: 'Target indication', vals: D.ind}, {k: 'tac', label: 'Channel / tactic', vals: D.tac}];
function openExplorer(o){
  Object.assign(ex, {cat: -1, sub: -1, q: '', prod: -1, ind: -1, tac: -1, topN: null, limit: PAGE, focus: null, more: {prod: false, ind: false, tac: false}}, o);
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
$('ex-cat').addEventListener('change', e => { Object.assign(ex, {cat: +e.target.value, sub: -1, prod: -1, ind: -1, tac: -1, limit: PAGE, focus: null}); renderExplorer(); });
$('ex-sub').addEventListener('change', e => { Object.assign(ex, {sub: +e.target.value, prod: -1, ind: -1, tac: -1, limit: PAGE, focus: null}); renderExplorer(); });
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
    <div class="s"><div class="k"${tipAttr('shap')}>Share of total SHAP</div><div class="v">${fmtPct(sum(rs, r => r.pct))} <small>all cohorts</small></div></div>
    <div class="s"><div class="k">C25</div><div class="v">${fmtPct(sum(rs, r => r.pct25))}</div></div>
    <div class="s"><div class="k">C26</div><div class="v">${fmtPct(sum(rs, r => r.pct26))}</div></div>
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
      <div class="lin-node lin-view"><div class="lin-k">Feature view</div><code>${esc(s.view)}</code></div>
      <div class="lin-arrow">${arrow}</div>
      <div class="lin-node lin-sub"><div class="lin-k">Sub-category</div><div class="lin-name">${esc(s.name)}</div><div class="lin-meta">${esc(CATS[s.cat])}</div></div>
    </div>` + summaryHTML(scope, s.inv);
  } else if (ex.cat >= 0) {
    h += `<h2 style="font-size:17px; margin-bottom:12px; display:flex; align-items:center"><i class="dot" style="--dc:var(--c${ex.cat})"></i>${esc(CATS[ex.cat])}</h2>` + summaryHTML(scope, invCat(ex.cat));
    const subs = SUBS.map((s, i) => ({i, s, rs: ROWS.filter(r => r.sub === i && inTop(r))})).filter(o => o.s.cat === ex.cat && o.s.inv > 0)
      .sort((a, b) => (b.rs.length > 0) - (a.rs.length > 0) || sum(b.rs, r => r.pct) - sum(a.rs, r => r.pct) || b.s.inv - a.s.inv);
    h += `<div class="sublist"><div class="hd"><span>Sub-category</span><span class="vw">Feature view</span><span class="num">Selected</span><span class="num tt"${tipAttr('inv')}>Total features</span><span class="num"${tipAttr('conv')}>Conversion rate</span><span class="num">SHAP share</span></div>` +
      subs.map(o => { const n = o.rs.length, live = n > 0;
        return `<div class="r${live ? '' : ' none'}" ${live ? `data-sub="${o.i}" role="button" tabindex="0" aria-label="Open ${esc(o.s.name)}"` : ''}><span class="nm">${esc(o.s.name)}</span><span class="vw"><code>${esc(o.s.view)}</code></span><span class="num">${fmtInt(n)}</span><span class="num tt">${fmtInt(o.s.inv)}</span><span class="num">${fmtConv(n, o.s.inv)}</span><span class="num">${live ? fmtPct(sum(o.rs, r => r.pct)) : '–'}</span></div>`; }).join('') + `</div>`;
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
    const go = () => { Object.assign(ex, {sub: +r.dataset.sub, prod: -1, ind: -1, tac: -1, limit: PAGE}); renderExplorer(); };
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
      <span class="fc-shap"><span${tipAttr('shap')}>SHAP share</span><span>All <b>${fmtPct(r.pct)}</b></span><span>C25 <b>${fmtPct(r.pct25)}</b></span><span>C26 <b>${fmtPct(r.pct26)}</b></span></span>
    </div>
    <div class="fc-body">
      <ul class="pointers">
        /*@internal-start*/${opt.theme ? `<li><span class="pk">Type:</span><span class="pv"${r.sib ? tipAttr('sib') : ''}>${esc(TYPES[typeOf(r)])}</span></li><li><span class="pk">Theme:</span><span class="pv">${esc(THEMES[r.theme])}</span></li>` : ''}/*@internal-end*/
        <li><span class="pk">Product market:</span><span class="pv">${esc(D.prod[r.prod])}</span></li>
        <li><span class="pk">Target indication:</span><span class="pv">${esc(D.ind[r.ind])}</span></li>
        <li><span class="pk">Channel / tactic:</span><span class="pv${r.tac === NA_TAC ? ' na' : ''}">${esc(tac)}</span></li>
        <li><span class="pk">Business definition:</span><span class="pv">${rich(r.def)}</span></li>
        <li><span class="pk">Business logic:</span><span class="pv logic">${rich(r.logic)}</span></li>
        ${showSrc ? `<li><span class="pk">Source:</span><code>${esc(s.view)}</code><span class="src-t">${tables(s.tables).map(esc).join('; ')}</span></li>` : ''}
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
    (ex.q || ex.prod >= 0 || ex.ind >= 0 || ex.tac >= 0 || ex.topN != null ? `<button class="linkbtn" id="ex-clear">Clear search and filters</button>` : '') : '';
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
  ['ex-clear', 'ex-clear2'].forEach(id => { const b = $(id); if (b) b.addEventListener('click', () => { Object.assign(ex, {q: '', prod: -1, ind: -1, tac: -1, topN: null, limit: PAGE, focus: null}); $('ex-q').value = ''; renderExplorer(); }); });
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
  {id: 'pct', label: 'SHAP share, all', g: 'shap', num: true, get: r => r.pct, fmt: fmtPct, first: true},
  {id: 'pct25', label: 'SHAP share, C25', g: 'shap', num: true, get: r => r.pct25, fmt: fmtPct},
  {id: 'pct26', label: 'SHAP share, C26', g: 'shap', num: true, get: r => r.pct26, fmt: fmtPct},
  {id: 'shap', label: 'Mean |SHAP|, all', g: 'shap', num: true, hidden: true, get: r => r.shap, fmt: v => nfs4.format(v)},
  {id: 'shap25', label: 'Mean |SHAP|, C25', g: 'shap', num: true, hidden: true, get: r => r.shap25, fmt: v => nfs4.format(v)},
  {id: 'shap26', label: 'Mean |SHAP|, C26', g: 'shap', num: true, hidden: true, get: r => r.shap26, fmt: v => nfs4.format(v)},
  {id: 'rankAll', label: 'Rank among all features', g: 'shap', num: true, hidden: true, get: r => r.rankAll, fmt: v => v},
  {id: 'prod', label: 'Product market', g: 'biz', get: r => D.prod[r.prod], cls: 'short', first: true},
  {id: 'ind', label: 'Target indication', g: 'biz', get: r => D.ind[r.ind], cls: 'short'},
  {id: 'tac', label: 'Channel / tactic', g: 'biz', get: r => D.tac[r.tac], cls: 'short'},
  {id: 'def', label: 'Business definition', g: 'biz', get: r => r.def, cls: 'txt', text: true},
  {id: 'logic', label: 'Business logic', g: 'biz', get: r => r.logic, cls: 'txt wide', text: true},
  {id: 'view', label: 'Feature view', g: 'lin', get: r => SUBS[r.sub].view, cls: 'mono short', first: true},
  {id: 'tables', label: 'Source tables and files', g: 'lin', get: r => SUBS[r.sub].tables, cls: 'txt', text: true},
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
const GROUPS = [{g: 'id', label: 'Identification'}, {g: 'shap', label: 'SHAP importance'}, {g: 'biz', label: 'Business context'}, {g: 'lin', label: 'Lineage'},
  {g: 'stats', label: 'Writer / non-writer statistics, C25 and C26'}, {g: 'dist', label: 'Value distribution, training cohorts (C1–C24)'}];
const tb = {q: '', cat: -1, sub: -1, tier: -1, prod: -1, ind: -1, tac: -1, sort: {id: 'rank', dir: 1}, page: 0, vis: new Set(COLS.filter(c => !c.hidden).map(c => c.id))};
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
}
['cat', 'sub', 'tier', 'prod', 'ind', 'tac'].forEach(k => $('tb-' + k).addEventListener('change', e => {
  tb[k] = +e.target.value; if (k === 'cat') { tb.sub = -1; fillTbSelects(); } tb.page = 0; renderTableBody();
}));
let tq; $('tb-q').addEventListener('input', e => { clearTimeout(tq); tq = setTimeout(() => { tb.q = e.target.value; tb.page = 0; renderTableBody(); }, 150); });
$('tb-clear').addEventListener('click', () => { Object.assign(tb, {q: '', cat: -1, sub: -1, tier: -1, prod: -1, ind: -1, tac: -1, page: 0}); $('tb-q').value = ''; fillTbSelects(); renderTableBody(); });
$('tb-prev').addEventListener('click', () => { tb.page--; renderTableBody(true); });
$('tb-next').addEventListener('click', () => { tb.page++; renderTableBody(true); });
function tbRows(){
  const ts = terms(tb.q);
  const rs = ROWS.filter(r => matches(r, ts) && (tb.cat < 0 || r.cat === tb.cat) && (tb.sub < 0 || r.sub === tb.sub) &&
    (tb.tier < 0 || r.tier === tb.tier) && (tb.prod < 0 || r.prod === tb.prod) && (tb.ind < 0 || r.ind === tb.ind) && (tb.tac < 0 || r.tac === tb.tac));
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

/*@internal-start*//* ---------- Shared CSV download ---------- */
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

/* ---------- Group B: NBA 3.1 net-new ---------- */
const THEMES = D.themes, GCD = D.gc;
const GB = ROWS.filter(r => r.grpB);
const TYPES = ['New concept', 'Other window of a carried-forward concept'];
const typeOf = r => r.sib ? 1 : 0;
const nb = {cat: -1, sub: -1, q: '', sort: 'rank', theme: -1, type: -1, limit: PAGE, moreTheme: false};
const nbScope = () => GB.filter(r => (nb.cat < 0 || r.cat === nb.cat) && (nb.sub < 0 || r.sub === nb.sub));
function nbFilter(base, skip){
  const ts = terms(nb.q);
  return base.filter(r => matches(r, ts) && (skip === 'theme' || nb.theme < 0 || r.theme === nb.theme) && (skip === 'type' || nb.type < 0 || typeOf(r) === nb.type));
}
function nbSelects(){
  const cs = $('nb-cat');
  cs.innerHTML = `<option value="-1">All categories (${fmtInt(GB.length)})</option>` + CATS.map((c, i) => [i, c, GB.filter(r => r.cat === i).length]).filter(o => o[2] > 0).map(([i, c, n]) => `<option value="${i}">${esc(c)} (${fmtInt(n)})</option>`).join('');
  cs.value = nb.cat;
  const ss = $('nb-sub');
  if (nb.cat < 0) { ss.innerHTML = `<option value="-1">Choose a category first</option>`; ss.disabled = true; }
  else {
    ss.disabled = false;
    const subs = SUBS.map((s, i) => ({i, s, n: GB.filter(r => r.sub === i).length})).filter(o => o.s.cat === nb.cat && (o.n > 0 || o.i === nb.sub));
    ss.innerHTML = `<option value="-1">All sub-categories</option>` + subs.map(o => `<option value="${o.i}">${esc(o.s.name)} (${fmtInt(o.n)})</option>`).join('');
  }
  ss.value = nb.sub; $('nb-sort').value = nb.sort;
}
function nbBreakdown(){
  const byCat = nb.cat < 0;
  const groups = byCat ? CATS.map((name, i) => ({k: i, name, rs: ROWS.filter(r => r.cat === i), dot: i}))
    : SUBS.map((s, i) => ({k: i, name: s.name, cat: s.cat, rs: ROWS.filter(r => r.sub === i)})).filter(g => g.cat === nb.cat);
  for (let i = groups.length - 1; i >= 0; i--) if (!groups[i].rs.length) groups.splice(i, 1);
  groups.forEach(g => {
    const b = g.rs.filter(r => r.grpB), a = g.rs.filter(r => !r.grpB);
    Object.assign(g, {n: g.rs.length, nB: b.length, nA: a.length, pB: sum(b, r => r.pct), pA: sum(a, r => r.pct)});
    g.newShare = g.pA + g.pB ? g.pB / (g.pA + g.pB) : 0;
  });
  groups.sort((x, y) => y.pB - x.pB || y.n - x.n);
  const T = {n: sum(groups, g => g.n), nB: sum(groups, g => g.nB), nA: sum(groups, g => g.nA), pB: sum(groups, g => g.pB), pA: sum(groups, g => g.pA)};
  const share = (pB, pA) => pA + pB ? pB / (pA + pB) * 100 : 0;
  const bar = v => `<div class="bc"><span class="val">${fmtPct1(v)}</span><span class="trk"><i style="width:${v.toFixed(2)}%; background:var(--t1)"></i></span></div>`;
  const sel = byCat ? nb.cat : nb.sub;
  return `<div class="tablewrap bdwrap"><table class="pivot bd"><thead>
    <tr><th class="l"></th><th class="grp" colspan="3">Features</th><th class="grp" colspan="2" data-tip="${esc(DEF.shap)}" tabindex="0">Share of total SHAP</th><th></th></tr>
    <tr><th class="l">${byCat ? 'NBA 3.1 category' : 'NBA 3.1 sub-category'}</th><th>Top 2,000</th><th>Net-new (B)</th><th>Carried forward (A)</th><th>Net-new (B)</th><th>Carried forward (A)</th><th class="l" data-tip="${esc(DEF.newshare)}" tabindex="0">Net-new share of SHAP</th></tr></thead><tbody>` +
    groups.map(g => `<tr class="${g.nB ? 'click' : 'none'}${g.k === sel ? ' sel' : ''}" ${g.nB ? `data-k="${g.k}" role="button" tabindex="0"` : ''}>
      <td class="l">${byCat ? `<i class="dot" style="--dc:var(--c${g.dot})"></i>` : ''}${esc(g.name)}</td><td>${fmtInt(g.n)}</td><td>${fmtInt(g.nB)}</td><td>${fmtInt(g.nA)}</td>
      <td>${fmtPct(g.pB)}</td><td>${fmtPct(g.pA)}</td><td class="l barcell">${bar(g.newShare * 100)}</td></tr>`).join('') +
    `</tbody><tfoot><tr><td class="l">${byCat ? 'Total' : esc(CATS[nb.cat]) + ' total'}</td><td>${fmtInt(T.n)}</td><td>${fmtInt(T.nB)}</td><td>${fmtInt(T.nA)}</td><td>${fmtPct(T.pB)}</td><td>${fmtPct(T.pA)}</td><td class="l">${bar(share(T.pB, T.pA))}</td></tr></tfoot></table></div>`;
}
function nbHead(){
  const scope = nbScope(), newR = scope.filter(r => !r.sib), sibR = scope.filter(r => r.sib);
  let h = '';
  if (nb.sub >= 0) {
    const s = SUBS[nb.sub];
    h += `<div class="lineage">
      <div class="lin-node lin-src"><div class="lin-k">Source tables and files</div><ul>${tables(s.tables).map(t => `<li>${esc(t)}</li>`).join('')}</ul></div>
      <div class="lin-arrow">${arrow}</div>
      <div class="lin-node lin-view"><div class="lin-k">Feature view</div><code>${esc(s.view)}</code></div>
      <div class="lin-arrow">${arrow}</div>
      <div class="lin-node lin-sub"><div class="lin-k">Sub-category</div><div class="lin-name">${esc(s.name)}</div><div class="lin-meta">${esc(CATS[s.cat])}</div></div></div>`;
  }
  h += `<div class="summary">
    <div class="s"><div class="k">Net-new features</div><div class="v">${fmtInt(scope.length)}</div></div>
    <div class="s"><div class="k"${tipAttr('shap')}>Share of total SHAP</div><div class="v">${fmtPct(sum(scope, r => r.pct))} <small>all cohorts</small></div></div>
    <div class="s"><div class="k">C25</div><div class="v">${fmtPct(sum(scope, r => r.pct25))}</div></div>
    <div class="s"><div class="k">C26</div><div class="v">${fmtPct(sum(scope, r => r.pct26))}</div></div>
    <div class="s"><div class="k">New concepts</div><div class="v">${fmtInt(newR.length)} <small>${fmtPct(sum(newR, r => r.pct))}</small></div></div>
    <div class="s"><div class="k"${tipAttr('sib')}>Other windows</div><div class="v">${fmtInt(sibR.length)} <small>${fmtPct(sum(sibR, r => r.pct))}</small></div></div></div>`;
  h += nbBreakdown();
  const facet = (key, label, vals, get, more) => {
    const base = nbFilter(scope, key), counts = new Map();
    base.forEach(r => { const v = get(r); counts.set(v, (counts.get(v) || 0) + 1); });
    if (nb[key] >= 0 && !counts.has(nb[key])) counts.set(nb[key], 0);
    const items = [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0] - b[0]);
    let shown = more == null || more ? items : items.slice(0, 8);
    if (nb[key] >= 0 && !shown.some(([v]) => v === nb[key])) shown = shown.concat(items.filter(([v]) => v === nb[key]));
    return `<div class="facet"><div class="fk">${label}</div><div class="chips">` +
      shown.map(([v, n]) => `<button class="chip" data-nf="${key}" data-v="${v}" aria-pressed="${nb[key] === v}">${esc(vals[v])} <span>${fmtInt(n)}</span></button>`).join('') +
      (more != null && items.length > 8 ? `<button class="linkbtn" data-nmore="1" style="font-size:13.5px; padding:5px 4px">${more ? 'Show fewer' : `Show all ${items.length}`}</button>` : '') + `</div></div>`;
  };
  h += `<div class="facets">${facet('type', 'Type', TYPES, typeOf)}${facet('theme', 'Theme', THEMES, r => r.theme, nb.moreTheme)}</div>`;
  const el = $('nb-head'); el.innerHTML = h;
  bindRowKeys(el, 'tr.click', tr => {
    const k = +tr.dataset.k;
    if (nb.cat < 0) Object.assign(nb, {cat: k, sub: -1}); else nb.sub = nb.sub === k ? -1 : k;
    Object.assign(nb, {theme: -1, type: -1, limit: PAGE}); renderNB();
  });
  el.querySelectorAll('.chip[data-nf]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.nf, v = +b.dataset.v; nb[k] = nb[k] === v ? -1 : v; nb.limit = PAGE; nbHead(); nbList(); }));
  el.querySelectorAll('[data-nmore]').forEach(b => b.addEventListener('click', () => { nb.moreTheme = !nb.moreTheme; nbHead(); }));
}
function nbRows(){
  const rs = nbFilter(nbScope(), null);
  if (nb.sort === 'cov') rs.sort((a, b) => a.minCov - b.minCov || a.rank - b.rank);
  return rs;
}
function nbList(append){
  const rs = nbRows(), shown = rs.slice(0, nb.limit), total = rs.length;
  const filtered = nb.q || nb.theme >= 0 || nb.type >= 0;
  $('nb-count').innerHTML = total ? `<span>Showing <strong>${fmtInt(shown.length)}</strong> of <strong>${fmtInt(total)}</strong> net-new feature${total === 1 ? '' : 's'}${nb.sort === 'cov' ? ', lowest coverage first' : ', by SHAP rank'}</span>` +
    (filtered ? `<button class="linkbtn" data-nclear="1">Clear search and filters</button>` : '') : '';
  const list = $('nb-list'), opt = {showSrc: nb.sub < 0, theme: true, idp: 'nb'};
  if (!total) list.innerHTML = `<div class="panel empty">No net-new features match this search and these filters. <button class="linkbtn" data-nclear="1">Clear search and filters</button></div>`;
  else if (append) list.insertAdjacentHTML('beforeend', shown.slice(list.children.length).map(r => cardHTML(r, opt)).join(''));
  else list.innerHTML = shown.map(r => cardHTML(r, opt)).join('');
  $('nb-more-wrap').hidden = shown.length >= total;
  $('nb-more').textContent = `Show ${fmtInt(Math.min(PAGE, total - shown.length))} more`;
  document.querySelectorAll('#view-netnew [data-nclear]').forEach(b => b.addEventListener('click', () => { Object.assign(nb, {q: '', theme: -1, type: -1, limit: PAGE}); $('nb-q').value = ''; renderNB(); }));
}
function renderNB(){ nbSelects(); $('nb-q').value = nb.q; nbHead(); nbList(); }
$('nb-cat').addEventListener('change', e => { Object.assign(nb, {cat: +e.target.value, sub: -1, theme: -1, type: -1, limit: PAGE}); renderNB(); });
$('nb-sub').addEventListener('change', e => { Object.assign(nb, {sub: +e.target.value, theme: -1, type: -1, limit: PAGE}); renderNB(); });
$('nb-sort').addEventListener('change', e => { nb.sort = e.target.value; nb.limit = PAGE; nbList(); });
let nq; $('nb-q').addEventListener('input', e => { clearTimeout(nq); nq = setTimeout(() => { nb.q = e.target.value; nb.limit = PAGE; nbHead(); nbList(); }, 150); });
$('nb-more').addEventListener('click', () => { nb.limit += PAGE; nbList(true); });
$('nb-export').addEventListener('click', () => {
  downloadCSV('nba31_net_new_features.csv',
    ['Rank', 'Feature', 'Category', 'Sub-category', 'Tier', 'SHAP share, all', 'SHAP share, C25', 'SHAP share, C26', 'Type', 'Theme', 'Product market', 'Target indication', 'Channel / tactic', 'Business definition', 'Business logic', 'Feature view', 'Source tables and files'],
    nbRows().map(r => [r.rank, r.feature, CATS[r.cat], SUBS[r.sub].name, TIERS[r.tier], r.pct, r.pct25, r.pct26, TYPES[typeOf(r)], THEMES[r.theme], D.prod[r.prod], D.ind[r.ind], D.tac[r.tac], r.def, r.logic, SUBS[r.sub].view, SUBS[r.sub].tables]));
});

/* ---------- Group C: NBA 3.0 legacy-only ---------- */
const FAMS = GCD.fams, REASONS = GCD.reasons, REFM = GCD.refm, LC_PAGE = 50;
const CROWS = GCD.rows.map(a => ({feature: a[0], rank: a[1], fam: a[2], share: a[3], reason: a[4], refm: a[5], ref: a[6], refRank: a[7],
  hay: (a[0] + ' ' + a[0].replace(/_/g, ' ') + ' ' + a[6] + ' ' + a[6].replace(/_/g, ' ')).toLowerCase()}));
const REASON_SHORT = ['Ranked outside Top 2,000', 'Concept not rebuilt', 'Window or measure not rebuilt', 'Drug dropped'];
const lc = {fam: -1, reason: -1, q: '', sort: 'rank', limit: LC_PAGE};
const lcScope = () => CROWS.filter(r => (lc.fam < 0 || r.fam === lc.fam) && (lc.reason < 0 || r.reason === lc.reason));
function lcRows(){
  const ts = terms(lc.q), rs = lcScope().filter(r => ts.every(t => r.hay.includes(t)));
  if (lc.sort === 'near') rs.sort((a, b) => (a.refRank || Infinity) - (b.refRank || Infinity) || a.rank - b.rank);
  return rs;
}
function lcSelects(){
  const fs = $('lc-fam');
  fs.innerHTML = `<option value="-1">All families (${fmtInt(CROWS.length)})</option>` + FAMS.map((f, i) => `<option value="${i}">${esc(f)} (${fmtInt(CROWS.filter(r => r.fam === i).length)})</option>`).join('');
  fs.value = lc.fam;
  const pool = CROWS.filter(r => lc.fam < 0 || r.fam === lc.fam);
  const rs = $('lc-reason');
  rs.innerHTML = `<option value="-1">All reasons (${fmtInt(pool.length)})</option>` + REASONS.map((t, i) => ({i, t, n: pool.filter(r => r.reason === i).length}))
    .filter(o => o.n > 0 || o.i === lc.reason).map(o => `<option value="${o.i}">${esc(o.t)} (${fmtInt(o.n)})</option>`).join('');
  rs.value = lc.reason; $('lc-sort').value = lc.sort;
}
function lcHead(){
  const scope = lcScope(), still = scope.filter(r => r.reason === 0).length;
  let h = `<div class="summary">
    <div class="s"><div class="k">Legacy-only features</div><div class="v">${fmtInt(scope.length)}</div></div>
    <div class="s"><div class="k"${tipAttr('share30')}>Share of NBA 3.0 SHAP</div><div class="v">${fmtPct(sum(scope, r => r.share))}</div></div>
    <div class="s"><div class="k"${tipAttr('rank30')}>Best NBA 3.0 rank</div><div class="v">${scope.length ? fmtInt(Math.min(...scope.map(r => r.rank))) : '–'}</div></div>
    <div class="s"><div class="k"${tipAttr('r0')}>Still among NBA 3.1 candidates</div><div class="v">${fmtInt(still)} <small>of ${fmtInt(scope.length)}</small></div></div></div>`;
  const byFam = lc.fam < 0, base = CROWS.filter(r => lc.reason < 0 || r.reason === lc.reason || !byFam);
  const groups = byFam ? FAMS.map((name, i) => ({k: i, name, rs: CROWS.filter(r => r.fam === i)}))
    : REASONS.map((name, i) => ({k: i, name, rs: CROWS.filter(r => r.fam === lc.fam && r.reason === i)})).filter(g => g.rs.length);
  groups.forEach(g => { g.n = g.rs.length; g.p = sum(g.rs, r => r.share); g.best = Math.min(...g.rs.map(r => r.rank)); });
  groups.sort((x, y) => y.p - x.p);
  const sel = byFam ? lc.fam : lc.reason;
  const allRs = byFam ? CROWS : CROWS.filter(r => r.fam === lc.fam);
  h += `<div class="tablewrap bdwrap"><table class="pivot bd"><thead>` +
    (byFam ? `<tr><th class="l"></th><th></th><th></th><th></th><th class="grp" colspan="4">Features by reason</th></tr>` : '') +
    `<tr><th class="l">${byFam ? 'NBA 3.0 family' : 'Reason'}</th><th>Features</th><th data-tip="${esc(DEF.share30)}" tabindex="0">Share of NBA 3.0 SHAP</th><th>Best NBA 3.0 rank</th>` +
    (byFam ? REASON_SHORT.map((t, i) => `<th data-tip="${esc(DEF['r' + i])}" tabindex="0">${t}</th>`).join('') : '') + `</tr></thead><tbody>` +
    groups.map(g => `<tr class="click${g.k === sel ? ' sel' : ''}" data-k="${g.k}" role="button" tabindex="0"><td class="l">${esc(g.name)}</td><td>${fmtInt(g.n)}</td><td>${fmtPct(g.p)}</td><td>${fmtInt(g.best)}</td>` +
      (byFam ? REASONS.map((_, i) => { const n = g.rs.filter(r => r.reason === i).length; return `<td class="${n ? '' : 'zero'}">${n ? fmtInt(n) : '–'}</td>`; }).join('') : '') + `</tr>`).join('') +
    `</tbody><tfoot><tr><td class="l">${byFam ? 'Total' : esc(FAMS[lc.fam]) + ' total'}</td><td>${fmtInt(allRs.length)}</td><td>${fmtPct(sum(allRs, r => r.share))}</td><td>${fmtInt(Math.min(...allRs.map(r => r.rank)))}</td>` +
    (byFam ? REASONS.map((_, i) => `<td>${fmtInt(allRs.filter(r => r.reason === i).length)}</td>`).join('') : '') + `</tr></tfoot></table></div>`;
  h += `<p class="note" style="margin:0">${esc(DEF.share30)}</p>`;
  const el = $('lc-head'); el.innerHTML = h;
  bindRowKeys(el, 'tr.click', tr => {
    const k = +tr.dataset.k;
    if (lc.fam < 0) Object.assign(lc, {fam: k, reason: -1}); else lc.reason = lc.reason === k ? -1 : k;
    lc.limit = LC_PAGE; renderLC();
  });
}
function lcCard(r){
  const refTxt = r.ref ? `<li><span class="pk">Closest NBA 3.1 feature:</span><code>${fname(r.ref)}</code> <span class="muted-i">(${esc(REFM[r.refm].toLowerCase())})</span>, ranked ${fmtInt(r.refRank)} among all NBA 3.1 candidates</li>` : '';
  return `<article class="fcard ccard" id="lc-${r.rank}">
    <header class="fc-head"><span class="fc-rank"${tipAttr('rank30')}>#${r.rank}</span><h3 class="fc-name">${fname(r.feature)}</h3></header>
    <div class="fc-meta"><span class="fc-shap"><span${tipAttr('share30')}>NBA 3.0 SHAP share</span><b>${fmtPct(r.share)}</b></span></div>
    <ul class="pointers">
      <li><span class="pk">Family:</span>${esc(FAMS[r.fam])}</li>
      <li><span class="pk">Why it is not in the NBA 3.1 Top 2,000:</span><span${tipAttr('r' + r.reason)}>${esc(REASONS[r.reason])}</span></li>
      ${refTxt}
    </ul></article>`;
}
function lcList(append){
  const rs = lcRows(), shown = rs.slice(0, lc.limit), total = rs.length;
  $('lc-count').innerHTML = total ? `<span>Showing <strong>${fmtInt(shown.length)}</strong> of <strong>${fmtInt(total)}</strong> legacy-only feature${total === 1 ? '' : 's'}${lc.sort === 'near' ? ', nearest to the NBA 3.1 Top 2,000 first' : ', by NBA 3.0 rank'}</span>` +
    (lc.q ? `<button class="linkbtn" data-lclear="1">Clear search</button>` : '') : '';
  const list = $('lc-list');
  if (!total) list.innerHTML = `<div class="panel empty">No legacy-only features match this search. <button class="linkbtn" data-lclear="1">Clear search</button></div>`;
  else if (append) list.insertAdjacentHTML('beforeend', shown.slice(list.children.length).map(lcCard).join(''));
  else list.innerHTML = shown.map(lcCard).join('');
  list.classList.toggle('clist', total > 0);
  $('lc-more-wrap').hidden = shown.length >= total;
  $('lc-more').textContent = `Show ${fmtInt(Math.min(LC_PAGE, total - shown.length))} more`;
  document.querySelectorAll('#view-legacy [data-lclear]').forEach(b => b.addEventListener('click', () => { lc.q = ''; $('lc-q').value = ''; lc.limit = LC_PAGE; lcList(); }));
}
function renderLC(){ lcSelects(); $('lc-q').value = lc.q; lcHead(); lcList(); }
$('lc-fam').addEventListener('change', e => { Object.assign(lc, {fam: +e.target.value, reason: -1, limit: LC_PAGE}); renderLC(); });
$('lc-reason').addEventListener('change', e => { Object.assign(lc, {reason: +e.target.value, limit: LC_PAGE}); renderLC(); });
$('lc-sort').addEventListener('change', e => { lc.sort = e.target.value; lc.limit = LC_PAGE; lcList(); });
let lq; $('lc-q').addEventListener('input', e => { clearTimeout(lq); lq = setTimeout(() => { lc.q = e.target.value; lc.limit = LC_PAGE; lcList(); }, 150); });
$('lc-more').addEventListener('click', () => { lc.limit += LC_PAGE; lcList(true); });
$('lc-export').addEventListener('click', () => {
  downloadCSV('nba30_legacy_only_features.csv',
    ['NBA 3.0 rank', 'Feature', 'NBA 3.0 family', 'NBA 3.0 SHAP share', 'Why it is not in the NBA 3.1 Top 2,000', 'Closest NBA 3.1 feature', 'How the NBA 3.1 name relates', 'NBA 3.1 rank among all candidates'],
    lcRows().map(r => [r.rank, r.feature, FAMS[r.fam], r.share, REASONS[r.reason], r.ref, r.ref ? REFM[r.refm] : '', r.ref ? r.refRank : '']));
});

/* ---------- Group ledes ---------- */
{
  const sB = sum(GB, r => r.pct), newR = GB.filter(r => !r.sib), sibR = GB.filter(r => r.sib), aN = ROWS.length - GB.length;
  $('nb-lede').innerHTML = `${fmtInt(GB.length)} of the ${fmtInt(ROWS.length)} selected features are not the counterpart of any of the ${fmtInt(GCD.n30)} NBA 3.0 model features. Together they carry <strong>${fmtPct(sB)}</strong> of total SHAP. ` +
    `${fmtInt(newR.length)} are new concepts (${fmtPct(sum(newR, r => r.pct))}) and ${fmtInt(sibR.length)} are other time windows of concepts carried forward from NBA 3.0 (${fmtPct(sum(sibR, r => r.pct))}). The other ${fmtInt(aN)} features carried forward from NBA 3.0 and carry ${fmtPct(tot.all - sB)}.`;
  const still = CROWS.filter(r => r.reason === 0).length;
  $('lc-lede').innerHTML = `${fmtInt(CROWS.length)} of the ${fmtInt(GCD.n30)} NBA 3.0 model features have no counterpart in the NBA 3.1 Top 2,000. Together they carried <strong>${fmtPct(sum(CROWS, r => r.share))}</strong> of NBA 3.0 SHAP. ` +
    `${fmtInt(still)} still exist among the NBA 3.1 candidates but ranked below 2,000; the other ${fmtInt(CROWS.length - still)} were not rebuilt in NBA 3.1.`;
}

/*@internal-end*/
/* ---------- Methodology ---------- */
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
  const N = ROWS.length, maxN = INV_TOTAL, H = 176, cy = 100, bw = 74, cx = [125, 375, 625, 875];
  const hgt = n => Math.max(8, H * Math.sqrt(n / maxN)), bars = [INV_TOTAL, 11000, N, N].map(hgt);
  let s = '';
  for (let i = 0; i < 3; i++) {
    const x1 = cx[i] + bw / 2, x2 = cx[i + 1] - bw / 2;
    s += `<polygon points="${x1},${cy - bars[i] / 2} ${x2},${cy - bars[i + 1] / 2} ${x2},${cy + bars[i + 1] / 2} ${x1},${cy + bars[i] / 2}" fill="var(--w-soft)"/>`;
  }
  ['var(--t3)', 'var(--t1)', 'var(--t0)'].forEach((f, i) => { s += `<rect x="${cx[i] - bw / 2}" y="${cy - bars[i] / 2}" width="${bw}" height="${bars[i]}" fill="${f}"/>`; });
  let y = cy - bars[3] / 2;
  tierAgg.forEach(t => { const h = bars[3] * t.n / N; s += `<rect x="${cx[3] - bw / 2}" y="${y}" width="${bw}" height="${h}" fill="var(--t${t.i})"/>`; y += h; });
  const stage = (num, nm, txt, link) => `<div class="fst"><div class="num">${num}</div><div class="nm">${nm}</div><p>${txt}</p>${link || ''}</div>`;
  const conn = t => `<div class="fconn"><span>${marrow}</span>${t}</div>`;
  return `<div class="funnel"><div class="flabels" aria-hidden="true"><span style="left:25%">Statistical clean-up</span><span style="left:50%">Model-based ranking</span><span style="left:75%">Tiering</span></div>
    <svg class="funnel-svg" viewBox="0 0 1000 200" preserveAspectRatio="none" aria-hidden="true">${s}</svg></div>
    <div class="fstages">
      ${stage(fmtInt(INV_TOTAL), 'Feature inventory', 'Every engineered feature, before selection.', '<button class="linkbtn" data-mgo="pivot">Conversion by category</button>')}
      ${conn('Statistical clean-up')}
      ${stage('≈11,000', 'Candidates', `<span class="shield-i">${MI.shield}</span>After the clean-up, including protected business features.`, '<button class="linkbtn" data-mjump="m-stages">How the clean-up works</button>')}
      ${conn('Model-based ranking')}
      ${stage(fmtInt(N), 'Selected features', 'The top-ranked features of one LightGBM Tweedie model, by importance on c25–c26.', '<button class="linkbtn" data-mgo="overview">See the results</button>')}
      ${conn('Tiering')}
      <div class="fst"><div class="tiers">${tierAgg.map(t => `<span><i class="sw" style="background:var(--t${t.i})"></i><b>${fmtInt(t.n)}</b> ${esc(t.name)}</span>`).join('')}</div>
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
  ['m-funnel', 'From 17,437 to 2,000'], ['m-stages', 'Two stages'], ['m-model', 'The model'], ['m-tiers', 'Tiers'],
  ['m-loss', 'Poisson vs Tweedie'], ['m-metric', 'Measuring performance'], ['m-zero', 'Zero-heavy data'], ['m-mind', 'Keep in mind']
];
function renderMethod(){
  const N = ROWS.length;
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

  const c1 = mChapter('m-funnel', '01', `From ${fmtInt(INV_TOTAL)} features to ${fmtInt(N)}`,
    `The NBA 3.1 model predicts how many <strong>new-to-brand Kerendia prescriptions (NBRx)</strong> a doctor (HCP) will write in the coming months. Feature selection decides which signals the model gets to use.`, mFunnel());

  const c2 = mChapter('m-stages', '02', 'Two stages', 'Feature selection runs in two stages: a statistical clean-up, then a model-based ranking.',
    `<div class="stages">
      <div class="stage"><div class="sh"><h3>Stage 1: Statistical clean-up</h3><span class="res">${fmtInt(INV_TOTAL)} → ${M_CAND} candidates</span></div>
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
      <div class="fyes"><span>Yes</span>${marrow}</div>${tcard(tierAgg[0])}
      <div class="fno"><span>No</span></div>
      <div class="fq"><span class="qn">2</span><span>Beats the <b>P99</b> in at least 95% of resamples?</span></div>
      <div class="fyes"><span>Yes</span>${marrow}</div>${tcard(tierAgg[1])}
      <div class="fno"><span>No</span></div>
      <div class="fq fq-end">All other features</div>
      <div class="fyes"><span></span>${marrow}</div>${tcard(tierAgg[2])}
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
  ['SHAP share', DEF.shap + ` The ${fmtInt(ROWS.length)} selected features together account for ${fmtPct1(tot.all)}.`],
  ['Tier', DEF.tier],
  ['Valid rows', DEF.valid],
  ['Coverage', DEF.cov + ` Cohort sizes: C25 has ${fmtInt(U.c25w)} writers and ${fmtInt(U.c25n)} non-writers; C26 has ${fmtInt(U.c26w)} writers and ${fmtInt(U.c26n)} non-writers.`],
  ['Fill share', DEF.fill],
  ['Top-value share', DEF.top],
  ['Total features', DEF.inv + ` The inventory has ${fmtInt(INV_TOTAL)} features, excluding two ID and date columns.`],
  ['Conversion rate', DEF.conv],
  /*@internal-start*/['Group A: carried-forward core', DEF.grpA],
  ['Group B: NBA 3.1 net-new', DEF.grpB],
  ['Group C: NBA 3.0 legacy-only', DEF.grpC],
  ['How groups were matched', DEF.match],
  ['Other window of a carried-forward concept', DEF.sib],
  ['NBA 3.0 SHAP share', DEF.share30]/*@internal-end*/
].map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('');

/* ---------- Init ---------- */
renderOvControls();
renderOverviewStatic();
renderPivotTiers(); renderPivot();
renderMethod();
show(location.hash.slice(1) || 'method', {keepScroll: true});
})();
