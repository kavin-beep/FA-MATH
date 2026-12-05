"""JavaScript for the Wavelet motion components (kept apart from the Python so both stay readable).

Every component is mounted with isolate_styles=False, so it lives in the page DOM (no iframe) and the
global stylesheet from ui.py applies. Streamlit keeps the component's DOM node between reruns and calls
the exported function again with the new data, so charts and numbers can animate from old to new values.
"""

# --------------------------------------------------------------------------- global motion engine
MOTION_JS = r"""
function setup() {
  const doc = document, html = doc.documentElement;
  html.classList.add('wv-motion');
  const reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  const main = () => doc.querySelector('[data-testid="stMain"]');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const S = { page: undefined, pages: [], covering: false, calm: reduce, fb: 0 };
  const mk = (cls, inner, tag) => { const e = doc.createElement(tag || 'div'); e.className = cls; if (inner) e.innerHTML = inner; doc.body.appendChild(e); return e; };

  // ---- fixed cinematic layers
  const bar = mk('wv-progress');
  mk('wv-vignette'); mk('wv-grain');
  const cur = mk('wv-cursor', '<span class="cl"></span>');
  const dot = mk('wv-dot');
  const clabel = cur.querySelector('.cl');
  const live = mk('wv-sr', '', 'div'); live.setAttribute('aria-live', 'polite'); live.setAttribute('role', 'status');
  const rail = mk('wv-rail', '', 'nav'); rail.setAttribute('aria-label', 'Sections on this page');
  const curtain = mk('wv-curtain',
    '<div class="lb t"></div><div class="lb b"></div><div class="c1"></div><div class="c2"></div>' +
    '<div class="c3"><div class="ct"><span class="ck"></span><span class="cn"></span><span class="cl2"></span></div></div>');
  curtain.setAttribute('aria-hidden', 'true');
  const ck = curtain.querySelector('.ck'), cn = curtain.querySelector('.cn');

  function label(name) {
    const i = Math.max(0, S.pages.indexOf(name));
    ck.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(S.pages.length || 5).padStart(2, '0');
    cn.innerHTML = [...String(name)].map((c, k) => `<span style="--i:${k}">${c === ' ' ? '&nbsp;' : esc(c)}</span>`).join('');
  }
  function cover(name) {
    if (S.calm) return;
    label(name); curtain.className = 'wv-curtain cover'; S.covering = true; S.t0 = performance.now();
    clearTimeout(S.fb); S.fb = setTimeout(reveal, 4500);
  }
  function reveal() {
    if (!S.covering) return;
    // hold the closed curtain until its panels and title have landed, even when the rerun is instant
    const wait = 1050 - (performance.now() - S.t0);
    if (wait > 0) { clearTimeout(S.rv); S.rv = setTimeout(reveal, wait); return; }
    S.covering = false; clearTimeout(S.fb);
    curtain.className = 'wv-curtain reveal';
    setTimeout(() => { if (!S.covering) curtain.className = 'wv-curtain'; }, 1500);
  }
  function sweep(name) {
    if (S.calm) return;
    label(name); curtain.className = 'wv-curtain'; void curtain.offsetWidth; curtain.className = 'wv-curtain sweep';
    setTimeout(() => { if (!S.covering) curtain.className = 'wv-curtain'; }, 1800);
  }

  // ---- opening titles (once per browser tab)
  try {
    if (!reduce && !sessionStorage.getItem('wvIntro2')) {
      sessionStorage.setItem('wvIntro2', '1');
      const word = [...'wavelet'].map((c, i) => `<span style="--i:${i}">${c}</span>`).join('');
      const ld = mk('wv-loader',
        '<div class="half top"></div><div class="half bot"></div><div class="lb t"></div><div class="lb b"></div>' +
        '<div class="ld-in"><div class="ld-kick">A Mathematics for AI production</div>' +
        `<div class="ld-word"><i>${word}</i><sup>LAB</sup></div>` +
        '<svg class="ld-wave" viewBox="0 0 600 80" preserveAspectRatio="none"><path pathLength="1" d="M0,40 C50,0 100,0 150,40 S250,80 300,40 S400,0 450,40 S550,80 600,40"/></svg>' +
        '<div class="ld-row"><span class="ld-cap">Crypto Volatility Visualizer</span><span class="ld-num">000</span></div></div>');
      const num = ld.querySelector('.ld-num'); const t0 = performance.now();
      const tick = (t) => {
        const p = Math.min(1, (t - t0) / 1700);
        num.textContent = String(Math.round((1 - Math.pow(1 - p, 3)) * 100)).padStart(3, '0');
        if (p < 1) requestAnimationFrame(tick);
        else { ld.classList.add('out'); setTimeout(() => ld.remove(), 1600); }
      };
      requestAnimationFrame(tick);
    }
  } catch (e) {}

  // ---- reveal on scroll
  const SEL = '[data-testid="stElementContainer"], [data-testid="stHorizontalBlock"], [class*="st-key-card"], [data-testid="stExpander"]';
  const SKIP = '[class*="st-key-card"], [data-testid="stHorizontalBlock"], [data-testid="stExpander"], .st-key-topbar, .st-key-wvmotion, [data-testid="stSidebar"]';
  let batch = 0, batchT = 0;
  const io = new IntersectionObserver((es) => {
    es.forEach((e) => {
      if (!e.isIntersecting) return;
      const el = e.target;
      el.style.setProperty('--rvd', Math.min(batch++, 6) * 90 + 'ms');
      clearTimeout(batchT); batchT = setTimeout(() => { batch = 0; }, 120);
      if (el.classList.contains('wv-reveal')) el.classList.add('in'); else el.dataset.in = '1';
      io.unobserve(el);
    });
  }, { threshold: 0.06, rootMargin: '0px 0px -4% 0px' });

  let progEls = [], canvases = [], secs = [];
  function scan() {
    const m = main(); if (!m) return;
    if (!m.__wvWheel) attachWheel(m);
    m.querySelectorAll(SEL).forEach((el) => {
      if (el.dataset.rv) return;
      const par = el.parentElement && el.parentElement.closest(SKIP);
      if (par || el.querySelector('.wv-noreveal')) { el.dataset.rv = 'skip'; return; }
      el.dataset.rv = '1'; io.observe(el);
    });
    doc.querySelectorAll('.wv-reveal:not([data-rv])').forEach((el) => { el.dataset.rv = 'w'; io.observe(el); });
    progEls = [...m.querySelectorAll('[data-progress]')];
    canvases = [...m.querySelectorAll('canvas.hero-canvas')];
    buildRail(m);
  }
  let scanQ = false;
  new MutationObserver(() => { if (!scanQ) { scanQ = true; requestAnimationFrame(() => { scanQ = false; scan(); }); } })
    .observe(doc.body, { childList: true, subtree: true });

  // ---- chapter rail (one dot per section heading on the page)
  function buildRail(m) {
    const list = [...m.querySelectorAll('.sec[data-label]')];
    const key = list.map((s) => s.dataset.label).join('|');
    if (key === rail.__key) { secs = list; return; }
    rail.__key = key; secs = list;
    rail.innerHTML = list.length < 2 ? '' : list.map((s, i) =>
      `<button type="button" data-i="${i}" aria-label="Jump to ${esc(s.dataset.label)}"><span>${esc(s.dataset.label)}</span></button>`).join('');
  }
  rail.addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const s = secs[+b.dataset.i], m = main(); if (!s || !m) return;
    scrollToY(m, m.scrollTop + s.getBoundingClientRect().top - 110);
  });

  // ---- inertial smooth scrolling
  let target = null, smooth = false, lastSet = -1;
  function scrollable(el, m, dy) {
    for (let n = el; n && n !== m; n = n.parentElement) {
      if (n.nodeType !== 1) continue;
      const cs = getComputedStyle(n);
      if (/(auto|scroll)/.test(cs.overflowY) && n.scrollHeight > n.clientHeight + 1) {
        if ((dy < 0 && n.scrollTop > 0) || (dy > 0 && n.scrollTop + n.clientHeight < n.scrollHeight - 1)) return true;
      }
    }
    return false;
  }
  function scrollToY(m, y) {
    if (S.calm) { m.scrollTo({ top: y, behavior: 'smooth' }); return; }
    target = clamp(y, 0, m.scrollHeight - m.clientHeight); smooth = true;
  }
  function attachWheel(m) {
    m.__wvWheel = true;
    m.addEventListener('wheel', (e) => {
      if (S.calm || e.ctrlKey || e.defaultPrevented || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      if (scrollable(e.target, m, e.deltaY)) return;
      e.preventDefault();
      if (target === null) target = m.scrollTop;
      const d = e.deltaMode === 1 ? e.deltaY * 36 : e.deltaMode === 2 ? e.deltaY * m.clientHeight : e.deltaY;
      target = clamp(target + d, 0, m.scrollHeight - m.clientHeight); smooth = true;
    }, { passive: false });
    // anything else that scrolls the page (keyboard, scrollbar drag, a script) cancels the glide
    m.addEventListener('scroll', () => { if (!smooth || Math.abs(m.scrollTop - lastSet) > 3) { smooth = false; target = null; } }, { passive: true });
    ['mousedown', 'keydown', 'touchstart'].forEach((ev) => m.addEventListener(ev, () => { smooth = false; target = null; }, { passive: true }));
  }

  // ---- nav clicks start the curtain before Streamlit reruns
  doc.addEventListener('click', (e) => {
    const t = e.target; if (!t.closest) return;
    const b = t.closest('.st-key-nav button');
    if (b && !/Active/.test(b.getAttribute('data-testid') || '')) { cover(b.textContent.trim()); return; }
    const n = t.closest('[data-nav]');
    if (n && n.dataset.nav !== S.page) cover(n.dataset.nav);
    const c = t.closest('.st-key-cta button');
    if (c && S.page !== 'Real BTC Data') cover('Real BTC Data');
    if (t.closest('[data-top]')) { const m = main(); if (m) scrollToY(m, 0); }
  }, true);

  // ---- pointer: cursor, labels, tilt, magnet, spotlight, depth
  let tx = -200, ty = -200, cx = -200, cy = -200, dx = -200, dy = -200, big = 0, bigT = 0, mini = false;
  let px = 0, py = 0, ppx = 0, ppy = 0, tilted = null, mag = null;
  doc.addEventListener('mousemove', (e) => {
    tx = e.clientX; ty = e.clientY;
    ppx = (e.clientX / innerWidth) * 2 - 1; ppy = (e.clientY / innerHeight) * 2 - 1;
    const t = e.target; if (!t.closest) return;
    mini = !!t.closest('.js-plotly-plot');
    const lab = t.closest('[data-cursor]');
    const txt = lab ? lab.dataset.cursor : '';
    if (clabel.textContent !== txt) clabel.textContent = txt;
    cur.classList.toggle('lab', !!txt);
    bigT = txt ? 2.6 : (!mini && t.closest('button, a, [role="slider"], [role="radio"], [role="checkbox"], [role="switch"], summary, input, [data-baseweb="select"]')) ? 1 : 0;
    const light = t.closest('[class*="st-key-card"], .st-card, .pcard, .hv-card, .insight');
    if (light) { const r = light.getBoundingClientRect(); light.style.setProperty('--mx', (e.clientX - r.left) + 'px'); light.style.setProperty('--my', (e.clientY - r.top) + 'px'); }
    if (S.calm) return;
    const card = t.closest('.wv-tilt');
    if (tilted && tilted !== card) { tilted.style.transform = ''; tilted = null; }
    if (card) {
      const r = card.getBoundingClientRect();
      const qx = (e.clientX - r.left) / r.width - 0.5, qy = (e.clientY - r.top) / r.height - 0.5;
      card.style.transform = `perspective(900px) rotateX(${(-qy * 8).toFixed(2)}deg) rotateY(${(qx * 10).toFixed(2)}deg) translateY(-6px)`;
      tilted = card;
    }
    const m = t.closest('.wv-magnet');
    if (mag && mag !== m) { mag.style.transform = ''; mag = null; }
    if (m) {
      const r = m.getBoundingClientRect();
      m.style.transform = `translate(${((e.clientX - r.left - r.width / 2) * 0.3).toFixed(1)}px, ${((e.clientY - r.top - r.height / 2) * 0.3).toFixed(1)}px)`;
      mag = m;
    }
  }, { passive: true });
  doc.addEventListener('mouseleave', () => { tx = ty = -200; });

  // ---- hero canvas: a live field of price lines that bends around the pointer
  function drawCanvas(cv, t) {
    const r = cv.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || !r.width) return;
    const dpr = Math.min(2, devicePixelRatio || 1), W = Math.round(r.width * dpr), H = Math.round(r.height * dpr);
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    const g = cv.getContext('2d'); g.clearRect(0, 0, W, H);
    const mx = (tx - r.left) * dpr, my = (ty - r.top) * dpr, rad = 130 * dpr;
    const N = 15;
    for (let i = 0; i < N; i++) {
      const base = H * (0.12 + i * 0.058), A = (14 + (i % 4) * 6) * dpr;
      g.beginPath();
      for (let x = 0; x <= W; x += 14 * dpr) {
        let y = base + A * Math.sin(x * 0.0045 / dpr + t * 0.00042 * (1 + i * 0.06) + i * 0.9)
              + A * 0.45 * Math.sin(x * 0.012 / dpr - t * 0.0007 + i * 2.1);
        const ddx = x - mx, ddy = y - my, d2 = ddx * ddx + ddy * ddy;
        if (d2 < rad * rad * 4) y += (ddy >= 0 ? 1 : -1) * 46 * dpr * Math.exp(-d2 / (2 * rad * rad));
        if (x === 0) g.moveTo(x, y); else g.lineTo(x, y);
      }
      const hi = i === 7;
      g.strokeStyle = hi ? 'rgba(255,255,255,.9)' : `rgba(27,46,36,${0.07 + (i % 3) * 0.03})`;
      g.lineWidth = (hi ? 2.2 : 1.1) * dpr; g.stroke();
    }
  }

  // ---- the frame loop
  let lastY = 0, vel = 0, skew = 0;
  function frame(t) {
    const m = main();
    if (m && smooth && target !== null) {
      target = clamp(target, 0, m.scrollHeight - m.clientHeight);   // the page can shrink mid-glide
      const y0 = m.scrollTop, ny = y0 + (target - y0) * 0.11;
      if (Math.abs(target - ny) < 0.6) { m.scrollTop = target; smooth = false; target = null; } else { m.scrollTop = ny; }
      lastSet = m.scrollTop;
    }
    cx += (tx - cx) * 0.16; cy += (ty - cy) * 0.16; dx += (tx - dx) * 0.55; dy += (ty - dy) * 0.55; big += (bigT - big) * 0.16;
    px += (ppx - px) * 0.06; py += (ppy - py) * 0.06;
    cur.style.transform = `translate3d(${cx}px, ${cy}px, 0) translate(-50%, -50%) scale(${(mini ? 0.45 : 1 + big * 0.9).toFixed(3)})`;
    dot.style.transform = `translate3d(${dx}px, ${dy}px, 0) translate(-50%, -50%)`;
    if (m) {
      const y = m.scrollTop, max = m.scrollHeight - m.clientHeight;
      bar.style.transform = `scaleX(${max > 0 ? (y / max).toFixed(4) : 0})`;
      vel = vel * 0.85 + (y - lastY) * 0.15; lastY = y;
      rail.classList.toggle('show', y > 380 && rail.childElementCount > 1);
      let act = -1; secs.forEach((s, i) => { if (s.getBoundingClientRect().top < innerHeight * 0.45) act = i; });
      [...rail.children].forEach((b, i) => b.classList.toggle('on', i === act));
      progEls.forEach((el) => {
        const r = el.getBoundingClientRect();   // no off-screen skip: after a jump, far elements must settle at 0 or 1
        let p;
        if (el.dataset.progress === 'pin') {
          p = clamp(-r.top / Math.max(1, r.height - innerHeight), 0, 1);
          const st = p < 0.25 ? 0 : p < 0.5 ? 1 : p < 0.75 ? 2 : 3;
          if (el.dataset.step !== String(st)) el.dataset.step = st;
        } else p = clamp((innerHeight - r.top) / (innerHeight + r.height), 0, 1);
        const v = p.toFixed(3); if (el.__p !== v) { el.__p = v; el.style.setProperty('--p', v); }
      });
      if (!S.calm) {
        skew += (clamp(vel * 0.35, -9, 9) - skew) * 0.12;
        doc.querySelectorAll('.wv-marquee').forEach((el) => el.style.setProperty('--skew', skew.toFixed(2) + 'deg'));
        doc.querySelectorAll('[data-parallax], [data-depth]').forEach((el) => {
          const f = parseFloat(el.dataset.parallax || 0), d = parseFloat(el.dataset.depth || 0);
          el.style.transform = `translate3d(${(px * d * 26).toFixed(1)}px, ${(y * f + py * d * 18).toFixed(1)}px, 0)`;
        });
        const k = Math.min(1, y / 700);
        doc.querySelectorAll('.wv-hero').forEach((el) => {
          el.style.transform = `scale(${(1 - k * 0.07).toFixed(4)})`;
          el.style.borderRadius = (44 + k * 30).toFixed(1) + 'px';
          el.style.setProperty('--dim', (k * 0.5).toFixed(3));
        });
        canvases.forEach((cv) => drawCanvas(cv, t));
      }
    }
    requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
  scan();

  return {
    update(d) {
      S.calm = reduce || !d.motion;
      html.classList.toggle('wv-calm', S.calm);
      if (Array.isArray(d.pages)) S.pages = d.pages;
      if (S.page === undefined) { S.page = d.page; return; }
      if (d.page !== S.page) {
        S.page = d.page; live.textContent = d.page + ' section';
        const m = main(); if (m) { smooth = false; target = null; m.scrollTo({ top: 0, behavior: S.covering || S.calm ? 'auto' : 'smooth' }); }
        if (S.covering) setTimeout(reveal, 300); else sweep(d.page);
      }
    },
  };
}

export default function (component) {
  if (!window.__wvMotion2) window.__wvMotion2 = setup();
  window.__wvMotion2.update(component.data || {});
}
"""

