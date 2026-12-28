/*
 * fast_psllh.c — Exact multi-threaded C accelerator for pipeline_own (Referee Round 2 hardened).
 *
 * Key guarantees:
 *   1. Common event-level RA scrambles: event_ra_scramble(seed, tr, i) is a pure deterministic
 *      function of (seed, trial, event_index), so S50 T1, ETZ T1, S50 T2, ETZ T2 evaluated with
 *      the same (seed, tr) see the EXACT BIT-IDENTICAL scrambled sky!
 *   2. Exact spherical A1 coincidence rule (|dt| < 1 s AND spherical sep < 1 deg) applied
 *      identically on BOTH real and scrambled skies.
 *   3. Optional time-dependent Sun/Moon 5-deg exclusion applied identically on BOTH real and
 *      scrambled skies AFTER assigning scrambled RA.
 */

#include <math.h>
#include <pthread.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define PI 3.14159265358979323846
#define TWO_PI 6.28318530717958647692
#define DEG (PI / 180.0)
#define NSIG_TRUNC 5.0
#define T2_RMIN (1.0 * DEG)
#define T2_NSIG 2.0
#define A1_DT_D (1.0 / 86400.0)
#define A1_SEP (1.0 * DEG)
#define N_SEASONS 10
#define NBAND_GRID 180
#define MAX_THREADS 10

/* Stateless deterministic per-(seed, trial, event) uniform RA in [0, 2*pi) */
static inline double event_ra_scramble(uint64_t seed, int tr, int i) {
    uint64_t x = seed ^ ((uint64_t)(tr + 1) * 0x9e3779b97f4a7c15ULL) ^ ((uint64_t)(i + 1) * 0xbf58476d1ce4e5b9ULL);
    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
    x = x ^ (x >> 31);
    return (x >> 11) * (TWO_PI / 9007199254740992.0);
}

/* --- Cache-packed static 2D spatial grid for sources --- */
typedef struct {
    float sx, sy, sz;
    int32_t k;
} PackedSrc;

typedef struct {
    int nband;
    int nra[NBAND_GRID];
    int band_off[NBAND_GRID];
    int ncells;
    int *cell_start;
    PackedSrc *psrc;
    double band_h;
} SrcGrid;

static SrcGrid *build_src_grid(int K, const double *ra_s, const double *dec_s) {
    SrcGrid *g = (SrcGrid *)calloc(1, sizeof(SrcGrid));
    g->nband = NBAND_GRID;
    g->band_h = PI / NBAND_GRID;
    int off = 0;
    for (int b = 0; b < NBAND_GRID; b++) {
        double d0 = -0.5 * PI + b * g->band_h;
        double d1 = d0 + g->band_h;
        double amax = fabs(d0) > fabs(d1) ? fabs(d0) : fabs(d1);
        double c = cos(amax < 0.5 * PI ? amax : 0.5 * PI);
        int nr = (int)(360.0 * c);
        if (nr < 1) nr = 1;
        if (nr > 360) nr = 360;
        g->nra[b] = nr;
        g->band_off[b] = off;
        off += nr;
    }
    g->ncells = off;
    g->cell_start = (int *)calloc((size_t)(off + 1), sizeof(int));
    g->psrc = (PackedSrc *)malloc((size_t)(K > 0 ? K : 1) * sizeof(PackedSrc));

    int *scell = (int *)malloc((size_t)(K > 0 ? K : 1) * sizeof(int));
    for (int k = 0; k < K; k++) {
        int b = (int)floor((dec_s[k] + 0.5 * PI) / g->band_h);
        if (b < 0) b = 0;
        if (b >= NBAND_GRID) b = NBAND_GRID - 1;
        double r = fmod(ra_s[k], TWO_PI);
        if (r < 0.0) r += TWO_PI;
        int rb = (int)floor(r * g->nra[b] / TWO_PI);
        if (rb >= g->nra[b]) rb = g->nra[b] - 1;
        int cid = g->band_off[b] + rb;
        scell[k] = cid;
        g->cell_start[cid + 1]++;
    }
    for (int c = 0; c < off; c++) g->cell_start[c + 1] += g->cell_start[c];
    int *cursor = (int *)malloc((size_t)off * sizeof(int));
    memcpy(cursor, g->cell_start, (size_t)off * sizeof(int));
    for (int k = 0; k < K; k++) {
        int cid = scell[k];
        int pos = cursor[cid]++;
        double cd = cos(dec_s[k]);
        g->psrc[pos].sx = (float)(cd * cos(ra_s[k]));
        g->psrc[pos].sy = (float)(cd * sin(ra_s[k]));
        g->psrc[pos].sz = (float)sin(dec_s[k]);
        g->psrc[pos].k = k;
    }
    free(scell);
    free(cursor);
    return g;
}

