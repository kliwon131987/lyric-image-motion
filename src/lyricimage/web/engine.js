/* lyricimage runtime — deterministik: semua visual = fungsi dari waktu t, dipanggil lewat window.seek(t). */
(() => {
const P = window.PROJECT, V = P.video, W = V.w, H = V.h, U = Math.min(W / 768, H / 576), T = P.theme, M = P.meta;
const stage = document.getElementById('stage');
stage.style.width = W + 'px'; stage.style.height = H + 'px';
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, p) => a + (b - a) * p;
const E = {
  lin: x => x, outCubic: x => 1 - Math.pow(1 - x, 3), inOut: x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2,
  outBack: x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
  outElastic: x => x === 0 || x === 1 ? x : Math.pow(2, -10 * x) * Math.sin((x * 10 - .75) * (2 * Math.PI) / 3) + 1,
};
const prog = (t, t0, d, e = E.outCubic) => e(clamp((t - t0) / d));
function rng(seed) { let s = seed >>> 0; return () => ((s = Math.imul(s ^ s >>> 15, 1 | s)), (s ^= s + Math.imul(s ^ s >>> 7, 61 | s)), ((s ^ s >>> 14) >>> 0) / 4294967296); }
const px = n => (n * U) + 'px';
function el(tag, cls, parent, css, html) {
  const e = document.createElement(tag); if (cls) e.className = cls;
  if (css) Object.assign(e.style, css); if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e;
}
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;');
const isEmoji = s => /\p{Extended_Pictographic}/u.test(s);

/* ---------- beat dari analisis mp3 ---------- */
const beats = (P.audio && P.audio.beats) || [];
function pulse(t, k = 9) {
  if (!beats.length) return 0; let lo = 0, hi = beats.length - 1, r = -1;
  while (lo <= hi) { const m = (lo + hi) >> 1; if (beats[m] <= t) { r = m; lo = m + 1; } else hi = m - 1; }
  return r < 0 ? 0 : Math.exp(-(t - beats[r]) * k);
}

/* ---------- foto ---------- */
const used = new Set();
function srcOf(id, variant) {
  const ph = P.photoLib[id]; if (!ph) return null;
  const f = ph[variant] || ph.card; const u = P.imgdir + '/' + f; used.add(u); return u;
}
function hashHue(s) { let h = 0; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) >>> 0; return h % 360; }
function photoBox(parent, id, variant, css) {
  const d = el('div', 'ph', parent, css); const u = srcOf(id, variant);
  if (u) d.style.backgroundImage = `url("${u}")`;
  else { const h = hashHue(id || 'x'); d.style.background = `linear-gradient(135deg,hsl(${h},35%,28%),hsl(${(h + 40) % 360},40%,14%))`; }
  return d;
}
function polaroid(parent, id, css, rot, variant = 'card') {
  const d = el('div', '', parent, Object.assign({ position: 'absolute', background: '#fbfaf6', padding: `${8 * U}px ${8 * U}px ${26 * U}px`,
    boxShadow: `0 ${6 * U}px ${18 * U}px rgba(0,0,0,.45)`, transform: `rotate(${rot}deg)` }, css));
  photoBox(d, id, variant, { width: '100%', height: '100%' }); d._rot = rot; return d;
}

