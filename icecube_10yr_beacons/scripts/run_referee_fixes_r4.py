#!/usr/bin/env python3
"""Referee Round 4 Final Remediation Script: resolves ALL remaining Round 3 defects cleanly.

Checkpoints every step to results/ckpt_r4/ and writes results/referee_fixes_r4.json.
  1. Enforces full C1/C2 gate check via run_unblind.check_gates() (requires --allow-exploratory-c1c2).
  2. Densifies C2 declination calibration inside -24..-10.5 deg (-22, -20, -18, -14, -12 deg;
     300 trials/n_inj on dense n_inj grid) and implements exact 1-sigma Wilson lower-bound
     band-aware Poisson-rate UL interpolator (exact +/-10 deg boundaries matching IRF.band_of,
     dynamic upper bracket expansion).
  3. Direct (no 200-point TS grid) Neyman interval coverage validation in BOTH Python and compiled C
     (FastIceCube with fixed band-aware _sdec_bins), including Gaia EDR3 3603247011795346560
     (Dec = -18.197682 deg, mu = 10) and Gaia EDR3 3294429586086462848 (Dec = +10.150264 deg, mu = 14).
  4. Regenerates per-star real-sky TS, post-trial max-TS scrambles (ETZ 2000, S50 100), and
     per_star_{s50,etz}.csv.gz using fixed FastIceCube + R4 band-aware UL interpolator.
  5. Regenerates all 10 stale C4/C5/A6 suites (C50_100_S50, C50_100_ETZ, RAND_S50, RAND_ETZ,
     S50_noGP, ETZ_noGP, ETZ_kf2021_now, ETZ_kp2020, ETZ_hp2016, ETZ_geometric) using the
     current fixed FastIceCube (spherical A1 + band-aware _sdec_bins) and updates results/ckpt/
     and results/unblind_results.json so uncached reproduction matches archived values exactly.
"""
from __future__ import annotations

import gc
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

LANE = Path(__file__).resolve().parents[1]
TARGETS = LANE / "data" / "targets"
RESULTS = LANE / "results"
CKPT_R3 = RESULTS / "ckpt_r3"
CKPT_R4 = RESULTS / "ckpt_r4"
CKPT_R4.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(LANE / "pipeline_own"))
sys.path.insert(0, str(LANE / "scripts"))

import psllh as P  # noqa: E402
import fast_psllh as FP  # noqa: E402
import run_unblind as RU  # noqa: E402

ERG_PER_TEV = 1.602176634
CM_PER_PC = 3.0856775814913673e18
FOUR_PI_PC2_ERG = 4.0 * np.pi * (CM_PER_PC ** 2) * ERG_PER_TEV
T1_NAMES = ["E20_eq", "E20_d2", "E25_eq", "E25_d2"]
T2_NAMES = ["SUM_1d", "SUM_30d", "SUM_full", "MAX_1d", "MAX_30d", "MAX_full"]
COMMON_SEED = 20261227

EXTRA_DECS_R3 = [-85.0, -10.5, -9.5, 9.5, 10.5, 85.0]
EXTRA_DECS_R4 = [-22.0, -20.0, -18.0, -14.0, -12.0]
N_INJ_R4 = [0, 3, 5, 7, 10, 14, 20, 30, 40, 80, 160]


def ckpt_load(name):
    p = CKPT_R4 / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def ckpt_save(name, obj):
    p = CKPT_R4 / f"{name}.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2))
    tmp.rename(p)


def build_extra_c2_r4(data):
    """Calibrate C2 smear E20 at 5 dense intra-band declinations in -24..-10.5 deg (300 trials/n_inj)."""
    cal_dir = CKPT_R4 / "c2_extra_r4"
    cal_dir.mkdir(exist_ok=True)
    for idx, dec in enumerate(EXTRA_DECS_R4):
        f = cal_dir / f"dec_{idx:02d}.npz"
        if f.exists():
            continue
        t0 = time.time()
        ra = 60.0 + 41.0 * idx
        ss = P.SourceSet(data, [ra], [dec], variants=[dict(name="E20", gamma=2.0, energy=True)], t2=False)
        n_trials = 300
        ts_arr = np.zeros((len(N_INJ_R4), n_trials), dtype=np.float64)
        for j, n in enumerate(N_INJ_R4):
            rng = np.random.default_rng(np.random.SeedSequence([20261227, 940, idx, n]))
            for t in range(n_trials):
                inj = P.make_injection(data, rng, ra, dec, n, gamma=2.0, mode="smear") if n > 0 else None
                r = ss.trial(rng, inj=inj, do_t2=False)
                ts_arr[j, t] = r["E20"][1][0]
        np.savez_compressed(f, dec=dec, n_inj=np.array(N_INJ_R4), E20_ts=ts_arr)
        print(f"  [c2_extra_r4 dec={dec:+6.1f}] done in {time.time()-t0:.1f}s", flush=True)


