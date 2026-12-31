/* The token machine: a language model drawn as a board of tubes and knobs, in ten scenes ("stages" in the names of the code).
   Part 1 (TM) is the small real model behind the picture: 108 weights, trained by gradient descent.
   Part 2 (TMA) draws the ten scenes on a canvas, frame by frame.
   Part 3 (TMPlayer) is the player and Part 4 (TMLab) the hands-on helper that the pages of lesson 5.1 use.
   Every colour comes from the table PAL: one entry for the dark look of the site and one for the light look. */
var TM = (function () {
  var TOK = ['The', 'cat', 'sat', 'on', 'the', 'mat'];
  var SUCC = ['cat', 'sat', 'on', 'the', 'mat', 'stop'];
  var BIN = ['on', 'stop', 'cat', 'mat', 'the', 'sat'];
  var N = 6, RHO = 0.4, LO = -2, HI = 2.6;
  function Z() { var a = []; for (var i = 0; i < N; i++) a.push(0); return a; }
  function rng(seed) { var a = seed >>> 0; return function () { a |= 0; a = a + 0x6D2B79F5 | 0; var t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  function softmax(r) { var m = Math.max.apply(null, r), e = r.map(function (v) { return Math.exp(v - m); }), s = 0, i; for (i = 0; i < e.length; i++) s += e[i]; return e.map(function (v) { return v / s; }); }
  function probs(th) { return [th[0].map(softmax), th[1].map(softmax), th[2].map(softmax)]; }   // [E, W1, W2] as shares
  function target(n) { return BIN.indexOf(SUCC[n - 1]); }
  function weights(n) { var w = [], s = 0, i; for (i = 0; i < n; i++) { w[i] = Math.pow(RHO, n - 1 - i); s += w[i]; } return w.map(function (v) { return v / s; }); }
  function mul(v, M) { var o = Z(); for (var i = 0; i < N; i++) if (v[i]) for (var j = 0; j < N; j++) o[j] += v[i] * M[i][j]; return o; }
  function forward(P, n) { var w = weights(n), v0 = Z(); for (var i = 0; i < n; i++) v0[i] = w[i]; var a = mul(v0, P[0]), b = mul(a, P[1]), q = mul(b, P[2]); return { v0: v0, a: a, b: b, q: q }; }
  function predict(th, n) { return forward(probs(th), n).q; }
  function tokenDist(P, i) { var v = Z(); v[i] = 1; return mul(mul(mul(v, P[0]), P[1]), P[2]); }
  function grad(th, n) { // exact gradient of -log q[target] with respect to every weight's logit
    var P = probs(th), f = forward(P, n), t = target(n), gq = -1 / f.q[t], gb = [], ga = [], i, j, k, G = [[], [], []];
    for (k = 0; k < N; k++) gb[k] = P[2][k][t] * gq;
    for (j = 0; j < N; j++) { ga[j] = 0; for (k = 0; k < N; k++) ga[j] += P[1][j][k] * gb[k]; }
    function back(p, up) { var s = 0, m, o = []; for (m = 0; m < N; m++) s += p[m] * up[m]; for (m = 0; m < N; m++) o[m] = p[m] * (up[m] - s); return o; }
    for (k = 0; k < N; k++) { var u2 = Z(); u2[t] = f.b[k] * gq; G[2][k] = back(P[2][k], u2); }
    for (j = 0; j < N; j++) G[1][j] = back(P[1][j], gb.map(function (v) { return f.a[j] * v; }));
    for (i = 0; i < N; i++) G[0][i] = back(P[0][i], ga.map(function (v) { return f.v0[i] * v; }));
    return { G: G, loss: -Math.log(f.q[t]), q: f.q };
  }
  function clone(th) { return th.map(function (M) { return M.map(function (r) { return r.slice(); }); }); }
  function step(th, samples, lr) {
    var out = clone(th), acc = clone(th).map(function (M) { return M.map(function (r) { return r.map(function () { return 0; }); }); }), loss = 0;
    samples.forEach(function (n) { var g = grad(th, n); loss += g.loss; for (var l = 0; l < 3; l++) for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) acc[l][i][j] += g.G[l][i][j]; });
    for (var l = 0; l < 3; l++) for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) out[l][i][j] = Math.min(HI, Math.max(LO, th[l][i][j] - lr * acc[l][i][j] / samples.length));
    return { th: out, loss: loss / samples.length };
  }
  function init(seed) { var r = rng(seed), th = [[], [], []]; for (var l = 0; l < 3; l++) for (var i = 0; i < N; i++) { th[l][i] = []; for (var j = 0; j < N; j++) th[l][i][j] = (r() * 2 - 1) * 1.3; } return th; }
  var ALL = [1, 2, 3, 4, 5, 6];
  function meanLoss(th) { var s = 0; ALL.forEach(function (n) { s += grad(th, n).loss; }); return s / ALL.length; }
  function lerpTh(a, b, u) { return a.map(function (M, l) { return M.map(function (r, i) { return r.map(function (v, j) { return v + (b[l][i][j] - v) * u; }); }); }); }
  return { Z: Z, LO: LO, HI: HI, TOK: TOK, SUCC: SUCC, BIN: BIN, N: N, rng: rng, probs: probs, forward: forward, predict: predict, tokenDist: tokenDist, target: target, weights: weights, grad: grad, step: step, init: init, clone: clone, lerpTh: lerpTh, meanLoss: meanLoss, ALL: ALL };
})();
if (typeof module !== 'undefined') module.exports = TM;

