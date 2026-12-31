// The first calibration, in the order and with the moves of calibrate.cfg. The screens are pictures of the real touchscreen page.
export function makeCal({ THREE, root, paint, shade, beam, gz, tools, P: parts, V, rad, clamp, mix, ease, cyl }) {
  const { CFG, TOOLS } = SIM, s0 = SIM.idle(); Object.assign(s0, { x: 125, y: 118, z: 139 });
  Object.assign(s0.c, { tiltx: 0, tilty: 0, doors: 0, paper: 0, slide: 0, belt: 0, warm: -1, str: 0, dot: 0, dx: 0, dy: 0, dz: 0 });
  const P = new SIM.Program(s0), scenes = [], cams = [], ev = [], taps = []; let F = 0;
  const show = n => ev.push([P.t, n]), tap = (x, y, n) => { taps.push([P.t, x, y]); if (n) { P.t += 0.0001; ev.push([P.t + 0.12, n]); } };
  function scene(title, text, d, c, f, inset = true) {
    const pa = P.t; f(); const pb = P.t; scenes.push({ clean: ['Set the belts', 'Save every tool dock', 'Set the nozzle height', 'Save the nozzle touch', 'Line up the tools'].includes(title), title, text, a: F, b: F + d, pa, pb, inset });
    cams.push({ t: F + 0.85, at: c[0], off: c[1] }); if (c[4]) cams.push({ t: F + c[4][0], at: c[0], off: c[1] }, { t: F + c[4][1], at: c[2], off: c[4][2] });
    cams.push({ t: F + d - 0.35, at: c[2] ? c[2] : c[0], off: c[3] || c[1] }); F += d;
  }
  const dot = (x, y, z) => { P.set('dx', x); P.set('dy', y); P.set('dz', z); P.set('dot', 1, 0.15); P.set('dot', 0, 0.5, P.t + 0.5); };
  const buzz = (dx, dy) => { const { x, y } = P.p; for (let i = 0; i < 2; i++) { P.go({ x: x + dx, y: y + dy }, 60); P.go({ x, y }, 60); } P.wait(0.25); };
  const lift = (tx, ty) => { for (let i = 0; i < 2; i++) { P.set('tiltx', tx, 0.16); P.set('tilty', ty, 0.16); P.wait(0.17); P.set('tiltx', 0, 0.16); P.set('tilty', 0, 0.16); P.wait(0.17); } P.wait(0.2); };

  show('list0');
  scene('Start the calibration', 'On the touchscreen, tap Control, then Calibrate. It leads you through every step.', 5, [[-110, -262, 600], [-40, -470, 120], null, [0, -390, 105]], () => { P.set('doors', 1, 1.6, P.t + 1); P.wait(3.6); tap(200, 231, 'mot0'); P.wait(1.4); }, false);

  scene('Check every motor', 'Tap one motor at a time. Only that one may move. Movement shown larger than it is.', 7.5, [[0, -20, 300], [-520, -1080, 300], null, [-430, -1080, 330]], () => {
    P.wait(0.4); const T = [[566, 175], [711, 175], [566, 239], [711, 239], [566, 303], [711, 303], [566, 367]];
    [() => buzz(8, 8), () => buzz(8, -8), () => lift(-0.02, 0.02), () => lift(0.02, 0.02), () => lift(0.02, -0.02), () => lift(-0.02, -0.02), () => P.wait(0.5)].forEach((f, i) => { tap(...T[i], 'mot' + (i + 1)); f(); }); tap(638, 431, 'sw0'); P.wait(0.5);
  });
  scene('Check the end switches', 'Push the head right, then back, then press the bed switch with a finger. ', 6, [[10, 20, 290], [-430, -1080, 330], null, [-300, -1080, 380]], () => {
    P.wait(0.6); P.go({ x: 250 }, 110); show('swx'); dot(152, 30, 270); P.wait(0.8); P.go({ x: 200 }, 110); show('sw0'); P.go({ y: 237 }, 110); show('swy'); dot(75, 178, 275); P.wait(0.8); P.go({ x: 125, y: 118 }, 130); show('swz'); dot(3, -4, 200); P.wait(0.9); tap(638, 303, 'heat0'); P.wait(0.4);
  });
  scene('Check every heater', 'One heater at a time warms to 40 °C. The printer stops if the wrong sensor gets warm.', 6, [[0, -40, 230], [-330, -1040, 330], null, [-200, -1040, 300]], () => {
    P.wait(0.4); tap(638, 175, 'heat1'); P.set('warm', 6); P.wait(1); show('heat2'); for (let i = 0; i < 6; i++) { if (i === 3) show('heat3'); P.set('warm', i); P.wait(0.62); } P.set('warm', -1); show('heat4'); P.wait(0.6);
  });
  scene('First homing', 'Back, right, then the bed. Keep a hand on the power switch.', 7, [[20, 10, 230], [-420, -1060, 340], null, [-320, -1040, 260]], () => { show('list1'); P.home(); P.wait(0.5); });
  scene('Set the belts', 'Free 150 mm of belt, pluck it, and read the tone on a phone. The front belts want 110 Hz.', 5.5, [[-140, -70, 224], [250, -60, 215], null, [220, -20, 230]], () => { show('belt'); P.go({ z: 110 }, 15); P.go({ x: 125, y: 60 }, 120); P.set('belt', 1, 0.05); P.wait(3.4); P.set('belt', 0, 0.2); P.wait(0.3); });
  scene('Tune the heaters', 'Clear the bed and keep hands away: 230 °C. About 10 minutes for each heater.', 5.5, [[0, -60, 220], [-250, -1040, 300], null, [-120, -1040, 280]], () => {
    show('pid0'); P.go({ x: 125, y: 118 }, 120); tap(638, 175, 'pid1'); P.set('warm', 6); P.wait(1.5); show('pid2'); P.set('warm', -1); for (let i = 0; i < 6; i++) { P.set('T' + i, 230, 0.6, P.t + i * 0.35); P.set('T' + i, 30, 1.4, P.t + i * 0.35 + 0.8); } P.wait(4.4);
  });
  scene('Save every tool dock', 'Jog the empty head onto a tool, then save. After that it finds the tool by itself.', 12, [[-85, -115, 168], [200, 245, 200], [-10, -120, 160], [130, 265, 215]], () => {
    show('dock0'); P.go({ z: 30 }, 15); tap(638, 175); P.wait(0.2); P.go({ x: 12.4, y: 25 }, 90); P.gears(true); P.wait(0.5);
    for (const d of [1, 1]) { tap(711, 303); P.go({ x: P.p.x + d }, 15); P.wait(0.45); } show('dock1'); for (const d of [0.4, 0.2]) { tap(711, 303); P.go({ x: P.p.x + d }, 10); P.wait(0.35); }
    for (const d of [10, 10, 10, 5, 2, 1]) { tap(711, 367); P.go({ y: P.p.y - d }, 30); P.wait(d > 5 ? 0.3 : 0.45); } P.wait(0.5); tap(711, 431, 'dock2'); dot(-110, -118, 270 - 109); P.wait(0.7); P.go({ y: 25 }, 30); P.gears(false);
    for (let i = 1; i < 6; i++) { if (i === 5) show('dock3'); P.go({ x: CFG.dockX[i], y: 25 }, 110); P.go({ y: -13 }, 90); P.wait(0.25); P.go({ y: 25 }, 90); } P.wait(0.5);
  });
  scene('Set the nozzle height', 'Tool T0 first. Lower it in small steps until a sheet of paper just drags, then save.', 11, [[-60, -100, 165], [170, 250, 200], [0, 0, 71], [-42, -98, 13], [3.1, 4.6, [-60, -98, 20]]], () => {
    show('hgt0'); P.set('T0', 220, 1); P.go({ z: 20 }, 15); P.go({ x: 60 }, 200); P.dock(0, false); P.go({ x: 125, y: 125 }, 160); P.set('paper', 1, 0.6); P.go({ z: 5 }, 10); P.wait(0.3);
    const down = d => { tap(566, d === 1 ? 240 : d === 0.1 ? 303 : 367); P.go({ z: P.p.z - d }, 6); P.set('slide', 5, 0.18); P.set('slide', -4, 0.3, P.t + 0.2); P.set('slide', 0, 0.15, P.t + 0.52); P.wait(0.68); };
    down(1); down(1); down(1); down(1); for (let i = 0; i < 4; i++) { tap(566, 303); P.go({ z: P.p.z - 0.15 }, 4); P.set('slide', 3 - i * 0.7, 0.15); P.set('slide', 0, 0.15, P.t + 0.18); P.wait(0.42); } P.wait(0.4); tap(638, 431, 'hgt1'); dot(0, 0, 66); P.wait(0.8); P.go({ z: 6 }, 10); P.set('paper', 0, 0.4); P.wait(0.3);
  });
  scene('The same for every tool', 'T0 is the reference. Each other tool gets its own height, measured with the same paper.', 6.5, [[-20, -40, 150], [-330, -760, 330], null, [-200, -720, 300]], () => { P.set('T1', 220, 1); P.change(1, false); P.set('paper', 1, 0.4); P.go({ x: 125, y: 125 }, 120); P.go({ z: 1 }, 15); P.go({ z: 0.4 }, 2); P.wait(0.8); P.go({ z: 6 }, 10); P.set('paper', 0, 0.3); });
  scene('Measure the extruder', 'The gears push 100 mm of filament. You measure how much really moved, and enter it.', 6, [[0, 0, 112], [-190, -560, 10], null, [-130, -520, 5]], () => { show('ext'); P.change(0, false); P.go({ x: 125, y: 118 }, 140); P.go({ z: 50 }, 25); tap(638, 175); P.set('str', 1, 9); P.wait(9.5); });
  scene('Line up the tools', 'T0 and T1 print facing lines. Find the pair that meets best and enter its number: here 3.', 13, [[-8, 4, 64], [0, -120, 335], [25, -50, 64], [0, -60, 225]], () => {
    P.set('str', 0, 0.2); show('offs0'); P.set('bed', 60, 2); const comb = (p, side, ex, ey) => {
      for (let q = 0; q < 2; q++) for (let k = -10; k <= 10; k++) { const len = k === 0 ? 14 : k % 5 === 0 ? 11 : 8, l = side ? len : -len, o = side * 0.5, a = q ? [60 + o, 150 + k * p] : [150 + k * p, 75 + o], b = q ? [60 + o + l, 150 + k * p] : [150 + k * p, 75 + o + l]; P.go({ x: a[0] + ex, y: a[1] + ey }, 150); P.go({ z: 0.3 }, 15); P.go({ x: b[0] + ex, y: b[1] + ey }, 45, { draw: 1, w: 0.9, h: 0.35 }); P.go({ z: 1 }, 15); }
    };
    P.go({ z: 5 }, 25); comb(4, 0, 0, 0); P.change(1, false); comb(4.1, 1, -0.3, 0.2); P.go({ z: 25 }, 25); P.go({ x: 230, y: 200 }, 150); const slow = 14; P.wait(slow * 0.35); show('offs1'); P.wait(slow * 0.65);
  });
  scene('Save the nozzle touch', 'Each nozzle presses the pin once. Every print then checks its height by itself.', 7.5, [[118, 92, 70], [-75, -150, 62], null, [-55, -125, 42]], () => {
    show('tch0'); tap(638, 439); P.set('bed', 60, 1); P.change(0, false); P.go({ z: 10 }, 25); P.go({ x: 215, y: 225 }, 180); P.go({ x: 250 }, 120); P.go({ z: 4 }, 15); P.go({ z: 0.5 }, 1.6); dot(125, 100, 66); P.wait(0.3); show('tch1'); P.wait(0.9); P.go({ z: 10 }, 12); P.go({ x: 215 }, 120);
  });
  scene('Printing is unlocked', 'All required steps are done. Pressure and vibration tests are extras for later.', 5, [[0, 20, 300], [-560, -1650, 420], null, [-520, -1750, 460]], () => { show('list3'); P.change(-1, false); P.go({ x: 125, y: 118 }, 120); P.go({ z: 80 }, 25); P.set('doors', 0, 1.5); P.wait(1.8); });
  P.end();

  // film time to machine time
  const at = t => { for (const s of scenes) if (t < s.b) return s.pa + (s.pb - s.pa) * clamp((t - s.a) / (s.b - s.a)); return P.length; };
  /* things that are only here during the calibration */
  const paper = shade(new THREE.Mesh(new THREE.BoxGeometry(148, 105, 0.3), paint('#f4f4ee', { transparent: true, side: THREE.DoubleSide }))); root.add(paper);
  const ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.13, 10, 40), new THREE.MeshBasicMaterial({ color: '#1fcf6a', transparent: true, depthTest: false })); ring.renderOrder = 9; root.add(ring);
  const belts = [-1, 1].map(s => { const n = 60, g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array((n + 1) * 6), 3)); const ix = []; for (let i = 0; i < n; i++) ix.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setIndex(ix); const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: '#1fcf6a', side: THREE.DoubleSide })); m.frustumCulled = false; root.add(m); return { m, s, n }; });
  const thread = shade(new THREE.Mesh(cyl(0.9, 0.9, 1, 0, 0, -0.5), paint('#eef1f3'))); root.add(thread);
  const coil = shade(new THREE.Mesh(new THREE.TorusGeometry(7, 0.9, 8, 40), paint('#eef1f3'))); root.add(coil);
  const lines = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), paint('#fff'), P.lines.length); lines.frustumCulled = false; root.add(lines); const cols = TOOLS.map(T => new THREE.Color(T.color)); P.lines.forEach((l, i) => lines.setColorAt(i, cols[l.tool]));
  const M4 = new THREE.Matrix4(), Q4 = new THREE.Quaternion(), UP = V(0, 0, 1), a_ = V(), b_ = V(), warmC = new THREE.Color('#ff6a2a');
  return {
    length: F, cams, scenes, taps, times: c0 => scenes.map(s => [s.title, c0 + s.a, c0 + s.b, +((s.pb - s.pa) / (s.b - s.a)).toFixed(1)]),
    state: t => P.state(at(t)),
    side: t => { const A = scenes[1].a, B = scenes.at(-1).b; return 330 * ease((t - A) / 0.85) * (1 - ease((t - B + 0.6) / 0.6)); },
    clean: t => !!scenes.find(q => t < q.b + 0 && t >= q.a)?.clean,
    screen: t => { const p = at(t); let n = 'list0'; for (const e of ev) if (e[0] <= p) n = e[1]; return n; },
    pose(t, s, on) {
      const c = s.c, X = s.x - 125, Y = s.y - 125, p = on ? at(Math.max(0, t)) : 0;
      paper.visible = on && c.paper > 0.01; if (paper.visible) { paper.material.opacity = c.paper; paper.position.set(18 + c.slide + (1 - c.paper) * 60, -14, 63.2); paper.rotation.z = 0.12 + c.slide * 0.002; }
      ring.visible = on && c.dot > 0.01; if (ring.visible) { ring.position.set(c.dx, c.dy, c.dz); ring.scale.setScalar(8 + (1 - c.dot) * 14); ring.material.opacity = c.dot; ring.rotation.set(1.1, 0, 0); }
      for (const q of belts) { q.m.visible = on && c.belt > 0.02; if (!q.m.visible) continue; const a = q.m.geometry.attributes.position; for (let i = 0; i <= q.n; i++) { const u = i / q.n, y = -152 + 150 * u, x = q.s * 156 + Math.sin(u * Math.PI) * 5 * Math.sin(p * 41 + (q.s > 0 ? 1 : 0)) * (0.35 + 0.65 * Math.exp(-((p * 0.8) % 1) * 2.5)), z = 253 + s.z - 139; a.setXYZ(i * 2, x, y, z - 3); a.setXYZ(i * 2 + 1, x, y, z + 3); } a.needsUpdate = true; }
      const bed = parts.voron_bed.mats, w = Math.round(c.warm), wh = (m, v) => { if (v) { m.emissive.copy(warmC); m.emissiveIntensity = v; } };
      if (on && w === 6) bed.forEach(m => wh(m, 0.35)); if (on && w >= 0 && w < 6) for (const m of [tools[w].hot, tools[w].p.mats[0]]) wh(m, m === tools[w].hot ? 1.2 : 0.35);
      const press = on && s.x > 245 && s.y > 220 && s.z < 1 ? s.z - 1 : 0; for (const n of ['touch_pin', 'touch_arm']) parts[n].o.position.z += press;
      thread.visible = coil.visible = on && c.str > 0.01; if (thread.visible) { const h = Math.min(s.z, c.str * 150); thread.position.set(X, Y, 63 + s.z); thread.scale.set(1, 1, Math.max(0.1, h)); coil.visible = c.str * 150 > s.z; coil.position.set(X, Y, 64); coil.scale.set(1, 1, 1 + c.str * 2); }
      let n = 0; if (on) while (n < P.lines.length && P.lines[n].t <= p) n++; lines.count = n; for (let i = 0; i < n; i++) { const l = P.lines[i], f = clamp((p - l.t) / l.d, 0.01, 1), L = Math.hypot(l.b.x - l.a.x, l.b.y - l.a.y); Q4.setFromAxisAngle(UP, Math.atan2(l.b.y - l.a.y, l.b.x - l.a.x)); M4.compose(a_.set(l.a.x + (l.b.x - l.a.x) * f / 2 - 125, l.a.y + (l.b.y - l.a.y) * f / 2 - 125, 63 + 0.2), Q4, b_.set(L * f, l.w, 0.4)); lines.setMatrixAt(i, M4); } lines.instanceMatrix.needsUpdate = true;
    },
    overlay(t, { X, W, H, word, caption, fade, scr }) {
      const s = scenes.find(q => t < q.b) || scenes.at(-1), i = scenes.indexOf(s); caption('', s.title, s.text, fade(t, s.a, s.b), 1500);
      X.globalAlpha = fade(t, s.a, s.b); word('First calibration', 90, H - 74 - 58 - 72, 36, '#1fcf6a', 600); if (s.clean) { X.globalAlpha = fade(t, s.a, s.b); word('Cables and tubes hidden for a clear view', 90, 92, 30, '#cdd6dd'); X.globalAlpha = 1; }
      const A = scenes[1].a, B = scenes.at(-1).b, a = ease((t - A - 0.1) / 0.6) * (1 - ease((t - B + 0.5) / 0.5)); if (a <= 0) return;
      const w = 760, h = 456, x = W - 90 - w + (1 - a) * 120, y = 170; X.globalAlpha = a; X.save(); X.fillStyle = '#05070899'; X.beginPath(); X.roundRect(x - 14, y - 14, w + 28, h + 28, 30); X.fill(); X.beginPath(); X.roundRect(x, y, w, h, 18); X.clip(); X.drawImage(scr[this.screen(t)] || scr.list0, x, y, w, h);
      const p = at(t); for (const q of taps) { const k = (p - q[0]) / (s.pb - s.pa) * (s.b - s.a); if (k >= 0 && k < 0.45) { X.beginPath(); X.arc(x + q[1] * w / 800, y + q[2] * w / 800, 12 + k * 60, 0, 7); X.fillStyle = `rgba(255,255,255,${0.55 * (1 - k / 0.45)})`; X.fill(); } }
      X.restore(); X.strokeStyle = '#3a454e'; X.lineWidth = 3; X.beginPath(); X.roundRect(x - 14, y - 14, w + 28, h + 28, 30); X.stroke(); X.globalAlpha = 1;
    }
  };
}
