// What the computer version adds to modern.glsl: air, clouds, meadows, water, stars.
// air: A[0] the eye, time; A[1] towards the sun, night (0..1); A[2] the sky overhead, how thick the haze is; A[3] the sky at the horizon, where the haze starts; A[4] the light of the sun in the haze, how dark the shadows of the clouds are; A[5] how cloudy, wind x, wind z, northern lights; A[6] who walks here, how far he pushes the grass; A[7] sun disc, which of the two pictures of the sky (0..1), 1: there is a sky at all, moon; A[8] towards the moon, 0
//@ air
#define AIR
uniform vec4 A[9]; uniform highp sampler3D s10; uniform sampler2D s11, s12;
#define sat(x) clamp(x, 0., 1.)
vec3 skyb(vec3 d) {      // the sky without clouds, sun disc or stars
    float y = max(d.y, 0.), mu = dot(d, A[1].xyz), day = 1. - A[1].w; vec3 c = mix(A[3].rgb, A[2].rgb, 1. - exp(-pow(y, .72) * 2.9));
    float g = pow(sat(mu * .5 + .5), 6.); c += A[4].rgb * (.10 * g * exp(-y * 3.) + .20 * pow(sat(mu), 24.)); c += vec3(.10, .13, .22) * pow(sat(dot(d, A[8].xyz)), 14.) * A[7].w * .55;
    return c; }
vec4 air_(vec3 v) {      // v: from the eye to the thing. which colour the air has on the way, and how much of it there is
    float d = length(v); vec3 r = v / max(d, 1e-3); float t = max(d - A[3].w, 0.) * A[2].w, k = 1. - exp(-pow(t, 1.35)); k *= exp(-max(v.y + A[0].y - 6., 0.) * .018); vec3 h = skyb(normalize(vec3(r.x, max(r.y, 0.) * .5 + .035, r.z))); return vec4(h, sat(k) * .94); }
vec3 airy(vec3 c, vec3 v) { vec4 h = air_(v); return mix(c, h.rgb, h.a); }
float cirrus(vec3 q) { float a = texture(s10, q).r * .62 + texture(s10, q * 2.7 + .3).r * .28 + texture(s10, q * 6.1 + .7).b * .16; return a; }
float cloudy(vec3 w) {      // how much of the sun the clouds leave for a place on the ground
    vec2 q = (w.xz - w.y * A[1].xz / max(A[1].y, .2)) * .0105 + A[5].yz * A[0].w * .55; float a = texture(s10, vec3(q.x, .31, q.y)).r * .66 + texture(s10, vec3(q.x * 2.3, .7, q.y * 2.3)).r * .36; return 1. - A[4].w * smoothstep(.98 - A[5].x * .80, 1.16 - A[5].x * .80, a); }
vec2 pan(vec3 d) { return vec2(atan(d.x, -d.z) * .15915494 + .5, sqrt(asin(clamp(d.y, 0., 1.)) * .63661977)); }
vec4 heaven(vec3 d) { vec2 u = pan(d); return mix(textureLod(s11, u, 0.), textureLod(s12, u, 0.), A[7].y); }
vec3 heaven_(vec3 d, float l) { vec2 u = pan(d); return mix(textureLod(s11, u, l).rgb, textureLod(s12, u, l).rgb, A[7].y); }
//@ dome
in vec2 u; layout(location = 0) out vec4 o; uniform vec4 T;      // T: what part of the picture is painted now (v from, v to)
float puff(vec3 p, float h) {      // h: 0 below, 1 on top
    vec3 q = vec3(p.x, p.y * 1.35, p.z) * .0102; vec2 w = A[5].yz * A[0].w; q.xz += w; float big = texture(s10, q * .45 + .13).b, a = texture(s10, q).r * .74 + texture(s10, q * 2.9 + .4).r * .30; float c = A[5].x * (.62 + .76 * big), n = smoothstep(1.02 - c, 1.38 - c, a + .10 * (1. - h));
    n *= smoothstep(0., .10, h) * smoothstep(1., .30 + .55 * n, h); if (n < .01) return 0.; float e = texture(s10, q * 4.7 + vec3(0., A[0].w * .0011, 0.)).g * .62 + texture(s10, q * 11.3).g * .38; return sat(n * 1.32 - (1. - e) * .62 * (1. - n * .62)) * (.55 + .8 * h); }
