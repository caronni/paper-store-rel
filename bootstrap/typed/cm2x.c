/* The counting rule 2497, since 2026-12-01 (1142 until then): prior 2,
   increment 4, losing count min(c,c/9+7).  Folded counts are stored in 32 bits:
   with +4 a folded count stays below 8 * (NMAX + NOMAX) = 256336, which is
   past the 16 bits that held under +1. */
/* cm2x: the cm2 model's ideal bits (a.py's d(), typed/cm2_enc.py), exact integer
   counts and weights, keys up to KMAX = 64 bytes, one handle per text reused for
   any number of order tuples.  2026-11-03, after cm2h.c (whose 16-byte key is
   wrong above order 16).

   The handle holds primer + data and, for every context length L = 1..kmax and
   position i >= L, the exact class id of the L bytes before i (id[L][i], built
   from (byte, id[L-1][i]) through a table: no key bytes are stored or compared
   anywhere, and two contexts share an id iff they are equal).  The model's key
   (the last min(o, i) bytes as one integer) is the pair (L = min(o, i), id[L][i]);
   the texts must hold no zero byte (asserted), so the integer key and the pair
   agree, and two orders share a counter exactly when cm2_enc's keys coincide
   (at i < o every order >= i names the whole history).

   Two scorers, the same bits:
   - cmx_bits_direct: the model as written, all orders at once, a generation-
     stamped table keyed (L, id, u); the key's hash computed once per byte per
     order and combined with the partial byte u per bit.
   - cmx_bits: the separable form.  An order's counter states depend on the
     tuple only through m = the number of the tuple's orders >= o: at i < o the
     order reads a fresh counter (0, 0) (the shared whole-history key is new at
     every position); at i = o its key (o, B[0:o]) is new and is updated m times
     per bit (once per order naming it); from then on only order o names L = o
     keys, once per bit.  So per order o the read counts (c0, c1) of every data
     bit are computed once at m = 1 (the base) and, for m > 1, a patch of the bits
     where they differ (only the nodes of the context B[0:o] can differ).  A tuple
     is then p_y = 2 + sum_w c_w[y] << (w + [c_w[1-y] == 0]) per bit and the sum
     of -log2(p_y / (p0 + p1)), the same integers and the same double sum as
     cm2h.c.
   The sequences hold c_y << [c_(1-y) == 0] (the weight's flag folded in), so a
   tuple's per-order pass is a uniform shift by w.
   Bounds (asserted): primer + data < 32000 bytes (the folded counts fit 32 bits), orders
   <= kmax <= 64, at most 42 orders in a tuple (the weights' sum fits 64 bits). */
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define KMAX 64
#define NOMAX 42
#define NMAX 32000   /* primer + data: a count is < 4 * (NMAX + NOMAX), folded < 8 * (NMAX + NOMAX) < 2^18 */

typedef struct { int32_t b; uint32_t c0, c1; } Pt;              /* patch entry */
typedef struct { Pt *p; int n; } Patch;
typedef struct { uint64_t key; uint32_t gen; uint32_t c[2]; } DE; /* direct-mode entry */

typedef struct {
  int np, nd, n, kmax, nb;
  uint8_t *buf;          /* primer + data */
  uint32_t *id[KMAX + 1];/* id[L][i], i in [L, n) ; id[0] unused (0) */
  uint8_t *y;            /* the data's bits, nb = 8 nd */
  uint32_t *base[KMAX + 1];   /* per order: interleaved s0, s1 (c0, c1 folded) per data bit at m = 1 */
  Patch *patch[KMAX + 1];     /* per order: [m] for m = 0..NOMAX */
  uint32_t **full[KMAX + 1];  /* per order: [m], base + patch, built when the patch is long */
  uint64_t *P0, *P1;     /* scratch */
  /* direct mode */
  DE *T; size_t M; uint32_t gen;
  /* node scratch for building */
  uint32_t *nk; uint32_t *nc; size_t nm;
} X;

static uint64_t mix64(uint64_t h) { h ^= h >> 33; h *= 0xff51afd7ed558ccdULL; h ^= h >> 33; h *= 0xc4ceb9fe1a85ec53ULL; h ^= h >> 33; return h; }

int cmx_kmax(void) { return KMAX; }

