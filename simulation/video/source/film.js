import * as THREE from 'three';
import { RoomEnvironment } from 'room';
import { BUILD } from './script.js';
import { makeCal } from './cal.js';
const W = 1920, H = 1080, FPS = +(new URLSearchParams(location.search).get('fps') || 30);
const { TOOLS, CFG } = SIM, V = (x, y, z) => new THREE.Vector3(x, y, z), rad = Math.PI / 180;
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, u) => a + (b - a) * u;
const ease = u => { u = clamp(u); return u * u * (3 - 2 * u); }, out3 = u => 1 - Math.pow(1 - clamp(u), 3);
const out = document.getElementById('out'), X = out.getContext('2d'); out.width = W; out.height = H;

/* ---------- picture ---------- */
const R = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H, false);
R.toneMapping = THREE.NeutralToneMapping; R.shadowMap.type = THREE.PCFSoftShadowMap; R.shadowMap.enabled = true;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(30, W / H, 10, 7000); cam.up.set(0, 0, 1); scene.background = new THREE.Color('#2a333b');
const pm = new THREE.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene.environmentIntensity = 0.55; scene.environmentRotation.x = Math.PI / 2;
const key = new THREE.DirectionalLight('#fff', 2); key.shadow.mapSize.set(2048, 2048); key.shadow.normalBias = 2; key.shadow.bias = -0.0004; key.shadow.radius = 4; key.castShadow = true;
Object.assign(key.shadow.camera, { left: -720, right: 720, top: 760, bottom: -760, near: 200, far: 3300 }); scene.add(key, key.target);
const fill = new THREE.DirectionalLight('#dfe9f2', 0.75); scene.add(fill, new THREE.HemisphereLight('#ffffff', '#59636c', 0.35));
const root = new THREE.Group(); scene.add(root);
const paint = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, ...o });
const shade = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; return m; };
const fc = document.createElement('canvas'); fc.width = fc.height = 256; { const x = fc.getContext('2d'), g = x.createRadialGradient(128, 128, 20, 128, 128, 128); g.addColorStop(0, '#fff'); g.addColorStop(0.35, '#999'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 256, 256); }
const floor = new THREE.Mesh(new THREE.CircleGeometry(2200, 48), paint('#55626d', { transparent: true, alphaMap: new THREE.CanvasTexture(fc), roughness: 0.9, depthWrite: false })); floor.position.set(0, 40, -95); floor.receiveShadow = true; floor.renderOrder = -1; scene.add(floor);
const lamps = []; for (const s of [-1, 1]) { const l = new THREE.SpotLight('#fff1da', 0, 0, 1.4, 0.5, 0); l.position.set(s * 185, 0, 406); l.target.position.set(s * 40, 0, 0); root.add(l, l.target); lamps.push(l); }

