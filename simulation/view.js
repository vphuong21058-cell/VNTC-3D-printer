// VNTC machine simulation: the 3D view and the controls. The motion itself is in sim.js.
import * as THREE from 'three';
import { OrbitControls } from 'orbit';
import { RoomEnvironment } from 'room';
const $ = id => document.getElementById(id), { TOOLS, CFG } = SIM;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const V = (x, y, z) => new THREE.Vector3(x, y, z), rad = Math.PI / 180;

/* ---------- playing a scene ---------- */
let P, prog = 'print', t = 0, playing = !calm, speed = 4, loadTool = 5, dirty = true, auto = true, saidAt = -1;
const SCENES = ['print', 'file', 'control', 'sixth', 'load', 'air'];
let FP = null, fileMesh = null; // FP = the planned print of a G-code file
let C = null, camView = 'follow'; // C = the printer in control mode
let warp = [];
// waits run faster than the rest, so the slider counts playing time, not printer time
function makeWarp() {
  warp = [[0, 0]]; let a = 0, w = 0;
  for (const r of P.rush) { w += r.a - a; warp.push([r.a, w]); w += (r.b - r.a) / r.k; warp.push([r.b, w]); a = r.b; }
  warp.push([P.length, w + P.length - a]);
}
const lerpTab = (v, i, o) => { for (let k = 1; k < warp.length; k++) if (v <= warp[k][i] || k === warp.length - 1) { const A = warp[k - 1], B = warp[k]; return A[o] + (B[o] - A[o]) * Math.min(1, Math.max(0, (v - A[i]) / ((B[i] - A[i]) || 1))); } };
const total = () => warp[warp.length - 1][1];
function start(p, name, at = 0) {
  if (TL) { TL = null; if (R) camButtons(); }
  P = p; prog = name; t = at; saidAt = -1; makeWarp(); setLines();
  $('chapters').replaceChildren(...P.chapters.map((c, i) => { const b = document.createElement('button'); b.textContent = c.name; b.id = 'c-' + i; b.onclick = () => { stopTL(); t = c.t + 0.001; auto = true; dirty = true; }; return b; }));
  for (const s of SCENES) $('s-' + s).setAttribute('aria-pressed', s === name);

  $('toolslabel').textContent = name === 'load' ? 'Choose the tool to load' : 'Tap a tool to pick it up';
  showControl(name === 'control'); $('filebox').hidden = name !== 'file'; $('cams').hidden = name !== 'control' && name !== 'file';
  if (name === 'file') { $('offset').hidden = true; $('toolslabel').textContent = FP?.single ? 'Tap the tool to print with' : 'Tools'; }
  auto = true; dirty = true; marks(); tlMarks();
}
const setPlay = v => { playing = v; $('go').textContent = v ? 'Pause' : 'Play'; };
let panelsByHand = false;
const showPanels = () => { $('v-panels').setAttribute('aria-pressed', view.panels); for (const n of ['panels', 'doorR', 'doorL', 'back', 'rackwalls', 'lid', 'dlid']) G[n].visible = !view.panels; dirty = true; };
// the air scene is about what is behind the panels, so it opens without them unless the viewer chose otherwise
function scene(n) { if (n !== 'file') { loadNo++; busy(''); }  if (n === 'control') { if (!panelsByHand && view.panels) { view.panels = false; showPanels(); } C ??= new CONTROL.Control(); camView ||= 'follow'; marks(); start(C.P, 'control', C.t); return; }
  if (n === 'file') { camView = ''; marks(); if (FP) start(FP, 'file'); else { start(new SIM.Program(SIM.idle()).end(), 'file'); openSample(); } return; }  if (!panelsByHand && view.panels !== (n === 'air')) { view.panels = n === 'air'; showPanels(); } start(n === 'print' ? SIM.print() : n === 'sixth' ? SIM.sixth() : n === 'load' ? SIM.load(loadTool) : SIM.air(), n); }

/* ---------- 3D ---------- */
let R, scene3, cam, ctl;
const root = new THREE.Group(), G = {}, parts = {}, clearMats = [], headMats = [];
const put = (g, o) => { (G[g] ??= new THREE.Group()).add(o); return o; };
function mesh(q) {
  const raw = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
  const p = new Uint16Array(raw(q.p)), pos = new Float32Array(p.length); for (let i = 0; i < p.length; i++) pos[i] = p[i] * q.s + q.lo[i % 3];
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(raw(q.nm)), 3, true));
  const c = new Uint8Array(raw(q.c)), col = new Float32Array(c.length * 3), pal = [];
  for (let i = 0; i < q.pal.length; i += 3) { const k = new THREE.Color().setRGB(q.pal[i] / 255, q.pal[i + 1] / 255, q.pal[i + 2] / 255, THREE.SRGBColorSpace); pal.push([k.r, k.g, k.b]); }
  for (let i = 0; i < c.length; i++) col.set(pal[c[i]], i * 3);
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  g.setIndex(new THREE.BufferAttribute(q.w === 2 ? new Uint16Array(raw(q.i)) : new Uint32Array(raw(q.i)), 1));
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, ...(q.metal ? { metalness: 0.7, roughness: 0.42 } : { metalness: 0, roughness: 0.62 }) });
  if (q.clear) { Object.assign(m, { transparent: true, opacity: 0.13, depthWrite: false, roughness: 0.12 }); clearMats.push(m); }
  return shade(new THREE.Mesh(g, m), !q.clear);
}
const paint = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.55, ...o });
const shade = (m, cast = true) => { m.castShadow = cast; m.receiveShadow = true; return m; };
const boxAt = (g, m, x0, x1, y0, y1, z0, z1) => { const b = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), m); b.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return put(g, b); };
const cyl = (r1, r2, h, m, x, y, z) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r2, r1, h, 20), m); c.rotation.x = Math.PI / 2; c.position.set(x, y, z); return c; };
// a part that turns about a point: the group sits on the point
function pivot(name, x, y, z) { const h = new THREE.Group(); h.position.set(x, y, z); G[name].position.set(-x, -y, -z); h.add(G[name]); root.add(h); return h; }