void main() {
    float az = (u.x - .5) * 6.2831853, el = u.y * u.y * 1.5707963, ce = cos(el); vec3 d = vec3(sin(az) * ce, sin(el), -cos(az) * ce), c = skyb(d); float tr = 1.; o = vec4(c, 1.); if (A[5].x <= 0. || d.y < .012) return;
    const float B0 = 62., B1 = 112.; float t0 = B0 / d.y, t1 = B1 / d.y; float curve = 1. / (1. + t0 * .0004); t0 *= curve; t1 *= curve; t1 = min(t1, t0 + 260.); float N = mix(72., 40., d.y), st = (t1 - t0) / N, t = t0 + st * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))); vec3 L = A[1].w > .5 ? A[8].xyz : A[1].xyz, sum = vec3(0.); float mu = dot(d, L), night = A[1].w, seen = 0., wsum = 0.;
    vec3 key = mix(A[4].rgb * 1.9, vec3(.13, .17, .30) * A[7].w, night), amb = mix(mix(A[3].rgb, A[2].rgb, .45) * 1.05 + .10 * (1. - night), A[3].rgb * .8, night * .5); amb *= mix(mix(vec3(.50, .46, .66), vec3(1.), smoothstep(.12, .5, A[1].y)), vec3(1.), night); float ph = .62 + .55 * pow(sat(mu * .5 + .5), 3.) + 1.9 * pow(sat(mu), 18.);
    for (int i = 0; i < 72; i++) { if (float(i) >= N || tr < .02) break; vec3 p = d * t; float h = (p.y / curve - B0) / (B1 - B0), n = puff(p, h);
        if (n > .008) { float l = puff(p + L * 4., h + .07) * 4. + puff(p + L * 10., h + .17) * 7. + puff(p + L * 21., h + .34) * 12.; float beer = exp(-l * .105) * .80 + exp(-l * .022) * .20, pow_ = 1. - exp(-n * st * .5) * .55; vec3 li = key * beer * pow_ * ph + amb * (.42 + .72 * h); float x = exp(-n * st * .16); sum += li * (1. - x) * tr; tr *= x; seen += t * (1. - x) * tr; wsum += (1. - x) * tr; }
        t += st; }
    float far = wsum > 0. ? seen / wsum : t0, k = 1. - exp(-pow(max(far - 150., 0.) * .00125, 1.25)); vec3 cl = tr < .999 ? sum / max(1. - tr, 1e-3) : vec3(0.); cl = mix(cl, c, k); float a = (1. - tr) * smoothstep(.012, .075, d.y);
    { float hi = cirrus(vec3(d.xz / (d.y + .16) * .13 + A[5].yz * A[0].w * .4, .77)); hi = smoothstep(.52, .95, hi) * smoothstep(.05, .35, d.y) * .42; c = mix(c, mix(vec3(1.), A[3].rgb, .35) * (dot(key, vec3(.33)) * .52 + dot(amb, vec3(.33)) * .4) * (1. + .6 * pow(sat(mu), 8.)), hi * (1. - night * .7)); }
    o = vec4(mix(c, cl, a), 1. - a); }
