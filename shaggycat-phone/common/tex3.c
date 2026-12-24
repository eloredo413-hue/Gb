// Pictures of the modern version. Formats 6: ETC2 with clearness, 7: slopes (EAC, two channels), 8: JPEG, with the clearness as a second, grey JPEG; the number in the header's last place is the roughness (low byte, 0..255) and how much light goes through (high byte)
#include <GLES3/gl3.h>
#define STB_IMAGE_IMPLEMENTATION
#define STBI_ONLY_JPEG
#define STBI_NO_STDIO
#include "stb_image.h"
static void wrap_(const Tx *t, int lv) { glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, lv ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, t->rep & 1 ? GL_REPEAT : GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, t->rep & 2 ? GL_REPEAT : GL_CLAMP_TO_EDGE); if (lv) glTexParameterf(GL_TEXTURE_2D, 0x84FE /* seen at a flat angle */, 4.f); glGetError(); }
static void slopes(Tx *t) { char n[32]; snprintf(n, sizeof n, "%s", t->name); char *d = strrchr(n, '.'); if (!d || strcmp(d, ".tx")) return; strcpy(d, ".nx"); int z; u8 *b = p_asset(n, &z); if (!b) return; u16 *h = (u16 *)b; int W = h[2], H = h[3], lv = h[5]; u8 *s = b + 16; glGenTextures(1, &t->nrm); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->nrm); for (int l = 0; l <= lv; l++) { int w = MAX(1, W >> l), k = MAX(1, H >> l), m = ((w + 3) / 4) * ((k + 3) / 4) * 16; glCompressedTexImage2D(GL_TEXTURE_2D, l, GL_COMPRESSED_RG11_EAC, w, k, 0, m, s); s += m; } wrap_(t, lv); e_texbytes += z; free(b); }
static void more_(Tx *t, u16 *h, u8 *b, int z) { (void)b; (void)z; t->rough = h[7] ? (h[7] & 255) / 255.f : .8f; t->thru = (h[7] >> 8) / 255.f; slopes(t); }
static void texnew(Tx *t, u8 *b, int z) {
    u16 *h = (u16 *)b; int f = h[4], lv = h[5], W = h[2], H = h[3]; u8 *s = b + 16; glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    if (f == 8) {      // rows from below, as in all the files
        int n0 = *(int *)s, w, k, c; s += 4; u8 *q = stbi_load_from_memory(s, n0, &w, &k, &c, 3), *a = 0; int aw = 0, ah = 0; if (n0 + 20 < z) a = stbi_load_from_memory(s + n0, z - 20 - n0, &aw, &ah, &c, 1); if (!q) { SAY("%s: no picture\n", t->name); return; }
        glGenTextures(1, &t->t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->t); if (a && aw == w && ah == k) { u8 *o = malloc((size_t)w * k * 4); for (int i = 0; i < w * k; i++) o[i * 4] = q[i * 3], o[i * 4 + 1] = q[i * 3 + 1], o[i * 4 + 2] = q[i * 3 + 2], o[i * 4 + 3] = a[i]; glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, w, k, 0, GL_RGBA, GL_UNSIGNED_BYTE, o); free(o); } else glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB8, w, k, 0, GL_RGB, GL_UNSIGNED_BYTE, q); if (lv) glGenerateMipmap(GL_TEXTURE_2D); wrap_(t, lv); stbi_image_free(q); if (a) stbi_image_free(a);
    } else { glGenTextures(1, &t->t); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, t->t); for (int l = 0; l <= lv; l++) { int w = MAX(1, W >> l), k = MAX(1, H >> l), m = ((w + 3) / 4) * ((k + 3) / 4) * 16; glCompressedTexImage2D(GL_TEXTURE_2D, l, GL_COMPRESSED_RGBA8_ETC2_EAC, w, k, 0, m, s); s += m; } wrap_(t, lv); }
    more_(t, h, b, z);
}
