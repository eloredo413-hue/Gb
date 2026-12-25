// The computer version: sky, clouds, haze and lawns of every place, by the time of day (see common/pc3.c)
typedef struct { float top[3], low[3], sun[3], el, haze, start, cloud, disc; } Sky;
//                           overhead               at the horizon         the sun's light        how high, haze, from, clouds, disc
static const Sky DAYS[6] = { { { 0 } }, { { .070f, .270f, .800f }, { .520f, .740f, .950f }, { 1.00f, .86f, .62f }, 46, .0068f, 16, .47f, 1 },      /* garden */
    { { .160f, .190f, .520f }, { 1.05f, .560f, .330f }, { 1.25f, .56f, .24f }, 15, .0072f, 18, .58f, 1 },      /* roofs: late afternoon */
    { { .055f, .290f, .800f }, { .500f, .790f, .930f }, { 1.00f, .88f, .66f }, 48, .0052f, 20, .45f, 1 },      /* harbor */
    { { 0 } }, { { .110f, .300f, .740f }, { .660f, .800f, .960f }, { .95f, .84f, .70f }, 34, .0078f, 16, .60f, 1 } };      /* snow */
static const Sky EVE = { { .110f, .130f, .400f }, { 1.02f, .430f, .250f }, { 1.30f, .46f, .18f }, 7, .0080f, 16, .58f, 1 }, NIGHTS = { { .0035f, .0065f, .026f }, { .020f, .036f, .090f }, { .02f, .02f, .04f }, -14, .0070f, 16, .42f, 0 };
static float lerp_(float a, float b, float k) { return a + (b - a) * k; }
static void weather(int nk, int wet, int run) {
    (void)run; Air *a = &e_air; memset(a, 0, sizeof *a); int t = tod % 5700; if (inside_ || wet || THEME == 0 || THEME == 4) return; Sky s = DAYS[THEME]; float eve = t < 2600 || t > 5700 ? 0 : t < 3240 ? (t - 2600) / 640.f : t < 3560 ? 1 : t < 5400 ? 1 : (5700 - t) / 300.f, n = nk / 32.f; n = n * n * (3 - 2 * n); eve = eve * eve * (3 - 2 * eve);
    float *q = (float *)&s; const float *e = (const float *)&EVE, *m = (const float *)&NIGHTS; float c0 = s.cloud, h0 = s.haze, st = s.start; for (int i = 0; i < (int)(sizeof s / 4); i++) q[i] = lerp_(lerp_(q[i], e[i], eve), m[i], n); s.cloud = lerp_(c0, c0 - .10f, n); s.haze = h0; s.start = st;
    a->on = 1; float az = .7733f, el = s.el * .0174533f; a->sun[0] = 1720 * cosf(el); a->sun[1] = 2462 * sinf(el); a->sun[2] = 1761 * cosf(el); (void)az; a->night = n; for (int i = 0; i < 3; i++) a->top[i] = s.top[i], a->low[i] = s.low[i], a->sunc[i] = s.sun[i]; a->haze = s.haze; a->start = s.start; a->cloud = s.cloud; a->dark = .52f * (1 - n * .5f); a->disc = CLAMP(1 - n * 1.4f, 0, 1); a->wx = .0034f; a->wz = .0016f; a->place = g_n + 1;
    a->moon = CLAMP(n * 1.6f - .5f, 0, 1); { float me = (18 + 30 * CLAMP((t - 3300) / 1200.f, 0, 1)) * .0174533f; a->moond[0] = -.62f * cosf(me); a->moond[1] = sinf(me); a->moond[2] = -.78f * cosf(me); } a->aurora = THEME == 5 ? CLAMP(n * 1.5f - .5f, 0, 1) : 0;
    a->hero[0] = g.x / 4096.f; a->hero[1] = g.y / 4096.f; a->hero[2] = g.z / 4096.f; a->push = 1; a->motes = THEME == 1 ? 1 : THEME == 2 ? .6f : THEME == 5 ? 0 : .5f;
}
static void lawns(void) {      // a meadow of real blades wherever the ground is a lawn
    if (belt.c == g_n && belt.gnd >= 0) { int l[3] = { belt.light, belt.light, belt.light }; lights(256); e_lawn(1, l, belt.gnd, 1, 1, 1, 1.15f, 0, 0, 0); }
    if (!nbeds) return; int gnd = -1; for (int i = 0; i < COURSE[g_n].nmat; i++) { const char *s = MATS[COURSE[g_n].mat[i]]; if (!strcmp(s, "m_grass.tx") || (gnd < 0 && !strcmp(s, "m_top1.tx")) || (gnd < 0 && !strcmp(s, "m_moss.tx"))) gnd = mat_[i]; } if (gnd < 0) return; lights(256);
    e_lawn(0, tlight, gnd, 1, 1, 1, THEME == 4 ? .7f : 1, 0, 0, 0);
}
static void rush(float s) {      // the lawn he runs over while a garden loads: 64 blocks that join on to themselves
    static int have; if (!have) { have = 1; int n = 0, cap = 64 * 330; Tuft *T = malloc(cap * sizeof *T); u32 r = 977;
        #define R1 ((r = r * 1664525u + 1013904223u) >> 8) * (1.f / 16777216)
        while (n < cap) { Tuft *t = T + n; float q = R1; t->x = 64 * R1; t->y = 0; t->z = 5.6f - 34 * q * (.45f + .55f * q); t->lu = t->lv = 0; r = r * 1664525u + 1013904223u; t->yaw = r >> 24; t->h = 70 + (r >> 12 & 63); t->kind = (r >> 8 & 31) ? 0 : 5; t->tint = r >> 16; n++; }
        #undef R1
        e_sow(2, T, 0, n); free(T); }
    static const int NO_[3] = { -1, -1, -1 }; for (int k = (int)floorf((s - 32) / 64); k * 64 < s + 32; k++) e_lawn(2, NO_, lgnd, 1, 1, 1, .72f, k * 64 - s, 0, 0);
}