//@ skyv
layout(location = 0) in vec3 p; uniform vec4 G, C; uniform mat3 R; out vec3 d; void main() { d = R * vec3((p.x - G.z) * G.x, (p.y - G.w) * G.y, -1.); d.xy *= C.x; gl_Position = vec4(p.xy, 1., 1.); }
//@ skyf
in vec3 d; layout(location = 0) out vec4 o; float hash(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 stars(vec3 d, float k, float dens) {
    vec3 a = abs(d); vec2 u = a.x > a.y && a.x > a.z ? d.yz / a.x + vec2(d.x > 0. ? 3. : 7.) : a.y > a.z ? d.xz / a.y + vec2(d.y > 0. ? 11. : 17.) : d.xy / a.z + vec2(d.z > 0. ? 23. : 31.); u *= k; vec2 c = floor(u), f = fract(u) - .5; float r = hash(c), b = hash(c + 77.7); if (r > dens) return vec3(0.);
    vec2 q = (vec2(hash(c + 1.3), hash(c + 9.1)) - .5) * .7; float m = pow(b, 7.), s = length(f - q) / (.045 + .05 * m), tw = .8 + .2 * sin(A[0].w * (1.5 + 3. * b) + r * 300.); vec3 col = mix(vec3(1., .72, .48), vec3(.62, .78, 1.), hash(c + 4.4)); return mix(col, vec3(1.), .4) * (exp(-s * s * 1.6) * (.18 + 4.5 * m) + m * .05 / (.03 + dot(f - q, f - q) * 60.) * .4) * tw; }
void main() {
    vec3 v = normalize(d); vec4 h = heaven(v); vec3 c = h.rgb; float clear = h.a * smoothstep(-.01, .06, v.y), n = A[1].w;
    if (v.y < 0.) c = skyb(vec3(v.x, 0., v.z));
    if (n > .01 && clear > .001) { vec3 q = v * 1.1 + vec3(.3, .1, .7); float a = texture(s10, q * .33).b, b = texture(s10, q * .8 + a * .35).r, e = texture(s10, q * 2.1 + b * .2).r, band = exp(-sq(dot(v, normalize(vec3(.55, .62, -.45))) + (a - .5) * .5) * 7.), neb = smoothstep(.36, .95, b * .7 + e * .42) * (.25 + 1.1 * band); vec3 nc = mix(vec3(.10, .05, .34), vec3(.42, .08, .30), smoothstep(.35, .65, a)); nc = mix(nc, vec3(.04, .28, .42), smoothstep(.55, .8, texture(s10, q * .5 + .5).b)); float dust = smoothstep(.35, .75, texture(s10, q * 1.3 + .21).g);
        vec3 s = nc * neb * .20 * (1. - .6 * dust); s += (stars(v, 34., .32) + stars(v, 75., .36) * .55 * (.4 + band)) * .85; s += vec3(.5, .5, .7) * band * .030 * (1. - dust * .7); c += s * 1.35 * n * clear * smoothstep(.0, .13, v.y); }
    if (A[5].w > .01) { vec3 a = vec3(0.); if (v.y > .04) for (int i = 0; i < 16; i++) { float k = float(i) / 16.; vec2 p = v.xz / (v.y + .12) * (.55 + .5 * k); float w = texture(s10, vec3(p * .11 + vec2(A[0].w * .004, 0.), A[0].w * .006)).b, l = 1. - smoothstep(0., .055, abs(w - .5 + .03 * sin(p.x * 3. + A[0].w * .3))); l *= .45 + .9 * texture(s10, vec3(p.x * .9, p.y * .12, A[0].w * .03)).r; a += l * mix(vec3(.08, 1., .5), vec3(.5, .16, 1.), k) * exp(-k * 1.7); } c += a * .115 * smoothstep(.04, .3, v.y) * clear * A[5].w; }
    { float r = acos(clamp(dot(v, A[1].xyz), -1., 1.)); c += (A[4].rgb * 14. * smoothstep(.032, .026, r) + A[4].rgb * (exp(-r * 26.) * 1.1 + exp(-r * 7.) * .22)) * A[7].x * mix(.5, 1., clear); }
    if (A[7].w > .01) { vec3 m = A[8].xyz, x = normalize(cross(vec3(0., 1., 0.), m)), y = cross(m, x); vec2 q = vec2(dot(v, x), dot(v, y)) / .055; float r = length(q); if (dot(v, m) > 0.) { float z = sqrt(max(1. - r * r, 0.)), t = texture(s10, vec3(q * .16, .2)).r * .6 + texture(s10, vec3(q * .47, .7)).g * .4; vec3 b = vec3(.96, .95, .88) * (.55 + .75 * smoothstep(.25, .72, t)) * (.62 + .38 * z); c = mix(c, b * 1.7, smoothstep(1., .955, r) * clear * A[7].w); c += vec3(.55, .66, .95) * (exp(-max(r - 1., 0.) * 1.1) * .22 + exp(-max(r - 1., 0.) * .32) * .07) * step(1., r) * clear * A[7].w; } }
    o = vec4(c, 1.); }
//@ waves
in vec2 u; layout(location = 0) out vec4 o; void main() {      // a tile of ripples: slope in xy, height in z; every wave fits the tile
    vec3 s = vec3(0.); for (int i = 0; i < 44; i++) { float f = float(i), a = f * 2.39996 + sin(f * 7.3) * .8, m = 2. + 12. * pow(f / 43., 1.4); vec2 k = floor(vec2(cos(a), sin(a)) * m + .5); float l = max(length(k), 1.), w = pow(l, -1.15), p = dot(k, u) * 6.2831853 + f * f * 1.7, e = exp(1.1 * (sin(p) - 1.)); s += vec3(k / l * cos(p) * e * w * l * .42, (e - .45) * w); } o = vec4(s * .42, 1.); }
//@ lawnv
layout(location = 0) in vec4 b;      // a blade of the tuft: which, corner (0..6), chance, chance
layout(location = 1) in vec3 at_; layout(location = 2) in vec2 lu; layout(location = 3) in vec4 k;      // the tuft: place, light, turn, height, kind, tint
layout(location = 4) in vec4 tilt; uniform vec3 O; uniform mat4 P; uniform vec4 S[3], G, C; uniform sampler2D s0, s2; out vec3 va, vn, vs, vc; out float vh, vq; flat out vec3 vg;      // G: nearest and farthest, how much wider with the distance, height; C: colour of the lawn, 0
void main() {
    vec3 at = at_ + O; float id = b.x, seed = fract(sin(dot(at_.xz + id * 1.37, vec2(12.9898, 78.233))) * 43758.5453), s2_ = fract(seed * 91.7), s3 = fract(seed * 57.3), a = 6.2831853 * fract(seed * 13.1), r = sqrt(s2_) * .52 * tilt.z; int i = int(b.y + .5); float t = float(i >> 1) / 3., sd = i == 6 ? 0. : float(i & 1) * 2. - 1.;
    vec2 q = vec2(cos(a), sin(a)) * r; vec3 w = at + vec3(q.x, dot(q, tilt.xy), q.y); vec3 e = w - A[0].xyz; float d = length(e);
    float clump = textureLod(s10, vec3(w.x * .045, .2, w.z * .045), 0.).b * .55 + textureLod(s10, vec3(w.x * .19, .6, w.z * .19), 0.).r * .45, big = textureLod(s10, vec3(w.x * .017, .85, w.z * .017), 0.).b;
    float rk = sqrt(b.z * G.x), lim = G.y * (1. - .84 * rk), h = (.20 + .30 * k.y) * (.60 + .75 * s3) * (.55 + 1.0 * clump) * G.w, fade = (rk > 1.02 ? 0. : smoothstep(lim, lim * .84, d)) * smoothstep(.35, .95, d); h *= fade; if (h < .015) { gl_Position = vec4(2., 2., 2., 1.); return; }      // the farther away, the fewer blades, and the wider
    float dens = sat((1. - d / G.y) / .84), wide = 1. / max(sqrt(dens * dens), .16); float yaw = 6.2831853 * fract(seed * 7.7); vec3 side = vec3(cos(yaw), 0., sin(yaw)), fw = vec3(-side.z, 0., side.x); vec3 vd = normalize(-e); side = normalize(mix(side, normalize(cross(vec3(0., 1., 0.), vd)), .45));
    float tm = A[0].w, g = sin(tm * 1.7 + dot(w.xz, vec2(.55, .42))) * .5 + sin(tm * 3.1 + dot(w.xz, vec2(1.3, .9)) + s3 * 3.) * .26 + .35; g *= .7 + .6 * sin(tm * .45 + dot(w.xz, vec2(.09, .06))); vec3 wind = normalize(vec3(.8, 0., .52)) * g * .34;
    vec3 push = w - A[6].xyz; float py = abs(push.y); push.y = 0.; float pd = length(push); push = push / max(pd, .05) * pow(sat(1. - pd / .62), 1.4) * 1.25 * smoothstep(.7, .2, py) * A[6].w;
    vec3 lean = fw * (.22 + .50 * s2_) + wind + push; float wd = .0185 * (.75 + .6 * seed) * (1. - t * t * .85) * wide; vec3 c = lean * t * t * h; float drop = dot(lean, lean) * t * t * h * .32; vec3 p = w + vec3(0., t * h - min(drop, h * .7) - .015, 0.) + c + side * sd * wd;
    va = p - A[0].xyz; vh = t; vn = normalize(vec3(0., 1.1, 0.) + fw * (.35 - t * .3) + side * sd * .55 - lean * t * .5); vec4 pg = textureLod(s2, lu, 1.); vg = lin(pg.rgb) * 4.; vq = pg.a;
    vec3 land = lin(textureLod(s0, vec2(.5), 12.).rgb) * C.rgb * mix(vec3(1.12, 1., .72), vec3(.80, 1.02, .92), smoothstep(.3, .7, big)) * (.80 + .40 * clump), root = land * .46, tip = land * vec3(1.62, 1.55, 1.02) + vec3(.010, .012, 0.); if (s3 > .93) tip = mix(tip, vec3(.52, .44, .16), .55); vc = mix(root, tip, t) * (.80 + .40 * s2_);
    vec4 H = vec4(va, 1.); vs = vec3(dot(S[0], H), dot(S[1], H), dot(S[2], H)); vs.xy = vs.xy * .5 + .5; gl_Position = P * H; }
//@ lawnf
in vec3 va, vn, vs, vc; in float vh, vq; flat in vec3 vg; layout(location = 0) out vec4 o; uniform sampler2DShadow sh; uniform vec3 sun, sunc; uniform vec4 sky; uniform float dark; uniform vec4 lp[8]; uniform vec3 lc[8]; uniform int nl; uniform vec3 fogc; uniform vec4 fog;
void main() {
    vec3 V = -normalize(va), N = normalize(vn); float q = vq; { vec2 k = abs(vs.xy - .5); float e = sat((.5 - max(k.x, k.y)) * 16.); if (e > 0.) { float r = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), s = 0.; for (int i = 0; i < 4; i++) { float a = r + float(i) * 1.5708; s += texture(sh, vec3(vs.xy + vec2(cos(a), sin(a)) * .0011, vs.z - .0022)); } q *= mix(1., s * .25, e * dark); } } q *= cloudy(va + A[0].xyz);
    float ao = mix(.34, 1., vh), nl_ = sat(dot(N, sun) * .6 + .4); vec3 c = vc * (sunc * nl_ * q * mix(.62, 1., vh) + sky.rgb * vg * ao * 1.05); c += vc * vec3(1., 1.05, .45) * sunc * pow(sat(dot(-V, sun)), 4.) * vh * 1.0 * q; c += sunc * pow(sat(dot(N, normalize(sun + V))), 24.) * .10 * vh * q;
    for (int i = 0; i < nl; i++) { vec3 D = lp[i].xyz - va; float r2 = dot(D, D), f = sq(max(0., 1. - r2 * lp[i].w)) / (1. + r2 * .35); c += vc * lc[i] * f * (sat(dot(N, normalize(D))) * .6 + .4) * ao; }
    o = vec4(airy(c, va), 1.); }