// The token machine. Every tube has a knob, and the knob's setting is that tube's weight. A pass is ONE calculation:
// each number goes down every tube below it, scaled by that tube's knob, and each node adds up what arrives.
// Nothing is poured and nothing is random in a pass: the same settings always give the same scores.
// core.js holds what every stage shares; one file per stage follows; tail.js closes the module.
var TMA = (function () {
  'use strict';
  var W = 1280, H = 720, PI = Math.PI, TAU = PI * 2, SEED = 29, N = TM.N, MID = (N - 1) / 2;
  // ---------- colours ----------
  // One row per role: [dark look, light look]. An entry is a colour token of the site, a colour of this film, or a mix:
  // [entry, entry, share of the second]. theme() works the table out into C, as #rrggbb, for the look that is on.
  // Meaning is the same in both looks: green is right or open, coral is wrong or close, teal is locked or north-south,
  // amber is a knob's setting or a link between GPUs, gold is what is picked. The F entries are for solid shapes.
  var PAPER = ['--bg', '--bg-card', 0.5], INK = ['--text', '--s2', 0.5];   // the two ends of the light look
  function ink(u) { return [PAPER, INK, u]; }
  var PAL = {
    bg: ['#0A0F1F', PAPER], text: ['--text', '--text'], dim: ['--text-dim', '--text-dim'], faint: ['--text-faint', '--text-faint'],
    grid: ['#FFFFFF', '--text'], gloss: ['#FFFFFF', '--bg-elevated'], spark: ['#FFFFFF', '--text'],
    amber: [['--warn', '--c4', 0.35], ['--warn', '--c4', 0.25]], amberF: [['--warn', '--c4', 0.35], '--c4'],
    gold: ['--warn', '--warn'], goldF: ['--warn', '--c4'], onGold: ['#0A0F1F', '--text'],
    halo: [['--warn', '--text', 0.5], '--c4'], hot: [['--warn', '--text', 0.5], '--warn'],
    teal: ['--s3', '--s3'], tealLow: ['#3D8F88', [PAPER, '--s3', 0.6]], coral: ['--bad', '--bad'], green: ['--good', '--good'], link: ['--s2', '--s2'],
    // surfaces, from the deepest up
    face: ['#080D1C', '--bg-elevated'], cover: ['#0D1428', '--bg-sunken'], inner: ['#0E1528', '--bg-elevated'], panel: ['#0F1730', '--bg-elevated'],
    plate: ['#131C36', '--bg-elevated'], tile: ['#1B2238', '--bg-elevated'], cell: ['#141C36', ink(0.08)], track: ['#1A2545', ink(0.15)], arc: ['#27335A', ink(0.2)],
    seg1: ['#22305C', ink(0.13)], seg2: ['#2A376A', ink(0.22)],
    // lines
    wall: ['#2B3858', ink(0.26)], line1: ['#34446B', ink(0.34)], line2: ['#42548A', ink(0.44)], line3: ['#56679C', ink(0.58)], pale: ['#AEB9DA', ink(0.8)],
    ghost: ['#C9D3F2', ink(0.55)], hatch: ['#788CC8', ink(0.8)], done: ['#8FA4E8', '--s2'],
    // tubes, and the light that runs through them: brighter in the dark, more ink on paper
    tube0: ['#1A2545', [PAPER, '--s2', 0.13]], tube1: ['#4F6ABA', [PAPER, '--s2', 0.5]], flash: ['#C8E0FF', ['--s2', '--text', 0.25]], wash: ['#96B9FF', '--s2'],
    dot1: ['#2C3A6B', ink(0.2)], dot2: ['#3A4C86', ink(0.32)], dot3: ['#5B76C8', [PAPER, '--s2', 0.62]],
    // the six tokens of the sentence
    k0: ['--s2', '--s2'], k1: ['--s4', '--s4'], k2: [['--s5', '--s6', 0.5], ['--s5', '--s6', 0.6]], k3: [['--warn', '--c4', 0.2], '--c4'], k4: ['--cyan', '--c2'], k5: ['--s1', '--s1']
  };
  var C = {}, TCOL = [], TRGB = [], T0, T1, LIT = 'lighter', HALO = 1, WASH = 1;   // how light is laid on: added in the dark, printed on paper
  function readToken(name) { // the value a token has now, as [r, g, b]
    if (window.LK && LK.c) return hex(LK.c(name));
    return hex(getComputedStyle(document.documentElement).getPropertyValue(name).trim());
  }
  function theme() {
    var side = document.documentElement.getAttribute('data-theme') === 'dark' ? 0 : 1, seen = {}, i;
    function val(e) { if (typeof e !== 'string') return mixA(val(e[0]), val(e[1]), e[2]); if (e.charAt(0) === '#') return hex(e); return seen[e] || (seen[e] = readToken(e)); }
    function toHex(a) { return '#' + a.map(function (v) { return ('0' + Math.round(v).toString(16)).slice(-2); }).join(''); }
    for (var role in PAL) C[role] = toHex(val(PAL[role][side]));
    for (i = 0; i < 6; i++) { TCOL[i] = C['k' + i]; TRGB[i] = hex(TCOL[i]); }
    T0 = hex(C.tube0); T1 = hex(C.tube1); LIT = side ? 'multiply' : 'lighter'; HALO = side ? 1.4 : 1; WASH = side ? 2.4 : 1;
  }
  // the typeface is the page's own, so the animation follows the site's look
  var FONT = (typeof window !== 'undefined' && window.TM_FONT) || "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif";
  function font(w, s) { return w + ' ' + s + 'px ' + FONT; }
  function clamp(x, a, b) { return x < a ? a : x > b ? b : x; }
  function c01(x) { return clamp(x, 0, 1); }
  function lerp(a, b, u) { return a + (b - a) * u; }
  function eio(u) { u = c01(u); return u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2; }
  function sm(u) { u = c01(u); return u * u * (3 - 2 * u); }
  function back(u) { u = c01(u); return 1 + 2.70158 * Math.pow(u - 1, 3) + 1.70158 * Math.pow(u - 1, 2); }
  function hex(h) { if (h.charAt(0) !== '#') return h.match(/[\d.]+/g).slice(0, 3).map(Number); return [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)]; }
  function css(a) { return 'rgb(' + Math.round(a[0]) + ',' + Math.round(a[1]) + ',' + Math.round(a[2]) + ')'; }
  function mixA(a, b, u) { return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)]; }
  function mix(h1, h2, u) { return css(mixA(hex(h1), hex(h2), c01(u))); }
  function rgba(h, a) { var c = hex(h); return 'rgba(' + c[0] + ',' + c[1] + ',' + c[2] + ',' + a + ')'; }
  function rr(ctx, x, y, w, h, r) { ctx.beginPath(); ctx.moveTo(x + r, y); ctx.arcTo(x + w, y, x + w, y + h, r); ctx.arcTo(x + w, y + h, x, y + h, r); ctx.arcTo(x, y + h, x, y, r); ctx.arcTo(x, y, x + w, y, r); ctx.closePath(); }
  function num(v) { var x = v * 100; return x >= 9.95 ? String(Math.round(x)) : x.toFixed(1); }
  function argmax(a) { var m = 0; for (var i = 1; i < a.length; i++) if (a[i] > a[m]) m = i; return m; }
  function commas(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

  // ---------- geometry: input tiles, two layers of 6 nodes, 6 word bins. Under every tile and node sits a plate of 6 knobs,
  // one per tube, so every node is joined to every node below and every join has its own setting ----------
  var XC = []; for (var c0 = 0; c0 < N; c0++) XC.push(280 + 158 * c0);
  var TRAY = { y: 84, w: 132, h: 44 }, YA = 238, YB = 388, BIN = { top: 532, bot: 598, hw: 38 }, RAIL_Y = 664, LIFT_X = 1190, PX = 106;
  var NR = 15, KS = 24, KR = 9.5, PW = 150, PH = 24, PY = [TRAY.y + TRAY.h / 2 + 3 + PH / 2, YA + NR + 3 + PH / 2, YB + NR + 3 + PH / 2], BX = -42;
  function ends(b, i, j) { var x = XC[i] + (j - MID) * KS, o = i - MID; return b === 0 ? [x, PY[0] + PH / 2, XC[j] + o * 4, YA - NR + 1] : b === 1 ? [x, PY[1] + PH / 2, XC[j] + o * 4, YB - NR + 1] : [x, PY[2] + PH / 2, XC[j] + o * 10, BIN.top + 1]; }
  function srcC(b, i) { return b === 0 ? [XC[i] + BX, TRAY.y] : [XC[i], b === 1 ? YA : YB]; }
  function dstC(b, j, o) { return b === 0 ? [XC[j], YA] : b === 1 ? [XC[j], YB] : [XC[j] + o * 10, BIN.top + 22]; }
  function BR(v) { return Math.min(14.5, 18 * Math.pow(Math.max(0, v), 1 / 3)); }   // a ball's volume is the number it carries
  function U(th, b, i, j) { return (th[b][i][j] - TM.LO) / (TM.HI - TM.LO); }      // a knob's setting, 0..1

  // ---------- the numbers ----------
  var TH0 = TM.init(SEED), TRAJ = (function () { var a = [TH0], th = TH0; for (var i = 0; i < 1500; i++) { th = TM.step(th, TM.ALL, 3).th; a.push(th); } return a; })(), THF = TRAJ[1500];
  function calc(th, n) { // every number of one pass, and how much of each came from which token (for the colours)
    var P = TM.probs(th), w = TM.weights(n), i, j, k, m, v0 = TM.Z(), c0 = [], a = TM.Z(), ca = [], b = TM.Z(), cb = [], q = TM.Z(), cq = [];
    for (i = 0; i < N; i++) { c0[i] = TM.Z(); if (i < n) { v0[i] = w[i]; c0[i][i] = w[i]; } }
    for (j = 0; j < N; j++) { ca[j] = TM.Z(); for (i = 0; i < n; i++) { ca[j][i] = v0[i] * P[0][i][j]; a[j] += ca[j][i]; } }
    for (k = 0; k < N; k++) { cb[k] = TM.Z(); for (j = 0; j < N; j++) for (i = 0; i < n; i++) cb[k][i] += ca[j][i] * P[1][j][k]; for (i = 0; i < n; i++) b[k] += cb[k][i]; }
    for (m = 0; m < N; m++) { cq[m] = TM.Z(); for (k = 0; k < N; k++) for (i = 0; i < n; i++) cq[m][i] += cb[k][i] * P[2][k][m]; for (i = 0; i < n; i++) q[m] += cq[m][i]; }
    return { P: P, n: n, val: [v0, a, b, q], comp: [c0, ca, cb, cq] };
  }
  function Pass(T, d, th, n) { var p = calc(th, n); p.T = T; p.d = d; p.end = T + 3 * d; return p; }
  function morph(A, B, t0, dur, t) { // every knob turns from A to B, in a wave from the top left to the bottom right
    return A.map(function (M, l) { return M.map(function (r, i) { return r.map(function (v, j) { return v + (B[l][i][j] - v) * eio((t - t0 - 0.22 * l - 0.035 * (i + j)) / (dur - 0.8)); }); }); });
  }
  function Feedback(T, d, from, to, n) { // the message that goes back up: how far each knob is about to be turned
    var D = [], mx = 1e-9, l, i, j; for (l = 0; l < 3; l++) { D[l] = []; for (i = 0; i < N; i++) { D[l][i] = []; for (j = 0; j < N; j++) { D[l][i][j] = to[l][i][j] - from[l][i][j]; mx = Math.max(mx, Math.abs(D[l][i][j])); } } }
    return { T: T, d: d, D: D, max: mx, n: n, from: from, to: to, end: T + 3 * d };
  }
  var U1 = 0.1, U2 = 0.2, U3 = 0.84, FILL = 0.86;
  function shown(st, L, t) { // what the nodes of layer L (0, 1) or the bins (2) hold at time t
    var cur = null, prev = null, u = 0, i, j, m, a0c = 0, al = 1;
    for (i = 0; i < st.passes.length; i++) { var p = st.passes[i], a0 = p.T + L * p.d + FILL * p.d; if (t >= a0) { prev = cur; cur = p; a0c = a0; u = eio((t - a0) / ((1 - FILL) * p.d)); } }
    if (!cur) return null;
    if (st.clears) for (i = 0; i < st.clears.length; i++) { var ct = st.clears[i]; if (ct > a0c && t >= ct) { al = 1 - c01((t - ct) / 0.5); prev = null; } else if (ct <= a0c && prev && ct > prev.T) prev = null; }
    if (al <= 0) return null;
    var V = cur.val[L + 1], Cm = cur.comp[L + 1], done = cur.T + (L + 1) * cur.d;
    if (u >= 1) return { val: V, comp: Cm, fresh: c01(1 - (t - done) / 0.8), u: 1, first: !prev, al: al };
    var val = [], comp = [];
    for (j = 0; j < N; j++) { val[j] = lerp(prev ? prev.val[L + 1][j] : 0, V[j], u); comp[j] = []; for (m = 0; m < N; m++) comp[j][m] = lerp(prev ? prev.comp[L + 1][j][m] : 0, Cm[j][m], u); }
    return { val: val, comp: comp, fresh: 1, u: u, first: !prev, al: al };
  }

  // ---------- backdrop ----------
  var bgCanvas = null, DPR = 1, SNAP = null, SNAP9 = null, DOTS = {};
  function prepare(dpr) { // reads the colours of the look that is on and forgets the pictures drawn in the other one
    DPR = dpr; theme(); SNAP = null; SNAP9 = null; DOTS = {}; bgCanvas = document.createElement('canvas'); bgCanvas.width = Math.round(W * dpr); bgCanvas.height = Math.round(H * dpr); var c = bgCanvas.getContext('2d'); c.scale(dpr, dpr);
    c.fillStyle = C.bg; c.fillRect(0, 0, W, H); c.fillStyle = rgba(C.grid, 0.05); for (var y = 20; y < H; y += 40) for (var x = 20; x < W; x += 40) c.fillRect(x, y, 1.5, 1.5); }
  function drawFrameOfBoard(ctx, st) { // the return rail (only where a winner goes back to the context), the empty trays, the side labels
    var i;
    if (st.rail) { ctx.strokeStyle = C.line1; ctx.lineWidth = 2; ctx.setLineDash([3, 9]); ctx.lineCap = 'round';
      ctx.beginPath(); ctx.moveTo(XC[0], RAIL_Y); ctx.lineTo(LIFT_X, RAIL_Y); ctx.lineTo(LIFT_X, TRAY.y); ctx.lineTo(XC[N - 1] + TRAY.w / 2 + 8, TRAY.y); ctx.stroke(); ctx.setLineDash([]);
      ctx.strokeStyle = C.line2;
      var chev = function (x, y, dx, dy) { ctx.beginPath(); ctx.moveTo(x - dx * 5 - dy * 5, y - dy * 5 - dx * 5); ctx.lineTo(x + dx * 2, y + dy * 2); ctx.lineTo(x - dx * 5 + dy * 5, y - dy * 5 + dx * 5); ctx.stroke(); };
      for (var cx = 404; cx < 1150; cx += 236) chev(cx, RAIL_Y, 1, 0);
      for (var cy = 560; cy > 150; cy -= 140) chev(LIFT_X, cy, 0, -1); }
    ctx.lineCap = 'round'; ctx.setLineDash([5, 6]); ctx.strokeStyle = C.line1; ctx.lineWidth = 1.5;
    for (i = 0; i < N; i++) { rr(ctx, XC[i] - TRAY.w / 2, TRAY.y - TRAY.h / 2, TRAY.w, TRAY.h, 11); ctx.stroke(); }
    ctx.setLineDash([]);
    var il = st.inLabel || ['INPUT', 'TOKENS'];
    ctx.fillStyle = C.dim; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.font = font(700, 12);
    ctx.fillText(il[0], PX, TRAY.y - 8); ctx.fillText(il[1], PX, TRAY.y + 8);
    if (st.rail) { ctx.fillStyle = C.faint; ctx.save(); ctx.translate(LIFT_X + 22, 390); ctx.rotate(-PI / 2); ctx.font = font(500, 12); ctx.fillText('the winner returns to the context', 0, 0); ctx.restore(); }
  }

  // ---------- a small picture (a phone) ----------
  // The words that matter are drawn larger: tokens, word bins, scores, the title and the counter. The caption is left to the page.
  var BIG = false;
  function setBig(on) { BIG = !!on; SNAP = null; }
  function sz(normal, big) { return BIG ? big : normal; }

  // ---------- parts ----------
  function drawBand(ctx, b, P, rows, env, hi) { // thin tubes first, wide ones on top; a tube is as wide as its knob is open
    var L = [], q, j; for (q = 0; q < rows.length; q++) for (j = 0; j < N; j++) L.push([P[b][rows[q]][j], rows[q], j]);
    L.sort(function (x, y) { return x[0] - y[0]; }); ctx.lineCap = 'round'; var HL = [];
    for (q = 0; q < L.length; q++) { var sh = L[q][0], g = ends(b, L[q][1], L[q][2]), w = 1 + 12 * Math.pow(sh, 0.75), rt = Math.sqrt(sh);
      ctx.beginPath(); ctx.moveTo(g[0], g[1]); ctx.lineTo(g[2], g[3]); ctx.lineWidth = w; ctx.strokeStyle = css(mixA(T0, T1, rt)); ctx.stroke();
      if (env > 0) { ctx.strokeStyle = rgba(C.flash, env * (0.2 + 0.6 * rt)); ctx.stroke(); }
      if (hi && hi.b === b && hi.i === L[q][1]) HL.push([hi.sel === L[q][2] ? 1 : 0, g, w, rt]); }
    HL.sort(function (x, y) { return x[0] - y[0]; });   // the picked-out node's own tubes go on top, the selected one last
    for (q = 0; q < HL.length; q++) { var h = HL[q], on = h[0] === 1; ctx.beginPath(); ctx.moveTo(h[1][0], h[1][1]); ctx.lineTo(h[1][2], h[1][3]); ctx.lineWidth = h[2] + (on ? 2.5 : 1); ctx.strokeStyle = on ? rgba(C.gold, hi.a) : css(mixA(mixA(T0, T1, h[3]), hex(C.gold), hi.a * (0.3 + 0.3 * h[3]))); ctx.stroke(); }
  }
  function ball(ctx, x, y, r, comp, al) { // a ball coloured by the tokens it came from
    if (r < 0.45 || al <= 0) return; var tot = 0, i, mx = 0, parts = 0, a = -PI / 2;
    for (i = 0; i < N; i++) { tot += comp[i]; if (comp[i] > comp[mx]) mx = i; } if (tot <= 0) return;
    for (i = 0; i < N; i++) if (comp[i] / tot > 0.03) parts++;
    ctx.save(); ctx.globalAlpha *= al; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU);
    if (parts < 2) { ctx.fillStyle = TCOL[mx]; ctx.fill(); }
    else if (r < 4.2) { var cm = [0, 0, 0]; for (i = 0; i < N; i++) { cm[0] += TRGB[i][0] * comp[i] / tot; cm[1] += TRGB[i][1] * comp[i] / tot; cm[2] += TRGB[i][2] * comp[i] / tot; } ctx.fillStyle = css(cm); ctx.fill(); }
    else { ctx.fillStyle = TCOL[mx]; ctx.fill(); for (i = 0; i < N; i++) { var da = TAU * comp[i] / tot; if (da > 0.002) { ctx.beginPath(); ctx.moveTo(x, y); ctx.arc(x, y, r, a, a + da + 0.02); ctx.closePath(); ctx.fillStyle = TCOL[i]; ctx.fill(); } a += da; } ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); }
    ctx.lineWidth = r < 3 ? 0.8 : 1.3; ctx.strokeStyle = rgba(C.bg, 0.9); ctx.stroke();
    if (r > 2.4) { ctx.globalAlpha *= 0.5; ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.32, r * 0.3, 0, TAU); ctx.fillStyle = C.gloss; ctx.fill(); }
    ctx.restore();
  }
  function dot(ctx, x, y, r, col, al) { if (r < 0.4 || al <= 0) return; ctx.save(); ctx.globalAlpha *= al; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = col; ctx.fill(); ctx.lineWidth = r < 3 ? 0.8 : 1.3; ctx.strokeStyle = rgba(C.bg, 0.9); ctx.stroke();
    if (r > 2.4) { ctx.globalAlpha *= 0.5; ctx.beginPath(); ctx.arc(x - r * 0.3, y - r * 0.32, r * 0.3, 0, TAU); ctx.fillStyle = C.gloss; ctx.fill(); } ctx.restore(); }
  // a dial: the needle and the arc show the setting. km (optional): lock 0..1 turns the arc teal, blank 0..1 empties it,
  // tint/ta colour the rim (feedback), mark is the setting the knob is about to be turned to
  function knob(ctx, x, y, r, u, glow, sel, km) {
    var s = r / 9.5, a0 = 0.75 * PI, lock = km && km.lock ? km.lock : 0, blank = km && km.blank ? km.blank : 0, ta = km && km.ta ? km.ta : 0;
    if (blank > 0) u = lerp(u, 0.5, blank);
    var a1 = a0 + 1.5 * PI * c01(u), base = lock > 0 ? mix(C.amberF, C.teal, lock) : C.amberF;
    if (glow > 0) { ctx.beginPath(); ctx.arc(x, y, r + 5 * s, 0, TAU); ctx.fillStyle = rgba(C.halo, 0.34 * HALO * glow); ctx.fill(); }
    if (ta > 0) { ctx.beginPath(); ctx.arc(x, y, r + 4.5 * s, 0, TAU); ctx.fillStyle = rgba(km.tint, 0.3 * ta); ctx.fill(); }
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fillStyle = C.face; ctx.fill(); ctx.lineWidth = 1.1 * s; ctx.strokeStyle = glow > 0 ? mix(C.line2, C.hot, glow) : ta > 0 ? mix(C.line2, km.tint, ta) : C.line2; ctx.stroke();
    ctx.lineCap = 'butt'; ctx.lineWidth = 2.5 * s; ctx.beginPath(); ctx.arc(x, y, r - 2.3 * s, a0, a0 + 1.5 * PI); ctx.strokeStyle = C.arc; ctx.stroke();
    if (u > 0.004 && blank < 1) { if (blank > 0) ctx.globalAlpha *= 1 - blank; ctx.beginPath(); ctx.arc(x, y, r - 2.3 * s, a0, a1); ctx.strokeStyle = glow > 0 ? mix(base, C.hot, glow) : base; ctx.stroke(); if (blank > 0) ctx.globalAlpha /= 1 - blank; }
    var nc = blank > 0 ? mix(C.text, C.line3, blank) : C.text;
    ctx.lineCap = 'round'; ctx.lineWidth = 1.9 * s; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a1) * (r - 3.9 * s), y + Math.sin(a1) * (r - 3.9 * s)); ctx.strokeStyle = nc; ctx.stroke();
    ctx.beginPath(); ctx.arc(x, y, 1.6 * s, 0, TAU); ctx.fillStyle = nc; ctx.fill();
    if (ta > 0 && km.mark !== undefined) { var ub = c01(km.mark), ua = c01(u); if (Math.abs(ub - ua) > 0.004) { ctx.lineCap = 'butt'; ctx.beginPath(); ctx.arc(x, y, r + 2.9 * s, a0 + 1.5 * PI * Math.min(ua, ub), a0 + 1.5 * PI * Math.max(ua, ub)); ctx.lineWidth = 2.6 * s; ctx.strokeStyle = rgba(km.tint, ta); ctx.stroke(); ctx.lineCap = 'round'; } }
    if (sel > 0) { ctx.beginPath(); ctx.arc(x, y, r + 3.2 * s, 0, TAU); ctx.lineWidth = 2 * Math.max(1, s * 0.8); ctx.strokeStyle = rgba(C.gold, sel); ctx.stroke(); }
  }
  function drawPlates(ctx, b, th, P, rows, kg, hi, st, t, alphaOf) {
    for (var q = 0; q < rows.length; q++) { var i = rows[q], x = XC[i], gold = hi && hi.b === b && hi.i === i ? hi.a : 0, j, al = alphaOf ? alphaOf(i) : 1; if (al <= 0) continue;
      ctx.save(); if (al < 1) ctx.globalAlpha *= al;
      ctx.lineCap = 'butt'; ctx.strokeStyle = C.wall; ctx.beginPath();
      if (b === 0) { ctx.lineWidth = 30; ctx.moveTo(x, TRAY.y + TRAY.h / 2); ctx.lineTo(x, PY[0] - PH / 2 + 1); } else { ctx.lineWidth = 12; ctx.moveTo(x, (b === 1 ? YA : YB) + NR - 1); ctx.lineTo(x, PY[b] - PH / 2 + 1); } ctx.stroke();
      rr(ctx, x - PW / 2, PY[b] - PH / 2, PW, PH, 10); ctx.fillStyle = C.plate; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = gold > 0 ? mix(C.wall, C.gold, gold) : C.line1; ctx.stroke();
      for (j = 0; j < N; j++) knob(ctx, x + (j - MID) * KS, PY[b], KR, U(th, b, i, j), kg * (0.55 + 0.45 * Math.sqrt(P[b][i][j])), gold > 0 && hi.sel === j ? gold : 0, st.kmode ? st.kmode(t, b, i, j) : null);
      ctx.restore(); }
  }
  function drawNodes(ctx, SV, hi) {
    for (var l = 0; l < 2; l++) { var sv = SV[l], y = l ? YB : YA;
      for (var c = 0; c < N; c++) { var x = XC[c], fr = sv ? sv.fresh : 0;
        if (fr > 0) { ctx.beginPath(); ctx.arc(x, y, NR + 11, 0, TAU); ctx.fillStyle = rgba(C.halo, 0.16 * HALO * fr); ctx.fill(); }
        ctx.beginPath(); ctx.arc(x, y, NR, 0, TAU); ctx.fillStyle = C.inner; ctx.fill(); ctx.lineWidth = 1.6 + 0.8 * fr; ctx.strokeStyle = fr > 0 ? mix(C.line3, C.hot, fr) : C.line3; ctx.stroke();
        if (sv) { ball(ctx, x, y, BR(sv.val[c]), sv.comp[c], sv.al);
          ctx.globalAlpha = (sv.first ? sv.u : 1) * sv.al; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.font = font(600, 13); ctx.fillStyle = mix(C.dim, C.text, fr); ctx.fillText(num(sv.val[c]), x + NR + 6, y + 1); ctx.globalAlpha = 1; }
        if (hi && hi.l === l && hi.c === c) { ctx.beginPath(); ctx.arc(x, y, NR + 5, 0, TAU); ctx.lineWidth = 2.5; ctx.strokeStyle = rgba(C.gold, hi.a); ctx.stroke(); } } }
  }
  function pieces(ctx, p, s, u) { // one piece per tube: the number above, scaled by that tube's knob
    if (u < U1) return; var n = s === 0 ? p.n : N, L = [], i, j, q;
    for (i = 0; i < n; i++) for (j = 0; j < N; j++) { var r = BR(p.val[s][i] * p.P[s][i][j]); if (r >= 0.45) L.push([r, i, j]); }
    L.sort(function (a, b) { return b[0] - a[0]; });
    for (q = 0; q < L.length; q++) { i = L[q][1]; j = L[q][2]; var g = ends(s, i, j), x, y, al = 1, sc = 1, e;
      if (u < U2) { e = (u - U1) / (U2 - U1); x = g[0]; y = lerp(PY[s], g[1] + 3, e); sc = 0.4 + 0.6 * e; al = c01(e * 2.5); }
      else if (u < U3) { e = (u - U2) / (U3 - U2); e = 0.3 * e + 0.7 * sm(e); x = lerp(g[0], g[2], e); y = lerp(g[1] + 3, g[3], e); }
      else { e = (u - U3) / (1 - U3); var d = dstC(s, j, i - MID); x = lerp(g[2], d[0], e); y = lerp(g[3], d[1], e); al = 1 - c01((e - 0.4) / 0.6); sc = 1 - 0.25 * e; }
      if (s === 0 && p.old && i < p.old) al *= 0.3;   // kept from an earlier pass, not worked out again
      ball(ctx, x, y, L[q][0] * sc, p.comp[s][i], al); }
  }
  function backPieces(ctx, bk, b, u) { // feedback: one message per tube, travelling UP to its knob. Green: open a little. Coral: close a little.
    var n = b === 0 ? bk.n : N, i, j, L = [], q;
    for (i = 0; i < n; i++) for (j = 0; j < N; j++) L.push([Math.abs(bk.D[b][i][j]) / bk.max, i, j]);
    L.sort(function (a, c) { return a[0] - c[0]; });
    for (q = 0; q < L.length; q++) { i = L[q][1]; j = L[q][2]; var m = L[q][0], g = ends(b, i, j), r = 1.4 + 6.6 * Math.sqrt(m), al = 0.4 + 0.6 * Math.pow(m, 0.3), x, y, e;
      if (u < 0.12) { e = u / 0.12; x = g[2]; y = g[3]; r *= e; }
      else if (u < 0.86) { e = (u - 0.12) / 0.74; e = 0.3 * e + 0.7 * sm(e); x = lerp(g[2], g[0], e); y = lerp(g[3], g[1] + 3, e); }
      else { e = (u - 0.86) / 0.14; x = g[0]; y = lerp(g[1] + 3, PY[b], e); al *= 1 - e; r *= 1 - 0.4 * e; }
      dot(ctx, x, y, r, bk.D[b][i][j] > 0 ? C.green : C.coral, al); }
  }
  function drawTile(ctx, i, s, pulse) { // s: a appear, act 0..1 (an input, with its number), cov 0..1 (turned face down), ans (the covered answer), rev (uncovered, green)
    var col = TCOL[i], w = TRAY.w, h = TRAY.h, sc = 0.9 + 0.1 * s.a, act = s.act, cov = s.cov || 0, rev = s.rev || 0, down = cov > 0.5;
    ctx.save(); ctx.translate(XC[i], TRAY.y); ctx.scale(sc * (cov > 0 ? Math.max(0.02, Math.abs(Math.cos(PI * cov))) : 1), sc); ctx.globalAlpha *= s.dim ? s.a * (1 - 0.6 * s.dim) : s.a;
    rr(ctx, -w / 2, -h / 2, w, h, 11);
    if (down) { var an = s.ans || 0; ctx.fillStyle = C.cover; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = mix(C.line1, C.pale, an); ctx.stroke();
      ctx.save(); ctx.clip(); ctx.strokeStyle = rgba(C.hatch, 0.1 + 0.08 * an); ctx.lineWidth = 1.5; ctx.beginPath(); for (var hx = -w; hx < w; hx += 11) { ctx.moveTo(hx, h / 2); ctx.lineTo(hx + h, -h / 2); } ctx.stroke(); ctx.restore();
      ctx.fillStyle = mix(C.line2, C.text, an); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = font(650, sz(22, 32)); ctx.fillText('?', 0, 1); ctx.restore(); return; }
    ctx.fillStyle = C.plate; ctx.fill();
    if (act > 0) { ctx.fillStyle = rgba(col, (0.2 + 0.22 * pulse) * act); ctx.fill(); }
    if (rev > 0) { ctx.fillStyle = rgba(C.green, 0.16 * rev); ctx.fill(); }
    ctx.lineWidth = 2 + 1.5 * pulse * act; ctx.strokeStyle = rev > 0 ? mix(act >= 1 ? col : mix(C.line3, col, act), C.green, rev) : act >= 1 ? col : mix(C.line3, col, act); ctx.stroke();
    ctx.fillStyle = C.text; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.font = font(650, sz(22, 32)); ctx.fillText(TM.TOK[i], 14 * act, 1);
    if (act > 0) { if (act < 1) ctx.globalAlpha *= act; ctx.beginPath(); ctx.arc(BX, 0, 14.5, 0, TAU); ctx.fillStyle = rgba(C.face, 0.62); ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = rgba(C.grid, 0.18); ctx.stroke(); }
    ctx.restore();
  }
  function drawBins(ctx, st, t, sv) {
    var wn = st.win ? st.win(t) : null, dl = st.delta ? st.delta(t) : null, mk = st.marks ? st.marks(t) : null, b, i;
    for (b = 0; b < N; b++) { var x = XC[b], inner = BIN.bot - BIN.top - 6, tot = 0;
      rr(ctx, x - BIN.hw, BIN.top, BIN.hw * 2, BIN.bot - BIN.top, 9); ctx.fillStyle = C.inner; ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.wall; ctx.stroke();
      if (sv) { ctx.save(); ctx.globalAlpha *= sv.al; rr(ctx, x - BIN.hw + 4, BIN.top + 3, BIN.hw * 2 - 8, inner, 6); ctx.clip(); var y = BIN.bot - 3, sc = st.barFull || 0.56;
        for (i = N - 1; i >= 0; i--) { tot += sv.comp[b][i]; var hgt = Math.min(1, sv.comp[b][i] / sc) * inner; if (hgt > 0.2) { ctx.fillStyle = TCOL[i]; ctx.fillRect(x - BIN.hw + 4, y - hgt, BIN.hw * 2 - 8, hgt + 0.5); y -= hgt; } } ctx.restore(); }
      var isW = wn && wn.bin === b && wn.a > 0; if (isW) { var pu = 0.5 + 0.5 * Math.sin(t * 5.4); ctx.save(); ctx.globalAlpha *= wn.a; rr(ctx, x - BIN.hw - 4, BIN.top - 4, BIN.hw * 2 + 8, BIN.bot - BIN.top + 8, 12); ctx.lineWidth = 10 + 8 * pu; ctx.strokeStyle = rgba(C.gold, 0.12 + 0.2 * pu); ctx.stroke(); ctx.lineWidth = 3; ctx.strokeStyle = C.gold; ctx.stroke(); ctx.restore(); }
      var isT = mk && mk.tb === b && mk.ta > 0; if (isT) { var pg = 0.5 + 0.5 * Math.sin(t * 4.6); ctx.save(); ctx.globalAlpha *= mk.ta; rr(ctx, x - BIN.hw - 4, BIN.top - 4, BIN.hw * 2 + 8, BIN.bot - BIN.top + 8, 12); ctx.lineWidth = 9 + 6 * pg; ctx.strokeStyle = rgba(C.green, 0.1 + 0.16 * pg); ctx.stroke(); ctx.lineWidth = 3; ctx.strokeStyle = C.green; ctx.stroke(); ctx.restore(); }
      var word = TM.BIN[b]; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = isW ? mix(C.text, C.gold, wn.a) : isT ? mix(C.text, C.green, mk.ta) : C.text; ctx.font = font(650, sz(20, 30)); ctx.fillText(word, x, 619);
      if (word === 'stop') { var tw = ctx.measureText(word).width; rr(ctx, x - tw / 2 - 8, 619 - sz(14, 16), tw + 16, sz(28, 34), 8); ctx.lineWidth = 1.5; ctx.strokeStyle = C.line3; ctx.stroke(); }
      if (sv) { ctx.globalAlpha = (sv.first ? sv.u : 1) * sv.al; ctx.font = font(600, sz(14, 23)); ctx.fillStyle = isW ? mix(C.dim, C.gold, wn.a) : isT ? mix(C.dim, C.green, mk.ta) : C.dim; ctx.fillText(Math.round(tot * 100) + '%', x, sz(643, 650)); ctx.globalAlpha = 1;
        if (dl && dl.a > 0 && Math.abs(dl.d[b]) >= 0.02) { var up = dl.d[b] > 0, ax = x + sz(27, 38), ay = sz(643, 650) + (up ? -1 : 1) * 1.8 * Math.sin(t * 7.5); ctx.globalAlpha = dl.a; ctx.beginPath(); if (up) { ctx.moveTo(ax, ay - 6); ctx.lineTo(ax + 6, ay + 4); ctx.lineTo(ax - 6, ay + 4); } else { ctx.moveTo(ax, ay + 6); ctx.lineTo(ax + 6, ay - 4); ctx.lineTo(ax - 6, ay - 4); } ctx.closePath(); ctx.fillStyle = up ? C.green : C.coral; ctx.fill(); ctx.globalAlpha = 1; } } }
  }
  function tag(ctx, x, y, text, col, a, sz) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.font = font(700, sz || 11); var w = ctx.measureText(text).width + 16, h = sz > 14 ? 28 : 18; rr(ctx, x - w / 2, y - h / 2, w, h, h / 2); ctx.fillStyle = rgba(C.bg, 0.92); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = col; ctx.stroke(); ctx.fillStyle = col; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(text, x, y + 0.5); ctx.restore(); }
  function goldTile(ctx, x, y, sc, word, a, label, col) { // a token that has been picked: it lifts out of its bin and can travel
    if (a <= 0) return; col = col || C.gold; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(sc, sc); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    rr(ctx, -46, -19, 92, 38, 10); ctx.fillStyle = C.tile; ctx.fill(); ctx.fillStyle = rgba(col, 0.16); ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = col; ctx.stroke();
    ctx.fillStyle = C.text; ctx.font = font(650, sz(21, 29)); ctx.fillText(word, 0, 1);
    if (label) { rr(ctx, -44, -41, 88, 17, 8); ctx.fillStyle = rgba(C.bg, 0.88); ctx.fill(); ctx.fillStyle = col; ctx.font = font(700, 11); ctx.fillText(label, 0, -32); }
    ctx.restore();
  }
  function tripXY(b, slot, u) { // the way back: from above bin b, down to the rail, along it, up the lift, into tray "slot"
    var P = [[XC[b], BIN.top - 34], [XC[b], RAIL_Y], [LIFT_X, RAIL_Y], [LIFT_X, TRAY.y], [XC[slot], TRAY.y]], L = [], tot = 0, i;
    for (i = 0; i < 4; i++) { L[i] = Math.abs(P[i + 1][0] - P[i][0]) + Math.abs(P[i + 1][1] - P[i][1]); tot += L[i]; }
    var d = sm(u) * tot; for (i = 0; i < 4; i++) { if (d <= L[i] || i === 3) { var f = L[i] > 0 ? c01(d / L[i]) : 1; return [lerp(P[i][0], P[i + 1][0], f), lerp(P[i][1], P[i + 1][1], f)]; } d -= L[i]; }
  }
  function panelTitle(ctx, text, col, y) { ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = col; ctx.font = font(700, 13); ctx.fillText(text, PX, y); }

  // ---------- stages ----------
  function Stage(name) { this.name = name; this.dur = 37; this.caps = []; this.passes = []; this.rail = true; }
  var STAGES = [];

  // ---------- frame ----------
  function chrome(ctx, st, k, t) { // stage number and name, the counter top right, the caption
    var i; ctx.textBaseline = 'middle'; ctx.textAlign = 'center';
    ctx.beginPath(); ctx.arc(52, 32, 15, 0, TAU); ctx.fillStyle = C.text; ctx.fill();
    ctx.fillStyle = C.bg; ctx.font = font(800, k > 8 ? 14 : 17); ctx.fillText(String(k + 1), 52, 33);
    ctx.fillStyle = C.text; ctx.font = font(700, sz(23, 28)); ctx.textAlign = 'left'; ctx.fillText(st.name, 78, 33);
    var hud = st.hud ? st.hud(t) : null;
    if (hud) { ctx.textAlign = 'right'; ctx.fillStyle = C.dim; ctx.font = font(700, sz(12, 17)); ctx.fillText(hud[0], 1240, sz(22, 17)); ctx.fillStyle = hud[2] || C.text; ctx.font = font(700, sz(23, 30)); ctx.fillText(hud[1], 1240, 44); }
    if (!BIG) for (i = 0; i < st.caps.length; i++) { var cap = st.caps[i]; if (t < cap[0] || t > cap[1]) continue; ctx.globalAlpha = c01((t - cap[0]) / 0.3) * c01((cap[1] - t) / 0.3); ctx.fillStyle = C.text; ctx.font = font(500, 21); ctx.textAlign = 'center'; ctx.fillText(cap[2], W / 2, 703); ctx.globalAlpha = 1; }
  }
  function board(ctx, st, k, t) {
    var th = st.theta(t), P = TM.probs(th), ti = st.tiles(t), hi = st.hi ? st.hi(t) : null, i, j, s, p, u, TS = [];
    var kg = [0, 0, 0], env = [0, 0, 0], pl = [-1, -1, -1], lab = [0, 0, 0], fly = [], bfly = [], cp = -1, rows = [], prow = [], all = [];
    for (i = 0; i < N; i++) all.push(i);
    for (i = 0; i < st.passes.length; i++) { p = st.passes[i]; if (p.silent) continue; if (t >= p.T - 0.25) cp = i;
      for (s = 0; s < 3; s++) { u = (t - p.T - s * p.d) / p.d; if (u < 0) continue; if (u >= 1) { lab[s] = Math.max(lab[s], 1 - (u - 1) * p.d / 0.8); continue; }
        fly.push([p, s, u]); kg[s] = Math.max(kg[s], c01((u - 0.03) / 0.08) * (1 - c01((u - 0.2) / 0.3))); env[s] = Math.max(env[s], c01((u - 0.14) / 0.12) * (1 - c01((u - 0.82) / 0.16)));
        if (u < 0.24) pl[s] = u / 0.24; lab[s] = Math.max(lab[s], c01((u - 0.5) / 0.3)); } }
    if (st.backs) for (i = 0; i < st.backs.length; i++) { var bk = st.backs[i]; for (s = 0; s < 3; s++) { u = (t - bk.T - s * bk.d) / bk.d; if (u < 0 || u >= 1) continue; bfly.push([bk, 2 - s, u]); env[2 - s] = Math.max(env[2 - s], 0.55 * c01(u / 0.12) * (1 - c01((u - 0.8) / 0.2))); } }
    if (st.glow) { var gl = st.glow(t); for (s = 0; s < 3; s++) { env[s] = Math.max(env[s], gl[s]); kg[s] = Math.max(kg[s], gl[s] * 0.8); } }
    for (i = 0; i < ti.n; i++) { TS[i] = ti.get(i); if (TS[i].a >= 1 && TS[i].act >= 1) rows.push(i); if (TS[i].a > 0 && TS[i].act > 0) prow.push(i); }
    drawFrameOfBoard(ctx, st);
    if (st.under) st.under(ctx, t, P, th);
    var idleA = st.idle ? st.idle(t) : 0, idle = [];
    if (idleA > 0) { for (i = 0; i < N; i++) if (rows.indexOf(i) < 0) idle.push(i); for (i = 0; i < idle.length; i++) if (prow.indexOf(idle[i]) < 0) prow.push(idle[i]); ctx.save(); ctx.globalAlpha *= 0.45 * idleA; drawBand(ctx, 0, P, idle, 0, null); ctx.restore(); }
    drawBand(ctx, 0, P, rows, env[0], hi); drawBand(ctx, 1, P, all, env[1], hi); drawBand(ctx, 2, P, all, env[2], hi);
    var lv = st.live ? st.live(t) : null, LV = lv ? calc(lv.th, lv.n) : null, SV = [];
    for (s = 0; s < 3; s++) SV[s] = LV ? { val: LV.val[s + 1], comp: LV.comp[s + 1], fresh: 0, u: 1, first: false, al: 1 } : shown(st, s, t);
    drawBins(ctx, st, t, SV[2]);
    drawPlates(ctx, 0, th, P, prow, kg[0], hi, st, t, function (q) { var S = TS[q], on = S && S.a >= 1 ? S.act * (S.dim ? 1 - 0.45 * S.dim : 1) : 0; return Math.max(on, idleA); }); drawPlates(ctx, 1, th, P, all, kg[1], hi, st, t); drawPlates(ctx, 2, th, P, all, kg[2], hi, st, t);
    drawNodes(ctx, SV, hi);
    for (s = 0; s < 3; s++) if (pl[s] >= 0) { var src = s === 0 ? rows : all; for (j = 0; j < src.length; j++) { var sc = srcC(s, src[j]); ctx.beginPath(); ctx.arc(sc[0], sc[1], 16 + 13 * pl[s], 0, TAU); ctx.lineWidth = 2.2; ctx.strokeStyle = rgba(C.halo, 0.8 * (1 - pl[s])); ctx.stroke(); } }
    for (i = 0; i < ti.n; i++) { var S = TS[i]; if (S.a <= 0) continue; drawTile(ctx, i, S, pl[0] >= 0 && S.act >= 1 ? 1 - pl[0] : 0); if (S.act > 0 && !(S.cov > 0.5)) { var one = TM.Z(); one[i] = 1; ball(ctx, XC[i] + BX, TRAY.y, BR(S.val) * S.pop, one, (S.act >= 1 ? 1 : S.act) * (S.dim ? 1 - 0.6 * S.dim : 1)); } }
    for (i = 0; i < fly.length; i++) pieces(ctx, fly[i][0], fly[i][1], fly[i][2]);
    for (i = 0; i < bfly.length; i++) backPieces(ctx, bfly[i][0], bfly[i][1], bfly[i][2]);
    if (st.marks) { var mk = st.marks(t); if (mk && !mk.noTag) { if (mk.tb >= 0) tag(ctx, XC[mk.tb], BIN.top - 17, mk.tl || 'right answer', C.green, mk.ta, sz(11, 18)); if (mk.pb >= 0 && mk.pb !== mk.tb) tag(ctx, XC[mk.pb], BIN.top - 17, mk.pl || 'machine’s pick', C.coral, mk.pa, sz(11, 18)); } }
    st.extra(ctx, t, P, th);
    ctx.textBaseline = 'middle'; ctx.textAlign = 'right'; ctx.font = font(700, 12);
    ctx.fillStyle = mix(C.faint, C.text, lab[0]); ctx.fillText('LAYER 1', 252, YA); ctx.fillStyle = mix(C.faint, C.text, lab[1]); ctx.fillText('LAYER 2', 252, YB);
    ctx.font = font(700, 11); ctx.fillStyle = mix(C.faint, C.text, lab[2]); ctx.fillText('ONE SCORE', 232, 558); ctx.fillText('PER WORD', 232, 572);
    ctx.textAlign = 'center';
    var pa = st.passAlpha ? st.passAlpha(t) : 1;
    if (cp >= 0 && !st.noPass && pa > 0) { p = st.passes[cp]; ctx.save(); ctx.globalAlpha = pa * c01((t - p.T + 0.25) / 0.25); ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.fillText('PASS', PX, 150); ctx.fillStyle = C.text; ctx.font = font(700, 22); ctx.fillText(String(cp + 1 + (st.passBase || 0)), PX, 172);
      ctx.globalAlpha = pa; var names = ['layer 1', 'layer 2', 'scores'];
      for (s = 0; s < 3; s++) { var x0 = PX - 63 + s * 43, pr = c01((t - p.T - s * p.d) / p.d); ctx.fillStyle = C.track; ctx.fillRect(x0, 190, 40, 6); ctx.fillStyle = pr >= 1 ? C.done : C.amberF; ctx.fillRect(x0, 190, 40 * pr, 6); ctx.fillStyle = pr > 0 ? C.dim : C.faint; ctx.font = font(500, 10); ctx.fillText(names[s], x0 + 20, 206); } ctx.restore(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; }
    var sx = st.status ? st.status(t) : null;
    if (sx) { ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.fillText('KNOB SETTINGS', PX, 520); ctx.fillStyle = sx[1]; ctx.font = font(700, sx[0].length > 8 ? 15 : 18); ctx.fillText(sx[0], PX, 542);
      ctx.fillStyle = C.faint; ctx.font = font(500, 12); ctx.fillText('about 100 here,', PX, 566); ctx.fillText('billions in an LLM', PX, 582); }
  }
  function frame(ctx, k, t) {
    var st = STAGES[k]; t = clamp(t, 0, st.dur - 0.0001);
    ctx.drawImage(bgCanvas, 0, 0, W, H);
    if (st.draw) st.draw(ctx, t); else board(ctx, st, k, t);
    chrome(ctx, st, k, t);
  }
  // ---------- stage 1: the rules of the game ----------
  (function () {
    var s1 = new Stage('The rules of the game'); STAGES.push(s1);
    var n = 5, TB = TM.target(5), KB = 1, TH1 = TM.clone(TH0), SXc = [], i; TH1[2][KB][TB] = TM.HI;
    var P1 = 2.8, LENS0 = 10.6, SWEEP = 11.3, SW = 0.75, TURN0 = 16.2, TURN1 = 17.8, P2 = 18.0, LENS1 = 22.6, ALL0 = 23.0, ALL1 = 25.4, P3 = 25.5, BACK0 = 31.4, BACK1 = 33.2, P4 = 33.3;
    s1.passes = [Pass(P1, 2.5, TH0, n), Pass(P2, 1.2, TH1, n), Pass(P3, 1.2, THF, n), Pass(P4, 1.0, TH0, n)];
    var val2 = s1.passes[0].val[2][KB], comp2 = s1.passes[0].comp[2][KB], q1 = s1.passes[0].val[3], q2 = s1.passes[1].val[3], v0 = s1.passes[0].val[0];
    function st0(i) { return 0.35 + 0.32 * (4 - i); } function arr(i) { return st0(i) + 0.6; }
    s1.hud = function () { return ['KNOBS IN USE ON EVERY PASS', 'all of them']; };
    s1.theta = function (t) { if (t < TURN0) return TH0; if (t < TURN1) return TM.lerpTh(TH0, TH1, eio((t - TURN0) / (TURN1 - TURN0))); if (t < ALL0) return TH1; if (t < ALL1) return morph(TH1, THF, ALL0, ALL1 - ALL0, t); if (t < BACK0) return THF; if (t < BACK1) return morph(THF, TH0, BACK0, BACK1 - BACK0, t); return TH0; };
    s1.win = function (t) { return { bin: TB, a: c01((t - (P3 + 3.5)) / 0.45) * (1 - c01((t - (BACK0 + 0.25)) / 0.5)) }; };
    s1.delta = function (t) { var d = []; for (var b = 0; b < N; b++) d[b] = q2[b] - q1[b]; return { d: d, a: c01((t - (P2 + 3.55)) / 0.3) * (1 - c01((t - (ALL0 + 0.2)) / 0.4)) }; };
    s1.status = function (t) { return t > ALL1 - 0.3 && t < BACK0 + 0.9 ? ['the right ones', C.gold] : t > TURN0 + 0.8 && t <= ALL1 - 0.3 ? ['one knob turned', C.amber] : ['random', C.dim]; };
    s1.tiles = function (t) { return { n: n, get: function (i) { return { a: c01((t - arr(i)) / 0.25), act: 1, val: v0[i], pop: eio((t - arr(i) - 0.12) / 0.35) }; } }; };
    s1.hi = function (t) { // one node of layer 2 and its six knobs, picked out in gold
      if (t < LENS0 || t > LENS1 + 0.4) return null; var sel = t < SWEEP ? -1 : t < SWEEP + N * SW ? Math.floor((t - SWEEP) / SW) : TB;
      return { b: 2, i: KB, l: 1, c: KB, sel: sel, a: c01((t - LENS0) / 0.4) * (1 - c01((t - LENS1) / 0.4)) }; };
    s1.extra = function (ctx, t, P, th) {
      var hi = s1.hi(t), m;
      if (t < arr(0)) { // the prompt, still a sentence, being cut into tokens
        if (!SXc.length) { ctx.font = font(650, 26); var x = 226; for (i = 0; i < n; i++) { var w = ctx.measureText(TM.TOK[i]).width; SXc[i] = x + w / 2; x += w + 11; } }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.text;
        for (i = 0; i < n; i++) { if (t >= arr(i)) continue; var u = eio((t - st0(i)) / 0.6); ctx.font = font(650, lerp(26, sz(22, 32), u)); ctx.fillText(TM.TOK[i], lerp(SXc[i], XC[i] + 14, u), TRAY.y + 1); } }
      if (hi && hi.sel >= 0) { // the piece this one tube lets through: the node's number times the knob's share
        var gs = ends(2, KB, hi.sel), gx, gy, ga, e, e2;
        if (t < SWEEP + N * SW) { e = ((t - SWEEP) % SW) / SW; e2 = sm((e - 0.06) / 0.82); gx = lerp(gs[0], gs[2], e2); gy = lerp(gs[1] + 3, gs[3], e2); ga = c01(e / 0.1) * (1 - c01((e - 0.84) / 0.16)); }
        else { gx = lerp(gs[0], gs[2], 0.5); gy = lerp(gs[1], gs[3], 0.5); ga = c01((t - SWEEP - N * SW) / 0.25) * (1 - c01((t - (P2 - 0.15)) / 0.25)); }
        ga *= hi.a; if (ga > 0) { var rg = BR(val2 * P[2][KB][hi.sel]); ball(ctx, gx, gy, rg, comp2, ga); ctx.beginPath(); ctx.arc(gx, gy, rg + 2.4, 0, TAU); ctx.lineWidth = 1.8; ctx.strokeStyle = rgba(C.gold, ga); ctx.stroke(); } }
      var wa = s1.win(t).a;
      if (wa > 0) { // the winning word lifts out of its bin: one calculation gives one next token
        var pe = c01((t - (P3 + 3.55)) / 0.5), ob = 1 + 2.70158 * Math.pow(pe - 1, 3) + 1.70158 * Math.pow(pe - 1, 2), ty = lerp(BIN.top + 30, BIN.top - 34, ob) + (pe >= 1 ? 2.2 * Math.sin((t - (P3 + 4.05)) * 4.4) : 0);
        ctx.save(); ctx.globalAlpha *= wa; ctx.translate(XC[TB], ty); ctx.scale(0.5 + 0.5 * ob, 0.5 + 0.5 * ob); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        rr(ctx, -46, -19, 92, 38, 10); ctx.fillStyle = C.tile; ctx.fill(); ctx.fillStyle = rgba(C.gold, 0.16); ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.gold; ctx.stroke();
        ctx.fillStyle = C.text; ctx.font = font(650, sz(21, 29)); ctx.fillText(TM.BIN[TB], 0, 1);
        rr(ctx, -44, -41, 88, 17, 8); ctx.fillStyle = rgba(C.bg, 0.88); ctx.fill(); ctx.fillStyle = C.gold; ctx.font = font(700, 11); ctx.fillText('NEXT TOKEN', 0, -32); ctx.restore(); }
      if (hi) { var row = P[2][KB], sel = hi.sel; ctx.save(); ctx.globalAlpha *= hi.a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
        ctx.fillStyle = C.gold; ctx.font = font(700, 13); ctx.fillText('ONE NODE, 6 KNOBS', PX, 250);
        ctx.fillStyle = C.dim; ctx.font = font(500, 13); ctx.fillText('number in the node: ' + num(val2), PX, 270);
        for (m = 0; m < N; m++) { var kx = PX + ((m % 3) - 1) * 56, ky = m < 3 ? 306 : 392, on = sel === m;
          knob(ctx, kx, ky, 17, U(th, 2, KB, m), 0, on ? 1 : 0);
          ctx.fillStyle = on ? C.gold : C.dim; ctx.font = font(600, 13); ctx.fillText(TM.BIN[m], kx, ky + 31);
          ctx.fillStyle = on ? C.gold : C.text; ctx.font = font(700, 14); ctx.fillText(Math.round(row[m] * 100) + '%', kx, ky + 48); }
        if (sel >= 0) { ctx.fillStyle = C.text; ctx.font = font(700, 16); ctx.fillText(num(val2) + ' × ' + Math.round(row[sel] * 100) + '% = ' + num(val2 * row[sel]), PX, 470);
          ctx.fillStyle = C.dim; ctx.font = font(500, 13); ctx.fillText('goes to “' + TM.BIN[sel] + '”', PX, 490); }
        ctx.restore(); }
    };
    s1.caps = [[0.15, 2.65, 'The prompt is split into tokens. Each token is one input.'],
      [2.85, 6.9, 'Each token is calculated, all at once: its number goes down every tube, scaled by that tube’s knob.'],
      [7.1, 10.5, 'Each node adds up what arrives, layer by layer. The last row is the score for each word.'],
      [10.7, 16.0, 'Every tube has a knob. Its setting is the weight: how much that tube lets through.'],
      [16.2, 22.8, 'Turn one knob, run the calculation again, and the scores shift.'],
      [23.0, 31.2, 'Set every knob right and the right word wins. The answer lives in the settings.'],
      [31.4, 37, 'Training is how the machine finds those settings. It starts from random ones: noise.']];
  })();
  // ---------- shared by the training stages: the error panel on the left ----------
  var ERR_MAX = 3.6;
  function lossOf(th, n) { return -Math.log(TM.predict(th, n)[TM.target(n)]); }
  function errPanel(ctx, o) { // o: a, val, numA, line, hist [], grow [], ticks [], labels [], histTitle, avg, avgA
    if (o.a <= 0) return; var k, hx0 = PX - 71.5, base = 442, hmax = 52;
    ctx.save(); ctx.globalAlpha *= o.a; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    panelTitle(ctx, 'ERROR', C.coral, 250);
    ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.fillText(o.sub || 'how wrong was the machine?', PX, 268);
    ctx.save(); ctx.globalAlpha *= o.numA === undefined ? 1 : o.numA;
    ctx.fillStyle = C.text; ctx.font = font(700, 28); ctx.fillText(o.val.toFixed(2), PX, 299);
    if (o.score !== undefined) { var gw = 150, gx = PX - 75, g1 = gw * o.score, gc = o.gap === undefined ? 1 : o.gap, pu = 0.5 + 0.5 * Math.sin((o.t || 0) * 4.2), hx;
      ctx.fillStyle = C.track; ctx.fillRect(gx, 315, gw, 12); ctx.fillStyle = C.green; ctx.fillRect(gx, 315, g1 * (o.fill === undefined ? 1 : o.fill), 12);
      if (gc > 0) { ctx.save(); ctx.beginPath(); ctx.rect(gx + g1, 315, (gw - g1) * gc, 12); ctx.clip(); ctx.fillStyle = rgba(C.coral, 0.26 + 0.14 * pu); ctx.fillRect(gx, 315, gw, 12); ctx.strokeStyle = rgba(C.coral, 0.75); ctx.lineWidth = 1.5; ctx.beginPath(); for (hx = gx - 12; hx < gx + gw; hx += 7) { ctx.moveTo(hx, 327); ctx.lineTo(hx + 12, 315); } ctx.stroke(); ctx.restore(); } }
    else { ctx.fillStyle = C.track; ctx.fillRect(PX - 75, 318, 150, 8); ctx.fillStyle = C.coral; ctx.fillRect(PX - 75, 318, 150 * c01(o.val / ERR_MAX) * (o.fill === undefined ? 1 : o.fill), 8); }
    if (o.line) { ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.fillText(o.line, PX, 343); }
    ctx.restore();
    ctx.fillStyle = C.faint; ctx.font = font(700, 10); ctx.fillText(o.histTitle || 'QUIZ BY QUIZ', PX, 372);
    var nb = o.hist.length, bw = nb > 4 ? 18 : 26, gap = (143 - nb * bw) / Math.max(1, nb - 1);
    for (k = 0; k < nb; k++) { var x = hx0 + k * (bw + gap), hgt = hmax * c01(o.hist[k] / ERR_MAX) * (o.grow ? o.grow[k] : 1);
      ctx.fillStyle = C.cell; ctx.fillRect(x, base - hmax, bw, hmax); if (hgt > 0) { ctx.fillStyle = C.coral; ctx.fillRect(x, base - hgt, bw, hgt); }
      if (o.ticks && o.ticks[k] && o.grow[k] >= 1) { ctx.beginPath(); ctx.arc(x + bw / 2, base - hgt - 7, 3.5, 0, TAU); ctx.fillStyle = C.green; ctx.fill(); }
      ctx.fillStyle = (o.grow ? o.grow[k] : 1) > 0 ? C.dim : C.faint; ctx.font = font(500, 10); ctx.fillText(o.labels ? o.labels[k] : String(k + 1), x + bw / 2, base + 10); }
    if (o.avgA > 0) { var ya = base - hmax * c01(o.avg / ERR_MAX); ctx.globalAlpha *= o.avgA; ctx.setLineDash([4, 4]); ctx.strokeStyle = C.text; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.moveTo(hx0 - 4, ya); ctx.lineTo(hx0 - 4 + 151 * o.avgA, ya); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = C.text; ctx.font = font(700, 13); ctx.fillText('average ' + o.avg.toFixed(2), PX, base + 30); }
    ctx.restore();
  }
  function smallChip(ctx, x, y, word, cov, an, rev, a) { // the end of the text, as a small tile beside the last tray
    if (a <= 0) return; var w = 54, h = TRAY.h, down = cov > 0.5; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(Math.max(0.02, Math.abs(Math.cos(PI * cov))), 1); rr(ctx, -w / 2, -h / 2, w, h, 10);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    if (down) { ctx.fillStyle = C.cover; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = mix(C.line1, C.pale, an); ctx.stroke(); ctx.fillStyle = mix(C.line2, C.text, an); ctx.font = font(650, 20); ctx.fillText('?', 0, 1); }
    else { ctx.fillStyle = C.plate; ctx.fill(); if (rev > 0) { ctx.fillStyle = rgba(C.green, 0.16 * rev); ctx.fill(); } ctx.lineWidth = 2; ctx.strokeStyle = mix(C.line3, C.green, rev); ctx.stroke(); ctx.fillStyle = C.text; ctx.font = font(650, 15); ctx.fillText(word, 0, 1); }
    ctx.restore();
  }
  var CHIP_X = XC[N - 1] + TRAY.w / 2 + 36;

  // ---------- stage 2: untrained. The quiz, and how wrong the machine is ----------
  (function () {
    var s = new Stage('Untrained'); STAGES.push(s); s.rail = false; s.inLabel = ['TRAINING', 'TEXT'];
    var QS = [2.2, 11.4, 16.6, 20.9, 25.2, 29.5], PT = [3.3, 12.0, 17.1, 21.4, 25.7, 30.0], PD = [1.5, 1.0, 0.75, 0.75, 0.75, 0.75], RV = [], TG = [], PK = [], LS = [], QP = [], SXc = [], k, OUT = 33.9;
    for (k = 0; k < 6; k++) { RV[k] = PT[k] + 3 * PD[k] + 0.15; s.passes.push(Pass(PT[k], PD[k], TH0, k + 1)); var q = s.passes[k].val[3]; TG[k] = TM.target(k + 1); PK[k] = argmax(q); QP[k] = q[TG[k]]; LS[k] = -Math.log(q[TG[k]]); }
    var AVG = LS.reduce(function (a, b) { return a + b; }, 0) / 6;
    s.backs = [Feedback(34.7, 0.72, TH0, TM.step(TH0, [6], 3).th, 6)];   // a first glimpse of the next stage: the error starts back up the tubes
    function st0(i) { return 0.2 + 0.22 * (5 - i); } function arr(i) { return st0(i) + 0.55; }
    function cv(i) { return 2.15 + 0.07 * i; }
    function quiz(t) { var q = 0; while (q < 5 && t >= QS[q + 1]) q++; return q; }
    function valAt(i, t) { var q = quiz(t), w1 = TM.weights(q + 1), cur = i <= q ? w1[i] : 0; if (q === 0) return cur; var w0 = TM.weights(q), prev = i <= q - 1 ? w0[i] : cur; return lerp(prev, cur, eio((t - QS[q]) / 0.4)); }
    s.theta = function () { return TH0; };
    s.status = function () { return ['random', C.dim]; };
    s.tiles = function (t) { return { n: 6, get: function (i) {
      var act = eio((t - QS[i]) / 0.4), cov = 0, ans = 0, rev = 0;
      if (i > 0) { cov = t < RV[i - 1] ? c01((t - cv(i)) / 0.4) : 1 - c01((t - RV[i - 1]) / 0.4); ans = c01((t - QS[i - 1] - 0.1) / 0.3); rev = c01((t - RV[i - 1] - 0.2) / 0.2) * (1 - act); }
      return { a: c01((t - arr(i)) / 0.25), act: act, cov: cov, ans: ans, rev: rev, val: valAt(i, t), pop: eio((t - QS[i] - 0.05) / 0.35) }; } }; };
    s.marks = function (t) { var q = -1, j; for (j = 0; j < 6; j++) if (t >= RV[j] + 0.25) q = j; if (q < 0) return null; var end = q < 5 ? QS[q + 1] - 0.15 : 99, a = c01((t - RV[q] - 0.25) / 0.3) * (1 - c01((t - end) / 0.3)); return { tb: TG[q], ta: a, pb: PK[q], pa: a, tl: PK[q] === TG[q] ? 'right, by luck' : 'right answer' }; };
    s.hud = function (t) { var done = 0, right = 0, j; for (j = 0; j < 6; j++) if (t >= RV[j] + 0.45) { done++; if (PK[j] === TG[j]) right++; } return ['ANSWERS RIGHT', done ? right + ' of ' + done : '–']; };
    s.extra = function (ctx, t) {
      var i, q = quiz(t), j;
      if (t < arr(0)) { // the training text, still a sentence, being cut into tokens
        if (!SXc.length) { ctx.font = font(650, 26); var x = 226; for (i = 0; i < 6; i++) { var w = ctx.measureText(TM.TOK[i]).width; SXc[i] = x + w / 2; x += w + 11; } }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.text;
        for (i = 0; i < 6; i++) { if (t >= arr(i)) continue; var u = eio((t - st0(i)) / 0.55); ctx.font = font(650, lerp(26, sz(22, 32), u)); ctx.fillText(TM.TOK[i], lerp(SXc[i], XC[i], u), TRAY.y + 1); } }
      // the end of the text is an answer too: after "mat" comes "stop"
      smallChip(ctx, CHIP_X, TRAY.y, 'stop', t < RV[5] ? c01((t - cv(6)) / 0.4) : 1 - c01((t - RV[5]) / 0.4), c01((t - QS[5] - 0.1) / 0.3), c01((t - RV[5] - 0.2) / 0.2), c01((t - 1.75) / 0.3));
      if (t > 2.7 && t < RV[0] + 0.1) tag(ctx, XC[1], TRAY.y - 34, 'covered: this is the answer', C.pale, c01((t - 2.7) / 0.3) * (1 - c01((t - RV[0] + 0.2) / 0.3)));
      // a moving dashed line ties the uncovered answer to its bin
      for (j = 0; j < 6; j++) { var la = c01((t - RV[j] - 0.3) / 0.2) * (1 - c01((t - (j < 5 ? QS[j + 1] - 0.2 : OUT + 0.6)) / 0.3)); if (la <= 0) continue;
        var lx0 = j < 5 ? XC[j + 1] : CHIP_X, ly0 = TRAY.y + TRAY.h / 2 + 3, lx1 = XC[TG[j]], ly1 = BIN.top - 29, lp = eio((t - RV[j] - 0.3) / 0.7);
        ctx.save(); ctx.globalAlpha *= 0.75 * la; ctx.setLineDash([7, 7]); ctx.lineDashOffset = -t * 26; ctx.lineWidth = 2; ctx.strokeStyle = C.green; ctx.beginPath(); ctx.moveTo(lx0, ly0); ctx.lineTo(lerp(lx0, lx1, lp), lerp(ly0, ly1, lp)); ctx.stroke(); ctx.restore(); }
      // the error panel: one number per quiz
      var hist = [], grow = [], ticks = [], cur = -1; for (j = 0; j < 6; j++) { hist[j] = LS[j]; grow[j] = eio((t - RV[j] - 0.55) / 0.6); ticks[j] = PK[j] === TG[j]; if (t >= RV[j] + 0.55) cur = j; }
      if (cur >= 0) { var nxt = cur < 5 ? RV[cur + 1] + 0.55 : 99, dimmed = cur < 5 && t > QS[cur + 1] ? lerp(1, 0.4, c01((t - QS[cur + 1]) / 0.4)) : 1, word = TM.BIN[TG[cur]];
        errPanel(ctx, { a: 1, t: t, val: LS[cur], score: QP[cur], fill: eio((t - RV[cur] - 0.55) / 0.4), gap: eio((t - RV[cur] - 0.9) / 0.6), numA: dimmed * c01((t - RV[cur] - 0.55) / 0.25), line: '“' + word + '” got ' + Math.round(QP[cur] * 100) + '% of 100%', hist: hist, grow: grow, ticks: ticks, avg: AVG, avgA: eio((t - OUT - 0.3) / 0.9) }); }
      else if (t > RV[0] + 0.1) errPanel(ctx, { a: c01((t - RV[0] - 0.1) / 0.35), val: 0, numA: 0, hist: hist, grow: grow, ticks: ticks, avg: AVG, avgA: 0 });
    };
    s.caps = [[0.15, 3.1, 'Training starts with a text. Every position in it is a quiz: what comes next?'],
      [3.3, 7.8, 'The rest of the text is covered. The machine calculates its scores from what it can see.'],
      [8.0, 12.0, 'Then the answer is uncovered. The error is big when the right word got a small score.'],
      [12.2, 20.7, 'The same quiz at the next position, and the next. One sentence gives six examples.'],
      [20.9, 33.7, 'With random knobs this machine says “sat” every time. Once, that is right by luck.'],
      [33.9, 37, 'The error is the signal for training. Next: how it turns the knobs.']];
  })();
  // ---------- stage 3: feedback. The error goes back up the tubes and gives every knob a small nudge ----------
  (function () {
    var s = new Stage('Feedback'); STAGES.push(s); s.rail = false; s.inLabel = ['TRAINING', 'TEXT'];
    var n = 5, TB = TM.target(5), TH = [TH0], c, RVL = 2.1;
    for (c = 0; c < 5; c++) TH.push(TM.step(TH[c], [n], 3).th);
    var CY = [{ B: 5.9, db: 1.6, N0: 11.0, N1: 12.7, F: 13.0, fd: 0.8 }, { B: 16.3, db: 0.8, N0: 18.8, N1: 19.8, F: 20.0, fd: 0.7 }, { B: 22.9, db: 0.7, N0: 25.1, N1: 26.0, F: 26.2, fd: 0.7 }, { B: 29.1, db: 0.6, N0: 31.0, N1: 31.8, F: 32.0, fd: 0.6 }];
    s.passes = [Pass(0.3, 0.55, TH[0], n)]; s.backs = [];
    for (c = 0; c < 4; c++) { s.backs.push(Feedback(CY[c].B, CY[c].db, TH[c], TH[c + 1], n)); s.passes.push(Pass(CY[c].F, CY[c].fd, TH[c + 1], n)); }
    s.backs.push(Feedback(34.6, 0.7, TH[4], TH[5], n));   // and it goes on
    var Q = s.passes.map(function (p) { return p.val[3]; }), LS = Q.map(function (q) { return -Math.log(q[TB]); }), v0 = s.passes[0].val[0];
    function done(k) { return s.passes[k].end; }                          // when pass k has filled the bins
    function latest(t) { var k = 0; while (k < 4 && t >= done(k + 1)) k++; return k; }
    function qAt(t) { var k = latest(t), u = k > 0 ? eio((t - done(k) + 0.14 * s.passes[k].d) / (0.14 * s.passes[k].d)) : 1, o = []; for (var b = 0; b < N; b++) o[b] = k > 0 ? lerp(Q[k - 1][b], Q[k][b], u) : Q[0][b]; return o; }
    s.theta = function (t) { for (var c = 3; c >= 0; c--) { if (t >= CY[c].N1) return TH[c + 1]; if (t >= CY[c].N0) return TM.lerpTh(TH[c], TH[c + 1], eio((t - CY[c].N0) / (CY[c].N1 - CY[c].N0))); } return TH[0]; };
    s.status = function (t) { var k = 0; for (var c = 0; c < 4; c++) if (t >= CY[c].N0 + 0.5) k = c + 1; return k === 0 ? ['random', C.dim] : ['nudged ' + (k === 1 ? 'once' : k === 2 ? 'twice' : k + ' times'), C.amber]; };
    s.tiles = function (t) { return { n: 6, get: function (i) { return i < 5 ? { a: 1, act: 1, val: v0[i], pop: 1 } : { a: 1, act: 0, cov: 1 - c01((t - RVL) / 0.4), ans: 1, rev: c01((t - RVL - 0.2) / 0.2), val: 0, pop: 0 }; } }; };
    s.marks = function (t) { if (t < RVL + 0.25) return null; var pk = argmax(Q[latest(t)]), a = c01((t - RVL - 0.25) / 0.3); return { tb: TB, ta: a, pb: pk, pa: a, tl: pk === TB ? 'right answer, now on top' : 'right answer' }; };
    s.hud = function (t) { var q = qAt(t); return ['SCORE OF THE RIGHT WORD', t < done(0) ? '–' : Math.round(q[TB] * 100) + '%', argmax(q) === TB ? C.green : C.text]; };
    s.kmode = function (t, b, i, j) { // a knob that has had its message shows which way it will turn (green: open, coral: close) and how far
      for (var c = 0; c < 5; c++) { var bk = s.backs[c], t0 = bk.T + (3 - b) * bk.d - 0.14 * bk.d, t1 = c < 4 ? CY[c].N1 + 0.25 : 99; if (t < t0 || t > t1) continue;
        var d = bk.D[b][i][j], m = Math.abs(d) / bk.max; return { tint: d > 0 ? C.green : C.coral, ta: c01((t - t0) / (0.14 * bk.d)) * (1 - c01((t - t1 + 0.25) / 0.25)) * (0.3 + 0.7 * Math.pow(m, 0.35)), mark: U(bk.to, b, i, j) }; }
      return null; };
    s.extra = function (ctx, t) {
      var q = qAt(t), b, k = latest(t), j;
      smallChip(ctx, CHIP_X, TRAY.y, 'stop', 1, 0, 0, 1);
      // what the error asks for at each bin: the right word up, the others down
      var aa = c01((t - 3.3) / 0.5);
      if (aa > 0 && t >= done(0)) for (b = 0; b < N; b++) { var e = (b === TB ? 1 : 0) - q[b], up = e > 0, len = 7 + 30 * Math.abs(e), ax = XC[b] + BIN.hw + 14, bob = 3.2 * Math.sin(t * 5.5 + b), ay = 565 + (up ? -bob : bob), ap = aa * c01((t - 3.3 - 0.26 * b) / 0.4);
        if (ap <= 0) continue;
        // inside the bin: chevrons pressing the score up (the right word) or down (the others)
        var inner = BIN.bot - BIN.top - 6, top = BIN.top + 4, bt = BIN.bot - 3 - Math.min(1, q[b] / 0.56) * inner, off = (t * 17) % 13, cy;
        ctx.save(); ctx.beginPath(); ctx.rect(XC[b] - BIN.hw + 4, top, BIN.hw * 2 - 8, Math.max(0, bt - top - 1)); ctx.clip(); ctx.globalAlpha *= ap * (0.25 + 0.55 * Math.min(1, Math.abs(e) * 1.6)); ctx.strokeStyle = up ? C.green : C.coral; ctx.lineWidth = 2.5; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        for (cy = top - 13; cy < bt + 13; cy += 13) { var yy = up ? cy + 13 - off : cy + off; ctx.beginPath(); ctx.moveTo(XC[b] - 9, yy + (up ? 5 : -5)); ctx.lineTo(XC[b], yy + (up ? -2 : 2)); ctx.lineTo(XC[b] + 9, yy + (up ? 5 : -5)); ctx.stroke(); }
        ctx.restore();
        ctx.save(); ctx.globalAlpha *= ap; ctx.strokeStyle = up ? C.green : C.coral; ctx.fillStyle = ctx.strokeStyle; ctx.lineWidth = 3; ctx.lineCap = 'round';
        var y0 = ay + (up ? len / 2 : -len / 2), y1 = ay + (up ? -len / 2 : len / 2); ctx.beginPath(); ctx.moveTo(ax, y0); ctx.lineTo(ax, y1 + (up ? 5 : -5)); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(ax, y1 + (up ? -2 : 2)); ctx.lineTo(ax - 6, y1 + (up ? 7 : -7)); ctx.lineTo(ax + 6, y1 + (up ? 7 : -7)); ctx.closePath(); ctx.fill(); ctx.restore(); }
      // the error panel: the error after each nudge
      var hist = [], grow = [], lab = ['start', '1', '2', '3', '4']; for (j = 0; j < 5; j++) { hist[j] = LS[j]; grow[j] = eio((t - done(j) - (j === 0 ? RVL + 0.6 - done(0) : 0.1)) / 0.5); }
      var pa = c01((t - RVL - 0.5) / 0.35);
      if (pa > 0) { var sh = k > 0 && t < done(k) + 0.6 ? k - 1 : k, fl = eio((t - done(k) - 0.1) / 0.45);
        errPanel(ctx, { a: pa, t: t, val: k > 0 ? lerp(LS[k - 1], LS[k], fl) : LS[0], score: q[TB], fill: 1, gap: k > 0 ? 1 : eio((t - RVL - 0.9) / 0.6), line: '“mat” got ' + Math.round(q[TB] * 100) + '% of 100%', hist: hist, grow: grow, labels: lab, histTitle: 'AFTER EACH NUDGE', avgA: 0 });
        ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.font = font(500, 12); var la = c01((t - 6.6) / 0.4);
        if (la > 0) { ctx.globalAlpha = la; ctx.beginPath(); ctx.arc(PX - 52, 478, 5, 0, TAU); ctx.fillStyle = C.green; ctx.fill(); ctx.fillStyle = C.dim; ctx.fillText('open a little', PX - 40, 479); ctx.beginPath(); ctx.arc(PX - 52, 497, 5, 0, TAU); ctx.fillStyle = C.coral; ctx.fill(); ctx.fillStyle = C.dim; ctx.fillText('close a little', PX - 40, 498); ctx.globalAlpha = 1; } }
    };
    s.caps = [[0.2, 3.1, 'One quiz. The machine says “sat”. The right answer is “mat”, which got only 10%.'],
      [3.3, 6.6, 'The error says what should change: the right word’s score up, the others down.'],
      [6.8, 10.8, 'That message travels back up the same tubes, to every knob: open a little, or close a little.'],
      [11.0, 16.1, 'Every knob turns one small step. Calculate again: the right word gained, the error fell.'],
      [16.3, 28.9, 'Feedback, nudge, calculate. Again and again, each round a little better.'],
      [29.1, 37, 'That was one quiz. Training does this for every quiz in the text, thousands of times.']];
  })();
  // ---------- stage 4: training. Every quiz, every round, 1,500 rounds ----------
  (function () {
    var s = new Stage('Training'); STAGES.push(s); s.rail = false; s.inLabel = ['TRAINING', 'TEXT']; s.noPass = true;
    var R = 1500, ML = [], RG = [], r, q, TF0 = 12.5, TF1 = 30.4, QD = 0.6;
    for (r = 0; r <= R; r++) { var sum = 0, rt = 0; for (q = 1; q <= 6; q++) { var pr = TM.predict(TRAJ[r], q), tg = TM.target(q); sum -= Math.log(pr[tg]); if (argmax(pr) === tg) rt++; } ML[r] = sum / 6; RG[r] = rt; }
    // the film spends its time where the error moves: a quarter is spread evenly over the rounds, the rest follows the change
    var acc = [0, 0, 0], tot = 0; for (r = 3; r <= R; r++) tot += Math.abs(ML[r] - ML[r - 1]);
    var eps = tot / 3 / (R - 2); for (r = 3; r <= R; r++) acc[r] = acc[r - 1] + Math.abs(ML[r] - ML[r - 1]) + eps;
    function G(x) { if (x <= 2) return 0.025 * x; var a = Math.floor(x), f = x - a, v = a >= R ? acc[R] : lerp(acc[a], acc[a + 1], f); return 0.05 + 0.95 * v / acc[R]; }
    function Ginv(u) { if (u <= 0.05) return u / 0.025; var v = (u - 0.05) / 0.95 * acc[R], lo = 2, hi = R; while (hi - lo > 1) { var m = (lo + hi) >> 1; if (acc[m] < v) lo = m; else hi = m; } return lo + (acc[hi] > acc[lo] ? (v - acc[lo]) / (acc[hi] - acc[lo]) : 0); }
    function rAt(t) { return t < 8.9 ? (t < 8.2 ? 0 : eio((t - 8.2) / 0.7)) : t < 12.0 ? 1 : t < 12.35 ? 1 + eio((t - 12.0) / 0.35) : t < TF0 ? 2 : t >= TF1 ? R : Ginv(0.05 + 0.95 * (t - TF0) / (TF1 - TF0)); }
    function thAt(x) { var a = Math.floor(x); return a >= R ? TRAJ[R] : x === a ? TRAJ[a] : TM.lerpTh(TRAJ[a], TRAJ[a + 1], x - a); }
    var Q1 = [], Q2 = [], QF = [], EV = [], nEnd = ((Math.floor((TF1 - TF0) / QD) + 5) % 6) + 1;
    for (q = 0; q < 6; q++) { Q1[q] = 0.5 + 0.93 * q; s.passes.push(Pass(Q1[q], 0.29, TRAJ[0], q + 1)); EV.push([Q1[q] - 0.1, q + 1]); }
    for (q = 0; q < 6; q++) { Q2[q] = 9.3 + 0.34 * q; s.passes.push(Pass(Q2[q], 0.105, TRAJ[1], q + 1)); EV.push([Q2[q] - 0.05, q + 1]); }
    var sp = Pass(TF1 - 0.02, 0.004, THF, nEnd); sp.silent = true; s.passes.push(sp);
    for (q = 0; q < 6; q++) { QF[q] = 30.8 + 0.95 * q; s.passes.push(Pass(QF[q], 0.27, THF, q + 1)); EV.push([QF[q] - 0.1, q + 1]); }
    s.backs = [Feedback(6.3, 0.6, TRAJ[0], TRAJ[1], 6), Feedback(11.35, 0.22, TRAJ[1], TRAJ[2], 6)];
    function qz(t) { // which quiz is on the board: [tokens it may see, since when, the quiz before]
      if (t >= TF0 && t < TF1) { var k = Math.floor((t - TF0) / QD); return [((k + 5) % 6) + 1, TF0 + QD * k, k > 0 ? ((k + 4) % 6) + 1 : 6]; }
      var n = 1, t0 = -9, pv = 1; for (var e = 0; e < EV.length; e++) if (t >= EV[e][0]) { pv = n; n = EV[e][1]; t0 = EV[e][0]; } if (t >= TF1 && t0 < TF1) { pv = n = nEnd; t0 = -9; } return [n, t0, pv]; }
    function phase(t) { var x = t - TF0; return x < 3.5 ? 1.4 * x + 0.257 * x * x : 8.05 + 3.2 * (x - 3.5); }
    s.theta = function (t) { return thAt(rAt(t)); };
    s.live = function (t) { return t >= TF0 && t < TF1 ? { n: qz(t)[0], th: s.theta(t) } : null; };
    s.glow = function (t) { var g = [0, 0, 0]; if (t < TF0 || t >= TF1) return g; var ph = phase(t) % 1, k = ph < 0.5 ? ph * 6 : (ph - 0.5) * 6, b = Math.min(2, Math.floor(k)), f = k - b, a = c01((t - TF0) / 0.5) * c01((TF1 - t) / 0.5); g[ph < 0.5 ? b : 2 - b] = 0.75 * a * Math.sin(PI * f); return g; };
    s.status = function (t) { return t < 8.3 ? ['random', C.dim] : t < TF1 ? ['in training', C.amber] : ['trained', C.gold]; };
    s.tiles = function (t) { var z = qz(t), u = c01((t - z[1]) / 0.15), wc = TM.weights(z[0]), wp = TM.weights(z[2]); return { n: 6, get: function (i) {
      return { a: 1, act: 1, val: lerp(i < z[2] ? wp[i] : 0, i < z[0] ? wc[i] : 0, u), pop: 1, dim: lerp(i > z[2] ? 1 : 0, i > z[0] ? 1 : 0, u), rev: lerp(i === z[2] ? 1 : 0, i === z[0] ? 1 : 0, u) }; } }; };
    s.marks = function (t) { var z = qz(t), fin = -1, e; for (e = 0; e < 6; e++) if (t >= QF[e] + 0.81) fin = e; var show = fin >= 0 && z[0] === fin + 1;
      return { tb: TM.target(z[0]), ta: c01((t - z[1]) / 0.15), pb: -1, pa: 0, noTag: !show, tl: 'right' }; };
    s.hud = function (t) { return ['ROUND', commas(t < 8.9 ? 1 : t < TF0 ? 2 : Math.max(3, Math.round(rAt(t))))]; };
    var DC = {};   // each round's nudge, worked out once
    function dOf(a) { if (!DC[a]) { var D = [], mx = 1e-9, l, i, j; for (l = 0; l < 3; l++) { D[l] = []; for (i = 0; i < N; i++) { D[l][i] = []; for (j = 0; j < N; j++) { D[l][i][j] = TRAJ[a + 1][l][i][j] - TRAJ[a][l][i][j]; mx = Math.max(mx, Math.abs(D[l][i][j])); } } } DC[a] = { D: D, max: mx }; } return DC[a]; }
    s.kmode = function (t, b, i, j) {
      if (t >= TF0 && t < TF1) { var g = s.glow(t), ph = phase(t) % 1; if (ph < 0.5 || g[b] <= 0) return null; var dd = dOf(Math.min(R - 1, Math.floor(rAt(t)))), d = dd.D[b][i][j]; return { tint: d > 0 ? C.green : C.coral, ta: g[b] * (0.25 + 0.75 * Math.pow(Math.abs(d) / dd.max, 0.35)) }; }
      for (var c = 0; c < 2; c++) { var bk = s.backs[c], t0 = bk.T + (3 - b) * bk.d - 0.14 * bk.d, t1 = c === 0 ? 9.15 : 12.5; if (t < t0 || t > t1) continue;
        var e = bk.D[b][i][j]; return { tint: e > 0 ? C.green : C.coral, ta: c01((t - t0) / (0.14 * bk.d)) * (1 - c01((t - t1 + 0.25) / 0.25)) * (0.3 + 0.7 * Math.pow(Math.abs(e) / bk.max, 0.35)), mark: U(bk.to, b, i, j) }; }
      return null; };
    s.extra = function (ctx, t) {
      var z = qz(t), x = rAt(t), k, x0 = PX - 70, x1 = PX + 76, yb = 446, yt = 326, sc = (yb - yt) / 2;
      smallChip(ctx, CHIP_X, TRAY.y, 'stop', 0, 0, lerp(z[2] === 6 ? 1 : 0, z[0] === 6 ? 1 : 0, c01((t - z[1]) / 0.15)), 0.55 + 0.45 * lerp(z[2] === 6 ? 1 : 0, z[0] === 6 ? 1 : 0, c01((t - z[1]) / 0.15)));
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.fillText('QUIZ', PX, 150); ctx.fillStyle = C.text; ctx.font = font(700, 20); ctx.fillText(z[0] + ' of 6', PX, 173);
      for (k = 0; k < 6; k++) { ctx.fillStyle = k + 1 === z[0] ? C.amberF : C.arc; ctx.fillRect(PX - 63 + k * 21.5, 190, 18, 6); }
      // the average error over the six quizzes, round by round
      panelTitle(ctx, 'AVERAGE ERROR', C.coral, 250); ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.fillText('over the six quizzes', PX, 268);
      var have = t >= 6.1, ml = x >= R ? ML[R] : lerp(ML[Math.floor(x)], ML[Math.min(R, Math.floor(x) + 1)], x - Math.floor(x));
      ctx.fillStyle = C.text; ctx.font = font(700, 28); ctx.globalAlpha = have ? c01((t - 6.1) / 0.3) : 0.35; ctx.fillText(have ? ml.toFixed(2) : '–', PX, 299); ctx.globalAlpha = 1;
      ctx.strokeStyle = C.track; ctx.lineWidth = 1; ctx.beginPath(); for (k = 0; k <= 4; k++) { ctx.moveTo(x0, yb - k * sc * 0.5); ctx.lineTo(x1, yb - k * sc * 0.5); } ctx.stroke();
      ctx.fillStyle = C.faint; ctx.font = font(500, 9); ctx.textAlign = 'right'; ctx.fillText('2', x0 - 5, yt); ctx.fillText('1', x0 - 5, yb - sc); ctx.fillText('0', x0 - 5, yb); ctx.textAlign = 'center';
      var ba = 1 - c01((t - 6.1) / 0.4);
      if (ba > 0) for (k = 0; k < 6; k++) { var gr = eio((t - Q1[k] - 0.85) / 0.3), lk = -Math.log(s.passes[k].val[3][TM.target(k + 1)]), bx = x0 + 4 + k * 24; if (gr <= 0) continue; ctx.globalAlpha = ba; ctx.fillStyle = C.coral; ctx.fillRect(bx, yb - lk * sc * gr, 18, lk * sc * gr); ctx.globalAlpha = 1; }
      if (have) { var ca = c01((t - 6.1) / 0.4), xr = Math.min(x, R); ctx.globalAlpha = ca; ctx.strokeStyle = C.coral; ctx.lineWidth = 2.5; ctx.lineJoin = 'round'; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x0, yb - ML[0] * sc);
        for (k = 1; k <= Math.floor(xr); k += (k < 20 ? 1 : 4)) ctx.lineTo(x0 + (x1 - x0) * G(k), yb - ML[k] * sc); var px = x0 + (x1 - x0) * G(xr), py = yb - ml * sc; ctx.lineTo(px, py); ctx.stroke();
        ctx.beginPath(); ctx.arc(px, py, 4.5, 0, TAU); ctx.fillStyle = C.text; ctx.fill(); ctx.globalAlpha = 1; }
      ctx.fillStyle = C.faint; ctx.font = font(500, 10); ctx.fillText('rounds, sped up →', PX + 3, 459);
      var rg = RG[Math.min(R, Math.round(x))]; if (have) { ctx.fillStyle = rg === 6 ? C.green : C.text; ctx.font = font(700, 13); ctx.fillText('answers right: ' + rg + ' of 6', PX, 482); }
    };
    s.caps = [[0.2, 6.1, 'Training, round 1. Every quiz in the text is calculated and its error measured.'],
      [6.3, 9.0, 'All six errors go back together. Every knob gets one combined nudge.'],
      [9.2, 12.3, 'Round 2: the same. Calculate, measure, nudge.'],
      [12.5, 21.0, 'Now sped up: hundreds of rounds. The knobs drift, and the error falls.'],
      [21.2, 30.4, 'It falls in bursts, with long flat stretches in between. That is normal in training.'],
      [30.6, 33.6, 'After 1,500 rounds, the machine gets every quiz in its text right.'],
      [33.8, 37, 'A real model does the same with billions of knobs and trillions of words.']];
  })();
  // ---------- shared by the later stages: the trained settings rounded to 16 notches, and a small picture of a machine ----------
  var NOTCH = 16, THQ = THF.map(function (M) { return M.map(function (r) { return r.map(function (v) { return TM.LO + Math.round((v - TM.LO) / (TM.HI - TM.LO) * (NOTCH - 1)) / (NOTCH - 1) * (TM.HI - TM.LO); }); }); });
  var ZERO = THF.map(function (M) { return M.map(function (r) { return r.map(function () { return 0; }); }); });
  function knobXY(b, i, j) { return [XC[i] + (j - MID) * KS, PY[b]]; }
  function miniMachine(ctx, x, y, sc, a, on) { // a machine seen from far away: three rows of knobs, lit teal once it holds the settings
    if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; ctx.translate(x, y); ctx.scale(sc, sc); rr(ctx, -23, -17, 46, 34, 6); ctx.fillStyle = C.panel; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = on > 0 ? mix(C.line1, C.teal, on) : C.line1; ctx.stroke();
    for (var r = 0; r < 3; r++) for (var c = 0; c < 5; c++) { ctx.beginPath(); ctx.arc(-16 + c * 8, -9 + r * 9, 2.2, 0, TAU); ctx.fillStyle = on > 0 ? mix(C.line2, C.teal, on * (0.5 + 0.5 * (((r * 5 + c) * 7) % 5) / 4)) : C.line2; ctx.fill(); }
    ctx.restore(); }

  // ---------- stage 5: export. The settings become a file; the file can be loaded into any machine of the same build ----------
  (function () {
    var s = new Stage('Export'); STAGES.push(s); s.rail = false; s.inLabel = ['', ''];
    var n = 5, TB = TM.target(5), CX = 1160, CY = 138, RIG = 4.8, EXP = 9.4, NOT0 = 17.6, NOT1 = 19.0, BL0 = 22.3, BL1 = 23.7, LD = 24.2, LOCK = 28.9, CP = 30.6;
    s.passes = [Pass(0.3, 0.6, THF, n)]; s.clears = [RIG + 0.4]; var v0 = s.passes[0].val[0];
    function cell(b, i, j) { return [CX + 10 + j * 15 + 6.5, CY + 46 + b * 112 + i * 15 + 6.5]; }
    function rt(b, i, j) { return EXP + 2.4 * b + 0.3 * i + 0.03 * j; }                       // when a knob is read
    function lt(b, i, j) { return LD + 1.4 * b + 0.18 * i + 0.02 * j; }                         // when its number leaves the file again
    function sweepX(t) { return lerp(170, 1190, eio((t - BL0) / (BL1 - BL0))); }
    s.theta = function (t) { if (t < NOT0) return THF; if (t < NOT1) return TM.lerpTh(THF, THQ, eio((t - NOT0) / (NOT1 - NOT0))); if (t < BL0) return THQ; var sx = sweepX(t);
      return THQ.map(function (M, b) { return M.map(function (r, i) { return r.map(function (v, j) { var la = lt(b, i, j) + 0.6; return t >= la ? v * eio((t - la) / 0.25) : v * (1 - c01((sx - knobXY(b, i, j)[0]) / 50)); }); }); }); };
    s.kmode = function (t, b, i, j) { var x = knobXY(b, i, j)[0], r;
      if (t < RIG) { var w = (t - 2.3 - x / 900 - 0.22 * b) / 0.5; return w > 0 && w < 1 ? { tint: C.gold, ta: Math.sin(PI * w) } : null; }
      if (t < EXP - 0.4) { var w2 = (t - 7.0 - x / 900 - 0.22 * b) / 0.5; return w2 > 0 && w2 < 1 ? { tint: C.gold, ta: Math.sin(PI * w2) } : null; }
      if (t < NOT0) { r = (t - rt(b, i, j)) / 0.45; return r > 0 && r < 1 ? { tint: C.gold, ta: Math.sin(PI * r) } : null; }
      if (t < NOT1 + 0.3) { r = (t - NOT0) / (NOT1 - NOT0 + 0.3); return { tint: C.spark, ta: 0.6 * Math.sin(PI * c01(r)) }; }
      if (t < BL0) return null;
      var la = lt(b, i, j) + 0.6; if (t < la) return { blank: c01((sweepX(t) - x) / 50) };
      var fl = t >= LOCK ? Math.sin(PI * c01((t - LOCK - x / 2400) / 0.6)) : 0; return { blank: 1 - c01((t - la) / 0.25), lock: c01((t - la) / 0.3), tint: C.teal, ta: Math.max(0.8 * (1 - c01((t - la) / 0.5)), fl) }; };
    s.passAlpha = function (t) { return 1 - c01((t - RIG) / 0.5); };
    s.idle = function (t) { return c01((t - RIG) / 0.5); };
    var RB = [], RA = []; for (var qq = 1; qq <= 6; qq++) { RB.push(TM.predict(THF, qq)[TM.target(qq)]); RA.push(TM.predict(THQ, qq)[TM.target(qq)]); }
    s.status = function (t) { return t < NOT0 + 0.8 ? ['trained', C.gold] : t < BL0 + 0.7 ? ['trained, rounded', C.gold] : t < LD + 0.9 ? ['blank', C.dim] : t < LOCK ? ['loading', C.teal] : ['locked', C.teal]; };
    s.tiles = function (t) { return { n: 6, get: function (i) { var a = 1 - c01((t - RIG - 0.07 * i) / 0.5); return i < 5 ? { a: a, act: 1, val: v0[i], pop: 1 } : { a: a, act: 0, rev: 1, val: 0, pop: 0 }; } }; };
    s.marks = function (t) { var a = c01((t - 2.2) / 0.3) * (1 - c01((t - RIG) / 0.4)); return a > 0 ? { tb: TB, ta: a, pb: -1, pa: 0, tl: 'right' } : null; };
    function count(f, t) { var c = 0; for (var b = 0; b < 3; b++) for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) if (t >= f(b, i, j) + 0.6) c++; return c; }
    var NC = 22; function copies(t) { var c = 1, k; for (k = 0; k < 3; k++) if (t >= CP + 0.3 + k * 0.95 + 0.9) c++; for (k = 0; k < NC; k++) if (t >= 34.0 + 0.125 * k + 0.2) c++; return c; }
    s.hud = function (t) { return t < EXP - 0.6 ? ['KNOBS (WEIGHTS)', '108'] : t < BL0 ? ['WRITTEN TO THE FILE', count(rt, t) + ' of 108'] : t < CP ? ['SET FROM THE FILE', count(lt, t) + ' of 108', C.teal] : ['MACHINES RUNNING THIS FILE', String(copies(t)), C.teal]; };
    s.extra = function (ctx, t, P, th) {
      var b, i, j, k, a;
      a = 1 - c01((t - RIG) / 0.5); if (a > 0) { ctx.globalAlpha = a; ctx.fillStyle = C.dim; ctx.textBaseline = 'middle'; ctx.textAlign = 'center'; ctx.font = font(700, 12); ctx.fillText('TRAINING', PX, TRAY.y - 8); ctx.fillText('TEXT', PX, TRAY.y + 8); ctx.globalAlpha = 1; smallChip(ctx, CHIP_X, TRAY.y, 'stop', 0, 0, 0, 0.55 * a); }
      // what is left behind, and what is kept
      a = c01((t - RIG) / 0.4) * (1 - c01((t - (NOT0 - 0.4)) / 0.4));
      if (a > 0) { ctx.save(); ctx.globalAlpha *= a; panelTitle(ctx, 'NOT IN THE RESULT', C.coral, 250); var items = ['the training text', 'the errors', 'the feedback'];
        for (k = 0; k < 3; k++) { var st = c01((t - RIG - 0.5 - 0.55 * k) / 0.4), y = 277 + 23 * k; ctx.fillStyle = mix(C.text, C.faint, st); ctx.font = font(500, 13); ctx.textAlign = 'center'; ctx.fillText(items[k], PX, y); var tw = ctx.measureText(items[k]).width; if (st > 0) { ctx.strokeStyle = C.coral; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(PX - tw / 2 - 4, y); ctx.lineTo(PX - tw / 2 - 4 + (tw + 8) * st, y); ctx.stroke(); } }
        var ka = c01((t - RIG - 2.3) / 0.4); ctx.globalAlpha *= ka; panelTitle(ctx, 'THE RESULT', C.gold, 372); ctx.fillStyle = C.text; ctx.font = font(600, 13); ctx.fillText('the setting of every knob', PX, 396); ctx.restore(); }
      // after rounding: the score of each right word, before and after
      a = c01((t - NOT0 - 0.2) / 0.4) * (1 - c01((t - (BL0 - 0.4)) / 0.4));
      if (a > 0) { ctx.save(); ctx.globalAlpha *= a; panelTitle(ctx, 'ROUNDED TO 16 NOTCHES', C.amber, 250); ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.textAlign = 'center'; ctx.fillText('score of each right word', PX, 268); ctx.fillStyle = C.faint; ctx.font = font(700, 10); ctx.textAlign = 'right'; ctx.fillText('BEFORE', PX + 22, 292); ctx.fillText('AFTER', PX + 74, 292);
        for (k = 0; k < 6; k++) { var ra = c01((t - NOT1 - 0.2 - 0.3 * k) / 0.25), ry = 313 + 21 * k; if (ra <= 0) continue; ctx.globalAlpha = a * ra; ctx.textAlign = 'left'; ctx.fillStyle = C.text; ctx.font = font(600, 13); ctx.fillText(TM.SUCC[k], PX - 72, ry); ctx.textAlign = 'right'; ctx.fillStyle = C.dim; ctx.font = font(500, 13); ctx.fillText((RB[k] * 100).toFixed(1) + '%', PX + 22, ry); ctx.fillStyle = C.text; ctx.font = font(700, 13); ctx.fillText((RA[k] * 100).toFixed(1) + '%', PX + 74, ry); }
        ctx.restore(); }
      // the file: three tables, one row per sender, one column per receiver
      var ca = eio((t - (EXP - 0.9)) / 0.6);
      if (ca > 0) { ctx.save(); ctx.translate((1 - ca) * 130, 0); rr(ctx, CX, CY, 110, 382, 10); ctx.fillStyle = C.panel; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.line3; ctx.stroke();
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.text; ctx.font = font(700, 12); ctx.fillText('MODEL FILE', CX + 55, CY + 14); var names = ['tokens → layer 1', 'layer 1 → layer 2', 'layer 2 → words'];
        for (b = 0; b < 3; b++) { ctx.fillStyle = C.dim; ctx.font = font(500, 10); ctx.fillText(names[b], CX + 55, CY + 37 + b * 112);
          for (i = 0; i < N; i++) for (j = 0; j < N; j++) { var c = cell(b, i, j), wr = c01((t - rt(b, i, j) - 0.55) / 0.2), u = U(t < NOT0 ? THF : t < NOT1 ? TM.lerpTh(THF, THQ, eio((t - NOT0) / (NOT1 - NOT0))) : THQ, b, i, j), fl = t >= NOT0 && t < NOT1 + 0.3 ? Math.sin(PI * c01((t - NOT0) / (NOT1 - NOT0 + 0.3))) : 0, snd = Math.sin(PI * c01((t - lt(b, i, j)) / 0.35));
            ctx.fillStyle = wr > 0 ? css(mixA(mixA(hex(C.track), hex(C.amberF), wr * (0.18 + 0.82 * u)), hex(C.spark), 0.45 * fl + 0.6 * (t >= LD ? snd : 0))) : C.cell; ctx.fillRect(c[0] - 6.5, c[1] - 6.5, 13, 13); } }
        var fs = t < NOT0 ? count(rt, t) / 108 : lerp(1, 0.25, eio((t - NOT0 - 0.3) / 1.4)); ctx.fillStyle = C.dim; ctx.font = font(700, 10); ctx.fillText('FILE SIZE', CX + 55, CY + 398); ctx.fillStyle = C.track; ctx.fillRect(CX, CY + 408, 110, 8); ctx.fillStyle = C.amberF; ctx.fillRect(CX, CY + 408, 110 * fs, 8);
        ctx.fillStyle = C.dim; ctx.font = font(500, 11); ctx.fillText('108 × ' + (t < NOT0 + 1.0 ? '16' : '4') + ' bits', CX + 55, CY + 428); ctx.restore(); }
      // each setting on its way into the file, and later out of it
      function fly(x0, y0, x1, y1, e, col) { var mx = (x0 + x1) / 2 + 30, my = Math.min(y0, y1) - 26, f = sm(e), xa = lerp(lerp(x0, mx, f), lerp(mx, x1, f), f), ya = lerp(lerp(y0, my, f), lerp(my, y1, f), f); ctx.globalAlpha = Math.sin(PI * c01(e)) * 0.9 + 0.1; ctx.beginPath(); ctx.arc(xa, ya, 2.8, 0, TAU); ctx.fillStyle = col; ctx.fill(); ctx.globalAlpha = 1; }
      if (t > EXP && t < NOT0) for (b = 0; b < 3; b++) for (i = 0; i < N; i++) for (j = 0; j < N; j++) { var e1 = (t - rt(b, i, j)) / 0.6; if (e1 > 0 && e1 < 1) { var kx = knobXY(b, i, j), c1 = cell(b, i, j); fly(kx[0], kx[1], c1[0], c1[1], e1, C.goldF); } }
      if (t > LD && t < LOCK + 0.5) for (b = 0; b < 3; b++) for (i = 0; i < N; i++) for (j = 0; j < N; j++) { var e2 = (t - lt(b, i, j)) / 0.6; if (e2 > 0 && e2 < 1) { var k2 = knobXY(b, i, j), c2 = cell(b, i, j); fly(c2[0], c2[1], k2[0], k2[1], e2, C.teal); } }
      // the sweep that brings in a new, blank machine
      if (t > BL0 && t < BL1) { var sx = sweepX(t), g = ctx.createLinearGradient(sx - 90, 0, sx, 0); g.addColorStop(0, rgba(C.wash, 0)); g.addColorStop(1, rgba(C.wash, 0.22)); ctx.fillStyle = g; ctx.fillRect(sx - 90, 104, 90, 512); ctx.fillStyle = rgba(C.flash, 0.8); ctx.fillRect(sx - 1, 104, 2, 512); }
      // copies: the same file in more machines
      a = c01((t - CP) / 0.4);
      if (a > 0) { panelTitle(ctx, 'THE SAME FILE IN', C.teal, 242); panelTitle(ctx, 'MORE MACHINES', C.teal, 259);
        for (k = 0; k < 3; k++) { var t0 = CP + 0.3 + k * 0.95, e3 = c01((t - t0) / 0.9), on = c01((t - t0 - 0.9) / 0.3), my2 = 308 + 68 * k; miniMachine(ctx, PX, my2, 1.7, c01((t - t0 + 0.2) / 0.3), on);
          if (e3 > 0 && e3 < 1) { var f3 = sm(e3), fx = lerp(CX + 55, PX, f3), fy = lerp(CY + 190, my2, f3) - 60 * Math.sin(PI * f3); ctx.save(); ctx.globalAlpha = 0.95; rr(ctx, fx - 11, fy - 15, 22, 30, 4); ctx.fillStyle = C.panel; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.amber; ctx.stroke(); ctx.fillStyle = C.amberF; for (var q = 0; q < 3; q++) ctx.fillRect(fx - 6, fy - 9 + q * 8, 12, 4); ctx.restore(); } }
        for (k = 0; k < NC; k++) { var t1 = 34.0 + 0.125 * k; miniMachine(ctx, 262 + k * 40.5, 668, 0.74 * back((t - t1) / 0.3), c01((t - t1) / 0.15), c01((t - t1 - 0.2) / 0.25)); } }
    };
    s.caps = [[0.2, 4.4, 'Training is over. What it produced is one thing only: the setting of every knob.'],
      [4.6, 8.4, 'The text, the errors and the feedback did their job. None of them is in the result.'],
      [8.6, 13.0, 'Export: every setting is read off and written into a file, table by table.'],
      [13.2, 17.4, 'That file is the model. Here it holds 108 numbers. A real one holds billions.'],
      [17.6, 22.1, 'Often each number is rounded to fewer notches. The file shrinks, the answers barely move.'],
      [22.3, 25.8, 'Any machine with the same build can load the file. A new machine starts blank.'],
      [26.0, 30.4, 'The file sets every knob. Then the knobs are locked: at inference nothing turns.'],
      [30.6, 37, 'One file, as many copies as there are machines. Next: inference.']];
  })();
  // ---------- shared by the inference stages: the odds strip (each word's share of it is its score) and the ball that picks ----------
  var SX0 = 244, SX1 = 1106, SY = 470, SH = 20;
  function oddsX(q, u) { return SX0 + (SX1 - SX0) * u; }
  function ballX(q, u, e, ghost) { var tau = c01(e) * 2.6; return oddsX(q, u) + (ghost ? -230 : 260) * Math.exp(-1.45 * tau) * Math.cos(5.6 * tau); }
  function oddsSpan(q, b) { var a = 0; for (var k = 0; k < b; k++) a += q[k]; return [a, a + q[b]]; }
  function oddsBin(q, u) { var a = 0; for (var b = 0; b < N; b++) { a += q[b]; if (u < a) return b; } return N - 1; }
  function oddsStrip(ctx, q, a, win, wa, bx) {
    if (a <= 0) return; var b; ctx.save(); ctx.globalAlpha *= a; rr(ctx, SX0 - 10, SY - 30, SX1 - SX0 + 20, SH + 44, 10); ctx.fillStyle = rgba(C.bg, 0.9); ctx.fill();
    ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.gold; ctx.font = font(700, 11); ctx.fillText('THE ODDS: EACH WORD GETS A STRETCH AS WIDE AS ITS SCORE', SX0, SY - 16);
    for (b = 0; b < N; b++) { var sp = oddsSpan(q, b), x0 = oddsX(q, sp[0]), x1 = oddsX(q, sp[1]), on = win === b ? wa : 0;
      ctx.fillStyle = on > 0 ? mix(b % 2 ? C.seg2 : C.seg1, C.goldF, 0.75 * on) : b % 2 ? C.seg2 : C.seg1; ctx.fillRect(x0 + 1, SY, Math.max(1, x1 - x0 - 2), SH);
      if (bx !== undefined && bx >= x0 && bx < x1 && on <= 0) { ctx.fillStyle = rgba(C.halo, 0.32); ctx.fillRect(x0 + 1, SY, Math.max(1, x1 - x0 - 2), SH); }
      ctx.strokeStyle = on > 0 ? mix(C.line3, C.gold, on) : C.line3; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo((x0 + x1) / 2, SY + SH + 1); ctx.lineTo(XC[b], BIN.top - 5); ctx.stroke();
      ctx.textAlign = 'center'; ctx.fillStyle = on > 0.5 ? C.onGold : C.text; ctx.font = font(700, 12); if (x1 - x0 > 76) ctx.fillText(TM.BIN[b] + '  ' + Math.round(q[b] * 100) + '%', (x0 + x1) / 2, SY + SH / 2 + 0.5); else if (x1 - x0 > 30) ctx.fillText(TM.BIN[b], (x0 + x1) / 2, SY + SH / 2 + 0.5); }
    ctx.restore();
  }
  function pickBall(ctx, q, u, e, a, ghost) { // e 0..1: the ball drops onto the strip, rolls, and settles at share u of its length
    if (a <= 0 || e <= 0) return; var xt = oddsX(q, u), k, x, y;
    function at(ee) { var tau = ee * 2.6; return [xt + (ghost ? -230 : 260) * Math.exp(-1.45 * tau) * Math.cos(5.6 * tau), SY - 10.5 - 150 * Math.pow(1 - c01(ee / 0.16), 2) - 16 * Math.abs(Math.sin(5.6 * tau)) * Math.exp(-1.7 * tau)]; }
    for (k = 4; k >= 1; k--) { var pk = at(Math.max(0, e - 0.012 * k)); ctx.beginPath(); ctx.arc(pk[0], pk[1], 10 - k, 0, TAU); ctx.fillStyle = ghost ? rgba(C.ghost, 0.1 * a) : rgba(C.goldF, 0.13 * a); ctx.fill(); }
    x = at(e)[0]; y = at(e)[1];
    ctx.save(); ctx.globalAlpha *= a * (ghost ? 0.6 : 1); ctx.beginPath(); ctx.arc(x, y, 10, 0, TAU); ctx.fillStyle = ghost ? C.ghost : C.goldF; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = rgba(C.bg, 0.9); ctx.stroke();
    ctx.globalAlpha *= 0.6; ctx.beginPath(); ctx.arc(x - 3, y - 3.3, 3, 0, TAU); ctx.fillStyle = C.gloss; ctx.fill(); ctx.restore(); return [x, y];
  }
  function lockAll() { return { lock: 1 }; }

  // ---------- stage 6: inference. One calculation, one pick, one token ----------
  (function () {
    var s = new Stage('Inference: one token'); STAGES.push(s);
    var P1 = 2.8, ST0 = 8.5, B1 = 9.3, B1E = 11.9, GH = 13.5, GHE = 15.9, POP = 17.6, TR0 = 18.6, TR1 = 22.6, P2 = 23.5, ST2 = 27.6, B2 = 28.2, B2E = 30.2, POP2 = 30.8, SXc = [], i;
    s.passes = [Pass(P1, 1.8, THQ, 5), Pass(P2, 1.3, THQ, 6)]; s.kmode = lockAll; s.idle = function () { return 0.5; };
    var q1 = s.passes[0].val[3], q2 = s.passes[1].val[3], W1 = argmax(q1), W2 = argmax(q2), w5 = TM.weights(5), w6 = TM.weights(6);
    var sp1 = oddsSpan(q1, W1), U1p = sp1[0] + 0.55 * (sp1[1] - sp1[0]), ALT = 4, spa = oddsSpan(q1, ALT), UA = spa[0] + 0.45 * (spa[1] - spa[0]), sp2 = oddsSpan(q2, W2), U2p = sp2[0] + 0.5 * (sp2[1] - sp2[0]);
    function st0(i) { return 0.3 + 0.3 * (4 - i); } function arr(i) { return st0(i) + 0.6; }
    s.theta = function () { return THQ; };
    s.status = function () { return ['locked', C.teal]; };
    s.hud = function (t) { return ['ANSWER SO FAR', t < B1E + 0.5 ? '…' : t < POP2 ? 'mat …' : 'mat (finished)', t < B1E + 0.5 ? C.dim : C.gold]; };
    s.tiles = function (t) { var u = eio((t - TR1) / 0.4); return { n: 6, get: function (i) { return i < 5 ? { a: c01((t - arr(i)) / 0.25), act: 1, val: lerp(w5[i], w6[i], u), pop: eio((t - arr(i) - 0.12) / 0.35) } : { a: c01((t - TR1 + 0.1) / 0.25), act: 1, val: w6[5], pop: eio((t - TR1) / 0.35) }; } }; };
    s.win = function (t) { return t < P2 ? { bin: W1, a: c01((t - B1E - 0.45) / 0.3) * (1 - c01((t - TR0 - 0.2) / 0.5)) } : { bin: W2, a: c01((t - B2E - 0.4) / 0.3) }; };
    s.extra = function (ctx, t) {
      if (t < arr(0)) { // the prompt arrives as a sentence and is cut into tokens
        if (!SXc.length) { ctx.font = font(650, 26); var x = 226; for (i = 0; i < 5; i++) { var w = ctx.measureText(TM.TOK[i]).width; SXc[i] = x + w / 2; x += w + 11; } }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.text;
        for (i = 0; i < 5; i++) { if (t >= arr(i)) continue; var u = eio((t - st0(i)) / 0.6); ctx.font = font(650, lerp(26, sz(22, 32), u)); ctx.fillText(TM.TOK[i], lerp(SXc[i], XC[i] + 14, u), TRAY.y + 1); } }
      if (t < 1.5) tag(ctx, 430, TRAY.y - 35, 'a prompt from a user', C.pale, 1 - c01((t - 1.1) / 0.4), 12);
      // the pick, first token
      var sa = c01((t - ST0) / 0.5) * (1 - c01((t - POP - 0.2) / 0.5)), wa = c01((t - B1E - 0.1) / 0.3) * (t > GH - 0.3 && t < GHE + 1.1 ? 1 - 0.75 * c01((t - GH + 0.3) / 0.3) * (1 - c01((t - GHE - 0.8) / 0.3)) : 1);
      oddsStrip(ctx, q1, sa, W1, wa, t > B1 && t < B1E ? ballX(q1, U1p, (t - B1) / (B1E - B1), false) : t > GH && t < GHE ? ballX(q1, UA, (t - GH) / (GHE - GH), true) : undefined);
      if (sa > 0) { var e1 = (t - B1) / (B1E - B1); if (e1 > 0 && t < B1E + 0.6) { var into = c01((t - B1E) / 0.5), p = pickBall(ctx, q1, U1p, Math.min(1, e1), sa * (1 - into), false); }
        else if (t >= B1E + 0.6) pickBall(ctx, q1, U1p, 1, sa * 0.0, false);
        var eg = (t - GH) / (GHE - GH), ga = c01((t - GH) / 0.2) * (1 - c01((t - GHE - 0.8) / 0.4));
        if (eg > 0 && ga > 0) { var pg = pickBall(ctx, q1, UA, Math.min(1, eg), sa * ga, true); tag(ctx, oddsX(q1, UA), SY - 44, eg < 1 ? 'another run of the same prompt' : 'another run: “' + TM.BIN[ALT] + '”', C.pale, ga, 12); } }
      if (t >= B1E && t < B1E + 0.55) { var f = sm((t - B1E) / 0.5), bx = lerp(oddsX(q1, U1p), XC[W1], f), by = lerp(SY - 9, BIN.top + 24, f); ctx.beginPath(); ctx.arc(bx, by, 10 * (1 - 0.3 * f), 0, TAU); ctx.fillStyle = C.goldF; ctx.fill(); }
      // the picked token lifts out of its bin, rides the rail and the lift, and joins the prompt
      if (t >= POP && t < TR1 + 0.3) { var pe = back((t - POP) / 0.5), tu = c01((t - TR0) / (TR1 - TR0)), pos = t < TR0 ? [XC[W1], lerp(BIN.top + 30, BIN.top - 34, pe) + (t > POP + 0.5 ? 2.2 * Math.sin((t - POP) * 4.4) : 0)] : tripXY(W1, 5, tu);
        goldTile(ctx, pos[0], pos[1], t < TR0 ? 0.5 + 0.5 * pe : lerp(1, 1.18, c01((tu - 0.85) / 0.15)), TM.BIN[W1], 1 - c01((t - TR1) / 0.25), t < TR0 + 0.4 ? 'NEXT TOKEN' : null); }
      // second token: the pick lands on "stop"
      var sb = c01((t - ST2) / 0.4) * (1 - c01((t - POP2 - 0.1) / 0.5)); oddsStrip(ctx, q2, sb, W2, c01((t - B2E - 0.1) / 0.3), t > B2 && t < B2E ? ballX(q2, U2p, (t - B2) / (B2E - B2), false) : undefined);
      if (sb > 0 && t < B2E + 0.6) { var e2 = (t - B2) / (B2E - B2); if (e2 > 0) pickBall(ctx, q2, U2p, Math.min(1, e2), 1 - c01((t - B2E) / 0.5), false); }
      if (t >= B2E && t < B2E + 0.55) { var f2 = sm((t - B2E) / 0.5); ctx.beginPath(); ctx.arc(lerp(oddsX(q2, U2p), XC[W2], f2), lerp(SY - 9, BIN.top + 24, f2), 10 * (1 - 0.3 * f2), 0, TAU); ctx.fillStyle = C.goldF; ctx.fill(); }
      if (t >= POP2) { var p2 = back((t - POP2) / 0.5); goldTile(ctx, XC[W2], lerp(BIN.top + 30, BIN.top - 34, p2) + (t > POP2 + 0.5 ? 2.2 * Math.sin((t - POP2) * 4.4) : 0), 0.5 + 0.5 * p2, TM.BIN[W2], 1, t < POP2 + 1.3 ? 'NEXT TOKEN' : 'END OF ANSWER');
        var ra = c01((t - POP2 - 1.6) / 0.5), pr = 0.5 + 0.5 * Math.sin(t * 4.2); if (ra > 0) { ctx.save(); ctx.globalAlpha = ra; rr(ctx, XC[5] - TRAY.w / 2 - 5, TRAY.y - TRAY.h / 2 - 5, TRAY.w + 10, TRAY.h + 10, 14); ctx.lineWidth = 8 + 6 * pr; ctx.strokeStyle = rgba(C.gold, 0.12 + 0.18 * pr); ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.gold; ctx.stroke(); ctx.restore(); } }
    };
    s.caps = [[0.2, 4.6, 'Inference. A prompt comes in. The knobs are locked, so the machine can only calculate.'],
      [4.8, 8.4, 'The same single pass: every token, every tube, and one score per word at the end.'],
      [8.5, 13.3, 'Now one word is picked. The scores are the odds: a ball is dropped, and where it lands is the next token.'],
      [13.5, 17.4, 'Most often it lands on the top word. Sometimes on another: that is why answers can differ.'],
      [17.6, 23.3, 'The picked token goes back to the top and joins the prompt. The context is one token longer.'],
      [23.5, 27.4, 'Then the calculation runs again, for the next token.'],
      [27.6, 32.4, '“stop” is picked. The answer, “mat”, is finished.'],
      [32.6, 37, 'One pass and one pick for every token. A long answer is thousands of both.']];
  })();
  // ---------- stage 7: the loop. Each picked token joins the context and triggers one more pass, until "stop" ----------
  (function () {
    var s = new Stage('The loop'); STAGES.push(s);
    var PS = [1.9, 9.0, 14.7, 19.8, 24.85], PD = [1.3, 0.95, 0.8, 0.8, 0.8], TD = [2.1, 1.8, 1.65, 1.6], PE = [], TR0 = [], TR1 = [], TOP = [], k, SXc = [], END;
    for (k = 0; k < 5; k++) { var p = Pass(PS[k], PD[k], THQ, 2 + k); if (k > 0) p.old = 1 + k; s.passes.push(p); TOP[k] = argmax(p.val[3]); PE[k] = PS[k] + 3 * PD[k] + 0.15; if (k < 4) { TR0[k] = PE[k] + 0.55; TR1[k] = TR0[k] + TD[k]; } }
    END = PE[4]; s.kmode = lockAll; s.idle = function () { return 0.5; };
    function st0(i) { return 0.25 + 0.3 * (1 - i); } function arr(i) { return st0(i) + 0.55; }
    function nAt(t) { var n = 2; for (var j = 0; j < 4; j++) if (t >= TR1[j]) n = 3 + j; return n; }
    function valAt(i, t) { var n = nAt(t), w1 = TM.weights(n), cur = i < n ? w1[i] : 0; if (n === 2) return cur; var w0 = TM.weights(n - 1), prev = i < n - 1 ? w0[i] : cur; return lerp(prev, cur, eio((t - TR1[n - 3]) / 0.4)); }
    s.theta = function () { return THQ; };
    s.glow = function (t) { var g = [0, 0, 0]; if (t < 32.5) return g; var ph = ((t - 32.5) * 3.4) % 1, b = Math.min(2, Math.floor(ph * 3)); g[b] = 0.7 * Math.sin(PI * (ph * 3 - b)) * c01((t - 32.5) / 0.4); return g; };   // a long answer: pass after pass
    s.status = function () { return ['locked', C.teal]; };
    var WORDS = TOP.map(function (b) { return TM.BIN[b]; });
    s.hud = function (t) { var out = [], j; for (j = 0; j < 4; j++) if (t >= PE[j] + 0.3) out.push(WORDS[j]); return ['ANSWER SO FAR', out.join(' ') + (t >= END + 0.3 ? '' : ' …'), out.length ? C.gold : C.dim]; };
    s.tiles = function (t) { return { n: 6, get: function (i) { return i < 2 ? { a: c01((t - arr(i)) / 0.25), act: 1, val: valAt(i, t), pop: eio((t - arr(i) - 0.12) / 0.35) } : { a: c01((t - TR1[i - 2] + 0.1) / 0.25), act: 1, val: valAt(i, t), pop: eio((t - TR1[i - 2]) / 0.35) }; } }; };
    s.win = function (t) { var j = -1, q; for (q = 0; q < 5; q++) if (t >= PE[q]) j = q; if (j < 0) return null; return { bin: TOP[j], a: c01((t - PE[j]) / 0.3) * (j < 4 ? 1 - c01((t - TR0[j] - 0.15) / 0.4) : 1) }; };
    s.extra = function (ctx, t) {
      var i, j, n = nAt(t);
      if (t < arr(0)) { if (!SXc.length) { ctx.font = font(650, 26); var x = 226; for (i = 0; i < 2; i++) { var w = ctx.measureText(TM.TOK[i]).width; SXc[i] = x + w / 2; x += w + 11; } }
        ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.text;
        for (i = 0; i < 2; i++) { if (t >= arr(i)) continue; var u = eio((t - st0(i)) / 0.55); ctx.font = font(650, lerp(26, sz(22, 32), u)); ctx.fillText(TM.TOK[i], lerp(SXc[i], XC[i] + 14, u), TRAY.y + 1); } }
      if (t < 1.5) tag(ctx, 420, TRAY.y - 35, 'a prompt of two tokens', C.pale, 1 - c01((t - 1.1) / 0.4), 12);
      // tokens whose numbers were worked out in an earlier pass carry a teal tick: kept, not redone
      for (i = 0; i < n; i++) { var since = i < 2 ? PS[0] + 3 * PD[0] : PS[i - 1] + 3 * PD[i - 1], ka = c01((t - since) / 0.4); if (ka <= 0) continue; var bx = XC[i] + TRAY.w / 2 - 9, by = TRAY.y - TRAY.h / 2 + 9;
        ctx.save(); ctx.globalAlpha = ka; ctx.beginPath(); ctx.arc(bx, by, 7.5, 0, TAU); ctx.fillStyle = C.teal; ctx.fill(); ctx.strokeStyle = C.bg; ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.beginPath(); ctx.moveTo(bx - 3.4, by + 0.2); ctx.lineTo(bx - 0.9, by + 2.8); ctx.lineTo(bx + 3.6, by - 2.6); ctx.stroke(); ctx.restore(); }
      var la = c01((t - PS[1] - 0.3) / 0.4) * (1 - c01((t - END - 0.6) / 0.4));
      if (la > 0) { ctx.save(); ctx.globalAlpha = la; ctx.beginPath(); ctx.arc(PX - 62, 262, 7.5, 0, TAU); ctx.fillStyle = C.teal; ctx.fill(); ctx.strokeStyle = C.bg; ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(PX - 65.4, 262.2); ctx.lineTo(PX - 62.9, 264.8); ctx.lineTo(PX - 58.4, 259.4); ctx.stroke();
        ctx.fillStyle = C.text; ctx.font = font(600, 13); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('kept from an', PX - 46, 255); ctx.fillText('earlier pass', PX - 46, 271); ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.textAlign = 'center'; ctx.fillText('only the newest token', PX, 300); ctx.fillText('is worked out again', PX, 316); ctx.restore(); }
      // each picked token lifts out of its bin, rides the rail and the lift, and lands in the next free tray
      for (j = 0; j < 4; j++) { if (t < PE[j] || t > TR1[j] + 0.3) continue; var pe = back((t - PE[j]) / 0.45), tu = c01((t - TR0[j]) / (TR1[j] - TR0[j])), pos = t < TR0[j] ? [XC[TOP[j]], lerp(BIN.top + 30, BIN.top - 34, pe)] : tripXY(TOP[j], 2 + j, tu);
        goldTile(ctx, pos[0], pos[1], t < TR0[j] ? 0.5 + 0.5 * pe : lerp(1, 1.18, c01((tu - 0.85) / 0.15)), WORDS[j], 1 - c01((t - TR1[j]) / 0.25), t < TR0[j] + 0.3 ? 'NEXT TOKEN' : null); }
      if (t >= END) { var p2 = back((t - END) / 0.5); goldTile(ctx, XC[TOP[4]], lerp(BIN.top + 30, BIN.top - 34, p2) + (t > END + 0.5 ? 2.2 * Math.sin((t - END) * 4.4) : 0), 0.5 + 0.5 * p2, WORDS[4], 1, t < END + 1.2 ? 'NEXT TOKEN' : 'END OF ANSWER');
        // the answer: the four tokens the machine added itself
        for (i = 2; i < 6; i++) { var ra = c01((t - END - 0.9 - 0.25 * (i - 2)) / 0.4), wv = 0.5 + 0.5 * Math.sin(t * 4.2 - i * 0.9); if (ra <= 0) continue; ctx.save(); ctx.globalAlpha = ra; rr(ctx, XC[i] - TRAY.w / 2 - 5, TRAY.y - TRAY.h / 2 - 5, TRAY.w + 10, TRAY.h + 10, 14); ctx.lineWidth = 8 + 6 * wv; ctx.strokeStyle = rgba(C.gold, 0.1 + 0.2 * wv); ctx.stroke(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.gold; ctx.stroke(); ctx.restore(); }
        var sa = c01((t - END - 1.4) / 0.5) * (1 - c01((t - 32.1) / 0.3)), sb = c01((t - 32.5) / 0.4);
        if (sb > 0) { ctx.save(); ctx.globalAlpha = sb; panelTitle(ctx, 'A 500-WORD ANSWER', C.gold, 250); ctx.fillStyle = C.text; ctx.font = font(700, 22); ctx.textAlign = 'center'; ctx.fillText(commas(lerp(5, 650, eio((t - 32.7) / 3.7))) + ' passes', PX, 282); ctx.fillStyle = C.dim; ctx.font = font(500, 13); ctx.fillText('one for every token', PX, 310); ctx.restore(); }
        if (sa > 0) { ctx.save(); ctx.globalAlpha = sa; panelTitle(ctx, 'THE LOOP RAN', C.gold, 250); ctx.fillStyle = C.text; ctx.font = font(700, 22); ctx.textAlign = 'center'; ctx.fillText('5 passes', PX, 282); ctx.fillStyle = C.dim; ctx.font = font(500, 13); ctx.fillText('4 words out,', PX, 310); ctx.fillText('then “stop”', PX, 328); ctx.restore(); } }
    };
    s.caps = [[0.2, 5.8, 'A prompt of two tokens. One pass gives the scores. Here the machine takes the top word.'],
      [6.0, 11.8, 'The new token joins the context, and the whole thing runs again. That is the loop.'],
      [12.0, 19.2, 'Each pass only has to work out the newest token. What was calculated before is kept.'],
      [19.4, 27.2, 'Token after token, the context grows and the answer with it.'],
      [27.4, 32.0, 'Until “stop” is picked. Five passes for an answer of four words.'],
      [32.2, 37, 'A real answer of 500 words is 500 passes or more, each through billions of knobs.']];
  })();
  // ---------- shared by the scale stages: the real board as a field of dots, one row per layer ----------
  function hash2(a, b) { var x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); }
  function logCount(a, b, u) { return Math.exp(lerp(Math.log(a), Math.log(b), eio(u))); }
  function toySnap() { if (!SNAP) { SNAP = document.createElement('canvas'); SNAP.width = Math.round(W * DPR); SNAP.height = Math.round(H * DPR); var c = SNAP.getContext('2d'); c.scale(DPR, DPR); board(c, STAGES[5], 5, 8.35); } return SNAP; }
  function dotTex(w, h, rows) { var key = w + 'x' + h + 'x' + rows; if (!DOTS[key]) { var cv = document.createElement('canvas'); cv.width = Math.round(w * DPR); cv.height = Math.round(h * DPR); var c = cv.getContext('2d'); c.scale(DPR, DPR); var rh = h / rows, n = Math.floor(w / 4);
      for (var r = 0; r < rows; r++) for (var q = 0; q < n; q++) { var hh = hash2(r, q); c.fillStyle = hh > 0.86 ? C.dot3 : hh > 0.5 ? C.dot2 : C.dot1; c.fillRect(q * 4, r * rh + (rh - 2.4) / 2, 2.4, 2.4); } DOTS[key] = cv; } return DOTS[key]; }
  function litRows(ctx, tex, x, y, w, h, rows, yc, spread, a, segOn) { // brighten the rows around yc: the wave of one pass. segOn (optional) says which stretches of a row take part
    var rh = h / rows, r0 = Math.max(0, Math.floor((yc - y) / rh - spread * 2.5)), r1 = Math.min(rows - 1, Math.ceil((yc - y) / rh + spread * 2.5)), r, sg;
    ctx.save(); ctx.globalCompositeOperation = LIT;
    for (r = r0; r <= r1; r++) { var d = (y + (r + 0.5) * rh - yc) / (rh * spread), g = Math.exp(-d * d) * a; if (g < 0.03) continue;
      if (!segOn) { ctx.globalAlpha = g; ctx.drawImage(tex, 0, r * rh * DPR, tex.width, rh * DPR, x, y + r * rh, w, rh); ctx.fillStyle = rgba(C.wash, 0.16 * WASH * g); ctx.fillRect(x, y + r * rh, w, rh); }
      else for (sg = 0; sg < segOn.n; sg++) { if (!segOn.f(r, sg)) continue; var sx = w * sg / segOn.n, sw = w / segOn.n; ctx.globalAlpha = g; ctx.drawImage(tex, sx * DPR, r * rh * DPR, sw * DPR, rh * DPR, x + sx, y + r * rh, sw, rh); ctx.fillStyle = rgba(C.wash, 0.2 * WASH * g); ctx.fillRect(x + sx, y + r * rh, sw, rh); } }
    ctx.restore();
  }
  function bigNum(ctx, x, y, label, value, sub, col) { ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.fillText(label, x, y); ctx.fillStyle = col || C.text; ctx.font = font(700, 33); ctx.fillText(value, x, y + 31); if (sub) { ctx.fillStyle = C.faint; ctx.font = font(500, 12); ctx.fillText(sub, x, y + 58); } }

  // ---------- stage 8: real size. The same machine with the numbers of a real model ----------
  (function () {
    var s = new Stage('Real size'); STAGES.push(s);
    var BX = 452, BY = 132, BW = 760, BH = 492, ROWS = 96, SW0 = 13.4, SWP = 1.7, SWD = 1.25, MOE = 26.6, NSEG = 8;
    function done(t) { var c = 0; for (var k = 0; k < 20; k++) if (t >= SW0 + k * SWP + SWD + 0.55) c++; return c; }
    s.hud = function (t) { return t < 5.4 ? ['KNOBS', '108'] : t < MOE ? ['BUILD SHOWN', 'GPT-3 (2020)'] : ['EXPERT GROUPS', 'only some are used', C.amber]; };
    s.draw = function (ctx, t) {
      var tex = dotTex(BW, BH, ROWS), snap = toySnap(), k, i, zu = eio((t - 0.4) / 4.6), ba = c01((t - 1.4) / 2.6);
      var wf = lerp(0.07, 1, eio((t - 5.6) / 1.8)), hf = lerp(2 / ROWS, 1, eio((t - 7.2) / 1.8)), bf = lerp(0.03, 1, eio((t - 8.8) / 1.8)), moe = c01((t - MOE) / 0.8);
      if (ba > 0) { ctx.save(); ctx.globalAlpha = ba;
        rr(ctx, BX - 12, BY - 12, BW + 24, BH + 24, 10); ctx.fillStyle = C.inner; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.wall; ctx.stroke();
        ctx.drawImage(tex, 0, 0, tex.width * wf, tex.height * hf, BX, BY, BW * wf, BH * hf);
        var kf = Math.sin(PI * c01((t - 11.6) / 1.3)); if (kf > 0) { ctx.save(); ctx.globalCompositeOperation = LIT; ctx.globalAlpha = 0.7 * kf * ba; ctx.drawImage(tex, BX, BY, BW, BH); ctx.restore(); }   // all the knobs between the rows, counted
        if (moe > 0) { ctx.strokeStyle = rgba(C.amber, 0.55 * moe); ctx.lineWidth = 1.2; ctx.beginPath(); for (k = 1; k < NSEG; k++) { ctx.moveTo(BX + BW * k / NSEG, BY - 6); ctx.lineTo(BX + BW * k / NSEG, BY + BH + 6); } ctx.stroke(); ctx.fillStyle = rgba(C.bg, 0.35 * moe); ctx.fillRect(BX, BY, BW, BH); }
        // the word bins: a comb far too fine to draw one by one
        ctx.fillStyle = C.dot2; for (k = 0; k < 380 * bf; k++) ctx.fillRect(BX + k * 2, BY + BH + 20, 1, 9);
        ctx.fillStyle = C.faint; ctx.font = font(500, 11); ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText('layer 1', BX - 20, BY + 4); if (hf > 0.9) ctx.fillText('layer 96', BX - 20, BY + BH - 4);
        ctx.textAlign = 'left'; if (bf > 0.5) ctx.fillText('word bins', BX, BY + BH + 42); ctx.textAlign = 'right'; if (wf > 0.9) ctx.fillText('each dot stands for about 65 nodes', BX + BW, BY + BH + 42);
        ctx.restore(); }
      // one pass per token: a wave through every layer, then one word bin lights up and the token goes back to the top
      var ntok = 6 + done(t);
      for (k = 0; k < 20; k++) { var t0 = SW0 + k * SWP, u = (t - t0) / SWD; if (u < 0 || t > t0 + SWD + 0.6) continue; var inMoe = t0 >= MOE - 0.2;
        if (u <= 1.08) litRows(ctx, tex, BX, BY, BW, BH, ROWS, BY + BH * (0.03 + 0.94 * u), 3.2, 0.95 * c01(u / 0.06) * (1 - c01((u - 1) / 0.08)), inMoe ? { n: NSEG, f: (function (kk) { return function (r, sg) { return hash2(kk * 13 + Math.floor(r / 3), sg * 7.3) < 0.27 || (sg === (Math.floor(r / 3) * 5 + kk) % NSEG); }; })(k) } : null);
        var bxk = BX + 30 + hash2(k, 3.7) * (BW - 60), pu = (t - t0 - SWD) / 0.55;
        if (pu > 0 && pu < 1) { ctx.fillStyle = C.gold; ctx.fillRect(bxk - 1.5, BY + BH + 17, 3, 15); var f = sm(pu), tx = BX + (6 + k) * 25 + 10, gx = lerp(bxk, tx, f), gy = lerp(BY + BH + 24, 104, f) + 0, sx2 = BX + BW + 26; gx = f < 0.25 ? lerp(bxk, sx2, f / 0.25) : f < 0.75 ? sx2 : lerp(sx2, tx, (f - 0.75) / 0.25); gy = f < 0.25 ? BY + BH + 24 : f < 0.75 ? lerp(BY + BH + 24, 104, (f - 0.25) / 0.5) : 104;
          rr(ctx, gx - 10, gy - 5.5, 21, 11, 3); ctx.fillStyle = C.goldF; ctx.fill(); } }
      if (ba > 0.5) { ctx.save(); ctx.globalAlpha = c01((t - 4.2) / 0.8); for (i = 0; i < Math.min(ntok, 30); i++) { var nw = i >= 6 && i === ntok - 1 ? c01(1 - (t - (SW0 + (i - 6) * SWP + SWD + 0.55)) / 1.0) : 0; rr(ctx, BX + i * 25, 98.5, 21, 11, 3); ctx.fillStyle = i < 6 ? TCOL[i] : mix(C.ghost, C.goldF, nw); ctx.fill(); }
        ctx.fillStyle = C.faint; ctx.font = font(500, 11); ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText('tokens', BX - 20, 104); ctx.restore(); }
      // the toy machine shrinks into the corner of the real one
      var s0 = [198, 56, 960, 600], s1 = [BX + 3, BY + 2, 44, 27.5], zx = lerp(s0[0], s1[0], zu), zy = lerp(s0[1], s1[1], zu), zw = Math.exp(lerp(Math.log(s0[2]), Math.log(s1[2]), zu)), zh = zw * s0[3] / s0[2], za = 1 - c01((t - 5.5) / 0.6);
      if (za > 0) { ctx.save(); ctx.globalAlpha = za; if (zu > 0.5) { rr(ctx, zx - 3, zy - 3, zw + 6, zh + 6, 4); ctx.fillStyle = rgba(C.inner, 0.9 * c01((zu - 0.5) / 0.3)); ctx.fill(); }
        ctx.drawImage(snap, s0[0] * DPR, s0[1] * DPR, s0[2] * DPR, s0[3] * DPR, zx, zy, zw, zh);
        if (zu > 0.8) { var la = c01((zu - 0.8) / 0.2); ctx.globalAlpha = za * la; rr(ctx, zx - 3, zy - 3, zw + 6, zh + 6, 4); ctx.lineWidth = 1.5; ctx.strokeStyle = C.gold; ctx.stroke(); ctx.fillStyle = C.gold; ctx.font = font(600, 12); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('the toy (really smaller than one dot)', zx + zw + 12, zy + zh / 2); }
        ctx.restore(); }
      // the counters
      var X = 44, ca = c01((t - 5.2) / 0.5) * (1 - moe);
      if (ca > 0) { ctx.save(); ctx.globalAlpha = ca;
        bigNum(ctx, X, 150, 'WIDTH: NUMBERS PER TOKEN, IN EVERY LAYER', commas(logCount(6, 12288, (t - 5.6) / 1.8)), 'the toy has 6');
        bigNum(ctx, X, 252, 'DEPTH: LAYERS', commas(logCount(2, 96, (t - 7.2) / 1.8)), 'the toy has 2');
        bigNum(ctx, X, 354, 'WORD BINS', commas(logCount(6, 50257, (t - 8.8) / 1.8)), 'the toy has 6');
        bigNum(ctx, X, 456, 'KNOBS', commas(logCount(108, 175e9, (t - 10.4) / 2.6)), 'the toy has 108', C.amber);
        var ma = c01((t - 20.0) / 0.5); if (ma > 0) { ctx.globalAlpha = ca * ma; ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.fillText('MULTIPLY-AND-ADDS FOR ONE TOKEN', X, 566); ctx.fillStyle = C.text; ctx.font = font(700, 22); ctx.fillText('about 175 billion', X, 592); }
        ctx.restore(); }
      if (moe > 0) { ctx.save(); ctx.globalAlpha = moe;
        bigNum(ctx, X, 150, 'ONE MODEL BUILT FROM EXPERT GROUPS', 'DeepSeek-V3', '2024, its numbers are public');
        bigNum(ctx, X, 264, 'KNOBS STORED', commas(logCount(175, 671, (t - MOE - 0.4) / 1.6)) + ' billion', null, C.amber);
        bigNum(ctx, X, 352, 'KNOBS USED FOR EACH TOKEN', commas(logCount(175, 37, (t - MOE - 1.4) / 1.6)) + ' billion', 'the rest wait for other tokens', C.teal);
        var ga = c01((t - 32.4) / 0.6); ctx.globalAlpha = moe * ga; bigNum(ctx, X, 470, 'A RESEARCH MODEL OF 2021 ALREADY HAD', '1.2 trillion', 'GLaM, from Google');
        ctx.restore(); }
    };
    s.caps = [[0.2, 5.4, 'So far, a toy with 108 knobs. Now the same machine at the size of a real model.'],
      [5.6, 12.8, 'Wider, deeper, more words: 12,288 numbers for every token, 96 layers, 50,257 word bins.'],
      [13.0, 19.8, 'That makes 175 billion knobs. This build is GPT-3, from 2020; its numbers are public.'],
      [20.0, 26.4, 'One token still means one pass through all of it: about one multiply-and-add per knob.'],
      [26.6, 32.0, 'Newer models store even more, in expert groups, and use only a few groups for each token.'],
      [32.2, 37, 'One such model stores 671 billion knobs and uses 37 billion of them per token.']];
  })();
  // ---------- stage 9: across GPUs. The board is too big for one GPU's memory, so it is cut up, and the pieces must trade numbers ----------
  (function () {
    var s = new Stage('Across GPUs'); STAGES.push(s);
    var NG = 8, SWd = 110, HH = 190, TW = NG * SWd, AB0 = 7.8, BC0 = 20.0;
    function geo(t) { var ab = eio((t - AB0) / 2.0), bc = eio((t - BC0) / 2.0); return { ab: ab, bc: bc, x: function (g) { return lerp(200 + SWd * g, 102 + 138 * g, ab); }, yT: lerp(170, 132, bc), yB: lerp(170 + HH, 434, bc) }; }
    function frameBox(ctx, x, y, w, h, col, a, label, sub) { if (a <= 0) return; ctx.save(); ctx.globalAlpha *= a; rr(ctx, x, y, w, h, 8); ctx.lineWidth = 1.6; ctx.strokeStyle = col; ctx.stroke(); if (label) { ctx.fillStyle = col; ctx.font = font(700, 11); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(label, x + 8, y + 12); } if (sub) { ctx.fillStyle = C.faint; ctx.font = font(500, 10); ctx.textAlign = 'right'; ctx.textBaseline = 'middle'; ctx.fillText(sub, x + w - 7, y + 12); } ctx.restore(); }
    function litSlice(ctx, tex, g, half, dx, dy, yc, a) { var rh = HH / 48, r; ctx.save(); ctx.globalCompositeOperation = LIT;
      for (r = 0; r < 48; r++) { var d = (dy + (r + 0.5) * rh - yc) / (rh * 3), v = Math.exp(-d * d) * a; if (v < 0.03) continue; ctx.globalAlpha = v; ctx.drawImage(tex, g * SWd * DPR, (half * HH + r * rh) * DPR, SWd * DPR, rh * DPR, dx, dy + r * rh, SWd, rh); ctx.fillStyle = rgba(C.wash, 0.18 * WASH * v); ctx.fillRect(dx, dy + r * rh, SWd, rh); } ctx.restore(); }
    s.hud = function (t) { return ['ONE MODEL ON', t < AB0 + 1.4 ? '1 GPU?' : t < BC0 + 1.4 ? '8 GPUs, 1 server' : '16 GPUs, 2 servers', t < AB0 + 1.4 ? C.coral : C.text]; };
    s.draw = function (ctx, t) {
      var tex = dotTex(TW, 2 * HH, 96), G = geo(t), g, k, ina = c01(t / 0.8);
      // server frames
      var fa = c01((t - AB0 - 1.2) / 0.8);
      frameBox(ctx, 78, lerp(112, 84, G.bc), 1124, lerp(456, 256, G.bc), C.dim, fa, G.bc < 0.5 ? 'ONE SERVER, 8 GPUs' : 'SERVER 1: LAYERS 1 TO 48');
      frameBox(ctx, 78, 386, 1124, 256, C.dim, G.bc * c01((t - BC0 - 0.8) / 0.8), 'SERVER 2: LAYERS 49 TO 96');
      // the cluster network between the two servers
      var na = c01((t - BC0 - 1.6) / 0.8);
      if (na > 0) { ctx.save(); ctx.globalAlpha = na; rr(ctx, 330, 353, 620, 20, 6); ctx.fillStyle = C.panel; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.link; ctx.stroke(); ctx.fillStyle = C.link; ctx.font = font(700, 11); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('CLUSTER NETWORK (GPU TO GPU, BETWEEN SERVERS): ETHERNET OR INFINIBAND', 640, 363.5);
        ctx.strokeStyle = rgba(C.link, 0.6); ctx.lineWidth = 1.5; ctx.beginPath(); for (g = 0; g < NG; g++) { var cx = G.x(g) + SWd / 2, mx = lerp(cx, 640, 0.45); ctx.moveTo(cx, 340); ctx.lineTo(mx, 353); ctx.moveTo(mx, 373); ctx.lineTo(cx, 386); } ctx.stroke(); ctx.restore(); }
      // the slices of the board, and the GPU around each
      for (g = 0; g < NG; g++) { var x = G.x(g);
        ctx.globalAlpha = ina; ctx.drawImage(tex, g * SWd * DPR, 0, SWd * DPR, HH * DPR, x, G.yT, SWd, HH); ctx.drawImage(tex, g * SWd * DPR, HH * DPR, SWd * DPR, HH * DPR, x, G.yB, SWd, HH); ctx.globalAlpha = 1;
        if (G.bc < 0.02) frameBox(ctx, x - 9, G.yT - 30, SWd + 18, 2 * HH + 42, C.teal, fa, 'GPU ' + (g + 1), '44 GB');
        else { frameBox(ctx, x - 9, G.yT - 26, SWd + 18, HH + 36, C.teal, fa, 'GPU ' + (g + 1), G.bc > 0.6 ? '22 GB' : ''); frameBox(ctx, x - 9, G.yB - 26, SWd + 18, HH + 36, C.teal, fa * G.bc, 'GPU ' + (g + 9), G.bc > 0.6 ? '22 GB' : ''); } }
      // one GPU alone: its memory covers only part of the board
      var a1 = c01((t - 0.9) / 0.5) * (1 - c01((t - AB0 + 0.4) / 0.4));
      if (a1 > 0) { ctx.save(); ctx.globalAlpha = a1; ctx.textBaseline = 'middle'; ctx.textAlign = 'left'; ctx.fillStyle = C.text; ctx.font = font(600, 15); ctx.fillText('175 billion settings × 16 bits each = 350 GB', 200, 138);
        var cw = TW * 80 / 350 * eio((t - 1.8) / 1.6), fit = c01((t - 3.5) / 0.6);
        if (cw > 2) { rr(ctx, 196, 162, cw + 8, 2 * HH + 16, 8); ctx.fillStyle = rgba(C.teal, 0.1); ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.teal; ctx.stroke(); ctx.fillStyle = C.teal; ctx.font = font(700, 13); ctx.fillText('ONE GPU: 80 GB', 204, 2 * HH + 196); }
        if (fit > 0) { var hx0 = 200 + TW * 80 / 350 + 8, pu = 0.5 + 0.5 * Math.sin(t * 4.5); ctx.globalAlpha = a1 * fit; ctx.save(); ctx.beginPath(); ctx.rect(hx0, 170, 200 + TW - hx0, 2 * HH); ctx.clip(); ctx.fillStyle = rgba(C.coral, 0.1 + 0.08 * pu); ctx.fillRect(hx0, 170, TW, 2 * HH); ctx.strokeStyle = rgba(C.coral, 0.5); ctx.lineWidth = 2; ctx.beginPath(); for (k = hx0 - 400; k < 1100; k += 22) { ctx.moveTo(k, 170 + 2 * HH); ctx.lineTo(k + 2 * HH, 170); } ctx.stroke(); ctx.restore();
          ctx.fillStyle = C.coral; ctx.font = font(700, 22); ctx.textAlign = 'center'; ctx.fillText('270 GB do not fit', (hx0 + 200 + TW) / 2, 170 + HH); }
        ctx.restore(); }
      // passes: a wave down the layers. Inside a server the slices trade numbers at every layer; between servers the numbers cross once
      if (t > AB0 + 2.9 && t < BC0 - 0.2) { var per = 2.3, u = ((t - AB0 - 2.9) % per) / 1.9; if (u <= 1) { var yc = 170 + 2 * HH * u, aa = c01(u / 0.05) * (1 - c01((u - 0.95) / 0.05)); for (g = 0; g < NG; g++) { litSlice(ctx, tex, g, 0, G.x(g), G.yT, yc, aa); litSlice(ctx, tex, g, 1, G.x(g), G.yB, yc, aa); }
          for (g = 0; g < NG - 1; g++) for (k = -1; k <= 1; k++) { var gx0 = G.x(g) + SWd + 9, gw = G.x(g + 1) - 9 - gx0, ph = 0.5 + 0.5 * Math.sin(t * 15 + g * 1.7 + k * 2.1); ctx.beginPath(); ctx.arc(gx0 + gw * ph, yc + k * 7, 2.7, 0, TAU); ctx.fillStyle = rgba(C.amberF, aa); ctx.fill(); } } }
      if (t > BC0 + 2.5) { var per2 = 3.25, v = (t - BC0 - 2.5) % per2, seg = v < 1.25 ? 0 : v < 1.8 ? 1 : v < 3.05 ? 2 : 3;
        if (seg === 0 || seg === 2) { var uu = (seg === 0 ? v : v - 1.8) / 1.25, y0 = seg === 0 ? G.yT : G.yB, yc2 = y0 + HH * uu, a2 = c01(uu / 0.06) * (1 - c01((uu - 0.94) / 0.06)); for (g = 0; g < NG; g++) litSlice(ctx, tex, g, seg === 0 ? 0 : 1, G.x(g), y0, yc2, a2);
          for (g = 0; g < NG - 1; g++) for (k = -1; k <= 1; k++) { var hx = G.x(g) + SWd + 9, hw = G.x(g + 1) - 9 - hx, p2 = 0.5 + 0.5 * Math.sin(t * 15 + g * 1.7 + k * 2.1); ctx.beginPath(); ctx.arc(hx + hw * p2, yc2 + k * 7, 2.7, 0, TAU); ctx.fillStyle = rgba(C.amberF, a2); ctx.fill(); } }
        else if (seg === 1) { var hu = (v - 1.25) / 0.55; for (g = 0; g < NG; g++) { var c1 = G.x(g) + SWd / 2, m1 = lerp(c1, 640, 0.45), px = hu < 0.4 ? lerp(c1, m1, hu / 0.4) : hu < 0.6 ? m1 : lerp(m1, c1, (hu - 0.6) / 0.4), py = hu < 0.4 ? lerp(336, 353, hu / 0.4) : hu < 0.6 ? lerp(353, 373, (hu - 0.4) / 0.2) : lerp(373, 392, (hu - 0.6) / 0.4); ctx.beginPath(); ctx.arc(px, py, 4, 0, TAU); ctx.fillStyle = C.link; ctx.fill(); } } }
      // which link is which
      var la = c01((t - AB0 - 3.4) / 0.6);
      if (la > 0) { ctx.save(); ctx.globalAlpha = la; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.font = font(600, 13); ctx.beginPath(); ctx.arc(108, 668, 5, 0, TAU); ctx.fillStyle = C.amberF; ctx.fill(); ctx.fillStyle = C.text; ctx.fillText('inside a server: direct GPU-to-GPU links (NVLink), used at every layer', 121, 669);
        var lb = c01((t - BC0 - 1.8) / 0.6); ctx.globalAlpha = la * lb; ctx.beginPath(); ctx.arc(700, 668, 5, 0, TAU); ctx.fillStyle = C.link; ctx.fill(); ctx.fillStyle = C.text; ctx.fillText('between servers: the cluster network, crossed once per pass', 713, 669); ctx.restore(); }
    };
    s.caps = [[0.2, 7.4, 'The settings of a real model must sit in GPU memory. One GPU cannot hold them.'],
      [7.6, 13.2, 'So the board is cut up. Every layer is sliced across the GPUs of one server.'],
      [13.4, 19.6, 'The slices must trade numbers at every layer, over direct links between the GPUs.'],
      [19.8, 25.2, 'When one server is not enough, the stack is cut too: the first layers here, the rest there.'],
      [25.4, 30.6, 'Then the numbers cross between the servers once per pass, over the cluster network.'],
      [30.8, 37, 'Slices inside a server, blocks of layers across servers. Every hop costs time.']];
  })();
  // ---------- stage 10: the AI factory. Many servers, many users, two kinds of traffic, and a DPU at every server's door ----------
  (function () {
    var s = new Stage('The AI factory'); STAGES.push(s);
    var SW = 236, SH = 104, T0 = 8.7, EW0 = 17.7, NS0 = 22.1, ZI = 26.7, PER = 3.6;
    function sx(c) { return 96 + c * 272; } function sy(r) { return 176 + r * 134; }
    function snap9() { if (!SNAP9) { SNAP9 = document.createElement('canvas'); SNAP9.width = Math.round(W * DPR); SNAP9.height = Math.round(H * DPR); var c = SNAP9.getContext('2d'); c.scale(DPR, DPR); STAGES[8].draw(c, 36.2); } return SNAP9; }
    function bump(t, a, b) { return c01((t - a) / 0.5) * (1 - c01((t - b + 0.5) / 0.5)); }
    function tdOf(r) { return 0.3 + 0.2 * r; }
    function delivered(t) { var n = 0, i, j, k, m; for (i = 0; i < 12; i++) for (j = 0; j < 2; j++) { var o = hash2(i, j + 0.5) * PER, td = tdOf(Math.floor(i / 4)); for (k = 0; k < 9; k++) for (m = 0; m < 5; m++) if (t >= T0 + o + k * PER + td + 0.8 + 0.18 * m + 0.15 + td) n++; } return n; }
    function tile(ctx, x, y, w, h, col, a) { if (a <= 0) return; ctx.globalAlpha = a; rr(ctx, x - w / 2, y - h / 2, w, h, 2); ctx.fillStyle = col; ctx.fill(); ctx.globalAlpha = 1; }
    function shield(ctx, x, y, sc, col) { ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.beginPath(); ctx.moveTo(0, -11); ctx.lineTo(9, -7); ctx.lineTo(9, 1); ctx.quadraticCurveTo(8, 8, 0, 12); ctx.quadraticCurveTo(-8, 8, -9, 1); ctx.lineTo(-9, -7); ctx.closePath(); ctx.fillStyle = rgba(col, 0.18); ctx.fill(); ctx.lineWidth = 1.8; ctx.strokeStyle = col; ctx.stroke(); ctx.beginPath(); ctx.moveTo(-4, 0); ctx.lineTo(-1, 3.5); ctx.lineTo(4.5, -3.5); ctx.lineWidth = 2; ctx.lineCap = 'round'; ctx.lineJoin = 'round'; ctx.stroke(); ctx.restore(); }
    s.hud = function (t) { return t < T0 ? ['GPU SERVERS IN THIS PICTURE', '12'] : t < ZI + 0.8 ? ['TOKENS DELIVERED', commas(delivered(t)), C.gold] : ['IN EVERY SERVER', '8 GPUs, 8 SuperNICs, 1 DPU']; };
    s.draw = function (ctx, t) {
      var c, r, g, i, j, k, zo = eio((t - 0.3) / 4.2), ga = c01((t - 2.0) / 2.5), tr = c01((t - T0 + 1.1) / 0.9), ew = bump(t, EW0, NS0), ns = bump(t, NS0, ZI), zi = eio((t - ZI) / 1.5), dim = 1 - 0.82 * zi;
      // ---- the hall: twelve servers ----
      if (ga > 0) { ctx.save(); ctx.globalAlpha = ga * dim;
        // north: where prompts come from and answers go
        if (tr > 0) { ctx.globalAlpha = ga * dim * tr * (1 - 0.6 * ew); rr(ctx, 96, 92, 1068, 26, 8); ctx.fillStyle = C.panel; ctx.fill(); ctx.lineWidth = 1.5 + ns; ctx.strokeStyle = mix(C.tealLow, C.teal, 0.4 + 0.6 * ns); ctx.stroke(); ctx.fillStyle = C.teal; ctx.font = font(700, 12); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText('USERS  ·  APPS  ·  STORAGE', 630, 105.5);
          ctx.strokeStyle = rgba(C.teal, 0.45 + 0.55 * ns); ctx.lineWidth = 2 + 2 * ns; ctx.beginPath(); for (c = 0; c < 4; c++) { var lx = sx(c) + SW + 16; ctx.moveTo(lx, 118); ctx.lineTo(lx, sy(2) + 26); for (r = 0; r < 3; r++) { ctx.moveTo(lx, sy(r) + 26); ctx.lineTo(sx(c) + SW, sy(r) + 26); } } ctx.stroke(); }
        // east-west: the fabric that ties the GPUs of all servers together
        ctx.globalAlpha = ga * dim * (1 - 0.6 * ns); ctx.strokeStyle = rgba(C.amber, 0.4 + 0.6 * ew); ctx.lineWidth = 2 + 2 * ew; ctx.beginPath(); for (r = 0; r < 3; r++) { var ly = sy(r) + SH + 12; ctx.moveTo(64, ly); ctx.lineTo(sx(3) + SW - 16, ly); for (c = 0; c < 4; c++) for (g = 0; g < 8; g += 1) { ctx.moveTo(sx(c) + 22 + g * 24, sy(r) + SH); ctx.lineTo(sx(c) + 22 + g * 24, ly); } } ctx.moveTo(64, sy(0) + SH + 12); ctx.lineTo(64, sy(2) + SH + 12); ctx.stroke();
        if (t > 5) for (r = 0; r < 3; r++) for (k = 0; k < 7; k++) { var len = sx(3) + SW - 16 - 64, px = 64 + ((t * (90 + 20 * r) * (k % 2 ? 1 : -1) + k * 163 + 9000 * len) % len); ctx.beginPath(); ctx.arc(px, sy(r) + SH + 12, 2.6 + 1.2 * ew, 0, TAU); ctx.fillStyle = C.amberF; ctx.fill(); }
        // the servers
        ctx.globalAlpha = ga * dim;
        for (r = 0; r < 3; r++) for (c = 0; c < 4; c++) { var x = sx(c), y = sy(r), idx = r * 4 + c, app = c01((t - 2.0 - 0.12 * idx) / 0.6); if (app <= 0) continue; ctx.globalAlpha = ga * dim * app;
          rr(ctx, x, y, SW, SH, 9); ctx.fillStyle = C.inner; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.line3; ctx.stroke();
          for (g = 0; g < 8; g++) { var gx = x + 12 + g * 24, gy = y + 40, ph = (t * 1.3 + idx * 0.37) % 1; rr(ctx, gx, gy, 20, 40, 3); ctx.fillStyle = C.cell; ctx.fill(); ctx.lineWidth = 1; ctx.strokeStyle = C.tealLow; ctx.stroke(); ctx.fillStyle = rgba(C.wash, 0.25 + 0.5 * Math.sin(PI * ph)); ctx.fillRect(gx + 2, gy + 3 + 32 * ph, 16, 3); ctx.fillStyle = rgba(C.amberF, 0.85); ctx.fillRect(gx + 6, y + SH - 8, 8, 5); }
          rr(ctx, x + SW - 13, y + 14, 11, 24, 3); ctx.fillStyle = rgba(C.teal, 0.25 + 0.3 * ns); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.teal; ctx.stroke();
          ctx.fillStyle = C.dim; ctx.font = font(600, 11); ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText('server ' + (idx + 1), x + 12, y + 20); }
        // prompts go in through a server's door, tokens come back out
        if (t > T0) for (i = 0; i < 12; i++) for (j = 0; j < 2; j++) { var o = hash2(i, j + 0.5) * PER, tt = t - T0 - o; if (tt < 0) continue; var tau = tt % PER, rr2 = Math.floor(i / 4), cc = i % 4, td = tdOf(rr2), lx2 = sx(cc) + SW + 16, dy = sy(rr2) + 26, col = TCOL[Math.floor(hash2(i, Math.floor(tt / PER) + j * 3.3) * 6)];
          ctx.globalAlpha = ga * dim * (1 - 0.6 * ew);
          if (tau < td) tile(ctx, lx2, lerp(118, dy, tau / td), 11, 7, col, ga * dim * (1 - 0.6 * ew)); else if (tau < td + 0.15) tile(ctx, lerp(lx2, sx(cc) + SW - 8, (tau - td) / 0.15), dy, 11, 7, col, ga * dim * (1 - 0.6 * ew));
          for (k = 0; k < 5; k++) { var e = tau - td - 0.8 - 0.18 * k; if (e < 0 || e > 0.15 + td) continue; if (e < 0.15) tile(ctx, lerp(sx(cc) + SW - 8, lx2, e / 0.15), dy, 9, 6, C.goldF, ga * dim * (1 - 0.6 * ew)); else tile(ctx, lx2, lerp(dy, 118, (e - 0.15) / td), 9, 6, C.goldF, ga * dim * (1 - 0.6 * ew)); } }
        ctx.restore(); }
      // the two-server model of the last stage shrinks into the hall
      var za = 1 - c01((t - 4.3) / 0.7);
      if (za > 0) { var sn = snap9(), s0 = [66, 70, 1148, 582], tw = Math.exp(lerp(Math.log(s0[2]), Math.log(SW), zo)), th = tw * s0[3] / s0[2]; ctx.globalAlpha = za; ctx.drawImage(sn, s0[0] * DPR, s0[1] * DPR, s0[2] * DPR, s0[3] * DPR, lerp(s0[0], sx(0), zo), lerp(s0[1], sy(0), zo), tw, th); ctx.globalAlpha = 1; }
      var ba = bump(t, 4.6, 8.4) * dim; if (ba > 0) { ctx.save(); ctx.globalAlpha = ba; rr(ctx, sx(0) - 7, sy(0) - 7, SW + 14, 134 + SH + 14, 13); ctx.lineWidth = 2; ctx.strokeStyle = C.gold; ctx.stroke(); tag(ctx, sx(0) + SW / 2, sy(0) - 20, 'the model of the last scene: 2 servers', C.gold, 1, 12); ctx.restore(); }
      // naming the two kinds of traffic
      if (ew > 0) { ctx.save(); ctx.globalAlpha = ew; rr(ctx, 356, 606, 568, 44, 10); ctx.fillStyle = rgba(C.bg, 0.92); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.amber; ctx.stroke(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.amber; ctx.font = font(700, 13); ctx.fillText('EAST-WEST', 640, 620); ctx.fillStyle = C.text; ctx.font = font(500, 13); ctx.fillText('GPU to GPU, between all the servers: the model’s own numbers', 640, 638); ctx.restore(); }
      if (ns > 0) { ctx.save(); ctx.globalAlpha = ns; rr(ctx, 356, 606, 568, 44, 10); ctx.fillStyle = rgba(C.bg, 0.92); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.teal; ctx.stroke(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = C.teal; ctx.font = font(700, 13); ctx.fillText('NORTH-SOUTH', 640, 620); ctx.fillStyle = C.text; ctx.font = font(500, 13); ctx.fillText('user to model and back, and data from storage: everything to and from outside', 640, 638); ctx.restore(); }
      // ---- one server, close up ----
      if (zi > 0) { var X0 = lerp(sx(1), 150, zi), Y0 = lerp(sy(1), 122, zi), WW = lerp(SW, 980, zi), HHh = lerp(SH, 452, zi), ca = c01((zi - 0.55) / 0.45), tex = dotTex(880, 380, 96);
        rr(ctx, X0, Y0, WW, HHh, 14); ctx.fillStyle = C.inner; ctx.fill(); ctx.lineWidth = 2; ctx.strokeStyle = C.dim; ctx.stroke();
        if (ca > 0) { ctx.save(); ctx.globalAlpha = ca; ctx.textBaseline = 'middle';
          ctx.fillStyle = C.dim; ctx.font = font(700, 12); ctx.textAlign = 'left'; ctx.fillText('ONE SERVER, CLOSE UP', 172, 144);
          var GX = 186, GY = 262, GW = 76, GH = 170, tz = t - ZI - 1.5, yc = GY + GH * ((tz * 0.55) % 1);
          ctx.strokeStyle = rgba(C.teal, 0.8); ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(1034, 104); ctx.lineTo(1034, 176); ctx.moveTo(978, 206); ctx.lineTo(GX + 38, 206); for (g = 0; g < 8; g++) { ctx.moveTo(GX + 38 + g * 94, 206); ctx.lineTo(GX + 38 + g * 94, GY - 6); } ctx.stroke();
          for (g = 0; g < 8; g++) { var x8 = GX + g * 94; ctx.drawImage(tex, g * 110 * DPR, 0, GW * DPR, GH * DPR, x8, GY, GW, GH);
            ctx.save(); ctx.globalCompositeOperation = LIT; for (k = 0; k < 43; k++) { var ry = GY + k * 3.96, d = (ry - yc) / 12, v = Math.exp(-d * d); if (v < 0.04) continue; ctx.globalAlpha = ca * v; ctx.drawImage(tex, g * 110 * DPR, k * 3.96 * DPR, GW * DPR, 3.96 * DPR, x8, ry, GW, 3.96); } ctx.restore();
            rr(ctx, x8 - 6, GY - 6, GW + 12, GH + 12, 7); ctx.lineWidth = 1.5; ctx.strokeStyle = C.tealLow; ctx.stroke();
            rr(ctx, x8 + 14, GY + GH + 22, GW - 28, 16, 4); ctx.fillStyle = rgba(C.amber, 0.22); ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = C.amber; ctx.stroke(); ctx.strokeStyle = rgba(C.amber, 0.8); ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(x8 + GW / 2, GY + GH + 6); ctx.lineTo(x8 + GW / 2, GY + GH + 22); ctx.moveTo(x8 + GW / 2, GY + GH + 38); ctx.lineTo(x8 + GW / 2, GY + GH + 62); ctx.stroke();
            var pp = (tz * 1.6 + g * 0.31) % 1; ctx.beginPath(); ctx.arc(x8 + GW / 2, GY + GH + 40 + 20 * (g % 2 ? pp : 1 - pp), 3, 0, TAU); ctx.fillStyle = C.amberF; ctx.fill(); }
          ctx.strokeStyle = rgba(C.amber, 0.8); ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(GX + 10, GY + GH + 62); ctx.lineTo(GX + 7 * 94 + GW - 10, GY + GH + 62); ctx.stroke();
          ctx.font = font(600, 13); ctx.textAlign = 'left'; var lw = ctx.measureText('8 GPUs, each holding a slice of the model').width; ctx.fillStyle = C.inner; ctx.fillRect(GX - 10, GY - 37, lw + 12, 22); ctx.fillStyle = C.text; ctx.fillText('8 GPUs, each holding a slice of the model', GX - 6, GY - 26);
          ctx.fillStyle = C.amber; ctx.fillText('8 SuperNICs: the east-west door, GPU to GPU', GX - 6, GY + GH + 84);
          // the DPU: the north-south door, with the firewall on it
          var DXc = 1034, DY = 176; rr(ctx, DXc - 56, DY, 112, 150, 10); ctx.fillStyle = rgba(C.teal, 0.1); ctx.fill(); ctx.lineWidth = 2.5; ctx.strokeStyle = C.teal; ctx.stroke();
          ctx.fillStyle = C.teal; ctx.font = font(700, 20); ctx.textAlign = 'center'; ctx.fillText('DPU', DXc, DY + 24); ctx.fillStyle = C.text; ctx.font = font(500, 11); ctx.fillText('(BlueField)', DXc, DY + 43); shield(ctx, DXc, DY + 86, 2.3, C.teal); ctx.fillStyle = C.text; ctx.font = font(600, 12); ctx.fillText('the firewall', DXc, DY + 126); ctx.fillText('runs here', DXc, DY + 140); ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.fillText('with its own', DXc, DY + 172); ctx.fillText('processor and', DXc, DY + 188); ctx.fillText('memory: no CPU', DXc, DY + 204); ctx.fillText('or GPU time used', DXc, DY + 220);
          ctx.fillStyle = C.teal; ctx.font = font(600, 13); ctx.textAlign = 'right'; ctx.fillText('the north-south door', DXc - 68, 150); ctx.fillStyle = C.dim; ctx.font = font(500, 12); ctx.fillText('users, apps, storage', DXc - 14, 112);
          // traffic through the door: prompts are checked on the DPU, one bad one is stopped, tokens flow back out
          for (k = 0; k < 12; k++) { var st = k * 0.85, e = tz - st; if (e < 0 || e > 3.2) continue; var bad = k % 4 === 2, colk = bad ? C.coral : TCOL[k % 6], tgt = GX + 38 + ((k * 3) % 8) * 94;
            if (e < 0.5) tile(ctx, DXc, lerp(104, DY + 60, e / 0.5), 18, 11, colk, ca);
            else if (e < 0.95) { var chk = (e - 0.5) / 0.45; tile(ctx, DXc, DY + 60, 18, 11, colk, ca * (bad ? 1 - chk : 1)); ctx.beginPath(); ctx.arc(DXc, DY + 60, 12 + 14 * chk, 0, TAU); ctx.lineWidth = 2; ctx.strokeStyle = rgba(bad ? C.coral : C.teal, ca * (1 - chk)); ctx.stroke();
              if (bad) { ctx.strokeStyle = rgba(C.coral, ca * Math.sin(PI * chk)); ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(DXc - 9, DY + 51); ctx.lineTo(DXc + 9, DY + 69); ctx.moveTo(DXc + 9, DY + 51); ctx.lineTo(DXc - 9, DY + 69); ctx.stroke(); } }
            else if (!bad && e < 1.6) { var f = (e - 0.95) / 0.65, bx2 = lerp(978, tgt, sm(f)); tile(ctx, f < 0.12 ? lerp(DXc, 978, f / 0.12) : bx2, f < 0.12 ? lerp(DY + 60, 206, f / 0.12) : 206, 18, 11, colk, ca); }
            else if (!bad && e < 1.85) tile(ctx, tgt, lerp(206, GY + 10, (e - 1.6) / 0.25), 18, 11, colk, ca * (1 - (e - 1.6) / 0.25));
            if (!bad) for (j = 0; j < 4; j++) { var eo = e - 2.0 - 0.16 * j; if (eo < 0 || eo > 0.9) continue; var fo = eo / 0.9; tile(ctx, fo < 0.6 ? lerp(tgt, 990, fo / 0.6) : lerp(990, DXc + 22, (fo - 0.6) / 0.15 > 1 ? 1 : (fo - 0.6) / 0.15), fo < 0.6 ? 206 : fo < 0.75 ? lerp(206, 170, (fo - 0.6) / 0.15) : lerp(170, 104, (fo - 0.75) / 0.25), 14, 9, C.goldF, ca); } }
          ctx.restore(); } }
    };
    s.caps = [[0.2, 8.5, 'An AI factory is this, many times over: racks of GPU servers running copies and slices of the model.'],
      [8.7, 17.5, 'Prompts from many users go through together, in the same passes. What comes out is tokens: the product.'],
      [17.7, 26.5, 'Two kinds of traffic. East-west: the model’s own numbers, GPU to GPU. North-south: everything else.'],
      [26.7, 31.8, 'Every server has one door for north-south traffic: a DPU, a small computer of its own.'],
      [32.0, 37, 'The firewall runs on that DPU. It checks what goes in and out without taking any GPU time.']];
  })();
  return { W: W, H: H, STAGES: STAGES, prepare: prepare, frame: frame, setBig: setBig };
})();