# --------------------------------------------------------------------------- animated Plotly renderer
CHART_JS = r"""
const G = (window.__wvPlotly = window.__wvPlotly || {});
function loadPlotly(ver) {
  if (window.Plotly) return Promise.resolve(window.Plotly);
  if (G.p) return G.p;
  const urls = ['https://cdn.plot.ly/plotly-' + ver + '.min.js',
                'https://cdn.jsdelivr.net/npm/plotly.js-dist-min@' + ver + '/plotly.min.js'];
  G.p = new Promise((res, rej) => {
    let i = 0;
    const next = () => {
      if (i >= urls.length) { G.p = null; rej(new Error('Plotly could not be loaded')); return; }
      const s = document.createElement('script'); s.src = urls[i++]; s.async = true;
      s.onload = () => (window.Plotly ? res(window.Plotly) : next());
      s.onerror = () => { s.remove(); next(); };
      document.head.appendChild(s);
    };
    next();
  });
  return G.p;
}
const DT = { f8: Float64Array, f4: Float32Array, i1: Int8Array, u1: Uint8Array, i2: Int16Array, u2: Uint16Array, i4: Int32Array, u4: Uint32Array };
function dec(v) {
  if (v && typeof v === 'object' && !Array.isArray(v) && v.bdata !== undefined && v.dtype) {
    const b = atob(v.bdata), u = new Uint8Array(b.length);
    for (let i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);
    return Array.from(new (DT[v.dtype] || Float64Array)(u.buffer));
  }
  return v;
}
function decodeTrace(t) {
  ['x', 'y', 'open', 'high', 'low', 'close', 'base'].forEach((k) => { if (t[k] !== undefined) t[k] = dec(t[k]); });
  if (t.marker && t.marker.color !== undefined) t.marker.color = dec(t.marker.color);
  return t;
}
const ANIM = new Set(['scatter', 'bar']);
const len = (t) => (t.y && t.y.length) || (t.close && t.close.length) || (t.x && t.x.length) || 0;
const sig = (data) => data.map((t) => (t.type || 'scatter') + ':' + len(t)).join('|');
const canAnimate = (data) => data.every((t) => ANIM.has(t.type || 'scatter')) && data.reduce((a, t) => a + len(t), 0) <= 12000;
function yRanges(gd) {
  const fl = gd._fullLayout, out = {};
  Object.keys(fl).forEach((k) => { if (/^yaxis\d*$/.test(k) && fl[k] && fl[k].range) out[k] = fl[k].range.slice(); });
  return out;
}
function flatten(data, ranges) {
  return data.map((t) => {
    const c = Object.assign({}, t);
    if (!Array.isArray(t.y)) return c;
    const r = ranges['yaxis' + (t.yaxis || 'y').slice(1)] || [0, 1];
    const base = t.type === 'bar' ? 0 : Math.min(r[0], r[1]);
    c.y = t.y.map((v) => (v === null || v === undefined || Number.isNaN(v) ? v : base));
    return c;
  });
}
function fixRanges(layout, ranges) {
  const L = JSON.parse(JSON.stringify(layout));
  Object.keys(ranges).forEach((k) => { L[k] = Object.assign({}, L[k] || {}, { range: ranges[k], autorange: false }); });
  return L;
}
function wipe(el) { el.classList.remove('wv-wipe'); void el.offsetWidth; el.classList.add('wv-wipe'); }
const CFG = { displaylogo: false, responsive: true, displayModeBar: 'hover',
  modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d', 'toggleSpikelines', 'hoverCompareCartesian', 'hoverClosestCartesian'] };

async function draw(s) {
  const d = s.data;
  if (d === s.drawn) return;
  s.drawn = d;
  const P = await loadPlotly(d.ver);
  const fig = JSON.parse(d.fig);
  const traces = (fig.data || []).map(decodeTrace);
  const layout = fig.layout || {};
  layout.height = d.h; layout.autosize = true;
  const gd = s.gd, sg = sig(traces);
  if (!s.plotted) {
    s.plotted = true; s.sig = sg;
    s.wrap.classList.add('ready');
    if (canAnimate(traces)) {
      gd.style.visibility = 'hidden';
      await P.newPlot(gd, traces, layout, CFG);
      const r = yRanges(gd);
      await P.react(gd, flatten(traces, r), fixRanges(layout, r), CFG);
      gd.style.visibility = '';
      if (d.wipe) wipe(gd);
      s.wrap.classList.add('beam');
      await new Promise((res) => requestAnimationFrame(() => requestAnimationFrame(res)));
      const L2 = fixRanges(layout, r); L2.transition = { duration: 1400, easing: 'cubic-in-out' };
      P.react(gd, traces, L2, CFG);
      setTimeout(() => { if (s.drawn === d) P.react(gd, traces, layout, CFG); }, 1600);
    } else {
      await P.newPlot(gd, traces, layout, CFG);
      wipe(gd); s.wrap.classList.add('beam');
    }
    return;
  }
  if (sg === s.sig && canAnimate(traces)) {
    const L = Object.assign({}, layout, { transition: { duration: 800, easing: 'cubic-in-out' } });
    s.wrap.classList.remove('pulse'); void s.wrap.offsetWidth; s.wrap.classList.add('pulse');
    await P.react(gd, traces, L, CFG);
    setTimeout(() => { if (s.drawn === d) P.react(gd, traces, layout, CFG); }, 900);
  } else {
    s.sig = sg;
    await P.react(gd, traces, layout, CFG);
    wipe(gd);
  }
}

export default function (component) {
  const { data, parentElement: root } = component;
  if (!data || !data.fig) return;
  let s = root.__wv;
  if (!s) {
    root.querySelectorAll('.wv-chart').forEach((n) => n.remove());
    s = root.__wv = { seen: false, plotted: false, pending: false, busy: Promise.resolve() };
    const wrap = document.createElement('div'); wrap.className = 'wv-chart';
    wrap.innerHTML = '<div class="wv-skel"><i></i><i></i><i></i><b></b></div><div class="wv-gd"></div>';
    root.appendChild(wrap); s.wrap = wrap; s.gd = wrap.querySelector('.wv-gd');
    s.queue = () => {
      if (s.pending) return; s.pending = true;
      s.busy = s.busy.then(() => { s.pending = false; return draw(s); })
        .catch((e) => { s.pending = false; console.warn('[wavelet chart]', e); s.wrap.classList.add('failed'); });
    };
    s.io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting)) { s.seen = true; s.io.disconnect(); s.queue(); }
    }, { threshold: 0.15 });
    s.io.observe(wrap);
    s.ro = new ResizeObserver(() => { if (s.plotted && window.Plotly && s.gd.offsetWidth) { try { window.Plotly.Plots.resize(s.gd); } catch (e) {} } });
    s.ro.observe(wrap);
  }
  s.data = data;
  s.wrap.style.minHeight = data.h + 'px';
  s.wrap.setAttribute('role', 'figure');
  s.wrap.setAttribute('aria-label', data.title || 'Chart');
  if (s.seen) s.queue();
  return () => {
    try { s.io.disconnect(); s.ro.disconnect(); if (window.Plotly) window.Plotly.purge(s.gd); } catch (e) {}
    delete root.__wv;
  };
}
"""

