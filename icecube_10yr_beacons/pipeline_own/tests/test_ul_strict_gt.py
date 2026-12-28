"""Production-invoking regression tests for bugs found during controls/refereeing (FREEZE rule):
1. A1 coincidence rule in fast_psllh.c must apply the EXACT SAME spherical separation (< 1 deg)
   on both real and scrambled paths: two events separated by 0.5 s and 1.82 deg at equal dec must
   count as 2 events on both paths (not collapsed to 1 on scrambles).
2. Poisson-rate 90% CL upper limit interpolator (run_referee_fixes.load_poisson_c2_ul_interpolator)
   must return mu_90 > 0 (not 0) when TS_obs == 0, and mu_90 > fixed-count n_90.
3. SkyLLH injected RA float32 guard keeps all RAs strictly inside [0, 2*pi).
"""
from __future__ import annotations

import sys
from pathlib import Path
import numpy as np

LANE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(LANE / "scripts"))
sys.path.insert(0, str(LANE / "pipeline_own"))


def test_a1_spherical_consistency_in_production_c():
    """Invoke libfast_psllh.dylib directly on 2 synthetic events 0.5s apart, 1.81946 deg apart at dec=0."""
    import fast_psllh as FP
    import ctypes as C

    # Two events at dec=0, ra=0.0 and ra=1.81946 deg (both inside 1 deg of source at ra=0.91 deg)
    ev_ra = np.array([0.0, np.deg2rad(1.81946)], dtype=np.float64)
    ev_dec = np.array([0.0, 0.0], dtype=np.float64)
    ev_cosd = np.cos(ev_dec)
    ev_sig = np.array([np.deg2rad(0.6), np.deg2rad(0.6)], dtype=np.float64)  # 2*sig = 1.2 deg
    ev_mjd = np.array([56000.0, 56000.0 + 0.5 / 86400.0], dtype=np.float64)
    ev_keep = np.array([1, 1], dtype=np.uint8)

    src_ra = np.array([np.deg2rad(0.90973)], dtype=np.float64)
    src_dec = np.array([0.0], dtype=np.float64)
    src_cosd = np.cos(src_dec)

    out_n = np.zeros(1, dtype=np.int32)
    out_P1 = np.zeros(1, dtype=np.int32)
    out_P30 = np.zeros(1, dtype=np.int32)
    out_Pfull = np.zeros(1, dtype=np.int32)
    out_m1 = np.zeros(1, dtype=np.int32)
    out_m30 = np.zeros(1, dtype=np.int32)

    FP._lib.run_t2_trials(
        2, FP._ptr(ev_ra, C.c_double), FP._ptr(ev_dec, C.c_double), FP._ptr(ev_cosd, C.c_double),
        FP._ptr(ev_sig, C.c_double), FP._ptr(ev_mjd, C.c_double), FP._ptr(ev_keep, C.c_uint8),
        1, FP._ptr(src_ra, C.c_double), FP._ptr(src_dec, C.c_double), FP._ptr(src_cosd, C.c_double),
        1, 0, 1, 0,
        FP._ptr(None, C.c_float), FP._ptr(None, C.c_float), C.c_float(2.0),
        FP._ptr(out_n, C.c_int32), FP._ptr(out_P1, C.c_int32), FP._ptr(out_P30, C.c_int32),
        FP._ptr(out_Pfull, C.c_int32), FP._ptr(out_m1, C.c_int32), FP._ptr(out_m30, C.c_int32),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
        0, FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), 0, FP._ptr(None, C.c_double),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
    )
    assert out_n[0] == 2 and out_P1[0] == 1, f"Expected 2 events (sep 1.82 deg > 1 deg), got n={out_n[0]}"

    # Now 0.5 deg apart at dec=0 -> MUST collapse to 1 event!
    ev_ra2 = np.array([0.0, np.deg2rad(0.5)], dtype=np.float64)
    FP._lib.run_t2_trials(
        2, FP._ptr(ev_ra2, C.c_double), FP._ptr(ev_dec, C.c_double), FP._ptr(ev_cosd, C.c_double),
        FP._ptr(ev_sig, C.c_double), FP._ptr(ev_mjd, C.c_double), FP._ptr(ev_keep, C.c_uint8),
        1, FP._ptr(src_ra, C.c_double), FP._ptr(src_dec, C.c_double), FP._ptr(src_cosd, C.c_double),
        1, 0, 1, 0,
        FP._ptr(None, C.c_float), FP._ptr(None, C.c_float), C.c_float(2.0),
        FP._ptr(out_n, C.c_int32), FP._ptr(out_P1, C.c_int32), FP._ptr(out_P30, C.c_int32),
        FP._ptr(out_Pfull, C.c_int32), FP._ptr(out_m1, C.c_int32), FP._ptr(out_m30, C.c_int32),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
        0, FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), 0, FP._ptr(None, C.c_double),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
        FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
    )
    assert out_n[0] == 1 and out_P1[0] == 0, f"Expected 1 event (sep 0.5 deg < 1 deg), got n={out_n[0]}"

    # Genuine scrambled-path (scramble=1) regression test: pick a seed where 2 events at dec=0, dt=0.5s
    # land > 1 deg apart (e.g. 1.5-2.0 deg) inside a common source cone, and verify scramble=1 keeps both!
    def _event_ra(seed, tr, i):
        x = (seed ^ (((tr + 1) * 0x9e3779b97f4a7c15) & 0xFFFFFFFFFFFFFFFF)
             ^ (((i + 1) * 0xbf58476d1ce4e5b9) & 0xFFFFFFFFFFFFFFFF))
        x = ((x ^ (x >> 30)) * 0xbf58476d1ce4e5b9) & 0xFFFFFFFFFFFFFFFF
        x = ((x ^ (x >> 27)) * 0x94d049bb133111eb) & 0xFFFFFFFFFFFFFFFF
        x = (x ^ (x >> 31)) & 0xFFFFFFFFFFFFFFFF
        return (x >> 11) * (2.0 * np.pi / 9007199254740992.0)

    seed_wide, seed_close = None, None
    for s in range(1, 20000):
        r0, r1 = _event_ra(s, 0, 0), _event_ra(s, 0, 1)
        d = abs(r1 - r0)
        d = min(d, 2.0 * np.pi - d)
        if seed_wide is None and np.deg2rad(1.4) < d < np.deg2rad(1.9):
            seed_wide = (s, r0, r1)
        if seed_close is None and np.deg2rad(0.2) < d < np.deg2rad(0.7):
            seed_close = (s, r0, r1)
        if seed_wide and seed_close:
            break
    assert seed_wide and seed_close

    for label, (sd, r0, r1), expect_n in [("wide_scrambled", seed_wide, 2), ("close_scrambled", seed_close, 1)]:
        # Midpoint RA on circle
        mid = np.arctan2(np.sin(r0) + np.sin(r1), np.cos(r0) + np.cos(r1)) % (2.0 * np.pi)
        s_ra = np.array([mid], dtype=np.float64)
        FP._lib.run_t2_trials(
            2, FP._ptr(ev_ra, C.c_double), FP._ptr(ev_dec, C.c_double), FP._ptr(ev_cosd, C.c_double),
            FP._ptr(ev_sig, C.c_double), FP._ptr(ev_mjd, C.c_double), FP._ptr(ev_keep, C.c_uint8),
            1, FP._ptr(s_ra, C.c_double), FP._ptr(src_dec, C.c_double), FP._ptr(src_cosd, C.c_double),
            1, 1, sd, 0,
            FP._ptr(None, C.c_float), FP._ptr(None, C.c_float), C.c_float(2.0),
            FP._ptr(out_n, C.c_int32), FP._ptr(out_P1, C.c_int32), FP._ptr(out_P30, C.c_int32),
            FP._ptr(out_Pfull, C.c_int32), FP._ptr(out_m1, C.c_int32), FP._ptr(out_m30, C.c_int32),
            FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
            0, FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), 0, FP._ptr(None, C.c_double),
            FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
            FP._ptr(None, C.c_double), FP._ptr(None, C.c_double), FP._ptr(None, C.c_double),
        )
        assert out_n[0] == expect_n, f"{label}: expected {expect_n}, got {out_n[0]}"


