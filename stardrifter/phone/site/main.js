// Loading, input, sound, menus and the main loop. The rules of the game live in game.wasm, the pictures in render.js.
{
const $ = s => document.querySelector(s), el = (t, c, h) => { const e = document.createElement(t); if (c) e.className = c; if (h != null) e.textContent = h; return e; };
const ST = { TITLE: 0, INTRO: 1, SPACE: 2, LANDING: 3, GROUND: 4, TAKEOFF: 5, ENDING: 6 }, K = { A: 1, B: 2, X: 4, Y: 8, START: 64 };
const ICON = { PLANET: 42, SHARD: 48, CRYSTAL: 49, HEART: 50, SHIP: 51, HERO: 52, PYLON: 53, TEMPLE: 54, GATE: 55 };
const store = { get(k) { try { return localStorage.getItem('stardrifter.' + k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem('stardrifter.' + k, v); } catch (e) { /* private mode: play on without saving */ } } };
let game, st = new Array(256).fill(0), memorySave = null;
const str = (...a) => { const m = new Uint8Array(game.memory.buffer); let p = game.text(...a, ...Array(4 - a.length).fill(0)), e = p; while (m[e]) e++; return new TextDecoder().decode(m.subarray(p, e)); };
const setIcon = (e, i) => { e.style.backgroundPosition = `${i % 10 / 9 * 100}% ${(i / 10 | 0) / 5 * 100}%`; return e; }, icon = i => setIcon(el('i', 'ic'), i);

// ------------------------------------------------------------------ loading
const b64 = { enc: u => btoa(String.fromCharCode(...u)), dec: s => Uint8Array.from(atob(s), c => c.charCodeAt(0)) };   // data files travel as text
const SIZE = { 'game.wasm': 109869, 'data/models.txt': 2964644, 'data/ground.jpg': 422792, 'data/swatch.jpg': 434260, 'data/leaves.webp': 117380, 'data/fx.png': 96104, 'data/fx.mp3': 695267, 'data/sounds.json': 1685, 'data/icons.webp': 245614, 'data/logo.webp': 28000, 'data/songs.json': 169, 'data/planet0.txt': 589688, 'data/planet1.txt': 695964, 'data/planet2.txt': 660240, 'data/planet3.txt': 729252, 'data/planet4.txt': 639488, 'data/planet5.txt': 595712, 'data/globe0.jpg': 253988, 'data/globe1.jpg': 277865, 'data/globe2.jpg': 234868, 'data/globe3.jpg': 288922, 'data/globe4.jpg': 199899, 'data/globe5.jpg': 226548, 'data/land0.jpg': 334158, 'data/mask0.jpg': 593376 };
const got = {}, total = Object.values(SIZE).reduce((a, b) => a + b);
async function get(url) {
  for (let n = 0; ; n++) try {
    const r = await fetch(url); if (!r.ok) throw Error(`${url}: ${r.status}`);
    if (!r.body || !SIZE[url]) return await r.arrayBuffer();
    const rd = r.body.getReader(), parts = []; let len = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); len += value.length; got[url] = Math.min(len, SIZE[url]); progress(); }
    got[url] = SIZE[url]; const o = new Uint8Array(len); let at = 0; for (const p of parts) { o.set(p, at); at += p.length; } return o.buffer;
  } catch (e) { if (n > 2) throw e; await new Promise(f => setTimeout(f, 600 * (n + 1))); }
}
const progress = () => { $('.bar i').style.transform = `scaleX(${Object.values(got).reduce((a, b) => a + b, 0) / total})`; };
const unzip = async b => { return new Response(new Blob([b64.dec(new TextDecoder().decode(b))]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); };
const image = async url => { const b = new Blob([await get(url)], { type: url.endsWith('png') ? 'image/png' : url.endsWith('webp') ? 'image/webp' : 'image/jpeg' }); return await new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(Error(url)); i.src = URL.createObjectURL(b); }); };
const looks = [];
const loadLook = i => looks[i] = looks[i] || Promise.all([image(`data/land${i}.jpg`), image(`data/mask${i}.jpg`), globes[i]]).then(([land, mask, globe]) => Render.addPlanet(i, { land, mask, globe })).catch(() => { looks[i] = null; setTimeout(() => loadLook(i), 3000); });
let globes = [], icons;

