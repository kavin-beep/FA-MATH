// Plotly renderer. On first view a marker rides along the data and uncovers the plot; later changes morph from the old
// shape to the new one.
const G = (window.__wvPlotly = window.__wvPlotly || {});
function loadPlotly(ver) {
  if (window.Plotly) return Promise.resolve(window.Plotly);
  if (G.p) return G.p;
  const urls = ['https://cdn.jsdelivr.net/npm/plotly.js-dist-min@' + ver + '/plotly.min.js', // the smaller download of the two
                'https://cdn.plot.ly/plotly-' + ver + '.min.js'];
  G.p = new Promise((res, rej) => {
    let i = 0, open = 0;
    const next = () => {
      if (G.lib || i >= urls.length) return;
      const s = document.createElement('script'); s.src = urls[i++]; s.async = true; open++;
      const wait = setTimeout(next, 8000); // an address that hangs must not leave the charts blank: try the next one as well
      const failed = () => { clearTimeout(wait); open--; if (i < urls.length) next(); else if (!open && !G.lib) { G.p = null; rej(new Error('Plotly could not be loaded')); } };
      s.onload = () => {
        if (G.lib) { window.Plotly = G.lib; return; } // the slower copy arrived later: keep the one in use
        if (!window.Plotly) { failed(); return; }
        clearTimeout(wait); G.lib = window.Plotly; res(G.lib);
      };
      s.onerror = () => { s.remove(); failed(); };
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
function wipe(el) { el.classList.remove('wv-wipe'); void el.offsetWidth; el.classList.add('wv-wipe'); }
const CFG = { displaylogo: false, responsive: true, displayModeBar: 'hover',
  modeBarButtonsToRemove: ['lasso2d', 'select2d', 'autoScale2d', 'toggleSpikelines', 'hoverCompareCartesian', 'hoverClosestCartesian'] };

/** What the marker needs: the plot frame, the height of the data at any x, and a clip that follows it. */
function tracer(gd) {
  let lines = null;
  const build = () => {
    const fl = gd._fullLayout, out = [];
    gd._fullData.forEach((t) => {
      if (t.visible !== true) return;
      const xa = fl['xaxis' + (t.xaxis || 'x').slice(1)], ya = fl['yaxis' + (t.yaxis || 'y').slice(1)], X = t.x, Y = t.type === 'candlestick' ? t.close : t.y;
      if (!xa || !ya || !X || !Y || Y.length < 3) return;
      const pts = []; for (let i = 0; i < Y.length; i++) { if (Y[i] === null || Y[i] === undefined || Number.isNaN(Y[i])) continue; const px = xa._offset + xa.c2p(xa.d2c(X[i])), py = ya._offset + ya.c2p(ya.d2c(Y[i])); if (Number.isFinite(px) && Number.isFinite(py)) pts.push([px, py]); }
      if (pts.length < 3) return; if (t.mode === 'markers') pts.sort((a, b) => a[0] - b[0]);
      out.push({ pts, w: pts.length * (t.type === 'bar' ? 0.5 : 1) });
    });
    lines = out.sort((a, b) => b.w - a.w);
  };
  return {
    frame() { build(); const s = gd._fullLayout._size; return { l: s.l, r: s.l + s.w, t: s.t, b: s.t + s.h, w: gd.offsetWidth }; },
    at(x) {
      if (!lines) build();
      for (const { pts } of lines) {
        if (x < pts[0][0] - 2 || x > pts[pts.length - 1][0] + 2) continue;
        let a = 0, b = pts.length - 1; while (b - a > 1) { const m = (a + b) >> 1; if (pts[m][0] < x) a = m; else b = m; } return pts[b][1];
      }
      return null;
    },
    clip(x) { const n = gd.querySelector('.svg-container'); if (!n) return; if (x === null) { n.style.clipPath = ''; n.style.webkitClipPath = ''; lines = null; } else n.style.clipPath = `inset(-20px calc(100% - ${Math.max(0, x).toFixed(1)}px) -20px -20px)`; },
  };
}

function sweep(s, tr) {
  const bar = s.wrap.querySelector('.sweep'); if (document.documentElement.hasAttribute('data-wv-calm')) return;
  const F = tr.frame(), dur = 1500; let t0 = 0, y = (F.t + F.b) / 2; tr.clip(F.l); bar.style.cssText = `display:block;top:${F.t}px;height:${F.b - F.t}px`;
  const run = (t) => {
    if (!s.wrap.isConnected) return; if (!t0) t0 = t; const p = Math.min(1, (t - t0) / dur), e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2, x = F.l + (F.r - F.l) * e, v = tr.at(x);
    if (v !== null) y += (v - y) * 0.45; tr.clip(p < 1 ? x : null); bar.style.transform = `translateX(${x.toFixed(1)}px)`; bar.firstChild.style.transform = `translate(-50%, ${(y - F.t).toFixed(1)}px)`;
    if (p < 1) requestAnimationFrame(run); else { bar.classList.add('done'); setTimeout(() => { bar.style.display = 'none'; bar.classList.remove('done'); }, 450); }
  };
  requestAnimationFrame(run);
}

/** Phones: charts side by side are stacked, long titles wrap, the legend gets its own rows under the title, and the axis shows fewer dates. */
function narrow(layout, traces, width) {
  if (!width || width >= 520) return;
  const X = layout.xaxis, X2 = layout.xaxis2, Y = layout.yaxis, Y2 = layout.yaxis2;
  if (X && X2 && Y && Y2 && X.domain && X2.domain && X2.domain[0] >= X.domain[1]) {  // two charts side by side: one above the other instead
    X.domain = [0, 1]; X2.domain = [0, 1]; Y.domain = [0.6, 1]; Y2.domain = [0, 0.4]; layout.height = Math.round((layout.height || 400) * 1.7);
    (layout.annotations || []).filter((a) => a.yref === 'paper' && a.y >= 0.98).forEach((a, i) => Object.assign(a, { x: 0, xanchor: 'left', y: i ? 0.4 : 1 }));
  }
  const t = (layout.title && layout.title.text) || '', rows = ['']; t.split(' ').forEach((w) => { if ((rows[rows.length - 1] + ' ' + w).length > 32) rows.push(w); else rows[rows.length - 1] = (rows[rows.length - 1] + ' ' + w).trim(); });
  const keys = layout.showlegend === false ? 0 : traces.filter((q) => q.name && q.showlegend !== false).length, m = layout.margin || (layout.margin = {}), old = m.t || 0;
  if (t) { layout.title.text = rows.join('<br>'); layout.title.font = Object.assign({}, layout.title.font, { size: 14 }); layout.title.pad = { t: (rows.length - 1) * 10 }; }  // plotly centres several lines on the first one
  m.t = Math.max(old, (t ? 20 + rows.length * 19 : 12) + (keys > 1 ? keys : 1) * 21 + 8); layout.height += m.t - old;
  const d = (traces.find((q) => Array.isArray(q.x) && typeof q.x[0] === 'string') || { x: [] }).x, days = d.length ? (new Date(d[d.length - 1]) - new Date(d[0])) / 864e5 : 0;
  Object.keys(layout).forEach((k) => { if (/^xaxis\d*$/.test(k)) Object.assign(layout[k], { nticks: 4 }, days > 0 && days < 6 ? { tickformat: '%H:%M<br>%-d %b', tickangle: 0 } : {}); });
}

async function draw(s) {
  const d = s.data;
  if (d === s.drawn) return;
  s.drawn = d;
  const P = await loadPlotly(d.ver);
  const fig = JSON.parse(d.fig);
  const traces = (fig.data || []).map(decodeTrace);
  const layout = fig.layout || {};
  layout.height = d.h; layout.autosize = true;
  const gd = s.gd, sg = sig(traces); narrow(layout, traces, gd.offsetWidth); s.wrap.style.minHeight = layout.height + 'px';
  if (!s.plotted) {
    s.plotted = true; s.sig = sg;
    s.wrap.classList.add('ready');
    await P.newPlot(gd, traces, layout, CFG);
    sweep(s, tracer(gd));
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
    wrap.innerHTML = '<div class="wv-skel"><i></i><i></i><i></i><b></b></div><div class="wv-gd"></div><div class="sweep" aria-hidden="true"><i></i></div>';
    root.appendChild(wrap); s.wrap = wrap; s.gd = wrap.querySelector('.wv-gd');
    s.queue = () => {
      if (s.pending) return; s.pending = true;
      s.busy = s.busy.then(() => { s.pending = false; return draw(s); })
        .catch((e) => { s.pending = false; console.warn('[chart]', e); s.wrap.classList.add('failed'); });
    };
    s.io = new IntersectionObserver((es) => {
      if (es.some((e) => e.isIntersecting)) { s.seen = true; s.io.disconnect(); s.queue(); setTimeout(() => { if (!s.plotted) s.wrap.classList.add('slow'); }, 1500); }
    }, { threshold: 0.15 });
    s.io.observe(wrap);
    if (!G.p && !window.Plotly) setTimeout(() => loadPlotly(data.ver).catch(() => {}), 900); // fetched ahead, so the first chart is ready when it scrolls into view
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