const tools = [], tubes = [], gears = [], spools = [];
let lines, air = [], bead, drip;
function build(data) {
  const lib = {};
  for (const q of data) { if (['dock', 'holder', 'toolbody', 'tpuhot', 'spool'].includes(q.g)) lib[q.g] = mesh(q); else { const m = mesh(q); put(q.g, m); if (q.g === 'head') headMats.push(m.material); } }
  const steel = paint('#a9b2ba', { metalness: 0.75, roughness: 0.38 }), dark = paint('#2c343a'), motor = paint('#3a444c');
  for (const s of [-1, 1]) {
    const a = s < 0 ? [-180, -160] : [160, 180];
    boxAt('gz', steel, ...a, -150, 203, 243, 263); boxAt('gz', dark, ...a, -182, -150, 243, 288);
    boxAt('gz', motor, ...(s < 0 ? [-184, -142] : [142, 184]), 160, 202, 263, 303);
  }
  boxAt('gz', steel, -158, 158, 190, 205, 243, 263);
  boxAt('beam', steel, -158, 158, 56, 76, 243.5, 263.5); boxAt('beam', dark, -158, 158, 52.3, 56, 249, 258);
  G.gz.add(G.beam);
  CFG.dockX.forEach(x => { const d = new THREE.Mesh(lib.dock.geometry, lib.dock.material); d.position.x = x - 125; G.gz.add(d); });
  // gears in the head, seen with "See inside head"
  for (const s of [-1, 1]) { const g = new THREE.Group(), c = new THREE.Mesh(new THREE.CylinderGeometry(6, 6, 7, 14), paint('#d9b25c', { flatShading: true })); g.add(c); const mark = new THREE.Mesh(new THREE.BoxGeometry(2, 7.6, 10), paint('#5a4413')); g.add(mark); g.position.set(s * 7, -6, 270); g.userData.s = s; G.head.add(g); gears.push(g); }
  TOOLS.forEach((T, i) => {
    const g = new THREE.Group(), col = new THREE.Color(T.color);
    const body = lib.toolbody.material.clone(); body.color.copy(col).lerp(new THREE.Color('#fff'), 0.15); body.vertexColors = false;
    const hold = lib.holder.material.clone(); hold.color.set('#30353a'); hold.vertexColors = false;
    g.add(new THREE.Mesh(lib.toolbody.geometry, body), new THREE.Mesh(lib.holder.geometry, hold));
    const hot = paint('#b98a4a', { emissive: '#ff5a1f', emissiveIntensity: 0 });
    if (i === 5) g.add(lib.tpuhot); else { for (let k = 0; k < 7; k++) g.add(cyl(7.2, 7.2, 2.6, steel, 0, -5, 219 + k * 3.6)); g.add(cyl(3, 3, 30, steel, 0, -5, 230)); }
    const block = new THREE.Mesh(new THREE.BoxGeometry(i === 5 ? 9 : 12, 9, 6), hot); block.position.set(0, -2, 211.5); g.add(block, cyl(0.6, 3, 6.5, hot, 0, 0, 205.3));
    root.add(g); tools.push({ g, hot });
    const s = new THREE.Mesh(lib.spool.geometry, lib.spool.material.clone()); s.material.vertexColors = false; s.material.color.copy(col); const sg = new THREE.Group(); sg.add(s);
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(68, 9, 60), dark); sg.add(spoke); sg.position.set(...T.spool); root.add(sg); spools.push(sg);
    tubes.push(tube(i, col));
  });
  for (const p of [[-14, 158, 665.5], [84.5, 158, 677]]) { const s = new THREE.Mesh(lib.spool.geometry, lib.spool.material); s.position.set(...p); root.add(s); }
  parts.doorR = pivot('doorR', 192.7, -205, 0); parts.doorL = pivot('doorL', -192.7, -205, 0);
  parts.flap = pivot('flap', 174, 250, 0); parts.shutter = pivot('shutter', 84.5, 0, 752); parts.lid = pivot('lid', 0, 318, 807);
  for (const k in G) if (!G[k].parent) root.add(G[k]);
  G.doorR.renderOrder = 2;
  const bm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), paint('#fff'), 1700); bm.frustumCulled = false; bm.count = 0; root.add(lines = bm);
  root.add(bead = new THREE.Mesh(new THREE.SphereGeometry(1, 14, 10), paint('#fff')));
  root.add(drip = cyl(1.2, 1.2, 1, paint('#fff'), 0, 0, 0));
  makeAir(); makeLight(); makeScreen();
  root.traverse(o => { if (o.isMesh && !o.material.transparent && !o.material.isMeshBasicMaterial) shade(o); });
  bm.castShadow = false;
}

/* tubes keep their real length while the head moves */
const SEG = 26, RING = 6, HOLDER = 135;
function tube(i, col) {
  const n = (SEG + 1) * RING, g = new THREE.BufferGeometry(), idx = [];
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('color', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
  for (let s = 0; s < SEG; s++) for (let r = 0; r < RING; r++) { const a = s * RING + r, b = s * RING + (r + 1) % RING; idx.push(a, b, a + RING, b, b + RING, a + RING); }
  g.setIndex(idx); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, side: THREE.DoubleSide, roughness: 0.35 })); m.frustumCulled = false; root.add(m);
  // from the spool down into its funnel
  const T = TOOLS[i], s = T.spool, f = T.feed, side = s[1] < 0 ? 1 : -1;
  const c = new THREE.CatmullRomCurve3([V(s[0], s[1] + side * 55, s[2] + 45), V(s[0], (s[1] + side * 75 + f[1]) / 2, s[2] + 60), V(f[0], f[1], s[2] + 20), V(f[0], f[1], f[2] + 60), V(f[0], f[1], f[2])]);
  const strand = new THREE.Mesh(new THREE.TubeGeometry(c, 30, 1.2, 5), paint(col)); root.add(strand);
  return { m, col, strand, key: '' };
}
const EMPTY = new THREE.Color('#cfd8de'), tmp = V(), tan = V(), nx = V(), ny = V();
const bez = (a, b, h, u, o) => { const w = 1 - u; return o.set(w * w * w * a.x + 3 * w * w * u * a.x + 3 * w * u * u * b.x + u * u * u * b.x, w * w * w * a.y + 3 * w * w * u * a.y + 3 * w * u * u * b.y + u * u * u * b.y, w * w * w * a.z + 3 * w * w * u * (a.z + h) + 3 * w * u * u * (b.z - h) + u * u * u * b.z); };
function drawTube(i, end, tip) {
  const T = TOOLS[i], q = tubes[i], key = [end.x, end.y, end.z, tip].map(v => v.toFixed(1)).join(); if (key === q.key) return; q.key = key;
  const top = V(...T.feed), len = h => { let L = 0; const a = V(), b = V(); bez(end, top, h, 0, a); for (let k = 1; k <= 14; k++) { bez(end, top, h, k / 14, b); L += a.distanceTo(b); a.copy(b); } return L; };
  let lo = 0, hi = 900; for (let k = 0; k < 10; k++) { const h = (lo + hi) / 2; if (len(h) < T.tube) lo = h; else hi = h; }
  const g = q.m.geometry, p = g.attributes.position, n = g.attributes.normal, c = g.attributes.color, prev = V(); let L = 0;
  for (let s = 0; s <= SEG; s++) {
    const u = s / SEG; bez(end, top, lo, Math.min(1, u + 0.01), tan); bez(end, top, lo, Math.max(0, u - 0.01), tmp); tan.sub(tmp).normalize(); bez(end, top, lo, u, tmp);
    if (s) L += prev.distanceTo(tmp); prev.copy(tmp);
    nx.set(0, 1, 0).addScaledVector(tan, -tan.y).normalize(); ny.crossVectors(tan, nx);
    const k = HOLDER + L >= tip ? q.col : EMPTY;
    for (let r = 0; r < RING; r++) { const a = r / RING * 6.283, x = Math.cos(a), y = Math.sin(a), j = s * RING + r; n.setXYZ(j, nx.x * x + ny.x * y, nx.y * x + ny.y * y, nx.z * x + ny.z * y); p.setXYZ(j, tmp.x + n.getX(j) * 2, tmp.y + n.getY(j) * 2, tmp.z + n.getZ(j) * 2); c.setXYZ(j, k.r, k.g, k.b); }
  }
  p.needsUpdate = n.needsUpdate = c.needsUpdate = true;
  q.strand.visible = tip < HOLDER + T.tube + 20;
}

/* printed lines */
const mat = new THREE.Matrix4(), quat = new THREE.Quaternion(), UP = V(0, 0, 1); let shown = -1;
function setLines() { shown = -1; if (!lines) return; lines.count = 0; P.lines.forEach((l, i) => lines.setColorAt(i, new THREE.Color(TOOLS[l.tool].color))); if (lines.instanceColor) lines.instanceColor.needsUpdate = true; }
function placeLine(i, f) {
  const l = P.lines[i], L = Math.hypot(l.b.x - l.a.x, l.b.y - l.a.y), dx = l.tool === 5 ? err.x + off.x : 0, dy = l.tool === 5 ? err.y + off.y : 0;
  quat.setFromAxisAngle(UP, Math.atan2(l.b.y - l.a.y, l.b.x - l.a.x));
  mat.compose(tmp.set(l.a.x + (l.b.x - l.a.x) * f / 2 - 125 + dx, l.a.y + (l.b.y - l.a.y) * f / 2 - 125 + dy, 63 + l.a.z - l.h / 2), quat, tan.set(L * f + l.w * 0.8, l.w, l.h)); lines.setMatrixAt(i, mat);
}
function showLines() {
  if (fileMesh) fileMesh.visible = prog === 'file' && P === FP; if (P === FP) return showStrokes();
  let n = 0, hi = P.lines.length; while (n < hi) { const m = (n + hi) >> 1; if (P.lines[m].t <= t) n = m + 1; else hi = m; }
  if (n < shown) shown = Math.max(0, n - 1);
  for (let i = Math.max(0, shown - 1); i < n; i++) { const l = P.lines[i]; placeLine(i, Math.max(0.001, Math.min(1, (t - l.t) / l.d))); }
  shown = n; lines.count = n; lines.instanceMatrix.needsUpdate = true;
}