// ── Player for the lesson pages ────────────────────────────────────────────────────────────────
// TMPlayer.mount(rootElement, { stages: [0] })   stages: indexes into TMA.STAGES, the scenes shown on this page.
// The root holds a <canvas> and elements marked data-tm="play|restart|seek|time|tabs|cues|cap".
// The cue texts are the narration of the self-paced video, one line per moment of each scene.
var TMPlayer = (function () {
  'use strict';
  var CUES = [
    [[0.15, 'Your prompt is the five words "the cat sat on the". Each one runs down the board as a token.'],
     [7.1, 'Each node adds up what reaches it, and the bottom row scores every word. Up close, six knobs are weights: each sets how much its tube lets through.'],
     [16.2, 'Turn the knob that feeds "mat" up to 69% and "mat" climbs from 10% to 21%, while "on" loses ground.'],
     [23.0, 'Now every knob is set right. Most tubes go faint, a few carry the signal, and "mat" wins with 53%. Nothing else changed, only the settings.'],
     [31.4, 'With the knobs back at random, "sat" leads again. Training is how the right settings are found.']],
    [[0.15, 'The text is the sentence "the cat sat on the mat". Each position is a quiz. The machine sees only the first word.'],
     [8.0, 'The answer is "cat", which got only 17%. So the error is big: 1.76.'],
     [12.2, 'Each new quiz uncovers one more word, six in all. On the second quiz the answer really is "sat", so the counter shows one right, by luck.'],
     [20.9, 'With random knobs, the machine picks "sat" on every quiz. The bars on the left keep a record of each error. The last quiz wanted "stop", which got only 10%.'],
     [33.9, 'Averaged over the six quizzes, the error is 1.91. That is what training works from.']],
    [[0.2, 'The machine favours "sat", while the right answer, "mat", has 10%. So the error says: "mat" up, the rest down.'],
     [6.8, 'The message climbs back up the tubes and marks each knob: green to open, coral to close.'],
     [11.0, 'After one small step for each knob, "mat" rises to 18% and the error drops.'],
     [16.3, 'From here every round is feedback, a nudge and a fresh calculation. After two nudges "mat" is on top with 28%, and after three it reaches 37%.'],
     [29.1, 'One more nudge takes "mat" to 43%. That was one quiz. Training repeats it for every quiz in the text, thousands of times.']],
    [[0.2, 'Round 1 runs all six quizzes in turn, and the bars on the left record each error.'],
     [6.3, 'All six errors go back as one, so each knob gets one nudge. Round 2 brings the average error to 1.89.'],
     [12.5, 'Hundreds of rounds now go by fast: the round counter races, the knobs drift, and the red line on the left heads down.'],
     [21.2, 'Look at the shape of that line: it falls steadily, levels off for many rounds, then drops again. On the board, a few tubes grow thick while most fade.'],
     [30.6, 'By round 1,500, every quiz comes out right. Real models do the same with billions of knobs and trillions of words.']],
    [[0.2, 'Here is the trained machine, with all 108 knobs in their final positions.'],
     [4.6, 'On the left, the text, the errors and the feedback are crossed out.'],
     [8.6, 'On the right, every setting flows into the model file, table by table.'],
     [13.2, 'With 108 of 108 written, the file is complete, and it is the model.'],
     [17.6, 'Rounded to 16 notches, the file shrinks, but the scores barely move.'],
     [22.3, 'Next, a blank machine of the same build loads the file.'],
     [26.0, 'Once all 108 are set, the knobs lock and never turn again.'],
     [30.6, 'One file can be copied into any number of machines. The counter at the top right keeps climbing.']],
    [[0.2, 'The prompt is the five words "the cat sat on the", and every knob stays locked.'],
     [4.8, 'The pass runs down through both layers to the word bins.'],
     [8.5, 'The ball falls onto the odds bar and lands in "mat", at 53%.'],
     [13.5, 'On another run, the ball could land on the word "the" instead.'],
     [17.6, '"mat" travels up the right edge into the empty slot at the top of the prompt.'],
     [23.5, 'Pass two now runs with "mat" as the newest token.'],
     [27.6, 'This time "stop" wins with 53%, so the answer is the single word "mat".'],
     [32.6, 'Every token you get back costs one pass and one pick.']],
    [[0.2, 'This time the prompt is shorter, the two words "the cat", and "sat" comes out on top with 63%.'],
     [6.0, '"sat" drops into the third slot, the counter moves to pass two, and the board runs again.'],
     [12.0, 'The ticked tokens are kept from earlier passes. The note on the left says only the newest token is worked out again.'],
     [19.4, 'The answer so far, at the top right, grows by one word with every pass until it reads "sat on the mat".'],
     [27.4, 'On pass five, "stop" wins: four words out, five passes in total.'],
     [32.2, 'Then the counter on the left climbs to 650 passes for a 500-word answer.']],
    [[0.2, 'The whole toy shrinks into one corner, smaller than a single dot of the new board.'],
     [5.6, 'Each new number sits beside the toy\'s own: the toy is 6 wide and 2 layers deep, with 6 word bins.'],
     [13.0, 'The knob counter stops at 175 billion, against 108 in the toy. Each dot now stands for about 65 nodes.'],
     [20.0, 'The band moving down from layer 1 to layer 96 is one token\'s pass: about 175 billion multiply-and-adds.'],
     [26.6, 'The board is now split into expert groups, and each token lights up only a few of them.'],
     [32.2, 'This is DeepSeek-V3. A 2021 Google research model already had 1.2 trillion knobs.']],
    [[0.2, 'At 16 bits a setting, GPT-3 needs 350 GB. One GPU holds 80 GB, so 270 GB are left over, in red.'],
     [7.6, 'Across the eight GPUs of one server, each one holds a slice of every layer: 44 GB apiece.'],
     [13.4, 'As the pass moves down, the small yellow marks between neighbours are the slices trading numbers at each layer.'],
     [19.8, 'With two servers, the first takes layers 1 to 48 and the second takes 49 to 96.'],
     [25.4, 'The blue dots on the link between them cross the cluster network once per pass.'],
     [30.8, 'So within one machine the model is cut into slices, and between machines into blocks. Every hop takes time.']],
    [[0.2, 'Here are 12 GPU servers. The two outlined in gold are the model from the last scene. The rest run further copies and slices.'],
     [8.7, 'Prompts from users and apps come in along the teal lines at the top. The counter at the top right tallies the tokens delivered.'],
     [17.7, 'The lines under each row of servers are east-west, GPU to GPU. The teal lines are north-south, user to model: prompts in, tokens out, and data from storage.'],
     [26.7, 'Up close, eight SuperNICs carry the east-west traffic, and one DPU forms the north-south door.'],
     [32.0, 'The firewall checks that north-south traffic with the DPU\'s own processor and memory. It costs no GPU time.']]
  ];
  // The still picture each scene shows before Play, in seconds: a moment with the idea of the scene on the board. The film itself starts at 0.
  var REST = [22.0, 10.5, 5.5, 28.0, 16.0, 12.6, 19.75, 15.8, 6.5, 13.0];
  var prepared = false;

  function mount(root, opts) {
    var A = TMA, stages = (opts && opts.stages) || [0];
    var cv = root.querySelector('canvas'), ctx = cv.getContext('2d');
    var dpr = Math.min(2, window.devicePixelRatio || 1);
    cv.width = Math.round(A.W * dpr); cv.height = Math.round(A.H * dpr);
    if (!prepared) { A.prepare(dpr); prepared = true; }
    function q(n) { return root.querySelector('[data-tm="' + n + '"]'); }
    var play = q('play'), restart = q('restart'), seek = q('seek'), time = q('time'), tabs = q('tabs'), cues = q('cues'), cap = q('cap');
    var k = stages[0], t = 0, resting = true, small = false, playing = false, last = null, raf = 0, cueBtns = [], tabBtns = [], cueAt = -1;

    function dur() { return A.STAGES[k].dur; }
    function end() { return dur() - 0.45; }
    function draw() { ctx.setTransform(dpr, 0, 0, dpr, 0, 0); A.frame(ctx, k, resting ? REST[k] : t); }
    function paint() {
      draw();
      if (seek && document.activeElement !== seek) { seek.value = t.toFixed(2); if (window.LK && LK.fill) LK.fill(seek); }
      if (time) time.textContent = t.toFixed(1) + ' s of ' + dur().toFixed(0) + ' s';
      var list = CUES[k], now = -1, i;
      if (cap && small) { // on a small picture the caption stands below it, in the page's own type
        var lines = A.STAGES[k].caps, at = resting ? REST[k] : t, text = lines[0][2];
        for (i = 0; i < lines.length; i++) if (at >= lines[i][0]) text = lines[i][2];
        if (cap.textContent !== text) cap.textContent = text;
      }
      for (i = 0; i < list.length; i++) if (!resting && t >= list[i][0] - 0.05) now = i;
      if (now !== cueAt) { cueAt = now; cueBtns.forEach(function (b, j) { b.classList.toggle('active', j === now); }); }
    }
    function sync() {
      if (play) { play.textContent = playing ? 'Pause' : (t >= end() - 0.05 ? 'Play again' : 'Play'); play.setAttribute('aria-pressed', playing ? 'true' : 'false'); }
      tabBtns.forEach(function (b, j) { b.setAttribute('aria-pressed', stages[j] === k ? 'true' : 'false'); });
    }
    function tick(ts) {
      raf = 0; if (!playing) return;
      if (last === null) last = ts;
      var dt = Math.min(0.05, (ts - last) / 1000); last = ts;
      t += dt;
      if (t >= end()) { t = end(); playing = false; sync(); }
      paint();
      if (playing) raf = requestAnimationFrame(tick);
    }
    function fit() { // a small picture gets larger words, and its caption below it
      var on = cv.clientWidth > 0 && cv.clientWidth < 440; if (on === small) return;
      small = on; A.setBig(on); if (cap) cap.hidden = !on; paint();
    }
    function reveal() { // scrolls as little as needed until the controls and the whole picture are in view
      var box = cv.closest('.content-main'), own = box && getComputedStyle(box).overflowY !== 'visible', bar = document.querySelector('.nav-buttons');
      var a = (play && play.closest('.lk-controls') || cv).getBoundingClientRect().top, b = (cap && small ? cap : cv).getBoundingClientRect().bottom;
      var top = own ? box.getBoundingClientRect().top : 72, low = own ? box.getBoundingClientRect().bottom : bar ? Math.min(window.innerHeight, bar.getBoundingClientRect().top) : window.innerHeight;
      if (a >= top && b <= low) return;
      var by = a < top ? a - top - 6 : Math.min(a - top - 6, b - low + 6), calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
      (own ? box : window).scrollBy({ top: by, behavior: calm ? 'auto' : 'smooth' });
    }
    function start() { reveal(); resting = false; if (t >= end() - 0.05) t = 0; playing = true; last = null; sync(); if (!raf) raf = requestAnimationFrame(tick); }
    function stop() { playing = false; sync(); }
    function goTo(sec, andPlay) { resting = false; t = Math.max(0, Math.min(end(), sec)); paint(); if (andPlay) start(); else sync(); }
    function buildCues() {
      if (!cues) return;
      cues.innerHTML = ''; cueBtns = []; cueAt = -1;
      CUES[k].forEach(function (c) {
        var b = document.createElement('button'), a = document.createElement('span'), s = document.createElement('span');
        b.type = 'button'; a.className = 's6k-t'; a.textContent = c[0].toFixed(0) + ' s'; s.textContent = c[1];
        b.appendChild(a); b.appendChild(s); b.onclick = function () { goTo(c[0], true); };
        cues.appendChild(b); cueBtns.push(b);
      });
    }
    function stage(n) { k = n; t = 0; resting = true; stop(); if (seek) { seek.max = end().toFixed(2); seek.value = 0; } buildCues(); paint(); sync(); }

    if (tabs) {
      if (stages.length < 2) tabs.hidden = true;
      else stages.forEach(function (n) {
        var b = document.createElement('button'); b.type = 'button';
        b.textContent = 'Scene ' + (n + 1) + ': ' + A.STAGES[n].name; b.onclick = function () { stage(n); };
        tabs.appendChild(b); tabBtns.push(b);
      });
    }
    if (play) play.onclick = function () { if (playing) stop(); else start(); };
    if (restart) restart.onclick = function () { goTo(0, true); };
    if (seek) { seek.min = '0'; seek.step = '0.01'; seek.oninput = function () { resting = false; stop(); t = Math.min(end(), parseFloat(seek.value) || 0); paint(); }; }
    cv.onclick = function () { if (playing) stop(); else start(); };
    root.addEventListener('keydown', function (e) {
      if (e.code !== 'Space' || (e.target && /^(BUTTON|INPUT|TEXTAREA|SELECT|A)$/.test(e.target.tagName))) return;
      e.preventDefault(); if (playing) stop(); else start();
    });
    document.addEventListener('visibilitychange', function () { if (document.hidden && playing) stop(); });

    stage(k); fit();
    if (window.ResizeObserver) new ResizeObserver(fit).observe(cv);
    if (window.LK && LK.onTheme) LK.onTheme(function () { A.prepare(dpr); draw(); });   // the look of the site was switched
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(paint, paint);
    return { stage: stage, goTo: goTo, play: start, pause: stop };
  }
  return { mount: mount, CUES: CUES };
})();