def _wilson_lower(k_pass, n_tr, z=1.0):
    """Exact Wilson lower confidence bound at z sigma for binomial passing fraction k_pass / n_tr."""
    p = np.asarray(k_pass, dtype=np.float64) / float(n_tr)
    z2 = float(z * z)
    denom = 1.0 + z2 / float(n_tr)
    center = p + z2 / (2.0 * float(n_tr))
    half = float(z) * np.sqrt(np.maximum(p * (1.0 - p) / float(n_tr) + z2 / (4.0 * float(n_tr) ** 2), 0.0))
    return np.clip((center - half) / denom, 0.0, 1.0)


def load_band_aware_poisson_ul_r4():
    """Band-aware Poisson-rate 90% CL interpolator (R4: 32 declination nodes, exact +/-10 deg bands).

    Uses 21 original C2 nodes + 6 R3 band-edge/polar nodes + 5 R4 dense south-horizon nodes
    (-22, -20, -18, -14, -12 deg). Partitions nodes strictly matching IRF.band_of:
      band 0: dec < -10.0 deg
      band 1: -10.0 <= dec < +10.0 deg
      band 2: dec >= +10.0 deg
    Applies an exact 1-sigma (z=1.0) Wilson lower confidence bound to each finite-sample MC
    passing fraction P(TS > thr | k) to provide conservative finite-sample calibration; direct
    interval coverage is checked across 13 experiments at 11 distinct (dec, mu) combinations
    spanning 10 sky positions (all 11 in Python, plus 2 in compiled C) rather than guaranteed
    universally across all (dec, mu). Dynamically expands the upper root-finding bracket if
    needed (no silent 250-event cap).
    """
    pos = json.loads((LANE / "pipeline_own" / "out" / "positions.json").read_text())
    decs_orig = list(pos["singles"]["dec"])
    c1s_files = sorted((LANE / "pipeline_own" / "out" / "c1_singles").glob("block_*.npz"))
    c1_ts = np.concatenate([np.load(f)["E20_ts"] for f in c1s_files], axis=0)
    med_orig = list(np.median(c1_ts, axis=0))

    pts = []
    for i, dec in enumerate(decs_orig):
        d = np.load(LANE / "pipeline_own" / "out" / "c2_singles" / f"pos{i:02d}_smear.npz")
        pts.append((float(dec), float(med_orig[i]), d["n_inj"].astype(float), d["E20_ts"]))
    for idx, dec in enumerate(EXTRA_DECS_R3):
        d = np.load(CKPT_R3 / "c2_extra" / f"dec_{idx:02d}.npz")
        pts.append((float(dec), float(np.median(d["E20_ts"][0])), d["n_inj"].astype(float), d["E20_ts"]))
    for idx, dec in enumerate(EXTRA_DECS_R4):
        d = np.load(CKPT_R4 / "c2_extra_r4" / f"dec_{idx:02d}.npz")
        pts.append((float(dec), float(np.median(d["E20_ts"][0])), d["n_inj"].astype(float), d["E20_ts"]))

    # Match IRF.band_of strictly: dec < -10, -10 <= dec < +10, dec >= +10
    bands = [
        sorted([p for p in pts if p[0] < -10.0], key=lambda x: x[0]),
        sorted([p for p in pts if -10.0 <= p[0] < 10.0], key=lambda x: x[0]),
        sorted([p for p in pts if p[0] >= 10.0], key=lambda x: x[0]),
    ]

    def mu90_at_pt(pt, ts_obs):
        _, med_b, ngrid, ts_mat = pt
        thr = max(float(ts_obs), med_b)
        n_tr = ts_mat.shape[1]
        k_pass = np.sum(ts_mat > thr, axis=1)
        frac_grid = np.maximum.accumulate(_wilson_lower(k_pass, n_tr, z=1.0))
        if frac_grid[0] >= 0.90:
            return 0.0

        def cov(mu):
            kmax = max(350, int(mu + 10.0 * np.sqrt(max(mu, 1.0)) + 20))
            ks = np.arange(0, kmax, dtype=np.float64)
            pk = np.interp(ks, ngrid, frac_grid, left=frac_grid[0], right=frac_grid[-1])
            return float(np.dot(stats.poisson.pmf(ks, mu), pk))

        lo, hi = 0.5, 250.0
        while cov(hi) < 0.90 and hi < 10000.0:
            hi *= 2.0
        if cov(hi) < 0.90:
            raise RuntimeError(f"mu90 did not reach 0.90 coverage even at mu={hi}")
        return float(optimize.brentq(lambda m: cov(m) - 0.90, lo, hi, xtol=1e-4))

    def mu90_vector(dec_arr, ts_arr):
        dec_arr = np.asarray(dec_arr, dtype=np.float64)
        ts_arr = np.asarray(ts_arr, dtype=np.float64)
        out = np.empty(len(dec_arr), dtype=np.float64)
        for idx_k, (dec, ts) in enumerate(zip(dec_arr, ts_arr)):
            b = bands[0] if dec < -10.0 else (bands[1] if dec < 10.0 else bands[2])
            bdecs = np.array([p[0] for p in b])
            idx = np.interp(dec, bdecs, np.arange(len(bdecs)))
            i0 = int(np.floor(idx))
            i1 = min(i0 + 1, len(bdecs) - 1)
            t = idx - i0
            v0 = mu90_at_pt(b[i0], ts)
            v1 = mu90_at_pt(b[i1], ts) if i1 != i0 else v0
            out[idx_k] = v0 * (1.0 - t) + v1 * t
        return out

    return mu90_vector