/* the strokes of a G-code file: all placed once, then uncovered in time order */
function buildStrokes() {
  if (fileMesh) { root.remove(fileMesh); fileMesh.dispose(); fileMesh.geometry.dispose(); fileMesh.material.dispose(); }
  const g = new THREE.BoxGeometry(1, 1, 1), ix = Array.from(g.index.array); g.setIndex(ix.slice(0, 30)); // without the underside
  const s = FP.segs, m = fileMesh = new THREE.InstancedMesh(g, paint('#fff'), Math.max(1, s.n)); m.frustumCulled = false; m.userData.cut = -1;
  const cols = TOOLS.map(T => new THREE.Color(T.color)); for (let i = 0; i < s.n; i++) { strokeAt(i, 1); m.setColorAt(i, cols[s.tool[i]]); } m.count = 0; m.receiveShadow = true; root.add(m);
}
function strokeAt(i, f) {
  const a = FP.segs.a, k = i * 7, dx = a[k + 2] - a[k], dy = a[k + 3] - a[k + 1], L = Math.hypot(dx, dy), w = a[k + 6];
  quat.setFromAxisAngle(UP, Math.atan2(dy, dx)); mat.compose(tmp.set(a[k] + dx * f / 2 - 125, a[k + 1] + dy * f / 2 - 125, 63 + a[k + 4] - a[k + 5] / 2), quat, tan.set(L * f + w * 0.8, w * 0.96, a[k + 5])); fileMesh.setMatrixAt(i, mat);
}
function showStrokes() {
  const m = fileMesh, n = FP.count(t), s = FP.segs, i = n - 1; let ch = false;
  const cut = i >= 0 && t < s.t[i] + s.d[i] ? i : -1;
  if (m.userData.cut >= 0 && m.userData.cut !== cut) { strokeAt(m.userData.cut, 1); touch(m, m.userData.cut); ch = true; }
  if (cut >= 0) { strokeAt(cut, Math.max(0.001, (t - s.t[cut]) / s.d[cut])); touch(m, cut); ch = true; }
  m.userData.cut = cut; m.count = n; if (ch) m.instanceMatrix.needsUpdate = true;
}
const touch = (m, i) => { m.instanceMatrix.addUpdateRange(i * 16, 16); };

/* air streams */
function makeAir() {
  const dot = document.createElement('canvas'); dot.width = dot.height = 32; const d2 = dot.getContext('2d'), dg = d2.createRadialGradient(16, 16, 2, 16, 16, 16); dg.addColorStop(0, '#fff'); dg.addColorStop(0.5, '#fffc'); dg.addColorStop(1, '#fff0'); d2.fillStyle = dg; d2.fillRect(0, 0, 32, 32); const map = new THREE.CanvasTexture(dot);
  const mk = (pts, n, color, on, shut) => { const c = new THREE.CatmullRomCurve3(pts.map(p => V(...p)), !!shut), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); const o = new THREE.Points(g, new THREE.PointsMaterial({ color, map, size: 7, transparent: true, opacity: 0.75, depthWrite: false })); o.frustumCulled = false; root.add(o); air.push({ o, c, n, on, u: 0, j: Array.from({ length: n }, (_, i) => [(i * 0.618) % 1 * 70 - 35, (i * 0.382) % 1 * 14 - 7]) }); };
  mk([[-45, 195, 385], [-45, 245, 370], [-45, 245, 90], [-45, 180, 85], [-45, 0, 85], [-45, -130, 170], [-45, -110, 340], [-45, 60, 395]], 90, '#ff9a5c', c => c.cfan, true);
  const inn = [[-150, 180, 380], [-150, 235, 430], [-110, 252, 475], [60, 252, 475], [130, 252, 475]];
  mk([...inn, [140, 215, 460], [140, 170, 380]], 50, '#8fe3b4', c => c.flap < 0 ? c.ffan : 0);
  mk([...inn, [140, 290, 475], [140, 380, 480]], 60, '#8fe3b4', c => c.flap >= 0 ? c.ffan : 0);
  mk([[157, 10, 610], [157, 10, 745], [120, 90, 772], [110, 230, 740], [110, 240, 610], [130, 100, 585]], 50, '#ffc36b', c => c.dfan, true);
  mk([[84.5, 270, 752], [84.5, 320, 752], [84.5, 400, 775]], 18, '#a9d4ff', c => c.vent < 45 ? c.dfan : 0);
}
function moveAir(c, dt) {
  let any = false;
  for (const a of air) {
    const v = a.on(c); a.o.visible = v > 0.05; if (!a.o.visible) continue; any = true; a.u = (a.u + dt * 0.12 * (0.4 + v)) % 1;
    a.o.material.size = 4 + cam.position.distanceTo(ctl.target) * 0.008; a.o.material.depthTest = prog !== 'air'; const p = a.o.geometry.attributes.position; for (let i = 0; i < a.n; i++) { a.c.getPoint((a.u + i / a.n) % 1, tmp); p.setXYZ(i, tmp.x + a.j[i][0] * (a.n > 60 ? 1.6 : 0.4), tmp.y + a.j[i][1], tmp.z + a.j[i][1]); } p.needsUpdate = true;
  }
  return any;
}

/* ---------- chamber light: two strips under the side bars ---------- */
let strips = [], lamp, floorMat;
function makeLight() {
  lamp = paint('#fff6d6', { emissive: '#fff1cf', emissiveIntensity: 1 }); G.lights.children[0].material = lamp;
  for (const s of [-1, 1]) { const l = new THREE.SpotLight('#fff1da', 1, 0, 1.4, 0.5, 0); l.position.set(s * 185, 0, 406); l.target.position.set(s * 40, 0, 0); root.add(l, l.target); strips.push(l); }
}
const lightNow = () => prog === 'control' && C ? C.light : view.light ? 1 : 0;

/* ---------- the 5 inch touchscreen shows what the printer is doing ---------- */
let pane, paneTex, paneKey = '', paneNext = 0;
function makeScreen() {
  pane = document.createElement('canvas'); pane.width = 800; pane.height = 480; paneTex = new THREE.CanvasTexture(pane); paneTex.colorSpace = THREE.SRGBColorSpace; paneTex.anisotropy = 4;
  const g = new THREE.BufferGeometry(); // corners of the glass in the 3D model
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-164, -260.45, 631.95, -56, -260.45, 631.95, -56, -277.2, 569.36, -164, -277.2, 569.36]), 3));
  g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 1, 1, 1, 1, 0, 0, 0]), 2)); g.setIndex([0, 3, 2, 0, 2, 1]);
  root.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ map: paneTex, toneMapped: false })));
}
function drawScreen(s, now) {
  if (now < paneNext) return; paneNext = now + 400;
  const c = s.c, T = TOOLS[s.tool], stop = prog === 'control' && C.stopped, name = stop ? 'Stopped' : prog === 'control' ? (C.moving ? 'Moving' : s.homed ? 'Ready' : 'Home first') : TL ? 'Timelapse' : prog === 'file' ? rawName || 'Print file' : { print: 'VNTC plate', sixth: 'Tool 6', load: 'Load filament', air: 'Air and drying' }[prog] || 'Tool change';
  const part = prog === 'control' ? -1 : t / (P.length || 1), layer = layerText(), row = [T ? Math.round(c['T' + s.tool]) : null, Math.round(c.bed), Math.round(c.chamber), Math.round(c.dryer)];
  const key = [name, stop, Math.round(part * 500), layer, s.tool, ...row].join(); if (key === paneKey) return; paneKey = key;
  const x = pane.getContext('2d'), text = (v, px, py, size, color, w = 500, al = 'left') => { x.font = `${w} ${size}px Saira, sans-serif`; x.fillStyle = color; x.textAlign = al; x.fillText(v, px, py); };
  const card = (a, b, w, h, color) => { x.fillStyle = color; x.beginPath(); x.roundRect(a, b, w, h, 14); x.fill(); };
  x.fillStyle = '#11161a'; x.fillRect(0, 0, 800, 480); text('VNTC I', 24, 54, 40, '#f1f4f6', 600); text('Touch', 154, 54, 28, '#1fcf6a');
  card(640, 14, 140, 56, '#c62a30'); text('STOP', 710, 53, 30, '#fff', 600, 'center');
  card(20, 86, 760, 200, '#20272d'); text(name.length > 30 ? name.slice(0, 28) + '…' : name, 44, 140, 38, '#f1f4f6', 600); text(layer || (T ? T.name : 'No tool on the head'), 44, 184, 28, '#b3bec7');
  if (part >= 0) { card(44, 224, 580, 26, '#38424a'); if (part > 0.02) card(44, 224, 580 * Math.min(1, part), 26, '#1fcf6a'); text(Math.round(part * 100) + '%', 756, 252, 44, '#f1f4f6', 600, 'right'); }
  ['Nozzle', 'Bed', 'Chamber', 'Dryer'].forEach((n, i) => { const a = 20 + i * 193; card(a, 300, 181, 96, '#20272d'); text(n, a + 18, 334, 24, '#b3bec7'); text(row[i] === null ? '–' : row[i] + ' °C', a + 18, 380, 36, '#f1f4f6', 600); });
  TOOLS.forEach((q, i) => { const a = 20 + i * 128.4; card(a, 410, 118, 54, i === s.tool ? '#1c3a2a' : '#20272d'); x.fillStyle = q.color; x.fillRect(a + 14, 428, 26, 18); text('T' + i, a + 54, 449, 30, i === s.tool ? '#1fcf6a' : '#f1f4f6'); });
  paneTex.needsUpdate = true;
}

