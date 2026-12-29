// ============================================================================
// The five machines. Each one is a small model of an idea in the app, drawn from the numbers on the page:
//   sim    three feeders (cycle, trend, shocks) press a price into candles     cmp    the same price path as two towers
//   real   164 months of Bitcoin as a city                                     prep   a scanner repairing missing hours
//   maths  rows of columns that change between the four ideas
// A machine returns {frame(dt, t), state(s), zones(), down, move, up, tap, mode, focus}.
// ============================================================================
const MACHINES = {
  // ------------------------------------------------------------------------------------------------ simulator
  sim(iso, env) {
    const S = { pattern: 'Sine wave', amp: 5, freq: 3, noise: 2, drift: 0.2, candles: [], curve: [] }, L = {}, N = 13, X0 = -11.4, rnd = seeded(7);
    const val = (k) => (L[k] !== undefined ? L[k] : S[k]), hop = Array.from({ length: 11 }, () => ({ p: rnd() * 6, k: 0.5 + rnd(), v: 1.6 + rnd() * 1.5 }));
    let a = 0, d = 0, n = 0, f = 3, belt = 0, roll = 0, rollV = 0, hist = 0, held = null;
    const walk = Array.from({ length: 200 }, () => 0); walk.forEach((_, i) => { walk[i] = i ? clamp(walk[i - 1] * 0.92 + (rnd() - 0.5) * 0.9, -1, 1) : 0; });
    const lim = { amp: [0, 30, 0.5], drift: [-1, 1, 0.05], noise: [0, 10, 0.1] };
    const set = (k, v) => { const [lo, hi, st] = lim[k]; L[k] = clamp(Math.round(v / st) * st, lo, hi); };
    const step = (k, s) => { set(k, val(k) + s * { amp: 1, drift: 0.1, noise: 0.5 }[k]); env.send({ [k]: +L[k].toFixed(2) }); };
    const row = (label, k, txt) => `<span>${label}</span><button type="button" data-step="${k},-1" aria-label="Lower ${label.toLowerCase()}">&minus;</button><b>${txt}</b><button type="button" data-step="${k},1" aria-label="Raise ${label.toLowerCase()}">+</button>`;
    const wave = (i, t) => { const u = i / N * Math.PI * 2 * Math.min(f, 8) * 0.5 - t * 1.9; if (S.pattern === 'Cosine wave') return Math.cos(u); if (S.pattern === 'Random noise') return walk[(i + Math.floor(t * 3)) % 200]; return S.pattern[0] === 'C' ? (Math.sin(u) + 0.35 * Math.cos(3 * u)) / 1.35 : Math.sin(u); };
    return {
      view(w, h) { iso.zoom = Math.max(21, Math.min(w / 26, h / 14.2)); iso.target = w < 640 ? [0.6, 1.2, 0.6] : [1.6, 1.75, 0]; },
      state(s) { Object.assign(S, s); ['amp', 'drift', 'noise'].forEach((k) => { if (s[k] !== undefined && L[k] !== undefined && held !== k && !(k in ((window.__wv || {}).wait || {}))) delete L[k]; }); },
      zones: () => [{ id: 'amp', min: [X0, 0, -4.3], max: [-2.1, 3.4, -1.9] }, { id: 'drift', min: [X0, 0, -1.2], max: [-2.1, 2.6, 1.2] }, { id: 'noise', min: [X0, 0, 1.9], max: [-2.1, 2.6, 4.3] }],
      hint: { amp: 'Drag up or down: amplitude', drift: 'Drag up or down: trend', noise: 'Drag for stronger shocks, click to re-roll' },
      down(z) { held = z; this.v0 = val(z); }, move(z, dx, dy) { set(z, this.v0 - dy * { amp: 0.09, drift: 0.006, noise: 0.03 }[z]); }, up(z) { held = null; env.send({ [z]: +val(z).toFixed(2) }); },
      tap(z) { held = null; if (z === 'noise') { rollV = 15; env.send({ seed: Math.floor(Math.random() * 10000) }); return 'New random shocks'; } return this.hint[z]; },
      step(k, s) { step(k, +s); },
      frame(dt, t, hot) {
        a = damp(a, val('amp'), 7, dt); d = damp(d, val('drift'), 7, dt); n = damp(n, val('noise'), 7, dt); f = damp(f, S.freq, 6, dt); belt += dt * 0.95; hist += dt * 5;
        roll += (rollV + n * 0.12) * dt; rollV = damp(rollV, 0, 1.6, dt);
        const lane = (z, k) => iso.box({ x: -6.75, y: 0, z, w: 9.3, h: 0.35, d: 2.3, line: hot === k ? C.blue : C.ink, lw: hot === k ? 2.4 : 1.3 });
        iso.floor(-18, 22, -14, 14, 2);
        // cycle: pistons
        lane(-3.1, 'amp'); for (let i = 0; i < N; i++) iso.box({ x: X0 + 0.55 + i * 0.7, y: 0.35, z: -3.1, w: 0.46, h: 0.3 + (1 + wave(i, t)) * (0.02 + a / 30 * 1.75), d: 1.5, side: C.blue, front: C.blue2 });
        // trend: a plank that tilts
        lane(0, 'drift'); const q = quat(0, 0, 1, d * 0.24), at = (u, h) => { const v = qrot(q, [u, h, 0]); return [-6.75 + v[0], 1.45 + v[1], v[2]]; };
        iso.box({ x: -6.75, y: 0.35, z: 0, w: 0.5, h: 1.1, d: 1.1, top: C.ink, side: C.ink, front: C.ink }); const p0 = at(0, 0); iso.box({ x: p0[0], y: p0[1], z: 0, w: 8.8, h: 0.18, d: 1.5, q });
        for (let i = 0; i < 4; i++) { const u = ((i / 4 + t * 0.09) % 1) * 8 - 4, c = at(u, 0.18), e = clamp(Math.min(u + 4, 4 - u) * 2.5, 0, 1); iso.box({ x: c[0], y: c[1], z: 0, w: 0.62, h: 0.62 * e, d: 0.62, q, top: C.white, side: C.ink2, front: C.ink }); }
        // shocks: cubes that jump, and a die
        lane(3.1, 'noise'); hop.forEach((o, i) => { const c = t * o.v + o.p, j = Math.floor(c), u = c - j, r = Math.abs(Math.sin(j * 12.9898 + i * 78.233) * 43758.5453) % 1; iso.box({ x: X0 + 0.6 + (i % 6) * 0.95, y: 0.35 + 4 * u * (1 - u) * r * (0.08 + n * 0.19), z: 3.1 + (i > 5 ? 0.5 : -0.5) + (r - 0.5) * 0.2, w: 0.42, h: 0.42, d: 0.42, top: C.white, side: C.orange, front: C.orange2 }); });
        const sz = 1.35, jy = 0.35 + sz * 0.62 + Math.abs(Math.sin(roll * 1.7)) * Math.min(1, rollV / 8) * 1.8, tilt = Math.min(1, rollV / 6), dq = qmul(quat(0.4, 1, 0.3, roll * 1.3), quat(1, 0, 0.4, roll * tilt)), cc = [-4.05, jy - (1 - tilt) * sz * 0.12, 3.1];
        const off = (v) => { const r = qrot(dq, v); return [cc[0] + r[0], cc[1] + r[1], cc[2] + r[2]]; }, bs = off([0, -sz / 2, 0]); iso.box({ x: bs[0], y: bs[1], z: bs[2], w: sz, h: sz, d: sz, q: dq, front: C.white });
        const pip = (v, s) => { const p = off(v); iso.box({ x: p[0], y: p[1], z: p[2], w: s[0], h: s[1], d: s[2], q: dq, top: C.ink, side: C.ink, front: C.ink, lw: 0, s: false }); }, k = 0.24, h = sz / 2, g = 0.36;
        pip([0, h, 0], [k, 0.02, k]); [[-g, -g], [g, g], [0, 0]].forEach(([u, v]) => { pip([h, u - k / 2, v], [0.02, k, k]); pip([-h, u - k / 2, v], [0.02, k, k]); }); [[-g, -g], [g, g]].forEach(([u, v]) => { pip([u, v - k / 2, h], [k, k, 0.02]); pip([u, v - k / 2, -h], [k, k, 0.02]); });
        // the press
        iso.box({ x: 0, y: 0, z: 0, w: 4.2, h: 3.5, d: 9, lw: 1.7 }); iso.box({ x: 0, y: 3.5, z: 0, w: 3.1, h: 0.05, d: 4.6, top: C.ink, side: C.ink, s: false });
        for (let i = 0; i < 11; i++) { const v = Math.round((wave(i * 1.15, t * 0.7) * 0.5 + 0.5) * 6); iso.box({ x: -1.1 + (6 - v) * 0.36, y: 3.55, z: 1.9 - i * 0.38, w: 0.32, h: 0.05, d: 0.32, top: i === 5 ? C.blue : C.white, side: C.white, lw: 0, s: false }); }
        const cu = S.curve, cols = 13, rows = 9; for (let i = 0; i < cols; i++) { const v = cu.length ? cu[(Math.floor(hist) + i) % cu.length] : 0.5, lit = Math.round(v * (rows - 1)); for (let r = 0; r < rows; r++) iso.box({ x: -1.72 + i * 0.287, y: 0.45 + r * 0.3, z: 4.5, w: 0.21, h: 0.21, d: 0.03, front: r === lit ? C.blue : r < lit ? C.blueT : C.g2, side: C.g2, top: C.g2, lw: 0, s: false }); }
        iso.box({ x: 2.1, y: 0, z: 0, w: 0.05, h: 2.75, d: 2.9, top: C.ink, side: C.ink, front: C.ink, s: false }); for (let i = 0; i < 4; i++) iso.box({ x: 2.13, y: 0.8, z: -1.02 + i * 0.68, w: 0.03, h: 1.7 + 0.12 * Math.sin(t * 3 + i), d: 0.58, side: C.g2, top: C.g2, lw: 1, s: false });
        [[C.blue, a > 0.05], [C.ink, Math.abs(d) > 0.01], [C.orange, n > 0.05]].forEach(([c, on], i) => iso.box({ x: 2.1, y: 2.98, z: 0.62 - i * 0.62, w: 0.06, h: 0.32, d: 0.36, side: on ? c : C.white, top: C.white, lw: 1, s: false }));
        // the belt of candles
        iso.box({ x: 9.3, y: 0, z: 0, w: 14.4, h: 0.75, d: 2.3 }); const G = 1.3, fr = belt % G, base = Math.floor(belt / G); for (let i = 0; i < 12; i++) iso.box({ x: 2.7 + i * G * 0.93 + fr * 0.93, y: 0.27, z: 1.16, w: 0.2, h: 0.2, d: 0.02, front: C.ink, side: C.ink, top: C.ink, lw: 0, s: false });
        const cs = S.candles, top = cs.reduce((m, c) => Math.max(m, c[1]), 1), sc = Math.min(0.1, 4.6 / top);
        if (cs.length) for (let i = 0; i < 12; i++) { const x = 1.6 + i * G + fr, c = cs[(((base - i) % cs.length) + cs.length) % cs.length], up = c[3] >= c[0], lo = Math.min(c[0], c[3]) * sc, bh = Math.max(0.07, Math.abs(c[3] - c[0]) * sc), al = clamp((16.4 - x) / 2.4, 0, 1), y = 0.95;
          iso.box({ x, y: 0.75, z: 0, w: 0.07, h: 0.2 + c[1] * sc, d: 0.07, top: C.ink, side: C.ink, front: C.ink, lw: 0, a: al }); iso.box({ x, y: y + lo, z: 0, w: 0.74, h: bh, d: 0.74, side: up ? C.blue : C.orange, front: up ? C.blue2 : C.orange2, a: al }); }
        env.chip('amp', row('Amplitude A', 'amp', val('amp').toFixed(1)), [X0 + 4.6, 3.9, -3.1], hot === 'amp'); env.chip('drift', row('Drift &mu;', 'drift', (val('drift') > 0 ? '+' : '') + val('drift').toFixed(2)), [X0 + 0.2, 3.1, 0], hot === 'drift'); env.chip('noise', row('Noise &sigma;', 'noise', val('noise').toFixed(1)), [X0 + 1, 3.3, 3.1], hot === 'noise');
      },
    };
  },

  // ------------------------------------------------------------------------------------------------ compare
  cmp(iso, env) {
    const S = { calm: [], wild: [], calmVol: 0, wildVol: 0 }, N = 30, T = [{ k: 'calm', p: -1, kick: 0, v: 0 }, { k: 'wild', p: 1, kick: 0, v: 0 }]; let run = 0, D = 4.6;
    const at = (arr, i) => { const n = arr.length; if (!n) return 0; const u = ((i % n) + n) % n, j = Math.floor(u); return lerp(arr[j], arr[(j + 1) % n], u - j); };
    return {
      view(w, h) { D = w < 640 ? 2.9 : 4.9; iso.zoom = Math.max(20, Math.min(w / (w < 640 ? 13 : 23), h / 13.4)); iso.target = [0, 4.1, 0]; },
      state(s) { Object.assign(S, s); }, zones: () => T.map((o) => ({ id: o.k, min: [o.p * D - 2.6, 0, -o.p * D - 2.6], max: [o.p * D + 2.6, 9, -o.p * D + 2.6] })), hint: { calm: 'Click to push it', wild: 'Click to push it' },
      tap(z) { const o = T.find((q) => q.k === z); o.v += 9; return z === 'calm' ? 'The calm coin settles straight away' : 'The wild coin hardly notices: it was already moving'; },
      frame(dt, t, hot) {
        run += dt * 5; iso.floor(-16, 16, -16, 16, 2);
        T.forEach((o) => { o.v += (-o.kick * 60 - o.v * 3.2) * dt; o.kick += o.v * dt; const wild = o.k === 'wild', cx = o.p * D, cz = -o.p * D, col = wild ? C.orange : C.blue, col2 = wild ? C.orange2 : C.blue2, on = hot === o.k;
          iso.box({ x: cx, y: 0, z: cz, w: 5, h: 0.5, d: 5, line: on ? col : C.ink, lw: on ? 2.4 : 1.6 }); iso.box({ x: cx, y: 0.5, z: cz, w: 3.4, h: 0.16, d: 3.4, top: C.ink, side: C.ink, front: C.ink });
          for (let i = 0; i < N; i++) { const u = i / N, dev = clamp(at(S[o.k], run + i * 2.2), -46, 46) * 0.052 * smooth(Math.min(1, i / 4)) + o.kick * Math.sin(u * 5 - 0.4) * u, sh = dev * 0.707, band = (i + Math.floor(run / 2.2)) % 5 === 0; iso.box({ x: cx + sh, y: 0.66 + i * 0.27, z: cz - sh, w: 2.2, h: 0.27, d: 2.2, top: C.white, side: band ? col : C.white, front: band ? col2 : C.g1, lw: 1.1 }); }
          iso.seg([cx, 0.66, cz], [cx, 9.4, cz], C.g3, 1, 6, 1, -0.02);
          env.chip(o.k, `<span>${wild ? 'Volatile coin' : 'Stable coin'}</span><b>${S[o.k + 'Vol'].toFixed(2)}%</b>`, [cx, 9.7, cz], on, 0.5); });
      },
    };
  },

  // ------------------------------------------------------------------------------------------------ real data
  real(iso, env, el) {
    const S = { months: [] }, MN = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'], G = 1.12, up = []; let max = 1, cut = 1, foc = -1, hov = -1, spin = 0, yaw = Math.PI / 4, small = false;
    const pos = (i) => [((i % 12) - 5.5) * G, (6.5 - Math.floor(i / 12)) * G], H = (i) => 0.08 + S.months[i][0] / max * 6.4;
    return {
      view(w, h) { small = w < 640; iso.zoom = Math.max(17, Math.min(w / (small ? 19 : 22), h / 18.6)); iso.target = [0, 3.3, 0]; },
      state(s) { if (!s.months) return; S.months = s.months; max = Math.max(...s.months.map((m) => m[0])); const v = s.months.map((m) => m[1]).sort((a, b) => a - b); cut = v[Math.floor(v.length * 0.75)]; },
      zones: () => S.months.map((_, i) => { const [x, z] = pos(i); return { id: i, min: [x - 0.5, 0, z - 0.5], max: [x + 0.5, H(i) + 0.1, z + 0.5] }; }), hint: {}, free: true,
      hover(z) { hov = z === null ? -1 : z; }, focus(i) { foc = +i; }, down() { this.y0 = yaw; spin = 0; }, move(z, dx) { spin = (this.y0 + dx * 0.006 - yaw) * 8; yaw = this.y0 + dx * 0.006; }, tap(z) { if (z !== null) foc = z; return ''; },
      frame(dt, t, hot, dragging) {
        if (!dragging) { yaw += spin * dt; spin = damp(spin, 0, 2.2, dt); } iso.yaw = yaw; iso.basis(); iso.floor(-10, 10, -12, 12, 2); const m = S.months, sel = hov >= 0 ? hov : foc;
        m.forEach((q, i) => { up[i] = damp(up[i] || 0, i === sel ? 1 : 0, 12, dt); const [x, z] = pos(i), w = q[1] > cut, on = i === sel; iso.box({ x, y: up[i] * 0.25, z, w: 0.86, h: H(i) * env.grow(i / m.length * 0.7), d: 0.86, top: on ? C.blue : C.white, side: on ? C.blue : w ? C.orange : C.white, front: on ? C.blue2 : w ? C.orange2 : C.g1, lw: on ? 1.8 : 1.1 }); });
        for (let y = 0; y < 14; y += small ? 13 : 3) { const right = Math.sin(yaw) * Math.cos(yaw) > 0; env.chip('y' + y, `<span>${2012 + y}</span>`, [(right ? -7.2 : 7.2) * G, 0, (6.5 - y) * G], false, right ? 1 : 0, 'plain'); }
        if (sel >= 0 && m[sel]) { const [x, z] = pos(sel); env.chip('m', `<span>${MN[sel % 12]} ${2012 + Math.floor(sel / 12)}</span><b>$${m[sel][0].toLocaleString('en-US')}</b><span>${m[sel][1].toFixed(1)}% daily moves</span>`, [x, H(sel) + 1.1, z], true, 0.5); } else env.chip('m', null);
      },
    };
  },

  // ------------------------------------------------------------------------------------------------ data prep
  prep(iso, env) {
    const S = { hours: [], method: '' }, P = 0.84; let g = -10.4, dir = 1, held = 0, lo = 0, hi = 1, ff = [], li = [], miss = 0, small = false; const k = [];
    const h = (v) => 0.25 + (v - lo) / (hi - lo || 1) * 2;
    return {
      view(w, hh) { small = w < 640; iso.zoom = Math.max(17, Math.min(w / (small ? 21 : 21.5), hh / 13.4)); iso.target = [0.4, 1.2, 0]; },
      state(s) {
        Object.assign(S, s); if (!s.hours) return; const H = s.hours, ok = H.filter((v) => v !== null); lo = Math.min(...ok); hi = Math.max(...ok); miss = H.length - ok.length; ff = []; li = [];
        H.forEach((v, i) => { ff[i] = v === null ? ff[i - 1] : v; if (v !== null) { li[i] = v; return; } let a = i, b = i; while (a > 0 && H[a] === null) a--; while (b < H.length - 1 && H[b] === null) b++; li[i] = lerp(H[a], H[b], (i - a) / (b - a || 1)); });
      },
      zones: () => [{ id: 'gate', min: [g - 0.8, 0, -4.8], max: [g + 0.8, 5, 4.8] }], hint: { gate: 'Drag the scanner along the belt' }, down() { this.g0 = g; }, tap: () => 'Drag the scanner along the belt',
      move(z, dx, dy) { g = clamp(this.g0 + (dx * 0.707 + dy * 0.707) / iso.zoom, -10.6, 10.6); held = 5; },
      frame(dt, t, hot, dragging) {
        if (!dragging) { held -= dt; if (held <= 0) { g += dir * dt * 2.1; if (Math.abs(g) > 10.4) { g = Math.sign(g) * 10.4; dir *= -1; held = 1.2; } } } iso.floor(-14, 14, -8, 8, 2);
        const drop = S.method[0] === 'D', fill = S.method[0] === 'F' ? ff : li; for (let d = 0; d < 3; d++) iso.box({ x: 0, y: 0, z: (d - 1) * 2.9, w: 20.8, h: 0.3, d: 2 });
        S.hours.forEach((v, i) => { const d = Math.floor(i / 24), x = ((i % 24) - 11.5) * P, z = (d - 1) * 2.9, done = x < g, near = Math.max(0, 1 - Math.abs(x - g) / 0.9); k[i] = damp(k[i] || 0, done ? 1 : 0, 9, dt);
          if (v !== null) { iso.box({ x, y: 0.3 + near * 0.35, z, w: 0.64, h: h(v) * env.grow(i / 72 * 0.6), d: 1.2, side: done ? C.blue : C.white, front: done ? C.blue2 : C.g1, line: done ? C.ink : C.g4, lw: 1.2 }); return; }
          const a = [x - 0.32, 0.31, z - 0.6], b = [x + 0.32, 0.31, z - 0.6], c = [x + 0.32, 0.31, z + 0.6], e = [x - 0.32, 0.31, z + 0.6], col = done && drop ? C.g3 : C.orange; [[a, b], [b, c], [c, e], [e, a]].forEach(([p, q]) => iso.seg(p, q, col, 1.8, 6)); if (done && drop) iso.seg(a, c, C.g3, 1.2);
          if (!drop && k[i] > 0.02) iso.box({ x, y: 0.3, z, w: 0.64, h: h(fill[i]) * k[i], d: 1.2, top: C.white, side: C.blue, front: C.blue, p: 1, lw: 1.2 }); });
        const on = hot === 'gate' || dragging, lc = on ? C.blue : C.ink, bk = { top: C.ink, side: C.ink, front: C.ink, line: lc, lw: on ? 2.4 : 1.2 }; [-4.7, 4.7].forEach((z) => iso.box({ x: g, y: 0, z, w: 0.55, h: 4.2, d: 0.55, ...bk })); iso.box({ x: g, y: 4.2, z: 0, w: 0.9, h: 0.6, d: 10, ...bk, top: on ? C.blue : C.white });
        for (let i = 0; i < 19; i++) { const z = -4.05 + i * 0.45; iso.seg([g, 4.2, z], [g, 0.3, z], C.blue, 1.4, 5 + 2 * Math.sin(t * 6 + i), 0.9); } iso.seg([g, 0.32, -4.1], [g, 0.32, 4.1], C.blue, 2.6);
        ['14 March', '15 March', '16 March'].forEach((n, d) => env.chip('d' + d, `<span>${n}</span>`, [10.9, -0.75, (d - 1) * 2.9], false, 0, 'plain'));
        env.chip('miss', `<span>${miss} hours with no data</span><b>${drop ? 'left out' : S.method[0] === 'F' ? 'last price repeated' : 'straight line drawn'}</b>`, [-1.4, small ? 7.4 : 5.9, 0], false, 0.5);
      },
    };
  },

  // ------------------------------------------------------------------------------------------------ the maths
  maths(iso, env) {
    const N = 32, P = 0.62, F = new Float32Array(N), B = new Float32Array(N), K = { amp: 1, freq: 2 }; let mode = 'cycle', eps = [], roll = 0, sweep = 0, phase = 0, small = false;
    const deal = () => { eps = Array.from({ length: N }, () => Math.sqrt(-2 * Math.log(1 - Math.random())) * Math.cos(6.2832 * Math.random())); }; deal();
    const names = { cycle: ['Sine', 'Cosine, a quarter-wave ahead'], trend: ['Rate per day', 'Running total'], shocks: ['Each shock', 'All shocks added up'], spread: ['Calm coin', 'Wild coin'] };
    const goal = (i) => {
      const u = i / (N - 1);
      if (mode === 'cycle') { const x = u * Math.PI * 2 * K.freq - phase; return [Math.sin(x) * 1.7 * K.amp, Math.cos(x) * 1.7 * K.amp]; }
      if (mode === 'trend') { const r = (j) => (0.55 + 0.75 * Math.sin(j / (N - 1) * Math.PI * K.freq)) * K.amp; if (i > sweep) return [r(i), 0]; let s = 0; for (let j = 0; j <= i; j++) s += r(j); return [r(i), s * 0.105]; }
      if (mode === 'shocks') { if (i > sweep) return [0, 0]; let s = 0; for (let j = 0; j <= i; j++) s += eps[j]; return [eps[i] * 0.8 * K.amp, s * 0.32 * K.amp]; }
      const x = (u - 0.5) * 7, g = (q) => Math.exp(-x * x / 2 / q / q) / q; return [g(0.55) * 1.9 - 0.02, g(1.7 * K.amp) * 1.9 - 0.02];
    };
    return {
      view(w, h) { small = w < 640; iso.zoom = Math.max(17, Math.min(w / (small ? 18 : 20), h / 13)); iso.target = [0, 1.9, 0]; }, state() {},
      mode(m) { if (m !== mode) { mode = m; sweep = 0; } }, zones: () => [{ id: 'cols', min: [-10.4, 0, -3.2], max: [10.4, 4.6, 3.2] }], hint: { cols: 'Drag up for size, sideways for speed. Click for new shocks.' },
      down() { this.k0 = { ...K }; }, move(z, dx, dy) { K.amp = clamp(this.k0.amp - dy * 0.006, 0.2, 1.5); K.freq = clamp(this.k0.freq + dx * 0.008, 0.5, 5); }, tap() { deal(); sweep = 0; return mode === 'shocks' ? 'New random shocks' : 'Drag up for size, sideways for speed'; },
      frame(dt, t, hot) {
        phase += dt * 1.1; sweep += dt * 13; roll += dt; if (sweep > N + 34) { sweep = 0; if (mode === 'shocks') deal(); } iso.floor(-14, 14, -8, 8, 2); const base = mode === 'spread' ? 0.3 : 2.35, line = hot ? C.blue : C.ink;
        [2.1, -2.1].forEach((z, r) => { iso.box({ x: 0, y: 0, z, w: N * P + 0.7, h: 0.3, d: 2, line, lw: hot ? 2.2 : 1.3 }); });
        for (let i = 0; i < N; i++) { const [f, b] = goal(i); F[i] = damp(F[i], f, 9, dt); B[i] = damp(B[i], b, 9, dt); const x = (i - (N - 1) / 2) * P, now = (mode === 'trend' || mode === 'shocks') && Math.abs(i - sweep) < 1;
          [[F[i], 2.1, mode === 'shocks' ? C.orange : C.blue, mode === 'shocks' ? C.orange2 : C.blue2], [B[i], -2.1, mode === 'spread' ? C.orange : C.white, mode === 'spread' ? C.orange2 : C.g1]].forEach(([v, z, c, c2], r) => { v = clamp(v, -2, 3.4); iso.box({ x, y: base + Math.min(0, v), z, w: 0.46, h: Math.abs(v) + 0.04, d: 1.2, top: now ? C.blue : C.white, side: now && r ? C.blueT : c, front: now && r ? C.blueT : c2, lw: 1.1 }); }); }
        if (mode !== 'spread') [2.1, -2.1].forEach((z) => iso.seg([-10, base, z + 0.62], [10, base, z + 0.62], C.g4, 1.1, 6));
        env.chip('a', `<span>${names[mode][0]}</span>`, [-10.5, 0.3, 2.1], false, small ? 0 : 1); env.chip('b', `<span>${names[mode][1]}</span>`, [-10.5, mode === 'spread' ? 2.4 : 5, -2.1], false, small ? 0 : 0.5);
      },
    };
  },
};