def _make_single_source_fic_strip(fic, dec_deg):
    """Exact spatial-strip prefilter for single-source FastIceCube trials: keeps every event
    within 5*sigma + 0.01 rad in dec (bit-identical to full-sky FastIceCube since signal
    Gaussian is truncated at 5*sigma) while preserving exact full-sky seasonal Ns."""
    dec_rad = np.deg2rad(dec_deg)
    m = np.abs(fic.ev_dec - dec_rad) <= (5.0 * fic.ev_sigma + 1e-2)
    return dict(
        ev_season=fic.ev_season[m],
        ev_dec=fic.ev_dec[m],
        ev_cosd=fic.ev_cosd[m],
        ev_sigma=fic.ev_sigma[m],
        ev_invB=fic.ev_invB[m],
        ev_band=fic.ev_band[m],
        ev_ebin=fic.ev_ebin[m],
        Ns=fic.Ns.copy(),
        n_strip=int(m.sum()),
    )


def _eval_compiled_c_single_trial(data, fic, strip, ra_deg, dec_deg, rng, mu_true):
    k_inj = int(rng.poisson(mu_true))
    inj = P.make_injection(data, rng, ra_deg, dec_deg, k_inj, gamma=2.0, mode="smear") if k_inj > 0 else None
    ev_s = [strip["ev_season"]]
    ev_ra = [rng.uniform(0.0, 2.0 * np.pi, strip["n_strip"])]
    ev_dec = [strip["ev_dec"]]
    ev_cosd = [strip["ev_cosd"]]
    ev_sig = [strip["ev_sigma"]]
    ev_invB = [strip["ev_invB"]]
    ev_band = [strip["ev_band"]]
    ev_ebin = [strip["ev_ebin"]]
    Ns = strip["Ns"].copy()
    if inj is not None:
        for s, ins in enumerate(inj):
            m = len(ins["ra"])
            if m == 0:
                continue
            Ns[s] += m
            sdi = np.sin(ins["dec"])
            ev_s.append(np.full(m, s, dtype=np.int32))
            ev_ra.append(ins["ra"].astype(np.float64))
            ev_dec.append(ins["dec"].astype(np.float64))
            ev_cosd.append(np.cos(ins["dec"]).astype(np.float64))
            ev_sig.append(ins["sigma"].astype(np.float64))
            ev_invB.append((1.0 / data[s].bkg_spatial(sdi)).astype(np.float64))
            ev_band.append(P.eband_of(sdi).astype(np.int16))
            ev_ebin.append(P.ebin_of(ins["logE"]).astype(np.int16))
    tmp = object.__new__(FP.FastIceCube)
    tmp.data = data
    tmp.n_sdec = fic.n_sdec
    tmp._g0, tmp._g1, tmp._g2 = fic._g0, fic._g1, fic._g2
    tmp.sdec_grid = fic.sdec_grid
    tmp.Ns = np.ascontiguousarray(Ns, dtype=np.float64)
    tmp.ev_season = np.ascontiguousarray(np.concatenate(ev_s), dtype=np.int32)
    tmp.ev_ra = np.ascontiguousarray(np.concatenate(ev_ra), dtype=np.float64)
    tmp.ev_dec = np.ascontiguousarray(np.concatenate(ev_dec), dtype=np.float64)
    tmp.ev_cosd = np.ascontiguousarray(np.concatenate(ev_cosd), dtype=np.float64)
    tmp.ev_sigma = np.ascontiguousarray(np.concatenate(ev_sig), dtype=np.float64)
    tmp.ev_invB = np.ascontiguousarray(np.concatenate(ev_invB), dtype=np.float64)
    tmp.ev_band = np.ascontiguousarray(np.concatenate(ev_band), dtype=np.int16)
    tmp.ev_ebin = np.ascontiguousarray(np.concatenate(ev_ebin), dtype=np.int16)
    tmp.N_ev = len(tmp.ev_ra)
    tmp.rtab20 = fic.rtab20
    tmp.rtab25 = fic.rtab25
    _, ts_one, _, _ = tmp.run_per_star_t1([ra_deg], [dec_deg], n_trials=1, scramble=False, summary_only=False)
    return float(ts_one[0, 0])