/* ---------- the printer's own camera: front right corner, 83 degrees corner to corner, 16:9 ---------- */
const eye = new THREE.PerspectiveCamera(46.9, 16 / 9, 15, 3000), LENS = V(145.2, -167.2, 476.5), LOOK = V(-0.3954, 0.3954, -0.829);
let shotRT, hud, hudCam, hudQuad, big = false, pipNext = 0, pipOwed = false;
function makeEye() {
  eye.up.set(0, 0, 1); eye.position.copy(LENS); eye.lookAt(tmp.copy(LENS).add(LOOK)); eye.updateMatrixWorld();
  shotRT = new THREE.WebGLRenderTarget(480, 270, { type: THREE.HalfFloatType, samples: 4 }); hud = new THREE.Scene(); hudCam = new THREE.OrthographicCamera(0, 1, 1, 0, -1, 1);
  hudQuad = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: shotRT.texture, depthTest: false })); hud.add(hudQuad);
}
// the camera sees the real machine: nothing is hidden for a better view
function asBuilt(draw) {
  const was = []; const on = (o, v) => { was.push([o, o.visible]); o.visible = v; };
  for (const n of ['panels', 'doorR', 'doorL', 'back', 'rackwalls', 'lid', 'dlid']) on(G[n], true); for (const q of tubes) on(q.m, true); for (const a of air) on(a.o, false); on(floorMat, false);
  draw(); for (const [o, v] of was.reverse()) o.visible = v;
}
const pipBox = () => { const w = Math.round(Math.min(260, Math.max(128, $('stage').clientWidth * 0.3))); return [w, Math.round(w * 9 / 16)]; };
const showCam = () => view.cam && !big && !TL;
function drawAll(now) {
  const W = $('stage').clientWidth, H = $('stage').clientHeight, full = big || !!TL;
  if (full) {
    const w = Math.min(W, H * 16 / 9), h = w * 9 / 16, x = (W - w) / 2, y = (H - h) / 2;
    R.setClearColor('#0b0e10'); R.clear(); const bg = scene3.background; R.setViewport(x, y, w, h); R.setScissor(x, y, w, h); R.setScissorTest(true); scene3.background = null;
    asBuilt(() => R.render(scene3, eye)); scene3.background = bg; R.setScissorTest(false); R.setViewport(0, 0, W, H); return;
  }
  if (showCam()) {
    pipOwed = now < pipNext;
    if (!pipOwed) { pipNext = now + [350, 160, 70][quality]; const bg = scene3.background; scene3.background = new THREE.Color('#0b0e10'); R.setRenderTarget(shotRT); asBuilt(() => R.render(scene3, eye)); R.setRenderTarget(null); scene3.background = bg; }
  }
  R.render(scene3, cam);
  if (showCam()) { const [w, h] = pipBox(); hudCam.right = W; hudCam.top = H; hudCam.updateProjectionMatrix(); hudQuad.scale.set(w, h, 1); hudQuad.position.set(10 + w / 2, H - 10 - h / 2, 0); R.autoClear = false; R.render(hud, hudCam); R.autoClear = true; }
}
function camButtons() {
  const full = big || !!TL, b = $('pip'); b.hidden = !view.cam && !full; const [w, h] = pipBox(); b.classList.toggle('full', full);
  b.style.width = full ? '' : w + 'px'; b.style.height = full ? '' : h + 'px'; b.textContent = TL ? 'Stop the timelapse' : full ? 'Close the camera' : 'Camera';
  $('where').hidden = full; $('tags').hidden = !view.tags || full; dirty = true;
}
$('pip').onclick = () => { if (TL) return stopTL(); big = !big; camButtons(); };

/* ---------- timelapse: one picture from the camera at every new layer ---------- */
let TL = null, smooth = true, layerOf = null, layerFor = null;
function layers() { // moments when a new layer starts, then the end of the last one
  if (layerFor === P) return layerOf; const at = []; let z = -1, end = 0;
  const add = (lz, time, d) => { if (lz > z + 0.045) { if (z >= 0) at.push(time); z = lz; } end = Math.max(end, time + d); };
  if (P === FP) { const s = FP.segs; for (let i = 0; i < s.n; i++) add(s.a[i * 7 + 4], s.t[i], s.d[i]); } else for (const l of P.lines) add(l.a.z, l.t, l.d);
  if (end) at.push(end); layerFor = P; return layerOf = at;
}
function layerText() { if (prog !== 'print' && prog !== 'file') return ''; const a = layers(); if (!a.length) return ''; let k = 0; while (k < a.length - 1 && a[k] <= t) k++; return `Layer ${k + 1} of ${a.length}`; }
function startTL() {
  const a = layers(); if (!a.length) return; const n = Math.min(a.length, 240), back = TL ? TL.back : [t, playing];
  TL = { at: Array.from({ length: n }, (_, i) => a[Math.round(i * (a.length - 1) / Math.max(1, n - 1))]), u: 0, fps: Math.max(3, Math.min(24, n / 6)), all: a.length, back }; setPlay(false); camButtons(); tlMarks();
  $('title').textContent = 'Timelapse'; $('text').textContent = (smooth ? 'Smooth: the head drives to the same spot at X 235, Y 200 before every picture, except with the soft filament of tool 6. ' : 'Normal: the picture is taken wherever the head is, so the print is never held up. ') + `One picture per layer, ${a.length} in total` + (n < a.length ? `, of which ${n} are shown here.` : '.');
}
function stopTL() { if (!TL) return; [t] = TL.back; const p = TL.back[1]; TL = null; saidAt = -1; setPlay(p); camButtons(); tlMarks(); }
function tlMarks() { $('tl-go').textContent = TL ? 'Stop the timelapse' : 'Watch the timelapse'; $('tl-smooth').setAttribute('aria-pressed', smooth); $('tl-normal').setAttribute('aria-pressed', !smooth); $('tl').hidden = prog !== 'print' && !(prog === 'file' && P === FP); }
$('tl-go').onclick = () => TL ? stopTL() : startTL(); for (const [k, v] of [['smooth', true], ['normal', false]]) $('tl-' + k).onclick = () => { smooth = v; if (TL) startTL(); else tlMarks(); dirty = true; };
function stepTL(dt) {
  const n = TL.at.length; TL.u += dt * TL.fps; if (TL.u > n + TL.fps * 2) TL.u = 0; // the last picture stays for two seconds
  const i = Math.min(n - 1, Math.floor(TL.u)); if (i !== TL.i) { TL.i = i; t = TL.at[i]; dirty = true; }
}
const tlState = () => { const s = P.state(t); if (smooth && s.tool !== 5) { s.x = 235; s.y = 200; s.z = Math.min(210, s.z + 0.6); } return s; };