// Puts a machine into its panel: camera, dragging, hints and the labels that float beside the parts.
function mountMachine(el, link) {
  const cv = el.querySelector('canvas'), kind = el.dataset.machine, layer = el.querySelector('.chips'), hint = el.querySelector('.hint'), first = hint ? hint.textContent : '';
  let iso; try { iso = new Iso(cv); } catch (e) { console.warn('[machine]', e); el.classList.add('flat'); return null; }
  const chips = {}, used = new Set(); let shown = false, born = 0, hot = null, drag = null, px = 0.5, py = 0.5, yo = 0, say = 0;
  const env = {
    send: (o) => link.send(o), grow: (d) => outBack(clamp((born - 0.15 - d) / 0.7, 0, 1)),
    chip(id, html, p, on, ax = 0, cls = '') {
      let c = chips[id]; if (!html) { if (c) c.el.hidden = true; return; } if (!c) { c = chips[id] = { el: document.createElement('div') }; c.el.className = 'chip ' + cls; layer.appendChild(c.el); }
      if (c.html !== html) { const act = c.el.contains(document.activeElement) ? document.activeElement.dataset.step : null; c.el.innerHTML = c.html = html; c.w = 0; if (act) { const b = c.el.querySelector(`[data-step="${act}"]`); if (b) b.focus(); } }
      c.el.hidden = false; c.el.classList.toggle('on', !!on); if (!c.w || c.pw !== iso.w) { c.w = c.el.offsetWidth; c.h = c.el.offsetHeight; c.pw = iso.w; } const [x, y] = iso.project(p); c.x = clamp(x - c.w * ax, 10, Math.max(10, iso.w - c.w - 10)); c.y = clamp(y - c.h, 10, iso.h - c.h - 10); c.on = !!on; c.plain = cls === 'plain';
    },
  };
  // Labels never sit on each other: each takes the free spot nearest to its part. A label without room is left out.
  const outp = el.querySelector('.outp'), GAP = 8; let fixed = [], fixedAt = '';
  const place = () => {
    const key = iso.w + '|' + iso.h + (hint ? hint.textContent : ''); if (key !== fixedAt) { fixedAt = key; fixed = [outp, hint].filter((e) => e && e.offsetWidth).map((e) => ({ x: e.offsetLeft, y: e.offsetTop, w: e.offsetWidth, h: e.offsetHeight })); }
    const put = [...fixed], hit = (x, y, c) => put.some((r) => x < r.x + r.w + GAP && x + c.w + GAP > r.x && y < r.y + r.h + GAP && y + c.h + GAP > r.y), fits = (x, y, c) => x >= 8 && y >= 8 && x + c.w <= iso.w - 8 && y + c.h <= iso.h - 8;
    Object.values(chips).filter((c) => !c.el.hidden).sort((a, b) => a.plain - b.plain || b.on - a.on).forEach((c) => {
      let best = hit(c.x, c.y, c) ? null : [c.x, c.y];
      if (!best && !c.plain) { const xs = [c.x], ys = [c.y]; put.forEach((r) => { xs.push(r.x - c.w - GAP - 0.5, r.x + r.w + GAP + 0.5); ys.push(r.y - c.h - GAP - 0.5, r.y + r.h + GAP + 0.5); }); let d = 1e9; xs.forEach((x) => ys.forEach((y) => { const e = Math.hypot(x - c.x, y - c.y); if (e < d && fits(x, y, c) && !hit(x, y, c)) { d = e; best = [x, y]; } })); }
      c.el.style.visibility = best ? '' : 'hidden'; if (!best) return; put.push({ x: best[0], y: best[1], w: c.w, h: c.h }); c.el.style.transform = `translate(${best[0].toFixed(1)}px,${best[1].toFixed(1)}px)`;
    });
  };
  const M = MACHINES[kind](iso, env, el), fit = () => { if (iso.resize() || !born) M.view(iso.w, iso.h); }, at = (e) => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const tell = (s) => { if (hint && s !== undefined) { hint.textContent = s || first; say = s ? 3 : 0; } };
  const over = (e) => { const [x, y] = at(e), z = M.pick ? M.pick(x, y) : iso.pick(x, y, M.zones()); return z ? z.id : null; };
  const api = {
    el, seen: false, dirty: 2,
    state(s) { M.state(s); api.dirty = 16; }, mode(m) { if (M.mode) M.mode(m); api.dirty = 40; }, focus(i) { if (M.focus) M.focus(i); api.dirty = 20; },
    frame(dt, t, calm) {
      fit(); if (calm) { born = 9; } else born += dt; if (say > 0 && (say -= dt) <= 0 && hint) hint.textContent = first;
      yo = damp(yo, drag ? yo : (px - 0.5) * 0.1, 4, dt); iso.yaw = Math.PI / 4 + (calm ? 0 : yo); iso.begin(); M.frame(calm ? 0.12 : dt, calm ? 1.3 : t, hot, !!drag); iso.end(); place(); if (!shown) { shown = true; el.classList.add('live'); }
    },
    dispose() { iso.dispose(); },
  };
  cv.addEventListener('pointermove', (e) => { const [x, y] = at(e); px = x / iso.w; py = y / iso.h; api.dirty = 12; if (drag) { const dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.hypot(dx, dy) > 4) drag.moved = true; if (drag.moved && M.move) M.move(drag.id, dx, dy); return; }
    const h = over(e); if (h !== hot) { hot = h; if (M.hover) M.hover(h); cv.style.cursor = h !== null || M.free ? 'grab' : ''; if (hint && say <= 0) hint.textContent = (h !== null && M.hint[h]) || first; } });
  cv.addEventListener('pointerdown', (e) => { if (e.button) return; const h = over(e); if (h === null && !M.free) return; if (e.pointerType !== 'touch' || h !== null) { try { cv.setPointerCapture(e.pointerId); } catch (x) {} } drag = { id: h, x: e.clientX, y: e.clientY }; if (M.down) M.down(h); cv.style.cursor = 'grabbing'; hot = h; if (M.hover) M.hover(h); });
  const end = (e) => { if (!drag) return; const d = drag; drag = null; cv.style.cursor = 'grab'; api.dirty = 40; if (d.moved) { if (M.up) M.up(d.id); } else if (e.type === 'pointerup' && M.tap) tell(M.tap(d.id)); };
  cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end); cv.addEventListener('pointerleave', () => { if (drag) return; hot = null; px = 0.5; if (M.hover) M.hover(null); api.dirty = 20; });
  layer.addEventListener('click', (e) => { const b = e.target.closest('[data-step]'); if (b && M.step) { M.step(...b.dataset.step.split(',')); api.dirty = 40; } });
  return api;
}
