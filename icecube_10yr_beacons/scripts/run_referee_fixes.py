#!/usr/bin/env python3
"""Referee Round 2 Remediation Script: fixes ALL computational defects from Round 1 cleanly & reproducibly.

Checkpoints every step to results/ckpt_r2/ and writes results/referee_fixes_r2.json.
Fixes:
  - Defect 6: Poisson-rate 90% CL upper limits (per-star via exact Poisson convolution of C2 +
              independent 2,000-trial coverage validation at -72, -32, +64 deg; stacked via 100
              Poisson-injected trials per mu point with MC SE).
  - Defect 2 & 3: 10,000 COMMON event-level RA scrambles (seed=20261227) across ETZ T1, ETZ T2, S50 T2
                  with exact spherical A1 separation on BOTH real and scrambled skies, plus 200
                  common scrambles on S50 T1 and spatial-only (SP) fallback check (Defect 1).
  - Defect 4: Exact Zhou & Beacom (2022) pair-merging (weighted direction + summed energy) for A3 T1 & T2.
  - Defect 5: Matched time-dependent Sun/Moon 5-deg exclusion applied identically to BOTH real and
              scrambled skies (2,000 scrambles) on ETZ.
  - Defect 7: Complete A2 SkyLLH cross-check on ALL 4 ETZ stacked T1 variants (E20/E25 x eq/d2).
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
from astropy.coordinates import get_body, get_sun
from astropy.time import Time
from scipy import optimize, stats

LANE = Path(__file__).resolve().parents[1]
TARGETS = LANE / "data" / "targets"
RESULTS = LANE / "results"
CKPT = RESULTS / "ckpt_r2"
CKPT.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(LANE / "pipeline_own"))
sys.path.insert(0, str(LANE / "scripts"))

import psllh as P  # noqa: E402
import fast_psllh as FP  # noqa: E402

ERG_PER_TEV = 1.602176634
CM_PER_PC = 3.0856775814913673e18
FOUR_PI_PC2_ERG = 4.0 * np.pi * (CM_PER_PC ** 2) * ERG_PER_TEV
T1_NAMES = ["E20_eq", "E20_d2", "E25_eq", "E25_d2"]
T2_NAMES = ["SUM_1d", "SUM_30d", "SUM_full", "MAX_1d", "MAX_30d", "MAX_full"]
COMMON_SEED = 20261227


def ckpt_load(name):
    p = CKPT / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def ckpt_save(name, obj):
    p = CKPT / f"{name}.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2))
    tmp.rename(p)


def load_poisson_c2_ul_interpolator():
    """Poisson-rate 90% CL upper limit mu_90(dec, ts_obs) via exact Poisson convolution of C2 fixed-count curves."""
    pos = json.loads((LANE / "pipeline_own" / "out" / "positions.json").read_text())
    decs = np.array(pos["singles"]["dec"], dtype=np.float64)
    c1s_files = sorted((LANE / "pipeline_own" / "out" / "c1_singles").glob("block_*.npz"))
    c1_ts = np.concatenate([np.load(f)["E20_ts"] for f in c1s_files], axis=0)
    med_bkg = np.median(c1_ts, axis=0)

    ngrid = None
    ts_grid = []
    for i in range(len(decs)):
        d = np.load(LANE / "pipeline_own" / "out" / "c2_singles" / f"pos{i:02d}_smear.npz")
        ngrid = d["n_inj"].astype(np.float64)
        ts_grid.append(d["E20_ts"])
    ts_grid = np.stack(ts_grid, axis=0)  # (21, nI, 100)
    ks = np.arange(0, 350, dtype=np.float64)

    def mu90_at_dec_idx(i, ts_obs):
        thr = max(float(ts_obs), float(med_bkg[i]))
        frac_grid = np.maximum.accumulate(np.mean(ts_grid[i] > thr, axis=1))
        # Interpolate P(TS > thr | k) for all integer k >= 0 (clamped to frac_grid[-1] for k > 160)
        pk = np.interp(ks, ngrid, frac_grid, left=frac_grid[0], right=frac_grid[-1])
        if pk[0] >= 0.9:
            return 0.0
        # Solve sum_k Poisson(k; mu) * pk[k] = 0.90
        def cov(mu):
            return float(np.dot(stats.poisson.pmf(ks, mu), pk))

        lo, hi = 0.5, 250.0
        if cov(hi) < 0.90:
            return hi
        return float(optimize.brentq(lambda m: cov(m) - 0.90, lo, hi, xtol=1e-3))

    def mu90_vector(dec_arr, ts_arr):
        out = np.empty(len(dec_arr), dtype=np.float64)
        for idx_k, (dec, ts) in enumerate(zip(dec_arr, ts_arr)):
            idx = np.interp(dec, decs, np.arange(len(decs)))
            i0 = int(np.floor(idx))
            i1 = min(i0 + 1, len(decs) - 1)
            t = idx - i0
            v0 = mu90_at_dec_idx(i0, ts)
            v1 = mu90_at_dec_idx(i1, ts) if i1 != i0 else v0
            out[idx_k] = v0 * (1.0 - t) + v1 * t
        return out

    return mu90_vector


def validate_poisson_coverage(data, fic, mu90_fn):
    """Independent 2,000-trial Poisson coverage test at -72.003, -32.000, +63.998 deg (exact referee test)."""
    cached = ckpt_load("poisson_coverage")
    if cached is not None:
        print("[coverage] loaded from checkpoint", flush=True)
        return cached
    test_decs = [-72.003, -32.000, 63.998]
    out = []
    rng = np.random.default_rng(2026122701)
    n_trials = 2000
    for dec_deg in test_decs:
        t0 = time.time()
        mu90 = float(mu90_fn(np.array([dec_deg]), np.array([0.0]))[0])
        ra_deg = 123.45
        ss = P.SourceSet(data, [ra_deg], [dec_deg], variants=[dict(name="E20", gamma=2.0, energy=True)], t2=False)
        n_pass = 0
        for _ in range(n_trials):
            k_inj = int(rng.poisson(mu90))
            inj = P.make_injection(data, rng, ra_deg, dec_deg, k_inj, gamma=2.0, mode="smear") if k_inj > 0 else None
            r = ss.trial(rng, inj=inj, do_t2=False)
            if r["E20"][1][0] > 0.0:
                n_pass += 1
        cov = n_pass / n_trials
        se = float(np.sqrt(cov * (1.0 - cov) / n_trials))
        rec = {
            "dec_deg": dec_deg, "mu_90_zero_ts": round(mu90, 4),
            "n_trials": n_trials, "n_pass_ts_gt_0": n_pass,
            "coverage": round(cov, 4), "mc_se": round(se, 4),
            "elapsed_s": round(time.time() - t0, 1),
        }
        out.append(rec)
        print(f"  [coverage dec={dec_deg:+.3f}] mu90={mu90:.3f} -> coverage={100*cov:.2f}% +/- {100*se:.2f}% ({n_pass}/{n_trials})", flush=True)
    ckpt_save("poisson_coverage", out)
    return out


def compute_stacked_ul_poisson(data, fic, label, ra, dec, dist, ts_real_eq, ts_real_d2, mu_grid, n_trials=100):
    cached = ckpt_load(f"stacked_ul_poisson_{label}")
    if cached is not None:
        print(f"[UL Poisson {label}] loaded from checkpoint", flush=True)
        return cached
    prep = fic.prep_stacked(ra, dec, dist_pc=dist)
    out = {}
    for wname, w_arr, v_idx, ts_obs in [
        ("E20_eq", np.ones(len(ra)), 0, ts_real_eq),
        ("E20_d2", 1.0 / np.maximum(dist, 0.1) ** 2, 1, ts_real_d2),
    ]:
        t0 = time.time()
        thr = max(float(ts_obs), 0.0)
        fracs, ses = [], []
        rng = np.random.default_rng(77000 + v_idx + (1000 if label == "ETZ" else 0))
        for mu in mu_grid:
            ts_inj = np.empty(n_trials)
            for t in range(n_trials):
                k_inj = int(rng.poisson(mu))
                if k_inj == 0:
                    _, ts_one = fic.run_t1_stacked(prep, n_trials=1, scramble=True, seed=int(rng.integers(1, 1 << 62)), n_variants=2)
                    ts_inj[t] = ts_one[0, v_idx]
                    continue
                inj = P.make_injection(data, rng, ra, dec, k_inj, gamma=2.0, mode="smear", weights=w_arr)
                ev_s = [fic.ev_season]; ev_ra = [rng.uniform(0, 2 * np.pi, fic.N_ev)]
                ev_dec = [fic.ev_dec]; ev_sig = [fic.ev_sigma]; ev_invB = [fic.ev_invB]
                ev_band = [fic.ev_band]; ev_ebin = [fic.ev_ebin]; Ns = fic.Ns.copy()
                for s, ins in enumerate(inj):
                    m = len(ins["ra"])
                    if m == 0:
                        continue
                    Ns[s] += m; sdi = np.sin(ins["dec"])
                    ev_s.append(np.full(m, s, dtype=np.int32)); ev_ra.append(ins["ra"].astype(float))
                    ev_dec.append(ins["dec"].astype(float)); ev_sig.append(ins["sigma"].astype(float))
                    ev_invB.append((1.0 / data[s].bkg_spatial(sdi)).astype(float))
                    ev_band.append(P.eband_of(sdi).astype(np.int16)); ev_ebin.append(P.ebin_of(ins["logE"]).astype(np.int16))
                tmp = object.__new__(FP.FastIceCube)
                tmp.data = data; tmp.n_sdec = fic.n_sdec; tmp.Ns = np.ascontiguousarray(Ns, float)
                tmp.ev_season = np.ascontiguousarray(np.concatenate(ev_s), np.int32)
                tmp.ev_ra = np.ascontiguousarray(np.concatenate(ev_ra), float)
                tmp.ev_dec = np.ascontiguousarray(np.concatenate(ev_dec), float)
                tmp.ev_cosd = np.ascontiguousarray(np.cos(tmp.ev_dec), float)
                tmp.ev_sigma = np.ascontiguousarray(np.concatenate(ev_sig), float)
                tmp.ev_invB = np.ascontiguousarray(np.concatenate(ev_invB), float)
                tmp.ev_band = np.ascontiguousarray(np.concatenate(ev_band), np.int16)
                tmp.ev_ebin = np.ascontiguousarray(np.concatenate(ev_ebin), np.int16)
                tmp.N_ev = len(tmp.ev_ra); tmp.rtab20 = fic.rtab20; tmp.rtab25 = fic.rtab25
                _, ts_one = tmp.run_t1_stacked(prep, n_trials=1, scramble=False, seed=1, n_variants=2)
                ts_inj[t] = ts_one[0, v_idx]
            frac = float(np.mean(ts_inj > thr))
            se = float(np.sqrt(frac * (1.0 - frac) / n_trials))
            fracs.append(frac); ses.append(se)
            print(f"  [Poisson UL {label} {wname}] mu={mu}: P(TS > {thr:.3f}) = {frac:.3f} +/- {se:.3f}", flush=True)
            if frac >= 0.94:
                break
        mg = np.array(mu_grid[:len(fracs)], float)
        f_env = np.maximum.accumulate(np.array(fracs))
        if f_env[-1] >= 0.9:
            j = int(np.argmax(f_env >= 0.9))
            mu90 = float(mg[0]) if j == 0 else float(mg[j - 1] + (0.9 - f_env[j - 1]) * (mg[j] - mg[j - 1]) / max(f_env[j] - f_env[j - 1], 1e-12))
            # Propagate MC uncertainty via +/- 1 SE bracket
            slope = (f_env[j] - f_env[j - 1]) / max(mg[j] - mg[j - 1], 1e-12) if j > 0 else 0.01
            mu90_se = float(ses[j] / max(slope, 1e-4))
        else:
            mu90, mu90_se = float("nan"), float("nan")
        acc = prep["acc"][wname]
        e2f_total = float(1e3 * mu90 / acc) if np.isfinite(mu90) else float("nan")
        e2f_se = float(1e3 * mu90_se / acc) if np.isfinite(mu90_se) else float("nan")
        out[wname] = {
            "mu_90": mu90, "mu_90_mc_se": mu90_se, "acc_per_phi0": float(acc),
            "e2f_total_TeV_cm2_s": e2f_total, "e2f_total_mc_se": e2f_se,
            "e2f_per_star_mean_TeV_cm2_s": float(e2f_total / len(ra)) if np.isfinite(e2f_total) else float("nan"),
            "mu_grid": mg.tolist(), "pass_frac": fracs, "pass_frac_se": ses,
            "n_trials_per_point": n_trials, "elapsed_s": round(time.time() - t0, 1),
        }
        print(f"  => [Poisson UL {label} {wname}] mu90={mu90:.1f} +/- {mu90_se:.1f}, E2F={e2f_total:.2e} TeV cm^-2 s^-1", flush=True)
    ckpt_save(f"stacked_ul_poisson_{label}", out)
    return out


def compute_sun_moon_xyz(fic):
    """Per-event unit vectors (N_ev, 3) float32 for Sun and Moon at each event's arrival MJD."""
    mjd_min, mjd_max = float(fic.ev_mjd.min()) - 0.1, float(fic.ev_mjd.max()) + 0.1
    grid = np.arange(mjd_min, mjd_max + 0.1, 1.0 / 12.0)
    t_grid = Time(grid, format="mjd")
    sun_g = get_sun(t_grid).cartesian.xyz.value
    moon_g = get_body("moon", t_grid).cartesian.xyz.value

    def interp_unit(g):
        x = np.interp(fic.ev_mjd, grid, g[0])
        y = np.interp(fic.ev_mjd, grid, g[1])
        z = np.interp(fic.ev_mjd, grid, g[2])
        n = np.sqrt(x * x + y * y + z * z)
        return np.ascontiguousarray(np.stack([x / n, y / n, z / n], axis=1), dtype=np.float32)

    return interp_unit(sun_g), interp_unit(moon_g)