/* ---------- camera ---------- */
const headAt = s => V(s.x - 125, s.y - 125, s.z + 90);
const VIEWS = { // target, camera from target
  front: [() => V(0, 0, 340), [-420, -1350, 420]], open: [() => V(0, 0, 400), [-700, -1300, 520]],
  follow: [headAt, [-150, -330, 300]], docks: [s => V(0, -150, s.z + 120), [-170, -520, 170]],
  print: [() => V((FP.box.x0 + FP.box.x1) / 2 - 125, (FP.box.y0 + FP.box.y1) / 2 - 125, 63 + FP.box.z1 / 2), () => { const k = Math.max(1.1, Math.hypot(FP.box.x1 - FP.box.x0, FP.box.y1 - FP.box.y0, FP.box.z1) / 95); return [-60 * k, -150 * k, 190 * k]; }],
  screen: [() => V(-110, -268, 600), [0, -262, 71]], dock6: [s => V(100, -135, s.z + 125), [-90, -250, 210]], nozzle: [s => V(s.x - 125, s.y - 125, s.z + 72), [-40, -115, 42]],
  wiper: [s => V(122, Math.max(s.y, 145) - 125, 66), [-45, -135, 62]], drop: [s => V(s.x - 125, s.y - 125, s.z + 75), [-80, -300, -25]], rack: [() => V(-20, 0, 640), [-450, -720, 620]],
  dryer: [() => V(100, 40, 680), [520, -650, 380]], filter: [() => V(0, 230, 450), [420, 900, 420]]
};
const aim = V(), from = V(); let camReady = false;
function moveCam(s, dt) {
  let c = P.chapters[0] || { view: 'open' }; for (const q of P.chapters) if (q.t <= t) c = q; if (prog === 'control' || (prog === 'file' && camView)) c = { view: camView };
  else if (P === FP && c.view === 'follow' && speed > 4 && c.name[0] === 'L' && c.name !== 'Level') c = { view: 'print' }; // too fast to follow the head
  const v = VIEWS[c.view] || VIEWS.open, tall = Math.max(1, 1.05 / cam.aspect) * (['open', 'front', 'rack', 'dryer', 'filter', 'screen'].includes(c.view) ? 1 : 0.8);
  // the tubes of the parked tools hang in front of the print, so they step aside for that view
  tubes.forEach((q, i) => { q.m.visible = v !== VIEWS.print || i === s.tool; });
  aim.copy(v[0](s)); from.set(...(v[1].call ? v[1]() : v[1])).multiplyScalar(tall).add(aim); if (c.view === 'follow') from.x = Math.max(from.x, -120); // stay clear of the front left post
  if (c.view === 'nozzle') from.y = Math.max(from.y, -122); // and of the parked tools
  const k = camReady && !calm ? 1 - Math.exp(-dt * 3) : 1; camReady = true;
  const d = ctl.target.distanceTo(aim) + cam.position.distanceTo(from); ctl.target.lerp(aim, k); cam.position.lerp(from, k); return d > 0.3;
}

/* ---------- each frame ---------- */
const view = { cam: true, light: true, panels: false, head: false, tags: false, doors: false, bin: false }, ease = { doors: 0, bin: 0 };
function pose(s) {
  const c = s.c, z = s.z - 139, X = s.x - 125, Y = s.y - 125;
  G.gz.position.z = z; G.beam.position.y = Y; G.head.position.set(X, Y, z);
  gears.forEach(g => { g.position.x = g.userData.s * (7 + 3 * c.gear); g.rotation.y = g.userData.s * (s.tool >= 0 ? c['E' + s.tool] : 0) / 6; g.visible = view.head; });
  tools.forEach((q, i) => {
    const on = i === s.tool; q.g.position.set(on ? X : CFG.dockX[i] - 125, on ? Y : CFG.dockY - 125, z);
    q.hot.emissiveIntensity = Math.max(0, (c['T' + i] - 60) / 180) * 0.9;
    drawTube(i, V(q.g.position.x, q.g.position.y - 7, s.z + 198), c['tip' + i]); spools[i].rotation.x = -(c['E' + i] - c['tip' + i]) / 80;
  });
  parts.flap.rotation.z = (c.flap + 21) * rad; parts.shutter.rotation.y = (c.vent - 90) * rad; parts.lid.rotation.x = -c.lid * rad; G.dlid.position.z = c.dlid;
  parts.doorR.rotation.z = 110 * rad * ease.doors; parts.doorL.rotation.z = -110 * rad * ease.doors; G.bin.position.x = 150 * ease.bin;
  const col = s.tool >= 0 ? TOOLS[s.tool].color : '#fff'; bead.visible = c.blob > 0.01 && s.x > 240 && s.y > 60; drip.visible = c.blob > 0.01 && !bead.visible;
  if (bead.visible) { const r = 5.5 * Math.cbrt(c.blob); bead.material.color.set(col); bead.scale.set(r, r, r * 0.8); bead.position.set(X, c.blobFall ? 38 : Y, 63 + Math.min(s.z, 7) - r * 0.7 - 110 * c.blobFall * c.blobFall); }
  if (drip.visible) { const h = 34 * c.blob; drip.material.color.set(col); drip.scale.set(1, h, 1); drip.position.set(X, Y, s.z + 63 - h / 2); }
  const L = lightNow(); for (const l of strips) l.intensity = 0.95 * L; lamp.emissiveIntensity = 1.6 * L;
  showLines();
}
const TAGS = [['Tool docks', s => V(-40, -190, s.z + 175)], ['Head', s => V(s.x - 125, s.y - 90, s.z + 185)], ['Purge flap', () => V(128, 15, 66)], ['Wiper', () => V(128, 70, 66)], ['Bin', () => V(255, 20, -15)], ['Chamber heater', () => V(-45, 245, 235)], ['Filter', () => V(-60, 252, 480)], ['Dryer', () => V(115, -180, 700)], ['Filament rack', () => V(-90, -210, 700)], ['Screen', () => V(-110, -262, 600)], ['Camera', () => V(152, -212, 480)], ['USB ports', () => V(-174, -258, 480)], ['Cable box', () => V(-243, 138, -20)], ['Chamber light', s => V(195, 0, 409)]];
$('tags').replaceChildren(...TAGS.map(q => { const e = document.createElement('span'); e.textContent = q[0]; return e; }));
const deg = v => Math.round(v) + ' °C', fmt = s => { s = Math.round(s); const m = Math.floor(s / 60); return m + ':' + String(s % 60).padStart(2, '0'); };
let nextText = 0;
function words(s, now) {
  if (TL) { $('clock').textContent = `${layerText()}, printer time ${fmt(t)} of ${fmt(P.length)}`; $('scrub').value = lerpTab(t, 0, 1) / total() * 1000; return; }
  if (prog === 'control') return controlWords(s, now);
  let k = -1; P.says.forEach((q, i) => { if (q.t <= t) k = i; });
  if (k !== saidAt) { saidAt = k; $('title').textContent = P.says[k]?.title ?? ''; $('text').textContent = P.says[k]?.text ?? ''; let c = 0; P.chapters.forEach((q, i) => { if (q.t <= t) c = i; }); [...$('chapters').children].forEach((b, i) => { b.setAttribute('aria-pressed', i === c); if (i === c) $('chapters').scrollTo({ left: b.offsetLeft - $('chapters').offsetLeft - 60, behavior: calm ? 'auto' : 'smooth' }); }); }
  if (now < nextText) return; nextText = now + 120;
  const w = lerpTab(t, 0, 1); if (document.activeElement !== $('scrub') || playing) $('scrub').value = w / total() * 1000;
  const f = P.factor(t); $('clock').textContent = `Printer time ${fmt(t)} of ${fmt(P.length)}` + (f > 1 ? `, this wait is shown ${f} times faster` : '');
  $('n-bed').textContent = deg(s.c.bed); $('n-ch').textContent = deg(s.c.chamber); $('n-dry').textContent = deg(s.c.dryer);
  [...$('tools').children].forEach((b, i) => { b.lastChild.textContent = Math.round(s.c['T' + i]) + '°'; b.setAttribute('aria-pressed', prog === 'load' ? i === loadTool : i === s.tool); });
  whereText(s);
}
function whereText(s) {
  const g = SIM.gap(s); $('where').textContent = `X ${s.x.toFixed(1)}  Y ${s.y.toFixed(1)}  Z ${s.z.toFixed(1)}` + (g.d < 12 ? ` · ${g.a} to ${g.b}: ${Math.max(0, g.d).toFixed(1)} mm` : '');
}
let last = 0, litAt = -1;
function frame(now) {
  requestAnimationFrame(frame); const dt = Math.min(0.1, (now - last) / 1000); last = now;
  if (prog === 'control') {
    C.tick(dt * speed); if (C.light !== litAt) { litAt = C.light; $('v-light').setAttribute('aria-pressed', litAt > 0); } if (C.fresh) { C.fresh = false; P = C.P; setLines(); } t = C.t; dirty = true;
  } else if (TL) stepTL(dt); else if (playing) { let left = dt * speed; const w = lerpTab(t, 0, 1) + left; t = lerpTab(w, 1, 0); if (w >= total()) { t = P.length; setPlay(false); } dirty = true; }
  for (const k of ['doors', 'bin']) { const g = view[k] ? 1 : 0; if (ease[k] !== g) { ease[k] = calm ? g : ease[k] + Math.sign(g - ease[k]) * Math.min(Math.abs(g - ease[k]), dt * 1.2); dirty = true; } }
  const s = prog === 'control' ? C.state() : TL ? tlState() : P.state(t); if (auto && moveCam(s, dt)) dirty = true;
  if (ctl.update()) dirty = true; if (pipOwed && now >= pipNext) dirty = true; if (!dirty) { slow = 0; return; } watchSpeed(now);
  dirty = false; pose(s); moveAir(s.c, playing || prog === 'control' ? dt : 0); words(s, playing || prog === 'control' ? now : nextText); drawScreen(s, now); drawAll(now); if (fileMesh?.visible) fileMesh.instanceMatrix.clearUpdateRanges(); $('cam').hidden = auto || big || !!TL;
  if (view.tags && !big && !TL) { const w = R.domElement.clientWidth, h = R.domElement.clientHeight, used = []; [...$('tags').children].forEach((e, i) => { tmp.copy(TAGS[i][1](s)).project(cam); const px = (tmp.x + 1) / 2 * w, py = (1 - tmp.y) / 2 * h, ok = tmp.z < 1 && Math.abs(tmp.x) < 0.8 && Math.abs(tmp.y) < 0.9 && !used.some(q => Math.abs(q[0] - px) < 95 && Math.abs(q[1] - py) < 24); if (ok) used.push([px, py]); e.style.visibility = ok ? 'visible' : 'hidden'; e.style.transform = `translate(${(tmp.x + 1) / 2 * w}px,${(1 - tmp.y) / 2 * h}px) translate(-50%,-50%)`; }); }
}

