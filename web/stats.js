// Stat cells: the number counts up when the row comes into view. Later changes tween from the old value.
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
    `<div class="st-card tone-${it.tone || 'white'}" title="${esc(it.note || '')}" role="group">
       <div class="st-val"><span class="v">${it.text !== undefined ? '' : fmt(0, it)}</span></div>
       <div class="st-top"><span class="st-chip">${esc(it.label)}</span></div>
       <div class="st-bot"><span class="st-delta"></span><span class="st-note">${esc(it.sub || '')}</span></div>
     </div>`).join('');
  s.vals = {};
}
function run(s) {
  const items = s.data.items, cards = s.el.querySelectorAll('.st-card');
  items.forEach((it, i) => {
    const c = cards[i]; if (!c || !s.on) return;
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
    s = root.__wv = { key: data.key || 'stats' };
    s.el = document.createElement('div'); s.el.className = 'wv-stats'; root.appendChild(s.el);
    s.io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { s.io.disconnect(); s.on = true; run(s); } }, { threshold: 0.2 }); s.io.observe(s.el);
  }
  const shape = JSON.stringify(data.items.map((it) => [it.label, it.tone, it.text === undefined]));
  s.data = data;
  if (shape !== s.shape) { s.shape = shape; build(s); }
  run(s);
  return () => { s.io.disconnect(); delete root.__wv; };
}