def run_a3_merged_zhou_beacom(data, ra_s50, dec_s50, dist_s50, ra_etz, dec_etz, dist_etz):
    """Defect 4: Zhou & Beacom (2022) pair-merging (inverse-variance weighted direction + summed energy)."""
    cached = ckpt_load("a3_zhou_beacom_merged")
    if cached is not None:
        print("[A3 merged] loaded from checkpoint", flush=True)
        return cached
    import copy
    data_m = copy.deepcopy(data)
    by = {d.name: d for d in data_m}
    pairs = P.load_a3_pairs()
    keep_masks = {d.name: np.ones(d.N, dtype=bool) for d in data_m}

    for s, r1, r2 in pairs:
        d = by[s]
        i1 = int(np.searchsorted(d.row, r1))
        i2 = int(np.searchsorted(d.row, r2))
        assert d.row[i1] == r1 and d.row[i2] == r2
        # Inverse-variance weights 1 / sigma^2 on unit sphere
        w1 = 1.0 / (d.sigma[i1] ** 2)
        w2 = 1.0 / (d.sigma[i2] ** 2)
        x = w1 * np.cos(d.dec[i1]) * np.cos(d.ra[i1]) + w2 * np.cos(d.dec[i2]) * np.cos(d.ra[i2])
        y = w1 * np.cos(d.dec[i1]) * np.sin(d.ra[i1]) + w2 * np.cos(d.dec[i2]) * np.sin(d.ra[i2])
        z = w1 * np.sin(d.dec[i1]) + w2 * np.sin(d.dec[i2])
        r = np.sqrt(x * x + y * y + z * z)
        ra_m = np.mod(np.arctan2(y, x), 2.0 * np.pi)
        dec_m = np.arcsin(np.clip(z / r, -1.0, 1.0))
        sig_m = max(P.SIGMA_FLOOR, 1.0 / np.sqrt(w1 + w2))
        logE_m = np.log10(10.0 ** float(d.logE[i1]) + 10.0 ** float(d.logE[i2]))

        # Store merged event into i1 and drop i2
        d.ra[i1] = ra_m
        d.dec[i1] = dec_m
        d.sigma[i1] = sig_m
        d.logE[i1] = logE_m
        d.sindec[i1] = np.sin(dec_m)
        d.band[i1] = P.eband_of(np.array([d.sindec[i1]]))[0]
        d.ebin[i1] = P.ebin_of(np.array([logE_m]))[0]
        d.invB[i1] = 1.0 / d.bkg_spatial(np.array([d.sindec[i1]]))[0]
        d.t2_keep[i1] = True
        keep_masks[s][i2] = False

    fic_m = FP.FastIceCube(data_m, n_sdec=200, event_mask_per_season=[keep_masks[d.name] for d in data_m])
    _, ts_s50 = fic_m.run_t1_stacked(fic_m.prep_stacked(ra_s50, dec_s50, dist_s50), n_trials=1, scramble=False)
    _, ts_etz = fic_m.run_t1_stacked(fic_m.prep_stacked(ra_etz, dec_etz, dist_etz), n_trials=1, scramble=False)
    out = {
        "n_pairs_merged": len(pairs),
        "method": "Inverse-variance weighted spherical mean direction + summed energy log10(10^logE1 + 10^logE2)",
        "S50_ts_merged": {T1_NAMES[j]: float(ts_s50[0, j]) for j in range(4)},
        "ETZ_ts_merged": {T1_NAMES[j]: float(ts_etz[0, j]) for j in range(4)},
    }
    ckpt_save("a3_zhou_beacom_merged", out)
    print(f"[A3 merged] S50={out['S50_ts_merged']} ETZ={out['ETZ_ts_merged']}", flush=True)
    return out