X *cmx_new(const uint8_t *P, long np, const uint8_t *D, long nd, int kmax) {
  if (kmax > KMAX || kmax < 0 || np + nd >= NMAX || nd <= 0) return NULL;
  for (long i = 0; i < np; i++) if (!P[i]) return NULL;
  for (long i = 0; i < nd; i++) if (!D[i]) return NULL;
  X *x = calloc(1, sizeof(X));
  x->np = np; x->nd = nd; x->n = np + nd; x->kmax = kmax; x->nb = 8 * nd;
  x->buf = malloc(x->n);
  memcpy(x->buf, P, np); memcpy(x->buf + np, D, nd);
  int n = x->n;
  /* exact context ids */
  size_t hm = 1; while (hm < (size_t)4 * n) hm <<= 1;
  uint64_t *hk = malloc(hm * sizeof(uint64_t)); uint32_t *hv = malloc(hm * sizeof(uint32_t));
  x->id[0] = calloc(n + 1, sizeof(uint32_t));
  for (int L = 1; L <= kmax; L++) {
    uint32_t *cur = calloc(n + 1, sizeof(uint32_t)), *prev = x->id[L - 1], k = 0;
    memset(hk, 0xff, hm * sizeof(uint64_t));
    for (int i = L; i <= n; i++) {
      uint64_t key = ((uint64_t)prev[i] << 8) | x->buf[i - L];
      size_t j = mix64(key) & (hm - 1);
      while (hk[j] != ~0ULL && hk[j] != key) j = (j + 1) & (hm - 1);
      if (hk[j] == ~0ULL) { hk[j] = key; hv[j] = k++; }
      cur[i] = hv[j];
    }
    x->id[L] = cur;
  }
  free(hk); free(hv);
  x->y = malloc(x->nb);
  for (long q = 0; q < nd; q++) for (int j = 0; j < 8; j++) x->y[8 * q + j] = D[q] >> (7 - j) & 1;
  x->P0 = malloc(x->nb * sizeof(uint64_t)); x->P1 = malloc(x->nb * sizeof(uint64_t));
  x->nm = 1024; while (x->nm < (size_t)2 * 8 * n) x->nm <<= 1;
  x->nk = malloc(x->nm * sizeof(uint32_t)); x->nc = malloc(x->nm * 2 * sizeof(uint32_t));
  return x;
}

void cmx_free(X *x) {
  if (!x) return;
  for (int L = 0; L <= x->kmax; L++) free(x->id[L]);
  for (int o = 0; o <= KMAX; o++) {
    free(x->base[o]);
    if (x->patch[o]) { for (int m = 0; m <= NOMAX; m++) free(x->patch[o][m].p); free(x->patch[o]); }
    if (x->full[o]) { for (int m = 0; m <= NOMAX; m++) free(x->full[o][m]); free(x->full[o]); }
  }
  free(x->buf); free(x->y); free(x->P0); free(x->P1); free(x->T); free(x->nk); free(x->nc); free(x);
}

/* ---- separable form ---- */

/* order o alone at m = 1: the read counts of every data bit */
static uint32_t *build_base(X *x, int o) {
  uint32_t *s = calloc((size_t)2 * x->nb, sizeof(uint32_t));
  size_t nm = x->nm;
  memset(x->nk, 0, nm * sizeof(uint32_t));
  for (int i = o; i < x->n; i++) {
    uint32_t ctx = o ? x->id[o][i] : 0;
    int byte = x->buf[i], u = 1;
    uint64_t hc = mix64(((uint64_t)ctx << 8) + 0x9E37);
    for (int j = 0; j < 8; j++) {
      uint32_t key = (ctx << 8 | u) + 1;  /* ctx < 2^24 since n < NMAX */
      size_t k = (hc ^ (uint64_t)u * 0x9E3779B97F4A7C15ULL) & (nm - 1);
      while (x->nk[k] && x->nk[k] != key) k = (k + 1) & (nm - 1);
      uint32_t *c = &x->nc[2 * k];
      if (!x->nk[k]) { x->nk[k] = key; c[0] = c[1] = 0; }
      int y = byte >> (7 - j) & 1;
      if (i >= x->np) { long b = 8L * (i - x->np) + j; s[2 * b] = c[0] << (c[1] == 0); s[2 * b + 1] = c[1] << (c[0] == 0); }
      uint32_t a = c[y], bb = c[1 - y], nb = bb / 9 + 7;
      c[y] = a + 4; c[1 - y] = bb < nb ? bb : nb;
      u = 2 * u + y;
    }
  }
  return s;
}