static void free_src_grid(SrcGrid *g) {
    if (!g) return;
    free(g->cell_start);
    free(g->psrc);
    free(g);
}

/* --- Exact fit_ns --- */
static void fit_ns_exact(int n_near, const double *cX, const double *Xm1,
                         const double *Ns, const double *fs, const int *nnear_s,
                         double *out_ns, double *out_ts) {
    double c[N_SEASONS], nfar[N_SEASONS];
    double g0 = 0.0;
    double nsmax = 1e30;
    for (int s = 0; s < N_SEASONS; s++) {
        c[s] = fs[s] / Ns[s];
        nfar[s] = Ns[s] - (double)nnear_s[s];
        g0 -= c[s] * nfar[s];
        if (fs[s] > 0.0) {
            double lim = (1.0 / c[s]) * (1.0 - 1e-9);
            if (lim < nsmax) nsmax = lim;
        }
    }
    int n_gt1 = 0;
    for (int i = 0; i < n_near; i++) {
        g0 += cX[i] * Xm1[i];
        if (Xm1[i] > 0.0) n_gt1++;
    }
    if (g0 <= 0.0) {
        *out_ns = 0.0;
        *out_ts = 0.0;
        return;
    }

    double hi = 2.0 * (double)n_gt1;
    if (hi < 4.0) hi = 4.0;
    if (hi > nsmax) hi = nsmax;

    while (1) {
        double g = 0.0;
        for (int s = 0; s < N_SEASONS; s++) g -= c[s] * nfar[s] / (1.0 - hi * c[s]);
        for (int i = 0; i < n_near; i++) {
            double cxm = cX[i] * Xm1[i];
            g += cxm / (1.0 + hi * cxm);
        }
        if (g <= 0.0 || hi >= nsmax) break;
        hi *= 4.0;
        if (hi > nsmax) hi = nsmax;
    }

    double lo = 0.0, x = 0.0;
    double ghi = 0.0;
    for (int s = 0; s < N_SEASONS; s++) ghi -= c[s] * nfar[s] / (1.0 - hi * c[s]);
    for (int i = 0; i < n_near; i++) {
        double cxm = cX[i] * Xm1[i];
        ghi += cxm / (1.0 + hi * cxm);
    }
    if (ghi > 0.0) {
        x = hi;
    } else {
        for (int it = 0; it < 100; it++) {
            double f = 0.0, d = 0.0;
            for (int s = 0; s < N_SEASONS; s++) {
                double denom = 1.0 - x * c[s];
                double q = c[s] / denom;
                f -= q * nfar[s];
                d -= q * q * nfar[s];
            }
            for (int i = 0; i < n_near; i++) {
                double cxm = cX[i] * Xm1[i];
                double q = cxm / (1.0 + x * cxm);
                f += q;
                d -= q * q;
            }
            if (f > 0.0) lo = x;
            else hi = x;
            double xn = (d < 0.0) ? (x - f / d) : (0.5 * (lo + hi));
            if (!(lo < xn && xn < hi)) xn = 0.5 * (lo + hi);
            if (fabs(xn - x) < 1e-8 * (fabs(x) > 1.0 ? fabs(x) : 1.0)) {
                x = xn;
                break;
            }
            x = xn;
        }
    }

    double F = 0.0;
    for (int s = 0; s < N_SEASONS; s++) F += nfar[s] * log1p(-x * c[s]);
    for (int i = 0; i < n_near; i++) F += log1p(x * cX[i] * Xm1[i]);
    *out_ns = x;
    *out_ts = (2.0 * F > 0.0) ? (2.0 * F) : 0.0;
}

static inline int in_sun_moon_cone(float ex, float ey, float ez, int i,
                                   const float *sun_xyz, const float *moon_xyz, float cos_cut) {
    if (!sun_xyz) return 0;
    int off = i * 3;
    float ds = ex * sun_xyz[off] + ey * sun_xyz[off + 1] + ez * sun_xyz[off + 2];
    if (ds >= cos_cut) return 1;
    float dm = ex * moon_xyz[off] + ey * moon_xyz[off + 1] + ez * moon_xyz[off + 2];
    return (dm >= cos_cut);
}

/* ==================== 1. T1 STACKED (COMMON SCRAMBLE + OPTIONAL SUN/MOON) ==================== */
typedef struct {
    int tid, n_threads;
    int N_ev, K, n_sdec, n_variants, n_trials, scramble;
    uint64_t seed;
    const SrcGrid *g;
    const int32_t *ev_season;
    const double *ev_ra, *ev_dec, *ev_cosd, *ev_sigma, *ev_invB, *Ns;
    const int16_t *ev_band, *ev_ebin;
    const int32_t *src_sdbin;
    const float *rtab20, *rtab25;
    const double *v_arr, *f_arr;
    const float *sun_xyz, *moon_xyz;
    float cos_sm_cut;
    double *out_ns, *out_ts;
} T1StackJob;