// ── The toy model for the hands-on parts of the lesson pages ────────────────────────────────────
// The same start (seed 29), step size (3) and number of rounds (1,500) as the animation uses.
var TMLab = (function () {
  'use strict';
  var SEED = 29, LR = 3, ROUNDS = 1500, th0 = TM.init(SEED), traj = null;
  function run() { if (!traj) { var a = [th0], th = th0, i; for (i = 0; i < ROUNDS; i++) { th = TM.step(th, TM.ALL, LR).th; a.push(th); } traj = a; } return traj; }
  function top(q) { var m = 0, i; for (i = 1; i < q.length; i++) if (q[i] > q[m]) m = i; return m; }
  function pct(v) { var p = v * 100; return (p < 9.95 ? p.toFixed(1) : p.toFixed(0)) + '%'; }
  // Draws one bar per word into el. opts.right: index of the right word, opts.pick: index of the machine's pick.
  function bars(el, q, opts) {
    opts = opts || {}; el.innerHTML = ''; el.classList.add('s6k-bars');
    TM.BIN.forEach(function (w, i) {
      var row = document.createElement('div'), name = document.createElement('span'), track = document.createElement('span'), fill = document.createElement('i'), val = document.createElement('span');
      row.className = 's6k-bar' + (i === opts.right ? ' active' : '');
      name.textContent = w + (i === opts.right ? (opts.rightLabel || ' (right answer)') : '') + (i === opts.pick && i !== opts.right ? ' (machine\u2019s pick)' : '');
      track.className = 's6k-track'; fill.className = 's6k-fill'; fill.style.setProperty('--w', (q[i] * 100).toFixed(1) + '%');
      if (i === opts.right) fill.style.setProperty('--tone', 'var(--green)'); else if (i === opts.pick) fill.style.setProperty('--tone', 'var(--red)'); else fill.style.setProperty('--tone', 'var(--text-faint)');
      val.className = 's6k-val'; val.textContent = pct(q[i]);
      track.appendChild(fill); row.appendChild(name); row.appendChild(track); row.appendChild(val); el.appendChild(row);
    });
  }
  return {
    SEED: SEED, LR: LR, ROUNDS: ROUNDS, WORDS: TM.BIN, TEXT: TM.TOK, NEXT: TM.SUCC,
    random: function () { return th0; }, trained: function () { return run()[ROUNDS]; }, at: function (r) { return run()[r]; },
    scores: function (th, n) { return TM.predict(th, n); }, error: function (th, n) { return TM.grad(th, n).loss; },
    meanError: function (th) { return TM.meanLoss(th); }, target: function (n) { return TM.target(n); }, top: top, pct: pct, bars: bars
  };
})();
