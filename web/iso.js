// ============================================================================
// Iso: a small WebGL 2 renderer for outlined blocks seen in isometric view. Every machine on the site is built from
// boxes and line segments that are pushed again each frame. Joined with machines.js and engine.js by ui.py.
// ============================================================================
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt));      // frame-rate independent smoothing
const smooth = (t) => t * t * (3 - 2 * t);
const outExpo = (t) => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t));
const outBack = (t) => 1 + 2.2 * Math.pow(t - 1, 3) + 1.2 * Math.pow(t - 1, 2);
function seeded(a) { return () => { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

const hex = (h) => { const n = parseInt(h.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };
const C = { white: hex('#FFFFFF'), panel: hex('#FAFAFA'), g1: hex('#F1F1F1'), g2: hex('#E4E4E4'), g3: hex('#CFCFCF'), g4: hex('#9A9A9A'),
  ink: hex('#1A1A1A'), ink2: hex('#333333'), blue: hex('#0055FF'), blue2: hex('#003FC2'), blueT: hex('#D6E3FF'), orange: hex('#FF4D00'), orange2: hex('#C93A00'), orangeT: hex('#FFDFD1') };

const GLSL_HEAD = `#version 300 es
precision highp float;
uniform vec3 uR, uU, uF, uT; uniform vec4 uS;
vec3 rot(vec4 q, vec3 v) { return v + 2.0 * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
vec4 clip(vec3 p) { vec3 d = p - uT; return vec4(dot(d, uR) * uS.x, dot(d, uU) * uS.y, dot(d, uF) / 70.0, 1.0); }
`;
const FACE_VS = GLSL_HEAD + `
in vec3 aP, aN; in vec3 iPos, iSize; in vec4 iQ; in vec3 iTop, iX, iZ; in vec4 iM;
uniform vec3 uSun; uniform float uShadow; uniform vec3 uBg;
out vec3 vC; flat out float vPat;
void main() {
  vec3 p = iPos + rot(iQ, aP * iSize);
  if (uShadow > 0.5) { p.xz += max(p.y, 0.0) * uSun.xz; p.y = 0.004; }
  gl_Position = clip(p);
  vec3 n = abs(aN), c = n.y > 0.5 ? iTop : n.x > 0.5 ? iX : iZ;
  if (uShadow > 0.5) c = vec3(0.905);
  vC = mix(uBg, c, iM.x);
  vPat = uShadow > 0.5 ? 0.0 : (n.y > 0.5 ? step(1.5, iM.z) * iM.z : iM.z);
}`;
const FACE_FS = `#version 300 es
precision highp float;
in vec3 vC; flat in float vPat; uniform float uDpr; out vec4 o;
void main() {
  vec3 c = vC;
  if (vPat > 0.5) { vec2 g = floor(gl_FragCoord.xy / (2.0 * uDpr)); if (mod(g.x + g.y, 2.0) < 0.5) c = mix(c, vec3(1.0), 0.72); }
  o = vec4(c, 1.0);
}`;
const EDGE_VS = GLSL_HEAD + `
in vec3 aA, aB; in vec2 aC; in vec3 iPos, iSize; in vec4 iQ; in vec3 iLine; in vec4 iM;
uniform vec2 uRes; uniform vec3 uBg; out vec3 vC;
void main() {
  vec4 a = clip(iPos + rot(iQ, aA * iSize)), b = clip(iPos + rot(iQ, aB * iSize));
  vec2 d = (b.xy - a.xy) * uRes; float L = length(d); d = L > 0.001 ? d / L : vec2(1.0, 0.0);
  vec4 p = aC.x < 0.5 ? a : b;
  p.xy += (vec2(-d.y, d.x) * aC.y + d * (aC.x * 2.0 - 1.0)) * iM.y / uRes;
  p.z -= 0.0007; if (iM.y < 0.05) p = vec4(2.0, 2.0, 2.0, 1.0);
  gl_Position = p; vC = mix(uBg, iLine, iM.x);
}`;
const SEG_VS = GLSL_HEAD + `
in vec2 aC; in vec3 iA, iB, iC; in vec4 iM; uniform vec2 uRes; uniform vec3 uBg; out vec3 vC; out float vL; flat out float vDash;
void main() {
  vec4 a = clip(iA), b = clip(iB); vec2 d = (b.xy - a.xy) * uRes; float L = length(d); d = L > 0.001 ? d / L : vec2(1.0, 0.0);
  vec4 p = aC.x < 0.5 ? a : b; p.xy += (vec2(-d.y, d.x) * aC.y + (iM.y > 0.0 ? vec2(0.0) : d * (aC.x * 2.0 - 1.0))) * iM.x / uRes; p.z -= iM.w;
  gl_Position = p; vC = mix(uBg, iC, iM.z); vL = aC.x * L * 0.5; vDash = iM.y;
}`;
const FLAT_FS = `#version 300 es
precision highp float;
in vec3 vC; out vec4 o; void main() { o = vec4(vC, 1.0); }`;
const SEG_FS = `#version 300 es
precision highp float;
in vec3 vC; in float vL; flat in float vDash; out vec4 o;
void main() { if (vDash > 0.0 && fract(vL / vDash) > 0.5) discard; o = vec4(vC, 1.0); }`;

const BF = 27, SF = 13, Q0 = [0, 0, 0, 1];
const quat = (x, y, z, a) => { const s = Math.sin(a / 2), l = Math.hypot(x, y, z) || 1; return [x / l * s, y / l * s, z / l * s, Math.cos(a / 2)]; };
const qmul = (a, b) => [a[3] * b[0] + a[0] * b[3] + a[1] * b[2] - a[2] * b[1], a[3] * b[1] - a[0] * b[2] + a[1] * b[3] + a[2] * b[0], a[3] * b[2] + a[0] * b[1] - a[1] * b[0] + a[2] * b[3], a[3] * b[3] - a[0] * b[0] - a[1] * b[1] - a[2] * b[2]];
const qrot = (q, v) => { const [x, y, z, w] = q, [a, b, c] = v, tx = 2 * (y * c - z * b), ty = 2 * (z * a - x * c), tz = 2 * (x * b - y * a); return [a + w * tx + y * tz - z * ty, b + w * ty + z * tx - x * tz, c + w * tz + x * ty - y * tx]; };

class Iso {
  constructor(canvas) {
    this.cv = canvas; this.yaw = Math.PI / 4; this.pitch = Math.PI / 6; this.zoom = 40; this.target = [0, 0, 0]; this.bg = C.panel; this.sun = [-0.42, 0, 0.34];
    const gl = this.gl = canvas.getContext('webgl2', { antialias: true, alpha: false, powerPreference: 'low-power' });
    if (!gl) throw new Error('WebGL 2 is not available');
    this.caps = 512; this.boxes = [new Float32Array(BF * this.caps), new Float32Array(BF * this.caps)]; this.segs = new Float32Array(SF * 1024); this.n = [0, 0]; this.ns = 0;
    canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); this.lost = true; });
    canvas.addEventListener('webglcontextrestored', () => { this.lost = false; this.build(); });
    this.build(); this.resize();
  }
  prog(vs, fs) {
    const gl = this.gl, p = gl.createProgram();
    [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].forEach(([t, src]) => { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); });
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error(gl.getProgramInfoLog(p));
    const u = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name; u[n] = gl.getUniformLocation(p, n); }
    return { p, u };
  }
  build() {
    const gl = this.gl;
    this.P = { face: this.prog(FACE_VS, FACE_FS), edge: this.prog(EDGE_VS, FLAT_FS), seg: this.prog(SEG_VS, SEG_FS) };
    const face = [], add = (n, a, b, c, d) => [a, b, c, a, c, d].forEach((v) => face.push(...v, ...n)), h = 0.5;
    add([0, 1, 0], [-h, 1, -h], [-h, 1, h], [h, 1, h], [h, 1, -h]); add([0, -1, 0], [-h, 0, -h], [h, 0, -h], [h, 0, h], [-h, 0, h]);
    add([1, 0, 0], [h, 0, -h], [h, 1, -h], [h, 1, h], [h, 0, h]); add([-1, 0, 0], [-h, 0, -h], [-h, 0, h], [-h, 1, h], [-h, 1, -h]);
    add([0, 0, 1], [-h, 0, h], [h, 0, h], [h, 1, h], [-h, 1, h]); add([0, 0, -1], [-h, 0, -h], [-h, 1, -h], [h, 1, -h], [h, 0, -h]);
    const V = [[-h, 0, -h], [h, 0, -h], [h, 0, h], [-h, 0, h], [-h, 1, -h], [h, 1, -h], [h, 1, h], [-h, 1, h]], E = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7]], K = [[0, -1], [1, -1], [1, 1], [0, -1], [1, 1], [0, 1]], edge = [];
    E.forEach(([a, b]) => K.forEach((k) => edge.push(...V[a], ...V[b], ...k)));
    const buf = (d) => { const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.STATIC_DRAW); return b; };
    this.B = { face: buf(face), edge: buf(edge), corner: buf(K.flat()), box: [gl.createBuffer(), gl.createBuffer()], seg: gl.createBuffer() };
    const vao = (prog, stat, stride, inst, ib, istride) => { const v = gl.createVertexArray(); gl.bindVertexArray(v);
      const at = (list, b, st, div) => { gl.bindBuffer(gl.ARRAY_BUFFER, b); list.forEach(([name, n, off]) => { const l = gl.getAttribLocation(prog.p, name); if (l < 0) return; gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, n, gl.FLOAT, false, st * 4, off * 4); gl.vertexAttribDivisor(l, div); }); };
      at(stat[1], stat[0], stride, 0); at(inst, ib, istride, 1); return v; };
    const bi = [['iPos', 3, 0], ['iSize', 3, 3], ['iQ', 4, 6], ['iTop', 3, 10], ['iX', 3, 13], ['iZ', 3, 16], ['iLine', 3, 19], ['iM', 4, 22]];
    this.V = { face: this.B.box.map((b) => vao(this.P.face, [this.B.face, [['aP', 3, 0], ['aN', 3, 3]]], 6, bi, b, BF)), edge: this.B.box.map((b) => vao(this.P.edge, [this.B.edge, [['aA', 3, 0], ['aB', 3, 3], ['aC', 2, 6]]], 8, bi, b, BF)),
      seg: vao(this.P.seg, [this.B.corner, [['aC', 2, 0]]], 2, [['iA', 3, 0], ['iB', 3, 3], ['iC', 3, 6], ['iM', 4, 9]], this.B.seg, SF) };
    gl.bindVertexArray(null);
  }
  resize() {
    const w = this.cv.clientWidth || 1, h = this.cv.clientHeight || 1, d = Math.min(window.devicePixelRatio || 1, 2);
    if (w === this.w && h === this.h && d === this.dpr) return false;
    this.w = w; this.h = h; this.dpr = d; this.cv.width = Math.round(w * d); this.cv.height = Math.round(h * d); return true;
  }
  basis() {
    const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    this.R = [cy, 0, -sy]; this.F = [-sy * cp, -sp, -cy * cp]; this.U = [-sy * sp, cp, -cy * sp];     // right, into the screen, up
  }
  begin() { this.n[0] = this.n[1] = this.ns = 0; this.basis(); }
  // x, z: centre; y: bottom; w, h, d: size. s: false = casts no shadow, lw: outline width, a: 0 fades into the panel, p: 1 dotted sides, 2 dotted all
  box(o) {
    if (o.a !== undefined && o.a < 0.01) return;
    const g = o.s === false ? 1 : 0; let b = this.boxes[g]; const i = this.n[g]++ * BF;
    if (i + BF > b.length) { const nb = new Float32Array(b.length * 2); nb.set(b); this.boxes[g] = b = nb; }
    const top = o.top || C.white, x = o.side || o.top || C.white, z = o.front || o.side || (o.top ? o.top : C.g1), q = o.q || Q0, l = o.line || C.ink;
    b[i] = o.x; b[i + 1] = o.y || 0; b[i + 2] = o.z; b[i + 3] = o.w; b[i + 4] = Math.max(o.h, 0.0001); b[i + 5] = o.d;
    b[i + 6] = q[0]; b[i + 7] = q[1]; b[i + 8] = q[2]; b[i + 9] = q[3];
    b[i + 10] = top[0]; b[i + 11] = top[1]; b[i + 12] = top[2]; b[i + 13] = x[0]; b[i + 14] = x[1]; b[i + 15] = x[2]; b[i + 16] = z[0]; b[i + 17] = z[1]; b[i + 18] = z[2];
    b[i + 19] = l[0]; b[i + 20] = l[1]; b[i + 21] = l[2]; b[i + 22] = o.a === undefined ? 1 : o.a; b[i + 23] = (o.lw === undefined ? 1.3 : o.lw) * this.dpr; b[i + 24] = o.p || 0;
  }
  seg(a, b, c = C.ink, w = 1.3, dash = 0, al = 1, bias = 0.0009) {
    let s = this.segs; const i = this.ns++ * SF; if (i + SF > s.length) { const n = new Float32Array(s.length * 2); n.set(s); this.segs = s = n; }
    s[i] = a[0]; s[i + 1] = a[1]; s[i + 2] = a[2]; s[i + 3] = b[0]; s[i + 4] = b[1]; s[i + 5] = b[2]; s[i + 6] = c[0]; s[i + 7] = c[1]; s[i + 8] = c[2]; s[i + 9] = w * this.dpr; s[i + 10] = dash * this.dpr; s[i + 11] = al; s[i + 12] = bias;
  }
  floor(x0, x1, z0, z1, step, al = 1) {
    for (let x = x0; x <= x1 + 1e-6; x += step) this.seg([x, 0, z0], [x, 0, z1], C.g2, 1, 7, al, 0);
    for (let z = z0; z <= z1 + 1e-6; z += step) this.seg([x0, 0, z], [x1, 0, z], C.g2, 1, 7, al, 0);
  }
  end() {
    const gl = this.gl; if (this.lost || gl.isContextLost()) return;
    gl.viewport(0, 0, this.cv.width, this.cv.height); gl.clearColor(...this.bg, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    const use = (k) => { const { p, u } = this.P[k]; gl.useProgram(p); gl.uniform3fv(u.uR, this.R); gl.uniform3fv(u.uU, this.U); gl.uniform3fv(u.uF, this.F); gl.uniform3fv(u.uT, this.target); gl.uniform4f(u.uS, 2 * this.zoom / this.w, 2 * this.zoom / this.h, 0, 0); if (u.uRes) gl.uniform2f(u.uRes, this.cv.width, this.cv.height); if (u.uBg) gl.uniform3fv(u.uBg, this.bg); if (u.uDpr) gl.uniform1f(u.uDpr, this.dpr); return u; };
    this.boxes.forEach((b, g) => { gl.bindBuffer(gl.ARRAY_BUFFER, this.B.box[g]); gl.bufferData(gl.ARRAY_BUFFER, b.subarray(0, this.n[g] * BF), gl.DYNAMIC_DRAW); });
    gl.bindBuffer(gl.ARRAY_BUFFER, this.B.seg); gl.bufferData(gl.ARRAY_BUFFER, this.segs.subarray(0, this.ns * SF), gl.DYNAMIC_DRAW);
    let u = use('face'); gl.uniform3fv(u.uSun, this.sun); gl.uniform1f(u.uShadow, 1); gl.bindVertexArray(this.V.face[0]); if (this.n[0]) gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, this.n[0]);
    gl.uniform1f(u.uShadow, 0); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1, 1); for (const g of [0, 1]) if (this.n[g]) { gl.bindVertexArray(this.V.face[g]); gl.drawArraysInstanced(gl.TRIANGLES, 0, 36, this.n[g]); } gl.disable(gl.POLYGON_OFFSET_FILL);
    use('edge'); for (const g of [0, 1]) if (this.n[g]) { gl.bindVertexArray(this.V.edge[g]); gl.drawArraysInstanced(gl.TRIANGLES, 0, 72, this.n[g]); }
    if (this.ns) { use('seg'); gl.bindVertexArray(this.V.seg); gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, this.ns); }
    gl.bindVertexArray(null);
  }
  project(p) { const d = [p[0] - this.target[0], p[1] - this.target[1], p[2] - this.target[2]], k = (v) => d[0] * v[0] + d[1] * v[1] + d[2] * v[2]; return [this.w / 2 + k(this.R) * this.zoom, this.h / 2 - k(this.U) * this.zoom]; }
  ray(px, py) { const a = (px - this.w / 2) / this.zoom, b = (this.h / 2 - py) / this.zoom, t = this.target; return { o: [0, 1, 2].map((i) => t[i] + this.R[i] * a + this.U[i] * b - this.F[i] * 60), d: this.F }; }
  onFloor(px, py, y = 0) { const r = this.ray(px, py), t = (y - r.o[1]) / r.d[1]; return [r.o[0] + r.d[0] * t, r.o[2] + r.d[2] * t]; }
  // nearest of a list of {min, max, id}, or null
  pick(px, py, list) {
    const r = this.ray(px, py); let best = null, bt = 1e9;
    for (const b of list) { let t0 = -1e9, t1 = 1e9; for (let i = 0; i < 3; i++) { const inv = 1 / (r.d[i] || 1e-9); let a = (b.min[i] - r.o[i]) * inv, c = (b.max[i] - r.o[i]) * inv; if (a > c) [a, c] = [c, a]; t0 = Math.max(t0, a); t1 = Math.min(t1, c); } if (t0 <= t1 && t0 < bt) { bt = t0; best = b; } }
    return best;
  }
  dispose() { const e = this.gl.getExtension('WEBGL_lose_context'); if (e) e.loseContext(); }
}
