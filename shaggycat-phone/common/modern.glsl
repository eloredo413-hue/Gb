//@ all
precision highp float; precision highp int; precision highp sampler2DShadow; precision highp sampler3D; precision mediump sampler2DArray;
vec3 lin(vec3 c) { return c * (c * (c * .305306 + .682171) + .012523); }
float sq(float x) { return x * x; }
//@ vs
layout(location = 0) in vec3 p; layout(location = 1) in vec2 t;
#ifdef MODEL
layout(location = 2) in vec4 n; layout(location = 3) in vec4 b; layout(location = 4) in vec4 cmb; uniform vec4 B[81]; uniform vec4 fur; flat out float cls; out vec3 bp, bn; out float fl; flat out float lay;
#else
layout(location = 2) in vec2 l; layout(location = 3) in vec4 c; uniform vec3 O, C; uniform vec4 U; out vec4 vc; out vec2 vl;
#endif
uniform mat4 P; uniform vec4 S[3]; uniform float time; out vec2 vt; out vec3 vn, va; out vec3 vs; out float ao;
void main() {
#ifdef MODEL
    int i = int(b.x + .5), j = int(b.y + .5); float w = b.z / 255.; cls = floor(b.w / 16. + .01); fl = (b.w - cls * 16.) / 15.; vec3 q3 = p; lay = 0.;
#ifdef FUR
    lay = (float(gl_InstanceID) + 1.) / fur.y; vec3 lie = cmb.xyz; lie -= n.xyz * dot(lie, n.xyz); q3 += (n.xyz * (1. - .45 * cmb.w * lay) + lie * lay * cmb.w * 1.15) * (fl * fur.x * lay); if (fl < .03 || abs(cls - 1.) > .5) q3 = p - n.xyz * .02;
#endif
    vec4 q = vec4(q3, 1.); vec3 a = vec3(dot(B[i], q), dot(B[i + 1], q), dot(B[i + 2], q)) * w + vec3(dot(B[j], q), dot(B[j + 1], q), dot(B[j + 2], q)) * (1. - w);
    if (cls > 6.5 && cls < 7.5) a.xz += vec2(.017, .011) * min(p.y, 2.5) * (sin(time * 1.3 + p.y * 1.1 + p.x * 1.7) + .5 * sin(time * 2.9 + p.x * 4.1 + p.z * 3.3));
    vn = normalize(vec3(dot(B[i].xyz, n.xyz), dot(B[i + 1].xyz, n.xyz), dot(B[i + 2].xyz, n.xyz)) * w + vec3(dot(B[j].xyz, n.xyz), dot(B[j + 1].xyz, n.xyz), dot(B[j + 2].xyz, n.xyz)) * (1. - w)); vt = t; ao = max(n.w, 0.); bp = p; bn = n.xyz;
#else
    vec3 a = p * C + O;
#ifdef SWAY
    { float h = (1. - c.a) * 1.02, d = length(a.xz), w = sin(time * 1.6 + p.x * .7 + p.z * .5) + .45 * sin(time * 3.3 + p.x * 2.3 - p.z * 1.7); a.y -= h * smoothstep(19., 29., d); a.xz += vec2(.13, .07) * w * h; }
#endif
#ifdef WATER
    if (l.y > .5) a.y += (sin(t.x * 5. + time * 1.3) + sin(t.y * 7. - time * 1.1 + t.x * 2.)) * .025 * clamp(l.x, 0., 1.);
#endif
    vt = t + U.xy; vl = l + U.zw; vc = c; ao = 1.; vn = vec3(0., 1., 0.);
#endif
    va = a; vec4 h = vec4(a, 1.); vs = vec3(dot(S[0], h), dot(S[1], h), dot(S[2], h));
#ifdef THROW
    gl_Position = vec4(vs.xy, vs.z * 2. - 1., 1.);
#else
    gl_Position = P * h; vs = vec3(vs.xy * .5 + .5, vs.z);
#endif
}
//@ fs
layout(location = 0) out vec4 o_;
in vec2 vt; in vec3 vn, va, vs; in float ao;
#ifdef MODEL
flat in float cls; in vec3 bp, bn; in float fl; flat in float lay; uniform vec4 fur;
#else
in vec4 vc; in vec2 vl;
#endif
uniform sampler2D s0, s1, s2, s4; uniform sampler2DShadow sh; uniform sampler3D s5; uniform sampler2DArray s6;
uniform vec4 T, sky, fog, mat_; uniform vec3 sun, sunc, fil, filc, gnd, fogc; uniform vec4 lp[8]; uniform vec3 lc[8]; uniform int nl; uniform float dark, gloss, time, dusk;
#ifdef THROW
void main() {
#ifdef CUT
    float a = texture(s0, vt).a;
#ifdef ALPHA
    a = texture(s1, vt).g;
#endif
    if (a < .42) discard;
#endif
    o_ = vec4(1.); }
