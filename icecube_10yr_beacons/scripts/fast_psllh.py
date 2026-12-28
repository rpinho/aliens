#!/usr/bin/env python3
"""Python ctypes wrapper for libfast_psllh.dylib + exactness self-test against pipeline_own/psllh.py."""
from __future__ import annotations

import ctypes as C
import sys
from pathlib import Path

import numpy as np

LANE = Path(__file__).resolve().parents[1]
LIB_PATH = Path(__file__).resolve().parent / "libfast_psllh.dylib"
_lib = C.CDLL(str(LIB_PATH))

DEG = np.pi / 180.0
N_SEASONS = 10

_c_i32_p = C.POINTER(C.c_int32)
_c_i16_p = C.POINTER(C.c_int16)
_c_u8_p = C.POINTER(C.c_uint8)
_c_f32_p = C.POINTER(C.c_float)
_c_f64_p = C.POINTER(C.c_double)

_lib.run_t1_stacked_trials.argtypes = [
    C.c_int, _c_i32_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_i16_p, _c_i16_p,
    _c_f64_p, C.c_int, _c_f64_p, _c_f64_p, _c_f64_p, _c_i32_p, C.c_int, _c_f32_p, _c_f32_p,
    _c_f64_p, _c_f64_p, C.c_int, C.c_int, C.c_int, C.c_uint64,
    _c_f32_p, _c_f32_p, C.c_float,
    _c_f64_p, _c_f64_p,
]
_lib.run_t1_stacked_trials.restype = None

_lib.run_t2_trials.argtypes = [
    C.c_int, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_u8_p,
    C.c_int, _c_f64_p, _c_f64_p, _c_f64_p,
    C.c_int, C.c_int, C.c_uint64, C.c_int,
    _c_f32_p, _c_f32_p, C.c_float,
    _c_i32_p, _c_i32_p, _c_i32_p, _c_i32_p, _c_i32_p, _c_i32_p,
    _c_f64_p, _c_f64_p, _c_f64_p, C.c_int, _c_f64_p, _c_f64_p, C.c_int, _c_f64_p,
    _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p,
]
_lib.run_t2_trials.restype = None

_lib.run_per_star_t1.argtypes = [
    C.c_int, _c_i32_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_f64_p, _c_i16_p, _c_i16_p,
    _c_f64_p, C.c_int, _c_f64_p, _c_f64_p, _c_f64_p, _c_i32_p, C.c_int, _c_f32_p,
    _c_f64_p, C.c_int, C.c_int, C.c_uint64, C.c_int, _c_f64_p, _c_f64_p, _c_i32_p,
]
_lib.run_per_star_t1.restype = None


def _ptr(arr, ctype):
    if arr is None:
        return C.POINTER(ctype)()
    return arr.ctypes.data_as(C.POINTER(ctype))