/* ---------- animasi kata ---------- */
function reveal(e, t, t0, o = {}) {
  const dur = o.dur || .28, rise = o.rise == null ? 16 : o.rise, bl = o.blur == null ? 5 : o.blur;
  const p = prog(t, t0, dur, E.outBack), a = clamp((t - t0) / (dur * .6)), q = clamp((t - t0) / dur);
  e.style.display = t >= t0 ? (o.display || 'inline-block') : 'none';
  e.style.opacity = a; e.style.transform = `translateY(${(1 - p) * rise * U}px) scale(${lerp(.9, 1, p)}) ${o.extra || ''}`;
  e.style.filter = q < 1 ? `blur(${(1 - q) * bl * U}px)` : 'none';
}
function pop(e, t, t0, extra = '') {            // stiker: spring
  const p = clamp((t - t0) / .45); e.style.opacity = t >= t0 ? 1 : 0;
  e.style.transform = `${extra} scale(${t >= t0 ? E.outElastic(p) : 0})`;
}
function group(words, gap) { const g = []; let c = []; for (const w of words) { if (c.length && w.t - c[c.length - 1].t > gap) { g.push(c); c = []; } c.push(w); } if (c.length) g.push(c); return g; }
function spans(parent, words, css, hero) {
  return words.map(w => {
    const h = w.role === 'hero'; const s = el('span', 'w' + (isEmoji(w.text) ? ' emo' : ''), parent, Object.assign({ display: 'none', marginRight: '.28em' }, css, h && hero ? hero : {}), esc(w.text));
    return { e: s, w };
  });
}
const heroOf = sc => sc.words.find(w => w.role === 'hero');
const fitSize = (txt, maxPx, maxW, k = .56) => Math.min(maxPx, maxW / (Math.max(3, txt.length) * k));
const outline = c => `-2px -2px 0 ${c},2px -2px 0 ${c},-2px 2px 0 ${c},2px 2px 0 ${c},0 ${5 * U}px ${14 * U}px rgba(0,0,0,.45)`;
const torn = 'polygon(0 6%,3% 0,8% 5%,14% 0,21% 6%,28% 1%,36% 5%,44% 0,52% 6%,60% 1%,68% 5%,76% 0,84% 5%,92% 1%,100% 6%,98% 40%,100% 62%,97% 100%,90% 94%,82% 100%,73% 95%,64% 100%,55% 94%,46% 100%,37% 95%,28% 100%,19% 94%,11% 100%,4% 95%,0 100%,2% 60%)';
const star = (n = 24, r1 = 50, r2 = 38) => `polygon(${Array.from({ length: n * 2 }, (_, i) => { const r = i % 2 ? r2 : r1, a = i * Math.PI / n; return `${50 + r * Math.cos(a)}% ${50 + r * Math.sin(a)}%`; }).join(',')})`;
const stickerPos = [[.9, .3], [.025, .5], [.88, .56], [.03, .8], [.62, .02], [.8, .86]];
function stickers(S, size = 44) {
  const root = S.root, items = (S.sc.stickers || []).map((s, i) => {
    const [x, y] = stickerPos[i % stickerPos.length]; const e = el('div', 'emo', root, { position: 'absolute', left: x * W + 'px', top: y * H + 'px', fontSize: px(size), opacity: 0 }, s.emoji);
    return { e, s, i, rot: (i % 2 ? 1 : -1) * (8 + i * 3) };
  });
  S.ups.push(t => items.forEach(o => { pop(o.e, t, o.s.t, `rotate(${o.rot}deg)`); o.e.style.top = (stickerPos[o.i % stickerPos.length][1] * H + Math.sin(t * 2.2 + o.i) * 3 * U) + 'px'; }));
}
const TITLES = P.windowTitles || ['Foto — selepas hujan', 'arsip_demo', 'rekaman_29-08.mp4'];
const SIDEBAR = P.sidebar || ['Perpustakaan', 'Kenangan', 'Orang', 'Tempat', 'Favorit', 'Terbaru', 'Album', 'Proyekku'];