static void *t1_stack_worker(void *arg) {
    T1StackJob *J = (T1StackJob *)arg;
    const SrcGrid *g = J->g;
    const PackedSrc *psrc = g->psrc;
    int nv = J->n_variants;
    int K = J->K;
    int n_sdec = J->n_sdec;
    const int stride_e = 97;
    const int stride_b = 20 * 97;

    double *cX[4], *Xm1[4];
    uint8_t *s_near[4];
    for (int v = 0; v < nv; v++) {
        cX[v] = (double *)malloc((size_t)J->N_ev * sizeof(double));
        Xm1[v] = (double *)malloc((size_t)J->N_ev * sizeof(double));
        s_near[v] = (uint8_t *)malloc((size_t)J->N_ev * sizeof(uint8_t));
    }

    for (int tr = J->tid; tr < J->n_trials; tr += J->n_threads) {
        int n_near[4] = {0, 0, 0, 0};
        int nnear_s[4][N_SEASONS];
        memset(nnear_s, 0, sizeof(nnear_s));
        double Ns_eff[N_SEASONS];
        if (J->sun_xyz) {
            for (int s = 0; s < N_SEASONS; s++) Ns_eff[s] = 0.0;
        } else {
            for (int s = 0; s < N_SEASONS; s++) Ns_eff[s] = J->Ns[s];
        }

        /* First pass if Sun/Moon enabled: count kept events per season, or track drops directly */
        double dropped_s[N_SEASONS];
        memset(dropped_s, 0, sizeof(dropped_s));

        double c_var[4][N_SEASONS];
        for (int v = 0; v < nv; v++) {
            for (int s = 0; s < N_SEASONS; s++) c_var[v][s] = J->f_arr[v * N_SEASONS + s] / J->Ns[s];
        }

        for (int i = 0; i < J->N_ev; i++) {
            double rai = J->scramble ? event_ra_scramble(J->seed, tr, i) : J->ev_ra[i];
            double deci = J->ev_dec[i];
            double cosdi = J->ev_cosd[i];
            float ex = (float)(cosdi * cos(rai));
            float ey = (float)(cosdi * sin(rai));
            float ez = (float)sin(deci);
            int s = J->ev_season[i];

            if (in_sun_moon_cone(ex, ey, ez, i, J->sun_xyz, J->moon_xyz, J->cos_sm_cut)) {
                dropped_s[s] += 1.0;
                continue;
            }

            double sig = J->ev_sigma[i];
            double R = NSIG_TRUNC * sig;
            float cosR = (float)cos(R);
            float inv_sig2 = (float)(1.0 / (sig * sig));
            double norm_invB = J->ev_invB[i] / (TWO_PI * sig * sig);
            int eb_base = J->ev_band[i] * stride_e + J->ev_ebin[i];
            int s_rt_off = s * n_sdec * stride_b + eb_base;

            int b0 = (int)floor((deci - R + 0.5 * PI) / g->band_h);
            int b1 = (int)floor((deci + R + 0.5 * PI) / g->band_h);
            if (b0 < 0) b0 = 0;
            if (b1 >= NBAND_GRID) b1 = NBAND_GRID - 1;

            double dra_max;
            if (fabs(deci) + R >= 0.5 * PI) dra_max = PI;
            else {
                double ratio = sin(R) / cosdi;
                dra_max = (ratio >= 1.0) ? PI : asin(ratio);
            }

            double acc[4] = {0.0, 0.0, 0.0, 0.0};
            for (int b = b0; b <= b1; b++) {
                int nr = g->nra[b];
                double width = TWO_PI / nr;
                int blo = (int)floor((rai - dra_max) / width) - 1;
                int bhi = (int)floor((rai + dra_max) / width) + 1;
                int nsteps = bhi - blo + 1;
                if (nsteps >= nr) { blo = 0; nsteps = nr; }
                int boff = g->band_off[b];
                for (int st = 0; st < nsteps; st++) {
                    int rb = (blo + st) % nr;
                    if (rb < 0) rb += nr;
                    int cid = boff + rb;
                    int c0 = g->cell_start[cid];
                    int c1 = g->cell_start[cid + 1];
                    for (int p = c0; p < c1; p++) {
                        float d = ex * psrc[p].sx + ey * psrc[p].sy + ez * psrc[p].sz;
                        if (d <= cosR) continue;
                        int k = psrc[p].k;
                        float gval = expf((d - 1.0f) * inv_sig2);
                        int idx_rt = s_rt_off + J->src_sdbin[k] * stride_b;
                        double w20 = (double)(gval * J->rtab20[idx_rt]);
                        acc[0] += w20 * J->v_arr[(0 * K + k) * N_SEASONS + s];
                        if (nv >= 2) acc[1] += w20 * J->v_arr[(1 * K + k) * N_SEASONS + s];
                        if (nv >= 3) {
                            double w25 = (double)(gval * J->rtab25[idx_rt]);
                            acc[2] += w25 * J->v_arr[(2 * K + k) * N_SEASONS + s];
                            if (nv >= 4) acc[3] += w25 * J->v_arr[(3 * K + k) * N_SEASONS + s];
                        }
                    }
                }
            }

            for (int v = 0; v < nv; v++) {
                double xv = acc[v] * norm_invB;
                if (xv > 0.0) {
                    int idx = n_near[v]++;
                    cX[v][idx] = c_var[v][s];
                    Xm1[v][idx] = xv - 1.0;
                    s_near[v][idx] = (uint8_t)s;
                    nnear_s[v][s]++;
                }
            }
        }

        if (J->sun_xyz) {
            for (int s = 0; s < N_SEASONS; s++) Ns_eff[s] = J->Ns[s] - dropped_s[s];
            for (int v = 0; v < nv; v++) {
                for (int j = 0; j < n_near[v]; j++) {
                    int sj = s_near[v][j];
                    cX[v][j] = J->f_arr[v * N_SEASONS + sj] / Ns_eff[sj];
                }
            }
        }

        for (int v = 0; v < nv; v++) {
            double ns_hat = 0.0, ts_hat = 0.0;
            fit_ns_exact(n_near[v], cX[v], Xm1[v], J->sun_xyz ? Ns_eff : J->Ns,
                         &J->f_arr[v * N_SEASONS], nnear_s[v], &ns_hat, &ts_hat);
            J->out_ns[tr * nv + v] = ns_hat;
            J->out_ts[tr * nv + v] = ts_hat;
        }
    }

    for (int v = 0; v < nv; v++) {
        free(cX[v]);
        free(Xm1[v]);
        free(s_near[v]);
    }
    return NULL;
}