// ------------------------------------------------------------------ sound
const FX = ['jump', 'step', 'jet', 'crystal', 'blip', 'open', 'back', 'scan', 'found', 'pylon', 'shard', 'hurt', 'boost', 'land', 'pulse', 'chirp', 'growl', 'splash', 'buy', 'deny', 'heal'];
const BUZZ = { hurt: [40, 30, 60], found: 25, pylon: [30, 40, 30, 40, 80], shard: [60, 60, 60, 60, 140], land: 60, boost: 40, crystal: 12, pulse: 20, splash: 15 };
const buzz = v => { if (haptic && v && navigator.vibrate) try { navigator.vibrate(v); } catch (e) { /* blocked */ } };
let haptic = store.get('buzz') !== '0';
const sound = { ctx: null, songs: [], want: -1, cur: -1, bufs: {}, amb: {}, on: store.get('sound') !== '0', mv: +(store.get('music') ?? .7), ev: +(store.get('effects') ?? .8),
  unlock() {
    if (!this.ctx) {
      const C = window.AudioContext || window.webkitAudioContext; if (!C) return; const c = this.ctx = new C(), G = to => { const g = c.createGain(); g.connect(to); return g; };
      const lim = c.createDynamicsCompressor(); lim.threshold.value = -9; lim.ratio.value = 6; lim.connect(c.destination);
      this.out = G(lim); this.wet = c.createBiquadFilter(); this.wet.type = 'lowpass'; this.wet.frequency.value = 20000; this.wet.connect(this.out);
      this.mus = G(this.out); this.eff = G(this.wet); this.volume();
      const dec = b => new Promise((ok, no) => c.decodeAudioData(b.slice(0), ok, no));
      dec(this.raw).then(b => { this.bank = b; }).catch(() => {});
      for (const k in this.map.amb) get(`data/amb_${k}.mp3`).then(dec).then(b => { const g = G(this.eff), s = c.createBufferSource(); g.gain.value = 0; s.buffer = b; s.loop = true; s.loopStart = .5; s.loopEnd = .5 + this.map.amb[k]; s.connect(g); s.start(0, .5); this.amb[k] = { g, s, v: 0 }; }).catch(() => {});
    }
    if (this.ctx.state !== 'running') this.ctx.resume().catch(() => {});
    this.music(this.want);
  },
  volume() { if (!this.out) return; this.out.gain.value = this.on ? 1 : 0; this.mus.gain.value = this.mv * .8; this.eff.gain.value = this.ev; },
  clip(name, vol, rate = 1) { const l = this.map.fx[name]; if (!this.bank || !l) return; const [at, len] = l[Math.random() * l.length | 0], s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = this.bank; s.playbackRate.value = rate; g.gain.value = vol; s.connect(g).connect(this.eff); s.start(0, at, len); },
  play(i) {
    const n = FX[i], r = Math.random(); buzz(BUZZ[n]); if (!this.ctx) return;
    if (n === 'step') { const w = st[1], low = Math.hypot(...v3(62)) - st[92] - st[93] < .7; this.clip('step_' + (st[27] ? 'water' : w === 5 && low ? 'sand' : ['grass', 'sand', 'snow', 'dirt', 'rock', 'grass'][w] || 'rock'), .5, .92 + r * .16); }
    else this.clip(n, n === 'scan' ? .45 : n === 'blip' ? .6 : .9, ['jump', 'splash', 'growl', 'chirp', 'crystal'].includes(n) ? .92 + r * .16 : 1);
  },
  jet(on) { if (!this.ctx) return; const t = this.ctx.currentTime; if (this.js) { const j = this.js; this.js = null; j.g.gain.setTargetAtTime(0, t, .06); j.s.stop(t + .4); } if (on && this.bank) { const [at, len] = this.map.fx.jet[0], s = this.ctx.createBufferSource(), g = this.ctx.createGain(); s.buffer = this.bank; s.loop = true; s.loopStart = at; s.loopEnd = at + len; g.gain.value = 0; g.gain.setTargetAtTime(.55, t, .05); s.connect(g).connect(this.eff); s.start(0, at); this.js = { s, g }; } },
  around(dt) {                                                      // what the place sounds like: wind, birds, water, lava, engines
    if (!this.ctx || (this.at = (this.at || 0) - dt) > 0) return; this.at = .25;
    const s = st[0], w = st[1], v = { birds: 0, wind: 0, night: 0, waves: 0, lava: 0, engine: 0 }; let cut = 20000;
    if (!menu.open || s === ST.TITLE) {
      if (s === ST.GROUND && w >= 0) {
        const p = v3(62), r = Math.hypot(...p), day = Math.min(1, Math.max(0, (p[0] * st[94] + p[1] * st[95] + p[2] * st[96]) / r * 3 + .4)), alt = r - st[92], shore = Math.max(0, 1 - Math.max(0, alt - st[93]) / 3.5), high = Math.min(1, Math.max(0, alt / 14));
        v.wind = [.3, .75, .95, .25, .5, .4][w] * (.7 + high * .7); v.birds = [.75, 0, 0, 0, 0, .55][w] * day; v.night = w === 4 || w === 2 ? 0 : w === 3 ? .55 : (1 - day) * .8;
        if (w === 4) v.lava = .25 + shore * .9; else if (w !== 2) v.waves = shore * (w === 5 ? 1 : .6);
        if (st[27]) cut = 900;
        if (w === 4 && Math.random() < .008) this.clip('thunder', .3, .7 + Math.random() * .3);
      } else if (s === ST.SPACE) v.engine = .2 + Math.min(1, st[6] / 60) * .6 + st[23] * .2; else if (s === ST.LANDING || s === ST.TAKEOFF) { v.engine = .8; v.wind = .5; } else if (s === ST.TITLE) v.wind = .15;
    }
    const t = this.ctx.currentTime; this.wet.frequency.setTargetAtTime(cut, t, .12);
    for (const k in this.amb) { const a = this.amb[k]; if (Math.abs(a.v - v[k]) > .01) { a.v = v[k]; a.g.gain.setTargetAtTime(v[k], t, .7); } }
  },
  async music(i) {
    this.want = i; if (!this.ctx || i === this.cur) return;
    this.cur = i; const c = this.ctx;
    if (this.now) { const n = this.now; this.now = null; n.g.gain.setTargetAtTime(0, c.currentTime, .35); n.s.stop(c.currentTime + 2); }
    if (i < 0) return;
    const [name, len] = this.songs[i];
    try { this.bufs[i] = this.bufs[i] || await new Promise(async (ok, no) => { try { c.decodeAudioData(await get(`data/${name}.mp3`), ok, no); } catch (e) { no(e); } }); } catch (e) { if (this.cur === i) this.cur = -1; return; }
    for (const k in this.bufs) if (+k !== i && +k !== 1) delete this.bufs[k];    // decoded music is large, keep two
    if (this.cur !== i || this.now) return;
    const s = c.createBufferSource(), g = c.createGain(); s.buffer = this.bufs[i]; s.loop = true; s.loopStart = .5; s.loopEnd = .5 + len; g.gain.value = 0; g.gain.setTargetAtTime(1, c.currentTime, .5); s.connect(g).connect(this.mus); s.start(); this.now = { s, g };
  } };