def validate_direct_interval_coverage(data, fic, mu90_fn):
    """Exact direct Neyman interval coverage P_mu[mu_90(TS_trial, dec) >= mu] with ZERO TS-grid
    approximation, tested in BOTH Python and compiled C (FastIceCube)."""
    cached = ckpt_load("interval_coverage_r4")
    if cached is not None:
        print("[interval coverage R4] loaded from checkpoint", flush=True)
        return cached

    cases = [
        # Astra R3 counterexample (Dec = -18.197682 deg, mu = 10) in BOTH Python & compiled C!
        ("r3_counterexample_dec-18.20_mu10_python", "python", 201.610540, -18.197682, 10.0, 3000),
        ("r3_counterexample_dec-18.20_mu10_compiled_c", "c", 201.610540, -18.197682, 10.0, 3000),
        # R2 counterexample (Dec = +10.150264 deg, mu = 14) in BOTH Python & compiled C!
        ("r2_counterexample_dec+10.15_mu14_python", "python", 73.724051, 10.150264, 14.0, 2000),
        ("r2_counterexample_dec+10.15_mu14_compiled_c", "c", 73.724051, 10.150264, 14.0, 2000),
        # Additional intra-band & edge stress tests
        ("r2_counterexample_dec+10.15_mu25_python", "python", 73.724051, 10.150264, 25.0, 1000),
        ("south_horizon_dec-14.50_mu10_python", "python", 150.0, -14.50, 10.0, 1000),
        ("south_horizon_dec-21.00_mu10_python", "python", 180.0, -21.00, 10.0, 1000),
        ("south_edge_dec-10.15_mu14_python", "python", 120.0, -10.15, 14.0, 1000),
        ("south_dec-72.003_mu8_python", "python", 123.45, -72.003, 8.0, 1000),
        ("mid_south_dec-32.0_mu14_python", "python", 123.45, -32.000, 14.0, 1000),
        ("horizon_dec+0.50_mu10_python", "python", 90.0, 0.50, 10.0, 1000),
        ("north_dec+63.998_mu14_python", "python", 123.45, 63.998, 14.0, 1000),
        ("polar_dec+84.0_mu14_python", "python", 123.45, 84.0, 14.0, 1000),
    ]

    out = []
    for ci, (cname, backend, ra, dec, mu_true, n_tr) in enumerate(cases):
        t0 = time.time()
        rng = np.random.default_rng(np.random.SeedSequence([20261227, 945, ci]))
        ts_trials = np.empty(n_tr, dtype=np.float64)
        if backend == "python":
            ss = P.SourceSet(data, [ra], [dec], variants=[dict(name="E20", gamma=2.0, energy=True)], t2=False)
            for t in range(n_tr):
                k_inj = int(rng.poisson(mu_true))
                inj = P.make_injection(data, rng, ra, dec, k_inj, gamma=2.0, mode="smear") if k_inj > 0 else None
                ts_trials[t] = ss.trial(rng, inj=inj, do_t2=False)["E20"][1][0]
        else:
            strip = _make_single_source_fic_strip(fic, dec)
            for t in range(n_tr):
                ts_trials[t] = _eval_compiled_c_single_trial(data, fic, strip, ra, dec, rng, mu_true)

        # DIRECT exact evaluation of mu90_fn on every unique trial TS (NO 200-point grid!)
        uniq_ts, inv_idx = np.unique(ts_trials, return_inverse=True)
        uniq_mu = mu90_fn(np.full(len(uniq_ts), dec), uniq_ts)
        mu_trials = uniq_mu[inv_idx]
        n_cov = int(np.sum(mu_trials >= mu_true))
        cov = n_cov / float(n_tr)
        se = float(np.sqrt(cov * (1.0 - cov) / float(n_tr)))
        rec = {
            "case": cname, "backend": backend, "ra_deg": ra, "dec_deg": dec,
            "mu_true": mu_true, "n_trials": n_tr, "n_covered": n_cov,
            "coverage": round(cov, 4), "mc_se": round(se, 4),
            "mu90_at_ts0": round(float(mu90_fn([dec], [0.0])[0]), 4),
            "elapsed_s": round(time.time() - t0, 1),
        }
        out.append(rec)
        print(f"  [cov {cname}] {n_cov}/{n_tr} = {100*cov:.2f}% +/- {100*se:.2f}% ({rec['elapsed_s']}s)", flush=True)
        assert cov >= 0.90, f"UNDERCOVERAGE in {cname}: {100*cov:.2f}% < 90.0%"

    ckpt_save("interval_coverage_r4", out)
    return out