void run_t1_stacked_trials(
    int N_ev, const int32_t *ev_season, const double *ev_ra, const double *ev_dec,
    const double *ev_cosd, const double *ev_sigma, const double *ev_invB,
    const int16_t *ev_band, const int16_t *ev_ebin, const double *Ns,
    int K, const double *src_ra, const double *src_dec, const double *src_cosd,
    const int32_t *src_sdbin, int n_sdec, const float *rtab20, const float *rtab25,
    const double *v_arr, const double *f_arr, int n_variants, int n_trials,
    int scramble, uint64_t seed,
    const float *sun_xyz, const float *moon_xyz, float cos_sm_cut,
    double *out_ns, double *out_ts
) {
    (void)src_cosd;
    SrcGrid *g = build_src_grid(K, src_ra, src_dec);
    int nt = n_trials < MAX_THREADS ? n_trials : MAX_THREADS;
    if (nt < 1) nt = 1;
    pthread_t th[MAX_THREADS];
    T1StackJob jobs[MAX_THREADS];
    for (int t = 0; t < nt; t++) {
        jobs[t] = (T1StackJob){
            t, nt, N_ev, K, n_sdec, n_variants, n_trials, scramble, seed, g,
            ev_season, ev_ra, ev_dec, ev_cosd, ev_sigma, ev_invB, Ns,
            ev_band, ev_ebin, src_sdbin, rtab20, rtab25, v_arr, f_arr,
            sun_xyz, moon_xyz, cos_sm_cut, out_ns, out_ts
        };
        if (nt == 1) t1_stack_worker(&jobs[0]);
        else pthread_create(&th[t], NULL, t1_stack_worker, &jobs[t]);
    }
    if (nt > 1) {
        for (int t = 0; t < nt; t++) pthread_join(th[t], NULL);
    }
    free_src_grid(g);
}

/* ==================== 2. T2 MULTIPLETS (EXACT SPHERICAL A1 + COMMON SCRAMBLE + OPTIONAL SUN/MOON) ==================== */
typedef struct {
    double mjd;
    float ra_ev;
    int32_t ev_idx;
} T2Ev;

static int cmp_t2ev(const void *a, const void *b) {
    double da = ((const T2Ev *)a)->mjd;
    double db = ((const T2Ev *)b)->mjd;
    return (da < db) ? -1 : (da > db ? 1 : 0);
}