/* =================== TEMPLATE A — Chalkboard 3D =================== */
function sceneA(S) {
  const { root, sc } = S, ph = sc.photos || [];
  const cam = el('div', 'abs', root, { perspective: 900 * U + 'px' });
  const board = el('div', 'abs', cam, { transformOrigin: '50% 70%' });
  el('div', '', board, { position: 'absolute', left: '-25%', top: '-25%', width: '150%', height: '150%', background: T.board,
    backgroundImage: `linear-gradient(rgba(255,255,255,.11) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.11) 1px,transparent 1px)`, backgroundSize: `${48 * U}px ${48 * U}px` });
  el('div', '', board, { position: 'absolute', left: '62%', top: '8%', width: px(64), height: px(64), border: `${2 * U}px solid rgba(255,255,255,.7)`, borderRadius: '50%', opacity: .7 });
  el('div', '', board, { position: 'absolute', left: '12%', top: '62%', width: px(200), height: px(80), border: `${2 * U}px solid rgba(255,255,255,.55)`, borderRadius: '50%', borderBottomColor: 'transparent', borderLeftColor: 'transparent', transform: 'rotate(-18deg)' });
  const box = el('div', '', board, { position: 'absolute', left: '9%', top: '11%', width: '72%', fontSize: px(44), fontWeight: 800, lineHeight: 1.3, color: T.cream, textShadow: `0 ${3 * U}px 0 rgba(0,0,0,.28)` });
  const sp = spans(box, sc.words, {}, { color: T.hero, fontFamily: 'var(--f-hero)', fontSize: '1.5em', textTransform: 'uppercase', textShadow: outline(T.ink), display: 'none' });
  sp.forEach(o => { if (o.w.role === 'hero') { o.e.style.position = 'relative'; o.e.insertAdjacentHTML('beforeend', `<svg viewBox="0 0 120 12" preserveAspectRatio="none" style="position:absolute;left:0;bottom:-6px;width:100%;height:12px;overflow:visible"><path d="M0 8 Q20 0 40 7 T80 6 T120 5" fill="none" stroke="${T.hero}" stroke-width="3.5" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`); o.p = o.e.querySelector('path'); } });
  if (M.blurb) el('div', '', board, { position: 'absolute', left: '9%', top: '62%', width: '82%', fontSize: px(9.5), lineHeight: 1.55, color: 'rgba(255,255,255,.88)', textAlign: 'justify' }, esc(M.blurb));
  const strip = el('div', '', board, { position: 'absolute', left: '0', bottom: px(-6), width: '125%', height: px(112), background: '#0a0a0a', transform: 'rotate(-1.2deg)', transformOrigin: 'left bottom' });
  ['top', 'bottom'].forEach(k => el('div', '', strip, { position: 'absolute', left: 0, [k]: px(5), width: '100%', height: px(8), backgroundImage: `repeating-linear-gradient(90deg,#efefef 0 ${10 * U}px,transparent ${10 * U}px ${22 * U}px)`, opacity: .9 }));
  const track = el('div', '', strip, { position: 'absolute', left: 0, top: px(20), height: px(72), display: 'flex', gap: px(8) });
  for (let i = 0; i < 7; i++) photoBox(track, ph[i % Math.max(1, ph.length)], 'bw', { width: px(176), height: px(72), flex: 'none' });
  const pol = polaroid(board, ph[ph.length - 1], { right: px(-10), top: px(-14), width: px(150), height: px(150) }, 6);
  const sun = el('div', '', root, { position: 'absolute', top: '40%', width: px(230), height: px(230), clipPath: star(), filter: `blur(${1.5 * U}px)`, background: 'radial-gradient(circle,#6d2a14 0 27%,#f08a1a 28% 60%,#ffd23a 61% 100%)' });
  S.ups.push(t => {
    const p = prog(t, S.ts, 2.4, E.outCubic);
    board.style.transform = `rotateX(${lerp(30, 0, p)}deg) rotateY(${lerp(-12, 0, p)}deg) scale(${lerp(1.18, 1, p)})`;
    sp.forEach(o => { reveal(o.e, t, o.w.t); if (o.p) o.p.style.strokeDashoffset = 1 - prog(t, o.w.t + .15, .5, E.outCubic); if (o.w.role === 'hero') o.e.style.transform += ` rotate(-3deg) scale(${1 + .04 * pulse(t)})`; });
    track.style.transform = `translateX(${-14 * U * (t - S.ts)}px)`;
    pol.style.transform = `translateX(${(1 - prog(t, S.ts + .5, .7, E.outBack)) * 220 * U}px) rotate(6deg)`;
    const q = prog(t, S.ts + .3, .9, E.outCubic); sun.style.left = lerp(-260 * U, -70 * U, q) + 'px'; sun.style.transform = `rotate(${t * 18}deg) scale(${1 + .05 * pulse(t)})`;
  });
  stickers(S, 40);
}