/* ---------- offset exercise ---------- */
const err = { x: 0.3, y: -0.2 }, off = { x: 0, y: 0 }; let axis = 'x', pick = 0, tries = 0;
const mm = v => (v > 0.001 ? '+' : v < -0.001 ? '−' : '') + Math.abs(v).toFixed(1) + ' mm', NS = 'http://www.w3.org/2000/svg';
const el = (n, a) => { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); return e; };
function drawOffset() {
  const S = $('comb'), W = S.clientWidth || 340, p = (W - 16) / 11, u = p * 0.45, r = err[axis] + off[axis], out = [];
  for (let k = -5; k <= 5; k++) {
    const x = W / 2 + k * p, h = k === 0 ? 48 : k % 5 === 0 ? 42 : 34;
    if (k === pick) out.push(el('rect', { x: x - p / 2, y: 4, width: p, height: 142, rx: 5, fill: '#bfeed3' }));
    out.push(el('line', { x1: x, x2: x, y1: 68, y2: 68 + h, stroke: '#4c5860', 'stroke-width': 2.5 }));
    const d = Math.max(-0.46 * p, Math.min(0.46 * p, (k * 0.1 + r) * u)); out.push(el('line', { x1: x + d, x2: x + d, y1: 68 - h, y2: 68, stroke: '#c99700', 'stroke-width': 2.5 }));
    const n = el('text', { x, y: 138, 'text-anchor': 'middle', 'font-size': 14, fill: '#15191d' }); n.textContent = k < 0 ? '−' + -k : k; out.push(n);
    const hit = el('rect', { x: x - p / 2, y: 0, width: p, height: 150, fill: 'transparent' }); hit.onclick = () => { pick = k; drawOffset(); }; out.push(hit);
  }
  S.replaceChildren(...out);
  $('kval').textContent = pick ? `Line ${pick < 0 ? '−' + -pick : pick}: move ${mm(pick * 0.1)}` : 'Line 0: no change';
  for (const a of ['x', 'y']) $('ax-' + a).setAttribute('aria-pressed', a === axis);
  // corner close-up, 1 mm = 36 px
  const Q = $('seam'), w = Q.clientWidth || 340, ex = (err.x + off.x) * 36, ey = -(err.y + off.y) * 36, cx = w / 2, o2 = [el('rect', { x: 0, y: 48, width: cx, height: 80, fill: '#9aa6ae' })];
  for (let i = 0; i < 2; i++) o2.push(el('path', { d: `M-60 ${26 - i * 40 + ey}H${cx + 22 + i * 40 + ex}V200`, fill: 'none', stroke: '#e0b21c', 'stroke-width': 38 }));
  Q.replaceChildren(...o2);
  const rx = err.x + off.x, ry = err.y + off.y, done = Math.abs(rx) < 0.01 && Math.abs(ry) < 0.01;
  $('result').textContent = `Saved offset: X ${mm(off.x)}, Y ${mm(off.y)}. ` + (done ? 'The yellow edge now sits exactly around the gray plate. The printer adds this offset every time it picks up tool 6.' : 'The yellow edge is still off, with a gap on one side and an overlap on another.');
}
$('ax-x').onclick = () => { axis = 'x'; pick = 0; drawOffset(); }; $('ax-y').onclick = () => { axis = 'y'; pick = 0; drawOffset(); };
$('k-').onclick = () => { pick = Math.max(-5, pick - 1); drawOffset(); }; $('k+').onclick = () => { pick = Math.min(5, pick + 1); drawOffset(); };
const redo = () => { shown = 0; for (let i = 0; i < lines?.count; i++) placeLine(i, 1); dirty = true; drawOffset(); };
$('save').onclick = () => { off[axis] = Math.round((off[axis] + pick * 0.1) * 10) / 10; pick = 0; redo(); };
$('again').onclick = () => { const L = [[-0.4, 0.3], [0.2, 0.4], [-0.1, -0.3], [0.3, -0.2]][tries++ % 4]; err.x = L[0]; err.y = L[1]; off.x = off.y = 0; pick = 0; redo(); };
const combRO = new ResizeObserver(drawOffset); combRO.observe($('comb'));

