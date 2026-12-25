// The computer version: sky, clouds, haze and lawns of every stage (see common/pc3.c)
typedef struct { float top[3], low[3], sun[3], el, haze, start, cloud; } Sky;
//                           overhead               at the horizon         the sun's light        how high, haze, from, clouds
static const Sky DAYS[7] = { { { .070f, .270f, .800f }, { .520f, .740f, .950f }, { 1.00f, .86f, .62f }, 46, 0, 300, .47f },      /* through the windows of the house */
    { { .070f, .270f, .800f }, { .520f, .740f, .950f }, { 1.00f, .86f, .62f }, 46, .0085f, 34, .50f },
    { { .130f, .170f, .500f }, { .74f, .295f, .180f }, { 1.40f, .58f, .22f }, 10, .0058f, 36, .56f },
    { { .055f, .290f, .800f }, { .500f, .790f, .930f }, { 1.00f, .88f, .66f }, 48, .0060f, 38, .48f },
    { { 0 } }, { { .110f, .300f, .740f }, { .660f, .800f, .960f }, { .95f, .84f, .70f }, 34, .0052f, 38, .56f }, { { 0 } } }, NIGHTS = { { .0035f, .0065f, .026f }, { .020f, .036f, .090f }, { .02f, .02f, .04f }, -14, .0070f, 34, .42f };
static void skies(int t, float hx, float hy) {      // hx, hy: where Shaggy is; the grass gives way to him
    Air *a = &e_air; memset(a, 0, sizeof *a); a->place = t * 2 + night + 1; if (t == 4 || t == 6) return; const Sky *s = night ? &NIGHTS : DAYS + t; float el = (night ? 40 : s->el) * .0174533f;
    a->on = t ? 1 : .4f; a->sun[0] = -.624f * cosf(el); a->sun[1] = sinf(el); a->sun[2] = .781f * cosf(el); if (t == 2 && !night) a->sun[0] = .36f * cosf(el), a->sun[2] = -.93f * cosf(el);      /* in the evening it stands low before us */
    a->night = night; for (int i = 0; i < 3; i++) a->top[i] = s->top[i], a->low[i] = s->low[i], a->sunc[i] = s->sun[i]; a->haze = t ? s->haze : 0; a->start = s->start; a->cloud = night ? .33f : s->cloud; a->dark = night ? .26f : .46f; a->disc = !night; a->wx = .0034f; a->wz = .0016f;
    a->moon = night; a->moond[0] = .34f; a->moond[1] = .27f; a->moond[2] = -.90f; a->aurora = t == 5 && night; a->hero[0] = hx; a->hero[1] = hy; a->push = 1; a->tall = 2.3f; a->motes = t == 1 ? 1 : t == 2 ? .6f : t == 3 ? .5f : 0;
}
static const int NOLIGHT[3] = { -1, -1, -1 };      // turf_: which of the far materials is lawn
static void lawn_new(Tuft **T, int *n, int *cap, float x, float y, float z, u32 *r) { if (*n == *cap) *cap = *cap ? *cap * 2 : 4096, *T = realloc(*T, *cap * sizeof **T); Tuft *t = *T + (*n)++; *r = *r * 1664525u + 1013904223u; t->x = x; t->y = y; t->z = z; t->lu = t->lv = 0; t->yaw = *r >> 24; t->h = 70 + (*r >> 12 & 63); t->kind = (*r >> 8 & 31) ? 0 : 5; t->tint = *r >> 16; }
static void turf(void) {      // blades on all the ground he can stand on
    e_sow(0, 0, 0, 0); if (theme != 1 || stage == BOSS) return; Tuft *T = 0; int n = 0, cap = 0; u32 r = 4711; float D = FR - BK;
    #define R1 ((r = r * 1664525u + 1013904223u) >> 8) * (1.f / 16777216)
    for (int x = MAX(0, lo_ - 24); x < MIN(width, hi_ + 24); x++) for (int y = 1; y < ROWS; y++) if (G_(x, y) && !G_(x, y - 1) && !Q_(x, y - 1)) for (int k = 0; k < (int)(D * 7); k++) { float zz = BK + D * (k + R1) / (int)(D * 7), xx = x + R1; if (zz > FR - .05f) zz = FR - .05f; lawn_new(&T, &n, &cap, xx, 16 - y, zz, &r); }
    e_sow(0, T, 0, n); free(T);
}
static void overhead(float x, float y) {      // the sky over the map: one sees it by the shadows of its clouds and in the water
    theme = 1; night = 0; skies(1, x, -9); e_air.haze = 0; e_air.start = 999; e_air.dark = .40f; e_air.tall = 0; e_air.motes = 0; e_air.push = 0; e_air.hero[2] = y;
}
static void meadow_(void) {      // the lawn he runs over while something loads: 64 blocks that join on to themselves
    Tuft *T = 0; int n = 0, cap = 0; u32 r = 977; for (int i = 0; i < 64 * 12 * 6; i++) { float x = 64 * R1, z = -6.5f + 11.7f * R1; lawn_new(&T, &n, &cap, x, 0, z, &r); } e_sow(2, T, 0, n); free(T);
}
static void lawns(float ox, float oy, float oz, int k0, int k1) {      // that of the country behind
    if (f3.t < 0 || turf_ < 0) return; lights(0); for (int k = k0; k <= k1; k++) e_lawn(1, f3.light, turf_, 1, 1, 1, 1.25f, ox + k * FPER, oy, oz);
}
