// VNTC machine simulation: the motion. No drawing in here, so it can also be tested on its own.
// Numbers come from the VNTC Klipper files (settings.cfg, toolchange.cfg, purge.cfg, leveling.cfg,
// print.cfg, filament.cfg) and from the 3D model. X Y Z are printer coordinates in mm.
(function (root) {
  const CFG = {
    max: { x: 250, y: 237, z: 210 }, dockX: [15, 59, 103, 147, 191, 235], dockY: -13,
    clearance: 38, push: 1, frontClear: 25, dockSpeed: 60, travel: 120, gearSpeed: 30, gearOpen: 5, gearClose: 6,
    hop: 5, accel: 3000, vz: 15, az: 350, homeSpeed: 25, probe: { x: 3, y: 12, z: -1.5 },
    station: { x: 250, inX: 215, blobY: 145, z: 10, from: 2, to: 7, cool: 4, shakeA: 173, shakeB: 162, wipeA: 216, wipeB: 155, wipeZ: 0.3 },
    dropY: 5, load: 68
  };
  const TOOLS = [
    { name: 'Tool 1 (T0)', color: '#eef1f3', temp: 240, mat: 'PETG', spool: [-158, -68, 665.5], feed: [-158, 31, 519], tube: 540 },
    { name: 'Tool 2 (T1)', color: '#1fcf6a', temp: 240, mat: 'PETG', spool: [-86, -68, 665.5], feed: [-86, 31, 519], tube: 540 },
    { name: 'Tool 3 (T2)', color: '#4a90e2', temp: 240, mat: 'PETG', spool: [-14, -68, 665.5], feed: [-14, 31, 519], tube: 540 },
    { name: 'Tool 4 (T3)', color: '#f28c28', temp: 240, mat: 'PETG', spool: [-158, 158, 665.5], feed: [-158, 59, 519], tube: 540 },
    { name: 'Tool 5 (T4)', color: '#e5484d', temp: 240, mat: 'PETG', spool: [-86, 158, 665.5], feed: [-86, 59, 519], tube: 540 },
    { name: 'Tool 6 (T5)', color: '#f6cf3f', temp: 225, mat: 'TPU, 2.85 mm', spool: [84.5, -68, 677], feed: [84.5, 31, 459], tube: 465 }
  ];

  const idle = () => {
    const c = { bed: 28, chamber: 28, dryer: 28, hum: 48, gear: 0, flap: -21, vent: 90, lid: 0, dlid: 0, bin: 0, cfan: 0, ffan: 0, dfan: 0, blob: 0, blobFall: 0, tap: 0, pfan: 0 };
    for (let i = 0; i < 6; i++) { c['T' + i] = 28; c['E' + i] = 0; c['tip' + i] = 0; }
    return { x: 125, y: 118, z: 40, tool: -1, homed: false, c };
  };

  // Records one program as a timeline, so it can be played, slowed down and scrubbed.
  class Program {
    constructor(s) {
      s = s || idle();
      this.t = 0; this.p = { x: s.x, y: s.y, z: s.z }; this.tool = s.tool; this.homed = s.homed;
      this.moves = []; this.ch = {}; this.tools = [{ t: 0, v: s.tool }];
      this.lines = []; this.says = []; this.chapters = []; this.rush = []; this.off = [];
      for (const k in s.c) this.ch[k] = [[0, s.c[k]]];
    }
    at(k, t) { return sample(this.ch[k], t); }
    val(k) { return this.at(k, this.t); }
    // change a value from now on, over d seconds
    set(k, v, d = 0, t = this.t) {
      const a = this.ch[k], now = sample(a, t);
      while (a.length && a[a.length - 1][0] >= t) a.pop();
      a.push([t, now], [t + Math.max(d, 1e-4), v]);
      return t + d;
    }
    // exponential approach, as things really warm up
    heat(k, goal, tau, over) {
      const t0 = this.t, a = this.val(k), top = goal + over;
      if (goal <= a) { this.cool(k, goal, tau); return t0; }
      const end = -tau * Math.log(1 - (goal - a) / (top - a)), arr = this.ch[k];
      while (arr.length && arr[arr.length - 1][0] >= t0) arr.pop();
      for (let i = 0; i <= 16; i++) arr.push([t0 + end * i / 16, i === 16 ? goal : top + (a - top) * Math.exp(-end * i / 16 / tau)]);
      return t0 + end;
    }
    cool(k, goal, tau) {
      const t0 = this.t, a = this.val(k), arr = this.ch[k];
      while (arr.length && arr[arr.length - 1][0] >= t0) arr.pop();
      for (let i = 0; i <= 16; i++) arr.push([t0 + tau * 4 * i / 16, goal + (a - goal) * Math.exp(-4 * i / 16)]);
    }
    say(title, text) { this.says.push({ t: this.t, title, text }); }
    chapter(name, view) { this.chapters.push({ t: this.t, name, view }); }
    wait(d, k) { if (d <= 0) return; if (k) this.rush.push({ a: this.t, b: this.t + d, k }); this.t += d; }
    until(t, k) { this.wait(t - this.t, k); }
    // a straight move with acceleration. o.e = filament in mm, o.draw = it leaves a printed line
    go(to, v, o = {}) {
      const a = { ...this.p }, b = { x: to.x ?? a.x, y: to.y ?? a.y, z: to.z ?? a.z };
      const L = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z); if (L < 1e-6) return;
      const flat = Math.hypot(b.x - a.x, b.y - a.y) > 1e-6;
      const acc = flat ? CFG.accel : CFG.az; if (!flat) v = Math.min(v, CFG.vz);
      let d, ta = 0;
      if (o.draw) d = L / v;
      else { ta = v / acc; if (acc * ta * ta > L) { ta = Math.sqrt(L / acc); d = 2 * ta; } else d = L / v + ta; }
      this.moves.push({ t: this.t, d, ta, a, b, tool: this.tool });
      if (o.draw) this.lines.push({ t: this.t, d, a, b, tool: this.tool, w: o.w || 1.2, h: o.h || 0.6 });
      if (o.e && this.tool >= 0) this.set('E' + this.tool, this.val('E' + this.tool) + o.e, d);
      this.t += d; this.p = b;
    }
    feed(mm, v) { if (this.tool >= 0) this.set('E' + this.tool, this.val('E' + this.tool) + mm, Math.abs(mm) / v); this.t += Math.abs(mm) / v; }
    gears(open) { const d = (open ? CFG.gearOpen : CFG.gearClose) / CFG.gearSpeed; this.set('gear', open ? 1 : 0, d); this.t += d; }
    mount(i) { this.tool = i; this.tools.push({ t: this.t, v: i }); }

    // _DOCK_MOVE: in front of the dock, straight in, gears, straight out
    dock(i, park, talk) {
      const x = CFG.dockX[i], safe = CFG.dockY + CFG.clearance, inY = CFG.dockY - CFG.push, n = TOOLS[i].name;
      if (this.p.y < safe) this.go({ y: safe }, CFG.travel);
      if (talk) this.say(park ? 'Drive to the empty dock of ' + n : 'Drive to the dock of ' + n, `The saved dock position is X ${x}, Y ${CFG.dockY}. The head stops ${CFG.clearance} mm in front of it, at Y ${safe}, where nothing is in the way.`);
      this.go({ x, y: safe }, CFG.travel);
      if (talk) this.wait(0.8);
      if (!park) { if (talk) this.say('Open the gears', 'The filament gears turn back 5 mm. That swings them apart, so the head can slide over the tool.'); this.gears(true); if (talk) this.wait(1.2); }
      if (talk) this.say(park ? 'Push the tool into its dock' : 'Push straight in, 1 mm past the saved spot', park ? 'The dock grips the tool.' : 'The extra 1 mm makes the latches click. From here the shape of the head holds the tool, not the motors.');
      this.go({ y: inY }, CFG.dockSpeed); if (talk) this.wait(0.8);
      if (park) { this.gears(true); this.mount(-1); }
      else { if (talk) this.say('Close the gears', 'The gears turn forward 6 mm and grip the filament. The tool is now locked on the head.'); this.mount(i); this.gears(false); if (talk) this.wait(1.2); }
      if (talk) this.say(park ? 'Back out, the tool stays behind' : 'Back out with the tool', 'Straight back to Y ' + safe + '. Never sideways between the parked tools.');
      this.go({ y: safe }, CFG.travel);
      if (park) this.gears(false);
    }
    // _CHANGE_TOOL
    change(i, talk, back) {
      if (i === this.tool) return;
      const home = { ...this.p };
      if (this.tool >= 0) this.feed(-1, 30);
      this.go({ z: Math.min(this.p.z + CFG.hop, CFG.max.z) }, CFG.vz);
      if (this.tool >= 0) this.dock(this.tool, true, talk);
      if (i >= 0) this.dock(i, false, talk);
      if (back) { this.go({ x: back.x ?? home.x, y: back.y ?? home.y }, CFG.travel); this.go({ z: back.z ?? home.z }, CFG.vz); }
    }
    tap() { this.set('tap', 1, 0.02); this.set('tap', 0, 0.3, this.t + 0.1); }
    home() {
      const H = CFG.homeSpeed;
      this.say('Find the zero point', 'The motors do not know where the head is at power-on. First the head lifts 10 mm.');
      this.go({ z: this.p.z + 10 }, CFG.vz);
      this.say('Home Y at the back', `The head drives back until a small switch clicks. That spot is Y ${CFG.max.y}. It goes away from the docks first, so no parked tool can be hit.`);
      this.go({ y: CFG.max.y }, H); this.tap(); this.go({ y: CFG.max.y - 5 }, H); this.go({ y: CFG.max.y }, H / 2); this.tap();
      this.go({ y: 50 }, 100);
      this.say('Home X at the right', `The same on the right side: the switch clicks at X ${CFG.max.x}.`);
      this.go({ x: CFG.max.x }, H); this.tap(); this.go({ x: CFG.max.x - 5 }, H); this.go({ x: CFG.max.x }, H / 2); this.tap();
      this.homed = true;
      if (this.tool >= 0) this.change(-1);
      this.say('Home Z on the bed', 'With no tool on the head, its own switch touches the middle of the bed. That gives the height.');
      this.go({ x: 122, y: 113 }, 100); this.probe(8); this.go({ z: 10 }, CFG.vz);
    }
    probe(v = 5, n = 1) { for (let i = 0; i < n; i++) { this.go({ z: CFG.probe.z }, v); this.tap(); this.go({ z: 2 + CFG.probe.z }, v); } }
    level(box) {
      this.say('Level the gantry', 'The switch touches four points. The four Z motors then turn until the gantry is parallel to the bed.');
      for (const q of [[50, 45], [50, 175], [200, 175], [200, 45]]) { this.go({ z: 10 }, CFG.vz); this.go({ x: q[0], y: q[1] }, 100); this.probe(5, 3); }
      this.go({ z: 10 }, CFG.vz);
      this.say('Map the bed', 'A grid of touches, only under the print. Small bumps in the bed are evened out while printing.');
      for (let j = 0; j < 3; j++) for (let i = 0; i < 4; i++) {
        const k = j % 2 ? 3 - i : i; this.go({ z: 8 }, CFG.vz);
        this.go({ x: box[0] + (box[2] - box[0]) * k / 3 - CFG.probe.x, y: box[1] + (box[3] - box[1]) * j / 2 - CFG.probe.y }, 200); this.probe();
      }
      this.go({ z: 20 }, CFG.vz);
    }
    // _PURGE_CHUTE with a clear bed, then _WIPE_NOZZLE
    purge() {
      const S = CFG.station;
      this.say('Purge a blob on the steel flap', 'The nozzle goes to the right, beside the bed, and pushes out 30 mm of filament. The blob cools on a springy steel flap for 4 seconds.');
      this.go({ z: S.z }, CFG.vz); this.go({ x: S.inX, y: S.blobY }, 150); this.go({ x: S.x }, 100); this.go({ z: S.from }, CFG.vz);
      const d = 6; this.set('blob', 1, d); this.set('E' + this.tool, this.val('E' + this.tool) + 30, d);
      this.go({ z: S.to }, (S.to - S.from) / d); this.set('pfan', 1); this.wait(S.cool);
      this.say('Knock the blob off', 'The head shakes against a fixed fork. The blob falls down the chute into the bin. No servo is used.');
      this.go({ y: S.shakeA }, 100);
      this.set('blobFall', 1, 0.9);
      for (let i = 0; i < 3; i++) { this.go({ y: S.shakeB }, 200); this.go({ y: S.shakeA }, 200); }
      this.set('blob', 0); this.set('blobFall', 0); this.set('pfan', 0);
      this.go({ z: S.z }, CFG.vz); this.go({ x: S.inX }, 150);
      this.say('Wipe the nozzle', 'Three passes over the silicone wiper, 0.3 mm above bed height.');
      for (let i = 0; i < 3; i++) {
        this.go({ x: S.inX, y: S.wipeA }, 150); this.go({ x: S.x }, 100); this.go({ z: S.wipeZ }, CFG.vz);
        this.go({ y: S.wipeB }, 100); this.go({ z: S.z }, CFG.vz); this.go({ x: S.inX }, 100);
      }
    }
    draw(paths, z, v) {
      for (const q of paths) {
        this.go({ x: q[0][0], y: q[0][1] }, 200); this.go({ z }, CFG.vz);
        for (let i = 1; i < q.length; i++) {
          const L = Math.hypot(q[i][0] - q[i - 1][0], q[i][1] - q[i - 1][1]);
          this.go({ x: q[i][0], y: q[i][1] }, v, { draw: 1, e: L * 1.2 * 0.6 / (this.tool === 5 ? 6.38 : 2.405) });
        }
        this.go({ z: z + 0.6 }, CFG.vz);
      }
    }
    end() { this.length = this.t; return this; }
    state(t) {
      const c = {}; for (const k in this.ch) c[k] = sample(this.ch[k], t);
      return { ...this.pos(t), tool: this.toolAt(t), homed: this.homed, c };
    }
    toolAt(t) { let v = -1; for (const q of this.tools) { if (q.t > t) break; v = q.v; } return v; }
    pos(t) {
      const m = this.moves; let lo = 0, hi = m.length - 1, k = -1;
      while (lo <= hi) { const q = (lo + hi) >> 1; if (m[q].t <= t) { k = q; lo = q + 1; } else hi = q - 1; }
      if (k < 0) return m.length ? { ...m[0].a } : { ...this.p };
      const q = m[k], f = along(q, t - q.t);
      return { x: q.a.x + (q.b.x - q.a.x) * f, y: q.a.y + (q.b.y - q.a.y) * f, z: q.a.z + (q.b.z - q.a.z) * f };
    }
    factor(t) { let k = 1; for (const r of this.rush) if (t >= r.a && t < r.b) k = r.k; return k; }
  }
  function along(m, u) {
    if (u >= m.d) return 1; if (u <= 0) return 0;
    if (!m.ta) return u / m.d;
    const T = m.d - m.ta; // distance is 1, so the top speed is 1 / T
    if (u < m.ta) return u * u / (2 * m.ta * T);
    if (u > T) { const r = m.d - u; return 1 - r * r / (2 * m.ta * T); }
    return (u - m.ta / 2) / T;
  }
  function sample(a, t) {
    if (t <= a[0][0]) return a[0][1];
    let lo = 0, hi = a.length - 1; if (t >= a[hi][0]) return a[hi][1];
    while (hi - lo > 1) { const q = (lo + hi) >> 1; if (a[q][0] <= t) lo = q; else hi = q; }
    const A = a[lo], B = a[hi]; return A[1] + (B[1] - A[1]) * (t - A[0]) / (B[0] - A[0] || 1);
  }

  // The print: the VNTC logo letters on a plate with a soft TPU edge
  const L = { // outlines from the logo file
    V: [[485.36, 113.28], [442.36, 245.28], [399.36, 113.28], [347.36, 113.28], [415.36, 313.28], [469.36, 313.28], [537.36, 113.28]],
    N: [[673.36, 313.28], [723.36, 313.28], [723.36, 113.28], [677.36, 113.28], [677.36, 231.28], [603.36, 113.28], [553.36, 113.28], [553.36, 313.28], [599.36, 313.28], [599.36, 195.28]],
    T: [[850.36, 313.28], [850.36, 159.28], [907.36, 159.28], [907.36, 113.28], [747.36, 113.28], [747.36, 159.28], [804.36, 159.28], [804.36, 313.28]],
    C: [[1084.36, 271.28], [1084.36, 245.28], [1038.36, 245.28], [1038.36, 253.28], [1024.36, 267.28], [989.36, 267.28], [975.36, 253.28], [975.36, 173.28], [989.36, 159.28], [1024.36, 159.28], [1038.36, 173.28], [1038.36, 181.28], [1084.36, 181.28], [1084.36, 155.28], [1042.36, 113.28], [971.36, 113.28], [929.36, 155.28], [929.36, 271.28], [971.36, 313.28], [1042.36, 313.28]]
  };
  const CX = 116, CY = 135, K = 0.172, W = 74, H = 25;
  const letter = k => L[k].map(q => [CX + (q[0] - 715.86) * K, CY - (q[1] - 213.28) * K]);
  function fill(poly, ang, gap = 1.2) {
    const c = Math.cos(ang), s = Math.sin(ang), R = poly.map(q => [q[0] * c + q[1] * s, -q[0] * s + q[1] * c]), out = [];
    const ys = R.map(q => q[1]); let flip = false;
    for (let y = Math.min(...ys) + gap; y < Math.max(...ys) - gap / 2; y += gap) {
      const xs = [];
      for (let i = 0; i < R.length; i++) { const a = R[i], b = R[(i + 1) % R.length]; if ((a[1] > y) !== (b[1] > y)) xs.push(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])); }
      xs.sort((a, b) => a - b);
      for (let i = 0; i + 1 < xs.length; i += 2) {
        const a = xs[i] + 0.9, b = xs[i + 1] - 0.9; if (b - a < 0.8) continue;
        const e = [[a, y], [b, y]].map(q => [q[0] * c - q[1] * s, q[0] * s + q[1] * c]); out.push(flip ? e.reverse() : e);
      }
      flip = !flip;
    }
    return out;
  }
  const closed = p => [...p, p[0]];
  const rect = g => [[CX - W - g, CY - H - g], [CX + W + g, CY - H - g], [CX + W + g, CY + H + g], [CX - W - g, CY + H + g]];
  const rim = () => [closed(rect(4.8)), closed(rect(3.6)), closed(rect(2.4)), closed(rect(1.2))];

  function print(state) {
    const s = state || idle(), P = new Program(s);
    P.chapter('Home', 'front');
    P.say('Start of the print', 'Bed to 80 °C, chamber to 45 °C, dryer to 50 °C. The air flap is set so that the filtered air goes back into the chamber.');
    const bedReady = P.heat('bed', 80, 420, 40), chReady = P.heat('chamber', 45, 3021, 97);
    P.heat('dryer', 50, 900, 20); for (const k of ['cfan', 'dfan']) P.set(k, 1, 1); P.set('ffan', 0.4, 1); P.set('hum', 30, 1500);
    P.wait(2); P.home();
    P.chapter('Warm up', 'open');
    P.say('Wait for the bed and the chamber', 'Estimated 6 minutes for the bed and 8 for the chamber, shown faster here. Waiting lets the metal grow to its final size before measuring.');
    P.until(Math.max(bedReady, chReady), 40);
    P.chapter('Level', 'follow'); P.level([CX - W - 5, CY - H - 5, CX + W + 5, CY + H + 5]);
    P.chapter('Heat tools', 'docks');
    P.say('Heat tools 1 to 3', 'The 24 V supply carries three cold hotends at once. The other three wait for their turn.');
    let r = 0; for (const i of [0, 1, 2]) r = P.heat('T' + i, TOOLS[i].temp, 62, 60);
    P.until(r, 12);
    for (const i of [3, 4, 5]) P.heat('T' + i, TOOLS[i].temp, 62, 60);
    P.chapter('Pick tool 1', 'follow'); P.change(0, true);
    P.chapter('Purge and wipe', 'wiper'); P.purge();
    let z = 0;
    for (let l = 0; l < 8; l++) {
      z += 0.6;
      const base = l < 4;
      P.chapter('Layer ' + (l + 1), 'follow');
      const jobs = base ? [0, 5] : [1, 2, 3, 4, 5]; if (l % 2) jobs.reverse();
      for (const i of jobs) {
        if (i !== P.tool) { P.say('Change to ' + TOOLS[i].name, i === 5 ? 'Tool 6 drives to X 235, Y -13, the spot saved during calibration. After it is picked up, its own small nozzle offset is added to every move.' : `Park the old tool, pick the new one at X ${CFG.dockX[i]}. No purge tower is needed, because each tool keeps its own filament.`); P.change(i, false); }
        P.say((i === 5 ? 'Print the soft edge' : base ? 'Print the plate' : 'Print the letter ' + 'VNTC'[i - 1]) + `, layer ${l + 1} of 8`, `${TOOLS[i].name}, ${TOOLS[i].mat}, ${TOOLS[i].temp} °C.` + (i === 5 ? ' Soft filament is pushed slowly by its own extruder at the rack.' : ''));
        P.set('pfan', l ? 0.6 : 0, 1);
        if (i === 5) P.draw(rim(), z, 40);
        else if (base) P.draw([closed(rect(0)), ...fill(rect(0), l % 2 ? Math.PI / 4 : -Math.PI / 4)], z, 120);
        else { const p = letter('VNTC'[i - 1]); P.draw([closed(p), ...fill(p, l % 2 ? Math.PI / 4 : -Math.PI / 4)], z, 80); }
      }
    }
    P.chapter('Finish', 'open');
    P.say('Print finished', 'Lift, go to the middle and park the last tool while it is still hot.');
    P.feed(-1, 30); P.go({ z: P.p.z + 10 }, CFG.vz); P.go({ x: 125, y: 118 }, 100); P.change(-1, false); P.go({ x: 125, y: 118 }, 100);
    P.say('Filter the air', 'Heaters off. The flap turns, and the fan pushes the chamber air through the HEPA and carbon filter and out of the back, for 10 minutes.');
    for (let i = 0; i < 6; i++) P.cool('T' + i, 30, 90); P.cool('bed', 35, 500); P.cool('chamber', 30, 700); P.set('cfan', 0, 2);
    P.set('ffan', 1, 2); P.set('flap', 21, 1.5); P.wait(4); P.wait(600, 60);
    P.set('ffan', 0, 2); P.wait(3);
    return P.end();
  }

  function sixth() {
    const s = idle(); s.homed = false; s.c.bed = 60; for (let i = 0; i < 6; i++) s.c['T' + i] = TOOLS[i].temp; s.x = 90; s.y = 70; s.z = 20;
    const P = new Program(s);
    P.chapter('1 Home', 'follow'); P.home();
    P.chapter('2 Dock spot', 'dock6');
    P.say('The dock spot was measured once', 'During setup you move the empty head onto each tool by hand, with the screen, and tap Save. Tool 6 is saved at about X 235, Y -13.');
    P.wait(3.5); P.dock(5, false, true);
    P.chapter('3 Offset', 'nozzle');
    P.say('Correct the last tenths of a millimetre', 'Each nozzle sits a little differently. The saved offset of tool 6 is added to every move, so its nozzle lands where nozzle 1 would. Try it under "Set the offset of tool 6".');
    P.go({ x: 100, y: 120 }, CFG.travel); P.go({ z: 0.6 }, CFG.vz); P.wait(2);
    P.say('Print', 'When the print asks for tool 6 again, all of this repeats by itself in about 6 to 8 seconds: saved dock spot, latches, saved offset. The head is not homed again.');
    P.draw([[[70, 120], [150, 120], [150, 150], [70, 150], [70, 120]], [[71.2, 121.2], [148.8, 121.2], [148.8, 148.8], [71.2, 148.8], [71.2, 121.2]]], 0.6, 40);
    P.go({ z: 15 }, CFG.vz);
    P.chapter('4 Park', 'dock6'); P.dock(5, true, true); P.go({ x: 125, y: 118 }, 120); P.wait(1);
    return P.end();
  }

  function load(i) {
    const s = idle(), T = TOOLS[i], tpu = i === 5; s.homed = true; s.c['T' + i] = 28;
    const total = tpu ? 673 : 40 + T.tube + 27 + 117; s.c['tip' + i] = total + 40;
    const P = new Program(s), k = 'tip' + i;
    P.chapter('Pick up', 'open');
    P.say('Choose Load on the screen', `The head picks up ${T.name} and heats it to ${T.temp} °C, because the gears only move well on a hot tool.`);
    P.until(P.heat('T' + i, T.temp, 62, 60), 12); P.change(i, false); P.go({ z: 45 }, CFG.vz); P.go({ x: 125, y: 35 }, 100);
    P.chapter('Push in', 'rack');
    P.say('Open the lid and push the filament in', 'There are no feeder motors for tools 1 to 5. You push the filament into the funnel above its bay.');
    P.set('lid', 100, 2.5); P.wait(3); if (tpu) { P.set('dlid', 200, 2); P.wait(2.3); }
    P.set(k, total, 3); P.wait(3);
    if (tpu) {
      P.say('A switch feels the filament', 'The small extruder at the rack turns slowly, 2 mm per second, until its gears grab.');
      P.set(k, 561, 14); P.wait(14, 2);
      P.set('dlid', 0, 2); P.set('lid', 0, 3, P.t + 2);
      P.chapter('Through the tube', 'open');
      P.say('Feed through the tube', '5 mm per second at most. Soft TPU buckles when it is pushed faster. Shown faster.');
      const d = (561 - 50) / 5; P.set(k, 50, d); P.wait(d, 8);
      P.chapter('Into the nozzle', 'drop');
      P.say('Slow for the last 50 mm', 'Now 0.5 mm per second, until yellow filament comes out of the nozzle.');
      P.go({ y: CFG.frontClear }, 100); P.go({ x: CFG.dockX[i] }, 100); P.go({ y: CFG.dropY }, 100);
      P.set(k, 0, 100); P.wait(100, 12); P.set('blob', 0.5, 12); P.wait(12, 3);
    } else {
      P.say('Keep pushing until the gears pull', 'Your hand pushes it through the tube, about half a metre. The gears in the head keep turning slowly and wait for it.');
      P.set(k, 68, 14); P.wait(14); P.set('lid', 0, 3);
      P.chapter('Into the nozzle', 'drop');
      P.say('Tap Next, the gears do the rest', 'They push 68 mm down to the nozzle at 5 mm per second, then 20 mm more until clean color comes out.');
      P.go({ y: CFG.frontClear }, 100); P.go({ x: CFG.dockX[i] }, 100); P.go({ y: CFG.dropY }, 100);
      P.set(k, 0, 13.6); P.wait(13.6, 2); P.set('blob', 0.6, 8); P.feed(20, 2.5);
    }
    P.set('blob', 0, 0.3); P.go({ y: CFG.frontClear }, 100);
    P.chapter('Unload', 'open');
    P.say('Unloading works backwards', 'Push 8 mm to melt the tip, pull 30 mm back, then wait 10 seconds so the tip hardens.');
    P.set(k, 30, tpu ? 3 : 0.75); P.wait(10, 2);
    P.say('The gears let go, you pull it out', 'No cutter. Whether the tip comes out clean must be tried on the real printer.');
    P.set(k, 80, 5); P.wait(5); P.change(-1, false); P.go({ x: 125, y: 118 }, 100); P.set('lid', 100, 2.5); if (tpu) P.set('dlid', 200, 2, P.t + 2.6);
    P.wait(3); P.set(k, total + 60, 8); P.wait(9); P.set('dlid', 0, 1.5); P.wait(1.6); P.set('lid', 0, 2.5); P.cool('T' + i, 30, 90); P.wait(4);
    return P.end();
  }

  function air() {
    const P = new Program(idle());
    P.chapter('Heat the chamber', 'open');
    P.say('Heat the chamber', 'The fan pulls air in at the top of the back wall and blows it down past two 150 W heaters. Warm air comes out near the floor. The filter fan runs at 40 %.');
    P.set('cfan', 1, 1); P.set('ffan', 0.4, 1); P.wait(4);
    const e = P.heat('chamber', 45, 3021, 50); P.until(e, 60);
    P.say('Hold 45 °C', 'This is the limit while the parts near the heat are PETG. After you reprint them in ASA it can go to 65 °C.'); P.wait(60, 10);
    P.chapter('Dry filament', 'dryer');
    P.say('Dry two spools', 'Bays 7 and 8 sit in their own warm box at 50 °C. Two fans push the air past the heater and around the spools.');
    P.set('dfan', 1, 1); P.wait(3); P.until(P.heat('dryer', 50, 900, 20), 60);
    for (let i = 0; i < 4; i++) {
      P.say('Let the moist air out', 'Every 10 minutes the small vent opens for 2 minutes. The humidity curve is only an illustration.');
      P.set('vent', 0, 1); P.set('hum', 48 - 8 * (i + 1), 120); P.wait(120, 25); P.set('vent', 90, 1);
      P.say('Dry on', 'Vent closed again. Real drying takes hours.'); P.wait(480, 100);
    }
    P.chapter('Clean the air', 'filter');
    P.say('Blow the air out through the filter', 'After a print the flap turns. The air passes the HEPA and carbon cartridge and leaves at the back.');
    P.set('flap', 21, 1.5); P.set('ffan', 1, 2); P.cool('chamber', 30, 700); P.set('cfan', 0, 2); P.wait(6); P.wait(300, 30);
    P.say('Done', 'Everything off.'); P.set('ffan', 0, 2); P.set('dfan', 0, 2); P.wait(4);
    return P.end();
  }

  function swap(state, i) {
    const P = new Program(state), T = TOOLS[i < 0 ? state.tool : i];
    for (let k = 0; k < 6; k++) P.set('tip' + k, 0);
    P.set('gear', 0); P.set('lid', 0, 1); P.set('dlid', 0, 0.5); P.set('blob', 0); P.set('blobFall', 0);
    if (P.p.x > 215) { P.go({ z: Math.max(P.p.z, 10) }, CFG.vz); P.go({ x: 215 }, 100); }
    P.chapter('Pick', 'follow');
    if (i >= 0 && state.c['T' + i] < 170) { P.say('Heat ' + T.name, 'A cold tool is never picked up, because the gears need warm filament. Shown faster.'); P.until(P.heat('T' + i, T.temp, 62, 60), 15); }
    if (!state.homed) P.home();
    if (i >= 0 && i !== P.tool) P.change(i, true); else P.change(-1, true);
    P.go({ x: 125, y: 118 }, CFG.travel);
    P.say(i < 0 ? 'Tool parked' : T.name + ' is ready', 'Tap another tool, or choose a scene above.'); P.wait(1.5);
    return P.end();
  }

  // all = true also counts the dock in front of the head, for moves made by hand.
  // Distance between simple boxes around the moving head and what it could hit. World coordinates of the 3D model.
  const box = (n, x0, x1, y0, y1, z0, z1) => ({ n, x0, x1, y0, y1, z0, z1 });
  function gap(st, all) {
    const X = st.x - 125, Y = st.y - 125, Z = st.z + 63, g = st.z - 139;
    const mv = [box('head', X - 28.2, X + 28.2, Y - 17.2, Y + 79.3, Z + 5, Z + 35), box('head', X - 28.2, X + 28.2, Y - 17.2, Y + 63.3, Z + 35, Z + 57), box('head', X - 28.2, X + 28.2, Y - 15, Y + 63.3, Z + 58, Z + 120), box('X beam', -158, 158, Y + 56, Y + 76, Z + 41.5, Z + 61.5)];
    if (st.tool >= 0) mv.push(box('tool', X - 10, X + 10, Y - 22.3, Y + 10.3, Z + 41, Z + 117), box('tube holder', X - 9, X + 9, Y - 18.3, Y + 4.5, Z + 108, Z + 135), box('hotend', X - 7.5, X + 7.5, Y - 14.5, Y + 8, Z + (st.tool === 5 ? 3 : 2.2), Z + 41));
    const ob = [box('wiper fork', 119.8, 133.8, 51, 53.8, 58, 64), box('wiper block', 119.8, 133.8, 53.8, 86, 26, 58), box('flap clamp', 118.8, 133, -37, -19, 26, 65),
      box('right motor', 142, 184, 160, 202, 262 + g, 303 + g), box('left motor', -184, -142, 160, 202, 262 + g, 303 + g), box('rear beam', -158, 158, 190, 205, 243 + g, 263 + g),
      box('right rail', 160, 180, -150, 204, 243 + g, 263 + g), box('left rail', -180, -160, -150, 204, 243 + g, 263 + g), box('back wall', -190, 190, 205, 210, 14, 416)];
    CFG.dockX.forEach((dx, i) => {
      const own = !all && (i === st.tool || (st.tool < 0 && Math.abs(st.x - dx) < 1)); const x = dx - 125;
      if (!own) ob.push(box('dock ' + (i + 1), x - 20, x + 20, -191.9, -156.8, 204.5 + g, 260 + g), box('dock ' + (i + 1), x - 20, x + 20, -191.9, -154.8, 260 + g, 307.5 + g));
      if (i !== st.tool && !own) ob.push(box('parked tool ' + (i + 1), x - 10, x + 10, -160.3, -127.7, 243 + g, 319 + g), box('parked tool ' + (i + 1), x - 7.5, x + 7.5, -152.5, -130, 202 + g, 243 + g));
    });
    let best = { d: 1e9 };
    for (const a of mv) for (const b of ob) {
      if (a.n === 'X beam' && /rail|motor/.test(b.n)) continue; // the beam rides on them
      const e = [Math.max(b.x0 - a.x1, a.x0 - b.x1), Math.max(b.y0 - a.y1, a.y0 - b.y1), Math.max(b.z0 - a.z1, a.z0 - b.z1)];
      const m = Math.max(...e), d = m <= 0 ? m : Math.hypot(...e.map(v => Math.max(v, 0)));
      if (d < best.d) best = { d, a: a.n, b: b.n };
    }
    return best;
  }

  const api = { CFG, TOOLS, idle, Program, print, sixth, load, air, swap, gap, letter, CX, CY };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.SIM = api;
})(typeof self !== 'undefined' ? self : this);
