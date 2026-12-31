// VNTC machine simulation: printing a G-code file. Reads the file, adds the machine's own start, tool changes and
// finish, and works out the timing. No drawing in here, so it can be tested on its own.
(function (root) {
  const S = root.SIM || require('./sim.js'), { CFG, TOOLS, Program, idle } = S;
  const AREA = { x0: 0, x1: 240, y0: 30, y1: 235, z1: 205 }; // where a print may stand with the docks and the purge station
  const VMAX = 300, ACC = 3000, CORNER = 5, TPU = { v: 60, a: 1000 };
  const fail = m => { throw Object.assign(new Error(m), { friendly: true }); };

  class List { // a typed array that grows
    constructor(T, n = 65536) { this.T = T; this.a = new T(n); this.n = 0; }
    push(v) { if (this.n === this.a.length) { const b = new this.T(this.n * 2); b.set(this.a); this.a = b; } this.a[this.n++] = v; }
    done() { return this.a.slice(0, this.n); }
  }

  /* ---- opening the file ---- */
  // A .gcode, or a sliced .gcode.3mf (a zip with the G-code inside)
  async function open(buf, name = '') {
    const b = new Uint8Array(buf), s4 = String.fromCharCode(...b.slice(0, 5));
    if (s4.startsWith('GCDE')) fail('This is a binary G-code file. In PrusaSlicer, open Printer settings, turn off "Supports binary G-code", and export again.');
    if (s4.startsWith('PK')) return unzip(b);
    if (/\.stl$|\.step$|\.stp$|\.obj$/i.test(name) || /^solid/.test(s4)) fail('This is a 3D model, not G-code. Open it in your slicer, slice it, and export the G-code.');
    if (b.slice(0, 4000).includes(0)) fail('This file is not text G-code.');
    return new TextDecoder().decode(b);
  }
  async function unzip(b) {
    const d = new DataView(b.buffer, b.byteOffset, b.byteLength); let e = b.length - 22; while (e >= 0 && d.getUint32(e, true) !== 0x06054b50) e--;
    if (e < 0) fail('This zip file is damaged.');
    let p = d.getUint32(e + 16, true); const all = [];
    for (let i = d.getUint16(e + 10, true); i > 0; i--) {
      if (d.getUint32(p, true) !== 0x02014b50) break;
      const nl = d.getUint16(p + 28, true); all.push({ name: new TextDecoder().decode(b.subarray(p + 46, p + 46 + nl)), how: d.getUint16(p + 10, true), size: d.getUint32(p + 20, true), full: d.getUint32(p + 24, true), at: d.getUint32(p + 42, true) });
      p += 46 + nl + d.getUint16(p + 30, true) + d.getUint16(p + 32, true);
    }
    const f = all.filter(q => /\.gcode$/i.test(q.name)).sort((x, y) => x.name.localeCompare(y.name))[0];
    if (!f) fail('This 3MF project is not sliced yet. In your slicer, slice the plate and export the G-code.');
    if (f.full > 2e8) fail('The G-code inside is over 200 MB, too large for this page.');
    const from = f.at + 30 + d.getUint16(f.at + 26, true) + d.getUint16(f.at + 28, true), raw = b.subarray(from, from + f.size);
    if (f.how === 0) return new TextDecoder().decode(raw);
    if (f.how !== 8) fail('This zip file uses a compression this page cannot read.');
    return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text();
  }

  /* ---- reading the lines ---- */
  async function parse(text, progress) {
    const X = new List(Float32Array), Y = new List(Float32Array), Z = new List(Float32Array), F = new List(Float32Array), E = new List(Float32Array), T = new List(Uint8Array), A = new List(Uint16Array), IN = new List(Uint8Array);
    const heat = {}, warn = new Set(), used = new Set(); let bed = 0, chamber = 0, dia = 1.75;
    // slicers mark their own start, end and tool change code as "Custom". The VNTC does those parts its own way
    const marked = /^;\s*(TYPE|FEATURE|LAYER_CHANGE|CHANGE_LAYER|LAYER):?/m.test(text); let skip = marked, infill = 0;
    let x = 0, y = 0, z = 0, e = 0, f = 60, a = ACC, tool = 0, abs = true, absE = true, k = 1, at = 0, lines = 0, known = false;
    const q = {}, word = /([A-Z])\s*([-+]?(?:\d+\.?\d*|\.\d+))/g;
    const put = de => { X.push(x); Y.push(y); Z.push(z); F.push(f); E.push(de); T.push(tool); A.push(a); IN.push(infill); };
    const list = m => m.split(/[,;]/).map(Number);
    while (at < text.length) {
      let end = text.indexOf('\n', at); if (end < 0) end = text.length; let l = text.slice(at, end); at = end + 1;
      if (++lines % 40000 === 0 && progress) { progress(at / text.length); await new Promise(r => setTimeout(r)); }
      const c = l.indexOf(';');
      if (c >= 0) {
        const n = l.slice(c + 1).trim(); l = l.slice(0, c); let m;
        if ((m = /^(?:TYPE|FEATURE):\s*(.*)/.exec(n))) { skip = /custom/i.test(m[1]); infill = /sparse infill|internal infill|^fill$/i.test(m[1]) ? 1 : 0; }
        else if (/^(LAYER_CHANGE|CHANGE_LAYER|LAYER:\s*-?\d+)/.test(n)) skip = false;
        else if ((m = /^filament_diameter\s*[=:]\s*([\d.]+)/.exec(n))) dia = +m[1] || dia;
        else if ((m = /^(?:nozzle_temperature|temperature)\s*=\s*([\d.,;\s]+)$/.exec(n))) list(m[1]).forEach((v, i) => { if (v > 0) heat[i] ??= v; });
        else if ((m = /^(?:bed_temperature|first_layer_bed_temperature|hot_plate_temp)\s*=\s*([\d.]+)/.exec(n))) bed = bed || +m[1];
      }
      l = l.trim(); if (!l) continue; l = l.toUpperCase().replace(/^N\d+\s*/, '').replace(/\*\d+$/, '');
      const head = /^([GMT])\s*(\d+)(?:\.\d+)?/.exec(l);
      if (!head) { let m; if (/^(PRINT_START|START_PRINT)/.test(l)) { if ((m = /BED\w*=([\d.]+)/.exec(l))) bed = +m[1]; if ((m = /CHAMBER\w*=([\d.]+)/.exec(l))) chamber = +m[1]; if ((m = /(?:TEMP|EXTRUDER|HOTEND)\w*=([\d.]+)/.exec(l.replace(/\w*(BED|CHAMBER)\w*=[\d.]+/g, '')))) heat[tool] = +m[1]; if ((m = /TOOL=(\d+)/.exec(l))) tool = Math.min(5, +m[1]); } continue; }
      const n = +head[2], g = head[1];
      if (g === 'T') { if (n < 6) tool = n; else if (n < 32) fail(`This file uses T${n}, but the machine has T0 to T5.`); continue; }
      for (const key in q) delete q[key]; word.lastIndex = head[0].length; for (let m; (m = word.exec(l));) q[m[1]] = +m[2];
      if (g === 'M') {
        if ((n === 104 || n === 109) && (q.S ?? q.R) > 0) { const i = q.T ?? tool; if (i < 6) heat[i] = Math.max(heat[i] || 0, q.S ?? q.R); }
        else if ((n === 140 || n === 190) && (q.S ?? q.R) > 0) bed = Math.max(bed, q.S ?? q.R);
        else if ((n === 141 || n === 191) && q.S > 0) chamber = Math.max(chamber, q.S);
        else if (n === 82) absE = true; else if (n === 83) absE = false;
        else if (n === 204) { const v = q.S ?? q.P; if (v > 0) a = Math.min(ACC, v); }
        else if (n === 600) warn.add('The file has a manual filament change (M600). It is skipped here.');
        continue;
      }
      if (n === 20) k = 25.4; else if (n === 21) k = 1; else if (n === 90) abs = true; else if (n === 91) abs = false;
      else if (n === 28) { if (!('X' in q || 'Y' in q || 'Z' in q)) x = y = 0; known = true; }
      else if (n === 92) { if ('E' in q) e = q.E * k; if ('X' in q || 'Y' in q || 'Z' in q) warn.add('The file changes its own coordinates (G92 X, Y or Z). That is ignored here.'); }
      else if (n <= 3) {
        if (q.F > 0) f = Math.min(VMAX, Math.max(0.5, q.F * k / 60));
        const x0 = x, y0 = y, z0 = z, nx = 'X' in q ? q.X * k + (abs ? 0 : x) : x, ny = 'Y' in q ? q.Y * k + (abs ? 0 : y) : y, nz = 'Z' in q ? q.Z * k + (abs ? 0 : z) : z;
        let de = 0; if ('E' in q) { const v = q.E * k; if (absE && abs) { de = v - e; e = v; } else { de = v; e += v; } }
        if (![nx, ny, nz, de].every(Number.isFinite)) continue;
        if (n > 1) {
          let ci = (q.I || 0) * k, cj = (q.J || 0) * k;
          if ('R' in q && !('I' in q) && !('J' in q)) { const dx = nx - x0, dy = ny - y0, d = Math.hypot(dx, dy) || 1, r = q.R * k, h = Math.sqrt(Math.max(0, r * r - d * d / 4)) * ((n === 2) === (r > 0) ? 1 : -1); ci = dx / 2 + h * dy / d; cj = dy / 2 - h * dx / d; }
          const r = Math.hypot(ci, cj), a0 = Math.atan2(-cj, -ci); let sweep = Math.atan2(ny - y0 - cj, nx - x0 - ci) - a0;
          if (n === 2) { while (sweep >= -1e-6) sweep -= 2 * Math.PI; } else while (sweep <= 1e-6) sweep += 2 * Math.PI;
          const parts = r > 1e-4 ? Math.max(1, Math.min(200, Math.ceil(Math.abs(sweep) * r / Math.max(0.3, Math.min(2, Math.sqrt(r) / 1.6))))) : 1;
          for (let i = 1; i < parts; i++) { const w = a0 + sweep * i / parts; x = x0 + ci + r * Math.cos(w); y = y0 + cj + r * Math.sin(w); z = z0 + (nz - z0) * i / parts; if (!skip) put(de / parts); }
          x = nx; y = ny; z = nz; if (!skip) { put(de / parts); if (de > 0) used.add(tool); } continue;
        }
        x = nx; y = ny; z = nz; if (skip || (x === x0 && y === y0 && z === z0 && !de)) continue;
        put(de); if (de > 0) used.add(tool);
      }
    }
    if (!X.n) fail('No moves were found in this file. Is it really G-code?');
    return trim({ n: X.n, X: X.done(), Y: Y.done(), Z: Z.done(), F: F.done(), E: E.done(), T: T.done(), A: A.done(), IN: IN.done(), heat, bed, chamber, dia, warn: [...warn], marked, lines });
  }
  const laying = (r, i) => i > 0 && r.E[i] > 0 && Math.hypot(r.X[i] - r.X[i - 1], r.Y[i] - r.Y[i - 1]) > 0.01;
  // keep only the print itself: drop the travel before it, a purge line in front of the docks, and everything after it
  function trim(r) {
    let a = 1, b = r.n - 1; while (a < r.n && !laying(r, a)) a++; while (b > a && !laying(r, b)) b--;
    if (a >= r.n) fail('This file moves the head but never lays filament.');
    if (!r.marked) {
      let c = a; while (c < b && r.Y[c] < AREA.y0 && c - a < 60) c++;
      let rest = Infinity; for (let i = c; i <= b; i++) if (laying(r, i)) rest = Math.min(rest, r.Y[i], r.Y[i - 1]);
      if (c > a && rest >= AREA.y0) { a = c; while (a < b && !laying(r, a)) a++; }
    }
    a--; for (const k of ['X', 'Y', 'Z', 'F', 'E', 'T', 'A', 'IN']) r[k] = r[k].slice(a, b + 1); r.n = b - a + 1; r.E[0] = 0;
    const box = r.box = { x0: Infinity, x1: -Infinity, y0: Infinity, y1: -Infinity, z0: Infinity, z1: -Infinity }; r.tools = [];
    for (let i = 1; i < r.n; i++) if (laying(r, i)) {
      for (const j of [i, i - 1]) { box.x0 = Math.min(box.x0, r.X[j]); box.x1 = Math.max(box.x1, r.X[j]); box.y0 = Math.min(box.y0, r.Y[j]); box.y1 = Math.max(box.y1, r.Y[j]); }
      box.z0 = Math.min(box.z0, r.Z[i]); box.z1 = Math.max(box.z1, r.Z[i]); if (!r.tools.includes(r.T[i])) r.tools.push(r.T[i]);
    }
    return r;
  }

  /* ---- planning the print ---- */
  // opt.tool: which tool prints a file that needs only one. opt.max: how many strokes to draw at most
  function plan(r, opt = {}) {
    const b = r.box, w = b.x1 - b.x0, d = b.y1 - b.y0, warn = [...r.warn], n = r.n;
    if (w > AREA.x1 - AREA.x0 + 0.5 || d > AREA.y1 - AREA.y0 + 0.5) fail(`This print is ${w.toFixed(0)} × ${d.toFixed(0)} mm. The machine has room for 240 × 205 mm.`);
    if (b.z1 > AREA.z1) fail(`This print is ${b.z1.toFixed(0)} mm tall. The machine has room for ${AREA.z1} mm.`);
    let dx = 0, dy = 0;
    if (b.x0 < AREA.x0 - 0.3 || b.x1 > AREA.x1 + 0.3 || b.y0 < AREA.y0 - 0.3 || b.y1 > AREA.y1 + 0.3) {
      dx = (AREA.x0 + AREA.x1 - b.x0 - b.x1) / 2; dy = (AREA.y0 + AREA.y1 - b.y0 - b.y1) / 2;
      warn.push(`The file prints at X ${b.x0.toFixed(0)} to ${b.x1.toFixed(0)}, Y ${b.y0.toFixed(0)} to ${b.y1.toFixed(0)}, where the docks or the purge station are in the way. I moved it to the middle. For the real printer, place it at X 0 to 240 and Y 30 to 235 in the slicer.`);
    }
    const lo = Math.min(...[b.z0]); if (lo > 2) warn.push('The first layer is far above the bed.');
    const one = r.tools.length === 1, map = i => one ? opt.tool ?? r.tools[0] : i, tools = one ? [map(r.tools[0])] : r.tools;
    const X = new Float32Array(n), Y = new Float32Array(n), Z = new Float32Array(n);
    for (let i = 0; i < n; i++) { X[i] = Math.max(0, Math.min(CFG.station.inX + 25, r.X[i] + dx)); Y[i] = Math.max(CFG.frontClear + 1, Math.min(CFG.max.y, r.Y[i] + dy)); Z[i] = Math.max(0.05, Math.min(CFG.max.z, r.Z[i])); }

    // speeds, planned ahead the way Klipper does it: slow for sharp corners, fast through gentle ones
    const V0 = new Float32Array(n + 1), VC = new Float32Array(n), AC = new Float32Array(n), LEN = new Float32Array(n), DUR = new Float32Array(n);
    let px = 0, py = 0, pz = 0;
    for (let i = 1; i < n; i++) {
      const ax = X[i] - X[i - 1], ay = Y[i] - Y[i - 1], az = Z[i] - Z[i - 1], L = Math.hypot(ax, ay, az), t = map(r.T[i]); LEN[i] = L;
      let v = Math.min(r.F[i], VMAX), a = Math.min(ACC, r.A[i]); if (t === 5) { v = Math.min(v, TPU.v); a = Math.min(a, TPU.a); }
      if (L > 1e-6 && Math.abs(az) > 1e-6) { v = Math.min(v, CFG.vz * L / Math.abs(az)); a = Math.min(a, CFG.az * L / Math.abs(az)); }
      VC[i] = v; AC[i] = a; let j = 0;
      if (L > 1e-6) {
        const ux = ax / L, uy = ay / L, uz = az / L;
        if (i > 1 && LEN[i - 1] > 1e-6 && r.T[i] === r.T[i - 1]) {
          const cos = -(ux * px + uy * py + uz * pz);
          if (cos < 0.999999) { const s = Math.sqrt(0.5 * (1 - cos)), R = s > 0.999999 ? Infinity : CORNER * CORNER * (Math.SQRT2 - 1) / a * s / (1 - s); j = Math.min(v, VC[i - 1], Math.sqrt(R * a)); }
        }
        px = ux; py = uy; pz = uz;
      }
      V0[i] = j;
    }
    for (let i = n - 1; i > 0; i--) V0[i] = Math.min(V0[i], Math.sqrt(V0[i + 1] ** 2 + 2 * AC[i] * LEN[i]));
    for (let i = 1; i < n; i++) V0[i + 1] = Math.min(V0[i + 1], Math.sqrt(V0[i] ** 2 + 2 * AC[i] * LEN[i]));
    for (let i = 1; i < n; i++) {
      const L = LEN[i], a = AC[i], v0 = V0[i], v1 = V0[i + 1];
      if (L < 1e-6) { DUR[i] = Math.abs(r.E[i]) / Math.max(1, Math.min(r.F[i], 60)); continue; }
      const vc = VC[i] = Math.max(0.1, Math.min(VC[i], Math.sqrt((v0 * v0 + v1 * v1) / 2 + a * L))), up = Math.max(0, vc - v0) / a, dn = Math.max(0, vc - v1) / a;
      DUR[i] = up + dn + Math.max(0, L - (v0 + vc) / 2 * up - (v1 + vc) / 2 * dn) / vc;
    }

    // layers: a new one starts where filament is laid at a new height
    const LAY = new Uint16Array(n), lz = []; let last = -9;
    for (let i = 1; i < n; i++) { if (r.E[i] > 0 && Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]) > 0.01 && Math.abs(Z[i] - last) > 0.035) { last = Z[i]; if (lz.length < 65000) lz.push(last); } LAY[i] = Math.max(1, lz.length); }
    const hs = lz.map((q, i) => { let p = i - 1; while (p >= 0 && lz[p] >= q - 0.03) p--; return Math.max(0.05, Math.min(0.6, q - (p < 0 ? 0 : lz[p]))); });

    return new FilePrint({ r, X, Y, Z, V0, VC, AC, LEN, DUR, LAY, lz, hs, map, tools, warn, max: opt.max || 120000, box: { x0: b.x0 + dx, x1: b.x1 + dx, y0: b.y0 + dy, y1: b.y1 + dy, z1: b.z1 } });
  }

  // Same shape as Program in sim.js, but a long print is kept in plain number arrays
  class FilePrint {
    constructor(q) {
      Object.assign(this, q); const { r } = q, n = r.n;
      this.parts = []; this.says = []; this.chapters = []; this.rush = []; this.lines = []; this.length = 0;
      this.TIME = new Float64Array(n + 1); this.CE = new Float64Array(n); this.used = {}; this.single = r.tools.length === 1;
      this.layers = q.lz.length; this.begin();
      let i = 1, shown = 0; const step = Math.max(1, Math.ceil(this.layers / 8));
      while (i < n) {
        const from = i, tool = q.map(r.T[i]); let k = i; while (k < n && r.T[k] === r.T[from]) k++;
        // a tool that lays nothing here is not worth picking up
        let lays = false; for (let m = from; m < k && !lays; m++) lays = r.E[m] > 0;
        if (tool !== this.end.tool && lays) this.change(tool, from);
        const t0 = this.length; let t = t0, e = 0;
        for (let m = from; m < k; m++) {
          this.TIME[m] = t;
          if (q.LAY[m] > shown) { shown = q.LAY[m]; if (shown === 1 || (shown - 1) % step === 0) this.chapters.push({ t, name: 'Layer ' + shown, view: 'follow' }); this.says.push({ t, title: `Layer ${shown} of ${this.layers}`, text: `Z ${q.lz[shown - 1].toFixed(2)} mm, layer height ${q.hs[shown - 1].toFixed(2)} mm. Printing with ${TOOLS[tool].name} at ${this.temp(tool)} °C.` }); }
          e += r.E[m]; this.CE[m] = e; t += q.DUR[m];
        }
        const c = this.end.c; this.parts.push({ t0, i0: from, i1: k, c, tool }); this.length = t; this.used[tool] = (this.used[tool] || 0) + e;
        this.end = { x: q.X[k - 1], y: q.Y[k - 1], z: q.Z[k - 1], tool: this.end.tool, homed: true, c: { ...c, ['E' + tool]: c['E' + tool] + e } }; i = k;
      }
      this.TIME[n] = this.length; this.printEnd = this.length; this.finish(); this.strokes();
    }
    temp(i) { const h = this.r.heat, v = this.single ? h[this.r.tools[0]] : h[i]; return Math.round(Math.max(170, Math.min(i === 5 ? 245 : 265, v || TOOLS[i].temp))); }
    add(P) {
      P.end(); const o = this.length, sh = l => l.map(q => ({ ...q, t: q.t + o }));
      this.says.push(...sh(P.says)); this.chapters.push(...sh(P.chapters)); this.rush.push(...P.rush.map(q => ({ a: q.a + o, b: q.b + o, k: q.k })));
      this.parts.push({ t0: o, P }); this.length += P.length; this.end = P.state(P.length);
    }
    begin() {
      const P = new Program(idle()), bed = Math.min(115, Math.round(this.r.bed || 60)), ch = Math.min(45, this.r.chamber), b = this.box;
      if (this.r.chamber > 45) this.warn.push(`The file asks for a ${this.r.chamber} °C chamber. The limit is 45 °C while the printed parts are PETG.`);
      this.bed = bed; this.ch = ch; P.chapter('Home', 'front');
      P.say('The machine starts its own way', `The start code in the file is replaced by PRINT_START. Bed to ${bed} °C${ch ? `, chamber to ${ch} °C` : ''}.`);
      const bt = P.heat('bed', bed, 420, Math.min(40, 130 - bed)), ct = ch ? P.heat('chamber', ch, 3021, 97) : 0;
      if (ch) { P.set('cfan', 1, 1); P.set('ffan', 0.4, 1); } else { P.set('ffan', 1, 1); if (bed < 70) P.set('flap', 21, 1.5); }
      P.wait(2.5); P.home(); P.chapter('Warm up', 'open'); P.say('Wait for the bed' + (ch ? ' and the chamber' : ''), 'Estimated times, shown faster here.'); P.until(Math.max(bt, ct), 40);
      P.chapter('Level', 'follow'); const cl = (v, a, z) => Math.max(a, Math.min(z, v)); P.level([cl(b.x0 - 5, 20, 220), cl(b.y0 - 5, 35, 225), cl(b.x1 + 5, 25, 230), cl(b.y1 + 5, 40, 230)]);
      P.chapter('Heat tools', 'docks'); const T = this.tools;
      for (let i = 0; i < T.length; i += 3) { let t = 0; const g = T.slice(i, i + 3); P.say('Heat ' + g.map(q => 'T' + q).join(', '), 'At most three tools heat from cold at once.'); for (const q of g) t = Math.max(t, P.heat('T' + q, this.temp(q), 62, 60)); P.until(t, 12); }
      P.chapter('Pick T' + T[0], 'follow'); P.change(this.map(this.r.T[1]), true); P.chapter('Purge and wipe', 'wiper'); P.purge();
      P.go({ x: this.X[0], y: this.Y[0] }, CFG.travel); P.go({ z: this.Z[0] }, CFG.vz); this.add(P);
    }
    change(i, m) {
      const P = new Program(this.end), old = P.tool; P.say(`Change T${old} to T${i}`, 'Park one tool, pick up the other, and go on where the print stopped.');
      P.change(i, false, { x: this.X[m - 1], y: this.Y[m - 1], z: this.Z[m - 1] }); this.add(P); this.changes = (this.changes || 0) + 1;
    }
    finish() {
      const P = new Program(this.end); P.chapter('Finish', 'print');
      P.say('Print finished', 'Lift, go to the middle and park the tool while it is still hot.');
      P.feed(-1, 30); P.go({ z: Math.min(CFG.max.z, P.p.z + 10) }, CFG.vz); P.go({ x: 125, y: 118 }, 100); P.change(-1, false); P.go({ x: 125, y: 118 }, 100);
      for (const i of this.tools) P.cool('T' + i, 30, 90); P.cool('bed', 35, 500); P.cool('chamber', 28, 700); P.set('cfan', 0, 2); P.set('ffan', 1, 2); P.set('flap', 21, 1.5);
      P.say('Take the print off when the bed is cool', 'The filter cleans the air for 10 minutes. The head moves back here only so you can see the print.'); P.go({ y: 232 }, 100); P.wait(5); P.wait(600, 60); P.set('ffan', 0, 2); P.wait(3); this.add(P);
    }
    // strokes to draw: neighbours that form a straight line become one
    strokes() {
      const { r, X, Y, Z, TIME, DUR, LAY, hs } = this, n = r.n, area = Math.PI * r.dia * r.dia / 4; let out;
      for (const tol of [0.02, 0.05, 0.12, 0.25, 0.4]) for (const inner of [1, 0]) {
        if (!inner && tol < 0.12) continue; out = []; let a = -1, p = 0, e = 0;
        const close = b => { if (a < 0) return; const L = Math.hypot(X[b] - X[a], Y[b] - Y[a]); if (L > 0.02) out.push(a, b, e); a = -1; };
        for (let i = 1; i < n; i++) {
          if (!(r.E[i] > 0 && Math.hypot(X[i] - X[i - 1], Y[i] - Y[i - 1]) > 0.01) || (!inner && r.IN[i])) { close(i - 1); continue; }
          if (a >= 0) {
            const L = Math.hypot(X[i] - X[a], Y[i] - Y[a]) || 1e-6; let bad = LAY[i] !== LAY[p] || r.T[i] !== r.T[p] || Math.abs(Z[i] - Z[a]) > 0.03 || i - a > 24;
            for (let k = a + 1; k < i && !bad; k++) { const u = ((X[k] - X[a]) * (X[i] - X[a]) + (Y[k] - Y[a]) * (Y[i] - Y[a])) / L; if (u < -tol || u > L + tol || Math.abs((X[k] - X[a]) * (Y[i] - Y[a]) - (Y[k] - Y[a]) * (X[i] - X[a])) / L > tol) bad = true; }
            if (bad) close(i - 1);
          }
          if (a < 0) { a = i - 1; p = i; e = 0; } e += r.E[i];
        }
        close(n - 1); if (out.length / 3 <= this.max) { this.simple = tol > 0.1; if (!inner) this.warn.push('This is a big file, so the infill inside the print is not drawn.'); break; } out.big = true;
      }
      const m = out.length / 3, s = this.segs = { n: m, a: new Float32Array(m * 7), t: new Float64Array(m), d: new Float32Array(m), tool: new Uint8Array(m) };
      for (let i = 0; i < m; i++) {
        const a = out[i * 3], b = out[i * 3 + 1], h = hs[LAY[a + 1] - 1] || 0.2, L = Math.hypot(X[b] - X[a], Y[b] - Y[a]);
        s.a.set([X[a], Y[a], X[b], Y[b], Z[b], h, Math.max(0.25, Math.min(1.2, out[i * 3 + 2] * area / (L * h)))], i * 7);
        s.t[i] = TIME[a + 1]; s.d[i] = Math.max(1e-4, TIME[b] + DUR[b] - TIME[a + 1]); s.tool[i] = this.map(r.T[a + 1]);
      }
      if (out.big && m > this.max) this.warn.push('This is a very big file, so the picture may be slow.');
    }
    part(t) { let a = 0, b = this.parts.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (this.parts[m].t0 <= t) a = m; else b = m - 1; } return this.parts[a]; }
    state(t) {
      const p = this.part(t); if (p.P) return p.P.state(t - p.t0);
      let a = p.i0, b = p.i1 - 1; while (a < b) { const m = (a + b + 1) >> 1; if (this.TIME[m] <= t) a = m; else b = m - 1; }
      const u = Math.min(this.DUR[a], t - this.TIME[a]), L = this.LEN[a]; let f = 1;
      if (L > 1e-6 && u < this.DUR[a]) {
        const v0 = this.V0[a], v1 = this.V0[a + 1], vc = this.VC[a], ac = this.AC[a], up = Math.max(0, vc - v0) / ac, dn = Math.max(0, vc - v1) / ac, cr = this.DUR[a] - dn;
        const s = u < up ? v0 * u + ac * u * u / 2 : u < cr ? (v0 + vc) / 2 * up + vc * (u - up) : L - (v1 + vc) / 2 * dn + vc * (u - cr) - ac * (u - cr) ** 2 / 2; f = Math.max(0, Math.min(1, s / L));
      }
      const g = (A) => A[a - 1] + (A[a] - A[a - 1]) * f, c = { ...p.c }, k = 'E' + p.tool; c[k] += (a > p.i0 ? this.CE[a - 1] : 0) + this.r.E[a] * (this.DUR[a] ? u / this.DUR[a] : 1); c.pfan = this.LAY[a] > 1 ? 0.8 : 0;
      return { x: g(this.X), y: g(this.Y), z: g(this.Z), tool: p.tool, homed: true, c };
    }
    // how many strokes have been started at time t
    count(t) { let a = 0, b = this.segs.n; while (a < b) { const m = (a + b) >> 1; if (this.segs.t[m] <= t) a = m + 1; else b = m; } return a; }
    factor(t) { let k = 1; for (const q of this.rush) if (t >= q.a && t < q.b) k = q.k; return k; }
  }
  const api = { open, parse, plan, AREA };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.GCODE = api;
})(typeof self !== 'undefined' ? self : this);