typedef struct {
    int tid, n_threads;
    int N_ev, K, n_trials, scramble, mode, MMAX, NMAX;
    uint64_t seed;
    const SrcGrid *g;
    const double *ev_ra, *ev_dec, *ev_cosd, *ev_sigma, *ev_mjd;
    const uint8_t *ev_keep;
    const float *sun_xyz, *moon_xyz;
    float cos_sm_cut;
    int32_t *out_n, *out_P1, *out_P30, *out_Pfull, *out_m1, *out_m30;
    const double *mean_P1, *mean_P30, *mean_Pfull, *p_m1, *p_m30, *p_n;
    double *out_sum1, *out_sum30, *out_sumfull, *out_max1, *out_max30, *out_maxfull;
} T2Job;

static void *t2_worker(void *arg) {
    T2Job *J = (T2Job *)arg;
    const SrcGrid *g = J->g;
    const PackedSrc *psrc = g->psrc;
    int K = J->K;
    const double cos_a1_sep = cos(A1_SEP);

    int *cnt = (int *)calloc((size_t)K, sizeof(int));
    int *cap = (int *)malloc((size_t)K * sizeof(int));
    T2Ev **lists = (T2Ev **)malloc((size_t)K * sizeof(T2Ev *));
    for (int k = 0; k < K; k++) {
        cap[k] = 128;
        lists[k] = (T2Ev *)malloc((size_t)cap[k] * sizeof(T2Ev));
    }

    for (int tr = J->tid; tr < J->n_trials; tr += J->n_threads) {
        memset(cnt, 0, (size_t)K * sizeof(int));

        for (int i = 0; i < J->N_ev; i++) {
            if (!J->ev_keep[i]) continue;
            double rai = J->scramble ? event_ra_scramble(J->seed, tr, i) : J->ev_ra[i];
            double deci = J->ev_dec[i];
            double cosdi = J->ev_cosd[i];
            float ex = (float)(cosdi * cos(rai));
            float ey = (float)(cosdi * sin(rai));
            float ez = (float)sin(deci);

            if (in_sun_moon_cone(ex, ey, ez, i, J->sun_xyz, J->moon_xyz, J->cos_sm_cut)) continue;

            double sig = J->ev_sigma[i];
            double R = T2_NSIG * sig;
            if (R < T2_RMIN) R = T2_RMIN;
            float cosR = (float)cos(R);

            int b0 = (int)floor((deci - R + 0.5 * PI) / g->band_h);
            int b1 = (int)floor((deci + R + 0.5 * PI) / g->band_h);
            if (b0 < 0) b0 = 0;
            if (b1 >= NBAND_GRID) b1 = NBAND_GRID - 1;

            double dra_max;
            if (fabs(deci) + R >= 0.5 * PI) dra_max = PI;
            else {
                double ratio = sin(R) / cosdi;
                dra_max = (ratio >= 1.0) ? PI : asin(ratio);
            }

            for (int b = b0; b <= b1; b++) {
                int nr = g->nra[b];
                double width = TWO_PI / nr;
                int blo = (int)floor((rai - dra_max) / width) - 1;
                int bhi = (int)floor((rai + dra_max) / width) + 1;
                int nsteps = bhi - blo + 1;
                if (nsteps >= nr) { blo = 0; nsteps = nr; }
                int boff = g->band_off[b];
                for (int st = 0; st < nsteps; st++) {
                    int rb = (blo + st) % nr;
                    if (rb < 0) rb += nr;
                    int cid = boff + rb;
                    int c0 = g->cell_start[cid];
                    int c1 = g->cell_start[cid + 1];
                    for (int p = c0; p < c1; p++) {
                        float d = ex * psrc[p].sx + ey * psrc[p].sy + ez * psrc[p].sz;
                        if (d < cosR) continue;
                        int k = psrc[p].k;
                        int c = cnt[k];
                        if (c >= cap[k]) {
                            cap[k] *= 2;
                            lists[k] = (T2Ev *)realloc(lists[k], (size_t)cap[k] * sizeof(T2Ev));
                        }
                        lists[k][c].mjd = J->ev_mjd[i];
                        lists[k][c].ra_ev = (float)rai;
                        lists[k][c].ev_idx = i;
                        cnt[k] = c + 1;
                    }
                }
            }
        }

        double s1 = 0.0, s30 = 0.0, sfull = 0.0;
        double minp1 = 1.0, minp30 = 1.0, minpn = 1.0;

        for (int k = 0; k < K; k++) {
            int n = cnt[k];
            T2Ev *L = lists[k];
            if (n > 1) {
                int sorted = 1;
                for (int i = 1; i < n; i++) {
                    if (L[i].mjd < L[i - 1].mjd) { sorted = 0; break; }
                }
                if (!sorted) qsort(L, (size_t)n, sizeof(T2Ev), cmp_t2ev);
                int n_out = 0;
                for (int i = 0; i < n; i++) {
                    if (n_out > 0 && (L[i].mjd - L[n_out - 1].mjd) < A1_DT_D) {
                        /* IDENTICAL exact spherical angular separation on BOTH real and scrambled skies */
                        int i1 = L[i].ev_idx, i0 = L[n_out - 1].ev_idx;
                        double d1 = J->ev_dec[i1], d0 = J->ev_dec[i0];
                        double r1 = (double)L[i].ra_ev, r0 = (double)L[n_out - 1].ra_ev;
                        double dot = cos(d1) * cos(d0) * cos(r1 - r0) + sin(d1) * sin(d0);
                        if (dot > cos_a1_sep) {
                            if (J->ev_sigma[i1] < J->ev_sigma[i0]) L[n_out - 1] = L[i];
                            continue;
                        }
                    }
                    L[n_out++] = L[i];
                }
                n = n_out;
            }
            int Pfull = n * (n - 1) / 2;
            int P1 = 0, P30 = 0, m1 = 0, m30 = 0;
            int j1 = 0, j30 = 0;
            for (int i = 0; i < n; i++) {
                double t1 = L[i].mjd + 1.0;
                double t30 = L[i].mjd + 30.0;
                while (j1 < n && L[j1].mjd <= t1) j1++;
                while (j30 < n && L[j30].mjd <= t30) j30++;
                int c1 = j1 - i - 1;
                int c30 = j30 - i - 1;
                P1 += c1;
                P30 += c30;
                if (c1 + 1 > m1) m1 = c1 + 1;
                if (c30 + 1 > m30) m30 = c30 + 1;
            }
            if (J->mode == 0) {
                size_t idx = (size_t)tr * (size_t)K + (size_t)k;
                J->out_n[idx] = n;
                J->out_P1[idx] = P1;
                J->out_P30[idx] = P30;
                J->out_Pfull[idx] = Pfull;
                J->out_m1[idx] = m1;
                J->out_m30[idx] = m30;
            } else {
                s1 += (double)P1 - J->mean_P1[k];
                s30 += (double)P30 - J->mean_P30[k];
                sfull += (double)Pfull - J->mean_Pfull[k];
                int idx1 = m1 < J->MMAX ? m1 : (J->MMAX - 1);
                int idx30 = m30 < J->MMAX ? m30 : (J->MMAX - 1);
                int idxn = n < J->NMAX ? n : (J->NMAX - 1);
                double pk1 = J->p_m1[(size_t)k * (size_t)J->MMAX + (size_t)idx1];
                double pk30 = J->p_m30[(size_t)k * (size_t)J->MMAX + (size_t)idx30];
                double pkn = J->p_n[(size_t)k * (size_t)J->NMAX + (size_t)idxn];
                if (pk1 < minp1) minp1 = pk1;
                if (pk30 < minp30) minp30 = pk30;
                if (pkn < minpn) minpn = pkn;
            }
        }
        if (J->mode == 1) {
            J->out_sum1[tr] = s1;
            J->out_sum30[tr] = s30;
            J->out_sumfull[tr] = sfull;
            J->out_max1[tr] = -log10(minp1);
            J->out_max30[tr] = -log10(minp30);
            J->out_maxfull[tr] = -log10(minpn);
        }
    }

    for (int k = 0; k < K; k++) free(lists[k]);
    free(lists);
    free(cap);
    free(cnt);
    return NULL;
}

