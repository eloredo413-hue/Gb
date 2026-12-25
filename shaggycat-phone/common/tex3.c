// Pictures of the modern version. Formats 6: ETC2 with clearness, 7: slopes (EAC, two channels), 8: JPEG, with the clearness as a second, grey JPEG; the number in the header's last place is the roughness (low byte, 0..255) and how much light goes through (high byte)
#include <GLES3/gl3.h>
#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_JPEG
#define STBI_NO_STDIO
#include "stb_image.h"
static void wrap_(const Tx *t, int lv) { glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, lv ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, t->rep & 1 ? GL_REPEAT : GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, t->rep & 2 ? GL_REPEAT : GL_CLAMP_TO_EDGE); if (lv) glTexParameterf(GL_TEXTURE_2D, 0x84FE /* seen at a flat angle */, 4.f); glGetError(); }
#ifdef DELUXE
// The graphics levels also say how large a picture may be: all of them in full size need more than a gigabyte in the graphics chip, and small ones give up then
extern int e_glevel; static int cap_(int slope) { static const short C[4] = { 512, 1024, 2048, 8192 }; return C[e_glevel] >> (slope && e_glevel < 2); }
static void smaller(u8 *o, int *w, int *h, int ch, int cap) {
    while (MAX(*w, *h) > cap && !(*w & 1) && !(*h & 1)) { int W = *w, X = W / 2, Y = *h / 2; for (int y = 0; y < Y; y++) for (int x = 0; x < X; x++) { const u8 *a = o + ((size_t)y * 2 * W + x * 2) * ch, *b = a + (size_t)W * ch; u8 *q = o + ((size_t)y * X + x) * ch; for (int c = 0; c < ch; c++) q[c] = (a[c] + a[c + ch] + b[c] + b[c + ch] + 2) >> 2; } *w = X; *h = Y; }
}
#else
#define cap_(slope) 0
#define smaller(o, w, h, ch, cap) (void)(cap)
#endif
// a photograph is unpacked beside the show; o: its dots, three or four bytes each
typedef struct { const u8 *s; int n, m; u8 *o; int w, k, ch, cap; } Jp; static void unpack1(Jp *j);
static void unpack(void *p) { Jp *j = p; unpack1(j); if (j->o && j->cap) smaller(j->o, &j->w, &j->k, j->ch, j->cap); }
static void unpack1(Jp *j) {
    int c, aw = 0, ah = 0; u8 *q = stbi_load_from_memory(j->s, j->n, &j->w, &j->k, &c, 3), *a = q && j->m > 0 ? stbi_load_from_memory(j->s + j->n, j->m, &aw, &ah, &c, 1) : 0; j->ch = 3; j->o = q; if (!a) return;
    if (aw == j->w && ah == j->k) { size_t n = (size_t)aw * ah; u8 *o = malloc(n * 4); if (o) { for (size_t i = 0; i < n; i++) o[i * 4] = q[i * 3], o[i * 4 + 1] = q[i * 3 + 1], o[i * 4 + 2] = q[i * 3 + 2], o[i * 4 + 3] = a[i]; stbi_image_free(q); j->o = o; j->ch = 4; } } stbi_image_free(a);
}
static void slopes(Tx *t) { char n[32]; snprintf(n, sizeof n, "%s", t->name); char *d = strrchr(n, '.'); if (!d || strcmp(d, ".tx")) return; strcpy(d, ".nx"); int z; u8 *b = file_(n, &z); if (!b) return; u16 *h = (u16 *)b; int W = h[2], H = h[3], lv = h[5]; u8 *s = b + 16; Jp j = { s + 4, h[4] == 8 ? *(int *)s : 0, 0, 0, 0, 0, 0, cap_(1) }; if (h[4] == 8) aside(unpack, &j); glGenTextures(1, &t->nrm); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->nrm); if (h[4] == 8) { glPixelStorei(GL_UNPACK_ALIGNMENT, 1); u8 *q = j.o; if (q) { glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, j.w, j.k, 0, GL_RGB, GL_UNSIGNED_BYTE, q); glGenerateMipmap(GL_TEXTURE_2D); stbi_image_free(q); } wrap_(t, q != 0); e_texbytes += z; free(b); return; } for (int l = 0; l <= lv; l++) { int w = MAX(1, W >> l), k = MAX(1, H >> l), m = ((w + 3) / 4) * ((k + 3) / 4) * 16; glCompressedTexImage2D(GL_TEXTURE_2D, l, GL_COMPRESSED_RG11_EAC, w, k, 0, m, s); s += m; } wrap_(t, lv); e_texbytes += z; free(b); }
static void more_(Tx *t, u16 *h, u8 *b, int z) { (void)b; (void)z; t->rough = h[7] ? (h[7] & 255) / 255.f : .8f; t->thru = (h[7] >> 8) / 255.f; slopes(t); }
static void texnew(Tx *t, u8 *b, int z) {
    u16 *h = (u16 *)b; int f = h[4], lv = h[5], W = h[2], H = h[3]; u8 *s = b + 16; glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    if (f == 8) {      // rows from below, as in all the files
        int n0 = *(int *)s; Jp j = { s + 4, n0, z - 20 - n0, 0, 0, 0, 0, cap_(0) }; aside(unpack, &j); if (!j.o) { SAY("%s: no picture\n", t->name); return; }
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1); glGenTextures(1, &t->t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->t); glTexImage2D(GL_TEXTURE_2D, 0, j.ch == 4 ? GL_RGBA8 : GL_RGB8, j.w, j.k, 0, j.ch == 4 ? GL_RGBA : GL_RGB, GL_UNSIGNED_BYTE, j.o); if (lv) glGenerateMipmap(GL_TEXTURE_2D); wrap_(t, lv); stbi_image_free(j.o);
    } else { glGenTextures(1, &t->t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->t); for (int l = 0; l <= lv; l++) { int w = MAX(1, W >> l), k = MAX(1, H >> l), m = ((w + 3) / 4) * ((k + 3) / 4) * 16; glCompressedTexImage2D(GL_TEXTURE_2D, l, GL_COMPRESSED_RGBA8_ETC2_EAC, w, k, 0, m, s); s += m; } wrap_(t, lv); }
    more_(t, h, b, z);
}