/* ---------- controls ---------- */
$('tools').replaceChildren(...TOOLS.map((T, i) => { const b = document.createElement('button'), c = document.createElement('i'), n = document.createElement('span'), d = document.createElement('small'); b.id = 'tool-' + i; b.setAttribute('aria-label', T.name); c.style.background = T.color; n.textContent = 'T' + i; b.append(c, n, d); b.onclick = () => { if (prog === 'control') return pickTool(i); if (prog === 'file') { if (FP?.single) { fileTool = i; replan(); } return; } if (prog === 'load') { loadTool = i; scene('load'); } else { const s = P.state(t); start(SIM.swap(s, s.tool === i ? -1 : i), 'swap'); } setPlay(true); }; return b; }));
for (const s of SCENES) $('s-' + s).onclick = () => { speed = s === 'print' ? 4 : 1; $('speed').textContent = speed + 'x'; scene(s); setPlay(true); if (s === 'file' && FP) fileSpeed(); };
$('go').onclick = () => { if (TL) { stopTL(); return; } if (!playing && t >= P.length) t = 0; setPlay(!playing); dirty = true; };
$('speed').onclick = () => { speed = (prog === 'file' ? { 1: 4, 4: 16, 16: 60, 60: 240, 240: 1 } : { 1: 4, 4: 16, 16: 0.5, 0.5: 1 })[speed] ?? 1; $('speed').textContent = speed + 'x'; };
$('scrub').oninput = e => { const v = e.target.value; if (TL) { stopTL(); e.target.value = v; } t = lerpTab(e.target.value / 1000 * total(), 1, 0); dirty = true; };
/* ---------- printing a G-code file ---------- */
let raw = null, rawName = '', fileTool, loadNo = 0;
const clockText = s => { const m = Math.round(s / 60), h = Math.floor(m / 60); return h ? `${h} h ${m % 60} min` : `${Math.max(1, m)} min`; };
const busy = m => { $('f-busy').hidden = !m; $('f-busy').textContent = m || ''; };
// fast enough to see the whole print in a few minutes
function fileSpeed() { const s = FP.length / 150; speed = [16, 60, 240].find(v => v >= s) ?? 240; if (FP.length < 1200) speed = 4; $('speed').textContent = speed + 'x'; }
async function loadFile(name, get) {
  const no = ++loadNo; busy('Reading ' + name);
  try {
    const text = await GCODE.open(await get(), name); if (no !== loadNo) return;
    const r = await GCODE.parse(text, f => { if (no === loadNo) busy(`Reading ${name}, ${Math.round(f * 100)} %`); }); if (no !== loadNo) return;
    const old = [raw, rawName, fileTool]; raw = r; rawName = name; fileTool = undefined; busy('Planning the print'); await new Promise(q => setTimeout(q, 20)); if (no !== loadNo) return;
    try { replan(); } catch (e) { [raw, rawName, fileTool] = old; throw e; }
    busy('');
  } catch (e) { if (no !== loadNo) return; if (!e.friendly) console.error(e); busy(e.friendly ? `${name}: ${e.message}` : `${name} could not be read.`); }
}
function replan() {
  const p = GCODE.plan(raw, { tool: fileTool, max: matchMedia('(pointer: coarse)').matches ? 60000 : 120000 }); FP = p; buildStrokes(); camView = ''; marks();
  if (!panelsByHand && view.panels) { view.panels = false; showPanels(); }
  start(FP, 'file'); fileSpeed(); setPlay(!calm);
  const b = p.box, len = Object.values(p.used).reduce((a, v) => a + v, 0) / 1000;
  const facts = { 'Print time': clockText(p.printEnd - p.parts[0].P.length), Size: `${(b.x1 - b.x0).toFixed(0)} × ${(b.y1 - b.y0).toFixed(0)} × ${b.z1.toFixed(1)} mm`, Layers: p.layers, Filament: len.toFixed(1) + ' m', Tools: p.tools.map(i => 'T' + i).join(', '), 'Tool changes': p.changes || 0 };
  $('f-name').textContent = rawName; $('f-facts').replaceChildren(...Object.entries(facts).map(([k, v]) => { const d = document.createElement('div'), a = document.createElement('dt'), c = document.createElement('dd'); a.textContent = k; c.textContent = v; d.append(a, c); return d; }));
  $('f-warn').replaceChildren(...p.warn.map(w => { const l = document.createElement('li'); l.textContent = w; return l; }));
}
const openSample = () => loadFile('VNTC badge (sample)', async () => { const q = await fetch('sample.txt'); if (!q.ok) throw new Error('sample ' + q.status); return q.arrayBuffer(); });
const openMine = f => { if (!f) return; if (prog !== 'file') { start(FP || new SIM.Program(SIM.idle()).end(), 'file'); } if (f.size > 2e8) return busy(f.name + ' is over 200 MB, too large for this page.'); loadFile(f.name, () => f.arrayBuffer()); };
$('f-open').onclick = () => $('file').click(); $('file').onchange = e => { openMine(e.target.files[0]); e.target.value = ''; }; $('f-sample').onclick = openSample;
addEventListener('dragover', e => { if ([...e.dataTransfer.types].includes('Files')) { e.preventDefault(); document.body.classList.add('drop'); } });
addEventListener('dragleave', e => { if (!e.relatedTarget) document.body.classList.remove('drop'); });
addEventListener('drop', e => { document.body.classList.remove('drop'); if (e.dataTransfer.files.length && $('load').hidden) openMine(e.dataTransfer.files[0]); if ([...e.dataTransfer.types].includes('Files')) e.preventDefault(); });

/* ---------- control mode ---------- */
const CAMS = { follow: 'Head', open: 'Whole machine', nozzle: 'Nozzle', docks: 'Docks', wiper: 'Wiper', print: 'Print', screen: 'Screen' }, STEPS = [0.1, 1, 10, 50];
let step = 10, lay = false;
const button = (id, text, f) => { const b = document.createElement('button'); b.id = id; b.type = 'button'; b.textContent = text; b.onclick = f; return b; };
const send = (g, o) => { C.send(g, o); nextText = 0; };
const jog = (a, d) => send(`G1 ${a}${d * step} F${a === 'Z' ? 900 : 6000}`, { jog: 1, lay: lay && a !== 'Z' });
function pickTool(i) {
  if (C.state().tool === i) return send('PARK_TOOL');
  // a cold tool is heated first, as the printer's own screen does
  if (C.state().homed && !C.stopped && C.temp['T' + i] < 170 && C.goal['T' + i] < 170) send(`M104 T${i} S${TOOLS[i].temp}`);
  send('T' + i);
}
for (const [id, a, d] of [['xm', 'X', -1], ['xp', 'X', 1], ['ym', 'Y', -1], ['yp', 'Y', 1], ['zm', 'Z', -1], ['zp', 'Z', 1]]) $('j-' + id).onclick = () => jog(a, d);
$('j-c').onclick = () => send('G90\nG1 X125 Y118 F6000'); $('j-06').onclick = () => send('G90\nG1 Z0.6 F900');
$('steps').append(...STEPS.map(v => button('st-' + String(v).replace('.', '_'), v, () => { step = v; marks(); })));
$('cams').append(...Object.entries(CAMS).map(([k, n]) => button('cm-' + k, n, () => { camView = prog === 'file' && camView === k ? '' : k; auto = true; dirty = true; marks(); })));
$('airs').append(...[['OFF', 'Off'], ['HEAT', 'Recirculate'], ['FILTER', 'Clean'], ['COOL', 'Blow out']].map(([k, n]) => button('air-' + k, n, () => send('AIR_MODE MODE=' + k))));
function marks() { for (const v of STEPS) $('st-' + String(v).replace('.', '_')).setAttribute('aria-pressed', v === step); for (const k in CAMS) $('cm-' + k).setAttribute('aria-pressed', k === camView); $('e-lay').setAttribute('aria-pressed', lay); $('cm-print').hidden = prog !== 'file'; }
marks();
$('c-stop').onclick = () => send(C.stopped ? 'FIRMWARE_RESTART' : 'M112'); $('c-home').onclick = () => send('G28'); $('c-cancel').onclick = () => { C.cancel(); C.note('Stopped waiting.'); };
$('c-speed').onclick = () => { speed = { 1: 4, 4: 16, 16: 1 }[speed] ?? 1; $('c-speed').textContent = speed + 'x'; };
for (const [id, e] of [['10', 10], ['30', 30], ['m1', -1]]) $('e-' + id).onclick = () => send(`G1 E${e} F300`, { jog: 1 });
$('e-lay').onclick = () => { lay = !lay; marks(); }; $('e-clear').onclick = () => { C.clearBed(); };
$('m-level').onclick = () => send('BED_LEVEL'); $('m-clean').onclick = () => send('CLEAN_NOZZLE'); $('m-park').onclick = () => send('PARK_TOOL'); $('m-off').onclick = () => send('TURN_OFF_HEATERS');
$('m-fan').onclick = () => send(C.fan ? 'M107' : 'M106 S255');
const HEATERS = Object.keys(CONTROL.HEAT), START = { bed: 80, chamber: 45, dryer: 50 }, OUT = {};
const setHeat = (k, v) => send(k === 'bed' ? `M140 S${v}` : k === 'chamber' ? `M141 S${v}` : k === 'dryer' ? (v ? `DRY_START TEMP=${v}` : 'DRY_STOP') : `M104 ${k} S${v}`);
$('heat').append(...HEATERS.map(k => {
  const row = document.createElement('div'), n = document.createElement('span'), o = document.createElement('output'), f = document.createElement('input'), T = TOOLS[+k[1]];
  if (T) { const c = document.createElement('i'); c.style.background = T.color; n.append(c); } n.append(CONTROL.HEAT[k].name);
  f.type = 'number'; f.id = 'h-' + k; f.min = 0; f.max = CONTROL.HEAT[k].max; f.value = START[k] ?? T.temp; f.inputMode = 'numeric'; f.setAttribute('aria-label', CONTROL.HEAT[k].name + ' target in °C');
  const b = button('hb-' + k, 'Heat', () => setHeat(k, C.goal[k] ? 0 : +f.value || 0)); f.onchange = () => { if (C.goal[k]) setHeat(k, +f.value || 0); };
  OUT[k] = [o, b]; row.append(n, o, f, b); return row;
}));
$('cmdform').onsubmit = e => { e.preventDefault(); const v = $('cmd').value.trim(); if (!v) return; past.push(v); pastAt = past.length; send(v); $('cmd').value = ''; };
const past = []; let pastAt = 0;
$('cmd').onkeydown = e => { const d = { ArrowUp: -1, ArrowDown: 1 }[e.key]; if (!d || !past.length) return; e.preventDefault(); pastAt = Math.max(0, Math.min(past.length, pastAt + d)); $('cmd').value = past[pastAt] ?? ''; };
addEventListener('keydown', e => {
  const k = { ArrowLeft: ['X', -1], ArrowRight: ['X', 1], ArrowUp: ['Y', 1], ArrowDown: ['Y', -1], PageUp: ['Z', 1], PageDown: ['Z', -1] }[e.key];
  if (prog !== 'control' || !k || e.ctrlKey || e.altKey || e.metaKey || /INPUT|TEXTAREA/.test(e.target.tagName) || e.target.id === 'log') return;
  e.preventDefault(); if (!e.repeat || !C.busy) jog(...k);
});
function showControl(on) {
  for (const id of ['ctl-a', 'ctl-b']) $(id).hidden = !on; for (const id of ['playbox', 'chapters', 'nums', 'offset']) $(id).hidden = on; if (!on) $('alert').hidden = true;
  if (on) { $('toolslabel').textContent = 'Tap a tool to pick it up, tap it again to park it'; speed = 1; $('c-speed').textContent = '1x'; nextText = 0; C.changed = true; }
}
function controlWords(s, now) {
  if (now < nextText) return; nextText = now + 120;
  const [a, b] = C.status(); if ($('title').textContent !== a) $('title').textContent = a; if ($('text').textContent !== b) $('text').textContent = b;
  [...$('tools').children].forEach((q, i) => { q.lastChild.textContent = Math.round(s.c['T' + i]) + '°'; q.setAttribute('aria-pressed', i === s.tool); });
  for (const k of HEATERS) { const g = C.goal[k], [o, q] = OUT[k]; o.textContent = Math.round(C.temp[k]) + (g ? ' / ' + g : '') + '°'; const w = g ? 'Off' : 'Heat'; if (q.textContent !== w) q.textContent = w; q.setAttribute('aria-pressed', !!g); }
  for (const k in CONTROL.AIR) $('air-' + k).setAttribute('aria-pressed', C.air === k); $('m-fan').setAttribute('aria-pressed', C.fan > 0);
  $('c-stop').textContent = C.stopped ? 'Restart' : 'Emergency stop'; $('c-stop').classList.toggle('off', C.stopped); $('c-cancel').hidden = !C.block;
  if (C.changed) { C.changed = false; $('log').replaceChildren(...C.log.map(l => { const d = document.createElement('div'); d.className = l.kind; d.textContent = l.text; return d; })); $('log').scrollTop = 1e6; }
  $('alert').hidden = !C.error; if ($('alert').textContent !== C.error) $('alert').textContent = C.error || '';
  whereText(s);
}
$('cam').onclick = () => { auto = true; dirty = true; };
for (const k of Object.keys(view)) $('v-' + k).onclick = () => {
  if (k === 'light' && prog === 'control') { send(`SET_PIN PIN=chamber_light VALUE=${C.light ? 0 : 1}`); return; }
  view[k] = !view[k]; $('v-' + k).setAttribute('aria-pressed', view[k]);
  if (k === 'panels') { panelsByHand = true; showPanels(); }
  if (k === 'head') for (const m of headMats) { m.transparent = view.head; m.opacity = view.head ? 0.16 : 1; m.depthWrite = !view.head; m.needsUpdate = true; }
  if (k === 'cam') big = false; if (k === 'tags' || k === 'cam') camButtons(); dirty = true;
};