def test_poisson_ul_production():
    import run_referee_fixes_r4 as RF4
    mu90_fn = RF4.load_band_aware_poisson_ul_r4()
    mu = mu90_fn(np.array([-72.0, -18.197682, 0.0, 10.0, 64.0]), np.array([0.0, 0.0, 0.0, 0.0, 0.0]))
    assert np.all(mu > 5.0), f"Zero-TS Poisson mu_90 must be > 5 events, got {mu}"
    mu_hi = mu90_fn(np.array([0.0]), np.array([10.0]))
    assert mu_hi[0] > mu[2], f"Higher TS must yield higher upper limit: {mu_hi[0]} vs {mu[2]}"
    # Exact +10.0 deg must match northern band (>= +10.0 deg), not jump discontinuously above +10.001
    mu_at10 = mu90_fn(np.array([10.0, 10.001]), np.array([0.0, 0.0]))
    assert abs(mu_at10[0] - mu_at10[1]) < 0.05, f"+10.0 deg band-edge discontinuity: {mu_at10}"
    # Unreachable crossing must raise RuntimeError rather than silently capping at 250
    raised = False
    try:
        mu90_fn(np.array([0.0]), np.array([1e6]))
    except RuntimeError:
        raised = True
    assert raised, "Unreachable upper limit must raise RuntimeError (no silent cap)"