/* ---------- parts ---------- */
const data = await (await fetch('data.json')).json();
const bytes = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, geo = {};
const G = k => { if (geo[k]) return geo[k]; const s = data.shapes[k], g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(bytes(s.p)), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(bytes(s.n)), 3)); g.setIndex(new THREE.BufferAttribute(new Uint32Array(bytes(s.i)), 1)); return geo[k] = g; };
const GLASS = new Set(['#cfe3ea', '#b9d3dc', '#9fb4bd']), METAL = new Set(['#5d636b', '#c3c8cc', '#6b7078', '#aeb4ba', '#aab0b6', '#b9bdc2', '#c9a24b', '#8d9399', '#8b9199']);
const P = {}; // a thing that flies in: { o: group, from, slide, mats, a, b }
const gz = new THREE.Group(), beam = new THREE.Group(), headG = new THREE.Group(); root.add(gz, headG); gz.add(beam);
const GREEN = new THREE.Color('#1fcf6a');
function matOf(c, body) {
  const clear = GLASS.has(c), metal = METAL.has(c);
  const m = new THREE.MeshStandardMaterial({ color: c, side: THREE.DoubleSide, ...(metal ? { metalness: 0.7, roughness: 0.42 } : { metalness: 0, roughness: 0.62 }) });
  if (clear) Object.assign(m, { transparent: true, opacity: 0.14, depthWrite: false, roughness: 0.12 }); m.userData.op = m.opacity; m.userData.clear = clear; return m;
}
function piece(name, from = [0, 0, 1], slide = [0, 0, 0], parent = root) { const o = new THREE.Group(); parent.add(o); return P[name] = { name, o, from: V(...from), slide: V(...slide), mats: [], a: 1e9, b: 1e9 }; }
const addMesh = (p, g, m, cast = true) => { const q = shade(new THREE.Mesh(g, m), cast && !m.userData.clear); p.o.add(q); if (!p.mats.includes(m)) { m.userData.op ??= m.opacity; m.userData.e = m.emissive.clone(); m.userData.ei = m.emissiveIntensity; p.mats.push(m); } return q; };
const boxTo = (p, m, x0, x1, y0, y1, z0, z1) => { const b = addMesh(p, new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m); b.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return b; };
const cyl = (r1, r2, h, x, y, z) => { const c = new THREE.CylinderGeometry(r2, r1, h, 24); c.rotateX(Math.PI / 2); c.translate(x, y, z); return c; };
const GZ = new Set(['dock_rail', 'docks', 'dock_blocks', 'dock_knobs']), toolGeo = [], hold = [], hot5 = [], bodies = [];
for (const q of data.items) {
  const M = new THREE.Matrix4().fromArray(q.M);
  if (q.b === 'toolbody') { bodies.push([G(q.s), M]); continue; }
  if (q.b === 'tube_holders') { hold[+q.n.match(/\d+/)[0]] = [G(q.s), M]; continue; }
  if (/^tpu_(sink|block|nozzle|heater)$/.test(q.b)) { hot5.push([G(q.s), M, q.c]); continue; }
  const p = q.b === 'head' ? (P.head ??= piece('head', [0, -1, 0], [0, 0, 0], headG)) : piece(q.n, q.f, q.sl, GZ.has(q.b) ? gz : root); p.b_ = q.b;
  const m = addMesh(p, G(q.s), matOf(q.c)); m.matrixAutoUpdate = false; m.matrix.copy(M);
}
P.head.b_ = 'head';
{ // the gantry, drawn simply
  const steel = paint('#a9b2ba', { metalness: 0.75, roughness: 0.38 }), dark = paint('#2c343a'), motor = paint('#3a444c'), g = piece('@gantry', [0, 0, 1], [0, 0, 0], gz); g.b_ = '@gantry';
  for (const s of [-1, 1]) { const a = s < 0 ? [-180, -160] : [160, 180]; boxTo(g, steel, ...a, -150, 203, 243, 263); boxTo(g, dark, ...a, -182, -150, 243, 288); boxTo(g, motor, ...(s < 0 ? [-184, -142] : [142, 184]), 160, 202, 263, 303); }
  boxTo(g, steel, -158, 158, 190, 205, 243, 263);
  const b = piece('@beam', [0, -1, 0], [0, 0, 0], beam); b.b_ = '@beam'; const st = steel.clone(), dk = dark.clone(); boxTo(b, st, -158, 158, 56, 76, 243.5, 263.5); boxTo(b, dk, -158, 158, 52.3, 56, 249, 258);
}
const tools = TOOLS.map((T, i) => { // built like in the simulator: slim body, holder, hotend. The nozzle is at x 0, y 0
  const g = new THREE.Group(); root.add(g); const p = piece('@tool' + i, [0, 0, 1], [0, 10, 0], g); p.b_ = p.name;
  const body = paint(new THREE.Color(T.color).lerp(new THREE.Color('#fff'), 0.1), { roughness: 0.6 }), steel = paint('#a9b2ba', { metalness: 0.75, roughness: 0.38 }), hot = paint('#b98a4a', { emissive: '#ff5a1f', emissiveIntensity: 0 });
  for (const [ge, M] of bodies) { const m = addMesh(p, ge, body); m.matrixAutoUpdate = false; m.matrix.copy(M); }
  const [hg, hM] = hold[0], m = addMesh(p, hg, paint('#30353a')); m.matrixAutoUpdate = false; m.matrix.copy(new THREE.Matrix4().makeTranslation(110, 138, 0).multiply(hM));
  if (i === 5) for (const [ge, M, c] of hot5) { const q = addMesh(p, ge, matOf(c)); q.matrixAutoUpdate = false; q.matrix.copy(new THREE.Matrix4().makeTranslation(-110, 138, 0).multiply(M)); }
  else { for (let k = 0; k < 7; k++) addMesh(p, cyl(7.2, 7.2, 2.6, 0, -5, 219 + k * 3.6), steel); addMesh(p, cyl(3, 3, 30, 0, -5, 230), steel); }
  const bl = addMesh(p, new THREE.BoxGeometry(i === 5 ? 9 : 12, 9, 6), hot); bl.position.set(0, -2, 211.5); addMesh(p, cyl(0.6, 3, 6.5, 0, 0, 205.3), hot);
  return { g, p, hot };
});