#else
float shade(vec3 N) {
#ifdef SHADOW
    vec2 k = abs(vs.xy - .5); float e = clamp((.5 - max(k.x, k.y)) * 16., 0., 1.); if (e <= 0.) return 1.; float z = vs.z - .0011 - .0022 * (1. - max(dot(N, sun), 0.)); float r = 6.2832 * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))), s = 0.; mat2 m = mat2(cos(r), sin(r), -sin(r), cos(r)) * 1.7 / 2048.;
    const vec2 D[7] = vec2[7](vec2(0., 0.), vec2(.72, .24), vec2(-.32, .79), vec2(-.68, -.44), vec2(.26, -.88), vec2(1.32, -.55), vec2(-1.28, .62)); for (int i = 0; i < 7; i++) s += texture(sh, vec3(vs.xy + m * D[i], z)); return mix(1., s / 7., e * dark);
#else
    return 1.;
#endif
}
// rough, how metallic, how strongly it mirrors, how strong the fine surface is; which fine surface, how large it is, how much light goes through, sheen
#ifdef MODEL
const vec4 M1[16] = vec4[16](vec4(.42, 0., 1., .35), vec4(.90, 0., .10, .0), vec4(.24, 0., 1.2, .6), vec4(.58, 0., .8, 1.), vec4(.86, 0., .6, 1.), vec4(.36, 1., 1., .5), vec4(.95, 0., .4, 1.), vec4(.55, 0., .8, .8), vec4(.07, 0., 1.3, 0.), vec4(.26, .72, 1., .4), vec4(.62, 0., .8, .8), vec4(.50, 0., .8, .4), vec4(.16, 0., 1.2, .25), vec4(.40, 0., 1., .7), vec4(.5, 0., .5, 0.), vec4(.95, 0., .3, 1.3));
const vec4 M2[16] = vec4[16](vec4(0., .55, 0., 0.), vec4(0., .5, .3, 0.), vec4(1., 1.1, .25, 0.), vec4(2., .45, 0., 0.), vec4(3., .45, 0., 0.), vec4(4., .5, 0., 0.), vec4(5., 1.5, .1, .7), vec4(6., .9, .55, .1), vec4(0., .4, .3, 0.), vec4(4., .5, 0., 0.), vec4(3., 1., .35, 0.), vec4(1., 1.4, .35, .1), vec4(0., .5, .1, 0.), vec4(1., .8, .45, 0.), vec4(0., 1., 0., 0.), vec4(7., .9, .2, .8));
#endif
vec3 env(vec3 d, float r) { float k = smoothstep(-.35 - r * .6, .35 + r * .6, d.y); vec3 c = mix(gnd, sky.rgb, k); float w = smoothstep(.93 - r * .5, .985, dot(d, normalize(sun + vec3(-.5, .15, .35)))); return c * (1. + .5 * exp(-8. * d.y * d.y) * (1. - r)) + sunc * w * .22 * (1. - r) * (1. - r); }
void lit(vec3 L, vec3 I, vec3 N, vec3 V, float r, float wrap, out vec3 di, out vec3 sp, vec3 f0) { float d = dot(N, L), nv = max(dot(N, V), 1e-3), nl_ = clamp(d, 0., 1.); di = I * clamp((d + wrap) / sq(1. + wrap), 0., 1.); vec3 H = normalize(L + V); float a = max(r * r, .004), nh = max(dot(N, H), 0.), a2 = a * a, D = a2 / max(sq(nh * nh * (a2 - 1.) + 1.), 1e-7), k = a * .5, G = .25 / ((nl_ * (1. - k) + k) * (nv * (1. - k) + k)); vec3 F = f0 + (1. - f0) * pow(1. - max(dot(V, H), 0.), 5.); sp = I * nl_ * min(D * G, 60.) * F; }
mat3 frame(vec3 N, vec3 a, vec2 u) { vec3 A = dFdx(a), B = dFdy(a); vec2 p = dFdx(u), q = dFdy(u); vec3 x = cross(B, N), y = cross(N, A), t = x * p.x + y * q.x, b = x * p.y + y * q.y; float m = inversesqrt(max(max(dot(t, t), dot(b, b)), 1e-20)); return mat3(t * m, b * m, N); }
vec3 fogged(vec3 c) {
#ifdef FOG
    c = mix(c, fogc, clamp((length(va) - fog.x) * fog.y, 0., 1.) * fog.z);
#endif
    return c; }