/* =================== TEMPLATE B — Scrapbook Triptych =================== */
function sceneB(S) {
  const { root, sc } = S, ph = sc.photos || [], r = rng(11);
  root.style.background = T.dark;
  el('div', 'abs', root, { background: 'radial-gradient(60% 50% at 50% 25%,rgba(200,55,22,.5),transparent 72%)' });
  const dots = Array.from({ length: 36 }, () => ({ x: r() * W, y0: r() * H, sp: (8 + r() * 22) * U, s: (3 + r() * 5) * U, a: .3 + r() * .5, ph: r() * 6 }))
    .map(d => ({ ...d, e: el('div', '', root, { position: 'absolute', width: d.s + 'px', height: d.s + 'px', borderRadius: '50%', background: '#ff9a3c', filter: `blur(${U}px)` }) }));
  const cw = .26 * W, ch = Math.min(cw * 1.75, H * .66), lefts = [.17, .42, .70], rots = [-3.5, 1.5, 3.2];
  const cards = [0, 1, 2].map(i => {
    const c = el('div', '', root, { position: 'absolute', left: lefts[i] * W + 'px', top: H * .16 + 'px', width: cw + 'px', height: ch + 'px', border: `${6 * U}px solid #f4f1ea`, boxShadow: `0 ${10 * U}px ${30 * U}px rgba(0,0,0,.65)` });
    photoBox(c, ph[i % Math.max(1, ph.length)], 'card', { width: '100%', height: '100%' }); return { c, i };
  });
  const slots = [[.18, .62], [.36, .36], [.52, .76], [.22, .46], [.46, .56]];
  const groups = group(sc.words.filter(w => w.role !== 'hero'), 1.3).map((g, gi) => {
    const [sx, sy] = slots[gi % slots.length];
    const lab = el('div', '', root, { position: 'absolute', left: sx * W + 'px', top: sy * H + 'px', background: T.label, color: '#1a1410', padding: `${5 * U}px ${14 * U}px`, fontFamily: 'var(--f-label)', fontSize: px(24), clipPath: torn, transform: `rotate(${gi % 2 ? 2 : -2}deg)`, boxShadow: '0 4px 10px rgba(0,0,0,.3)', whiteSpace: 'nowrap' });
    return { lab, sp: spans(lab, g, { marginRight: '.3em' }), t0: g[0].t, t1: g[g.length - 1].t + 1.5 };
  });
  const hw = heroOf(sc), hero = hw && el('div', '', root, { position: 'absolute', left: 0, width: '100%', top: '38%', textAlign: 'center', fontFamily: 'var(--f-hero)', color: T.hero, textTransform: 'uppercase', whiteSpace: 'nowrap', fontSize: px(fitSize(hw.text, 104, .9 * W / U)), textShadow: outline(T.ink), letterSpacing: '-.01em' }, esc(hw.text));
  S.ups.push(t => {
    dots.forEach(d => { const y = ((d.y0 - (t - S.ts) * d.sp) % H + H) % H; d.e.style.transform = `translate(${d.x + Math.sin(t + d.ph) * 8 * U}px,${y}px)`; d.e.style.opacity = d.a * (.6 + .4 * Math.sin(t * 3 + d.ph)); });
    cards.forEach(({ c, i }) => { const p = prog(t, S.ts + i * .14, .7, E.outBack); c.style.transform = `translate(${Math.sin(t * .8 + i * 2) * 10 * U}px,${(1 - p) * H * .6 + Math.cos(t * .7 + i) * 6 * U}px) rotate(${rots[i] + Math.sin(t * .5 + i) * .8}deg) scale(${1 + .012 * pulse(t)})`; });
    groups.forEach(g => { const vis = t >= g.t0 && t < g.t1; g.lab.style.display = vis ? 'block' : 'none'; if (vis) { g.lab.style.opacity = clamp((g.t1 - t) / .3); g.sp.forEach(o => reveal(o.e, t, o.w.t, { dur: .18, rise: 6 })); } });
    if (hero) { const p = prog(t, hw.t, .5, E.outBack); hero.style.display = t >= hw.t ? 'block' : 'none'; const g = (t - hw.t) < .6 ? (((Math.floor(t * 24) % 2) ? 1 : -1) * 3 * U) : 0; hero.style.transform = `translate(${g}px,${-g * .5}px) scale(${lerp(1.5, 1, p) * (1 + .03 * pulse(t))}) rotate(${lerp(-4, -2, p)}deg)`; hero.style.opacity = clamp((t - hw.t) / .12); }
  });
  el('div', 'abs', root, { background: 'radial-gradient(ellipse at center,transparent 45%,rgba(0,0,0,.72))', pointerEvents: 'none' });
  stickers(S, 46);
}

