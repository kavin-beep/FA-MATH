// HTML block with [data-nav] buttons (switch page) and [data-pick] buttons (call back into Python).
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
  if (s.html !== data.html) {
    // same block with new numbers in it (a slider moved): patch attributes and text, keep everything else as it is
    const next = document.createElement('div'); next.innerHTML = data.html;
    const a = [...s.el.querySelectorAll('[data-live]')], b = [...next.querySelectorAll('[data-live]')];
    const bare = (h) => h.replace(/<(\w+)[^>]*data-live[^>]*>[^<]*<\/\1>/g, '');
    if (s.html && a.length && a.length === b.length && bare(s.html) === bare(data.html)) {
      a.forEach((n, i) => { const m = b[i]; if (n.tagName.toLowerCase() === 'path') n.setAttribute('d', m.getAttribute('d')); else n.textContent = m.textContent; });
    } else s.el.innerHTML = data.html;
    s.html = data.html;
  }
  s.el.querySelectorAll('[data-pick]').forEach((n) => { const on = n.dataset.pick === data.active; n.classList.toggle('active', on); n.setAttribute('aria-pressed', on ? 'true' : 'false'); });
}