/* ---------- picture quality: sharp with shadows, and simpler when the device can't keep up ---------- */
let key, quality = 2, fixedQuality = false, slow = 0, seen = 0;
function setQuality(q) { quality = q; R.setPixelRatio(Math.min(devicePixelRatio, [1, 1.5, 2][q])); key.castShadow = q > 1; const s = $('stage'); if (s.clientWidth) R.setSize(s.clientWidth, s.clientHeight, false); dirty = true; }
function watchSpeed(now) { const d = now - seen; seen = now; if (d > 1000) return; slow = slow * 0.95 + d * 0.05; if (quality && !fixedQuality && slow > 48) { slow = 0; setQuality(quality - 1); } }
function makeFloor() { // the table, fading into the background
  const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'), g = x.createRadialGradient(128, 128, 20, 128, 128, 128); g.addColorStop(0, '#fff'); g.addColorStop(0.35, '#999'); g.addColorStop(1, '#000'); x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  floorMat = new THREE.Mesh(new THREE.CircleGeometry(1800, 48), paint('#4a5661', { transparent: true, alphaMap: new THREE.CanvasTexture(c), roughness: 0.9, depthWrite: false })); floorMat.position.set(0, 40, -95); floorMat.receiveShadow = true; floorMat.renderOrder = -1; scene3.add(floorMat);
}

/* ---------- start ---------- */
async function getData() {
  const r = await fetch('machine.json'); if (!r.ok) throw new Error('machine.json ' + r.status);
  const rd = r.body.getReader(), got = []; let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; got.push(value); n += value.length; $('loadtext').textContent = `Loading the machine, ${Math.min(99, Math.round(n / 36131))} %`; }
  return JSON.parse(await new Blob(got).text());
}
async function boot(d = {}) {
  try {
    R = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  } catch { $('loadtext').textContent = 'This browser cannot show 3D. Try Chrome on your phone or computer.'; return; }
  R.toneMapping = THREE.NeutralToneMapping; R.shadowMap.type = THREE.PCFSoftShadowMap; R.shadowMap.enabled = true; $('stage').prepend(R.domElement);
  scene3 = new THREE.Scene(); scene3.background = new THREE.Color('#262e35'); cam = new THREE.PerspectiveCamera(35, 1, 5, 6000); cam.up.set(0, 0, 1);
  const pm = new THREE.PMREMGenerator(R); scene3.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; scene3.environmentIntensity = 0.38; scene3.environmentRotation.x = Math.PI / 2; pm.dispose();
  key = new THREE.DirectionalLight('#fff', 1.9); key.position.set(-500, -900, 1300); key.target.position.set(0, 0, 300); scene3.add(key, key.target); key.shadow.mapSize.set(2048, 2048); key.shadow.normalBias = 2; key.shadow.bias = -0.0004; key.shadow.radius = 4; Object.assign(key.shadow.camera, { left: -620, right: 620, top: 720, bottom: -720, near: 300, far: 2900 });
  const fill = new THREE.DirectionalLight('#dfe9f2', 0.7); fill.position.set(700, 500, 700); scene3.add(fill, new THREE.HemisphereLight('#ffffff', '#59636c', 0.3));
  makeFloor(); makeEye(); const ask = new URLSearchParams(location.search).get('quality'); setQuality(ask ? +ask : matchMedia('(pointer: coarse)').matches || innerWidth < 700 ? 1 : 2); if (ask) fixedQuality = true;
  scene3.add(root); ctl = new OrbitControls(cam, R.domElement); ctl.enableDamping = !calm; ctl.minDistance = 40; ctl.maxDistance = 4000; ctl.addEventListener('start', () => { auto = false; dirty = true; });
  const stageRO = new ResizeObserver(() => { const s = $('stage'); if (!s.clientWidth) return; R.setSize(s.clientWidth, s.clientHeight, false); cam.aspect = s.clientWidth / s.clientHeight; cam.updateProjectionMatrix(); camButtons(); }); stageRO.observe($('stage'));
  try { build(await getData()); } catch (e) { console.error(e); $('loadtext').textContent = 'The machine did not load. Reload the page to try again.'; return; }
  if (d.off) { Object.assign(err, d.err); Object.assign(off, d.off); }
  if (d.control) { C = new CONTROL.Control(d.control); $('cmd').value = d.cmd || ''; }
  loadTool = d.loadTool ?? 5; scene(SCENES.includes(d.prog) ? d.prog : 'print'); if (prog !== 'control' && prog !== 'file') t = Math.min(d.t || 0, P.length); setPlay(d.prog ? !!d.playing : playing); drawOffset();
  $('load').hidden = true; window.claude?.hot?.snapshot?.(() => ({ prog: prog === 'swap' ? 'print' : prog, t: prog === 'swap' || prog === 'control' ? 0 : t, control: C?.save(), cmd: $('cmd').value, playing, loadTool, err, off }));
  requestAnimationFrame(n => { last = n; frame(n); });
}
if (window.claude?.hot?.ready) window.claude.hot.ready(boot); else boot(window.claude?.hot?.data ?? {});