void run_t2_trials(
    int N_ev, const double *ev_ra, const double *ev_dec, const double *ev_cosd,
    const double *ev_sigma, const double *ev_mjd, const uint8_t *ev_keep,
    int K, const double *src_ra, const double *src_dec, const double *src_cosd,
    int n_trials, int scramble, uint64_t seed, int mode,
    const float *sun_xyz, const float *moon_xyz, float cos_sm_cut,
    int32_t *out_n, int32_t *out_P1, int32_t *out_P30, int32_t *out_Pfull,
    int32_t *out_m1, int32_t *out_m30,
    const double *mean_P1, const double *mean_P30, const double *mean_Pfull,
    int MMAX, const double *p_m1, const double *p_m30, int NMAX, const double *p_n,
    double *out_sum1, double *out_sum30, double *out_sumfull,
    double *out_max1, double *out_max30, double *out_maxfull
) {
    (void)src_cosd;
    SrcGrid *g = build_src_grid(K, src_ra, src_dec);
    int max_t = (K > 5000) ? 4 : MAX_THREADS;
    int nt = n_trials < max_t ? n_trials : max_t;
    if (nt < 1) nt = 1;
    pthread_t th[MAX_THREADS];
    T2Job jobs[MAX_THREADS];
    for (int t = 0; t < nt; t++) {
        jobs[t] = (T2Job){
            t, nt, N_ev, K, n_trials, scramble, mode, MMAX, NMAX, seed, g,
            ev_ra, ev_dec, ev_cosd, ev_sigma, ev_mjd, ev_keep,
            sun_xyz, moon_xyz, cos_sm_cut,
            out_n, out_P1, out_P30, out_Pfull, out_m1, out_m30,
            mean_P1, mean_P30, mean_Pfull, p_m1, p_m30, p_n,
            out_sum1, out_sum30, out_sumfull, out_max1, out_max30, out_maxfull
        };
        if (nt == 1) t2_worker(&jobs[0]);
        else pthread_create(&th[t], NULL, t2_worker, &jobs[t]);
    }
    if (nt > 1) {
        for (int t = 0; t < nt; t++) pthread_join(th[t], NULL);
    }
    free_src_grid(g);
}