// ------------------------------------------------------------------ input
const input = { held: 0, tap: 0, ax: 0, ay: 0, yaw: 0, pitch: 0, scan: 0, keys: new Set() };
let sens = +(store.get('sens') || 1), invert = store.get('invert') === '1';
function bindInput() {
  const T = $('#touch'), stick = $('#stick'), knob = stick.firstElementChild, who = {};
  T.addEventListener('pointerdown', e => {
    sound.unlock(); const left = e.clientX < innerWidth * .5 && e.pointerType !== 'mouse';
    if (left && who.stick === undefined) { who.stick = e.pointerId; who.x = Math.max(e.clientX, 70); who.y = Math.min(e.clientY, innerHeight - 70); stick.style.left = who.x + 'px'; stick.style.top = who.y + 'px'; stick.classList.add('on'); move(e); }
    else if (who.look === undefined) { who.look = e.pointerId; who.lx = e.clientX; who.ly = e.clientY; }
    try { T.setPointerCapture(e.pointerId); } catch (x) { /* pointer already gone */ }
  });
  const move = e => {
    if (e.pointerId === who.stick) { let x = (e.clientX - who.x) / 52, y = (e.clientY - who.y) / 52; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } knob.style.transform = `translate(${x * 46}px,${y * 46}px)`; const d = v => Math.abs(v) < .1 ? 0 : v; input.ax = d(x); input.ay = d(-y); }
    else if (e.pointerId === who.look) { const k = 3.4 / Math.min(innerWidth, innerHeight) * sens; input.yaw += (e.clientX - who.lx) * k; input.pitch += (e.clientY - who.ly) * k * .7 * (invert ? -1 : 1); who.lx = e.clientX; who.ly = e.clientY; }
  };
  const up = e => { if (e.pointerId === who.stick) { who.stick = undefined; input.ax = input.ay = 0; stick.classList.remove('on'); } if (e.pointerId === who.look) who.look = undefined; };
  T.addEventListener('pointermove', move); for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) T.addEventListener(n, up);
  for (const [id, k] of [['#bA', K.A], ['#bB', K.B], ['#bX', K.X], ['#bY', K.Y]]) {
    const b = $(id), off = () => { b.classList.remove('on'); input.held &= ~k; };
    b.addEventListener('pointerdown', e => { e.preventDefault(); sound.unlock(); b.classList.add('on'); input.held |= k; input.tap |= k; try { b.setPointerCapture(e.pointerId); } catch (x) { /* fine */ } buzz(8); });
    for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) b.addEventListener(n, off);
  }
  const KEY = { Space: K.A, KeyJ: K.B, KeyE: K.X, KeyF: K.Y, Enter: K.START };
  addEventListener('keydown', e => { if (e.repeat) return; sound.unlock(); input.keys.add(e.code); if (KEY[e.code]) { input.tap |= KEY[e.code]; if (e.code === 'Space') e.preventDefault(); } if (e.code === 'Escape' || e.code === 'KeyM') menu.toggle(); });
  addEventListener('keyup', e => input.keys.delete(e.code)); addEventListener('blur', () => { input.keys.clear(); input.held = 0; });
  document.addEventListener('contextmenu', e => e.preventDefault());
  document.addEventListener('gesturestart', e => e.preventDefault());
  document.addEventListener('touchmove', e => { if (!e.target.closest('main')) e.preventDefault(); }, { passive: false });
  document.addEventListener('visibilitychange', () => { if (sound.ctx) document.hidden ? sound.ctx.suspend() : sound.ctx.resume(); last = 0; });
  input.key = KEY;
}
let padHeld = 0;
function poll(dt) {
  const k = input.keys, on = (...c) => c.some(x => k.has(x)) ? 1 : 0; let held = input.held, ax = input.ax + on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), ay = input.ay + on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), yaw = input.yaw + (on('KeyL') - on('KeyK')) * 2.2 * dt, pitch = input.pitch;
  for (const c of k) held |= input.key[c] || 0;
  let pads = []; try { pads = navigator.getGamepads ? [...navigator.getGamepads()] : []; } catch (e) { /* not allowed here */ }
  for (const p of pads) if (p && p.connected && p.axes.length > 1) { const d = v => Math.abs(v) < .16 ? 0 : v, b = i => p.buttons[i] && p.buttons[i].pressed; ax += d(p.axes[0]); ay -= d(p.axes[1]); yaw += d(p.axes[2] || 0) * 2.6 * dt; pitch += d(p.axes[3] || 0) * 1.6 * dt; held |= (b(0) ? K.A : 0) | (b(1) ? K.B : 0) | (b(2) ? K.X : 0) | (b(3) ? K.Y : 0); if (b(9) && !padHeld) menu.toggle(); padHeld = b(9); }
  held |= input.tap; input.tap = 0; input.yaw = input.pitch = 0;
  const l = Math.hypot(ax, ay); if (l > 1) { ax /= l; ay /= l; }
  return [held, ax, ay, yaw, pitch, held & K.Y ? 1 : 0];
}