/* ---------- doors on hinges ---------- */
const hinged = []; for (const [n, x, s] of [['right_door', 192.7, 1], ['left_door', -192.7, -1]]) { const h = new THREE.Group(); h.position.set(x, -205, 0); root.add(h); const p = P[n]; h.add(p.o); p.base = V(-x, 205, 0); hinged.push([h, s]); }

/* ---------- cables: drawn along the routes of the wiring steps ---------- */
class Cable { // a tube whose path may change
  constructor(color, r, seg = 60) { this.n = seg; this.k = 7; const g = new THREE.BufferGeometry(), N = (seg + 1) * this.k, ix = []; for (const a of ['position', 'normal']) g.setAttribute(a, new THREE.BufferAttribute(new Float32Array(N * 3), 3)); for (let s = 0; s < seg; s++) for (let q = 0; q < this.k; q++) { const a = s * this.k + q, b = s * this.k + (q + 1) % this.k; ix.push(a, b, a + this.k, b, b + this.k, a + this.k); } g.setIndex(ix); this.r = r; this.m = shade(new THREE.Mesh(g, paint(color, { side: THREE.DoubleSide, roughness: 0.45 }))); this.m.frustumCulled = false; this.m.visible = false; root.add(this.m); }
  set(curve, show = 1) {
    this.m.visible = show > 0.002; if (!this.m.visible) return; const p = this.m.geometry.attributes.position, n = this.m.geometry.attributes.normal, F = V(), T = V(), A = V(), B = V(); let ref = null;
    for (let s = 0; s <= this.n; s++) { const u = Math.min(1, s / this.n) * Math.min(1, show); curve(u, F); curve(Math.min(1, u + 0.004), T); curve(Math.max(0, u - 0.004), A); T.sub(A).normalize(); if (!ref) ref = Math.abs(T.y) < 0.9 ? V(0, 1, 0) : V(1, 0, 0); A.copy(ref).addScaledVector(T, -T.dot(ref)).normalize(); ref.copy(A); B.crossVectors(T, A);
      for (let q = 0; q < this.k; q++) { const a = q / this.k * 6.2832, c = Math.cos(a), d = Math.sin(a), j = s * this.k + q, nx = A.x * c + B.x * d, ny = A.y * c + B.y * d, nz = A.z * c + B.z * d; n.setXYZ(j, nx, ny, nz); p.setXYZ(j, F.x + nx * this.r, F.y + ny * this.r, F.z + nz * this.r); } }
    p.needsUpdate = n.needsUpdate = true;
  }
}
const spline = pts => { const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'); c.arcLengthDivisions = 60; return (u, o) => c.getPointAt(clamp(u), o); };
const bezier = (a, b, c, d) => (u, o) => { const w = 1 - u; return o.set(0, 0, 0).addScaledVector(a, w * w * w).addScaledVector(b, 3 * w * w * u).addScaledVector(c, 3 * w * u * u).addScaledVector(d, u * u * u); };
const wires = data.wires.map(w => ({ ...w, a: 1e9, dur: 1, tool: (w.step === 7 || w.step === 9) && Math.abs(w.p[0][1] + 124) < 1 ? Math.round((w.p[0][0] + 110) / 44) : -1, cable: new Cable(w.c, w.d / 2, w.p.length > 4 ? 110 : 40), key: '' }));
const headWire = wires.filter(w => w.step === 6);
const feedTubes = TOOLS.map((T, i) => new Cable('#cfd8de', 2, 40)), fil = TOOLS.map((T, i) => new Cable(T.color, 1.2, 40));
let tubesAt = 1e9;
function drawCables(t, st) {
  const z = st.z - 139, dx = st.x - 125, dy = st.y - 118;
  for (const w of wires) {
    const show = clamp((t - w.a) / w.dur); let f;
    if (w.tool >= 0) { const g = tools[w.tool].g.position, a = V(g.x, g.y + 10, z + 303), b = V(...w.p[1]); f = bezier(a, V(a.x, a.y + 12, a.z + 95 + z * -0.35), V(mix(b.x, a.x, 0.35), b.y - 10, b.z + 6), b); }
    else if (w === headWire[0]) f = spline([V(40 + dx, 42 + dy, 380 + z), V(60 + dx, 70 + dy, 392 + z), V(110 + dx * 0.4, 110 + dy * 0.4, 345 + z), V(120, 140, 305 + z)]);
    else if (w === headWire[1]) f = spline([V(120, 140, 305 + z), V(178, 140, 270 + z), V(180, 140, 0)]);
    else if (w === headWire[2]) f = spline(w.p.map(p => V(p[0], p[1], p[2] + z)));
    else if (w.f) f = w.f; else f = w.f = spline(w.p.map(p => V(...p)));
    const key = show + (w.tool >= 0 || w.step === 6 ? [z, dx, dy, st.tool, st.x, st.y].join() : ''); if (key === w.key) continue; w.key = key; w.cable.set(f, show);
  }
  TOOLS.forEach((T, i) => {
    const show = clamp((t - tubesAt - i * 0.12) / 1.2), g = tools[i].g.position, a = V(g.x, g.y - 7, st.z + 198), b = V(...T.feed), k = [show, a.x, a.y, a.z].map(v => v.toFixed(2)).join(); if (feedTubes[i].key === k) return; feedTubes[i].key = k;
    if (!show) { feedTubes[i].m.visible = fil[i].m.visible = false; return; }
    const at = h => bezier(b, V(b.x, b.y, b.z - h), V(a.x, a.y, a.z + h), a), len = f => { const p = V(), q = V(); let L = 0; f(0, p); for (let s = 1; s <= 16; s++) { f(s / 16, q); L += p.distanceTo(q); p.copy(q); } return L; };
    let lo = 0, hi = 900; for (let q = 0; q < 12; q++) { const h = (lo + hi) / 2; if (len(at(h)) < T.tube) lo = h; else hi = h; }
    feedTubes[i].set(at(lo), show);
    const s = T.spool, side = s[1] < 0 ? 1 : -1, F = T.feed; fil[i].set(spline([V(s[0], s[1] + side * 55, s[2] + 45), V(s[0], (s[1] + side * 75 + F[1]) / 2, s[2] + 60), V(F[0], F[1], s[2] + 20), V(F[0], F[1], F[2] + 60), V(F[0], F[1], F[2])]), show);
  });
}

/* ---------- the touchscreen ---------- */
const scr = {}; const SN = await (await fetch('scr/list.json')).json(); await Promise.all(SN.map(n => new Promise(r => { const i = scr[n] = new Image(); i.onload = r; i.src = `scr/${n}.png`; })));
const off = Object.assign(document.createElement('canvas'), { width: 800, height: 480 }); { const x = off.getContext('2d'); x.fillStyle = '#0a0c0e'; x.fillRect(0, 0, 800, 480); }
const pane = document.createElement('canvas'); pane.width = 1600; pane.height = 960; const paneTex = new THREE.CanvasTexture(pane); paneTex.colorSpace = THREE.SRGBColorSpace; paneTex.anisotropy = 8;
const glass = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ map: paneTex, toneMapped: false })); glass.geometry.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-164, -260.45, 631.95, -56, -260.45, 631.95, -56, -277.2, 569.36, -164, -277.2, 569.36]), 3)); glass.geometry.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 1, 1, 1, 1, 0, 0, 0]), 2)); glass.geometry.setIndex([0, 3, 2, 0, 2, 1]); root.add(glass); let paneKey = '';
function setPane(n) { if (n === paneKey) return; paneKey = n; const x = pane.getContext('2d'); x.drawImage(scr[n] || off, 0, 0, 1600, 960); paneTex.needsUpdate = true; }