/* ==================== 3. PER-STAR T1 (COMPACT 12-BYTE PairX, LOW RAM) ==================== */
typedef struct {
    float cX, Xm1;
    int32_t s;
} PairX;

typedef struct {
    int tid, n_threads;
    int N_ev, K, n_sdec, n_trials, scramble, summary_only;
    uint64_t seed;
    const SrcGrid *g;
    const int32_t *ev_season;
    const double *ev_ra, *ev_dec, *ev_cosd, *ev_sigma, *ev_invB, *Ns;
    const int16_t *ev_band, *ev_ebin;
    const int32_t *src_sdbin;
    const float *rtab20;
    const double *f_per_src;
    double *out_ns, *out_ts;
    int32_t *out_best_k;
} PerStarJob;

static void *per_star_worker(void *arg) {
    PerStarJob *J = (PerStarJob *)arg;
    const SrcGrid *g = J->g;
    const PackedSrc *psrc = g->psrc;
    int K = J->K;
    int n_sdec = J->n_sdec;
    const int stride_e = 97;
    const int stride_b = 20 * 97;

    int *cnt = (int *)calloc((size_t)K, sizeof(int));
    int *cap = (int *)malloc((size_t)K * sizeof(int));
    PairX **lists = (PairX **)malloc((size_t)K * sizeof(PairX *));
    double *grad0 = (double *)malloc((size_t)K * sizeof(double));
    for (int k = 0; k < K; k++) {
        cap[k] = 128;
        lists[k] = (PairX *)malloc((size_t)cap[k] * sizeof(PairX));
    }

    int max_buf = 4096;
    double *tmp_cX = (double *)malloc((size_t)max_buf * sizeof(double));
    double *tmp_Xm1 = (double *)malloc((size_t)max_buf * sizeof(double));

    for (int tr = J->tid; tr < J->n_trials; tr += J->n_threads) {
        memset(cnt, 0, (size_t)K * sizeof(int));
        for (int k = 0; k < K; k++) grad0[k] = -1.0;

        for (int i = 0; i < J->N_ev; i++) {
            double rai = J->scramble ? event_ra_scramble(J->seed, tr, i) : J->ev_ra[i];
            double deci = J->ev_dec[i];
            double cosdi = J->ev_cosd[i];
            double sig = J->ev_sigma[i];
            double R = NSIG_TRUNC * sig;
            float cosR = (float)cos(R);
            float inv_sig2 = (float)(1.0 / (sig * sig));
            double norm_invB = J->ev_invB[i] / (TWO_PI * sig * sig);
            float ex = (float)(cosdi * cos(rai));
            float ey = (float)(cosdi * sin(rai));
            float ez = (float)sin(deci);

            int s = J->ev_season[i];
            int eb_base = J->ev_band[i] * stride_e + J->ev_ebin[i];
            int s_rt_off = s * n_sdec * stride_b + eb_base;

            int b0 = (int)floor((deci - R + 0.5 * PI) / g->band_h);
            int b1 = (int)floor((deci + R + 0.5 * PI) / g->band_h);
            if (b0 < 0) b0 = 0;
            if (b1 >= NBAND_GRID) b1 = NBAND_GRID - 1;

            double dra_max;
            if (fabs(deci) + R >= 0.5 * PI) dra_max = PI;
            else {
                double ratio = sin(R) / cosdi;
                dra_max = (ratio >= 1.0) ? PI : asin(ratio);
            }

            for (int b = b0; b <= b1; b++) {
                int nr = g->nra[b];
                double width = TWO_PI / nr;
                int blo = (int)floor((rai - dra_max) / width) - 1;
                int bhi = (int)floor((rai + dra_max) / width) + 1;
                int nsteps = bhi - blo + 1;
                if (nsteps >= nr) { blo = 0; nsteps = nr; }
                int boff = g->band_off[b];
                for (int st = 0; st < nsteps; st++) {
                    int rb = (blo + st) % nr;
                    if (rb < 0) rb += nr;
                    int cid = boff + rb;
                    int c0 = g->cell_start[cid];
                    int c1 = g->cell_start[cid + 1];
                    for (int p = c0; p < c1; p++) {
                        float d = ex * psrc[p].sx + ey * psrc[p].sy + ez * psrc[p].sz;
                        if (d <= cosR) continue;
                        int k = psrc[p].k;
                        int idx_rt = s_rt_off + J->src_sdbin[k] * stride_b;
                        double X = (double)(expf((d - 1.0f) * inv_sig2) * J->rtab20[idx_rt]) * norm_invB;
                        if (X <= 0.0) continue;
                        double c_ks = J->f_per_src[k * N_SEASONS + s] / J->Ns[s];
                        grad0[k] += c_ks * X;
                        int c = cnt[k];
                        if (c >= cap[k]) {
                            cap[k] *= 2;
                            lists[k] = (PairX *)realloc(lists[k], (size_t)cap[k] * sizeof(PairX));
                        }
                        lists[k][c].cX = (float)c_ks;
                        lists[k][c].Xm1 = (float)(X - 1.0);
                        lists[k][c].s = s;
                        cnt[k] = c + 1;
                    }
                }
            }
        }

        double best_ts = 0.0, best_ns = 0.0;
        int32_t best_k = 0;
        for (int k = 0; k < K; k++) {
            double ns_hat = 0.0, ts_hat = 0.0;
            if (grad0[k] > 0.0) {
                int n = cnt[k];
                if (n > max_buf) {
                    max_buf = n * 2;
                    tmp_cX = (double *)realloc(tmp_cX, (size_t)max_buf * sizeof(double));
                    tmp_Xm1 = (double *)realloc(tmp_Xm1, (size_t)max_buf * sizeof(double));
                }
                int nnear_s[N_SEASONS];
                memset(nnear_s, 0, sizeof(nnear_s));
                PairX *L = lists[k];
                for (int j = 0; j < n; j++) {
                    tmp_cX[j] = L[j].cX;
                    tmp_Xm1[j] = L[j].Xm1;
                    nnear_s[L[j].s]++;
                }
                fit_ns_exact(n, tmp_cX, tmp_Xm1, J->Ns, &J->f_per_src[k * N_SEASONS], nnear_s,
                             &ns_hat, &ts_hat);
            }
            if (!J->summary_only) {
                J->out_ns[(size_t)tr * (size_t)K + (size_t)k] = ns_hat;
                J->out_ts[(size_t)tr * (size_t)K + (size_t)k] = ts_hat;
            } else if (ts_hat > best_ts) {
                best_ts = ts_hat;
                best_ns = ns_hat;
                best_k = k;
            }
        }
        if (J->summary_only) {
            J->out_ts[tr] = best_ts;
            J->out_ns[tr] = best_ns;
            if (J->out_best_k) J->out_best_k[tr] = best_k;
        }
    }

    free(tmp_cX);
    free(tmp_Xm1);
    free(grad0);
    for (int k = 0; k < K; k++) free(lists[k]);
    free(lists);
    free(cap);
    free(cnt);
    return NULL;
}