//@ flowv
layout(location = 0) in vec4 b;      // a corner of a flower: x, y, z (the head lies at 0), part: 0 stalk, 1 petal, 2 heart
layout(location = 1) in vec3 at_; layout(location = 2) in vec2 lu; layout(location = 3) in vec4 k; layout(location = 4) in vec4 tilt; uniform vec3 O; uniform mat4 P; uniform vec4 S[3], G, C; uniform sampler2D s2; out vec3 va, vn, vs, vc; out float vh, vq; flat out vec3 vg;
void main() {
    vec3 at = at_ + O; float seed = fract(sin(dot(at_.xz, vec2(39.11, 21.7))) * 43758.5453), s2_ = fract(seed * 91.7), s3 = fract(seed * 57.3); vec3 e = at - A[0].xyz; float d = length(e); if (d > G.y) { gl_Position = vec4(2., 2., 2., 1.); return; } float tm = A[0].w, h = (.27 + .32 * k.y) * (.8 + .5 * s2_) * G.w * smoothstep(G.y, G.y * .8, d), sz = (.062 + .040 * s3) * (1. + d * .012); vec2 w = vec2(sin(tm * 1.6 + at.x * .7 + at.z * .5), cos(tm * 1.3 + at.z * .8)) * .05 + vec2(.05, .02); vec3 push = at - A[6].xyz; float pd = length(push.xz); w += push.xz / max(pd, .05) * pow(sat(1. - pd / .62), 1.4) * .5 * smoothstep(.7, .2, abs(push.y)) * A[6].w;
    float a = seed * 6.2832, ca = cos(a), sa = sin(a); vec3 top = at + vec3(w.x, h, w.y), p; vec3 up = normalize(vec3(w.x * 2. + (s2_ - .5) * .7, 1., w.y * 2. + (s3 - .5) * .7)), X = normalize(cross(up, vec3(sa, .1, ca))), Z = cross(X, up); vh = 1.;
    if (b.w < .5) { float t = b.y; vec3 vd = normalize(cross(vec3(0., 1., 0.), e)); p = mix(at, top, t) - vec3(w.x, 0., w.y) * t * (1. - t) * .6 + vd * b.x * .008 * (1. + d * .05); vn = vec3(0., 1., 0.); vc = vec3(.10, .24, .035); vh = t; }
    else { p = top + (X * b.x + up * b.y + Z * b.z) * sz; vn = normalize(up + (X * b.x + Z * b.z) * -.35); float r = fract(seed * 977.); vec3 pet = r < .34 ? vec3(.86, .84, .80) : r < .52 ? vec3(.92, .60, .03) : r < .68 ? vec3(.80, .07, .05) : r < .84 ? vec3(.30, .22, .85) : vec3(.88, .28, .52); vc = b.w > 1.5 ? (r > .34 && r < .52 ? vec3(.55, .25, .02) : vec3(.92, .56, .04)) : pet * (.62 + .45 * length(b.xz)); }
    va = p - A[0].xyz; vec4 pg = textureLod(s2, lu, 1.); vg = lin(pg.rgb) * 4.; vq = pg.a; vec4 H = vec4(va, 1.); vs = vec3(dot(S[0], H), dot(S[1], H), dot(S[2], H)); vs.xy = vs.xy * .5 + .5; gl_Position = P * H; }
