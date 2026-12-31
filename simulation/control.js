// VNTC machine simulation: driving the printer by hand. Takes G-code lines, like the real printer's console,
// and keeps its rules (Klipper files: toolchange.cfg, power.cfg, purge.cfg, limits_starter_petg.cfg).
// No drawing in here, so it can be tested on its own.
(function (root) {
  const S = root.SIM || require('./sim.js'), { CFG, TOOLS, Program, idle, gap } = S;
  const HOT = 170, ROOM = 28;
  // top = where full power would end up, tau = how slowly it gets there (s). Estimates.
  const HEAT = { bed: { name: 'Bed', max: 115, top: 130, tau: 420, cool: 500 }, chamber: { name: 'Chamber', max: 45, top: 142, tau: 3021, cool: 700 }, dryer: { name: 'Dryer', max: 50, top: 70, tau: 900, cool: 900 } };
  TOOLS.forEach((T, i) => { HEAT['T' + i] = { name: 'T' + i, max: i === 5 ? 245 : 265, top: 320, tau: 62, cool: 90 }; });
  const AIR = { OFF: [0, -21], HEAT: [0.4, -21], FILTER: [1, -21], COOL: [1, 21] };
  const HELP = ['G28 home', 'G1 X100 Y100 Z10 F6000 move', 'G91 / G90 relative / absolute', 'T0 to T5 pick a tool', 'PARK_TOOL', 'M104 T0 S240 heat a tool, M109 also waits', 'M140 S80 bed, M141 S45 chamber', 'G1 E10 F300 push filament, M83 E relative', 'BED_LEVEL', 'CLEAN_NOZZLE', 'AIR_MODE MODE=FILTER, HEAT, COOL or OFF', 'DRY_START TEMP=50, DRY_STOP', 'M106 S255 / M107 part fan', 'SET_PIN PIN=chamber_light VALUE=0 light off, 1 on', 'M114 position', 'TURN_OFF_HEATERS', 'M112 emergency stop, FIRMWARE_RESTART'];

  class Control {
    constructor(saved) {
      this.log = []; this.queue = []; this.block = null; this.lines = []; this.stopped = false;
      this.goal = {}; for (const k in HEAT) this.goal[k] = 0;
      this.temp = {}; for (const k in HEAT) this.temp[k] = ROOM;
      this.air = 'OFF'; this.flap = -21; this.fan = 0; this.abs = true; this.absE = true; this.light = 1; this.F = 100; this.e0 = 0; this.back = 0;
      this.rest(saved?.s || idle());
      if (saved) { Object.assign(this.goal, saved.goal); Object.assign(this.temp, saved.temp); this.air = saved.air; this.light = saved.light ?? 1; this.stopped = saved.stopped; }
      this.note('Printer ready. Home it first.');
    }
    save() { return { s: this.state(), goal: this.goal, temp: this.temp, air: this.air, light: this.light, stopped: this.stopped }; }
    note(text, kind = 'info') { this.log.push({ text, kind }); if (this.log.length > 60) this.log.shift(); if (kind === 'error') this.error = text; this.changed = true; }
    rest(s) { this.play(new Program(s)); this.t = this.P.length; }
    play(P) { P.end(); const own = P.lines; P.lines = [...this.lines, ...own]; this.lines = P.lines.slice(-1600).map(l => ({ ...l, t: -1, d: 0.001 })); if (P.lines.length > 1690) P.lines = P.lines.slice(-1690); this.P = P; this.t = 0; this.fresh = true; }
    clearBed() { this.lines = []; if (!this.moving) this.rest(this.state()); }
    get moving() { return this.t < this.P.length; }
    get busy() { return this.moving || !!this.block || this.queue.length > 0; }
    state() {
      const s = this.P.state(this.t), c = s.c; Object.assign(c, this.temp);
      c.cfan = this.goal.chamber > 0 || this.temp.chamber > 44 ? 1 : 0; c.dfan = this.goal.dryer > 0 ? 1 : 0; c.ffan = AIR[this.air][0]; c.flap = this.flap; c.pfan = Math.max(c.pfan, this.fan);
      return s;
    }

    /* ---- time ---- */
    warm(dt) {
      for (const k in HEAT) {
        const h = HEAT[k], g = this.goal[k], T = this.temp[k];
        if (T < g) this.temp[k] = Math.min(g, h.top + (T - h.top) * Math.exp(-dt / h.tau));
        else { const to = Math.max(g, ROOM); this.temp[k] = to + (T - to) * Math.exp(-dt / h.cool); }
      }
      const f = AIR[this.air][1]; this.flap += Math.sign(f - this.flap) * Math.min(Math.abs(f - this.flap), dt * 30);
    }
    get rush() { return this.block ? 20 : this.moving ? this.P.factor(this.t) : 1; }
    tick(dt) {
      dt *= this.rush; this.warm(dt); this.t = Math.min(this.P.length, this.t + dt);
      if (this.block?.ready()) this.block = null;
      if (!this.moving && !this.block) this.next();
    }
    next() { let n = 0; while (this.queue.length && !this.moving && !this.block && n++ < 50) this.run(this.queue.shift()); }

    /* ---- commands ---- */
    send(text, o = {}) {
      for (const raw of text.split(/\n|;/)) {
        const line = raw.trim(); if (!line) continue; const w = line.toUpperCase().split(/\s+/), cmd = w[0];
        this.note(line, 'sent'); this.error = '';
        if (cmd === 'M112') { this.stop(); continue; }
        if (cmd === 'FIRMWARE_RESTART' || cmd === 'RESTART') { this.stopped = false; this.error = ''; this.cancel(); this.rest({ ...this.state(), homed: false }); this.note('Printer ready. Home it first.'); continue; }
        if (this.stopped) { this.note('The printer is stopped. Restart it first.', 'error'); continue; }
        const a = {}; for (const q of w.slice(1)) { const m = q.match(/^([A-Z_]+)=(.+)$/) || q.match(/^([A-Z])(-?[\d.]*)$/); if (m) a[m[1]] = m[2]; else a.bad = q; }
        const item = { cmd, a, jog: o.jog, lay: o.lay };
        const now = /^(M104|M140|M141|M106|M107|AIR_MODE|DRY_START|DRY_STOP|TURN_OFF_HEATERS|SET_PIN|M114|HELP|G9[01]|M8[23])$/.test(cmd);
        if (now && !this.queue.length && !this.block) this.run(item);
        else if (this.queue.length >= 20 || (o.jog && this.queue.length > 2)) this.note('Too many moves waiting.', 'error');
        else { this.queue.push(item); if (!this.moving && !this.block) this.next(); }
      }
    }
    cancel() { this.queue = []; this.block = null; }
    stop() {
      this.cancel(); const s = this.state(); s.homed = false; s.c.blob = 0; s.c.pfan = 0; this.stopped = true; for (const k in this.goal) this.goal[k] = 0; this.air = 'OFF'; this.fan = 0; this.lines = this.laid(); this.rest(s);
      this.note('Emergency stop. Motors and heaters are off, and the printer no longer knows where the head is.', 'error');
    }
    // only what was really printed when a move is cut short
    laid() { return this.P.lines.filter(l => l.t <= this.t).map(l => { const f = Math.min(1, (this.t - l.t) / l.d); return { ...l, b: { x: l.a.x + (l.b.x - l.a.x) * f, y: l.a.y + (l.b.y - l.a.y) * f, z: l.b.z }, t: -1, d: 0.001 }; }); }
    fail(m) { this.note(m, 'error'); this.queue = []; }
    wait(item, text, ready) { if (ready()) return false; this.queue.unshift(item); this.block = { text, ready }; return true; }
    num(a, k, d) { const v = a[k] === undefined ? d : parseFloat(a[k]); return Number.isFinite(v) ? v : d; }
    heat(k, v) {
      const h = HEAT[k];
      if (!(v >= 0)) return this.fail('Give a temperature of 0 or more.'), false;
      if (v > h.max) {
        if (k === 'chamber' || k === 'dryer') { this.note(`${h.name} limited to ${h.max} °C while the printed parts are PETG.`); v = h.max; }
        else return this.fail(`${h.name} can go up to ${h.max} °C.`), false;
      }
      this.goal[k] = v; return true;
    }
    // power.cfg: at most three hotends heat from cold at once
    slot(item, i, v) {
      if (v - this.temp['T' + i] <= 20) return false;
      const cold = () => TOOLS.map((_, n) => n).filter(n => n !== i && this.goal['T' + n] > 0 && this.goal['T' + n] - this.temp['T' + n] > 20);
      return this.wait(item, `The power supply heats ${3} cold tools at once. T${i} waits for its turn.`, () => cold().length < 3);
    }
    hot(i) { return this.temp['T' + i] >= HOT; }
    needHot(i) { if (this.hot(i) || this.goal['T' + i] >= HOT) return true; this.fail(`Heat T${i} first: the gears cannot open or close on a cold tool.`); return false; }

    run(item) {
      const { cmd, a } = item, s = this.state(), tool = s.tool, go = f => { const P = new Program(s); f(P); this.play(P); };
      if (a.bad) return this.fail(`I don't understand "${a.bad}". Type HELP for the list.`);
      const pick = /^T(\d+)$/.exec(cmd);
      if (pick || cmd === 'CHANGE_TOOL' || cmd === 'PARK_TOOL') {
        const i = pick ? +pick[1] : cmd === 'PARK_TOOL' ? -1 : this.num(a, 'TOOL', -2);
        if (!Number.isInteger(i) || i < -1 || i > 5) return this.fail('TOOL must be -1 to 5.');
        if (i === tool) return this.note(i < 0 ? 'No tool is mounted.' : `T${i} is already on the head.`);
        if (!s.homed) return this.fail('Home the printer before changing tools.');
        for (const k of [tool, i]) if (k >= 0 && !this.needHot(k)) return;
        const need = [tool, i].filter(k => k >= 0);
        if (this.wait(item, `Waiting for ${need.filter(k => !this.hot(k)).map(k => 'T' + k).join(' and ')} to pass ${HOT} °C, so the gears move on warm filament.`, () => need.every(k => this.hot(k)))) return;
        return go(P => {
          const b = { ...P.p }; if (P.p.x > 215) { P.go({ z: Math.max(P.p.z, 10) }, CFG.vz); P.go({ x: 215 }, 100); }
          // never back into the space in front of the docks
          P.change(i, true, { x: Math.min(b.x, 215), y: Math.max(b.y, CFG.frontClear), z: Math.max(b.z, b.x > 215 ? 10 : 0) }); this.back = 0;
        });
      }
      switch (cmd) {
        case 'HELP': for (const h of HELP) this.note(h); return;
        case 'G90': this.abs = true; return; case 'G91': this.abs = false; return;
        case 'M82': this.absE = true; return; case 'M83': this.absE = false; return;
        case 'M114': return this.note(`X:${s.x.toFixed(2)} Y:${s.y.toFixed(2)} Z:${s.z.toFixed(2)}`);
        case 'G4': return go(P => P.wait(Math.min(600, this.num(a, 'P', 0) / 1000 + this.num(a, 'S', 0))));
        case 'G92': if (a.X || a.Y || a.Z) return this.fail('Only G92 E works here.'); this.e0 = this.num(a, 'E', 0); return;
        case 'M106': this.fan = Math.max(0, Math.min(1, this.num(a, 'S', 255) / 255)); return; case 'M107': this.fan = 0; return;
        case 'M140': case 'M190': case 'M141': case 'M191': {
          const k = /14/.test(cmd) ? (cmd === 'M140' ? 'bed' : 'chamber') : cmd === 'M190' ? 'bed' : 'chamber'; if (!this.heat(k, this.num(a, 'S', 0))) return;
          if (k === 'chamber' && this.goal.chamber > 0) this.air = 'HEAT';
          if (k === 'chamber' && !this.goal.chamber && this.air === 'HEAT') this.air = 'OFF';
          if (/9/.test(cmd) && this.goal[k]) this.wait({ cmd: 'G4', a: {} }, `Waiting for the ${k} to reach ${this.goal[k]} °C.`, () => this.temp[k] >= this.goal[k] - 1); return;
        }
        case 'M104': case 'M109': {
          const i = this.num(a, 'T', tool), v = this.num(a, 'S', 0); if (i < 0) return this.fail('Mount a tool first, or name one: M104 T0 S240.'); if (!TOOLS[i]) return this.fail('The tools are T0 to T5.');
          if (v <= HEAT['T' + i].max && this.slot(item, i, v)) return; if (!this.heat('T' + i, v)) return;
          if (cmd === 'M109' && v) this.wait({ cmd: 'G4', a: {} }, `Waiting for T${i} to reach ${v} °C.`, () => this.temp['T' + i] >= this.goal['T' + i] - 2); return;
        }
        case 'TURN_OFF_HEATERS': for (const k in this.goal) this.goal[k] = 0; if (this.air === 'HEAT') this.air = 'OFF'; return this.note('All heaters are off.');
        case 'DRY_START': { const v = this.num(a, 'TEMP', 45); if (v < 30) return this.fail('TEMP must be 30 or more.'); if (this.heat('dryer', v)) this.note(`Drying at ${this.goal.dryer} °C.`); return; }
        case 'DRY_STOP': this.goal.dryer = 0; return;
        case 'AIR_MODE': {
          const m = (a.MODE || 'OFF'); if (!AIR[m]) return this.fail('MODE must be HEAT, COOL, FILTER or OFF.');
          if (m === 'COOL' && this.goal.chamber) { this.goal.chamber = 0; this.note('The chamber heater is off, because the air now goes outside.'); } this.air = m; return;
        }
        case 'SET_PIN': { if (a.PIN !== 'CHAMBER_LIGHT') return this.fail('The only pin here is chamber_light.'); const v = this.num(a, 'VALUE', NaN); if (!(v >= 0 && v <= 1)) return this.fail('VALUE goes from 0 (off) to 1 (full).'); this.light = v; return; }
        case 'M84': case 'M18': s.homed = false; this.rest(s); return this.note('Motors off. Home again before the next move.');
        case 'G28': if (tool >= 0 && !this.needHot(tool)) return; if (tool >= 0 && this.wait(item, `Waiting for T${tool}: it is parked before the bed is touched.`, () => this.hot(tool))) return;
          return go(P => { P.home(); this.back = 0; });
        case 'BED_LEVEL': case 'QUAD_GANTRY_LEVEL': if (!s.homed) return this.fail('Home the printer first.'); if (tool >= 0 && !this.needHot(tool)) return; if (tool >= 0 && this.wait(item, `Waiting for T${tool}: it is parked before the bed is touched.`, () => this.hot(tool))) return;
          return go(P => { if (P.p.x > 215) { P.go({ z: Math.max(P.p.z, 10) }, CFG.vz); P.go({ x: 215 }, 100); } if (P.tool >= 0) P.change(-1); P.level([35, 45, 215, 220]); });
        case 'CLEAN_NOZZLE': if (!s.homed) return this.fail('Home the printer first.'); if (tool < 0) return this.fail('Mount a tool first.'); if (!this.hot(tool)) return this.fail('Heat the nozzle first.');
          return go(P => { P.go({ z: Math.max(P.p.z, CFG.station.z) }, CFG.vz); P.purge(); });
        case 'G0': case 'G1': return this.move(item, s, go);
      }
      this.fail(`Unknown command "${cmd}". Type HELP for the list.`);
    }

    move(item, s, go) {
      const { a, jog, lay } = item, tool = s.tool, rel = jog || !this.abs, to = {}; let e = 0;
      if (a.F) { const f = this.num(a, 'F', 0) / 60; if (f <= 0) return this.fail('The speed F must be above 0.'); this.F = Math.min(300, f); }
      for (const k of ['X', 'Y', 'Z']) if (a[k] !== undefined) { const v = this.num(a, k, NaN), q = k.toLowerCase(); if (!Number.isFinite(v)) return this.fail(`Give a number after ${k}.`); to[q] = rel ? s[q] + v : v; }
      const axes = Object.keys(to), min = { x: 0, y: -14, z: tool >= 0 ? 0 : CFG.probe.z }, max = { x: CFG.max.x, y: CFG.max.y, z: CFG.max.z };
      if (axes.length && !s.homed) return this.fail('Must home first: the printer does not know where the head is.');
      for (const q of axes) {
        if (jog) to[q] = Math.max(min[q], Math.min(max[q], to[q]));
        else if (to[q] < min[q] - 1e-6 || to[q] > max[q] + 1e-6) return this.fail(q === 'z' && to[q] < min.z ? 'That would press into the bed.' : `Move out of range: ${q.toUpperCase()} goes from ${min[q]} to ${max[q]}.`);
      }
      const b = { x: to.x ?? s.x, y: to.y ?? s.y, z: to.z ?? s.z }, L = Math.hypot(b.x - s.x, b.y - s.y, b.z - s.z), flat = Math.hypot(b.x - s.x, b.y - s.y);
      if (a.E !== undefined) { const v = this.num(a, 'E', NaN); if (!Number.isFinite(v)) return this.fail('Give a number after E.'); const add = jog || !this.absE || !this.abs; e = add ? v : v - this.e0; this.e0 = add ? this.e0 + v : v; }
      if (lay && flat > 0) e = flat * 0.3;
      if (e) {
        if (tool < 0) return this.fail('Pick up a tool first: the head alone holds no filament.');
        if (!this.hot(tool)) return this.fail(`T${tool} is too cold to move filament. It needs ${HOT} °C.`);
        if (!flat && Math.abs(e) > 100) return this.fail('Move at most 100 mm of filament at a time.');
      }
      if (jog && !e && L < 1e-6) return this.note('The head is at the end of its travel.');
      const n = Math.max(1, Math.ceil(L)), from = gap(s, true).d;
      for (let i = 1; i <= n; i++) {
        const f = i / n, g = gap({ x: s.x + (b.x - s.x) * f, y: s.y + (b.y - s.y) * f, z: s.z + (b.z - s.z) * f, tool }, true);
        // after an emergency stop the head may stand inside a dock: moving away stays possible
        if (g.d <= 0 && !(from <= 0 && g.d >= from)) return this.fail(`Not moved: the ${g.a} would hit the ${g.b}. The real printer does not check this, so be careful there.`);
      }
      const v = tool === 5 ? Math.min(60, this.F) : this.F;
      this.back = Math.max(0, this.back - e); const open = this.back >= CFG.gearOpen - 0.01;
      if (open && e < 0) this.note('Turning back 5 mm opens the gears. Push 6 mm forward to close them.');
      go(P => {
        const E = 'E' + tool, draw = e > 0 && flat > 0 && b.z <= 3 && s.z <= 3;
        if (e) P.set('gear', open ? 1 : 0, 0.2);
        if (L > 1e-6) P.go(b, draw ? Math.min(v, 80) : v, draw ? { draw: 1, e, h: Math.max(0.2, Math.min(0.6, b.z || 0.2)) } : { e });
        else if (e) { const d = Math.abs(e) / Math.max(1, Math.min(a.F ? this.F : 5, 30)); if (e > 0) P.set('blob', Math.min(1, e / 25), d); P.set(E, P.val(E) + e, d); P.wait(d); if (e > 0) { P.set('blob', 0, 0.4); P.wait(0.4); } }
      });
    }

    // what to show as the headline
    status() {
      const s = this.state();
      if (this.stopped) return ['Emergency stop', 'Everything is off. Tap Restart, then home the printer again.'];
      if (this.block) return ['Waiting', this.block.text + ' Shown 20 times faster.'];
      if (this.error) return ['Not done', this.error];
      if (this.moving) { let q = null; for (const w of this.P.says) if (w.t <= this.t) q = w; return q ? [q.title, q.text] : ['Moving', '']; }
      if (!s.homed) return ['Not homed yet', 'Tap Home first. Until then the printer refuses every move, because it does not know where the head is.'];
      return s.tool < 0 ? ['Ready, no tool on the head', 'Move the head, or tap a tool. A cold tool is heated first.'] : [`Ready with T${s.tool}`, `${TOOLS[s.tool].mat}. Go down to Z 0.6, switch on "Lay filament" and move to draw on the bed.`];
    }
  }
  const api = { Control, HEAT, AIR };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.CONTROL = api;
})(typeof self !== 'undefined' ? self : this);