def regenerate_per_star(data, fic, mu90_fn):
    """Regenerate per_star_ETZ, per_star_S50 checkpoints and per_star_{etz,s50}.csv.gz
    using the fixed band-aware FastIceCube and R4 band-aware Wilson-bounded UL interpolator."""
    out = {}
    for label, fn, n_scr, seed in [
        ("ETZ", "etz_kf2021_dedup0.1deg.csv", 2000, 30000),
        ("S50", "gcns_50pc_dedup0.1deg.csv", 100, 31000),
    ]:
        # Remove stale checkpoint so run_per_star_analysis regenerates cleanly
        stale = RESULTS / "ckpt" / f"per_star_{label}.json"
        if stale.exists():
            stale.unlink()
        df, ra, dec, dist = RU.load_target_csv(fn)
        rec = RU.run_per_star_analysis(fic, label, df, ra, dec, dist, mu90_fn, n_scrambles_max=n_scr, seed=seed)
        # Also add mu_90_poisson column alias for backwards compatibility with R3 readers
        csv_p = RESULTS / f"per_star_{label.lower()}.csv.gz"
        df_out = pd.read_csv(csv_p)
        df_out["mu_90_poisson"] = df_out["ns_90"]
        df_out.to_csv(csv_p, index=False, compression="gzip")
        out[label] = rec
    return out