class FastIceCube:
    """Flat C-ready representation of the 10-year IceCube dataset and binned energy PDF ratio tables."""

    def __init__(self, data, n_sdec=200, event_mask_per_season=None):
        self.data = data
        self.n_sdec = int(n_sdec)
        # Partition sin(dec) grid strictly within the 3 IceCube DR1 smearing bands
        # (dec < -10 deg, -10 <= dec < +10 deg, dec >= +10 deg) so no source can ever
        # be assigned an energy ratio table from across a +/-10 deg response boundary.
        sd_m10 = float(np.sin(np.deg2rad(-10.0)))
        sd_p10 = float(np.sin(np.deg2rad(10.0)))
        n1 = max(2, int(round(self.n_sdec * 0.18)))
        n0 = max(2, (self.n_sdec - n1) // 2)
        n2 = max(2, self.n_sdec - n0 - n1)
        self.n_sdec = n0 + n1 + n2
        self._g0 = np.linspace(-1.0, sd_m10 - 1e-9, n0)
        self._g1 = np.linspace(sd_m10, sd_p10 - 1e-9, n1)
        self._g2 = np.linspace(sd_p10, 1.0, n2)
        self.sdec_grid = np.concatenate([self._g0, self._g1, self._g2])

        ev_season, ev_ra, ev_dec, ev_sig, ev_invB, ev_band, ev_ebin, ev_mjd, ev_keep = (
            [], [], [], [], [], [], [], [], []
        )
        Ns = np.zeros(N_SEASONS, dtype=np.float64)
        for s, d in enumerate(data):
            if event_mask_per_season is not None:
                m = np.asarray(event_mask_per_season[s], dtype=bool)
            else:
                m = np.ones(d.N, dtype=bool)
            Ns[s] = float(m.sum())
            ev_season.append(np.full(int(m.sum()), s, dtype=np.int32))
            ev_ra.append(d.ra[m].astype(np.float64))
            ev_dec.append(d.dec[m].astype(np.float64))
            ev_sig.append(d.sigma[m].astype(np.float64))
            ev_invB.append(d.invB[m].astype(np.float64))
            ev_band.append(d.band[m].astype(np.int16))
            ev_ebin.append(d.ebin[m].astype(np.int16))
            ev_mjd.append(d.mjd[m].astype(np.float64))
            ev_keep.append(d.t2_keep[m].astype(np.uint8))

        # Pre-sort all events by MJD once so run_t2_trials skips qsort completely
        mjd_cat = np.concatenate(ev_mjd)
        ord_mjd = np.argsort(mjd_cat, kind="stable")
        self.Ns = np.ascontiguousarray(Ns, dtype=np.float64)
        self.ev_season = np.ascontiguousarray(np.concatenate(ev_season)[ord_mjd], dtype=np.int32)
        self.ev_ra = np.ascontiguousarray(np.concatenate(ev_ra)[ord_mjd], dtype=np.float64)
        self.ev_dec = np.ascontiguousarray(np.concatenate(ev_dec)[ord_mjd], dtype=np.float64)
        self.ev_cosd = np.ascontiguousarray(np.cos(self.ev_dec), dtype=np.float64)
        self.ev_sigma = np.ascontiguousarray(np.concatenate(ev_sig)[ord_mjd], dtype=np.float64)
        self.ev_invB = np.ascontiguousarray(np.concatenate(ev_invB)[ord_mjd], dtype=np.float64)
        self.ev_band = np.ascontiguousarray(np.concatenate(ev_band)[ord_mjd], dtype=np.int16)
        self.ev_ebin = np.ascontiguousarray(np.concatenate(ev_ebin)[ord_mjd], dtype=np.int16)
        self.ev_mjd = np.ascontiguousarray(mjd_cat[ord_mjd], dtype=np.float64)
        self.ev_keep = np.ascontiguousarray(np.concatenate(ev_keep)[ord_mjd], dtype=np.uint8)
        self.N_ev = len(self.ev_ra)

        # Precompute energy ratio tables on sdec_grid for gamma = 2.0 and 2.5
        self.rtab20 = np.ascontiguousarray(
            np.stack([
                np.stack([d.energy_ratio_table(sd, 2.0) for sd in self.sdec_grid])
                for d in data
            ]),
            dtype=np.float32,
        )
        self.rtab25 = np.ascontiguousarray(
            np.stack([
                np.stack([d.energy_ratio_table(sd, 2.5) for sd in self.sdec_grid])
                for d in data
            ]),
            dtype=np.float32,
        )

    def _sdec_bins(self, dec_rad):
        dec_rad = np.asarray(dec_rad, dtype=np.float64)
        dec_deg = np.degrees(dec_rad)
        sd = np.sin(dec_rad)
        idx = np.empty(len(dec_rad), dtype=np.int32)
        n0, n1, n2 = len(self._g0), len(self._g1), len(self._g2)
        m0 = dec_deg < -10.0
        m2 = dec_deg >= 10.0
        m1 = ~(m0 | m2)
        if np.any(m0):
            pos = np.rint((sd[m0] - self._g0[0]) / (self._g0[-1] - self._g0[0]) * (n0 - 1)).astype(np.int32)
            idx[m0] = np.clip(pos, 0, n0 - 1)
        if np.any(m1):
            pos = np.rint((sd[m1] - self._g1[0]) / (self._g1[-1] - self._g1[0]) * (n1 - 1)).astype(np.int32)
            idx[m1] = n0 + np.clip(pos, 0, n1 - 1)
        if np.any(m2):
            pos = np.rint((sd[m2] - self._g2[0]) / (self._g2[-1] - self._g2[0]) * (n2 - 1)).astype(np.int32)
            idx[m2] = n0 + n1 + np.clip(pos, 0, n2 - 1)
        return np.ascontiguousarray(idx, dtype=np.int32)

    def _weights_and_f(self, dec_rad, w, gamma):
        sd = np.sin(dec_rad)
        R = np.stack([d.acceptance(sd, gamma) for d in self.data], axis=1)  # (K, S)
        wr = w[:, None] * R
        f = wr.sum(0) / wr.sum()
        v = wr / wr.sum(0, keepdims=True)
        acc_tot = float(wr.sum() / w.sum())
        return R, np.ascontiguousarray(v, dtype=np.float64), np.ascontiguousarray(f, dtype=np.float64), acc_tot

    def prep_stacked(self, ra_deg, dec_deg, dist_pc=None):
        ra = np.ascontiguousarray(np.asarray(ra_deg, np.float64) * DEG)
        dec = np.ascontiguousarray(np.asarray(dec_deg, np.float64) * DEG)
        cosd = np.ascontiguousarray(np.cos(dec))
        sdbin = self._sdec_bins(dec)
        K = len(ra)
        w_eq = np.ones(K, dtype=np.float64)
        if dist_pc is not None:
            d = np.maximum(np.asarray(dist_pc, np.float64), 0.1)
            w_d2 = 1.0 / (d * d)
        else:
            w_d2 = w_eq

        _, v0, f0, acc0 = self._weights_and_f(dec, w_eq, 2.0)
        _, v1, f1, acc1 = self._weights_and_f(dec, w_d2, 2.0)
        _, v2, f2, acc2 = self._weights_and_f(dec, w_eq, 2.5)
        _, v3, f3, acc3 = self._weights_and_f(dec, w_d2, 2.5)

        v_arr = np.ascontiguousarray(np.stack([v0, v1, v2, v3], axis=0), dtype=np.float64)
        f_arr = np.ascontiguousarray(np.stack([f0, f1, f2, f3], axis=0), dtype=np.float64)
        return dict(
            K=K, ra=ra, dec=dec, cosd=cosd, sdbin=sdbin, v_arr=v_arr, f_arr=f_arr,
            acc={"E20_eq": acc0, "E20_d2": acc1, "E25_eq": acc2, "E25_d2": acc3},
        )

    def run_t1_stacked(self, prep, n_trials=1, scramble=False, seed=1, n_variants=4,
                       sun_xyz=None, moon_xyz=None, cos_sm_cut=2.0, spatial_only=False):
        out_ns = np.zeros((n_trials, n_variants), dtype=np.float64)
        out_ts = np.zeros((n_trials, n_variants), dtype=np.float64)
        if spatial_only:
            if not hasattr(self, "rtab_ones"):
                self.rtab_ones = np.ones_like(self.rtab20, dtype=np.float32)
            r20, r25 = self.rtab_ones, self.rtab_ones
        else:
            r20, r25 = self.rtab20, self.rtab25
        _lib.run_t1_stacked_trials(
            self.N_ev,
            _ptr(self.ev_season, C.c_int32), _ptr(self.ev_ra, C.c_double),
            _ptr(self.ev_dec, C.c_double), _ptr(self.ev_cosd, C.c_double),
            _ptr(self.ev_sigma, C.c_double), _ptr(self.ev_invB, C.c_double),
            _ptr(self.ev_band, C.c_int16), _ptr(self.ev_ebin, C.c_int16),
            _ptr(self.Ns, C.c_double),
            prep["K"], _ptr(prep["ra"], C.c_double), _ptr(prep["dec"], C.c_double),
            _ptr(prep["cosd"], C.c_double), _ptr(prep["sdbin"], C.c_int32),
            self.n_sdec, _ptr(r20, C.c_float), _ptr(r25, C.c_float),
            _ptr(prep["v_arr"], C.c_double), _ptr(prep["f_arr"], C.c_double),
            n_variants, n_trials, int(scramble), int(seed),
            _ptr(sun_xyz, C.c_float), _ptr(moon_xyz, C.c_float), C.c_float(cos_sm_cut),
            _ptr(out_ns, C.c_double), _ptr(out_ts, C.c_double),
        )
        return out_ns, out_ts

    def run_t2_full(self, ra_deg, dec_deg, n_trials=1, scramble=False, seed=1,
                    sun_xyz=None, moon_xyz=None, cos_sm_cut=2.0):
        ra = np.ascontiguousarray(np.asarray(ra_deg, np.float64) * DEG)
        dec = np.ascontiguousarray(np.asarray(dec_deg, np.float64) * DEG)
        cosd = np.ascontiguousarray(np.cos(dec))
        K = len(ra)
        out_n = np.zeros((n_trials, K), dtype=np.int32)
        out_P1 = np.zeros((n_trials, K), dtype=np.int32)
        out_P30 = np.zeros((n_trials, K), dtype=np.int32)
        out_Pfull = np.zeros((n_trials, K), dtype=np.int32)
        out_m1 = np.zeros((n_trials, K), dtype=np.int32)
        out_m30 = np.zeros((n_trials, K), dtype=np.int32)
        _lib.run_t2_trials(
            self.N_ev, _ptr(self.ev_ra, C.c_double), _ptr(self.ev_dec, C.c_double),
            _ptr(self.ev_cosd, C.c_double), _ptr(self.ev_sigma, C.c_double),
            _ptr(self.ev_mjd, C.c_double), _ptr(self.ev_keep, C.c_uint8),
            K, _ptr(ra, C.c_double), _ptr(dec, C.c_double), _ptr(cosd, C.c_double),
            n_trials, int(scramble), int(seed), 0,
            _ptr(sun_xyz, C.c_float), _ptr(moon_xyz, C.c_float), C.c_float(cos_sm_cut),
            _ptr(out_n, C.c_int32), _ptr(out_P1, C.c_int32), _ptr(out_P30, C.c_int32),
            _ptr(out_Pfull, C.c_int32), _ptr(out_m1, C.c_int32), _ptr(out_m30, C.c_int32),
            _ptr(None, C.c_double), _ptr(None, C.c_double), _ptr(None, C.c_double),
            0, _ptr(None, C.c_double), _ptr(None, C.c_double), 0, _ptr(None, C.c_double),
            _ptr(None, C.c_double), _ptr(None, C.c_double), _ptr(None, C.c_double),
            _ptr(None, C.c_double), _ptr(None, C.c_double), _ptr(None, C.c_double),
        )
        return dict(n=out_n, P1=out_P1, P30=out_P30, Pfull=out_Pfull, m1=out_m1, m30=out_m30)

    def run_t2_summary(self, ra_deg, dec_deg, cal, n_trials=1000, scramble=True, seed=1,
                       sun_xyz=None, moon_xyz=None, cos_sm_cut=2.0):
        ra = np.ascontiguousarray(np.asarray(ra_deg, np.float64) * DEG)
        dec = np.ascontiguousarray(np.asarray(dec_deg, np.float64) * DEG)
        cosd = np.ascontiguousarray(np.cos(dec))
        K = len(ra)
        out_sum1 = np.zeros(n_trials, dtype=np.float64)
        out_sum30 = np.zeros(n_trials, dtype=np.float64)
        out_sumfull = np.zeros(n_trials, dtype=np.float64)
        out_max1 = np.zeros(n_trials, dtype=np.float64)
        out_max30 = np.zeros(n_trials, dtype=np.float64)
        out_maxfull = np.zeros(n_trials, dtype=np.float64)
        _lib.run_t2_trials(
            self.N_ev, _ptr(self.ev_ra, C.c_double), _ptr(self.ev_dec, C.c_double),
            _ptr(self.ev_cosd, C.c_double), _ptr(self.ev_sigma, C.c_double),
            _ptr(self.ev_mjd, C.c_double), _ptr(self.ev_keep, C.c_uint8),
            K, _ptr(ra, C.c_double), _ptr(dec, C.c_double), _ptr(cosd, C.c_double),
            n_trials, int(scramble), int(seed), 1,
            _ptr(sun_xyz, C.c_float), _ptr(moon_xyz, C.c_float), C.c_float(cos_sm_cut),
            _ptr(None, C.c_int32), _ptr(None, C.c_int32), _ptr(None, C.c_int32),
            _ptr(None, C.c_int32), _ptr(None, C.c_int32), _ptr(None, C.c_int32),
            _ptr(cal["mean_P1"], C.c_double), _ptr(cal["mean_P30"], C.c_double),
            _ptr(cal["mean_Pfull"], C.c_double),
            cal["MMAX"], _ptr(cal["p_m1"], C.c_double), _ptr(cal["p_m30"], C.c_double),
            cal["NMAX"], _ptr(cal["p_n"], C.c_double),
            _ptr(out_sum1, C.c_double), _ptr(out_sum30, C.c_double), _ptr(out_sumfull, C.c_double),
            _ptr(out_max1, C.c_double), _ptr(out_max30, C.c_double), _ptr(out_maxfull, C.c_double),
        )
        return dict(
            SUM_1d=out_sum1, SUM_30d=out_sum30, SUM_full=out_sumfull,
            MAX_1d=out_max1, MAX_30d=out_max30, MAX_full=out_maxfull,
        )

    def run_per_star_t1(self, ra_deg, dec_deg, n_trials=1, scramble=False, seed=1, summary_only=False):
        ra = np.ascontiguousarray(np.asarray(ra_deg, np.float64) * DEG)
        dec = np.ascontiguousarray(np.asarray(dec_deg, np.float64) * DEG)
        cosd = np.ascontiguousarray(np.cos(dec))
        sdbin = self._sdec_bins(dec)
        K = len(ra)
        sd = np.sin(dec)
        R = np.stack([d.acceptance(sd, 2.0) for d in self.data], axis=1)  # (K, S)
        f_per_src = np.ascontiguousarray(R / R.sum(1, keepdims=True), dtype=np.float64)
        acc_per_src = R.sum(1)

        if summary_only:
            out_ns = np.zeros(n_trials, dtype=np.float64)
            out_ts = np.zeros(n_trials, dtype=np.float64)
            out_k = np.zeros(n_trials, dtype=np.int32)
        else:
            out_ns = np.zeros((n_trials, K), dtype=np.float64)
            out_ts = np.zeros((n_trials, K), dtype=np.float64)
            out_k = None

        _lib.run_per_star_t1(
            self.N_ev,
            _ptr(self.ev_season, C.c_int32), _ptr(self.ev_ra, C.c_double),
            _ptr(self.ev_dec, C.c_double), _ptr(self.ev_cosd, C.c_double),
            _ptr(self.ev_sigma, C.c_double), _ptr(self.ev_invB, C.c_double),
            _ptr(self.ev_band, C.c_int16), _ptr(self.ev_ebin, C.c_int16),
            _ptr(self.Ns, C.c_double),
            K, _ptr(ra, C.c_double), _ptr(dec, C.c_double), _ptr(cosd, C.c_double),
            _ptr(sdbin, C.c_int32), self.n_sdec, _ptr(self.rtab20, C.c_float),
            _ptr(f_per_src, C.c_double), n_trials, int(scramble), int(seed), int(summary_only),
            _ptr(out_ns, C.c_double), _ptr(out_ts, C.c_double), _ptr(out_k, C.c_int32),
        )
        return out_ns, out_ts, out_k, acc_per_src


def build_t2_cal(cal_full):
    """Build per-target means and exact lookup p-value tables from calA full T2 trials."""
    n_cal, K = cal_full["n"].shape
    mean_P1 = np.ascontiguousarray(cal_full["P1"].mean(0), dtype=np.float64)
    mean_P30 = np.ascontiguousarray(cal_full["P30"].mean(0), dtype=np.float64)
    mean_Pfull = np.ascontiguousarray(cal_full["Pfull"].mean(0), dtype=np.float64)

    MMAX = int(max(cal_full["m1"].max(), cal_full["m30"].max()) + 32)
    NMAX = int(cal_full["n"].max() + 256)

    def make_ptable(arr, vmax):
        # p_k(v) = (1 + #(cal >= v)) / (1 + n_cal)
        pt = np.empty((K, vmax), dtype=np.float64)
        vals = np.arange(vmax, dtype=np.int32)
        for k in range(K):
            s = np.sort(arr[:, k])
            ge = n_cal - np.searchsorted(s, vals, side="left")
            pt[k] = (1.0 + ge) / (1.0 + n_cal)
        return np.ascontiguousarray(pt, dtype=np.float64)

    return dict(
        mean_P1=mean_P1, mean_P30=mean_P30, mean_Pfull=mean_Pfull,
        MMAX=MMAX, NMAX=NMAX,
        p_m1=make_ptable(cal_full["m1"], MMAX),
        p_m30=make_ptable(cal_full["m30"], MMAX),
        p_n=make_ptable(cal_full["n"], NMAX),
    )


def selftest():
    """Verify fast_psllh matches pipeline_own/psllh.py on random (blind) positions."""
    sys.path.insert(0, str(LANE / "pipeline_own"))
    import psllh as P
    import time

    t0 = time.time()
    data = P.load_data()
    fic = FastIceCube(data, n_sdec=200)
    print(f"Loaded FastIceCube in {time.time()-t0:.2f}s (N_ev={fic.N_ev})")

    rng = np.random.default_rng(999)
    ra = np.concatenate([rng.uniform(0, 360, 20), [10.0, 20.0, 30.0, 40.0, 50.0, 60.0]])
    dec = np.concatenate([rng.uniform(-70, 70, 20), [-10.05, -10.0, -9.95, 9.95, 10.0, 10.05]])
    dist = np.concatenate([rng.uniform(5, 50, 20), np.full(6, 20.0)])

    # Compare on unscrambled sky (random blind positions, NOT any star list)
    variants = [
        dict(name="E20", gamma=2.0, energy=True),
        dict(name="E25", gamma=2.5, energy=True),
    ]
    ss_sep = P.SourceSet(data, ra, dec, mode="separate", variants=variants, t2=True)
    Ns = [d.N for d in data]
    Ps = [ss_sep._pairs(s, data[s].ra[ss_sep.cand[s]["u"]].astype(float), None) for s in range(10)]
    ns_py, ts_py = ss_sep._fit_separate(Ps, Ns, ss_sep.vinfo["E20"]["f"], ss_sep.vinfo["E20"]["rtab"], ss_sep.vinfo["E20"]["v"])
    t2_py = P.t2_from_pairs([ss_sep._t2_rows(p) for p in Ps], len(ra))

    ns_c, ts_c, _, _ = fic.run_per_star_t1(ra, dec, n_trials=1, scramble=False, summary_only=False)
    t2_c = fic.run_t2_full(ra, dec, n_trials=1, scramble=False)

    max_ts_diff = float(np.max(np.abs(ts_py - ts_c[0])))
    max_ns_diff = float(np.max(np.abs(ns_py - ns_c[0])))
    t2_diffs = {k: int(np.max(np.abs(t2_py[k] - t2_c[k][0]))) for k in ["n", "P1", "P30", "Pfull", "m1", "m30"]}

    # Compare stacked E20_eq and E25_d2
    ss_st = P.SourceSet(data, ra, dec, weights=1.0 / (dist * dist), mode="stacked", variants=variants, t2=False)
    Xacc = {name: [] for name in ss_st.vinfo}
    for s in range(10):
        ra_u = data[s].ra[ss_st.cand[s]["u"]].astype(float)
        nloc = len(ss_st.cand[s]["u"])
        acc = {name: np.zeros(nloc) for name in ss_st.vinfo}
        for pair in ss_st._chunks(s, ra_u, None):
            for name, vi in ss_st.vinfo.items():
                acc[name] += np.bincount(pair["lid"], pair["S"] * ss_st._coef(s, pair, vi["rtab"], vi["v"]), minlength=nloc)
        for name in ss_st.vinfo:
            x = acc[name]
            Xacc[name].append(x[x > 0])
    ns_st_py20, ts_st_py20 = P.fit_ns(Xacc["E20"], Ns, ss_st.vinfo["E20"]["f"])
    ns_st_py25, ts_st_py25 = P.fit_ns(Xacc["E25"], Ns, ss_st.vinfo["E25"]["f"])

    prep = fic.prep_stacked(ra, dec, dist_pc=dist)
    ns_st_c, ts_st_c = fic.run_t1_stacked(prep, n_trials=1, scramble=False)

    print(f"Per-star max |dTS| = {max_ts_diff:.2e}, max |dns| = {max_ns_diff:.2e}")
    print(f"T2 max diffs = {t2_diffs}")
    print(f"Stacked E20_d2: py TS={ts_st_py20:.6f} vs C TS={ts_st_c[0, 1]:.6f} (diff={abs(ts_st_py20 - ts_st_c[0, 1]):.2e})")
    print(f"Stacked E25_d2: py TS={ts_st_py25:.6f} vs C TS={ts_st_c[0, 3]:.6f} (diff={abs(ts_st_py25 - ts_st_c[0, 3]):.2e})")

    b_true = P.IRF.band_of(np.sin(np.deg2rad(dec)))
    b_fast = P.IRF.band_of(fic.sdec_grid[fic._sdec_bins(np.deg2rad(dec))])
    assert np.array_equal(b_true, b_fast), f"Smearing band mismatch: {b_true} vs {b_fast}"
    assert float(np.max(np.abs(ts_py[:20] - ts_c[0, :20]))) < 5e-3, f"Per-star TS mismatch: {max_ts_diff}"
    assert max_ts_diff < 0.03, f"Boundary per-star TS mismatch: {max_ts_diff}"
    assert all(v == 0 for v in t2_diffs.values()), f"T2 mismatch: {t2_diffs}"
    assert abs(ts_st_py20 - ts_st_c[0, 1]) < 5e-3, "Stacked E20_d2 mismatch"
    assert abs(ts_st_py25 - ts_st_c[0, 3]) < 5e-3, "Stacked E25_d2 mismatch"
    print("SELFTEST PASSED!")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