/* order o at m > 1: only the nodes of the context B[0:o] differ from the base */
static Patch build_patch(X *x, int o, int m, const uint32_t *base) {
  Patch pt = {0, 0};
  if (o >= x->n) return pt;
  uint32_t ctx0 = o ? x->id[o][o] : 0;
  uint32_t c[256][2]; memset(c, 0, sizeof c);
  int cap = 64; pt.p = malloc(cap * sizeof(Pt));
  for (int i = o; i < x->n; i++) {
    if (o && x->id[o][i] != ctx0) continue;
    int byte = x->buf[i], u = 1, reps = i == o ? m : 1;
    for (int j = 0; j < 8; j++) {
      int y = byte >> (7 - j) & 1;
      if (i >= x->np) {
        long b = 8L * (i - x->np) + j;
        uint32_t s0 = c[u][0] << (c[u][1] == 0), s1 = c[u][1] << (c[u][0] == 0);
        if (s0 != base[2 * b] || s1 != base[2 * b + 1]) {
          if (pt.n == cap) { cap *= 2; pt.p = realloc(pt.p, cap * sizeof(Pt)); }
          pt.p[pt.n].b = (int32_t)b; pt.p[pt.n].c0 = s0; pt.p[pt.n].c1 = s1; pt.n++;
        }
      }
      for (int r = 0; r < reps; r++) {
        uint32_t a = c[u][y], bb = c[u][1 - y], nb = bb / 9 + 7;
        c[u][y] = a + 4; c[u][1 - y] = bb < nb ? bb : nb;
      }
      u = 2 * u + y;
    }
  }
  return pt;
}

static const uint32_t *get_base(X *x, int o) { if (!x->base[o]) x->base[o] = build_base(x, o); return x->base[o]; }

static const Patch *get_patch(X *x, int o, int m) {
  if (!x->patch[o]) x->patch[o] = calloc(NOMAX + 1, sizeof(Patch));
  Patch *p = &x->patch[o][m];
  if (!p->p) { *p = build_patch(x, o, m, get_base(x, o)); if (!p->p) p->p = malloc(1); }
  return p;
}

static int check(X *x, const int *O, int no) {
  if (no < 1 || no > NOMAX) return 0;
  for (int w = 0; w < no; w++) {
    if (O[w] < 0 || O[w] > x->kmax) return 0;
    for (int v = 0; v < w; v++) if (O[v] == O[w]) return 0;
  }
  return 1;
}

/* order o at m as a full sequence (the base with its patch applied); used when
   the patch is long (orders 0..3: their first context is everywhere) */
static const uint32_t *get_full(X *x, int o, int m) {
  if (!x->full[o]) x->full[o] = calloc(NOMAX + 1, sizeof(uint32_t *));
  if (!x->full[o][m]) {
    const uint32_t *s = get_base(x, o); const Patch *pt = get_patch(x, o, m);
    uint32_t *f = malloc((size_t)8 * x->nb); memcpy(f, s, (size_t)8 * x->nb);
    for (int e = 0; e < pt->n; e++) { f[2 * pt->p[e].b] = pt->p[e].c0; f[2 * pt->p[e].b + 1] = pt->p[e].c1; }
    x->full[o][m] = f;
  }
  return x->full[o][m];
}

/* bit-major in blocks of BLK data bits, the block's weights in L1; per order the
   base (m = 1), the base + its short patch, or the full sequence (long patch).
   The log: -log2 of the product of the block's 8-bit groups' p_y / (p0 + p1)
   (one division and one log2 per 8 bits; every p is < 2^63, so a product of 8
   stays a normal double); the result agrees with the per-bit sum of cm2h.c to
   ~1e-15 relative, the model's integers are the same. */
#define BLK 512
double cmx_bits(X *x, const int *O, int no) {
  if (!check(x, O, no)) return -1;
  int nb = x->nb;
  const uint32_t *src[NOMAX]; const Patch *pat[NOMAX]; int pe[NOMAX];
  for (int w = 0; w < no; w++) {
    int m = 0; for (int v = 0; v < no; v++) m += O[v] >= O[w];
    pat[w] = NULL; pe[w] = 0;
    if (m == 1) src[w] = get_base(x, O[w]);
    else {
      const Patch *pt = get_patch(x, O[w], m);
      if (pt->n * 16L > nb) src[w] = get_full(x, O[w], m);
      else { src[w] = get_base(x, O[w]); if (pt->n) pat[w] = pt; }
    }
  }
  uint64_t P0[BLK], P1[BLK];
  const uint8_t *y = x->y;
  double bits = 0;
  for (int b0 = 0; b0 < nb; b0 += BLK) {
    int n = nb - b0 < BLK ? nb - b0 : BLK;
    for (int b = 0; b < n; b++) { P0[b] = 2; P1[b] = 2; }
    for (int w = 0; w < no; w++) {
      const uint32_t *restrict s = src[w] + 2 * b0;
      for (int b = 0; b < n; b++) { P0[b] += (uint64_t)s[2 * b] << w; P1[b] += (uint64_t)s[2 * b + 1] << w; }
      if (pat[w]) {
        const Patch *pt = pat[w]; const uint32_t *bs = src[w];
        int e = pe[w];
        for (; e < pt->n && pt->p[e].b < b0 + n; e++) {
          int B = pt->p[e].b; uint64_t c0 = bs[2 * B], c1 = bs[2 * B + 1], n0 = pt->p[e].c0, n1 = pt->p[e].c1;
          P0[B - b0] += (n0 << w) - (c0 << w);
          P1[B - b0] += (n1 << w) - (c1 << w);
        }
        pe[w] = e;
      }
    }
    const uint8_t *yb = y + b0;
    int g = 0;
    for (; g + 8 <= n; g += 8) {
      double num = 1, den = 1;
      for (int k = g; k < g + 8; k++) { num *= (double)(yb[k] ? P1[k] : P0[k]); den *= (double)(P0[k] + P1[k]); }
      bits -= log2(num / den);
    }
    for (; g < n; g++) bits -= log2((double)(yb[g] ? P1[g] : P0[g]) / (double)(P0[g] + P1[g]));
  }
  return bits;
}