// ------------------------------------------------------------------ heads-up display
const last_ = {}, set = (k, v, f) => { if (last_[k] !== v) { last_[k] = v; f(v); } }, show = (s, on) => set('show' + s, !!on, v => $(s).classList.toggle('hide', !v));
const toCss = (p) => { const v = Render.view; if (!v) return null; const m = v.VP, w = m[3] * p[0] + m[7] * p[1] + m[11] * p[2] + m[15]; if (w <= .1) return null; return [((m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12]) / w * .5 + .5) * innerWidth, (.5 - (m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13]) / w * .5) * innerHeight]; };
const bits = v => { let n = 0; for (; v; v &= v - 1) n++; return n; }, v3 = i => [st[i], st[i + 1], st[i + 2]];
const label = Array.from({ length: 7 }, () => null);
function hud() {
  const s = st[0], ground = s === ST.GROUND, fly = s === ST.SPACE, play = ground || fly || s === ST.LANDING || s === ST.TAKEOFF, open = menu.open;
  show('#hud', play && !open); show('#touch', play && !open); show('#title', s === ST.TITLE && !open); show('#story', s === ST.INTRO); show('#ending', s === ST.ENDING && !open);
  set('flying', fly, v => $('#hud').classList.toggle('flying', v));
  if (s === ST.INTRO) set('page', Math.min(st[20], 3), k => { $('#story p').textContent = [0, 1, 2].map(i => str(4, k, i)).filter(Boolean).join(' '); $('#story button').textContent = k === 3 ? 'Take the controls' : 'Continue'; }); else last_.page = -1;
  if (s === ST.TITLE) set('have', st[19] > 0, v => { $('#cont').classList.toggle('hide', !v); $('#fresh').classList.toggle('alt', v); });
  if (s === ST.ENDING) { set('credits', 1, () => { const d = $('#ending div'); d.textContent = ''; for (let i = 0; i < 7; i++) { const p = el('p'); p.append(el(i === 4 ? 'b' : 'span', '', i === 4 ? 'Stardrifter' : str(8, i))); d.append(p); } }); document.querySelectorAll('#ending p').forEach((p, i) => p.classList.toggle('on', st[21] > 2 + i * 1.6)); $('#ending button').classList.toggle('hide', st[21] < 9); } else last_.credits = 0;
  // messages
  set('toast', st[11] > .3 ? str(5) + '|' + str(6) + '|' + st[12] : '', v => { const t = $('#toast'); t.classList.toggle('on', !!v); if (!v) return; const [a, b, i] = v.split('|'); t.querySelector('b').textContent = a; t.querySelector('span').textContent = b; setIcon(t.querySelector('.ic'), +i); });
  const ban = ground && st[21] < 3.4 && st[11] <= 0 && !open;
  set('banner', ban ? st[1] + 1 : 0, v => { const b = $('#banner'); if (v) { b.querySelector('b').textContent = str(0, st[1]); b.querySelector('span').textContent = str(1, st[1]); b.style.setProperty('--c', '#' + game.info(st[1], 4).toString(16).padStart(6, '0')); } b.classList.toggle('on', v > 0); });
  radar(ground && !open && !photo.on);
  if (!play || open) { label.forEach((l, i) => { if (l) { l.remove(); label[i] = null; } }); return; }
  set('lumens', st[5], v => { $('#lumens b').textContent = v; });
  show('#topleft', ground); show('#speed', fly);
  if (ground) {
    set('hp', st[2], v => { const h = $('#hearts'); h.textContent = ''; for (let i = 0; i < 5; i++) { const x = icon(ICON.HEART); if (i >= v) x.classList.add('off'); h.append(x); } });
    show('#heat', st[4] > .02); if (st[4] > .02) { set('heatk', st[1], v => { const h = $('#heat'); h.querySelector('span').textContent = v === 2 ? 'Cold' : 'Heat'; h.style.setProperty('--c', v === 2 ? '#9ae0ff' : '#ff7a30'); }); $('#heat i').style.transform = `scaleX(${Math.min(1, st[4])})`; }
    set('fuelon', st[3] < .99, v => $('#fuel').classList.toggle('on', v)); if (st[3] < .99) $('#fuel i').style.transform = `scaleX(${Math.max(0, st[3])})`;
  } else set('speed', Math.round(st[6] * 10 / 5) * 5, v => { $('#speed b').textContent = v; });
  // buttons say what they do right now
  const raw = str(7), act = raw.charCodeAt(0) === 1 ? raw.slice(2) : '', hold = raw.includes('\u0002');
  show('#bX', !!act); if (act) set('act', act, v => { $('#bX span').textContent = v === 'Board ship' ? 'Board' : v === 'Awaken pylon' ? 'Awaken' : v; });
  show('#bY', ground && st[7] >= 0); show('#pad', ground || fly);
  set('la', ground ? 'Jump' : 'Boost', v => { $('#bA span').textContent = v; }); set('lb', ground ? 'Pulse' : 'Brake', v => { $('#bB span').textContent = v; });
  set('hint', st[10] ? 'Autopilot' : act || hold ? '' : raw, v => { $('#hint').textContent = v; });
  const r = ground && st[7] >= 0 ? toCss(v3(77)) : null, R = $('#reticle');
  set('ret', !!r, v => { R.style.display = v ? 'block' : 'none'; });
  if (r) { R.style.transform = `translate(${r[0]}px,${r[1]}px)`; R.querySelector('.prog').style.strokeDashoffset = 252 * (1 - Math.min(1, st[8])); }
  goal(ground);
  // names of the worlds while flying
  const o = st[1] >= 0 ? v3(130 + st[1] * 3) : [0, 0, 0];
  for (let i = 0; i < 7; i++) {
    const w = i < 6 ? v3(130 + i * 3) : v3(86), rel = w.map((v, k) => v - o[k]), c = fly ? toCss(rel) : null, d = Math.hypot(...w.map((v, k) => v - st[83 + k])), goal = st[9] === i, vis = c && (goal || d > 160) && c[0] > 24 && c[0] < innerWidth - 24 && c[1] > 60 && c[1] < innerHeight - 60;
    if (!vis) { if (label[i]) { label[i].remove(); label[i] = null; } continue; }
    if (!label[i]) { label[i] = el('div', '', i < 6 ? cap(str(0, i)) : 'Star Gate'); label[i].append(el('small')); $('#labels').append(label[i]); }
    label[i].classList.toggle('goal', goal); label[i].style.transform = `translate(calc(${c[0]}px - 50%),${c[1]}px)`; const t = Math.round(d / 10) * 100 + ' km'; if (label[i].lastChild.textContent !== t) label[i].lastChild.textContent = t;
  }
}
function goal(on) {                                                // a marker over the next place to go, held at the edge of the screen when it is behind you
  const n = st[1], G = $('#goal'); let p = null, i = ICON.SHIP;
  if (on) {
    const me = v3(62), d = q => Math.hypot(q[0] - me[0], q[1] - me[1], q[2] - me[2]);
    if (st[16] >> n & 1) p = v3(74); else if (st[32 + n] === 7) { p = v3(103); i = ICON.TEMPLE; }
    else { i = ICON.PYLON; for (let k = 0; k < 3; k++) if (!(st[32 + n] >> k & 1)) { const q = v3(106 + k * 3); if (!p || d(q) < d(p)) p = q; } }
    const far = d(p), l = Math.hypot(...p), top = p.map(v => v * (1 + (i === ICON.TEMPLE ? 7 : 4) / l)); if (far < 10) p = null;
    else {
      const m = Render.view && Render.view.VP; if (!m) return; const f = k => m[k] * top[0] + m[4 + k] * top[1] + m[8 + k] * top[2] + m[12 + k], w = f(3); let x = f(0), y = f(1); if (w > .1) { x /= w; y /= w; } else { const q = Math.hypot(x, y) || 1; x = x / q * 9; y = y / q * 9; }
      const W = innerWidth, H = innerHeight, ax = 1 - 76 / W, ay = 1 - (W > H ? 120 : 210) / H, q = Math.max(Math.abs(x) / ax, Math.abs(y) / ay, 1), out = q > 1; x /= q; y /= q;
      let px = (x * .5 + .5) * W, py = (.5 - y * .5) * H; const box = Math.min(W, H) * .3 + 60; if (px > W - 250 && py > H - 250) W > H ? px = W - 250 : py = H - 280; if (px > W - box && py < box + 60) W > H ? px = W - box : py = box + 60;
      if (px < 190 && py < 120) py = 120;
      G.style.transform = `translate(${px}px,${py}px)`; G.classList.toggle('out', out); G.querySelector('b').style.transform = `rotate(${out ? Math.atan2(x * W, y * H) : Math.PI}rad)`;
      set('goald', Math.round(far), v => { G.querySelector('span').textContent = v + ' m'; }); set('goali', i, v => setIcon(G.querySelector('.ic'), v));
    }
  }
  show('#goal', !!p);
}
const photo = { on: false, want: false,
  open() { menu.close(); this.on = true; last_.photo = 0; $('#photo').classList.remove('hide'); document.body.classList.add('shooting'); },
  close() { this.on = false; $('#photo').classList.add('hide'); document.body.classList.remove('shooting'); },
  take() {                                                          // called right after a frame is drawn, while the picture still exists
    this.want = false; sound.clip('open', .8); buzz(20); const c = el('canvas'); c.width = cw; c.height = ch; c.getContext('2d').drawImage($('#view'), 0, 0); $('#photo').classList.remove('flash'); void $('#photo').offsetWidth; $('#photo').classList.add('flash');
    const say = t => { const s = $('#photo span'); s.textContent = t; setTimeout(() => { s.textContent = ''; }, 2500); };
    if (window.AndroidApp) return say(AndroidApp.savePhoto(c.toDataURL('image/jpeg', .94).split(',')[1]) ? 'Saved to your photos' : 'Could not save');
    c.toBlob(b => { const a = el('a'); a.href = URL.createObjectURL(b); a.download = 'stardrifter.jpg'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 9000); say('Picture saved'); }, 'image/jpeg', .94);
  } };