def regenerate_stale_c4_c5_a6(fic, ra_s50, dec_s50, dist_s50, ra_etz, dec_etz, dist_etz):
    """Regenerate all 10 stale C4/C5/A6 suites using the current fixed FastIceCube."""
    # Delete stale suite checkpoints so eval_suite runs fresh with fixed code
    suite_names = [
        "C50_100_S50", "C50_100_ETZ", "RAND_S50", "RAND_ETZ",
        "S50_noGP", "ETZ_noGP",
        "ETZ_kf2021_now", "ETZ_kp2020", "ETZ_hp2016", "ETZ_geometric",
    ]
    cached = ckpt_load("regenerated_c4_c5_a6")
    if cached is not None:
        print("[C4/C5/A6] loaded regenerated R4 suites from checkpoint", flush=True)
        return cached

    for sn in suite_names:
        p = RESULTS / "ckpt" / f"suite_{sn}.json"
        if p.exists():
            p.unlink()

    # C4
    df_pool = pd.read_csv(TARGETS / "control_gcns_50_100pc_nonetz_dedup0.1deg.csv")
    _, ra_c50_s50, dec_c50_s50, dist_c50_s50 = RU.sample_dec_matched(df_pool, dec_s50, seed=4001)
    _, ra_c50_etz, dec_c50_etz, dist_c50_etz = RU.sample_dec_matched(df_pool, dec_etz, seed=4002)
    del df_pool; gc.collect()
    rng_rand = np.random.default_rng(4003)
    ra_rand_s50 = rng_rand.uniform(0, 360, len(dec_s50))
    ra_rand_etz = rng_rand.uniform(0, 360, len(dec_etz))

    c4 = {}
    c4["C50_100_S50"], _, _ = RU.eval_suite(fic, "C50_100_S50", ra_c50_s50, dec_c50_s50, dist_c50_s50, n_scrambles=1000, n_cal_t2=250, seed_base=4100)
    c4["C50_100_ETZ"], _, _ = RU.eval_suite(fic, "C50_100_ETZ", ra_c50_etz, dec_c50_etz, dist_c50_etz, n_scrambles=2000, n_cal_t2=250, seed_base=4200)
    c4["RAND_S50"], _, _ = RU.eval_suite(fic, "RAND_S50", ra_rand_s50, dec_s50, dist_s50, n_scrambles=1000, n_cal_t2=250, seed_base=4300)
    c4["RAND_ETZ"], _, _ = RU.eval_suite(fic, "RAND_ETZ", ra_rand_etz, dec_etz, dist_etz, n_scrambles=2000, n_cal_t2=250, seed_base=4400)
    c4["all_pass_p_gt_001"] = all(v["p_set_global"] > 0.01 for v in c4.values())

    # C5
    b_s50 = np.abs(RU.galactic_lat_deg(ra_s50, dec_s50)) >= 10.0
    b_etz = np.abs(RU.galactic_lat_deg(ra_etz, dec_etz)) >= 10.0
    c5 = {}
    c5["S50_noGP"], _, _ = RU.eval_suite(fic, "S50_noGP", ra_s50[b_s50], dec_s50[b_s50], dist_s50[b_s50], n_scrambles=1000, n_cal_t2=250, seed_base=50000)
    c5["ETZ_noGP"], _, _ = RU.eval_suite(fic, "ETZ_noGP", ra_etz[b_etz], dec_etz[b_etz], dist_etz[b_etz], n_scrambles=2000, n_cal_t2=250, seed_base=51000)

    # A6
    a6 = {}
    for sname, fname, sb in [
        ("ETZ_kf2021_now", "etz_kf2021_now_dedup0.1deg.csv", 70000),
        ("ETZ_kp2020", "etz_kp2020_dedup0.1deg.csv", 71000),
        ("ETZ_hp2016", "etz_hp2016_dedup0.1deg.csv", 72000),
        ("ETZ_geometric", "etz_geometric_gcns100pc_dedup0.1deg.csv", 73000),
    ]:
        _, r, d, dist = RU.load_target_csv(fname)
        a6[sname], _, _ = RU.eval_suite(fic, sname, r, d, dist, n_scrambles=2000, n_cal_t2=250, seed_base=sb)

    out = {"C4_negative_controls": c4, "C5_galactic_plane": c5, "A6_secondary_etz": a6}
    ckpt_save("regenerated_c4_c5_a6", out)
    return out