/* the same, one log2 per bit (the summation of cm2h.c, bit-identical to it) */
double cmx_bits_exactsum(X *x, const int *O, int no) {
  if (!check(x, O, no)) return -1;
  int nb = x->nb;
  uint64_t *restrict P0 = x->P0, *restrict P1 = x->P1;
  for (int b = 0; b < nb; b++) { P0[b] = 2; P1[b] = 2; }
  for (int w = 0; w < no; w++) {
    int m = 0; for (int v = 0; v < no; v++) m += O[v] >= O[w];
    const uint32_t *restrict s = m == 1 ? get_base(x, O[w]) : get_full(x, O[w], m);
    for (int b = 0; b < nb; b++) { P0[b] += (uint64_t)s[2 * b] << w; P1[b] += (uint64_t)s[2 * b + 1] << w; }
  }
  double bits = 0;
  for (int b = 0; b < nb; b++) bits -= log2((double)(x->y[b] ? P1[b] : P0[b]) / (double)(P0[b] + P1[b]));
  return bits;
}

/* ---- direct form (the reference) ---- */
double cmx_bits_direct(X *x, const int *O, int no) {
  if (!check(x, O, no)) return -1;
  if (!x->T) { x->M = 1024; while (x->M < (size_t)x->n * 8 * 8 * 2) x->M <<= 1; x->T = calloc(x->M, sizeof(DE)); x->gen = 0; }
  size_t need = 1024; while (need < (size_t)x->n * 8 * no * 2) need <<= 1;
  if (need > x->M) { free(x->T); x->M = need; x->T = calloc(x->M, sizeof(DE)); x->gen = 0; }
  if (++x->gen == 0) { memset(x->T, 0, x->M * sizeof(DE)); x->gen = 1; }
  double bits = 0; size_t mask = x->M - 1;
  for (int i = 0; i < x->n; i++) {
    uint64_t kk[NOMAX], hh[NOMAX];
    for (int w = 0; w < no; w++) {
      int L = O[w] < i ? O[w] : i;
      uint64_t ctx = L ? x->id[L][i] : 0;
      kk[w] = ((uint64_t)L << 40) | (ctx << 8);
      hh[w] = mix64(kk[w] + 0x1234567ULL);       /* once per byte per order */
    }
    int byte = x->buf[i], u = 1;
    for (int j = 0; j < 8; j++) {
      uint32_t *g[NOMAX];
      for (int w = 0; w < no; w++) {
        uint64_t key = kk[w] | (uint64_t)u;
        size_t k = (hh[w] ^ (uint64_t)u * 0x9E3779B97F4A7C15ULL) & mask;
        for (;;) {
          DE *e = &x->T[k];
          if (e->gen != x->gen) { e->gen = x->gen; e->key = key; e->c[0] = e->c[1] = 0; g[w] = e->c; break; }
          if (e->key == key) { g[w] = e->c; break; }
          k = (k + 1) & mask;
        }
      }
      uint64_t p[2];
      for (int yy = 0; yy < 2; yy++) { uint64_t s = 2; for (int w = 0; w < no; w++) s += (uint64_t)g[w][yy] << (w + (g[w][1 - yy] < 1)); p[yy] = s; }
      int y = byte >> (7 - j) & 1;
      if (i >= x->np) bits -= log2((double)p[y] / (double)(p[0] + p[1]));
      for (int w = 0; w < no; w++) { uint32_t a = g[w][y], b = g[w][1 - y], nb = b / 9 + 7; g[w][y] = a + 4; g[w][1 - y] = b < nb ? b : nb; }
      u = 2 * u + y;
    }
  }
  return bits;
}

/* memory held by the cached sequences, bytes */
long cmx_cached(X *x) {
  long s = 0;
  for (int o = 0; o <= KMAX; o++) {
    if (x->base[o]) s += 8L * x->nb;
    if (x->patch[o]) for (int m = 0; m <= NOMAX; m++) s += (long)x->patch[o][m].n * sizeof(Pt);
    if (x->full[o]) for (int m = 0; m <= NOMAX; m++) s += x->full[o][m] ? 8L * x->nb : 0;
  }
  return s;
}