const cap = s => s[0] + s.slice(1).toLowerCase();
let mapRect = null; const far_ = {};
function radar(on) {
  const c = $('#radar'); show('#radar', on); mapRect = null; if (!on) return;
  const land = innerWidth > innerHeight, s = Math.round(Math.min(innerWidth, innerHeight) * (land ? .3 : .3)), q = getComputedStyle(document.documentElement), x = innerWidth - s - 14 - (parseFloat(getComputedStyle($('#topright')).right) - 12 || 0), y = $('#topright').getBoundingClientRect().bottom + 6;
  set('radarbox', [s, x, y, dpr].join(), () => { c.width = c.height = s * dpr; Object.assign(c.style, { width: s + 'px', height: s + 'px', left: x + 'px', top: y + 'px' }); });
  mapRect = { x: Math.round(x * dpr), y: Math.round(y * dpr), s: Math.round(s * dpr) };
  set('below', land ? '' : y + s + 10 + 'px', v => { $('#toast').style.top = v; });
  const g = c.getContext('2d'), U = v3(65), C = v3(68), X = [C[1] * U[2] - C[2] * U[1], C[2] * U[0] - C[0] * U[2], C[0] * U[1] - C[1] * U[0]], H = s / 2, RR = H / 1.12, dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, s, s);
  const place = p => { const l = Math.hypot(...p), d = p.map(v => v / l); let px = dt(d, X), py = dt(d, C); const z = dt(d, U); if (z < .1) { const m = Math.hypot(px, py) + 1e-4; px /= m; py /= m; } return [H + px * RR, H - py * RR, z]; };
  const n = st[1], dot = (p, r, col, min) => { const [a, b, z] = place(p); if (z < min) return; g.beginPath(); g.arc(a, b, r, 0, 7); g.fillStyle = '#070b22'; g.arc(a, b, r + 1, 0, 7); g.fill(); g.beginPath(); g.arc(a, b, r, 0, 7); g.fillStyle = col; g.fill(); };
  // the direction to something on the far side of the planet swings wildly with every step, so the closer to exactly opposite, the slower its mark turns
  const steady = (k, p) => { const l = Math.hypot(...p), z = dt(p, U) / l; if (z > .1) { delete far_[k]; return p; } const t = p.map((v, i) => v / l - z * U[i]), m = Math.hypot(...t), o = far_[k], w = o ? Math.min(1, m * m * m * .5) : 1, e = t.map((v, i) => (o ? o[i] * (1 - w) : 0) + v / (m + 1e-6) * w), f = dt(e, U), h = e.map((v, i) => v - f * U[i]), q = Math.hypot(...h) || 1; return far_[k] = h.map(v => v / q); };
  const mark = (k, p, col, pts) => { let [a, b] = place(steady(n + k, p)); const q = Math.min(1, (H - 12) / Math.hypot(a - H, b - H)); a = H + (a - H) * q; b = H + (b - H) * q; g.beginPath(); pts.forEach(([x, y]) => g.lineTo(a + x, b + y)); g.closePath(); g.lineJoin = 'round'; g.lineWidth = 5; g.strokeStyle = '#070b22'; g.stroke(); g.fillStyle = col; g.fill(); };
  for (let k = 0; k < st[50 + n]; k++) if (!(st[44 + n] >> k & 1)) dot(v3(150 + k * 3), 2.4, '#7ae8ff', st[29] ? .2 : .8);
  if (!(st[38 + n] >> 6 & 1)) dot(v3(115), 4, '#ff9ae0', .1);
  for (let k = 0; k < 3; k++) if (!(st[32 + n] >> k & 1)) mark('p' + k, v3(106 + k * 3), '#5cffc8', [[0, -8], [5, 6], [-5, 6]]);
  if (!(st[16] >> n & 1)) mark('t', v3(103), st[32 + n] === 7 ? '#ffd166' : '#c9b3ff', [[0, -8], [8, 0], [0, 8], [-8, 0]]);
  mark('s', v3(74), '#ff8a2b', [[0, -9], [8, 5], [0, 2], [-8, 5]]);
  const F = v3(71), a = Math.atan2(dt(F, X), dt(F, C)); g.save(); g.translate(H, H); g.rotate(a); g.beginPath(); g.moveTo(0, -9); g.lineTo(6.5, 7); g.lineTo(0, 3.5); g.lineTo(-6.5, 7); g.closePath(); g.fillStyle = '#fff'; g.strokeStyle = '#070b22'; g.lineWidth = 2; g.stroke(); g.fill(); g.restore();
}