def refresh_t1_rows_in_20x10k(fic, ra_etz, dec_etz, dist_etz, ra_s50, dec_s50, dist_s50):
    """Refresh the 8 T1 rows (ETZ 0..3, S50 10..13) of pmat_20x10k_common.npy and
    joint_complete_20x10k.json using the fixed band-aware FastIceCube, keeping the
    12 A3-merged T2 rows (which do not use _sdec_bins) unchanged."""
    cached = ckpt_load("joint_complete_20x10k_r4")
    if cached is not None:
        print(f"[joint 20x10k R4] loaded from checkpoint (p_global={cached['p_global_joint']:.4f})", flush=True)
        return cached

    t0 = time.time()
    N_J = 10000
    pmat = np.load(CKPT_R3 / "pmat_20x10k_common.npy").astype(np.float64)
    j3 = json.loads((CKPT_R3 / "joint_complete_20x10k.json").read_text())

    prep_etz = fic.prep_stacked(ra_etz, dec_etz, dist_etz)
    prep_s50 = fic.prep_stacked(ra_s50, dec_s50, dist_s50)
    _, ts_etz_r = fic.run_t1_stacked(prep_etz, n_trials=1, scramble=False)
    _, ts_s50_r = fic.run_t1_stacked(prep_s50, n_trials=1, scramble=False)

    t1 = time.time()
    _, ts_etz_b = fic.run_t1_stacked(prep_etz, n_trials=N_J, scramble=True, seed=COMMON_SEED)
    print(f"  [20x10k R4] ETZ T1 10k done in {time.time()-t1:.1f}s (nonzero={[int(np.sum(ts_etz_b[:, j] > 0)) for j in range(4)]})", flush=True)

    t2 = time.time()
    _, ts_s50_b = fic.run_t1_stacked(prep_s50, n_trials=N_J, scramble=True, seed=COMMON_SEED)
    print(f"  [20x10k R4] S50 T1 10k done in {time.time()-t2:.1f}s (nonzero={[int(np.sum(ts_s50_b[:, j] > 0)) for j in range(4)]})", flush=True)

    for row_off, grp, ts_r, ts_b in [(0, "ETZ", ts_etz_r, ts_etz_b), (10, "S50", ts_s50_r, ts_s50_b)]:
        for j, tname in enumerate(T1_NAMES):
            obs = float(ts_r[0, j])
            bkg = ts_b[:, j]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_J))
            pmat[row_off + j] = (N_J - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_J)
            j3["tests"][grp][tname] = {
                "ts_real": obs, "p_local": pl,
                "frac_ts_gt0": float(np.mean(bkg > 0)),
                "bkg_median": float(np.median(bkg)),
                "bkg_q90": float(np.quantile(bkg, 0.90)),
                "bkg_q99": float(np.quantile(bkg, 0.99)),
            }

    preal_list = []
    for grp in ("ETZ", "S50"):
        for tname in T1_NAMES + T2_NAMES:
            preal_list.append(float(j3["tests"][grp][tname]["p_local"]))

    min_p_20 = float(min(preal_list))
    p_glob_20 = float((1 + np.sum(np.min(pmat, axis=0) <= min_p_20)) / (1 + N_J))
    min_p_etz = float(min(preal_list[:10]))
    p_glob_etz = float((1 + np.sum(np.min(pmat[:10], axis=0) <= min_p_etz)) / (1 + N_J))
    min_p_s50 = float(min(preal_list[10:]))
    p_glob_s50 = float((1 + np.sum(np.min(pmat[10:], axis=0) <= min_p_s50)) / (1 + N_J))

    j3["min_p_local_20"] = min_p_20
    j3["p_global_joint"] = p_glob_20
    j3["ETZ_min_p_local"] = min_p_etz
    j3["ETZ_p_set_global"] = p_glob_etz
    j3["S50_min_p_local"] = min_p_s50
    j3["S50_p_set_global"] = p_glob_s50
    j3["band_aware_sdec_fix_applied"] = True
    j3["t1_refresh_elapsed_s"] = round(time.time() - t0, 1)

    np.save(CKPT_R4 / "pmat_20x10k_common.npy", pmat.astype(np.float32))
    ckpt_save("joint_complete_20x10k_r4", j3)
    print(f">>> R4 20x10k COMMON-SKY GLOBAL P-VALUE: min_p={min_p_20:.4f}, p_global={p_glob_20:.4f} (ETZ={p_glob_etz:.4f}, S50={p_glob_s50:.4f}) <<<", flush=True)
    return j3