void run_per_star_t1(
    int N_ev, const int32_t *ev_season, const double *ev_ra, const double *ev_dec,
    const double *ev_cosd, const double *ev_sigma, const double *ev_invB,
    const int16_t *ev_band, const int16_t *ev_ebin, const double *Ns,
    int K, const double *src_ra, const double *src_dec, const double *src_cosd,
    const int32_t *src_sdbin, int n_sdec, const float *rtab20,
    const double *f_per_src, int n_trials, int scramble, uint64_t seed,
    int summary_only, double *out_ns, double *out_ts, int32_t *out_best_k
) {
    (void)src_cosd;
    SrcGrid *g = build_src_grid(K, src_ra, src_dec);
    int max_t = (K > 5000) ? 1 : 4;
    int nt = n_trials < max_t ? n_trials : max_t;
    if (nt < 1) nt = 1;
    pthread_t th[MAX_THREADS];
    PerStarJob jobs[MAX_THREADS];
    for (int t = 0; t < nt; t++) {
        jobs[t] = (PerStarJob){
            t, nt, N_ev, K, n_sdec, n_trials, scramble, summary_only, seed, g,
            ev_season, ev_ra, ev_dec, ev_cosd, ev_sigma, ev_invB, Ns,
            ev_band, ev_ebin, src_sdbin, rtab20, f_per_src, out_ns, out_ts, out_best_k
        };
        if (nt == 1) per_star_worker(&jobs[0]);
        else pthread_create(&th[t], NULL, per_star_worker, &jobs[t]);
    }
    if (nt > 1) {
        for (int t = 0; t < nt; t++) pthread_join(th[t], NULL);
    }
    free_src_grid(g);
}