// ------------------------------------------------------------------ menus
const menu = { open: false, page: 'map', logp: 0,
  toggle(p) { if (this.open && !p) this.close(); else if (p || st[0] === ST.GROUND || st[0] === ST.SPACE) { this.open = true; this.page = p || (this.page === 'gfx' ? 'map' : this.page); this.logp = Math.max(st[1], 0); $('#menu').classList.remove('hide'); game.blip(5); this.draw(); } },
  close() { this.open = false; $('#menu').classList.add('hide'); game.blip(6); },
  draw() {
    const m = $('main'), title = st[0] === ST.TITLE; m.textContent = ''; document.querySelectorAll('nav [data-p]').forEach(b => { b.classList.toggle('sel', b.dataset.p === this.page); b.classList.toggle('hide', title && b.dataset.p !== 'gfx' && b.dataset.p !== 'guide'); });
    this[this.page](m);
  },
  counts(n) { const c = el('div', 'counts'), row = (i, t, v, full) => { const d = el('div', full ? 'full' : ''); d.append(icon(i), el('span', '', t), el('b', '', v)); c.append(d); }; row(ICON.PYLON, 'Pylons', bits(st[32 + n]) + '/3', st[32 + n] === 7); const sh = st[16] >> n & 1; row(ICON.SHARD, 'Star shard', sh ? 'Found' : 'Missing', sh); row(ICON.CRYSTAL, 'Crystals', bits(st[44 + n]) + '/' + st[50 + n], bits(st[44 + n]) === st[50 + n]); row(n * 7, 'Logged', bits(st[38 + n]) + '/7', st[38 + n] === 127); return c; },
  map(m) {
    const w = el('div', 'split'), c = el('canvas'), side = el('div'); c.id = 'chart'; w.append(c, side); m.append(w);
    const space = st[0] === ST.SPACE, t = space ? st[9] : st[1];
    if (t < 0) side.append(el('h2', '', 'Star map'), el('p', '', 'Tap a planet to set a course.'));
    else if (t === 6) side.append(el('h2', '', 'Star Gate'), el('p', '', st[16] === 63 ? 'It is awake. Fly through the ring!' : `Silent. It needs all six shards. You have ${bits(st[16])}.`));
    else { side.append(el('h2', '', cap(str(0, t))), el('p', '', str(1, t))); if (t === 2 && !(st[17] & 1) || t === 4 && !(st[17] & 2)) side.append(el('p', 'full', t === 2 ? 'Deadly cold. Buy Thermal Lining first.' : 'Deadly heat. Buy a Heat Shield first.')); side.append(this.counts(t)); }
    if (space && t >= 0) { const b = el('button', 'big', st[10] ? 'Stop autopilot' : 'Fly there'); b.onclick = () => { game.autopilot(st[10] ? 0 : 1); this.close(); }; side.append(b); }
    if (!space) side.append(el('p', '', 'Board your ship and climb into space to travel.'));
    requestAnimationFrame(() => this.chart(c, space));
  },
  chart(c, space) {
    const r = c.getBoundingClientRect(), W = r.width, H = r.height, g = c.getContext('2d'); if (!W) return; c.width = W * dpr; c.height = H * dpr; g.scale(dpr, dpr);
    const k = Math.min(W / 2280, H / 2560), xy = p => [W * .5 + p[0] * k, H * .5 + p[2] * k], at = [];
    for (let i = 0; i < 140; i++) { g.fillStyle = `rgba(200,215,255,${.15 + (i * 37 % 60) / 100})`; g.fillRect(i * 97.3 % W, i * 61.7 % H, 1.3, 1.3); }
    for (let i = 0; i < 6; i++) { const p = v3(130 + i * 3), R = Math.hypot(p[0], p[2]) * k; g.strokeStyle = 'rgba(120,150,255,.25)'; g.beginPath(); g.arc(W / 2, H / 2, R, 0, 7); g.stroke(); at.push(xy(p)); }
    const q = g.createRadialGradient(W / 2, H / 2, 2, W / 2, H / 2, 46); q.addColorStop(0, '#fff6c8'); q.addColorStop(.3, '#ffb03a'); q.addColorStop(1, 'rgba(255,120,20,0)'); g.fillStyle = q; g.fillRect(W / 2 - 50, H / 2 - 50, 100, 100);
    at.push([W * .1, H * .13]);
    at.forEach(([x, y], i) => { const z = i === 6 ? 50 : 46; g.drawImage(icons, (i < 6 ? 42 + i : 55) % 10 * 192, ((i < 6 ? 42 + i : 55) / 10 | 0) * 192, 192, 192, x - z / 2, y - z / 2, z, z); if (st[16] >> i & 1) g.drawImage(icons, 8 * 192, 4 * 192, 192, 192, x + 6, y - 30, 26, 26); if (st[9] === i && space) { g.strokeStyle = '#ffd166'; g.lineWidth = 2.5; g.beginPath(); g.arc(x, y, 30, 0, 7); g.stroke(); } g.font = '600 13px "Chakra Petch",sans-serif'; g.textAlign = 'center'; g.fillStyle = '#e8eeff'; g.fillText(i < 6 ? cap(str(0, i)) : 'Star Gate', Math.min(W - 34, Math.max(34, x)), y + 38); });
    const [x, y] = xy(v3(83)), a = Math.atan2(st[80], -st[82]); g.save(); g.translate(Math.min(W - 12, Math.max(12, x)), Math.min(H - 12, Math.max(12, y)) + (space ? 0 : -26)); g.rotate(space ? a : Math.PI); g.beginPath(); g.moveTo(0, -11); g.lineTo(8, 9); g.lineTo(0, 4); g.lineTo(-8, 9); g.closePath(); g.fillStyle = '#ff8a2b'; g.strokeStyle = '#070a1c'; g.lineWidth = 3; g.stroke(); g.fill(); g.restore();
    if (space) c.onclick = e => { let b = -1, bd = 48; at.forEach(([x, y], i) => { const d = Math.hypot(x - (e.clientX - r.left), y - (e.clientY - c.getBoundingClientRect().top)); if (d < bd) { bd = d; b = i; } }); if (b >= 0) { game.course(b); sync(); this.draw(); } };
  },
  log(m) {
    const p = el('div', 'pick'), n = this.logp; for (let i = 0; i < 6; i++) { const b = el('button', i === n ? 'sel' : ''); b.setAttribute('aria-label', cap(str(0, i))); b.append(icon(ICON.PLANET + i)); b.onclick = () => { this.logp = i; game.blip(4); this.draw(); }; p.append(b); }
    m.append(p, el('h2', '', `${cap(str(0, n))}: ${bits(st[38 + n])} of 7`)); const g = el('div', 'life');
    for (let i = 0; i < 7; i++) { const has = st[38 + n] >> i & 1, d = el('div', has ? '' : 'no'); d.append(icon(n * 7 + i), el('b', '', has ? str(2, n, i, 0) : 'Not logged yet'), document.createTextNode(has ? str(2, n, i, 1) : i < 3 ? 'An animal' : i < 6 ? 'A plant or curiosity' : 'A landmark: the pink dot on the radar')); g.append(d); } m.append(g);
  },
  ship(m) {
    m.append(el('h2', '', 'Upgrades'), el('p', '', `You have ${st[5]} lumens. Scan life, pick up crystals and wake pylons to earn more.`)); const s = el('div', 'shop');
    for (let i = 0; i < 6; i++) { const own = st[17] >> i & 1, d = el('div'), b = el('button', '', own ? 'Installed' : st[56 + i]); b.disabled = own || st[5] < st[56 + i]; b.onclick = () => { game.buy(i); sync(); this.draw(); }; d.append(el('b', '', cap(str(3, i, 0))), el('span', '', str(3, i, 1)), b); s.append(d); } m.append(s);
  },
  guide(m) {
    const sec = (h, r) => { const d = el('dl'); r.forEach(([a, b]) => d.append(el('dt', '', a), el('dd', '', b))); m.append(el('h3', '', h), d); };
    m.append(el('h2', '', 'How to play'), el('p', '', 'Wake the three pylons on each planet to open its ruin, take the star shard inside, and light the Star Gate with all six.'));
    sec('On foot', [['Left thumb', 'Walk and run'], ['Right thumb', 'Look around'], ['Jump', 'Hold it in the air for the jetpack'], ['Pulse', 'Stuns animals. Cinderhounds bite!'], ['Marker', 'Points to the next pylon, the ruin or your ship'], ['Scan', 'Hold it when a ring marks something new']]);
    sec('Radar', [['Green', 'Sleeping pylons'], ['Violet, gold', 'The ruin: closed, open'], ['Orange', 'Your ship'], ['Blue, pink dots', 'Crystals, the landmark']]);
    sec('Flying', [['Left thumb', 'Steer'], ['Boost, Brake', 'Speed up and slow down'], ['Land', 'Shows up over dry, flat ground'], ['Map', 'Tap a planet, then let the autopilot take you']]);
    sec('Keyboard', [['WASD, K L', 'Move, turn the camera (or drag)'], ['Space J E F', 'Jump or boost, pulse or brake, use, scan'], ['M', 'Menu. Game controllers work too']]);
    sec('Recorded sounds', sound.map.credits.map(([a, b, c]) => [a, `${b}, ${c}`]));
  },
  gfx(m) {
    m.append(el('h2', '', 'Settings')); const opts = (h, list, cur, f) => { const o = el('div', 'opts'); list.forEach(([v, t]) => { const b = el('button', v === cur ? 'sel' : '', t); b.onclick = () => { f(v); game.blip(4); this.draw(); }; o.append(b); }); m.append(el('h3', '', h), o); };
    m.append(el('p', '', 'Automatic raises the quality until your phone starts to struggle, then keeps the best setting that stays smooth.'));
    opts('Quality', [['auto', 'Automatic'], ...Object.entries(Render.TIERS).map(([k, v]) => [k, v.name])], auto.mode, v => auto.choose(v));
    m.append(el('p', '', `Now: ${Render.TIERS[auto.tier].name}, ${Math.round(cw * auto.scale)} x ${Math.round(ch * auto.scale)}`));
    opts('Frame rate', [[1, 'As smooth as possible'], [2, '30 a second: sharper and cooler']], auto.slow, v => { auto.slow = v; store.set('slow', v); auto.cap = 1; auto.sum = auto.n = 0; });
    opts('Frame counter', [[true, 'Show'], [false, 'Hide']], showFps, v => { showFps = v; store.set('fps', v ? 1 : 0); });
    opts('Sound', [[true, 'On'], [false, 'Off']], sound.on, v => { sound.on = v; store.set('sound', v ? 1 : 0); sound.unlock(); sound.volume(); });
    const vol = (h, k, key) => { const l = el('label', 'vol'), r = el('input'); r.type = 'range'; r.min = 0; r.max = 1; r.step = .05; r.value = sound[k]; r.oninput = () => { sound[k] = +r.value; store.set(key, r.value); sound.volume(); }; r.onchange = () => sound.play(3); l.append(el('span', '', h), r); m.append(l); };
    vol('Music', 'mv', 'music'); vol('Effects', 'ev', 'effects');
    if (navigator.vibrate) opts('Vibration', [[true, 'On'], [false, 'Off']], haptic, v => { haptic = v; store.set('buzz', v ? 1 : 0); buzz(20); });
    opts('Look speed', [[.65, 'Slow'], [1, 'Normal'], [1.5, 'Fast']], sens, v => { sens = v; store.set('sens', v); });
    opts('Up and down', [[false, 'Normal'], [true, 'Inverted']], invert, v => { invert = v; store.set('invert', v ? 1 : 0); });
    if (st[0] !== ST.TITLE) { const b = el('button', 'link', 'Save and return to the title'); b.onclick = () => { game.to_title(); this.close(); }; m.append(b); }
  } };