void main() {
#ifdef WAVE
    vec2 u = vt + vec2(sin(vt.y * 9. + time), cos(vt.x * 7. + time * 1.3)) * .012;
#else
    vec2 u = vt;
#endif
#ifdef TEX
    vec4 c = texture(s0, u);
#ifdef ALPHA
    c.a = texture(s1, u).g;
#endif
#else
    vec4 c = vec4(1.);
#endif
#ifdef CUT
#ifdef MODEL
    if (c.a < .42) discard;
#else
    { float w = max(fwidth(c.a), .02); c.a = clamp((c.a - .42) / w + .5, 0., 1.); if (c.a < .02) discard; }
#endif
#endif
    vec3 V = -normalize(va);
#ifdef FLAT
#ifdef GLOW
    c *= vc * vec4(mix(T.rgb * .55, vec3(1.25), c.a), 1.); o_ = vec4(fogged(lin(c.rgb) * mat_.x), 1.);
#else
    c *= vc * T; o_ = vec4(fogged(lin(c.rgb) * mat_.x * (1. + mat_.w * smoothstep(.80, .97, c.r) * smoothstep(.02, .12, c.r - c.b))), c.a);      // mat_.w: lit windows
#endif
#elif defined(WATER)
    // the skin of water: small waves run over it, it mirrors the sky at a flat angle and shows its own depth from above; vl: how deep it is there (blocks), and whether that is known
    float dep = vl.x, shore = step(.5, vl.y); vec2 q = vt * mix(3., 1.1, shore); vec3 w1 = texture(s6, vec3(q + time * vec2(.031, .017), 1.)).xyz, w2 = texture(s6, vec3(q * 1.9 - time * vec2(.023, .041), 1.)).xyz, w3 = texture(s6, vec3(q * .31 + time * vec2(-.011, .013), 1.)).xyz; vec2 e = (w1.xy + w2.xy - 1.) * .75 + (w3.xy - .5) * .8 * shore; vec3 G = normalize(cross(dFdx(va), dFdy(va))); if (dot(G, V) < 0.) G = -G; vec3 N = normalize(G + vec3(e.x, 0., e.y)); float f = .03 + .97 * pow(1. - max(dot(N, V), 0.), 5.);
    c = vc * T; vec3 b = lin(c.rgb), d, s; float a = shade(G); lit(sun, sunc * a, N, V, .10, .4, d, s, vec3(.03)); a = mix(.72, 1., a); d = max(d, sunc * max(sun.y, .4) * .55); s = max(s - .35, 0.) * .8;      // the sun glitters on the crests; it does not lie on the whole water like milk
    vec3 mir = env(reflect(-V, N), .1) * f * 1.4 + s * .8, o;
    if (shore > .5) {
        float k = 1. - exp(-max(dep, 0.) * 1.5), cw = 1. - abs(w1.z + w2.z - 1.) * 5.; b = mix(b * vec3(1.25, 1.3, 1.2), b, k); o = b * (sky.rgb * .8 + d * .5 + .10) + b * sunc * a * pow(max(cw, 0.), 3.) * .5 * exp(-max(dep, 0.) * .8);
        float n = w1.z * .5 + w3.z * .5, wa = .10 * sin(time * 1.1 + vt.x * 5. + vt.y * 4.), by = max(dep, (vl.y - 1.) * .42), fo = smoothstep(.34, .06, by + wa + (n - .5) * .55), l2 = by - .62 - .16 * sin(time * .7 + vt.x * 3.), ring = exp(-l2 * l2 * 160.) * smoothstep(.42, .62, n) * .6; fo = clamp(fo * smoothstep(.22, .55, n + fo * .35) + ring, 0., 1.) * step(-.9, dep);
        float al2 = mix(.30, .93, k); al2 = max(al2 * c.a / .92, fo * .92); o = mix(o, (sky.rgb * .9 + sunc * a * .55) * .85, fo * .9); float A = clamp(al2 + (1. - al2) * f * 1.3, 0., 1.); o = (o * al2 + mir * (1. - fo * .7)) / max(A, .05); c.a = A;
    } else o = b * (sky.rgb * .8 + d * .5 + .12) + mir;
    for (int i = 0; i < nl; i++) { vec3 D = lp[i].xyz - va; float r2 = dot(D, D); vec3 x, y; lit(normalize(D), lc[i] * sq(max(0., 1. - r2 * lp[i].w)), N, V, .14, .3, x, y, vec3(.03)); o += b * x * .5 + y; } o_ = vec4(fogged(o), c.a);
#else
    float rough, metal = 0., spec = 1., thru = 0., sheen = 0., open = ao; vec3 N, al;
#ifdef MODEL
    al = lin(c.rgb * T.rgb); int k = int(cls + .5); float lampy = 0., fq = fl; if (k == 14) { if (fl > .75) lampy = mix(1.25, 3.2, dusk); else if (dusk > .5) { al = vec3(1., .60, .24) * (.50 + .75 * dot(al, vec3(.33))); lampy = 2.4; } else { k = 8; fq = 1.; } }      // lamps shine by themselves, windows when it is dark
    vec4 m1 = M1[k], m2 = M2[k]; N = normalize(vn); vec3 Ng = N; rough = m1.x; metal = m1.y; spec = m1.z; thru = m2.z; sheen = m2.w; if (k == 8) { float w = smoothstep(.55, .95, fq); rough = mix(.8, rough, w); spec *= w; al *= mix(.55, 1., w); }
#ifdef TWO
    if (k == 7) { vec2 px = fwidth(u) * vec2(textureSize(s0, 0)); float far = smoothstep(2., 7., max(px.x, px.y)), g = dot(al, vec3(.3, .6, .1)); al = max(mix(al, (vec3(g) + (al - g) * 1.4) * 1.32, far), 0.); }      // small leaves blend into grey: from afar a crown keeps its own colour
    if (!gl_FrontFacing && k != 7) N = -N;      // leaves are lit as if the whole crown were round
#endif
#ifdef NRM
    { vec2 e = texture(s4, u).rg * 2. - 1.; N = normalize(frame(N, va, u) * vec3(e * 1.0, sqrt(max(0., 1. - dot(e, e))))); }
#endif
#ifndef FUR
    if (m1.w > 0.) { vec3 w = pow(abs(bn), vec3(4.)); w /= w.x + w.y + w.z; vec3 q = bp * m2.y; vec4 x = texture(s6, vec3(q.zy, m2.x)), y = texture(s6, vec3(q.xz, m2.x)), z = texture(s6, vec3(q.xy, m2.x)); vec4 d = x * w.x + y * w.y + z * w.z; vec3 g = vec3(0., x.y - .5, x.x - .5) * w.x + vec3(y.x - .5, 0., y.y - .5) * w.y + vec3(z.x - .5, z.y - .5, 0.) * w.z; N = normalize(N + g * 1.5 * m1.w); al *= 1. + (d.z - .5) * .8 * m1.w; rough = clamp(rough + (d.w - .5) * .5 * m1.w, .05, 1.); open *= 1. - (.5 - min(d.z, .5)) * .6 * m1.w; }
#endif
    if (lampy > 0.) { o_ = vec4(fogged(al * lampy), T.a); return; }
#ifdef FUR
    // hairs: each one stands over a cell of the noise; it gets thinner towards its tip
    vec3 cell = bp * fur.z; float r = texture(s5, cell).r, r2 = texture(s5, cell * .37 + .3).r, th = lay * lay * .72 + .16 + (1. - fl) * .15 - r2 * .14, cov = clamp((r - th) / max(fwidth(r), .06) + .5, 0., 1.); if (fl < .03 || cov < .02) discard;
    vec3 lie = vec3(0., -.42, -.62); vec3 H = normalize(N + (N * dot(N, V) - V) * -.0 + normalize(Ng + vec3(.0, -.35, .0)) * .4); open *= mix(.42, 1.12, lay); al *= .72 + .75 * r2; c.a = cov;
#endif
#else
    al = lin(c.rgb * T.rgb) * vc.rgb; N = normalize(cross(dFdx(va), dFdy(va))); if (dot(N, V) < 0.) N = -N; vec3 Ng = N; rough = mat_.y; spec = 1.; thru = mat_.z; open = 1.; if (thru > .42) { N = normalize(N * .55 + vec3(0., 1., .15)); Ng = N; spec = .45; }      // blades of grass
#ifdef NRM
    { vec2 e = texture(s4, u).rg * 2. - 1.; N = normalize(frame(N, va, u) * vec3(e, sqrt(max(0., 1. - dot(e, e))))); }
#endif
#endif
    float q = shade(Ng);
#ifdef LIGHT
    vec4 pg = texture(s2, vl); q *= pg.a;      // the light of what stands still: from the sky and all around in three colours, and how much of the sun arrives
#endif
    float nv = max(dot(N, V), 0.); vec3 f0 = mix(vec3(.04 * spec), al, metal), body = al * (1. - metal), R = reflect(-V, N), d, s; vec3 o;
#ifdef LIGHT
    vec3 am = sky.rgb * lin(pg.rgb) * 4. * max(.2, 1. + .7 * (N.y - Ng.y) + .35 * dot(N - Ng, V)); open = min(1., lin(pg.rgb).g * 4.);
#else
    vec3 am = mix(gnd, sky.rgb, N.y * .5 + .5) * open;
#endif
    lit(sun, sunc, N, V, rough, .12 + thru * .4, d, s, f0); float mo = mix(open, 1., .5); d *= q * mo; s *= q;
#ifdef FUR
    { vec3 A = normalize(N * .8 + vec3(0., -.5, 0.) + (texture(s5, cell * .5).r - .5) * vec3(.5)); float tl = dot(A, sun), tv = dot(A, V), sl = sqrt(max(0., 1. - tl * tl)), sv = sqrt(max(0., 1. - tv * tv)), x = max(0., sl * sv - tl * tv); vec3 sc = mix(vec3(dot(sunc, vec3(.33))), sunc, .35); float li = clamp(dot(Ng, sun) * .8 + .35, 0., 1.) * q; d = sc * li * (.45 + .55 * sl) * mo; s = sc * vec3(.92, .97, 1.06) * li * (pow(x, 26.) * .055 + pow(x, 7.) * .10 * (al + .035)) * (.4 + .9 * r2) * lay; float back = pow(1. - max(dot(Ng, V), 0.), 3.); s += (sky.rgb * .55 + sunc * .10 * q) * back * lay * (al * 1.2 + .045); }
#endif
    o = body * (am + d) + s + body * filc * max(0., dot(fil, N)) * open;
#ifndef FUR
    vec2 ab; { vec4 z = rough * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04); float a = min(z.x * z.x, exp2(-9.28 * nv)) * z.x + z.y; ab = vec2(-1.04, 1.04) * a + z.zw; } o += env(R, rough) * (f0 * ab.x + ab.y * spec) * open * (.35 + .65 * q) * (metal > .9 ? 1.5 : metal > .5 ? 2.1 : 1.);
    if (thru > 0.) o += body * sunc * max(0., dot(-sun, V)) * .0 + body * sunc * thru * .35 * clamp(.5 - dot(N, sun) * .5, 0., 1.) * q; if (sheen > 0.) o += (al + .04) * sheen * pow(1. - nv, 3.) * (sky.rgb + sunc * .3 * q);
