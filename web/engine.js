// ============================================================================
// Engine: everything that moves outside the machines. The header grid and the logo bend with the current volatility,
// a wave of squares covers a page change, headings and rules draw in on scroll, the story is pinned and stepped.
// Python only marks elements: data-rv (reveal), data-machine, data-pin, data-pix (pixel icon), data-field, data-word.
// ============================================================================
function setup() {
  const doc = document, html = doc.documentElement, $ = (q, r = doc) => r.querySelector(q), $$ = (q, r = doc) => [...r.querySelectorAll(q)];
  const reduce = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const S = { page: undefined, slug: '', calm: reduce, state: {}, vol: 0, curve: [], ready: false }, main = () => $('[data-testid="stMain"]');
  const mk = (cls, inner = '', tag = 'div') => { const e = doc.createElement(tag); e.className = cls; e.innerHTML = inner; doc.body.appendChild(e); return e; };
  const live = mk('wv-sr'); live.setAttribute('role', 'status');
  html.dataset.wvOn = '1';

  // ==================================================================== pixel icons: tiny isometric bars, drawn pixel by pixel
  const K = '#1A1A1A', BL = '#0055FF', OR = '#FF4D00';
  function pixBar(g, cx, by, hw, H, hi, ink) {
    const hh = hw / 2, d = (x, y, c) => { g.fillStyle = c; g.fillRect(x, y, 1, 1); };
    for (let dx = -hw; dx < hw; dx++) {
      const e = Math.floor((dx < 0 ? -dx - 1 : dx) / 2), t0 = by - H - hh + e, t1 = by - H + hh - e, b1 = by + hh - e, x = cx + dx;
      for (let y = t0; y <= t1; y++) d(x, y, hi ? ((x + y) & 1 ? hi : '#FFFFFF') : ink ? '#1A1A1A' : '#FFFFFF');
      for (let y = t1 + 1; y <= b1; y++) d(x, y, hi ? (dx < 0 && (x % 2 || y % 3) ? hi : dx >= 0 && x % 3 === 0 && y % 3 === 0 ? '#FFFFFF' : hi) : ink ? ((x + y) % 4 ? '#1A1A1A' : '#555555') : '#FFFFFF');
      const c = hi || (ink ? '#FFFFFF' : K); d(x, t0, c); d(x, t1, c); d(x, b1, c); if (dx === -hw || dx === -1 || dx === 0 || dx === hw - 1) for (let y = dx === -hw || dx === hw - 1 ? t0 : t1; y <= b1; y++) if (dx !== 0) d(x, y, c);
    }
  }
  const shapes = {
    'Sine wave': (i, t) => 9 + 8 * Math.sin(i * 0.9 - t), 'Cosine wave': (i, t) => 9 + 8 * Math.cos(i * 0.9 - t), 'Random noise': (i, t) => 2 + 15 * Math.abs(Math.sin((i + Math.floor(t * 1.6)) * 91.7)),
    'Combined (realistic)': (i, t) => 5 + 1.2 * i + 5 * Math.sin(i * 0.9 - t) + 4 * Math.abs(Math.sin((i + Math.floor(t * 1.6)) * 37.1)), drop: (i) => (i === 2 || i === 3 ? 0 : 9 + 5 * Math.sin(i * 1.4)), fill: (i) => (i === 2 || i === 3 ? 13 : 9 + 5 * Math.sin(i * 1.4)), line: (i) => (i === 2 ? 11 : i === 3 ? 7 : 9 + 5 * Math.sin(i * 1.4)),
    cycle: (i, t) => 9 + 8 * Math.sin(i * 1.05 - t), trend: (i, t) => 2 + i * 3.1, shocks: (i, t) => 2 + 15 * Math.abs(Math.sin((i + Math.floor(t * 1.6)) * 53.3)), spread: (i) => 2 + 16 * Math.exp(-((i - 2.5) ** 2) / 2), up: (i) => 2 + i * i * 0.62, down: (i) => 18 - i * 3, peak: (i) => 3 + 15 * Math.exp(-((i - 3) ** 2) / 1.6), start: (i) => (i === 0 ? 9 : 2),
  };
  function pix(cv, t) {
    const n = 6, hw = 6, W = (cv.width = 48), H = (cv.height = 44), g = cv.getContext('2d'), k = cv.dataset.pix, f = shapes[k] || shapes['Sine wave'], hot = { 'Random noise': OR, shocks: OR, down: OR }[k] || BL; g.clearRect(0, 0, W, H);
    for (let i = 0; i < n; i++) { const h = Math.max(1, Math.round(f(i, t))), miss = (k === 'fill' || k === 'line' || k === 'drop') && (i === 2 || i === 3); pixBar(g, 9 + i * 6, 23 + i * 3, hw, h, k === 'drop' && miss ? null : miss ? BL : i === n - 1 || !/drop|fill|line/.test(k) ? (i % 2 || /shocks|noise/.test(k) ? hot : null) : null, false); }
  }

  // ==================================================================== the header: a grid that bends like the price
  function Field(el) {
    const cv = $('canvas', el), g = cv.getContext('2d'), cells = new Map(); let mx = -1e4, my = -1e4, shift = 0, amp = 0, w = 0, h = 0, d = 1, on = true, soft = [];
    el.addEventListener('pointermove', (e) => { const r = el.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; cells.set(Math.floor(mx / 48) + ',' + Math.floor(my / 48), 1); }, { passive: true });
    el.addEventListener('pointerleave', () => { mx = my = -1e4; }); const io = new IntersectionObserver((es) => { on = es.some((e) => e.isIntersecting); }); io.observe(el);
    const curve = (u) => { const c = soft; if (!c.length) return 0; const q = ((u % 1) + 1) % 1 * (c.length - 1), i = Math.floor(q); return lerp(c[i], c[Math.min(c.length - 1, i + 1)], q - i); };
    return { el, get dead() { return !el.isConnected; }, end() { io.disconnect(); },
      frame(dt, t) {
        if (!on) return; const W = el.clientWidth, H = el.clientHeight, D = Math.min(devicePixelRatio || 1, 1.5); if (W !== w || H !== h || D !== d) { w = W; h = H; d = D; cv.width = w * d; cv.height = h * d; } if (!w) return;
        if (S.curve.length) { if (soft.length !== S.curve.length) soft = S.curve.map(() => 0); for (let i = 0; i < soft.length; i++) soft[i] = damp(soft[i], S.curve[i], 5, dt); }
        const v = S.vol; amp = damp(amp, v < 0.01 ? 2 : 8 + 58 * (1 - Math.exp(-v / 3.2)), 4, dt); shift += dt * 0.022;
        g.setTransform(d, 0, 0, d, 0, 0); g.fillStyle = K; g.fillRect(0, 0, w, h);
        const G = 48, dy = (x, y) => { const k = smooth(clamp((y - h * 0.3) / (h * 0.6), 0, 1)), r = Math.hypot(x - mx, y - my); return (curve(x / w * 0.8 + shift) - 0.5) * -amp * 1.5 * k + (r < 130 ? (y > my ? 1 : -1) * 14 * (1 - r / 130) ** 2 : 0); };
        cells.forEach((a, key) => { const [cx, cy] = key.split(',').map(Number), x = cx * G, y = cy * G; g.fillStyle = `rgba(0,85,255,${(a * 0.85).toFixed(3)})`; g.beginPath(); g.moveTo(x, y + dy(x, y)); g.lineTo(x + G, y + dy(x + G, y)); g.lineTo(x + G, y + G + dy(x + G, y + G)); g.lineTo(x, y + G + dy(x, y + G)); g.fill(); a -= dt * 1.1; if (a <= 0) cells.delete(key); else cells.set(key, a); });
        g.strokeStyle = '#363636'; g.lineWidth = 1; g.beginPath();
        for (let y = G; y < h + 60; y += G) for (let x = 0; x <= w + 12; x += 12) { const Y = y + dy(x, y); x ? g.lineTo(x, Y) : g.moveTo(x, Y); }
        for (let x = G; x < w; x += G) for (let y = 0; y <= h; y += 24) { const Y = y + dy(x, y); y ? g.lineTo(x, Y) : g.moveTo(x, Y); } g.stroke();
        // the price itself rides on one of the grid lines, with a square at its end
        const ly = Math.floor(h * 0.78 / G) * G, X = w - 96; g.strokeStyle = '#2F6BFF'; g.lineWidth = 2; g.beginPath(); for (let x = 0; x <= X; x += 6) { const Y = ly + dy(x, ly); x ? g.lineTo(x, Y) : g.moveTo(x, Y); } g.stroke(); g.fillStyle = '#2F6BFF'; g.fillRect(X - 5, ly + dy(X, ly) - 5, 11, 11);
      } };
  }
  // The logo: its letters ride a wave in whole pixels, higher when the market is wilder. Under the pointer the columns lift
  function Word(el) {
    const cols = $$('g', el), of = cols.map((c) => +c.dataset.l), big = el.classList.contains('big'), n = cols.length, off = new Array(n).fill(0), svg = $('svg', el); let mx = null, on = true, next = 0; const io = new IntersectionObserver((es) => { on = es.some((e) => e.isIntersecting); }); io.observe(el);
    if (big) { el.addEventListener('pointermove', (e) => { const r = svg.getBoundingClientRect(); mx = (e.clientX - r.left) / r.width * n; }, { passive: true }); el.addEventListener('pointerleave', () => { mx = null; }); }
    return { el, get dead() { return !el.isConnected; }, end() { io.disconnect(); }, frame(dt, t) { if (!on || t < next) return; next = t + 0.07; const A = 0.35 + 1.5 * (1 - Math.exp(-S.vol / 3)); cols.forEach((c, i) => { let y = Math.sin(of[i] * 0.95 - t * 2.1) * A * 0.62; if (mx !== null) { const q = Math.abs(i - mx); if (q < 5) y -= (1 - q / 5) * 2.4; } y = Math.round(y); if (y !== off[i]) { off[i] = y; c.setAttribute('transform', `translate(0 ${y * 10})`); } }); } };
  }

  // ==================================================================== finding things on the page
  let things = new Map(), machines = new Map(), icons = [], pins = [];
  const link = { send: (o) => I.send && I.send(o) };
  const io = new IntersectionObserver((es) => es.forEach((e) => { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }), { threshold: 0.01, rootMargin: '0px 0px -9% 0px' });
  const mio = new IntersectionObserver((es) => es.forEach((e) => { const m = machines.get(e.target); if (m) { m.seen = e.isIntersecting; m.dirty = 2; } }), { rootMargin: '60px' });
  const RV = '[data-rv], [class*="st-key-card-"], [data-testid="stExpander"], .wv-stats';
  function show(el) { if (el.dataset.in) return; el.dataset.in = '1'; if (S.calm) return; $$('.type', el).forEach((n, i) => typeIn(n, 260 + i * 200)); }
  function typeIn(n, wait) {
    const full = n.dataset.full || (n.dataset.full = n.textContent), tok = (n.__k = (n.__k || 0) + 1), G = '01+-/\\<>=#%'; n.setAttribute('aria-hidden', 'true'); let t0 = 0;
    const run = (t) => { if (n.__k !== tok || !n.isConnected) return; if (!t0) t0 = t + wait; const k = Math.max(0, (t - t0) / 34), a = Math.floor(k); n.textContent = full.slice(0, a) + (a < full.length ? [...full.slice(a, a + 3)].map((c) => (c === ' ' ? ' ' : G[(Math.random() * G.length) | 0])).join('') : ''); if (a < full.length) requestAnimationFrame(run); else n.textContent = full; }; n.textContent = ''; requestAnimationFrame(run);
  }
  function scan() {
    const m = main(); if (!m) return;
    things.forEach((o, el) => { if (!el.isConnected) { o.end(); things.delete(el); } }); machines.forEach((o, el) => { if (!el.isConnected) { mio.unobserve(el); o.dispose(); machines.delete(el); } });
    $$('[data-field]').forEach((el) => { if (!things.has(el)) things.set(el, Field(el)); }); $$('[data-word]').forEach((el) => { if (!things.has(el)) things.set(el, Word(el)); });
    $$('[data-machine]', m).forEach((el) => { if (machines.has(el) || el.classList.contains('flat')) return; const o = mountMachine(el, link); if (o) { machines.set(el, o); mio.observe(el); o.state(S.state); const on = el.closest('.wv-host').querySelector('[data-mode].active'); if (on) o.mode(on.dataset.mode); } });
    icons = $$('canvas[data-pix]'); icons.forEach((c) => { if (!c.__p) { c.__p = 1; pix(c, 1.2); } }); pins = $$('[data-pin]', m);
    if ((S.ready || S.calm) && !(W && W.dir > 0)) $$(RV, m).forEach((el) => { if (el.dataset.in || el.__io) return; if (S.calm) show(el); else { el.__io = 1; io.observe(el); } });
  }
  let sc = 0; new MutationObserver((rs) => { for (const r of rs) { if (r.target.closest && r.target.closest('.wv-gd, .chips, .wv-sr, .st-val, .st-bot')) continue; clearTimeout(sc); sc = setTimeout(scan, 30); return; } }).observe(doc.body, { childList: true, subtree: true });

  // ==================================================================== page change: squares cover the page in the shape of a wave
  const cover = mk('wv-cover', '<canvas></canvas><p><span></span></p>'); cover.setAttribute('aria-hidden', 'true'); let W = null;
  function wipe(name) {
    if (S.calm) return; if (W && W.dir > 0) { W.name = name; return; }
    const r = main().getBoundingClientRect(), m = { left: r.left, top: r.top + 48, width: r.width, height: r.height - 48 }, cell = innerWidth < 700 ? 48 : 72; cover.style.cssText = `left:${m.left}px;top:${m.top}px;width:${m.width}px;height:${m.height}px;display:grid`; const cv = $('canvas', cover), d = Math.min(devicePixelRatio || 1, 1.5); cv.width = m.width * d; cv.height = m.height * d;
    const cols = Math.ceil(m.width / cell), rows = Math.ceil(m.height / cell), R = seeded(Date.now() & 0xffff), q = []; for (let x = 0; x < cols; x++) for (let y = 0; y < rows; y++) q.push([x, y, (x / cols) * 0.42 + (0.5 + 0.5 * Math.sin(y / rows * 6.28 + x * 0.3)) * 0.2 + R() * 0.08, R() < 0.07]);
    W = { dir: 1, t: 0, q, cell, d, g: cv.getContext('2d'), w: m.width, h: m.height, full: false, name }; $('span', cover).textContent = `<${name}>`; clearTimeout(W.fb); W.fb = setTimeout(unwipe, 5200);
  }
  function unwipe() { if (!W || W.dir < 0) return; if (!W.full) { W.want = true; return; } clearTimeout(W.fb); W.dir = -1; W.t = 0; setTimeout(scan, 160); }
  function stepWipe(dt) {
    if (!W) return; W.t += dt; const { g, d, cell } = W; g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W.w, W.h); let done = true;
    for (const [x, y, o, b] of W.q) { const k = clamp((W.t - o) / 0.26, 0, 1), s = W.dir > 0 ? smooth(k) : 1 - smooth(k); if (k < 1) done = false; if (s <= 0) continue; const e = cell * (1 - s) / 2; g.fillStyle = b && !(W.full && W.dir > 0) ? BL : K; g.fillRect(x * cell + e, y * cell + e, cell * s + 0.7, cell * s + 0.7); }
    cover.classList.toggle('named', W.dir > 0 && W.t > 0.3); if (!done) return; if (W.dir > 0) { W.full = true; if (W.want) unwipe(); } else { cover.style.display = 'none'; W = null; }
  }
  const clean = (s) => s.replace(/[<>\u2197]/g, '').trim(), same = (a, b) => String(a).toLowerCase() === String(b).toLowerCase();
  // If Python is idle and the page asked for has still not come after 3 seconds, the click was lost: press its tab once more
  function ensure(n, left = 12) {
    clearTimeout(S.again); S.again = setTimeout(() => {
      if (same(n, S.page)) return; const a = $('[data-testid="stApp"]'), b = $$('.st-key-nav button').find((x) => same(clean(x.textContent), n));
      if (!b || b.disabled || !a || a.dataset.testScriptState !== 'notRunning') { if (left) ensure(n, left - 1); return; }
      if (!/Active$/.test(b.dataset.testid || '')) { S.redo = true; b.click(); S.redo = false; }
    }, left === 12 ? 3000 : 500);
  }
  doc.addEventListener('click', (e) => {
    if (!e.target.closest || S.redo) return; const b = e.target.closest('.st-key-nav button, [data-nav], .st-key-cta button');
    if (b) { const n = b.dataset.nav || (b.closest('.st-key-cta') ? 'Real BTC Data' : clean(b.textContent)); if (n && !same(n, S.page)) { wipe(n); ensure(n); } return; }
    if (e.target.closest('[data-top]')) { main().scrollTo({ top: 0, behavior: S.calm ? 'auto' : 'smooth' }); return; }
    const md = e.target.closest('[data-mode], [data-focus]'); if (md) { S.auto = false; choose(md); return; }
    const fq = e.target.closest('.faq button'); if (fq) { const o = fq.getAttribute('aria-expanded') !== 'true'; fq.setAttribute('aria-expanded', o); fq.closest('.fq').classList.toggle('open', o); return; }
    const st = e.target.closest('[data-goto]'); if (st) { const p = st.closest('[data-pin]'), m = main(), top = p.getBoundingClientRect().top - m.getBoundingClientRect().top + m.scrollTop; m.scrollTo({ top: top + (p.offsetHeight - m.clientHeight) * ((+st.dataset.goto + 0.6) / 4), behavior: S.calm ? 'auto' : 'smooth' }); return; }
    const pb = e.target.closest('[data-pad]'); if (pb) padDemo(pb);
  });
  function choose(b) { const h = b.closest('.wv-host'), o = machines.get($('[data-machine]', h)); $$('[data-mode], [data-focus]', h).forEach((n) => { const on = n === b; n.classList.toggle('active', on); n.setAttribute('aria-pressed', on); }); if (o) b.dataset.mode ? o.mode(b.dataset.mode) : o.focus(b.dataset.focus); }

  // ==================================================================== opening: one sentence, then the squares clear
  let intro = null;
  function opening() {
    let seen = false; try { seen = sessionStorage.getItem('wv-seen') === '1'; sessionStorage.setItem('wv-seen', '1'); } catch (e) {}
    if (S.calm || seen) { html.dataset.wvReady = '1'; S.ready = true; scan(); return; }
    const o = mk('wv-open', '<div class="lines"></div><p><span><i>Every market is</i></span><span><i>a wave, a slope and</i></span><span><i>a <b>roll of the dice.</b></i></span></p>'); o.setAttribute('aria-hidden', 'true'); requestAnimationFrame(() => o.classList.add('go'));
    const stop = () => { if (!intro) return; clearTimeout(intro); intro = null; ['pointerdown', 'keydown', 'wheel'].forEach((k) => removeEventListener(k, stop)); html.dataset.wvReady = '1'; S.ready = true; o.classList.add('out'); scan(); setTimeout(() => o.remove(), 900); };
    intro = setTimeout(stop, 2300); ['pointerdown', 'keydown', 'wheel'].forEach((k) => addEventListener(k, stop, { passive: true }));
  }

  // ==================================================================== sketch pad: draw 100 days, measured like any other market
  const DAYS = 100; let cur = null;
  function pad(area) {
    if (area.__pad) return area.__pad;
    const host = area.closest('.pad'), line = $('.mine', area), out = (k) => $(`[data-out="${k}"]`, host), v = new Array(DAYS + 1).fill(null), put = (k, s) => { out(k).textContent = s; };
    const A = { v, last: null,
      put(x, y) { const i = clamp(Math.round(x * DAYS), 0, DAYS), val = 150 - clamp(y, 0, 1) * 100; if (A.last && Math.abs(i - A.last[0]) > 1) { const [a, b] = A.last, s = Math.sign(i - a); for (let k = a + s; k !== i; k += s) v[k] = lerp(b, val, (k - a) / (i - a)); } v[i] = val; A.last = [i, val]; A.show(); },
      show() {
        const ok = v.map((q, i) => [i, q]).filter((q) => q[1] !== null); line.setAttribute('d', ok.length > 1 ? 'M' + ok.map(([i, q]) => (i / DAYS * 1000).toFixed(1) + ',' + ((150 - q) / 100 * 360).toFixed(1)).join('L') : ''); host.classList.toggle('has', ok.length > 1);
        if (ok.length < 8) { ['vol', 'drift', 'swing', 'change'].forEach((k) => put(k, '–')); put('say', ok.length ? 'Keep going, a few more days.' : 'Draw a line from left to right.'); return; }
        const f = []; for (let i = ok[0][0], j = 0; i <= ok[ok.length - 1][0]; i++) { while (ok[j + 1] && ok[j + 1][0] < i) j++; const a = ok[j], b = ok[Math.min(j + 1, ok.length - 1)]; f.push(b[0] === a[0] ? a[1] : lerp(a[1], b[1], clamp((i - a[0]) / (b[0] - a[0]), 0, 1))); }
        const n = f.length, ret = f.slice(1).map((q, i) => (q / f[i] - 1) * 100), mu = ret.reduce((a, b) => a + b, 0) / ret.length, sd = Math.sqrt(ret.reduce((a, b) => a + (b - mu) ** 2, 0) / Math.max(1, ret.length - 1)), tx = (n - 1) / 2, ty = f.reduce((a, b) => a + b, 0) / n; let sxy = 0, sxx = 0; f.forEach((q, i) => { sxy += (i - tx) * (q - ty); sxx += (i - tx) ** 2; });
        const sg = (x, d) => (x > 0 ? '+' : '') + x.toFixed(d); put('vol', sd.toFixed(2) + '%'); put('drift', sg(sxy / sxx, 3) + ' /day'); put('swing', (Math.max(...f) - Math.min(...f)).toFixed(1)); put('change', sg((f[n - 1] / f[0] - 1) * 100, 1) + '%');
        const sim = S.state.vol, steady = sd < 1.2 && Math.abs(f[n - 1] / f[0] - 1) > 0.25, name = steady ? 'A steady trend: every day changes by about the same amount, so volatility stays low.' : sd < 1 ? 'Calm, like a stablecoin.' : sd < 4 ? 'Moderate, a normal choppy market.' : 'Wild, Bitcoin-like or worse.';
        put('say', name + (sim ? ` The simulator is at ${sim.toFixed(2)}%, so your line is ${sd > sim ? (sd / Math.max(sim, 0.01)).toFixed(1) + ' times jumpier' : (sim / Math.max(sd, 0.01)).toFixed(1) + ' times calmer'}.` : ''));
      }, clear() { v.fill(null); A.last = null; A.show(); } };
    return (area.__pad = A);
  }
  const pt = (area, e) => { const r = $('svg', area).getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
  doc.addEventListener('pointerdown', (e) => { const a = e.target.closest && !e.button && e.target.closest('.pad-area'); if (!a) return; e.preventDefault(); clearInterval(S.demo); cur = a; const A = pad(a); A.last = null; A.put(...pt(a, e)); });
  doc.addEventListener('pointermove', (e) => { if (cur) pad(cur).put(...pt(cur, e)); }, { passive: true }); ['pointerup', 'pointercancel'].forEach((k) => doc.addEventListener(k, () => { if (cur) { pad(cur).last = null; cur = null; } }));
  function padDemo(b) {
    const A = pad($('.pad-area', b.closest('.pad'))), k = b.dataset.pad; clearInterval(S.demo); A.clear(); if (k === 'clear') return; const R = seeded(Date.now() & 0xffff), y = []; let walk = 0;
    for (let i = 0; i <= DAYS; i++) { walk = walk * 0.94 + (R() - 0.5) * (k === 'wild' ? 0.24 : 0.012); y.push(clamp(0.5 - (k === 'wild' ? 0.14 : 0.03) * Math.sin(i / 100 * Math.PI * 6) + walk - (i - 50) * 0.0008, 0.03, 0.97)); }
    if (S.calm) { y.forEach((q, i) => A.put(i / DAYS, q)); A.last = null; return; } let i = 0; S.demo = setInterval(() => { for (let j = 0; j < 2 && i <= DAYS; j++, i++) A.put(i / DAYS, y[i]); if (i > DAYS) { clearInterval(S.demo); A.last = null; } }, 16);
  }

  // ==================================================================== width of the page area, for full-width bands and type sizes
  const ro = new ResizeObserver(() => { const m = main(); if (m) html.style.setProperty('--mw', m.clientWidth + 'px'); }); let seen = null; const watch = () => { const m = main(); if (m && m !== seen) { seen = m; ro.observe(m); } };

  // ==================================================================== frame loop
  let prev = performance.now(), T = 0, errs = 0, iconT = 0;
  function pinStep(m) {
    pins.forEach((el) => { const r = el.getBoundingClientRect(), mt = m.getBoundingClientRect().top, u = clamp((mt - r.top) / Math.max(1, el.offsetHeight - m.clientHeight), 0, 1), s = Math.min(3, Math.floor(u * 4)); if (+el.dataset.step !== s) { el.dataset.step = s; $$('[data-goto]', el).forEach((b, i) => b.setAttribute('aria-pressed', i === s)); } const k = u * 4 - s; el.style.setProperty('--k', (s === 3 ? Math.min(1, k * 1.4) : k).toFixed(3)); });
  }
  function frame(now) {
    requestAnimationFrame(frame); const dt = clamp((now - prev) / 1000, 0.0005, 0.08); prev = now; T += dt; const m = main(); if (!m) return; watch();
    try {
      stepWipe(dt); pinStep(m); const hidden = W && W.full && W.dir > 0;
      if (!S.calm && !hidden) { things.forEach((o) => o.frame(dt, T)); if (T - iconT > 0.11) { iconT = T; icons.forEach((c) => { const b = c.closest('button'); if (c.isConnected && b && (b.classList.contains('active') || b.matches(':hover, :focus-visible'))) pix(c, T * 3); }); } }
      if (S.ready) machines.forEach((o) => { if (!o.seen || hidden) return; if (S.calm) { if (o.dirty-- > 0) o.frame(dt, T, true); } else o.frame(dt, T, false); }); errs = 0;
    } catch (e) { if (++errs === 1) console.warn('[wavelet]', e); if (errs > 4) { errs = 0; S.calm = true; W = null; cover.style.display = 'none'; html.dataset.wvReady = '1'; $$(RV).forEach(show); } }
  }
  requestAnimationFrame(frame);
  // The maths machine walks through its ideas by itself until someone picks one
  setInterval(() => { if (S.calm || S.auto === false || S.slug !== 'maths' || doc.hidden) return; const l = $$('.st-key-pg-maths [data-mode]'), i = l.findIndex((n) => n.classList.contains('active')); if (l.length && machines.size && [...machines.values()].some((o) => o.seen)) choose(l[(i + 1) % l.length]); }, 7000);

  let tries = 0; const I = {
    send: null, S, scan,
    setState(s) { Object.assign(S.state, s); if (s.vol !== undefined) S.vol = s.vol; if (s.curve) S.curve = s.curve; machines.forEach((o) => o.state(S.state)); if (S.calm) requestAnimationFrame(() => things.forEach((o) => { for (let i = 0; i < 6; i++) o.frame(0.4, 1); })); },
    update(d) {
      const calm = reduce || !d.motion; if (calm !== S.calm) { S.calm = calm; if (calm) { if (W) { W = null; cover.style.display = 'none'; } $$(RV).forEach(show); machines.forEach((o) => { o.dirty = 3; }); } } html.toggleAttribute('data-wv-calm', calm); html.dataset.page = d.slug || '';
      if (S.page === undefined) { S.page = d.page; S.slug = d.slug; opening(); return; }
      if (d.page !== S.page) { if (!W) wipe(d.page); S.page = d.page; S.slug = d.slug; S.auto = undefined; live.textContent = d.page + ' page'; const m = main(); if (m) m.scrollTop = 0; scan(); tries = 0; arrive(); }
    },
  };
  // On a phone the tabs are wider than the screen: slide the row so the open page's tab is in view
  function showTab() { const n = $('.st-key-nav'), b = n && $('button[data-testid$="Active"]', n); if (!b || n.scrollWidth <= n.clientWidth) return; const r = b.getBoundingClientRect(), q = n.getBoundingClientRect(); n.scrollTo({ left: n.scrollLeft + r.left - q.left - (q.width - r.width) / 2, behavior: S.calm ? 'auto' : 'smooth' }); }
  // Uncover once the new page's opening section is really there
  function arrive() { const m = main(); if (m) m.scrollTop = 0; if ($(`#hero-${S.slug}`) && $(`.st-key-pg-${S.slug} [data-machine]`)) { scan(); setTimeout(unwipe, 90); setTimeout(showTab, 160); } else if (++tries < 90) setTimeout(arrive, 50); else unwipe(); }
  return I;
}

export default function (component) {
  if (!window.__wv) window.__wv = setup();
  window.__wv.update(component.data || {});
}