# --------------------------------------------------------------------------- count-up stat cards
STATS_JS = r"""
const ease = (p) => (p >= 1 ? 1 : 1 - Math.pow(2, -10 * p));
const CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#%$+';
function fmt(v, it) {
  const d = it.dec || 0;
  const sign = v < 0 ? '-' : (it.sign && v > 0 ? '+' : '');
  const n = Math.abs(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  return sign + (it.pre || '') + n + (it.suf || '');
}
function esc(s) { return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])); }
function scramble(el, to) {
  const from = el.textContent, L = Math.max(from.length, to.length), t0 = performance.now();
  const run = (t) => {
    const p = Math.min(1, (t - t0) / 650); let out = '';
    for (let i = 0; i < L; i++) {
      const lock = i / L < p * 1.15;
      out += lock ? (to[i] || '') : (to[i] === ' ' ? ' ' : CH[(Math.random() * CH.length) | 0]);
    }
    el.textContent = out;
    if (p < 1) requestAnimationFrame(run); else el.textContent = to;
  };
  requestAnimationFrame(run);
}
function build(s) {
  const items = s.data.items;
  s.el.style.setProperty('--cols', s.data.cols || items.length);
  s.el.innerHTML = items.map((it, i) =>
    `<div class="st-card tone-${it.tone || 'white'} wv-tilt" style="--i:${i}" title="${esc(it.note || '')}" role="group">
       <div class="st-top"><span class="st-chip">${esc(it.label)}</span><span class="st-arrow">&#8599;</span></div>
       <div class="st-val"><span class="v">${it.text !== undefined ? '' : fmt(0, it)}</span></div>
       <div class="st-bot"><span class="st-delta"></span><span class="st-note">${esc(it.sub || '')}</span></div>
     </div>`).join('');
  s.vals = {};
}
function run(s) {
  const items = s.data.items, cards = s.el.querySelectorAll('.st-card');
  items.forEach((it, i) => {
    const c = cards[i]; if (!c) return;
    const v = c.querySelector('.v'), dl = c.querySelector('.st-delta'), nt = c.querySelector('.st-note');
    const finalTxt = it.text !== undefined ? String(it.text) : fmt(Number(it.value), it);
    c.setAttribute('aria-label', `${it.label}: ${finalTxt}${it.delta ? ', change ' + it.delta : ''}`);
    if (nt.textContent !== (it.sub || '')) nt.textContent = it.sub || '';
    const dtxt = it.delta || '';
    if (dl.textContent !== dtxt) {
      dl.textContent = dtxt;
      dl.className = 'st-delta' + (dtxt ? ' on ' + (it.good === true ? 'good' : it.good === false ? 'bad' : 'flat') : '');
      if (dtxt) { dl.classList.remove('pop'); void dl.offsetWidth; dl.classList.add('pop'); }
    }
    if (it.text !== undefined) {
      if (s.vals[i] !== it.text) { scramble(v, String(it.text)); s.vals[i] = it.text; }
      return;
    }
    const from = s.vals[i] === undefined ? 0 : s.vals[i], to = Number(it.value);
    if (from === to) { v.textContent = fmt(to, it); return; }
    s.vals[i] = to;
    if (s.vals[i] !== undefined && from !== 0) { c.classList.remove('bump'); void c.offsetWidth; c.classList.add('bump'); }
    const t0 = performance.now(), dur = from === 0 ? 1500 : 900, tok = (v.__tok = (v.__tok || 0) + 1);
    c.classList.add('counting');
    const tick = (t) => {
      if (v.__tok !== tok) return;
      const p = Math.min(1, (t - t0) / dur);
      v.textContent = fmt(from + (to - from) * ease(p), it);
      if (p > 0.7) c.classList.remove('counting');
      if (p < 1) requestAnimationFrame(tick); else v.textContent = fmt(to, it);
    };
    requestAnimationFrame(tick);
  });
}
export default function (component) {
  const { data, parentElement: root } = component;
  if (!data || !Array.isArray(data.items)) return;
  let s = root.__wv;
  if (!s) {
    root.querySelectorAll('.wv-stats').forEach((n) => n.remove());
    s = root.__wv = { seen: false };
    s.el = document.createElement('div'); s.el.className = 'wv-stats wv-noreveal'; root.appendChild(s.el);
    s.io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting)) { s.seen = true; s.io.disconnect(); s.el.classList.add('in'); run(s); }
    }, { threshold: 0.2 });
    s.io.observe(s.el);
  }
  const shape = JSON.stringify(data.items.map((it) => [it.label, it.tone, it.text === undefined]));
  s.data = data;
  if (shape !== s.shape) { s.shape = shape; build(s); }
  if (s.seen) run(s);
  return () => { try { s.io.disconnect(); } catch (e) {} delete root.__wv; };
}
"""

# --------------------------------------------------------------------------- HTML blocks with nav / pick buttons
HTML_JS = r"""
export default function (component) {
  const { data, parentElement: root, setTriggerValue } = component;
  if (!data || typeof data.html !== 'string') return;
  let s = root.__wv;
  if (!s) {
    root.querySelectorAll('.wv-host').forEach((n) => n.remove());
    s = root.__wv = {};
    s.el = document.createElement('div'); s.el.className = 'wv-host'; root.appendChild(s.el);
    s.el.addEventListener('click', (e) => {
      const n = e.target.closest('[data-nav]');
      if (n) { e.preventDefault(); s.set('nav', n.dataset.nav); return; }
      const p = e.target.closest('[data-pick]');
      if (p) { e.preventDefault(); s.set('pick', p.dataset.pick); }
    });
  }
  s.set = setTriggerValue;
  if (s.html !== data.html) { s.html = data.html; s.el.innerHTML = data.html; }
  s.el.querySelectorAll('[data-pick]').forEach((n) => n.classList.toggle('active', n.dataset.pick === data.active));
}
"""