// ------------------------------------------------------------------ picture quality: find the most this phone can do at a steady rate
let cw = 1, ch = 1, dpr = 1, showFps = store.get('fps') === '1';
const ORDER = ['low', 'medium', 'high', 'ultra'];
const auto = { mode: store.get('quality') || 'auto', tier: 'high', scale: .8, sum: 0, n: 0, good: 0, cap: 1, ceil: +(store.get('ceiling') || 3), slow: +(store.get('slow') || 1), hold: 0, big: 0, fps: 0,
  start(gpu) {
    let t = 'high'; if (/Adreno.*[1-6]\d\d|Mali-(T|G[3-7]\d\b)|PowerVR|Intel|SwiftShader|llvmpipe/i.test(gpu)) t = 'medium'; if (/Adreno.*[1-5]\d\d|Mali-T/i.test(gpu)) t = 'low';
    this.tier = this.mode === 'auto' ? store.get('tier') || t : this.mode; if (!Render.TIERS[this.tier]) this.tier = 'high'; this.scale = Render.TIERS[this.tier].max * .85; },
  choose(v) { this.mode = v; store.set('quality', v); if (v !== 'auto') this.set(v); else { this.ceil = 3; store.set('ceiling', 3); } this.cap = 1; },
  set(t) { this.tier = t; Render.setQuality(t); this.scale = Math.min(this.scale, Render.TIERS[t].max); store.set('tier', t); this.sum = this.n = this.good = 0; this.hold = 90; },
  tick(ms) {
    if (this.hold > 0) { this.hold -= ms / 16.7; return; }           // waits are in time, so a slow phone does not wait longer
    if (ms > 250) { if (++this.big < 4) return; } else this.big = 0;  // one long pause is loading, several are a slow phone
    this.sum += ms; this.n++; if (this.n < 40 && (this.sum < 700 || this.n < 8)) return;
    const a = this.sum / this.n / this.slow, top = Render.TIERS[this.tier].max, i = ORDER.indexOf(this.tier); this.sum = this.n = 0; this.fps = 1000 / a / this.slow;
    if (a > 20.5) { this.good = 0;
      if (a > 36 && this.mode === 'auto' && i > 0) { this.ceil = i - 1; store.set('ceiling', this.ceil); this.cap = 1; this.set(ORDER[i - 1]); }   // far too slow: a smaller picture alone will not do
      else if (this.scale > .56) { this.cap = this.scale - .04; this.scale = Math.max(.5, this.scale * (a > 30 ? .8 : .9)); this.hold = 12; }
      else if (this.mode === 'auto' && i > 0) { this.ceil = i - 1; store.set('ceiling', this.ceil); this.scale = .8; this.cap = 1; this.set(ORDER[i - 1]); }
    } else if (a < 17.6 && ++this.good > 3) { this.good = 0;
      if (this.scale < Math.min(top, this.cap) - .01) { this.scale = Math.min(top, this.cap, this.scale + .07); this.hold = 12; }
      else if (this.mode === 'auto' && this.cap >= top && i < this.ceil && i < 3) this.set(ORDER[i + 1]);
    }
  } };
function resize() { const W = innerWidth, H = innerHeight; dpr = Math.min(devicePixelRatio || 1, 3); const px = W * H * dpr * dpr; if (px > 3.3e6) dpr *= Math.sqrt(3.3e6 / px); cw = Math.round(W * dpr); ch = Math.round(H * dpr); const c = $('#view'); if (c.width !== cw || c.height !== ch) { c.width = cw; c.height = ch; } if (menu.open) menu.draw(); }