#endif
    o += sky.rgb * sky.w * sq(sq(1. - nv)) * open * (al + .06);
#ifdef MODEL
    { float f = floor(gloss); if (f > 0.) o += sq(1. - nv) * f * .06 * (N.y * .4 + .6) * sunc; }
#endif
    for (int i = 0; i < nl; i++) { vec3 D = lp[i].xyz - va; float r2 = dot(D, D), f = sq(max(0., 1. - r2 * lp[i].w)) / (1. + r2 * .35); if (f <= 0.) continue; vec3 x, y; lit(normalize(D), lc[i] * f, N, V, max(rough, .2), .25, x, y, f0);
#ifdef FUR
        y *= .16;      // hairs scatter the glint of a lamp
#endif
        o += (body * x * open + y); }
#ifdef GLOW
    { vec3 w = lin(c.rgb); o = o * (1. - c.a * .8) + w * c.a * 1.7; } c.a = 1.;
#endif
    o_ = vec4(fogged(o), c.a * T.a);
#ifdef PINK
    if (!gl_FrontFacing) o_ = vec4(4., 0., 4., 1.);
#endif
#endif
}
#endif
//@ quad
layout(location = 0) in vec3 p; out vec2 u; void main() { u = p.xy * .5 + .5; gl_Position = vec4(p.xy, 0., 1.); }
//@ down
in vec2 u; layout(location = 0) out vec4 o; uniform sampler2D s0; uniform vec4 T; void main() { vec2 d = T.xy; vec3 c = texture(s0, u).rgb * 4.; c += texture(s0, u - d).rgb + texture(s0, u + d).rgb + texture(s0, u + vec2(d.x, -d.y)).rgb + texture(s0, u - vec2(d.x, -d.y)).rgb; c *= .125; if (T.z > 0.) { float l = max(c.r, max(c.g, c.b)); c *= max(0., l - T.z) / max(l, 1e-4); c = min(c, vec3(12.)); } o = vec4(c, 1.); }
//@ up
in vec2 u; layout(location = 0) out vec4 o; uniform sampler2D s0; uniform vec4 T; void main() { vec2 d = T.xy; vec3 c = texture(s0, u + vec2(-d.x * 2., 0.)).rgb + texture(s0, u + vec2(d.x * 2., 0.)).rgb + texture(s0, u + vec2(0., d.y * 2.)).rgb + texture(s0, u - vec2(0., d.y * 2.)).rgb + (texture(s0, u + d).rgb + texture(s0, u - d).rgb + texture(s0, u + vec2(d.x, -d.y)).rgb + texture(s0, u - vec2(d.x, -d.y)).rgb) * 2.; o = vec4(c / 12. * T.z, 1.); }
//@ rays
in vec2 u; layout(location = 0) out vec4 o; uniform sampler2D s0; uniform vec4 T, G; uniform vec3 C;
float h1(float x) { return fract(sin(x * 91.3458) * 47453.5453); }
float n1(float x) { float i = floor(x), f = x - i; f = f * f * (3. - 2. * f); return mix(h1(i), h1(i + 1.), f); }
void main() {
    vec2 v = (u - T.xy) * vec2(T.z, 1.); float r = length(v), a = atan(v.x, -v.y), q = a * 7. + T.w, t = G.w;
    float b = n1(q + t * .05) * .55 + n1(q * 2.7 - t * .07 + 9.) * .30 + n1(q * 6.1 + t * .11 + 31.) * .15; b = smoothstep(.36, .74, b);
    float k = 0., w = 0., j = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
    for (int i = 0; i < 14; i++) { float x = (float(i) + j) / 14., e = 1. - x * .6; vec2 p = mix(u, T.xy, x * .92); k += smoothstep(.22, .85, dot(texture(s0, clamp(p, .002, .998)).rgb, vec3(.3, .55, .15))) * e; w += e; }
    float fade = smoothstep(G.z, G.z * .12, r), s = fade * mix(1., k / w, G.y) * (.16 + .84 * b) + exp(-r * 4.2) * .45; o = vec4(C * s * G.x * (.45 + .55 * smoothstep(.0, .24, u.y)), 1.);
}
//@ film
in vec2 u; layout(location = 0) out vec4 o; uniform sampler2D s0, s1, s2; uniform vec4 T, G;
vec3 tone(vec3 c) { const float a = .86; float p = max(c.r, max(c.g, c.b)); if (p < a) return c; float d = 1. - a, n = 1. - d * d / (p + d - a); c *= n / p; float g = 1. - 1. / (.12 * (p - n) + 1.); return mix(c, vec3(n), g); }
void main() { vec3 c = texture(s0, u).rgb; vec2 d = T.xy; vec3 b = texture(s0, u + vec2(d.x, 0.)).rgb + texture(s0, u - vec2(d.x, 0.)).rgb + texture(s0, u + vec2(0., d.y)).rgb + texture(s0, u - vec2(0., d.y)).rgb; c = max(c + clamp((c - b * .25) * .22, -.06, .06), 0.); c += texture(s1, u).rgb * T.z; { vec3 ry = texture(s2, u).rgb; c = c * (1. - min(.3, ry.g * .3)) + ry; } vec2 q = u - .5; c *= 1. - dot(q, q) * T.w; float l = dot(c, vec3(.2126, .7152, .0722)); c = max(mix(vec3(l), c, G.x), 0.); c = tone(c * G.y);
    c = mix(c * 12.92, 1.055 * pow(max(c, 1e-6), vec3(1. / 2.4)) - .055, step(.0031308, c)); c = mix(c, c * c * (3. - 2. * c), G.z); c += (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255.; o = vec4(c, 1.); }
//@ flatfs
in vec2 vt; in vec4 vc; layout(location = 0) out vec4 o; uniform sampler2D s0, s1; void main() {
#ifdef TEX
    vec4 c = texture(s0, vt);
#ifdef ALPHA
    c.a = texture(s1, vt).g;
#endif
    o = c * vc;
#else
    o = vc;
#endif
}