def sync_consolidated_unblind_json(r4, ub_path=None):
    """Idempotently synchronize results/unblind_results.json with final R4/R3/R2 artifacts while
    explicitly preserving superseded Round 1 legacy blocks under versioned keys."""
    if ub_path is None:
        ub_path = RESULTS / "unblind_results.json"
    ub = json.loads(ub_path.read_text())

    if "legacy_r1_primary_superseded" not in ub and "primary" in ub:
        ub["legacy_r1_primary_superseded"] = {
            "note": "Original Round 1 independent-seed primary result; superseded by R4 complete 20x10k common-sky A3-merged band-exact result.",
            "superseded_by": "results/referee_fixes_r4.json#joint_complete_20x10k",
            "data": ub["primary"],
        }
    ub["primary"] = r4["joint_complete_20x10k"]

    ub["per_star"] = r4["per_star"]
    ub["C4_negative_controls"] = r4["C4_negative_controls"]
    ub["C5_galactic_plane"] = r4["C5_galactic_plane"]
    ub["A6_secondary_etz"] = r4["A6_secondary_etz"]

    # Synchronize A2 SkyLLH top-5 cross-check own_ts / own_ns by source_id
    if "A2_skyllh_crosscheck" in ub:
        for grp, key in [("S50", "top_s50_skyllh"), ("ETZ", "top_etz_skyllh")]:
            by_id = {str(r["source_id"]): r for r in r4["per_star"][grp]["top15"]}
            for rec in ub["A2_skyllh_crosscheck"].get(key, []):
                sid = str(rec["source_id"])
                if sid in by_id:
                    rec["own_ts"] = float(by_id[sid]["ts_E20"])
                    rec["own_ns"] = float(by_id[sid]["ns_E20"])

    # Explicitly version legacy R1 stacked_upper_limits and A5_sun_moon_etz and install final R3/R2 blocks
    r3_stack_p = CKPT_R3 / "stacked_ul_two_endpoint_se.json"
    if r3_stack_p.exists():
        if "legacy_r1_stacked_upper_limits_superseded" not in ub and "stacked_upper_limits" in ub:
            ub["legacy_r1_stacked_upper_limits_superseded"] = {
                "note": "Original Round 1 fixed-count stacked ULs; superseded by Poisson-rate two-endpoint SE limits.",
                "superseded_by": "results/ckpt_r3/stacked_ul_two_endpoint_se.json",
                "data": ub["stacked_upper_limits"],
            }
        ub["stacked_upper_limits"] = json.loads(r3_stack_p.read_text())

    r2_a5_p = RESULTS / "ckpt_r2" / "a5_matched_sun_moon.json"
    if r2_a5_p.exists():
        if "legacy_r1_a5_sun_moon_superseded" not in ub and "A5_sun_moon_etz" in ub:
            ub["legacy_r1_a5_sun_moon_superseded"] = {
                "note": "Original Round 1 asymmetric Sun/Moon exclusion; superseded by matched real/scrambled exclusion.",
                "superseded_by": "results/ckpt_r2/a5_matched_sun_moon.json",
                "data": ub["A5_sun_moon_etz"],
            }
        ub["A5_sun_moon_etz"] = json.loads(r2_a5_p.read_text())

    ub["r4_regenerated_utc"] = r4["timestamp_utc"]
    ub_path.write_text(json.dumps(ub, indent=2))
    return ub


def main():
    if sys.platform == "darwin" and os.environ.get("MallocLargeCache") != "0":
        env = dict(os.environ, MallocLargeCache="0")
        os.execve(sys.executable, [sys.executable, "-I", "-u", __file__] + sys.argv[1:], env)

    RU.check_gates(allow_exploratory_c1c2=("--allow-exploratory-c1c2" in sys.argv))
    t0_all = time.time()
    data = P.load_data()
    fic = FP.FastIceCube(data, n_sdec=200)

    df_s50, ra_s50, dec_s50, dist_s50 = RU.load_target_csv("gcns_50pc_dedup0.1deg.csv")
    df_etz, ra_etz, dec_etz, dist_etz = RU.load_target_csv("etz_kf2021_dedup0.1deg.csv")

    r4 = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    print("\n=== 1. Dense Intra-Band C2 Calibration (-22..-12 deg) & Direct Coverage Validation (Python + C) ===", flush=True)
    build_extra_c2_r4(data)
    mu90_fn = load_band_aware_poisson_ul_r4()
    r4["interval_coverage_validation"] = validate_direct_interval_coverage(data, fic, mu90_fn)

    print("\n=== 2. Regenerate Per-Star Scans & Band-Aware Wilson-Bounded ULs ===", flush=True)
    r4["per_star"] = regenerate_per_star(data, fic, mu90_fn)

    print("\n=== 3. Regenerate Stale C4, C5, A6 Suites with Fixed FastIceCube ===", flush=True)
    regen = regenerate_stale_c4_c5_a6(fic, ra_s50, dec_s50, dist_s50, ra_etz, dec_etz, dist_etz)
    r4.update(regen)

    print("\n=== 4. Refresh T1 Rows of 20x10k Common-Sky Matrix with Fixed FastIceCube ===", flush=True)
    r4["joint_complete_20x10k"] = refresh_t1_rows_in_20x10k(fic, ra_etz, dec_etz, dist_etz, ra_s50, dec_s50, dist_s50)

    # Sync results/unblind_results.json cleanly & idempotently (preserving superseded R1 blocks; never overwriting R3 files)
    sync_consolidated_unblind_json(r4)

    r4["total_elapsed_s"] = round(time.time() - t0_all, 1)
    out_path = RESULTS / "referee_fixes_r4.json"
    out_path.write_text(json.dumps(r4, indent=2))
    print(f"\nALL ROUND 4 FIXES COMPLETE in {r4['total_elapsed_s']}s! Wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