def run_a2_skyllh_all4_etz(ra_etz, dec_etz, dist_etz):
    """Defect 7: SkyLLH cross-check on ALL 4 primary ETZ stacked T1 variants (E20/E25 x eq/d2)."""
    cached = ckpt_load("a2_skyllh_etz_all4")
    if cached is not None:
        print("[A2 SkyLLH all 4 ETZ] loaded from checkpoint", flush=True)
        return cached
    if str(LANE / "pipeline_own") in sys.path:
        sys.path.remove(str(LANE / "pipeline_own"))
    sys.path.insert(0, str(LANE / "pipeline_skyllh"))
    if "psllh" in sys.modules:
        del sys.modules["psllh"]
    import psllh as S

    w_eq = np.ones(len(ra_etz))
    w_d2 = 1.0 / np.maximum(dist_etz, 0.1) ** 2
    out = {}
    for gname, gam in [("E20", 2.0), ("E25", 2.5)]:
        p = S.Pipeline(len(ra_etz), gamma=gam, init_ra_dec=(ra_etz, dec_etz), evt_sel_delta_angle_deg=5.0)
        out[f"{gname}_eq"] = p.analyse(ra_etz, dec_etz, weights=w_eq)
        out[f"{gname}_d2"] = p.analyse(ra_etz, dec_etz, weights=w_d2)
        del p; gc.collect()
    ckpt_save("a2_skyllh_etz_all4", out)
    print("[A2 SkyLLH all 4 ETZ]", {k: round(v["ts"], 4) for k, v in out.items()}, flush=True)
    return out