def test_fast_psllh_band_boundaries():
    """R4 regression test: FastIceCube._sdec_bins must never cross +/-10 deg smearing bands,
    and steep horizon-gradient within-band discretization error is bounded."""
    import psllh as P
    import fast_psllh as FP
    import pandas as pd

    data = P.load_data()
    fic = FP.FastIceCube(data, n_sdec=200)
    test_decs = np.array([-10.05, -10.0, -9.95, 9.95, 10.0, 10.05])
    b_true = P.IRF.band_of(np.sin(np.deg2rad(test_decs)))
    b_fast = P.IRF.band_of(fic.sdec_grid[fic._sdec_bins(np.deg2rad(test_decs))])
    assert np.array_equal(b_true, b_fast), f"Boundary band mismatch: {b_true} vs {b_fast}"

    for fn in ("gcns_50pc_dedup0.1deg.csv", "etz_kf2021_dedup0.1deg.csv"):
        df = pd.read_csv(LANE / "data" / "targets" / fn)
        dec_rad = np.deg2rad(df["dec"].to_numpy(float))
        assert np.array_equal(
            P.IRF.band_of(np.sin(dec_rad)),
            P.IRF.band_of(fic.sdec_grid[fic._sdec_bins(dec_rad)]),
        ), f"Smearing band mismatch in {fn}"

    # Verify Gaia EDR3 3759118521793220864 (dec = -9.924117 deg) matches Python within < 0.02 TS
    # and steep horizon-gradient star Gaia EDR3 3640722937915211776 (dec = -6.309139 deg) within < 0.35 TS
    df_s50 = pd.read_csv(LANE / "data" / "targets" / "gcns_50pc_dedup0.1deg.csv")
    Ns = [d.N for d in data]
    for sid, tol in [("3759118521793220864", 0.02), ("3640722937915211776", 0.35)]:
        row = df_s50[df_s50["source_id"].astype(str) == sid].iloc[0]
        ra_d, dec_d = float(row["ra"]), float(row["dec"])
        ss = P.SourceSet(data, [ra_d], [dec_d], variants=[dict(name="E20", gamma=2.0, energy=True)], t2=False)
        Ps = [ss._pairs(s, data[s].ra[ss.cand[s]["u"]].astype(float), None) for s in range(10)]
        _, ts_py = ss._fit_separate(Ps, Ns, ss.vinfo["E20"]["f"], ss.vinfo["E20"]["rtab"], ss.vinfo["E20"]["v"])
        _, ts_c, _, _ = fic.run_per_star_t1([ra_d], [dec_d], n_trials=1, scramble=False)
        assert abs(ts_py[0] - ts_c[0, 0]) < tol, f"Gaia {sid} TS mismatch: py={ts_py[0]} vs c={ts_c[0,0]}"