//@ motev
uniform mat4 P; uniform vec4 G, C; uniform vec3 X, Y; out vec2 q; out vec4 vc;      // specks in the air round the eye. G: how many blocks the room is wide, size, kind (0 pollen, 1 fireflies), strength
void main() { float i = float(gl_InstanceID); vec3 s = fract(sin(vec3(i * 12.9898, i * 78.233, i * 39.425)) * 43758.5453), w = s * G.x; float t = A[0].w; w += vec3(sin(t * .31 + i) * .7 + t * .16, sin(t * .43 + i * 1.7) * .5 + (G.z < .5 ? t * .03 : 0.), cos(t * .27 + i * 2.3) * .7 + t * .09); vec3 e = A[0].xyz, p = w - G.x * floor((w - e) / G.x + .5); if (G.z > .5) p.y = e.y - 1.2 + (p.y - e.y) * .22; vec3 v = p - e; float d = length(v); q = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1)) * 2. - 1.; float z = G.y * (.6 + .8 * s.x) * (1. + smoothstep(2.4, .6, d) * 1.4), f = smoothstep(G.x * .5, G.x * .34, d) * smoothstep(.5, 1.6, d); if (G.z > .5) f *= smoothstep(.15, .95, sin(t * (.9 + s.y) + i * 2.1)); else f *= .45 + .55 * sin(t * (.5 + s.y) + i); vc = vec4(C.rgb, max(f, 0.) * G.w); gl_Position = P * vec4(v + (X * q.x + Y * q.y) * z, 1.); }
//@ motef
in vec2 q; in vec4 vc; layout(location = 0) out vec4 o; void main() { float r = length(q); if (r > 1.) discard; o = vec4(vc.rgb * (pow(1. - r, 2.) * 1.2 + smoothstep(.34, .1, r)) * vc.a, 1.); }