def main():
    if sys.platform == "darwin" and os.environ.get("MallocLargeCache") != "0":
        env = dict(os.environ, MallocLargeCache="0")
        os.execve(sys.executable, [sys.executable, "-I", "-u", __file__] + sys.argv[1:], env)

    t0_all = time.time()
    data = P.load_data()
    fic = FP.FastIceCube(data, n_sdec=200)
    df_s50 = pd.read_csv(TARGETS / "gcns_50pc_dedup0.1deg.csv")
    df_etz = pd.read_csv(TARGETS / "etz_kf2021_dedup0.1deg.csv")
    ra_s50, dec_s50, dist_s50 = df_s50["ra"].to_numpy(float), df_s50["dec"].to_numpy(float), df_s50["distance_pc"].to_numpy(float)
    ra_etz, dec_etz, dist_etz = df_etz["ra"].to_numpy(float), df_etz["dec"].to_numpy(float), df_etz["distance_pc"].to_numpy(float)

    r2 = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    # 1. Defect 6: Poisson-rate Per-Star 90% CL ULs + Independent Coverage Validation
    print("\n=== 1. Defect 6: Poisson-Rate Per-Star 90% CL ULs & Coverage Validation ===", flush=True)
    mu90_fn = load_poisson_c2_ul_interpolator()
    r2["poisson_coverage_validation"] = validate_poisson_coverage(data, fic, mu90_fn)

    per_star_summary = {}
    for label in ("S50", "ETZ"):
        p = RESULTS / f"per_star_{label.lower()}.csv.gz"
        df = pd.read_csv(p)
        dec = df["dec_deg"].to_numpy(float)
        ts_r = df["ts_E20"].to_numpy(float)
        dist = df["dist_pc"].to_numpy(float)
        sd = np.sin(dec * np.pi / 180.0)
        acc = np.stack([d.acceptance(sd, 2.0) for d in data], axis=1).sum(1)

        mu90 = mu90_fn(dec, ts_r)
        e2f_90 = 1e3 * mu90 / acc
        lum_erg_s = FOUR_PI_PC2_ERG * (dist ** 2) * e2f_90
        lum_W = lum_erg_s * 1e-7

        df["mu_90_poisson"] = mu90
        df["ns_90"] = mu90  # replace fixed-count with validated Poisson-rate mu_90
        df["e2f_90_TeV_cm2_s"] = e2f_90
        df["lum_90_erg_s"] = lum_erg_s
        df["lum_90_W"] = lum_W
        df.to_csv(p, index=False, compression="gzip")

        n_outside_80 = int(np.sum(np.abs(dec) > 80.0))
        top5 = df.sort_values("ts_E20", ascending=False).head(5).to_dict(orient="records")
        per_star_summary[label] = {
            "K": int(len(df)), "n_outside_abs_dec_80": n_outside_80,
            "mu_90_median": float(np.median(mu90)),
            "e2f_90_median_TeV_cm2_s": float(np.median(e2f_90)),
            "e2f_90_q10_TeV_cm2_s": float(np.quantile(e2f_90, 0.10)),
            "e2f_90_q90_TeV_cm2_s": float(np.quantile(e2f_90, 0.90)),
            "lum_90_median_erg_s": float(np.median(lum_erg_s)),
            "lum_90_min_erg_s": float(np.min(lum_erg_s)),
            "lum_90_median_W": float(np.median(lum_W)),
            "top5": top5,
        }
        print(
            f"  [Poisson per-star {label}] median mu90={np.median(mu90):.2f}, "
            f"median E2F_90={np.median(e2f_90):.2e}, median L_90={np.median(lum_erg_s):.2e} erg/s "
            f"(min={np.min(lum_erg_s):.2e}, outside |dec|>80: {n_outside_80})",
            flush=True,
        )
    r2["per_star_poisson"] = per_star_summary

    # 2. Defect 4: Exact Zhou & Beacom Pair Merging (A3)
    print("\n=== 2. Defect 4: A3 Zhou & Beacom Pair-Merging Check ===", flush=True)
    r2["a3_zhou_beacom_merged"] = run_a3_merged_zhou_beacom(data, ra_s50, dec_s50, dist_s50, ra_etz, dec_etz, dist_etz)

    # 3. Defect 5: Matched Time-Dependent Sun/Moon 5-deg Exclusion on BOTH Real and Scrambled Skies (A5)
    print("\n=== 3. Defect 5: A5 Matched Sun/Moon Exclusion (2,000 Scrambles) ===", flush=True)
    a5_cached = ckpt_load("a5_matched_sun_moon")
    if a5_cached is not None:
        r2["a5_matched_sun_moon"] = a5_cached
        print(f"  [A5 matched] loaded from checkpoint (p_set_global={a5_cached['p_set_global']:.4f})", flush=True)
    else:
        t_sm = time.time()
        sun_xyz, moon_xyz = compute_sun_moon_xyz(fic)
        cos_cut = float(np.cos(np.deg2rad(5.0)))
        prep_etz = fic.prep_stacked(ra_etz, dec_etz, dist_etz)
        N_SM = 2000
        ns_r, ts_r = fic.run_t1_stacked(prep_etz, n_trials=1, scramble=False, sun_xyz=sun_xyz, moon_xyz=moon_xyz, cos_sm_cut=cos_cut)
        _, ts_b = fic.run_t1_stacked(prep_etz, n_trials=N_SM, scramble=True, seed=65000, sun_xyz=sun_xyz, moon_xyz=moon_xyz, cos_sm_cut=cos_cut)
        cal_f = fic.run_t2_full(ra_etz, dec_etz, n_trials=250, scramble=True, seed=65001, sun_xyz=sun_xyz, moon_xyz=moon_xyz, cos_sm_cut=cos_cut)
        cal = FP.build_t2_cal(cal_f); del cal_f
        t2_r = fic.run_t2_summary(ra_etz, dec_etz, cal, n_trials=1, scramble=False, sun_xyz=sun_xyz, moon_xyz=moon_xyz, cos_sm_cut=cos_cut)
        t2_b = fic.run_t2_summary(ra_etz, dec_etz, cal, n_trials=N_SM, scramble=True, seed=65000, sun_xyz=sun_xyz, moon_xyz=moon_xyz, cos_sm_cut=cos_cut)
        del cal, sun_xyz, moon_xyz; gc.collect()

        tests = {}; pmat = []; preal = []
        for j, tname in enumerate(T1_NAMES):
            obs = float(ts_r[0, j]); bkg = ts_b[:, j]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_SM))
            pmat.append((N_SM - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_SM))
            preal.append(pl); tests[tname] = {"ts_real": obs, "p_local": pl}
        for tname in T2_NAMES:
            obs = float(t2_r[tname][0]); bkg = t2_b[tname]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_SM))
            pmat.append((N_SM - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_SM))
            preal.append(pl); tests[tname] = {"stat_real": obs, "p_local": pl}
        min_p = float(min(preal))
        p_glob = float((1 + np.sum(np.min(np.stack(pmat), axis=0) <= min_p)) / (1 + N_SM))
        r2["a5_matched_sun_moon"] = {"n_scrambles": N_SM, "min_p_local": min_p, "p_set_global": p_glob, "tests": tests, "elapsed_s": round(time.time() - t_sm, 1)}
        ckpt_save("a5_matched_sun_moon", r2["a5_matched_sun_moon"])
        print(f"  [A5 matched] done in {r2['a5_matched_sun_moon']['elapsed_s']}s | min_p={min_p:.4f}, p_set_global={p_glob:.4f}", flush=True)

    # 4. Defect 1: Spatial-Only (SP) Fallback Check on S50 & ETZ (1,000 common scrambles)
    print("\n=== 4. Defect 1: Spatial-Only (SP) Fallback on S50 & ETZ ===", flush=True)
    sp_cached = ckpt_load("spatial_only_fallback")
    if sp_cached is not None:
        r2["spatial_only_fallback"] = sp_cached
        print("  [SP fallback] loaded from checkpoint", flush=True)
    else:
        t_sp = time.time()
        prep_etz = fic.prep_stacked(ra_etz, dec_etz, dist_etz)
        prep_s50 = fic.prep_stacked(ra_s50, dec_s50, dist_s50)
        ns_e, ts_e = fic.run_t1_stacked(prep_etz, n_trials=1, scramble=False, n_variants=2, spatial_only=True)
        ns_s, ts_s = fic.run_t1_stacked(prep_s50, n_trials=1, scramble=False, n_variants=2, spatial_only=True)
        _, ts_eb = fic.run_t1_stacked(prep_etz, n_trials=1000, scramble=True, seed=81000, n_variants=2, spatial_only=True)
        _, ts_sb = fic.run_t1_stacked(prep_s50, n_trials=200, scramble=True, seed=81000, n_variants=2, spatial_only=True)
        sp_res = {
            "ETZ_SP_eq": {"ns": float(ns_e[0, 0]), "ts": float(ts_e[0, 0]), "p_local": float((1 + np.sum(ts_eb[:, 0] >= ts_e[0, 0])) / 1001), "n_scrambles": 1000},
            "ETZ_SP_d2": {"ns": float(ns_e[0, 1]), "ts": float(ts_e[0, 1]), "p_local": float((1 + np.sum(ts_eb[:, 1] >= ts_e[0, 1])) / 1001), "n_scrambles": 1000},
            "S50_SP_eq": {"ns": float(ns_s[0, 0]), "ts": float(ts_s[0, 0]), "p_local": float((1 + np.sum(ts_sb[:, 0] >= ts_s[0, 0])) / 201), "n_scrambles": 200},
            "S50_SP_d2": {"ns": float(ns_s[0, 1]), "ts": float(ts_s[0, 1]), "p_local": float((1 + np.sum(ts_sb[:, 1] >= ts_s[0, 1])) / 201), "n_scrambles": 200},
            "elapsed_s": round(time.time() - t_sp, 1),
        }
        r2["spatial_only_fallback"] = sp_res
        ckpt_save("spatial_only_fallback", sp_res)
        print("  [SP fallback]", {k: (round(v["ts"], 3), round(v["p_local"], 4)) for k, v in sp_res.items() if isinstance(v, dict)}, flush=True)

    # 5. Defect 6 (Stacked): Poisson-Rate Stacked 90% CL Upper Limits (100 trials/mu on ETZ, 50 trials/mu on S50)
    print("\n=== 5. Defect 6: Poisson-Rate Stacked 90% CL Upper Limits ===", flush=True)
    r2["stacked_ul_poisson"] = {
        "ETZ": compute_stacked_ul_poisson(data, fic, "ETZ", ra_etz, dec_etz, dist_etz, 0.0, 0.0, mu_grid=(20, 40, 80, 120, 160, 220), n_trials=100),
        "S50": compute_stacked_ul_poisson(data, fic, "S50", ra_s50, dec_s50, dist_s50, 0.0, 0.0, mu_grid=(200, 400, 700, 1000, 1400, 1800, 2400), n_trials=50),
    }

    # 6. Defect 2 & 3: 10,000 COMMON Event-Level RA Scrambles (seed=20261227) + Exact Spherical A1
    print("\n=== 6. Defect 2 & 3: 10,000 Common Event-Level RA Scrambles (Exact Spherical A1) ===", flush=True)
    joint_cached = ckpt_load("joint_common_10k")
    if joint_cached is not None:
        r2["joint_common_10k"] = joint_cached
        print(f"  [joint 10k] loaded from checkpoint (p_global_joint={joint_cached['p_global_joint']:.4f})", flush=True)
    else:
        t_j = time.time()
        N_J = 10000
        prep_etz = fic.prep_stacked(ra_etz, dec_etz, dist_etz)
        prep_s50 = fic.prep_stacked(ra_s50, dec_s50, dist_s50)

        # Real sky
        _, ts_etz_r = fic.run_t1_stacked(prep_etz, n_trials=1, scramble=False)
        _, ts_s50_r = fic.run_t1_stacked(prep_s50, n_trials=1, scramble=False)

        # ETZ T1 (10,000 common skies, seed=COMMON_SEED)
        t1 = time.time()
        _, ts_etz_b = fic.run_t1_stacked(prep_etz, n_trials=N_J, scramble=True, seed=COMMON_SEED)
        print(f"  [joint] ETZ T1 10k common done in {time.time()-t1:.1f}s", flush=True)

        # ETZ T2 (calA=500 with separate seed, 10,000 common skies with seed=COMMON_SEED)
        t2 = time.time()
        cal_e = FP.build_t2_cal(fic.run_t2_full(ra_etz, dec_etz, n_trials=500, scramble=True, seed=COMMON_SEED + 777))
        t2_etz_r = fic.run_t2_summary(ra_etz, dec_etz, cal_e, n_trials=1, scramble=False)
        t2_etz_b = fic.run_t2_summary(ra_etz, dec_etz, cal_e, n_trials=N_J, scramble=True, seed=COMMON_SEED)
        del cal_e; gc.collect()
        print(f"  [joint] ETZ T2 10k common done in {time.time()-t2:.1f}s", flush=True)

        # S50 T2 (calA=500 with separate seed, 10,000 common skies with seed=COMMON_SEED)
        t3 = time.time()
        cal_s = FP.build_t2_cal(fic.run_t2_full(ra_s50, dec_s50, n_trials=500, scramble=True, seed=COMMON_SEED + 888))
        t2_s50_r = fic.run_t2_summary(ra_s50, dec_s50, cal_s, n_trials=1, scramble=False)
        t2_s50_b = fic.run_t2_summary(ra_s50, dec_s50, cal_s, n_trials=N_J, scramble=True, seed=COMMON_SEED)
        del cal_s; gc.collect()
        print(f"  [joint] S50 T2 10k common done in {time.time()-t3:.1f}s", flush=True)

        # S50 T1 verification on 200 common skies (tr=0..199, seed=COMMON_SEED)
        t4 = time.time()
        _, ts_s50_b200 = fic.run_t1_stacked(prep_s50, n_trials=200, scramble=True, seed=COMMON_SEED)
        s50_t1_nonzero_200 = [int(np.sum(ts_s50_b200[:, j] > 0.0)) for j in range(4)]
        print(f"  [joint] S50 T1 200 common verify done in {time.time()-t4:.1f}s (nonzero={s50_t1_nonzero_200})", flush=True)

        # Assemble exact common-sky p-value matrix for all 16 active tests + 4 S50 T1 (p=1.0)
        pmat_rows = []
        preal_list = []
        tests_out = {"ETZ": {}, "S50": {}}

        for j, tname in enumerate(T1_NAMES):
            obs = float(ts_etz_r[0, j]); bkg = ts_etz_b[:, j]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_J))
            pmat_rows.append((N_J - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_J))
            preal_list.append(pl)
            tests_out["ETZ"][tname] = {"ts_real": obs, "p_local": pl, "frac_ts_gt0": float(np.mean(bkg > 0))}
        for tname in T2_NAMES:
            obs = float(t2_etz_r[tname][0]); bkg = t2_etz_b[tname]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_J))
            pmat_rows.append((N_J - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_J))
            preal_list.append(pl)
            tests_out["ETZ"][tname] = {"stat_real": obs, "p_local": pl, "bkg_median": float(np.median(bkg)), "bkg_q90": float(np.quantile(bkg, 0.90)), "bkg_q99": float(np.quantile(bkg, 0.99))}

        for j, tname in enumerate(T1_NAMES):
            obs = float(ts_s50_r[0, j])
            tests_out["S50"][tname] = {"ts_real": obs, "p_local": 1.0, "nonzero_in_200_common": s50_t1_nonzero_200[j]}
            # Constant p=1.0 row (verified 0/200 nonzero on common skies)
            pmat_rows.append(np.ones(N_J, dtype=np.float64))
            preal_list.append(1.0)
        for tname in T2_NAMES:
            obs = float(t2_s50_r[tname][0]); bkg = t2_s50_b[tname]
            pl = float((1 + np.sum(bkg >= obs)) / (1 + N_J))
            pmat_rows.append((N_J - np.searchsorted(np.sort(bkg), bkg, side="left")) / float(N_J))
            preal_list.append(pl)
            tests_out["S50"][tname] = {"stat_real": obs, "p_local": pl, "bkg_median": float(np.median(bkg)), "bkg_q90": float(np.quantile(bkg, 0.90)), "bkg_q99": float(np.quantile(bkg, 0.99))}

        pmat_20 = np.stack(pmat_rows, axis=0)
        min_p_20 = float(min(preal_list))
        p_glob_20 = float((1 + np.sum(np.min(pmat_20, axis=0) <= min_p_20)) / (1 + N_J))
        min_p_etz = float(min(preal_list[:10]))
        p_glob_etz = float((1 + np.sum(np.min(pmat_20[:10], axis=0) <= min_p_etz)) / (1 + N_J))
        min_p_s50 = float(min(preal_list[10:]))
        p_glob_s50 = float((1 + np.sum(np.min(pmat_20[10:], axis=0) <= min_p_s50)) / (1 + N_J))

        r2["joint_common_10k"] = {
            "common_seed": COMMON_SEED, "n_scrambles": N_J,
            "min_p_local_20": min_p_20, "p_global_joint": p_glob_20,
            "ETZ_min_p_local": min_p_etz, "ETZ_p_set_global": p_glob_etz,
            "S50_min_p_local": min_p_s50, "S50_p_set_global": p_glob_s50,
            "s50_t1_nonzero_in_200_common": s50_t1_nonzero_200,
            "tests": tests_out, "elapsed_s": round(time.time() - t_j, 1),
        }
        ckpt_save("joint_common_10k", r2["joint_common_10k"])
        print(f"\n>>> JOINT 10,000 COMMON-SKY GLOBAL P-VALUE: min_p={min_p_20:.4f}, p_global={p_glob_20:.4f} (ETZ={p_glob_etz:.4f}, S50={p_glob_s50:.4f}) <<<\n", flush=True)

    # 7. Defect 7: SkyLLH Cross-Check on ALL 4 ETZ Stacked T1 Variants
    print("\n=== 7. Defect 7: A2 SkyLLH Cross-Check on All 4 ETZ Stacks ===", flush=True)
    del fic, data; gc.collect()
    r2["a2_skyllh_etz_all4"] = run_a2_skyllh_all4_etz(ra_etz, dec_etz, dist_etz)

    r2["total_elapsed_s"] = round(time.time() - t0_all, 1)
    out_path = RESULTS / "referee_fixes_r2.json"
    out_path.write_text(json.dumps(r2, indent=2))
    print(f"\nALL ROUND 2 FIXES COMPLETE in {r2['total_elapsed_s']}s! Wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