/* ---------- timing ---------- */
const HERO = 5.5, FLY = 0.85; let T0 = HERO; const chap = [], used = new Set();
for (const c of BUILD) {
  const n = c.g.length, a = T0 + 0.35, span = c.d - 0.35 - 1.5, gap = n > 1 ? Math.min(1.1, span / (n - 1 + 0.4)) : 0;
  c.g.forEach((sel, i) => {
    const [pat, dir] = sel.split('='), at = a + gap * i;
    if (pat === '@tubes') { tubesAt = at; return; }
    if (pat[0] === '~') { const ns = pat.replace(/~/g, ''); wires.forEach(w => { if (new RegExp('^(' + ns + ')$').test(String(w.step))) { w.a = at; w.dur = w.p.length > 4 ? 1.8 : 0.9; w.hit = 1; } }); return; }
    const re = new RegExp(pat.replace(/\[(\d\d)\]/, '\\[[$1]\\]')); let hit = Object.values(P).filter(p => !used.has(p.name) && (/[@^$]|\\\[|\[/.test(pat) ? re.test(p.name) || re.test(p.b_) : pat.split('|').some(q => p.b_.startsWith(q) || new RegExp('^(' + q + ')').test(p.b_))));
    if (!hit.length) console.error('nothing for', sel); hit.sort((p, q) => p.name < q.name ? -1 : 1);
    const st = Math.min(0.07, 0.5 / hit.length); hit.forEach((p, j) => { used.add(p.name); p.a = at + (dir ? 0 : j * st); p.b = p.a + FLY; if (dir) { p.from.set(0, 0, 0)[dir[1]] = dir[0] === '+' ? 1 : -1; p.slide.set(0, 0, 0); } });
  });
  chap.push({ ...c, a: T0, b: T0 + c.d }); T0 += c.d;
}
for (const p of Object.values(P)) if (!used.has(p.name)) console.error('never added:', p.name); for (const w of wires) if (!w.hit) console.error('wire never drawn', w.step);
const CHECK = { a: T0, b: T0 + 6.5 }; T0 += 6.5; const CAL0 = T0, cal = makeCal({ THREE, root, paint, shade, beam, gz, tools, P, V, rad, clamp, mix, ease, cyl }); const CAL1 = CAL0 + cal.length, END = CAL1 + 5;
window.total = Math.round(END * FPS); window.times = { chap: chap.map(c => [c.t, c.a, c.b]), CHECK, CAL0, CAL1, END, cal: cal.times(CAL0) };

/* ---------- one moment ---------- */
const REST = { x: 125, y: 118, z: 139, tool: -1, c: {} };
const camKeys = [];
{ const k = (t, tg, of) => camKeys.push([t, V(...tg), V(...of)]);
  k(0, [0, 40, 320], [-760, -2050, 620]); k(HERO - 0.7, [0, 40, 320], [260, -2150, 560]);
  for (const c of chap) { k(c.a + 0.75, c.cam[0], c.cam[1]); k(c.b - 0.35, c.cam[0], c.cam[2]); }
  k(CHECK.a + 0.9, [0, 40, 345], [-1000, -2170, 620]); k(CHECK.b - 0.4, [0, 40, 345], [-330, -2350, 570]);
  for (const q of cal.cams) k(CAL0 + q.t, q.at, q.off); k(CAL1 + 0.9, [0, 40, 320], [-560, -2150, 560]); k(END, [0, 40, 320], [0, -2250, 520]); }
function setCam(t, st) {
  let i = 0; while (i < camKeys.length - 2 && camKeys[i + 1][0] <= t) i++; const A = camKeys[i], B = camKeys[i + 1], u = ease((t - A[0]) / (B[0] - A[0]));
  const at = A[1].clone().lerp(B[1], u); let ra = A[2].length(), rb = B[2].length(); const of = A[2].clone().normalize().lerp(B[2].clone().normalize(), u).normalize().multiplyScalar(mix(ra, rb, u));
  cam.position.copy(at).add(of); cam.lookAt(at);
  // the light follows the viewer to the front or to the back, so the side in view is never dark
  const f = clamp(-of.y / 900, -1, 1); key.position.set(-500, -900 * f - 200, 1500); key.target.position.set(0, 0, 300); fill.position.set(700, 700 * f + 200, 700);
  cam.setViewOffset(W, H, Math.round(t > CAL0 && t < CAL1 ? cal.side(t - CAL0) : -470 * (t < HERO ? 1 : ease((t - CAL1) / 0.9))), t < HERO ? 0 : 95, W, H); cam.updateProjectionMatrix();
}
function state(t) { return t >= CAL0 ? cal.state(t - CAL0) : REST; }
function pose(t) {
  const hero = t < HERO, st = state(t), z = st.z - 139, X_ = st.x - 125, Y = st.y - 125, c = st.c;
  const wash = hero ? ease((t - HERO + 0.7) / 0.7) : 0; // the finished machine leaves before the first step
  const tx = c.tiltx || 0, ty = c.tilty || 0, dz = (x, y) => y * tx - x * ty; gz.position.set(-253 * ty, 253 * tx, z); gz.rotation.set(tx, ty, 0); beam.position.y = Y + 0; headG.position.set(X_, Y, z + dz(X_, Y)); headG.rotation.copy(gz.rotation);
  tools.forEach((q, i) => { const on = i === st.tool; q.g.position.set(on ? X_ : CFG.dockX[i] - 125, on ? Y : CFG.dockY - 125, z + dz(CFG.dockX[i] - 125, -138)); });
  for (const p of Object.values(P)) {
    let u = hero ? 1 : clamp((t - p.a) / (p.b - p.a)), glow = 0, op = 1; p.o.visible = u > 0.001; if (!p.o.visible) continue;
    if (!hero) { op = clamp(u / 0.35); const d = t - p.b; glow = u < 1 ? 0.5 * u : Math.max(0, 0.5 * (1 - d / 0.9)); }
    const s = p.slide.lengthSq() > 0, a = out3(s ? u / 0.8 : u), b = s ? out3((u - 0.8) / 0.2) : 1;
    p.o.position.copy(p.from).multiplyScalar(330 * (1 - a)).addScaledVector(p.slide, b - 1); if (p.base) p.o.position.add(p.base);
    for (const m of p.mats) { const cl = m.userData.clear, o = m.userData.op * op; m.opacity = o; const tr = cl || op < 1; if (m.transparent !== tr) { m.transparent = tr; m.needsUpdate = true; } if (!m.userData.hot) { m.emissive.copy(m.userData.e).lerp(GREEN, glow ? 1 : 0); m.emissiveIntensity = glow ? glow * (cl ? 0.5 : 0.75) : m.userData.ei; } }
  }
  tools.forEach((q, i) => { const T = c['T' + i] || 26; q.hot.emissive.set('#ff5a1f'); q.hot.emissiveIntensity = Math.max(0, (T - 45) / 180) * 1.1; });
  const D = c.doors || 0; hinged.forEach(([h, s]) => { h.rotation.z = s * 110 * rad * D; });
  drawCables(hero ? 1e6 : t, st);
  if (t >= CAL0 && t < CAL1 && cal.clean(t - CAL0)) for (const q of [...wires.map(w => w.cable), ...feedTubes]) q.m.visible = false; else if (t >= CAL0) for (const q of [...wires.map(w => w.cable), ...feedTubes]) q.m.visible = true;
  const lift = chap[5]; const up = hero ? 1 : ease((t - lift.a - 0.2) / 0.9); floor.position.z = mix(-59, -95, up);
  const li = chap.at(-1).a + 1.6, L = hero ? 1 : t < li ? 0 : ease((t - li) / 0.6); lamps.forEach(l => { l.intensity = 0.95 * L; }); for (const n of ['light_strips[0]', 'light_strips[1]']) for (const m of P[n].mats) if (L > 0.05) { m.emissive.set('#fff1cf'); m.emissiveIntensity = L; }
  glass.visible = P.touchscreen.o.visible && (hero || t > P.touchscreen.b); setPane(t >= CAL0 ? cal.screen(t - CAL0) : hero || t >= CHECK.a ? 'list0' : 'off');
  cal.pose(t - CAL0, st, t >= CAL0 && t < END); setCam(t, st); R.render(scene, cam); return wash;
}

/* ---------- words ---------- */
const logo = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = 'lib/logo.svg'; });
const font = (s, w = 500) => { X.font = `${w} ${s}px Saira`; }, word = (v, x, y, s, c, w = 500, al = 'left') => { font(s, w); X.fillStyle = c; X.textAlign = al; X.fillText(v, x, y); };
function wrap(v, x, y, s, c, max, lh = 1.32, w = 500) { font(s, w); const L = []; let l = ''; for (const q of v.split(' ')) { if (l && X.measureText(l + ' ' + q).width > max) { L.push(l); l = q; } else l = l ? l + ' ' + q : q; } L.push(l); L.forEach((q, i) => word(q, x, y + i * s * lh, s, c, w)); return L.length; }
const lines = (v, s, max, w = 500) => { font(s, w); let n = 1, l = ''; for (const q of v.split(' ')) { if (l && X.measureText(l + ' ' + q).width > max) { n++; l = q; } else l = l ? l + ' ' + q : q; } return n; };
function band(h, a) { const g = X.createLinearGradient(0, H - h, 0, H); g.addColorStop(0, 'rgba(13,16,19,0)'); g.addColorStop(0.55, `rgba(13,16,19,${0.72 * a})`); g.addColorStop(1, `rgba(13,16,19,${0.88 * a})`); X.fillStyle = g; X.fillRect(0, H - h, W, h); }
function caption(n, title, text, a, max = 1500) {
  X.globalAlpha = a; const k = lines(text, 36, max), y = H - 74 - (k - 1) * 47; let x = 90;
  if (n) { word(n, x, y - 58, 60, '#1fcf6a', 600); font(60, 600); x += X.measureText(n).width + 26; } word(title, x, y - 58, 60, '#f3f6f8', 600); wrap(text, 90, y, 36, '#cdd6dd', max); X.globalAlpha = 1;
}
const fade = (t, a, b, d = 0.35) => Math.min(clamp((t - a) / d), clamp((b - t) / d));
function bar(t) { // progress through the film
  const segs = [...chap.map(c => [c.a, c.b]), [CHECK.a, CHECK.b], ...cal.scenes.map(s => [CAL0 + s.a, CAL0 + s.b])], x0 = 90, w = W - 180, gap = 6, u = (w - gap * (segs.length - 1)) / segs.length;
  segs.forEach(([a, b], i) => { const x = x0 + i * (u + gap); X.fillStyle = 'rgba(255,255,255,0.18)'; X.fillRect(x, H - 34, u, 5); const p = clamp((t - a) / (b - a)); if (p > 0) { X.fillStyle = '#1fcf6a'; X.fillRect(x, H - 34, u * p, 5); } });
}
function overlay(t, wash) {
  const mark = (a) => { X.globalAlpha = a; X.drawImage(logo, W - 90 - 210, 48, 210, 210 * 426.56 / 1296.36); X.globalAlpha = 1; };
  const veil = a => { if (a > 0) { X.fillStyle = `rgba(28,34,39,${a})`; X.fillRect(0, 0, W, H); } };
  if (t < HERO) {
    veil(1 - ease(t / 0.8)); const a = fade(t, 0.4, HERO - 0.5, 0.5); band(520, a); X.globalAlpha = a; X.drawImage(logo, 78, H - 470, 640, 640 * 426.56 / 1296.36);
    word('Putting it together, then the first calibration', 96, H - 190, 56, '#f3f6f8', 600); word('Animated from the 3D model. The real machine has not been built yet.', 96, H - 124, 36, '#cdd6dd'); X.globalAlpha = 1; veil(wash * 0.999); return;
  }
  const inB = fade(t, HERO, END + 9, 0.6); if (t < HERO + 0.7) veil(1 - ease((t - HERO) / 0.7));
  if (t < CAL1) { const g = X.createLinearGradient(0, 0, 0, 190); g.addColorStop(0, 'rgba(13,16,19,.75)'); g.addColorStop(1, 'rgba(13,16,19,0)'); X.fillStyle = g; X.fillRect(0, 0, W, 190); band(t > CAL0 ? 420 : 360, 1); mark(0.9 * inB); bar(t); }
  chap.forEach((c, i) => { if (t >= c.a && t < c.b) caption(String(i + 1), c.t, c.s, fade(t, c.a, c.b)); });
  if (t >= CHECK.a && t < CHECK.b) caption(String(chap.length + 1), 'Check before the first plug-in', 'Tug every wire. Test that each heat cut-out really cuts out. Have the mains side checked by a qualified electrician.', fade(t, CHECK.a, CHECK.b));
  if (t >= CAL0 && t < CAL1) cal.overlay(t - CAL0, { X, W, H, word, font, wrap, caption, fade, scr });
  if (t >= CAL1) { band(520, 1); const a = fade(t, CAL1 + 0.4, END + 9, 0.5); X.globalAlpha = a; X.drawImage(logo, 78, H - 470, 640, 640 * 426.56 / 1296.36); word('Set up and ready for the first print', 96, H - 190, 56, '#f3f6f8', 600); wrap('This film shows the plan. Follow the build steps and the screen on the real machine.', 96, H - 124, 36, '#cdd6dd', 1500); X.globalAlpha = 1; veil(ease((t - END + 0.7) / 0.7)); }
}
await document.fonts.load('600 40px Saira'); await document.fonts.load('500 40px Saira');
window.draw = t => { const w = pose(t); X.clearRect(0, 0, W, H); X.drawImage(R.domElement, 0, 0); overlay(t, w); };
window.shotAt = async (t, q = 0.95) => { draw(t); const b = await new Promise(r => out.toBlob(r, 'image/jpeg', q)); return b; };
window.save = async (i) => { const b = await shotAt((i + 0.5) / FPS); await fetch('/f/' + String(i).padStart(5, '0') + '.jpg', { method: 'POST', body: b }); };
window.ready = true;
