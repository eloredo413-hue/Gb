// The renderer. The game (WebAssembly) lists what is in the scene; Render.frame() draws it:
// shadow cascades -> multisampled HDR scene -> water -> clouds -> sprites -> occlusion, sun shafts, bloom -> tone mapping.
const Render = (() => {
  let gl, canvas, noise3, prog = {}, quality, tex = {}, planetTex = [], fboCache = null, ubo, frameData = new Float32Array(16 * 4 + 4 * 25 + 32);
  const TIERS = {
    low: { name: 'Low', msaa: 2, shadow: 1024, taps: 4, grass: .3, radius: 13, ao: 0, rays: 0, ssr: 0, steps: 6, weather: 150, max: .75 },
    medium: { name: 'Medium', msaa: 4, shadow: 1536, taps: 5, grass: .55, radius: 17, ao: 0, rays: 1, ssr: 0, steps: 8, weather: 300, max: .85 },
    high: { name: 'High', msaa: 4, shadow: 2048, taps: 7, grass: 1, radius: 21, ao: 1, rays: 1, ssr: 1, steps: 13, weather: 600, max: 1, wisps: 1, sky: .7, deep: 1 },
    ultra: { name: 'Ultra', msaa: 4, shadow: 3072, taps: 10, grass: 1.7, radius: 26, ao: 1, rays: 1, ssr: 1, steps: 22, weather: 1000, max: 1, wisps: 1, sky: 1, deep: 1 },
  };
  const lin = c => [16, 8, 0].map(s => Math.pow((c >> s & 255) / 255, 2.2));
  const mix = (a, b, t) => a + (b - a) * t, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], len = a => Math.hypot(a[0], a[1], a[2]), norm = a => { const l = len(a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], mad = (a, b, s) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];

  // ---------------------------------------------------------------- programs
  function compile(name, vs, fs, defs = '') {
    const p = gl.createProgram();
    const src = [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]].map(([t, s]) => {
      const o = gl.createShader(t);
      gl.shaderSource(o, GL_HEAD + defs + FRAME + s); gl.compileShader(o); gl.attachShader(p, o);
      return o;
    });
    gl.linkProgram(p);
    return { p, name, src, u: null };
  }
  function finish(o) {
    if (o.u) return o;
    if (!gl.getProgramParameter(o.p, gl.LINK_STATUS)) throw Error(`shader ${o.name}: ` + o.src.map(s => gl.getShaderInfoLog(s)).join('\n') + gl.getProgramInfoLog(o.p));
    o.u = {};
    const b = gl.getUniformBlockIndex(o.p, 'Frame');
    if (b !== gl.INVALID_INDEX) gl.uniformBlockBinding(o.p, b, 0);
    gl.useProgram(o.p);
    for (let i = gl.getProgramParameter(o.p, gl.ACTIVE_UNIFORMS); i--;) {
      const a = gl.getActiveUniform(o.p, i), l = gl.getUniformLocation(o.p, a.name);
      if (!l) continue;
      o.u[a.name] = l;
      if (UNIT[a.name] !== undefined) gl.uniform1i(l, UNIT[a.name]);
    }
    return o;
  }
  // every sampler name owns one texture unit, so binding never depends on the program in use
  const UNIT = { uNoise: 0, uShadow: 1, uLand: 2, uMask: 3, uGround: 4, uGroundN: 5, uSwatch: 6, uSwatchN: 7, uLeaves: 8, uInst: 9, uScene: 10, uFx: 11, uA: 12, uB: 13, uBloom: 13, uAO: 14, uRays: 15, uTx: 12, uWave: 12, uCopy: 13 };
  const bind = (n, target, t) => { gl.activeTexture(gl.TEXTURE0 + UNIT[n]); gl.bindTexture(target, t); };
  const use = n => { const o = finish(prog[n]); gl.useProgram(o.p); return o.u; };
  function programs() {
    const q = quality, L = `#define TAPS ${q.taps}\n`;
    prog.terrain = compile('terrain', TERRAIN_V, SKY + LIGHT + TERRAIN_F, L + (q.deep ? '#define DEEP\n' : ''));
    prog.model = compile('model', MODEL_V, SKY + LIGHT + MODEL_F, L);
    prog.leaf = compile('leaf', MODEL_V, SKY + LIGHT + MODEL_F, L + '#define LEAF\n');
    prog.grass = compile('grass', 'uniform sampler3D uNoise;\n' + GRASS_V, SKY + LIGHT + GRASS_F, `#define TAPS ${Math.min(q.taps, 5)}\n`);
    prog.water = compile('water', WATER_V, SKY + LIGHT + WATER_F, L + (q.ssr ? '#define SSR\n' : ''));
    prog.cloud = compile('cloud', FULL_V, SKY + RAY + CLOUD_F, `#define STEPS ${q.steps}\n${q.wisps ? '#define WISPS\n' : ''}`);
    if (prog.sky) return;
    prog.dTerrain = compile('dTerrain', DEPTH_TV, 'void main(){}');
    prog.dModel = compile('dModel', MODEL_V, DEPTH_F, '#define SHADOW\n');
    prog.dLeaf = compile('dLeaf', MODEL_V, DEPTH_F, '#define SHADOW\n#define LEAF\n');
    prog.sky = compile('sky', FULL_V, SKY + RAY + SKY_F);
    prog.globe = compile('globe', GLOBE_V, 'uniform sampler3D uNoise;\n' + GLOBE_F);
    prog.sprite = compile('sprite', SPRITE_V, SPRITE_F);
    prog.weather = compile('weather', WEATHER_V, WEATHER_F);
    prog.copy = compile('copy', FULL_V, COPY_F);
    prog.waves = compile('waves', FULL_V, WAVES_F);
    prog.ao = compile('ao', FULL_V, RAY + AO_F);
    prog.blur = compile('blur', FULL_V, BLUR_F);
    prog.rays = compile('rays', FULL_V, RAYS_F);
    prog.down = compile('down', FULL_V, DOWN_F);
    prog.up = compile('up', FULL_V, UP_F);
    prog.blit = compile('blit', FULL_V, 'in vec2 vT;out vec4 O;uniform sampler2D uA;void main(){vec2 p=.8/vec2(textureSize(uA,0));O=(texture(uA,vT+p)+texture(uA,vT-p)+texture(uA,vT+vec2(p.x,-p.y))+texture(uA,vT+vec2(-p.x,p.y)))*.25;}');
    prog.final = compile('final', FULL_V, FINAL_F);
    prog.normal = compile('normal', FULL_V, NORMAL_F);
    prog.map = compile('map', FULL_V, MAP_F);
  }

  // ---------------------------------------------------------------- textures
  let hdr = null, aniso = null;
  function pixels(img) {
    const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
    const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(img, 0, 0);
    const d = x.getImageData(0, 0, c.width, c.height).data; c.width = 1;
    return new Uint8Array(d.buffer);
  }
  function array(px, size, layers, fmt, wrap, unit) {
    const t = gl.createTexture(); bind(unit, gl.TEXTURE_2D_ARRAY, t);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, Math.log2(size) + 1, fmt, size, size, layers);
    if (px) { gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, 0, size, size, layers, gl.RGBA, gl.UNSIGNED_BYTE, px); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); }
    params(gl.TEXTURE_2D_ARRAY, gl.LINEAR_MIPMAP_LINEAR, wrap);
    if (aniso) gl.texParameterf(gl.TEXTURE_2D_ARRAY, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(8, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    return t;
  }
  function params(t, min, wrap) {
    gl.texParameteri(t, gl.TEXTURE_MIN_FILTER, min); gl.texParameteri(t, gl.TEXTURE_MAG_FILTER, min === gl.NEAREST ? gl.NEAREST : gl.LINEAR);
    for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T, gl.TEXTURE_WRAP_R]) gl.texParameteri(t, w, wrap);
  }
  function normals(src, layers, unit, strength) {                 // relief is read from the painted textures themselves
    const t = array(null, 512, layers, gl.RGBA8, gl.REPEAT, unit), f = gl.createFramebuffer(), u = use('normal');
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.viewport(0, 0, 512, 512); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
    gl.activeTexture(gl.TEXTURE0 + UNIT.uA); gl.bindTexture(gl.TEXTURE_2D_ARRAY, src);
    gl.uniform1f(u.uK, strength);
    for (let i = 0; i < layers; i++) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, t, 0, i); gl.uniform1f(u.uL, i); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.deleteFramebuffer(f); gl.bindTexture(gl.TEXTURE_2D_ARRAY, null);
    bind(unit, gl.TEXTURE_2D_ARRAY, t); gl.generateMipmap(gl.TEXTURE_2D_ARRAY);
    return t;
  }
  function tex2d(w, h, fmt, filter = gl.LINEAR) {
    const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + UNIT.uA); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.texStorage2D(gl.TEXTURE_2D, 1, fmt, w, h); params(gl.TEXTURE_2D, filter, gl.CLAMP_TO_EDGE);
    return t;
  }
  const target = (w, h, fmt) => {
    const t = tex2d(w, h, fmt), f = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
    return { t, f, w, h };
  };

  // ---------------------------------------------------------------- setup
  let modelInfo, NM, vaoModel, vaoTerrain, vboTerrain, iboT = [], vaoGrass, vboGrass, vaoSprite, vboSprite, vaoNone, game, mem;
  const GN = 289 * 289, MEAN = [];
  function init(cv, g, assets, q) {
    canvas = cv; game = g; quality = TIERS[q];
    gl = canvas.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    if (!gl) throw Error('This browser has no WebGL 2');
    const ext = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float');
    gl.getExtension('OES_texture_float_linear'); aniso = gl.getExtension('EXT_texture_filter_anisotropic');
    hdr = ext ? gl.RGBA16F : null;
    if (!hdr) throw Error('This phone cannot draw HDR images in the browser');
    programs();
    ubo = gl.createBuffer(); gl.bindBuffer(gl.UNIFORM_BUFFER, ubo); gl.bufferData(gl.UNIFORM_BUFFER, frameData.byteLength, gl.DYNAMIC_DRAW); gl.bindBufferBase(gl.UNIFORM_BUFFER, 0, ubo);
    vaoNone = gl.createVertexArray();
    gl.bindVertexArray(vaoNone);
    noise3 = gl.createTexture(); bind('uNoise', gl.TEXTURE_3D, noise3);
    gl.texStorage3D(gl.TEXTURE_3D, 7, gl.RGBA8, 64, 64, 64);
    gl.texSubImage3D(gl.TEXTURE_3D, 0, 0, 0, 0, 64, 64, 64, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array(game.memory.buffer, game.noise(), 64 * 64 * 64 * 4));
    gl.generateMipmap(gl.TEXTURE_3D); params(gl.TEXTURE_3D, gl.LINEAR_MIPMAP_LINEAR, gl.REPEAT);
    const gp = pixels(assets.ground), layers = gp.length >> 20;
    for (let l = 0; l < layers; l++) { let s = 0; for (let i = l << 20; i < l + 1 << 20; i += 4 * 37) s += Math.pow((gp[i] + gp[i + 1] + gp[i + 2]) / 765, 2.2); MEAN[l] = s / (1048576 / 148); }
    tex.ground = array(gp, 512, layers, gl.SRGB8_ALPHA8, gl.REPEAT, 'uGround');
    tex.groundN = normals(tex.ground, layers, 'uGroundN', 2.2);
    tex.swatch = array(pixels(assets.swatch), 512, 16, gl.SRGB8_ALPHA8, gl.REPEAT, 'uSwatch');
    tex.swatchN = normals(tex.swatch, 16, 'uSwatchN', 2.4);
    bind('uGround', gl.TEXTURE_2D_ARRAY, tex.ground); bind('uSwatch', gl.TEXTURE_2D_ARRAY, tex.swatch);
    const lp = pixels(assets.leaves);                             // canvas forgets the colour of clear pixels; give them their leaf's average back
    for (let l = 0; l < 8; l++) { const s = [0, 0, 0, 0]; for (let i = l << 20; i < l + 1 << 20; i += 4) if (lp[i + 3] > 200) { s[3]++; for (let k = 0; k < 3; k++) s[k] += lp[i + k]; } const a = s.map(v => v / s[3]); for (let i = l << 20; i < l + 1 << 20; i += 4) if (lp[i + 3] < 24) for (let k = 0; k < 3; k++) lp[i + k] = a[k]; }
    tex.leaves = array(lp, 512, 8, gl.SRGB8_ALPHA8, gl.CLAMP_TO_EDGE, 'uLeaves');
    tex.fx = gl.createTexture(); bind('uFx', gl.TEXTURE_2D, tex.fx);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, gl.RED, gl.UNSIGNED_BYTE, assets.fx); gl.generateMipmap(gl.TEXTURE_2D); params(gl.TEXTURE_2D, gl.LINEAR_MIPMAP_LINEAR, gl.CLAMP_TO_EDGE);
    models(assets.models); terrainBuffers(); instanceTexture(); grassBuffers(); spriteBuffers(); shadowMap();
    gl.enable(gl.CULL_FACE);
  }
  function setQuality(q) { if (quality === TIERS[q]) return; quality = TIERS[q]; for (const n of ['terrain', 'model', 'leaf', 'grass', 'water', 'cloud']) gl.deleteProgram(prog[n].p); programs(); shadowMap(); patches.clear(); free = [...Array(SLOTS).keys()]; dropTargets(); }

  function models(buf) {
    const h = new DataView(buf); NM = h.getUint32(0, true); const lods = h.getUint32(4, true), nv = h.getUint32(8, true), ni = h.getUint32(12, true);
    modelInfo = [];
    let o = 16;
    for (let i = 0; i < NM * lods; i++, o += 24) modelInfo.push({ R: h.getFloat32(o, true), v0: h.getUint32(o + 4, true), nv: h.getUint32(o + 8, true), i0: h.getUint32(o + 12, true), a: h.getUint32(o + 16, true), b: h.getUint32(o + 20, true) });
    const V = new Uint8Array(buf, o, nv * 24), I = new Uint16Array(buf.slice(o + nv * 24, o + nv * 24 + ni * 2)), J = new Uint32Array(ni);
    for (const m of modelInfo) for (let k = m.i0, e = m.i0 + m.a + m.b; k < e; k++) J[k] = I[k] + m.v0;
    vaoModel = gl.createVertexArray(); gl.bindVertexArray(vaoModel);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, V, gl.STATIC_DRAW);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, J, gl.STATIC_DRAW);
    [[3, gl.SHORT, true, 0], [2, gl.UNSIGNED_BYTE, false, 6], [2, gl.UNSIGNED_SHORT, true, 8], [3, gl.BYTE, true, 12], [4, gl.UNSIGNED_BYTE, true, 16], [4, gl.UNSIGNED_BYTE, true, 20]]
      .forEach(([n, t, z, off], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, t, z, 24, off); });
  }
  function terrainBuffers() {
    vaoTerrain = [];
    vboTerrain = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vboTerrain); gl.bufferData(gl.ARRAY_BUFFER, 6 * GN * 20, gl.STATIC_DRAW);
    for (const step of [1, 2, 4, 8]) {
      const v = gl.createVertexArray(); gl.bindVertexArray(v); vaoTerrain.push(v);
      gl.bindBuffer(gl.ARRAY_BUFFER, vboTerrain);
      gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, 0);
      gl.enableVertexAttribArray(1); gl.vertexAttribPointer(1, 4, gl.BYTE, true, 20, 12);
      gl.enableVertexAttribArray(2); gl.vertexAttribPointer(2, 2, gl.UNSIGNED_SHORT, true, 20, 16);
      const cp = game.alloc(4), p = game.indices(step, cp), n = new Uint32Array(game.memory.buffer, cp, 1)[0];
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint32Array(game.memory.buffer, p, n), gl.STATIC_DRAW);
      game.release(p); game.release(cp);
    }
    gl.bindVertexArray(null);
  }
  const INST = 4096; let inst = new Float32Array(INST * 16), ninst = 0;
  function instanceTexture() {
    tex.inst = gl.createTexture(); bind('uInst', gl.TEXTURE_2D, tex.inst);
    gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, 1024, INST / 256); params(gl.TEXTURE_2D, gl.NEAREST, gl.CLAMP_TO_EDGE);
  }
  const SLOTS = 700, PATCH = 900; let patches = new Map(), free = [...Array(SLOTS).keys()], grassAt = null;
  function grassBuffers() {
    vaoGrass = gl.createVertexArray(); gl.bindVertexArray(vaoGrass);
    vboGrass = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vboGrass); gl.bufferData(gl.ARRAY_BUFFER, SLOTS * PATCH * 20, gl.DYNAMIC_DRAW);
    for (let i = 0; i < 3; i++) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); }
  }
  const MAXS = 1400; let sprites = new Float32Array(MAXS * 40), spriteIndex;
  function spriteBuffers() {
    vaoSprite = gl.createVertexArray(); gl.bindVertexArray(vaoSprite);
    vboSprite = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, vboSprite); gl.bufferData(gl.ARRAY_BUFFER, sprites.byteLength, gl.DYNAMIC_DRAW);
    [[3, 0], [2, 12], [4, 20], [1, 36]].forEach(([n, o], i) => { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 40, o); });
    const I = new Uint16Array(MAXS * 6); for (let i = 0; i < MAXS; i++) I.set([0, 1, 2, 0, 2, 3].map(k => k + i * 4), i * 6);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, I, gl.STATIC_DRAW);
  }
  let shadowTex, shadowF;
  function shadowMap() {
    if (shadowTex) gl.deleteTexture(shadowTex);
    shadowF = shadowF || gl.createFramebuffer();
    shadowTex = gl.createTexture(); bind('uShadow', gl.TEXTURE_2D_ARRAY, shadowTex);
    gl.texStorage3D(gl.TEXTURE_2D_ARRAY, 1, gl.DEPTH_COMPONENT24, quality.shadow, quality.shadow, 3);
    params(gl.TEXTURE_2D_ARRAY, gl.LINEAR, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL);
    farAge = 9;
  }

  // ---------------------------------------------------------------- planets
  let near = -1, built = 0, chunks = new Float32Array(864 * 10), props = [], look = [];
  const GTEX = [[0, 2, 1], [4, 1, 5], [6, 8, 7], [9, 11, 10], [12, 12, 13], [0, 2, 1]];
  function addPlanet(i, a) { look[i] = a; }                        // {land, mask, globe} images, turned into textures when first needed
  function planetTextures(i) {
    const l = look[i];
    if (!l || l.landT) return l;
    const px = pixels(l.land), p = game.alloc(px.length), m = new Uint8Array(game.memory.buffer, p, px.length);
    m.set(px); game.land_heights(i, p, 512); px.set(new Uint8Array(game.memory.buffer, p, px.length)); game.release(p);
    l.landT = array(px, 512, 6, gl.SRGB8_ALPHA8, gl.CLAMP_TO_EDGE, 'uLand');
    l.maskT = array(pixels(l.mask), 512, 6, gl.RGBA8, gl.CLAMP_TO_EDGE, 'uMask');
    return l;
  }
  function dropPlanet(i) { const l = look[i]; if (l && l.landT) { gl.deleteTexture(l.landT); gl.deleteTexture(l.maskT); l.landT = l.maskT = null; } }
  function globeTexture(i) {
    const l = look[i]; if (!l) return null;
    if (!l.globeT) { l.globeT = gl.createTexture(); bind('uTx', gl.TEXTURE_2D, l.globeT); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB8, gl.RGB, gl.UNSIGNED_BYTE, l.globe); gl.generateMipmap(gl.TEXTURE_2D); params(gl.TEXTURE_2D, gl.LINEAR_MIPMAP_LINEAR, gl.CLAMP_TO_EDGE); }
    return l.globeT;
  }
  function loadPlanet(i) { if (near >= 0 && near !== i) dropPlanet(near); near = i; built = 0; patches.clear(); free = [...Array(SLOTS).keys()]; grassAt = null; }
  function buildStep() {                                          // one cube face per call
    if (near < 0 || built > 6) return;
    if (built === 6) {
      if (!look[near]) return;                                    // still downloading
      planetTextures(near);
      const h = game.planet_data(near, 0), dv = new DataView(game.memory.buffer), n = dv.getUint16(h + 40, true); let p = game.planet_data(near, 1);
      props = [];
      for (let k = 0; k < n; k++, p += 16) {
        const d = [0, 4, 8].map(o => dv.getFloat32(p + o, true)), model = dv.getUint8(p + 12), yaw = dv.getUint8(p + 13) * .0245, s = dv.getUint8(p + 14) / 64;
        const t = norm(mad(Math.abs(d[1]) < .9 ? [0, 1, 0] : [1, 0, 0], d, -(Math.abs(d[1]) < .9 ? d[1] : d[0]))), b = cross(d, t), f = mad(t.map(v => v * Math.cos(yaw)), b, Math.sin(yaw)), r = cross(d, f);
        const R = modelInfo[model].R, q = s * R, pos = d.map(v => v * (game.ground_at(near, ...d) - .05));
        const sway = SWAY[model] || 0;
        props.push({ model, r: q, pos, m: new Float32Array([r[0] * q, r[1] * q, r[2] * q, sway, d[0] * q, d[1] * q, d[2] * q, 0, f[0] * q, f[1] * q, f[2] * q, 1, ...pos, 0]) });
      }
      built++; return;
    }
    const p = game.build_face(near, built);
    gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, vboTerrain); gl.bufferSubData(gl.ARRAY_BUFFER, built * GN * 20, new Uint8Array(game.memory.buffer, p, GN * 20));
    chunks.set(new Float32Array(game.memory.buffer, game.chunks() + built * 144 * 40, 1440), built * 1440);
    built++;
  }
  let SWAY = {};
  const ready = () => near >= 0 && built > 6;

  // ---------------------------------------------------------------- render targets
  let RT = null, scale = 1;
  function dropTargets() {
    if (!RT) return;
    for (const k in RT) { const o = RT[k]; if (o && o.t) { gl.deleteTexture(o.t); gl.deleteFramebuffer(o.f); } }
    RT.bloom.forEach(o => { gl.deleteTexture(o.t); gl.deleteFramebuffer(o.f); });
    gl.deleteRenderbuffer(RT.msC); gl.deleteRenderbuffer(RT.msD); gl.deleteRenderbuffer(RT.dep); gl.deleteFramebuffer(RT.ms); RT = null;
  }
  function targets(w, h) {
    if (RT && RT.w === w && RT.h === h) return;
    dropTargets();
    const hw = w + 1 >> 1, hh = h + 1 >> 1, r = { w, h, bloom: [] };
    const ok = gl.getInternalformatParameter(gl.RENDERBUFFER, hdr, gl.SAMPLES) || [], n = ok.length ? Math.min(quality.msaa, ok[0]) : 0;
    r.scene = target(w, h, hdr);
    const rb = (f, s) => { const b = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, b); gl.renderbufferStorageMultisample(gl.RENDERBUFFER, s, f, w, h); return b; };
    r.dep = rb(gl.DEPTH_COMPONENT24, 0);
    gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r.dep);
    r.msC = rb(hdr, n); r.msD = rb(gl.DEPTH_COMPONENT24, n); r.ms = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, r.ms); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, r.msC); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r.msD);
    r.copy = target(w, h, hdr); r.half = target(hw, hh, hdr); { const k = quality.sky || .5; r.cloud = target(Math.max(1, w * k | 0), Math.max(1, h * k | 0), hdr); }
    r.ao = target(hw, hh, gl.R8); r.ao2 = target(hw, hh, gl.R8);
    r.ray = target(hw + 1 >> 1, hh + 1 >> 1, gl.R8); r.ray2 = target(hw + 1 >> 1, hh + 1 >> 1, gl.R8);
    let bw = hw, bh = hh;
    for (let i = 0; i < 6 && Math.min(bw, bh) > 6; i++) { r.bloom.push(target(bw, bh, hdr)); bw = bw + 1 >> 1; bh = bh + 1 >> 1; }
    if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw Error('render target not supported');
    RT = r;
  }
  let waveTex = null;
  function waveTexture() {
    if (waveTex) return waveTex;
    const N = 512, old = gl.getParameter(gl.FRAMEBUFFER_BINDING), vp = gl.getParameter(gl.VIEWPORT), p = gl.getParameter(gl.CURRENT_PROGRAM), va = gl.getParameter(gl.VERTEX_ARRAY_BINDING), on = [gl.DEPTH_TEST, gl.CULL_FACE, gl.BLEND].filter(k => gl.isEnabled(k)), f = gl.createFramebuffer();
    waveTex = gl.createTexture(); bind('uWave', gl.TEXTURE_2D, waveTex); gl.texStorage2D(gl.TEXTURE_2D, 10, hdr, N, N);
    params(gl.TEXTURE_2D, gl.LINEAR_MIPMAP_LINEAR, gl.REPEAT); if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
    gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, waveTex, 0);
    on.forEach(k => gl.disable(k)); gl.viewport(0, 0, N, N); gl.bindVertexArray(vaoNone); use('waves'); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.generateMipmap(gl.TEXTURE_2D);
    gl.bindFramebuffer(gl.FRAMEBUFFER, old); gl.deleteFramebuffer(f); gl.viewport(...vp); gl.useProgram(p); gl.bindVertexArray(va); on.forEach(k => gl.enable(k));
    return waveTex;
  }
  const full = (o, u) => { if (o) { gl.bindFramebuffer(gl.FRAMEBUFFER, o.f); gl.viewport(0, 0, o.w, o.h); } gl.drawArrays(gl.TRIANGLES, 0, 3); };
  const src = (name, o) => bind(name, gl.TEXTURE_2D, o.t);

  // ---------------------------------------------------------------- what the game asks for each frame
  let S = null;
  const f32 = (p, n) => Array.from(new Float32Array(game.memory.buffer, p, n));
  const scene = {
    begin(c, e) { const a = f32(c, 15), v = new Uint32Array(game.memory.buffer, e, 9), g = f32(e, 9); S = { eye: a.slice(0, 3), r: a.slice(3, 6), u: a.slice(6, 9), f: a.slice(9, 12), fov: a[12], sun: g.slice(0, 3), sunc: v[3], skyc: v[4], models: [], sprites: [], globes: [], lights: [], terrain: false, alt: 1e9 }; },
    sky(t, h) { S.top = t; S.haze = h; },
    model(id, m, s, flags, alpha) { const a = f32(m, 12), k = s * modelInfo[id].R, x = flags & 4 ? -k : k; S.models.push({ id, r: k, mirror: !!(flags & 4), pos: a.slice(9), m: [a[0] * x, a[1] * x, a[2] * x, SWAY[id] ? .5 : 0, a[3] * k, a[4] * k, a[5] * k, id < heroEnd ? 1 : 0, a[6] * k, a[7] * k, a[8] * k, 0, a[9], a[10], a[11], 0] }); },
    globe(i, x, y, z, r) { S.globes.push([i, x, y, z, r]); },
    terrain(i, alt) { S.terrain = true; S.alt = alt; },
    fx(x, y, z, size, fx, rgb, a) { S.sprites.push([0, [x, y, z], null, size, fx, rgb, a]); if ((fx === 0 || fx === 6) && size > .28 && S.terrain) S.lights.push([x, y, z, size, rgb, a]); },
    quad(x, y, z, ux, uy, uz, size, fx, rgb, a) { if (fx === 5 && S.shadows) return; S.sprites.push([1, [x, y, z], [ux, uy, uz], size, fx, rgb, a]); },
    streak(ax, ay, az, bx, by, bz, w, rgb, a) { S.sprites.push([2, [ax, ay, az], [bx, by, bz], w, 9, rgb, a]); },
  };
  let heroEnd = 7;

  // ---------------------------------------------------------------- culling and draw lists
  let planes;
  const frustum = m => { const r = i => [m[i], m[4 + i], m[8 + i], m[12 + i]], w = r(3); planes = [0, 1, 2].flatMap(i => { const a = r(i); return [w.map((v, k) => v + a[k]), w.map((v, k) => v - a[k])]; }).map(p => { const l = Math.hypot(p[0], p[1], p[2]); return p.map(v => v / l); }); };
  const seen = (x, y, z, r) => { for (const p of planes) if (p[0] * x + p[1] * y + p[2] * z + p[3] < -r) return false; return true; };
  let draws = [];                                                 // {info, base, n, mirror}
  function addDraws(list, out) {                                  // list of {key, m}: same model and detail level together
    list.sort((a, b) => a.key - b.key);
    for (let i = 0; i < list.length;) {
      let j = i; const base = ninst;
      while (j < list.length && list[j].key === list[i].key && ninst < INST) { inst.set(list[j].m, ninst * 16); ninst++; j++; }
      if (j === i) break;
      out.push({ info: modelInfo[list[i].key >> 1], mirror: list[i].key & 1, base, n: j - i }); i = j;
    }
  }
  const lodOf = (r, d) => { const s = r / d; return s > .11 ? 0 : s > .022 ? 1 : 2; };
  function drawModels(list, solid, leaf, sm) {
    gl.bindVertexArray(vaoModel);
    for (const pass of [0, 1]) {
      let u = null;
      for (const d of list) {
        const n = pass ? d.info.b : d.info.a; if (!n) continue;
        if (!u) { u = use(pass ? leaf : solid); if (sm) gl.uniformMatrix4fv(u.uSM, false, sm); if (pass) gl.disable(gl.CULL_FACE); else gl.enable(gl.CULL_FACE); }
        if (!pass) gl.frontFace(d.mirror ? gl.CW : gl.CCW);
        gl.uniform1i(u.uBase, d.base);
        gl.drawElementsInstanced(gl.TRIANGLES, n, gl.UNSIGNED_INT, (d.info.i0 + (pass ? d.info.a : 0)) * 4, d.n);
        stats.tris += n / 3 * d.n; stats.calls++;
      }
    }
    gl.frontFace(gl.CCW); gl.enable(gl.CULL_FACE);
  }
  function drawChunks(ids, lod, u) {
    gl.bindVertexArray(vaoTerrain[lod]);
    const n = Math.pow(24 >> lod, 2) * 6; let face = -1;
    for (let i = 0; i < ids.length;) {
      let j = i + 1; const f = ids[i] / 144 | 0;
      while (j < ids.length && ids[j] === ids[j - 1] + 1 && (ids[j] / 144 | 0) === f) j++;
      if (u && f !== face) { face = f; if (u.uFace) gl.uniform1i(u.uFace, f); gl.uniform3fv(u.uFu, FU[f]); gl.uniform3fv(u.uFv, FV[f]); }
      gl.drawElements(gl.TRIANGLES, n * (j - i), gl.UNSIGNED_INT, ids[i] * n * 4); stats.tris += n / 3 * (j - i); stats.calls++; i = j;
    }
  }
  const FU = [[0, 0, -1], [0, 0, 1], [1, 0, 0], [1, 0, 0], [1, 0, 0], [-1, 0, 0]], FV = [[0, 1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [0, 1, 0], [0, 1, 0]];
  const stats = { tris: 0, calls: 0, blades: 0 };

  // ---------------------------------------------------------------- grass follows the player around
  const KIND = [[.42, .017, .16, .022, 1], [.4, .012, .55, .01, .35], [.24, .012, .56, .02, .25], [.4, .015, .3, .035, .7], null, [.46, .021, .14, .02, .9]];
  function grassUpdate(foc) {
    const k = KIND[near]; if (!k) return;
    const R = len(foc), up = foc.map(v => v / R), rad = quality.radius;
    if (!grassAt || len(mad(foc, grassAt, -1)) > 1.2) {
      grassAt = foc;
      const t = norm(cross(up, Math.abs(up[1]) < .9 ? [0, 1, 0] : [1, 0, 0])), b = cross(up, t), want = new Set(), st = R * 1.5708 / 36 * .62;
      const n = Math.ceil(rad / st), order = [];
      for (let j = -n; j <= n; j++) for (let i = -n; i <= n; i++) { const d2 = i * i + j * j; if (d2 <= n * n) order.push([d2, i, j]); }
      order.sort((a, b) => a[0] - b[0]);
      for (const [, i, j] of order) { const c = game.cell_of(...mad(mad(foc, t, i * st), b, j * st)), x = Math.min((c & 1023) >> 3, 35), y = Math.min((c >> 10 & 1023) >> 3, 35); want.add((c >> 20) << 12 | y << 6 | x); }
      for (const [id, p] of patches) if (!want.has(id)) { free.push(p.slot); patches.delete(id); }
      grassWant = [...want].filter(id => !patches.has(id));
    }
    let budget = 14;
    const cellA = Math.pow(R * 1.5708 / 36, 2), blades = Math.min(PATCH, Math.round(cellA * 85 * quality.grass * k[4]));
    while (grassWant.length && budget-- && free.length) {
      const id = grassWant.shift(), f = id >> 12, y = id >> 6 & 63, x = id & 63, n = game.grass(near, f, x, y, blades), slot = free.pop();
      const p = { slot, n, c: null };
      if (n) { const B = game.blade_buf(); p.c = f32(B, 3); gl.bindVertexArray(null); gl.bindBuffer(gl.ARRAY_BUFFER, vboGrass); gl.bufferSubData(gl.ARRAY_BUFFER, slot * PATCH * 20, new Uint8Array(game.memory.buffer, B, n * 20)); }
      patches.set(id, p);
    }
  }
  let grassWant = [];
  function drawGrass() {
    const k = KIND[near]; if (!k || !patches.size) return;
    const u = use('grass'); gl.bindVertexArray(vaoGrass); gl.bindBuffer(gl.ARRAY_BUFFER, vboGrass); gl.disable(gl.CULL_FACE);
    gl.uniform4f(u.uKind, k[0], k[1], k[2], k[3]); gl.uniform4f(u.uFade, quality.radius, .055 / Math.sqrt(quality.grass), 0, 0);
    for (const p of patches.values()) {
      if (!p.n || !seen(...p.c, 2.6)) continue;
      const d = len(mad(p.c, S.eye, -1)), n = Math.ceil(p.n * (d < 7 ? 1 : d < 14 ? .7 : .45)), o = p.slot * PATCH * 20;
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 20, o); gl.vertexAttribPointer(1, 2, gl.UNSIGNED_SHORT, true, 20, o + 12); gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, 20, o + 16);
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 7, n); stats.blades += n; stats.calls++;
    }
    gl.enable(gl.CULL_FACE);
  }

  // ---------------------------------------------------------------- shadows
  let SMs = [new Float32Array(16), new Float32Array(16), new Float32Array(16)], farAge = 9;
  const RADII = [7.5, 24, 74];
  function shadowMatrix(c, foc) {
    const s = S.sun, R = RADII[c], z = norm(s), x = norm(cross(Math.abs(z[1]) < .9 ? [0, 1, 0] : [1, 0, 0], z)), y = cross(z, x), t = 2 * R / quality.shadow;
    const cx = Math.round(dot(foc, x) / t) * t, cy = Math.round(dot(foc, y) / t) * t, cz = dot(foc, z), D = 90, k = 1 / R;
    const m = SMs[c];                                             // clip space, then turned into 0..1 for lookups
    m.set([x[0] * k, y[0] * k, -z[0] / D, 0, x[1] * k, y[1] * k, -z[1] / D, 0, x[2] * k, y[2] * k, -z[2] / D, 0, -cx * k, -cy * k, cz / D, 1]);
    return m;
  }
  function shadows(foc, lists, list) {
    gl.bindFramebuffer(gl.FRAMEBUFFER, shadowF); gl.viewport(0, 0, quality.shadow, quality.shadow);
    gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(1.6, 3); gl.disable(gl.BLEND);
    for (let c = 0; c < 3; c++) {
      if (c === 2 && ++farAge < 3) continue;
      if (c === 2) farAge = 0;
      const m = shadowMatrix(c, foc);
      gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, shadowTex, 0, c); gl.clear(gl.DEPTH_BUFFER_BIT);
      const u = use('dTerrain'); gl.uniformMatrix4fv(u.uSM, false, m);
      const ids = [], z = norm(S.sun);
      for (let i = 0; i < 864; i++) { const o = i * 10, d = [chunks[o] - foc[0], chunks[o + 1] - foc[1], chunks[o + 2] - foc[2]], a = dot(d, z), l2 = dot(d, d) - a * a, r = RADII[c] * 1.42 + chunks[o + 3]; if (l2 < r * r && a > -88 && a < 88 && (a > -RADII[c] * 1.5 - 5)) ids.push(i); }
      drawChunks(ids, c === 0 ? 0 : 1, null);
      drawModels(lists[c], 'dModel', 'dLeaf', m);
    }
    gl.disable(gl.POLYGON_OFFSET_FILL);
  }

  // ---------------------------------------------------------------- one frame
  let lastW = 0, night = 0;
  const CLOUDS = [[.5, 13.5, 19, .55, 0xffffff, 1.15], [.27, 15, 18, .3, 0xffe2c0, 1.3], [.56, 14, 19, .5, 0xf4faff, 1.1], [.5, 12.5, 18, .5, 0xf0c0ff, 1.35], [.66, 12.5, 18, .5, 0x8a6a66, 1.2], [.5, 14, 20, .5, 0xffffff, 1.05]];
  const WATER = [[[.42, .15, .11], [.05, .34, .46]], [[.4, .2, .1], [.1, .3, .4]], [[.5, .2, .12], [.42, .74, .92]], [[.55, .8, .35], [.12, .05, .30]], [[1, 1, 1], [1, .3, .05]], [[.36, .1, .09], [.02, .42, .46]]];
  const WEATHER = [[2, .035, 24, .05, .9, .85, .45, .55], [1, .05, 26, .0, .95, .75, .5, .35], [0, .035, 22, -1.5, .95, .97, 1, .95], [2, .05, 22, .22, .1, 1.1, .95, .9], [3, .035, 22, 1.2, 4.2, 1.1, .12, .95], [2, .03, 24, .06, .9, .95, 1, .4]];
  function frame(st, W, H, opt) {
    stats.tris = stats.calls = stats.blades = 0;
    const T = st[22], sc = opt.scale, w = Math.max(64, Math.round(W * sc / 2) * 2), h = Math.max(64, Math.round(H * sc / 2) * 2);
    targets(w, h);
    const asp = W / H, land = 58 * Math.PI / 360, ty = Math.tan(asp >= 1 ? land * (S.fov / 58) : land * (S.fov / 58) * mix(1.42, 1, smooth(.45, 1, asp))), tx = ty * asp;
    // --- camera matrix
    const n = .22, F = 1600, { eye, r, u, f } = S, P = [1 / tx, 1 / ty, (F + n) / (n - F), 2 * F * n / (n - F)];
    const t = [-dot(r, eye), -dot(u, eye), dot(f, eye)], VP = new Float32Array(16);
    for (let i = 0; i < 3; i++) { VP[i * 4] = r[i] * P[0]; VP[i * 4 + 1] = u[i] * P[1]; VP[i * 4 + 2] = -f[i] * P[2]; VP[i * 4 + 3] = f[i]; }
    VP[12] = t[0] * P[0]; VP[13] = t[1] * P[1]; VP[14] = t[2] * P[2] + P[3]; VP[15] = -t[2];
    frustum(VP);
    // --- light and air
    const terrain = S.terrain && near >= 0, R = st[92], sea = st[93], up = norm(eye), alt = terrain ? len(eye) - R : 1e9, sd = dot(up, S.sun);
    const space = terrain ? smooth(R * .28, R * 1.1, alt) : 1, day = terrain ? smooth(-.18, .3, sd) : 1, dusk = clamp(1 - Math.abs(sd - .04) * 3.6, 0, 1) * (1 - space);
    const inf = k => lin(game.info(near < 0 ? 0 : near, k)), top = lin(S.top), haze = lin(S.haze), atmo = inf(4);
    let sunc = [3.5, 3.15, 2.7];
    if (terrain) { const warm = [3.6, 1.55, .62], q = smooth(-.12, .16, sd); sunc = sunc.map((v, i) => mix(mix(v, warm[i], dusk * .85) * mix(q, 1, space), v, space)); if (near === 4) sunc = sunc.map((v, i) => v * [.95, .72, .6][i]); }
    let amb = lin(S.skyc).map((v, i) => v * mix(1.55, 1.1, space) + top[i] * .55 * day * (1 - space));
    if (terrain && space < 1) { const ni = lin(game.info(near, 3)); amb = amb.map((v, i) => v + ([.10, .135, .26][i] + ni[i]) * (1 - day) * (1 - space) * .9); }
    else amb = amb.map(v => v * .55 + .03);
    const exposure = terrain ? mix(mix(1.75, 1.0, day), 1.05, space) * (near === 4 ? 1.2 : near === 2 ? .8 : near === 1 ? .9 : near === 3 ? .95 : .92) : 1.05;
    const foc = st[0] === 4 ? st.slice(62, 65) : st[0] === 2 || st[0] === 3 || st[0] === 5 || st[0] === 1 ? st.slice(74, 77) : eye;
    const shadowOn = terrain && alt < 60 && st[0] !== 0; S.focus = foc;
    const cl = terrain ? CLOUDS[near] : [0, 14, 18, 0, 0xffffff, 1], clc = lin(cl[4]);
    const sunWorld = near >= 0 ? [130, 131, 132].map(i => -st[i + near * 3]) : [0, 0, 0], toSun = mad(sunWorld, eye, -1), sunD = len(toSun);
    // --- lamps: the nearest glowing things
    const lamps = S.lights.map(l => ({ d: len(mad(l, foc, -1)) - l[3] * 2, l })).filter(o => o.d < 40).sort((a, b) => a.d - b.d).slice(0, 4), lampI = mix(1.5, .55, day);
    // --- frame block
    const D = frameData; let o = 0; const put = (...a) => { for (const v of a) D[o++] = v; };
    D.set(VP, 0); o = 16;
    if (shadowOn) for (let c = 0; c < 3; c++) { if (c < 2 || farAge >= 2) shadowMatrix(c, foc); }
    for (let c = 0; c < 3; c++) { const m = SMs[c]; for (let i = 0; i < 4; i++) { const w3 = m[i * 4 + 3]; put(m[i * 4] * .5 + w3 * .5, m[i * 4 + 1] * .5 + w3 * .5, m[i * 4 + 2] * .5 + w3 * .5, w3); } }
    put(...eye, T % 3600); put(...r, tx); put(...u, ty); put(...f, 0);
    put(...S.sun, day); put(...sunc, dusk); put(...amb, space);
    put(...top.map(v => v * mix(1.25, 1, space)), exposure); put(...haze.map(v => v * mix(1.12, 1, space)), terrain ? mix([.0095, .0115, .012, .012, .019, .0085][near], 0, space) / (1 + Math.max(alt - 6, 0) * .018) : 0);
    put(R || 1, terrain ? sea : -99, terrain ? near : -1, terrain ? alt : 1e4); put(cl[0], cl[1], cl[2], shadowOn || terrain ? cl[3] : 0); put(...clc, cl[5]);
    put(...atmo.map(v => v * 1.25), terrain ? smooth(R * .12, R * .7, alt) : 0); put(...st.slice(62, 65), st[24]);
    put(...norm(toSun), Math.asin(clamp(95 / sunD, 0, .9)) * .82); put(w, h, 1 / w, 1 / h); put(...RADII, shadowOn ? 1 : 0); put(...foc, 1);
    for (let i = 0; i < 4; i++) { const l = lamps[i]; l ? put(l.l[0], l.l[1], l.l[2], 3 + l.l[3] * 3.2) : put(0, 0, 0, 0); }
    for (let i = 0; i < 4; i++) { const l = lamps[i]; l ? put(...lin(l.l[4]).map(v => v * l.l[5] * lampI * Math.min(1.6, .5 + l.l[3] * .5)), 0) : put(0, 0, 0, 0); }
    gl.bindBuffer(gl.UNIFORM_BUFFER, ubo); gl.bufferSubData(gl.UNIFORM_BUFFER, 0, D);
    // --- lists
    ninst = 0; const main = [], sh = [[], [], []], dMain = [], dSh = [[], [], []];
    for (const m of S.models) {
      const d = len(mad(m.pos, eye, -1)), l = d < 1 ? 0 : m.id < heroEnd ? 0 : lodOf(m.r, d);
      if (m.id >= heroEnd && m.r > .25 && d < m.r * .9 && st[0] === 4) continue;   // an animal right in the lens
      if (seen(...m.pos, m.r)) main.push({ key: (m.id + NM * l) << 1 | m.mirror, m: m.m });
      if (shadowOn) { const q = len(mad(m.pos, foc, -1)) - m.r; for (let c = 0; c < 3; c++) if (q < RADII[c] * 1.42) sh[c].push({ key: (m.id + NM * Math.min(2, l + (c ? 1 : 0))) << 1 | m.mirror, m: m.m }); }
    }
    if (terrain && alt < 60 && ready()) for (const p of props) {
      const dx = p.pos[0] - eye[0], dy = p.pos[1] - eye[1], dz = p.pos[2] - eye[2], d2 = dx * dx + dy * dy + dz * dz; if (d2 > 9000) continue;
      const d = Math.sqrt(d2), l = lodOf(p.r, d);
      if (p.r / d < .004) continue;
      if (seen(...p.pos, p.r)) main.push({ key: (p.model + NM * l) << 1, m: p.m });
      if (shadowOn) { const q = Math.hypot(p.pos[0] - foc[0], p.pos[1] - foc[1], p.pos[2] - foc[2]) - p.r; for (let c = 0; c < 3; c++) if (q < RADII[c] * 1.42 && (c < 2 || p.r > .8)) sh[c].push({ key: (p.model + NM * Math.min(2, l + (c ? 1 : 0))) << 1, m: p.m }); }
    }
    addDraws(main, dMain); if (shadowOn) for (let c = 0; c < 3; c++) addDraws(sh[c], dSh[c]);
    bind('uInst', gl.TEXTURE_2D, tex.inst); if (ninst) gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 1024, Math.ceil(ninst / 256), gl.RGBA, gl.FLOAT, inst.subarray(0, Math.ceil(ninst / 256) * 4096));
    const L = terrain && ready() ? planetTextures(near) : null;
    if (L) { bind('uLand', gl.TEXTURE_2D_ARRAY, L.landT); bind('uMask', gl.TEXTURE_2D_ARRAY, L.maskT); }
    for (const [k, v] of [['uGround', tex.ground], ['uGroundN', tex.groundN], ['uSwatch', tex.swatch], ['uSwatchN', tex.swatchN], ['uLeaves', tex.leaves]]) bind(k, gl.TEXTURE_2D_ARRAY, v);
    bind('uNoise', gl.TEXTURE_3D, noise3); bind('uFx', gl.TEXTURE_2D, tex.fx); gl.activeTexture(gl.TEXTURE0 + UNIT.uScene); gl.bindTexture(gl.TEXTURE_2D, null);
    gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL); gl.depthMask(true); gl.colorMask(true, true, true, true); gl.enable(gl.CULL_FACE);
    bind('uShadow', gl.TEXTURE_2D_ARRAY, null);
    if (shadowOn && L) shadows(foc, dSh);
    if (shadowOn && L) grassUpdate(foc);
    bind('uShadow', gl.TEXTURE_2D_ARRAY, shadowTex);
    // --- solid scene
    gl.bindFramebuffer(gl.FRAMEBUFFER, RT.ms); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 9000); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    drawModels(dMain.filter(d => d.info.a || d.info.b), 'model', 'leaf');
    const vis = [], wet = [];
    if (L) {
      const A = Math.acos(clamp(R * .955 / (R + Math.max(alt, .5)), -1, 1));
      for (let i = 0; i < 864; i++) { const c = i * 10, dd = chunks[c + 6] * up[0] + chunks[c + 7] * up[1] + chunks[c + 8] * up[2], hi = chunks[c + 5];
        if (dd < Math.cos(Math.min(3.1, A + Math.acos(clamp(R * .955 / (R + Math.max(hi, 0)), -1, 1)) + .07)) || !seen(chunks[c], chunks[c + 1], chunks[c + 2], chunks[c + 3])) continue;
        vis.push(i); if (chunks[c + 4] < sea + .3) wet.push(i); }
      if (alt < 45) drawGrass();
      const lod = alt < 60 ? 0 : alt < 150 ? 1 : 2; S.lod = lod;
      const g = GTEX[near], uT = use('terrain'); gl.uniform4f(uT.uTex, g[0], g[1], g[2], 0); gl.uniform4f(uT.uMean, MEAN[g[0]], MEAN[g[1]], MEAN[g[2]], 1);
      drawChunks(vis, lod, uT);
    }
    gl.bindVertexArray(vaoNone); gl.depthMask(false); gl.disable(gl.CULL_FACE);
    use('sky'); full();
    gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    if (S.globes.length) {
      const uG = use('globe');
      for (const [i, x, y, z, rad] of S.globes.sort((a, b) => len(mad(b.slice(1), eye, -1)) - len(mad(a.slice(1), eye, -1)))) {
        const gt = globeTexture(i); if (!gt) continue;
        bind('uTx', gl.TEXTURE_2D, gt); gl.uniform4f(uG.uG, x, y, z, rad); gl.uniform4f(uG.uGC, ...lin(game.info(i, 4)), CLOUDS[i][5]);
        gl.uniform3fv(uG.uGS, norm([130, 131, 132].map(k => -st[k + i * 3]))); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
    }
    gl.disable(gl.BLEND);
    // --- resolve, then everything that needs to look at the scene behind it
    gl.bindFramebuffer(gl.READ_FRAMEBUFFER, RT.ms); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, RT.scene.f);
    gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST);
    // the depth buffer is not copied: some phones round it so much that water and ground mix in stripes. Distances are in the picture's alpha.
    gl.invalidateFramebuffer(gl.READ_FRAMEBUFFER, [gl.COLOR_ATTACHMENT0, gl.DEPTH_ATTACHMENT]);
    gl.bindFramebuffer(gl.FRAMEBUFFER, RT.scene.f); gl.depthMask(true); gl.clear(gl.DEPTH_BUFFER_BIT); gl.depthMask(false); gl.disable(gl.DEPTH_TEST);   // from here on it only holds the water
    let q = use('copy'); src('uA', RT.scene); gl.uniform4f(q.uS, w, h, 1 / w, 1 / h); full(RT.half);
    src('uScene', RT.half);
    const back = () => { gl.bindFramebuffer(gl.FRAMEBUFFER, RT.scene.f); gl.viewport(0, 0, w, h); };
    if (wet.length && sea > -50) {
      back(); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.enable(gl.CULL_FACE);
      gl.bindFramebuffer(gl.READ_FRAMEBUFFER, RT.scene.f); gl.bindFramebuffer(gl.DRAW_FRAMEBUFFER, RT.copy.f);     // full size, so what lies under water stays sharp
      gl.blitFramebuffer(0, 0, w, h, 0, 0, w, h, gl.COLOR_BUFFER_BIT, gl.NEAREST); gl.bindFramebuffer(gl.FRAMEBUFFER, RT.scene.f);
      q = use('water'); src('uCopy', RT.copy); bind('uWave', gl.TEXTURE_2D, waveTexture()); const ww = WATER[near]; gl.uniform4f(q.uWa, ...ww[0], 0); gl.uniform4f(q.uWb, ...ww[1], 0); drawChunks(wet, S.lod, q);
      gl.bindVertexArray(vaoNone); gl.depthMask(false); gl.disable(gl.CULL_FACE); gl.disable(gl.DEPTH_TEST);
    }
    const clouds = terrain && L && cl[0] > 0;
    if (clouds) {
      use('cloud'); full(RT.cloud);
      back(); gl.enable(gl.BLEND); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE); use('blit'); src('uA', RT.cloud); full();
    }
    back(); gl.enable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.blendFuncSeparate(gl.ONE, gl.ONE_MINUS_SRC_ALPHA, gl.ZERO, gl.ONE);
    drawSprites(day);
    if (terrain && L && alt < 26 && st[0] >= 2 && st[0] <= 5) {
      const wk = WEATHER[near]; q = use('weather'); gl.bindVertexArray(vaoNone);
      gl.uniform4f(q.uW, wk[0], wk[1], wk[2], wk[3]); gl.uniform4f(q.uWC, wk[4], wk[5], wk[6], wk[7] * (near === 0 || near === 5 ? mix(1.6, .35, day) : 1));
      gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, quality.weather);
    }
    gl.bindVertexArray(vaoNone); gl.disable(gl.BLEND); gl.disable(gl.DEPTH_TEST);
    // --- screen effects
    const aoOn = quality.ao && terrain && alt < 40;
    if (aoOn) { q = use('ao'); src('uA', RT.half); gl.uniform4f(q.uS, RT.half.w, RT.half.h, 1 / RT.half.w, 1 / RT.half.h); full(RT.ao); q = use('blur'); src('uA', RT.ao); src('uB', RT.half); gl.uniform4f(q.uS, 0, 0, 1 / RT.half.w, 1 / RT.half.h); full(RT.ao2); }
    const sv = dot(f, norm(toSun)), sx = dot(r, norm(toSun)) / (sv * tx) * .5 + .5, sy = dot(u, norm(toSun)) / (sv * ty) * .5 + .5;
    const ray = quality.rays && sv > .15 && terrain && space < .9 ? smooth(.15, .5, sv) * smooth(1.1, .2, Math.max(Math.abs(sx - .5), Math.abs(sy - .5)) - .3) * smooth(-.1, .1, sd) * mix(.2, .4, dusk) * (1 - space) : 0;
    if (ray > .01) { q = use('rays'); if (!clouds) { gl.bindFramebuffer(gl.FRAMEBUFFER, RT.cloud.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); } src('uA', RT.half); src('uB', RT.cloud); gl.uniform4f(q.uP, sx, sy, 0, 1); full(RT.ray); src('uA', RT.ray); gl.uniform4f(q.uP, sx, sy, 0, 0); full(RT.ray2); }
    q = use('down'); let from = RT.scene;
    for (const b of RT.bloom) { src('uA', from); gl.uniform4f(q.uS, 0, 0, 1 / from.w, 1 / from.h); full(b); from = b; }
    q = use('up'); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.uniform1f(q.uK, .85);
    for (let i = RT.bloom.length - 1; i > 0; i--) { const b = RT.bloom[i]; src('uA', b); gl.uniform4f(q.uS, 0, 0, .5 / b.w, .5 / b.h); full(RT.bloom[i - 1]); }
    gl.disable(gl.BLEND);
    q = use('final'); src('uA', RT.scene); src('uBloom', RT.bloom[0]); src('uAO', RT.ao2); src('uRays', RT.ray2);
    gl.uniform4f(q.uF, .035, aoOn ? .85 : 0, ray > .01 ? ray : 0, .16);
    const fl = lin(st[14]), fk = clamp(st[13], 0, 1) * .75, fd = clamp(st[15], 0, 1); gl.uniform4f(q.uFl, ...fl.map(v => v * (1 - fd)), Math.max(fk, fd));
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); full();
    if (opt.map && L) {                                           // the radar, drawn straight onto the finished picture
      const m = opt.map; gl.viewport(m.x, H - m.y - m.s, m.s, m.s); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
      q = use('map'); const U = norm(st.slice(65, 68)), C = norm(st.slice(68, 71)); gl.uniform3fv(q.uX, cross(C, U)); gl.uniform3fv(q.uY, C); gl.uniform3fv(q.uZ, U);
      gl.uniform4f(q.uCol, ...lin(near === 1 || near === 4 ? 0xff8040 : game.info(near, 5)), sea > -50 ? (sea + 4.5) / 17.5 : 0); full(); gl.disable(gl.BLEND);
    }
    S.VP = VP; Render.view = { VP, eye, tx, ty, day, space };
  }
  function drawSprites(day) {
    const { r, u, f, eye } = S; let n = 0; const night = mix(1.5, 1, day);
    const list = S.sprites.map(s => { const m = s[0] === 2 ? s[1].map((v, i) => (v + s[2][i]) / 2) : s[1]; return { s, d: dot(mad(m, eye, -1), f) }; }).sort((a, b) => b.d - a.d);
    for (const { s, d } of list) {
      const [kind, p, q, size, fx, rgb, a] = s; if (n >= MAXS || a < .01 || (kind === 0 && d < .3)) continue;
      let X, Y, c = p;
      if (kind === 0) { X = r.map(v => v * size); Y = u.map(v => v * size); }
      else if (kind === 1) { const t = norm(mad(Math.abs(q[1]) < .9 ? [0, 1, 0] : [1, 0, 0], q, -(Math.abs(q[1]) < .9 ? q[1] : q[0]))); X = cross(t, q).map(v => v * size); Y = t.map(v => v * size); }
      else { c = p.map((v, i) => (v + q[i]) / 2); Y = q.map((v, i) => (v - p[i]) / 2); X = norm(cross(Y, mad(c, eye, -1))).map(v => v * size); }
      const add = [0, 3, 4, 6, 9, 11].includes(fx), k = add ? 1.7 * night : fx === 2 || fx === 8 ? 1.5 : 1, C = lin(rgb).map((v, i) => add ? (v * k + .02) : fx === 5 ? 0 : v * k * (fx === 1 || fx === 10 || fx === 8 ? .35 + .65 * day : 1));
      const u0 = (fx % 4 + .012) / 4, u1 = (fx % 4 + .988) / 4, v0 = ((fx >> 2) + .012) / 4, v1 = ((fx >> 2) + .988) / 4, soft = kind === 1 ? (fx === 5 ? 2 : 3) : add ? 0 : 1;
      let o = n * 40;
      for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
        sprites.set([c[0] + X[0] * i + Y[0] * j, c[1] + X[1] * i + Y[1] * j, c[2] + X[2] * i + Y[2] * j, i < 0 ? u0 : u1, j < 0 ? v1 : v0, C[0], C[1], C[2], clamp(a, 0, 1), soft], o); o += 10;
      }
      n++;
    }
    if (!n) return;
    use('sprite'); gl.bindVertexArray(vaoSprite); gl.bindBuffer(gl.ARRAY_BUFFER, vboSprite); gl.bufferSubData(gl.ARRAY_BUFFER, 0, sprites, 0, n * 40);
    gl.drawElements(gl.TRIANGLES, n * 6, gl.UNSIGNED_SHORT, 0);
  }
  return { init, scene, frame, buildStep, loadPlanet, addPlanet, ready, setQuality, TIERS, stats, view: null, prewarm() { for (const k in prog) finish(prog[k]); }, set sway(v) { SWAY = v; }, get gl() { return gl; }, get props() { return props; } };
})();