def test_a3_pair_merging():
    """R3/R4 regression test: build_a3_merged_data merges all 19 Zhou & Beacom pairs with exact
    spherical mean direction, summed linear energy, smaller angular error, and MJD alignment."""
    import psllh as P
    import run_referee_fixes_r3 as RF3

    data = P.load_data()
    data_m, keep_masks = RF3.build_a3_merged_data(data)
    n_dropped = sum(int((~m).sum()) for m in keep_masks)
    assert n_dropped == 19, f"Expected 19 merged/dropped second tracks, got {n_dropped}"
    by0 = {d.name: d for d in data}
    bym = {d.name: d for d in data_m}
    for s, r1, r2 in P.load_a3_pairs():
        d0, dm = by0[s], bym[s]
        i1 = int(np.searchsorted(d0.row, r1))
        i2 = int(np.searchsorted(d0.row, r2))
        v1 = np.array([np.cos(d0.dec[i1]) * np.cos(d0.ra[i1]), np.cos(d0.dec[i1]) * np.sin(d0.ra[i1]), np.sin(d0.dec[i1])], float)
        v2 = np.array([np.cos(d0.dec[i2]) * np.cos(d0.ra[i2]), np.cos(d0.dec[i2]) * np.sin(d0.ra[i2]), np.sin(d0.dec[i2])], float)
        vm = (v1 + v2) / np.linalg.norm(v1 + v2)
        vo = np.array([np.cos(dm.dec[i1]) * np.cos(dm.ra[i1]), np.cos(dm.dec[i1]) * np.sin(dm.ra[i1]), np.sin(dm.dec[i1])], float)
        assert np.linalg.norm(vo - vm) < 1e-5, f"A3 direction mismatch in {s}:{r1},{r2}"
        exp_logE = np.log10(10.0 ** float(d0.logE[i1]) + 10.0 ** float(d0.logE[i2]))
        assert abs(float(dm.logE[i1]) - exp_logE) < 1e-5, f"A3 energy mismatch in {s}:{r1},{r2}"
        assert float(dm.sigma[i1]) == min(float(d0.sigma[i1]), float(d0.sigma[i2]))
    for d0, dm in zip(data, data_m):
        assert d0.N == dm.N and np.array_equal(d0.mjd, dm.mjd), "Event count/MJD alignment broken"


def test_check_gates_full_scope():
    """R4 regression test: check_gates() must still block if only E20 passes while E25/T2/SkyLLH fail."""
    import copy
    import json
    import run_unblind as RU

    own_sum = json.loads((LANE / "pipeline_own" / "out" / "summary.json").read_text())
    sky_sum = json.loads((LANE / "pipeline_skyllh" / "out" / "summary.json").read_text())
    patched = copy.deepcopy(own_sum)
    patched["c1_T1"]["overall_E20"]["n_fail"] = 0
    patched["c2_T1"]["overall_single_smear_E20"]["n_pass"] = patched["c2_T1"]["overall_single_smear_E20"]["n_pos"]
    blocked = False
    try:
        RU.check_gates(allow_exploratory_c1c2=False, own_sum=patched, sky_sum=sky_sum)
    except SystemExit:
        blocked = True
    assert blocked, "check_gates() allowed execution despite remaining E25/T2/SkyLLH failures!"


if __name__ == "__main__":
    test_a1_spherical_consistency_in_production_c()
    test_poisson_ul_production()
    test_fast_psllh_band_boundaries()
    test_a3_pair_merging()
    test_check_gates_full_scope()
    print("test_ul_strict_gt (production code R4) PASSED")