/* =================== TEMPLATE C — Desktop macOS =================== */
function sceneC(S) {
  const { root, sc } = S, ph = sc.photos || [];
  const bg = photoBox(root, ph[0], 'blur', { position: 'absolute', left: '-6%', top: '-6%', width: '112%', height: '112%' });
  el('div', 'abs', root, { background: 'rgba(8,6,10,.35)' });
  const mk = (i, l, t, w, h, withSide) => {
    const win = el('div', '', root, { position: 'absolute', left: l * W + 'px', top: t * H + 'px', width: w * W + 'px', height: h * H + 'px', background: '#f4f2f5', borderRadius: px(10), overflow: 'hidden', boxShadow: `0 ${14 * U}px ${40 * U}px rgba(0,0,0,.55)` });
    const bar = el('div', '', win, { height: px(22), background: '#e9e6ec', display: 'flex', alignItems: 'center', padding: `0 ${8 * U}px`, position: 'relative' });
    ['#ff5f57', '#febc2e', '#28c840'].forEach(c => el('div', '', bar, { width: px(9), height: px(9), borderRadius: '50%', background: c, marginRight: px(5) }));
    el('div', '', bar, { position: 'absolute', left: 0, width: '100%', textAlign: 'center', fontSize: px(10), color: '#555', fontWeight: 600 }, esc(TITLES[i % TITLES.length]));
    const body = el('div', '', win, { display: 'flex', height: `calc(100% - ${22 * U}px)` });
    if (withSide) { const sb = el('div', '', body, { width: px(105), background: '#eceaee', padding: px(10), fontSize: px(10.5), color: '#333', lineHeight: 2.1, fontWeight: 600 }); SIDEBAR.forEach(s => el('div', '', sb, {}, esc(s))); }
    const main = el('div', '', body, { flex: 1, position: 'relative', background: '#f4f2f5' });
    photoBox(main, ph[i % Math.max(1, ph.length)], 'card', { position: 'absolute', left: 0, top: 0, width: '100%', height: withSide ? '82%' : '100%' });
    if (withSide) el('div', '', main, { position: 'absolute', left: px(10), bottom: px(8), fontSize: px(9.5), color: '#777' }, '18 Feb 2025  ·  1 dari 214');
    return win;
  };
  const wins = [[mk(2, .5, .02, .4, .33, false), .3], [mk(0, .06, .05, .6, .5, true), 0], [mk(1, .52, .2, .3, .5, false), .15]];
  const chipsBox = el('div', '', root, { position: 'absolute', left: .06 * W + 'px', top: .6 * H + 'px', width: .62 * W + 'px', display: 'flex', flexWrap: 'wrap', gap: px(8), alignItems: 'flex-start' });
  const chips = sc.words.filter(w => w.role !== 'accent').map(w => {
    const h = w.role === 'hero', e = el('div', 'w' + (isEmoji(w.text) ? ' emo' : ''), chipsBox, { display: 'none', background: h ? T.hero : T.highlight, color: h ? T.cream : '#111', fontFamily: 'var(--f-chip)', fontWeight: 800, fontSize: px(h ? 40 : 28), padding: `${2 * U}px ${11 * U}px`, lineHeight: 1.25 }, esc(w.text));
    return { e, w };
  });
  const acc = sc.words.find(w => w.role === 'accent'), accE = acc && el('div', '', root, { position: 'absolute', left: .16 * W + 'px', top: .72 * H + 'px', fontFamily: 'var(--f-script)', fontStyle: 'italic', fontSize: px(50), color: T.cream, whiteSpace: 'nowrap', textShadow: '0 2px 12px rgba(0,0,0,.6)' }, esc(acc.text));
  const dock = el('div', '', root, { position: 'absolute', left: '50%', bottom: .045 * H + 'px', padding: px(7), display: 'flex', gap: px(9), background: 'rgba(255,255,255,.28)', border: '1px solid rgba(255,255,255,.35)', borderRadius: px(18), backdropFilter: `blur(${10 * U}px)` });
  ['📁', '📝', '🎵', '📷', '📕', '📅', '🎞️', '⚙️', '🗑️'].forEach(g => el('div', 'emo', dock, { width: px(34), height: px(34), borderRadius: px(8), background: 'rgba(250,250,252,.9)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: px(20) }, g));
  const cur = el('div', '', root, { position: 'absolute', width: px(16), height: px(22), background: '#fff', clipPath: 'polygon(0 0,0 100%,30% 75%,55% 100%,70% 92%,48% 68%,95% 68%)', filter: 'drop-shadow(0 2px 2px rgba(0,0,0,.6))' });
  S.ups.push(t => {
    bg.style.transform = `scale(${1 + .06 * prog(t, S.ts, S.te - S.ts, E.lin)})`;
    wins.forEach(([w, d], i) => { const p = prog(t, S.ts + d + .05, .45, E.outCubic); w.style.opacity = p; w.style.transform = `scale(${lerp(.88, 1, p)}) translateY(${Math.sin(t * .9 + i) * 3 * U}px)`; w.style.filter = `blur(${(1 - p) * 10 * U}px)`; });
    chips.forEach(o => reveal(o.e, t, o.w.t, { display: 'block', rise: 10, extra: o.w.role === 'hero' ? `scale(${1 + .04 * pulse(t)})` : '' }));
    if (accE) { const p = prog(t, acc.t, .6, E.outCubic); accE.style.clipPath = `inset(-20% ${(1 - p) * 100}% -20% -5%)`; accE.style.opacity = t >= acc.t ? 1 : 0; }
    const dp = prog(t, S.ts + .2, .6, E.outBack); dock.style.transform = `translate(-50%,${(1 - dp) * 90 * U}px)`;
    const cp = prog(t, S.ts + .6, 1.1, E.inOut); cur.style.left = lerp(.45 * W, .6 * W, cp) + 'px'; cur.style.top = lerp(.4 * H, .66 * H, cp) + 'px'; cur.style.opacity = clamp((t - S.ts - .5) / .2) * clamp((S.te - t) / .5);
  });
  stickers(S, 36);
}

/* =================== TEMPLATE D — Halftone Circle =================== */
function sceneD(S) {
  const { root, sc } = S, ph = sc.photos || [], d = Math.min(W, H) * .58, cx = W / 2, cy = H * .52;
  root.style.background = T.paper;
  el('div', 'abs', root, { background: 'radial-gradient(ellipse at center,transparent 55%,rgba(90,60,30,.38))' });
  const ring = el('div', '', root, { position: 'absolute', left: cx - d / 2 + 'px', top: cy - d / 2 + 'px', width: d + 'px', height: d + 'px' });
  for (let i = 0; i < 36; i++) el('div', '', ring, { position: 'absolute', left: '50%', top: '50%', width: d * .055 + 'px', height: d * .15 + 'px', marginLeft: -d * .0275 + 'px', marginTop: -d * .075 + 'px', border: `${1.6 * U}px solid #5a4630`, borderRadius: '50%', transform: `rotate(${i * 10}deg) translateY(${-d * .66}px)` });
  const dots = el('div', '', root, { position: 'absolute', left: cx - d * .56 + 'px', top: cy - d * .56 + 'px', width: d * 1.12 + 'px', height: d * 1.12 + 'px', borderRadius: '50%', border: `${3 * U}px dotted #6b5a44` });
  const circ = el('div', '', root, { position: 'absolute', left: cx - d / 2 + 'px', top: cy - d / 2 + 'px', width: d + 'px', height: d + 'px', borderRadius: '50%', overflow: 'hidden', background: '#fff' });
  photoBox(circ, ph[0], 'halftone', { width: '100%', height: '100%' });
  const body = sc.words, acW = body.find(w => w.role === 'accent'), last = acW || (body.length >= 3 && body[body.length - 1].role === 'body' ? body[body.length - 1] : null);
  const txt = el('div', '', root, { position: 'absolute', left: '5%', top: cy - d * .36 + 'px', width: '90%', display: 'flex', flexWrap: 'wrap', justifyContent: 'center', alignItems: 'center', gap: `0 ${.2 * 54 * U}px`, textAlign: 'center', fontFamily: 'var(--f-hero)', textTransform: 'uppercase', color: T.hero, fontSize: px(56), lineHeight: 1.08, textShadow: outline(T.ink) });
  const sp = body.filter(w => w !== last && w.role !== 'accent').map(w => {
    const h = w.role === 'hero', e = el('span', 'w' + (isEmoji(w.text) ? ' emo' : ''), txt, { display: 'none', position: 'relative', isolation: 'isolate', fontSize: h ? '1.3em' : '1em', margin: 0 }, esc(w.text));
    if (h) el('div', '', e, { position: 'absolute', left: '-4%', right: '-4%', top: '16%', bottom: '10%', background: '#111', zIndex: -1, transform: 'rotate(-2.2deg)', clipPath: torn });
    return { e, w };
  });
  const lab = last && el('div', '', root, { position: 'absolute', left: cx - d * .12 + 'px', top: cy + d * .26 + 'px', background: T.label, padding: `${4 * U}px ${14 * U}px`, fontFamily: 'var(--f-label)', fontSize: px(24), color: '#1a1410', clipPath: torn, transform: 'rotate(-3deg)', display: 'none' }, esc(last.text));
  const defs = ['🔥', '🚨', '📢', '👀', '⛓️', '🥀', '😶', '🚓', '💵', '🧯', '🙊', '🤐'];
  const mine = (sc.stickers || []).map(s => s.emoji); const pool = mine.concat(defs.filter(x => !mine.includes(x)));
  const em = pool.slice(0, 12).map((g, i) => ({ g, i, e: el('div', 'emo', root, { position: 'absolute', fontSize: px(32), opacity: 0 }, g) }));
  const pols = [polaroid(root, ph[1], { left: px(-14), top: px(-12), width: px(130), height: px(100) }, -8), polaroid(root, ph[2], { left: .78 * W + 'px', top: .62 * H + 'px', width: px(150), height: px(120) }, 6)];
  const fire = el('div', 'emo', root, { position: 'absolute', left: .1 * W + 'px', bottom: px(-30), fontSize: px(150) }, '🔥');
  S.ups.push(t => {
    ring.style.transform = `rotate(${(t - S.ts) * 6}deg)`; dots.style.transform = `rotate(${-(t - S.ts) * 4}deg)`;
    const cp = prog(t, S.ts + .05, .55, E.outBack); circ.style.transform = `scale(${lerp(.6, 1, cp) * (1 + .012 * pulse(t))})`; circ.style.opacity = clamp(cp * 1.5); ring.style.opacity = dots.style.opacity = clamp(cp * 1.5);
    sp.forEach(o => reveal(o.e, t, o.w.t, { rise: 22, dur: .26, blur: 3, extra: o.w.role === 'hero' ? `rotate(-2deg) scale(${1 + .04 * pulse(t)})` : '' }));
    if (lab) { lab.style.display = t >= last.t ? 'block' : 'none'; lab.style.opacity = clamp((t - last.t) / .15); }
    em.forEach(o => { const top = o.i % 2 === 0; const k = Math.floor(o.i / 2); const x = (.2 + k * .125) * W, y = (top ? .04 : .86) * H; const p = prog(t, S.ts + .25 + o.i * .06, .4, E.outBack); o.e.style.left = x + 'px'; o.e.style.top = y + Math.sin(t * 3 + o.i) * 3 * U + 'px'; o.e.style.opacity = p; o.e.style.transform = `scale(${p})`; });
    pols[0].style.transform = `translate(${(1 - prog(t, S.ts + .3, .6, E.outBack)) * -160 * U}px,0) rotate(-8deg)`; pols[1].style.transform = `translate(${(1 - prog(t, S.ts + .45, .6, E.outBack)) * 220 * U}px,0) rotate(6deg)`;
    fire.style.transform = `translateY(${(1 - prog(t, S.ts + .6, .8, E.outCubic)) * 190 * U}px) scale(${1 + .06 * Math.sin(t * 9)})`;
  });
}

/* =================== TEMPLATE E — Cinematic Dark =================== */
function sceneE(S) {
  const { root, sc } = S, ph = sc.photos || [], r = rng(5);
  root.style.background = '#000';
  const bg = photoBox(root, ph[0], 'red', { position: 'absolute', left: '-8%', top: '-8%', width: '116%', height: '116%' });
  el('div', 'abs', root, { background: 'radial-gradient(ellipse at 60% 55%,rgba(255,60,30,.22),transparent 60%),linear-gradient(180deg,rgba(0,0,0,.55),transparent 35%,rgba(0,0,0,.65))' });
  const pol = polaroid(root, ph[1], { left: .53 * W + 'px', top: -.03 * H + 'px', width: px(130), height: px(150) }, 5, 'card');
  const cyan = el('div', '', root, { position: 'absolute', left: .38 * W + 'px', top: .34 * H + 'px', width: px(2), height: .34 * H + 'px', background: '#3de0ff', filter: `blur(${U}px)` });
  const nb = 9, bars = Array.from({ length: nb }, (_, i) => el('div', '', root, { position: 'absolute', top: 0, height: '100%', left: (.1 + i * .098) * W + 'px', width: px(14), background: 'linear-gradient(90deg,#050505,#262626 45%,#050505)', boxShadow: '0 0 12px rgba(0,0,0,.8)' }));
  const hw = heroOf(sc) || sc.words[sc.words.length - 1];
  const small = el('div', '', root, { position: 'absolute', left: .09 * W + 'px', top: .11 * H + 'px', width: .42 * W + 'px', fontFamily: 'var(--f-serif)', color: T.cream, fontSize: px(46), lineHeight: 1.08, textShadow: '0 0 18px rgba(255,70,40,.35)' });
  const sp = spans(small, sc.words.filter(w => w !== hw), { display: 'none' });
  const hero = el('div', '', root, { position: 'absolute', left: 0, width: '100%', top: .56 * H + 'px', textAlign: 'center', fontFamily: 'var(--f-serif)', color: T.cream, whiteSpace: 'nowrap', fontSize: px(fitSize(hw.text, 124, .9 * W / U, .5)), textShadow: '0 0 30px rgba(255,70,40,.5)', letterSpacing: '-.02em' }, esc(hw.text));
  const chain = el('div', 'emo', root, { position: 'absolute', left: .5 * W + 'px', top: .27 * H + 'px', fontSize: px(40), opacity: 0 }, '⛓️');
  S.ups.push(t => {
    bg.style.transform = `scale(${1.02 + .12 * prog(t, S.ts, S.te - S.ts, E.lin)}) translate(${Math.sin(t * .5) * 6 * U}px,0)`;
    bars.forEach((b, i) => b.style.transform = `translateX(${Math.sin(t * .4 + i) * 1.5 * U}px)`);
    cyan.style.opacity = .15 + .35 * Math.abs(Math.sin(t * 7.3) * Math.sin(t * 2.1));
    pol.style.transform = `translateY(${(1 - prog(t, S.ts + .4, .7, E.outBack)) * -200 * U}px) rotate(5deg)`;
    sp.forEach(o => reveal(o.e, t, o.w.t, { rise: 10, blur: 8, display: 'inline-block' }));
    const p = prog(t, hw.t, 1.2, E.outCubic);
    hero.style.opacity = p; hero.style.filter = `blur(${(1 - p) * 24 * U}px)`; hero.style.transform = `scale(${lerp(.85, 1, p) * (1 + .015 * pulse(t))})`;
    chain.style.opacity = t >= hw.t - .3 ? .55 + .45 * Math.abs(Math.sin(t * 3)) : 0; chain.style.transform = `rotate(${Math.sin(t * 2) * 8}deg)`;
  });
  stickers(S, 36);
}

/* =================== susun scene + overlay global =================== */
const BUILD = { A: sceneA, B: sceneB, C: sceneC, D: sceneD, E: sceneE };
const scenes = P.scenes.map((sc, i) => {
  const root = el('div', 'scene', stage); root.style.display = 'none';
  const last = i === P.scenes.length - 1;
  const S = { root, sc, ups: [], ts: sc.start - (i ? .25 : 0), te: sc.end + (last ? 0 : .25) };
  (BUILD[sc.template] || sceneA)(S); return S;
});
const foot = el('div', '', stage, { position: 'absolute', left: 0, bottom: px(11), width: '100%', display: 'flex', justifyContent: 'space-between', padding: `0 ${22 * U}px`, fontSize: px(10), fontWeight: 500, letterSpacing: '.01em', pointerEvents: 'none', textShadow: '0 1px 3px rgba(0,0,0,.45)' });
const fl = el('span', '', foot, {}, esc(M.artist || '')), fc = el('span', '', foot, {}, esc([M.title, M.album].filter(Boolean).join('  ·  '))), fr = el('span', '', foot, {}, M.year ? '©' + esc(M.year) : '');
const rec = el('div', '', stage, { position: 'absolute', right: px(26), top: px(16), width: px(8), height: px(8), borderRadius: '50%', background: '#ff2a1a', boxShadow: '0 0 8px #ff2a1a' });
const grain = el('div', '', stage, { position: 'absolute', left: '-10%', top: '-10%', width: '120%', height: '120%', opacity: .07, mixBlendMode: 'overlay', pointerEvents: 'none',
  backgroundImage: `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='200' height='200' filter='url(%23n)'/></svg>")` });
const fade = el('div', '', stage, { position: 'absolute', left: 0, top: 0, width: '100%', height: '100%', background: '#000', pointerEvents: 'none', opacity: 0 });

window.seek = t => {
  let active = scenes[0];
  scenes.forEach((S, i) => {
    const vis = t >= S.ts && t <= S.te; S.root.style.display = vis ? 'block' : 'none';
    if (!vis) return;
    if (t >= S.sc.start && t < S.sc.end) active = S;
    const inP = i === 0 ? 1 : clamp((t - S.ts) / .5), outP = i === scenes.length - 1 ? 1 : clamp((S.te - t) / .5), v = Math.min(inP, outP);
    S.root.style.opacity = v; S.root.style.filter = v < 1 ? `blur(${(1 - v) * 14 * U}px)` : 'none';
    S.ups.forEach(f => f(t));
  });
  const dark = active.sc.template === 'D'; const col = dark ? 'rgba(58,40,24,.9)' : 'rgba(255,255,255,.85)';
  foot.style.color = col; foot.style.textShadow = dark ? 'none' : '0 1px 3px rgba(0,0,0,.45)';
  fc.style.opacity = (active.sc.template === 'C') ? 0 : 1;
  rec.style.opacity = .35 + .65 * Math.abs(Math.sin(Math.PI * t));
  grain.style.transform = `translate(${(Math.floor(t * 24) * 37) % 60}px,${(Math.floor(t * 24) * 53) % 60}px)`;
  fade.style.opacity = clamp((t - (V.duration - .5)) / .5);
  return true;
};
window.ready = (async () => {
  await Promise.all([...used].map(u => new Promise(r => { const i = new Image(); i.onload = i.onerror = () => r(); i.src = u; })));
  const fams = (T.fontFamilies || []);
  await Promise.all(fams.map(f => document.fonts.load(`800 40px "${f}"`).catch(() => 0)));
  await document.fonts.ready; window.seek(0); return true;
})();
})();