// ------------------------------------------------------------------ main loop
let last = 0, ticks = 0, running = false, fpsBox = null, fpsN = 0, fpsT = 0;
const sync = () => { st = Array.from(new Float32Array(game.memory.buffer, game.state(), 256)); };
function frame(dt) {
  if (!menu.open) game.step(dt, ...poll(dt)); else poll(dt);
  sync(); Render.buildStep();
  game.draw(Math.max(1.05, cw / ch * .62));
  if (Render.ready() || st[1] < 0 || st[0] !== ST.TITLE) Render.frame(st, cw, ch, { scale: auto.scale, map: mapRect });
  hud(); sound.around(dt); if (photo.want) photo.take();
}
function loop(now) {
  if (!running) return; requestAnimationFrame(loop);
  if (menu.open && ++ticks % 3) return;                           // the menu does not need a fast picture behind it
  if (auto.slow > 1 && last && now - last < 28) return;
  const ms = last ? now - last : 16.7; last = now;
  if (!menu.open && Render.ready()) auto.tick(ms);
  try { frame(Math.min(.12, Math.max(.001, ms / 1000))); } catch (e) { running = false; fail(e); }
  fpsN++; if (now - fpsT > 500) { const f = fpsN * 1000 / (now - fpsT); fpsN = 0; fpsT = now; if (showFps && !fpsBox) document.body.append(fpsBox = el('div')), fpsBox.id = 'fps'; if (!showFps && fpsBox) { fpsBox.remove(); fpsBox = null; } if (fpsBox) fpsBox.textContent = `${f.toFixed(0)} fps  ${Math.round(cw * auto.scale)}x${Math.round(ch * auto.scale)}  ${Render.TIERS[auto.tier].name}  ${(Render.stats.tris / 1000 | 0)}k tris  ${Render.stats.blades / 1000 | 0}k grass`; }
}
function fail(e) { console.error(e); const l = $('#load'); l.classList.remove('done', 'hide'); l.querySelector('.bar').classList.add('hide'); l.querySelector('p').textContent = `Stardrifter could not run here.\n${e && e.message || e}`; }

async function boot() {
  const need = { models: get('data/models.txt').then(unzip), ground: image('data/ground.jpg'), swatch: image('data/swatch.jpg'), leaves: image('data/leaves.webp'), fx: image('data/fx.png'), sfx: get('data/fx.mp3'), sounds: get('data/sounds.json').then(b => JSON.parse(new TextDecoder().decode(b))), icons: image('data/icons.webp'), logo: image('data/logo.webp'), songs: get('data/songs.json').then(b => JSON.parse(new TextDecoder().decode(b))), wasm: get('game.wasm') };
  const planets = [0, 1, 2, 3, 4, 5].map(i => get(`data/planet${i}.txt`).then(unzip)); globes = [0, 1, 2, 3, 4, 5].map(i => image(`data/globe${i}.jpg`));
  const first = loadLook(0), a = {}; for (const k in need) a[k] = await need[k];
  icons = a.icons; sound.raw = a.sfx; sound.map = a.sounds; sound.songs = a.songs; $('#logo').src = a.logo.src;
  const S = Render.scene, env = { begin: S.begin, sky: S.sky, model: S.model, globe: S.globe, terrain: S.terrain, fx: S.fx, quad: S.quad, streak: S.streak,
    planet(i) { loadLook(i); Render.loadPlanet(i); }, ready: () => Render.ready() ? 1 : 0, music: i => sound.music(i), sfx: i => sound.play(i), loop: on => sound.jet(on),
    load(p, n) { const s = store.get('save'); if (!s) return 0; try { const d = b64.dec(s); if (d.length !== n) return 0; new Uint8Array(game.memory.buffer, p, n).set(d); return 1; } catch (e) { return 0; } },
    save(p, n) { store.set('save', b64.enc(new Uint8Array(game.memory.buffer, p, n))); } };
  const m = await WebAssembly.instantiate(a.wasm, { env }); game = m.instance.exports; if (game._initialize) game._initialize();
  for (let i = 0; i < 6; i++) { const d = new Uint8Array(await planets[i]), p = game.alloc(d.length + 16); new Uint8Array(game.memory.buffer, p, d.length).set(d); game.add_planet(i, p); }
  $('#load p').textContent = 'Preparing the graphics'; await new Promise(r => setTimeout(r, 30));
  const c = $('#view'), probe = document.createElement('canvas').getContext('webgl2'); let gpu = ''; if (probe) { const x = probe.getExtension('WEBGL_debug_renderer_info'); gpu = String(probe.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : probe.RENDERER)); const l = probe.getExtension('WEBGL_lose_context'); if (l) l.loseContext(); }
  auto.start(gpu); resize(); Render.init(c, game, a, auto.tier);
  const sway = {}; for (const i of [16, 17, 19, 20, 23, 26, 27, 29, 30, 31, 35, 36, 38, 41, 42, 43, 44, 45, 46, 47]) sway[i] = i > 41 && i < 47 || [19, 23, 27, 36, 41].includes(i) ? 3 : 1; Render.sway = sway;
  game.init(); await first; Render.prewarm();
  c.addEventListener('webglcontextlost', e => { e.preventDefault(); running = false; location.reload(); });
  bindInput(); addEventListener('resize', resize); if (window.visualViewport) visualViewport.addEventListener('resize', resize);
  const startGame = f => { sound.unlock(); game.start(f); game.blip(5); $('#confirm').classList.add('hide'); };
  $('#cont').onclick = () => startGame(0); $('#fresh').onclick = () => { if (st[19]) $('#confirm').classList.remove('hide'); else startGame(1); }; $('#yes').onclick = () => startGame(1); $('#no').onclick = () => $('#confirm').classList.add('hide');
  $('#titleGfx').onclick = () => { sound.unlock(); menu.toggle('gfx'); }; $('#story button').onclick = () => { sound.unlock(); input.tap |= K.A; }; $('#ending button').onclick = () => { input.tap |= K.A; }; $('#title').addEventListener('pointerdown', () => sound.unlock());
  $('#menuBtn').onclick = () => { sound.unlock(); menu.toggle(); }; $('#close').onclick = () => menu.close(); document.querySelectorAll('nav [data-p]').forEach(b => { b.onclick = () => { menu.page = b.dataset.p; game.blip(4); menu.draw(); }; });
  $('#photo .big').onclick = () => { photo.want = true; }; $('#photo .link').onclick = () => { photo.close(); game.blip(6); }; $('#photoBtn').onclick = () => photo.open();
  const full = $('#fullBtn'), de = document.documentElement; if (!window.AndroidApp && document.fullscreenEnabled && de.requestFullscreen) { full.classList.remove('hide'); full.onclick = () => { sound.unlock(); document.fullscreenElement ? document.exitFullscreen() : de.requestFullscreen({ navigationUI: 'hide' }).then(() => screen.orientation && screen.orientation.unlock && 0).catch(() => full.classList.add('hide')); }; }
  window.appBack = () => { if (photo.on) photo.close(); else if (menu.open) menu.close(); else if (st[0] === ST.GROUND || st[0] === ST.SPACE) menu.toggle('map'); else return false; return true; };   // Android's back gesture
  setIcon($('#lumens .ic'), ICON.CRYSTAL);
  sync(); running = true; requestAnimationFrame(loop);
  $('#load').classList.add('done'); setTimeout(() => $('#load').classList.add('hide'), 700);
  for (let i = 1; i < 6; i++) await loadLook(i);
}
window.Stardrifter = { photo, auto, menu, input, sound, frame, get game() { return game; }, get st() { return st; }, pause(p) { running = !p; if (!p) { last = 0; requestAnimationFrame(loop); } } };
boot().catch(fail);
}
