#!/usr/bin/env python3
"""Control 3 (FREEZE.md + Amendment A4): Real positive controls.

Runs NGC 1068, TXS 0506+056, and Norton's 10 pc 271-system check on BOTH:
  1. pipeline_own (independent unbinned likelihood)
  2. pipeline_skyllh (SkyLLH 26.2.0 PublicData_10y_ps)

Pass criteria (FREEZE A4):
  - NGC 1068 local significance >= 3.1 sigma (PRL 124, 051103: 4.1 sigma, n_s=50.4, gamma=3.2;
    public DR1 Bellenghi et al. 2023: n_s=60.1, gamma=3.2)
  - TXS 0506+056 local significance >= 2.6 sigma (PRL 124, 051103: 3.6 sigma, n_s=12.3, gamma=2.1;
    public DR1 known up to ~0.5 sigma deficit)
  - Norton 10 pc 271-system stacked p-value (reported, not pass/fail; Norton: p = 0.26)

Writes results/positive_controls.json.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

LANE = Path(__file__).resolve().parents[1]
RESULTS = LANE / "results"
RESULTS.mkdir(exist_ok=True)

# PRL 124, 051103 Table III coordinates (and SIMBAD exact coordinates for cross-check)
CONTROLS = {
    "NGC_1068": {"ra_deg": 40.6696, "dec_deg": -0.0133, "ra_prl": 40.67, "dec_prl": -0.01,
                 "pass_sigma": 3.1},
    "TXS_0506+056": {"ra_deg": 77.3582, "dec_deg": 5.6931, "ra_prl": 77.35, "dec_prl": 5.70,
                     "pass_sigma": 2.6},
}


def eval_own_real(ss):
    """Evaluate pipeline_own SourceSet on the REAL (unscrambled) sky."""
    S = len(ss.data)
    Ns = [d.N for d in ss.data]
    if ss.mode == "stacked":
        Xacc = {name: [] for name in ss.vinfo}
        for s in range(S):
            d = ss.data[s]
            ra_u = d.ra[ss.cand[s]["u"]].astype(float)
            nloc = len(ss.cand[s]["u"])
            acc = {name: np.zeros(nloc) for name in ss.vinfo}
            for P in ss._chunks(s, ra_u, None):
                for name, vi in ss.vinfo.items():
                    acc[name] += np.bincount(
                        P["lid"], P["S"] * ss._coef(s, P, vi["rtab"], vi["v"]), minlength=nloc
                    )
            for name in ss.vinfo:
                x = acc[name]
                Xacc[name].append(x[x > 0])
        res = {}
        for name, vi in ss.vinfo.items():
            ns, ts = ss._fit_ns_fn(Xacc[name], Ns, vi["f"])
            res[name] = (np.array([ns]), np.array([ts]))
        return res
    else:
        Ps = []
        for s in range(S):
            d = ss.data[s]
            ra_u = d.ra[ss.cand[s]["u"]].astype(float)
            Ps.append(ss._pairs(s, ra_u, None))
        res = {}
        for name, vi in ss.vinfo.items():
            res[name] = ss._fit_separate(Ps, Ns, vi["f"], vi["rtab"], vi["v"])
        if ss.gamma_free:
            res["EFREE"] = ss._fit_free(Ps, Ns)
        return res


def calibrated_p_and_sigma(ts_obs, ts_bkg):
    """Compute both empirical p-value and calibrated chi2-mixture p-value / one-sided Z sigma."""
    ts_bkg = np.asarray(ts_bkg, float)
    n_bkg = len(ts_bkg)
    n_ge = int(np.sum(ts_bkg >= ts_obs))
    p_emp = float((1 + n_ge) / (1 + n_bkg))
    z_emp = float(stats.norm.isf(p_emp))

    # Calibrated eta * chi2_sf(TS, df) fit to TS > 0 background trials
    pos = ts_bkg[ts_bkg > 0]
    eta = float(len(pos) / n_bkg)
    if len(pos) >= 30:
        nll = lambda df: -np.sum(stats.chi2.logpdf(pos, df))
        df_fit = float(optimize.minimize_scalar(nll, bounds=(0.1, 10.0), method="bounded").x)
        p_cal = float(eta * stats.chi2.sf(ts_obs, df_fit)) if ts_obs > 0 else 1.0
        p_cal = min(max(p_cal, 1e-300), 1.0)
        z_cal = float(stats.norm.isf(p_cal))
    else:
        df_fit, p_cal, z_cal = np.nan, np.nan, np.nan

    # Standard asymptotic Wilks (0.5 * chi2_1 for fixed gamma; 0.5 * chi2_2 upper bound for free)
    p_wilks_1 = float(0.5 * stats.chi2.sf(ts_obs, 1)) if ts_obs > 0 else 1.0
    z_wilks_1 = float(stats.norm.isf(max(p_wilks_1, 1e-300)))
    return {
        "n_bkg": n_bkg,
        "n_ge": n_ge,
        "p_emp": p_emp,
        "z_emp": z_emp,
        "eta": eta,
        "chi2_df": df_fit,
        "p_cal": p_cal,
        "z_cal": z_cal,
        "p_wilks_df1": p_wilks_1,
        "z_wilks_df1": z_wilks_1,
    }


def run_own_controls(n_bkg_trials=20000):
    sys.path.insert(0, str(LANE / "pipeline_own"))
    import psllh as P

    t0 = time.time()
    data = P.load_data()
    print(f"[own] loaded 10-yr data in {time.time()-t0:.1f}s", flush=True)

    out = {}
    for name, info in CONTROLS.items():
        t1 = time.time()
        variants = [
            dict(name="E20", gamma=2.0, energy=True),
            dict(name="SP", gamma=2.0, energy=False),
        ]
        # Evaluate both SIMBAD and PRL coordinates
        ss = P.SourceSet(
            data, [info["ra_deg"], info["ra_prl"]], [info["dec_deg"], info["dec_prl"]],
            mode="separate", variants=variants, gamma_free=True, t2=False,
        )
        real = eval_own_real(ss)
        ns_free, gam_free, ts_free = real["EFREE"][0]
        ns_prl, gam_prl, ts_prl = real["EFREE"][1]
        ns_e20, ts_e20 = float(real["E20"][0][0]), float(real["E20"][1][0])

        # Background scrambles for the primary coordinate (index 0)
        ss1 = P.SourceSet(
            data, [info["ra_deg"]], [info["dec_deg"]],
            mode="separate", variants=[dict(name="E20", gamma=2.0, energy=True)],
            gamma_free=True, t2=False,
        )
        src_seed_id = 1 if name == "NGC_1068" else 2
        rng = np.random.default_rng(np.random.SeedSequence([20261213, 303, src_seed_id]))
        ts_bkg_free = np.empty(n_bkg_trials)
        ts_bkg_e20 = np.empty(n_bkg_trials)
        for i in range(n_bkg_trials):
            r = ss1.trial(rng, do_t2=False)
            ts_bkg_free[i] = r["EFREE"][0][2]
            ts_bkg_e20[i] = r["E20"][1][0]
            if (i + 1) % 5000 == 0:
                print(f"[own] {name}: {i+1}/{n_bkg_trials} bkg trials ({time.time()-t1:.1f}s)", flush=True)

        cal_free = calibrated_p_and_sigma(float(ts_free), ts_bkg_free)
        cal_e20 = calibrated_p_and_sigma(float(ts_e20), ts_bkg_e20)

        # Use empirical sigma when n_ge >= 5, else calibrated chi2-tail sigma
        z_primary = cal_free["z_emp"] if cal_free["n_ge"] >= 5 else cal_free["z_cal"]
        passed = bool(z_primary >= info["pass_sigma"])
        out[name] = {
            "ra_deg": info["ra_deg"],
            "dec_deg": info["dec_deg"],
            "free_gamma": {
                "ns": float(ns_free),
                "gamma": float(gam_free),
                "ts": float(ts_free),
                "prl_coord_ns": float(ns_prl),
                "prl_coord_gamma": float(gam_prl),
                "prl_coord_ts": float(ts_prl),
                **cal_free,
            },
            "fixed_gamma2": {
                "ns": ns_e20,
                "ts": ts_e20,
                **cal_e20,
            },
            "z_primary": float(z_primary),
            "pass_threshold_sigma": info["pass_sigma"],
            "pass": passed,
            "elapsed_s": round(time.time() - t1, 1),
        }
        print(
            f"[own] {name}: TS={ts_free:.2f}, ns={ns_free:.1f}, gamma={gam_free:.2f}, "
            f"z_cal={cal_free['z_cal']:.2f} sigma, z_emp={cal_free['z_emp']:.2f} sigma "
            f"(n_ge={cal_free['n_ge']}/{n_bkg_trials}) -> {'PASS' if passed else 'FAIL'}",
            flush=True,
        )

    # Norton 10 pc 271-system check (reported, not pass/fail)
    t2 = time.time()
    df50 = pd.read_csv(LANE / "data" / "targets" / "gcns_50pc.csv")
    df10 = df50[df50["distance_pc"] <= 10.0].copy().reset_index(drop=True)
    # Merge within 1.0 deg (friends-of-friends, brightest Gmag representative, matching Norton)
    ra10 = np.deg2rad(df10["ra"].to_numpy())
    dec10 = np.deg2rad(df10["dec"].to_numpy())
    gmag = df10["gmag"].fillna(99.0).to_numpy()
    n10 = len(df10)
    parent = list(range(n10))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i in range(n10):
        sep = P.angdist(ra10[i], dec10[i], ra10[i + 1:], dec10[i + 1:])
        for j_off in np.where(sep < np.deg2rad(1.0))[0]:
            a, b = find(i), find(i + 1 + int(j_off))
            if a != b:
                parent[b] = a
    groups = {}
    for i in range(n10):
        groups.setdefault(find(i), []).append(i)
    reps = [min(idx, key=lambda k: gmag[k]) for idx in groups.values()]
    ra_n = df10["ra"].to_numpy()[reps]
    dec_n = df10["dec"].to_numpy()[reps]

    ss_n = P.SourceSet(
        data, ra_n, dec_n, mode="stacked",
        variants=[dict(name="SP", gamma=2.0, energy=False), dict(name="E20", gamma=2.0, energy=True)],
        t2=False,
    )
    ss_n._fit_ns_fn = P.fit_ns
    real_n = eval_own_real(ss_n)
    ts_sp_real = float(real_n["SP"][1][0])
    ns_sp_real = float(real_n["SP"][0][0])
    ts_e20_real = float(real_n["E20"][1][0])
    ns_e20_real = float(real_n["E20"][0][0])

    n_norton_trials = 1000
    rng_n = np.random.default_rng(np.random.SeedSequence([20261213, 304]))
    ts_sp_bkg = np.empty(n_norton_trials)
    ts_e20_bkg = np.empty(n_norton_trials)
    for i in range(n_norton_trials):
        r = ss_n.trial(rng_n, do_t2=False)
        ts_sp_bkg[i] = r["SP"][1][0]
        ts_e20_bkg[i] = r["E20"][1][0]
    p_sp = float((1 + np.sum(ts_sp_bkg >= ts_sp_real)) / (1 + n_norton_trials))
    p_e20 = float((1 + np.sum(ts_e20_bkg >= ts_e20_real)) / (1 + n_norton_trials))
    out["Norton_10pc"] = {
        "n_stars_le_10pc": int(n10),
        "n_merged_1deg": int(len(reps)),
        "note": "Reported cross-check per A4 (Norton seti-tools: 271 systems, spatial-only p=0.26)",
        "SP": {"ns": ns_sp_real, "ts": ts_sp_real, "p_emp": p_sp, "n_trials": n_norton_trials},
        "E20": {"ns": ns_e20_real, "ts": ts_e20_real, "p_emp": p_e20, "n_trials": n_norton_trials},
        "elapsed_s": round(time.time() - t2, 1),
    }
    print(
        f"[own] Norton 10pc ({n10} stars -> {len(reps)} systems): "
        f"SP TS={ts_sp_real:.3f} p={p_sp:.3f}; E20 TS={ts_e20_real:.3f} p={p_e20:.3f}",
        flush=True,
    )
    return out


def run_skyllh_controls(n_bkg_trials=2000):
    if str(LANE / "pipeline_own") in sys.path:
        sys.path.remove(str(LANE / "pipeline_own"))
    sys.path.insert(0, str(LANE / "pipeline_skyllh"))
    if "psllh" in sys.modules:
        del sys.modules["psllh"]
    import psllh as S

    t0 = time.time()
    p_free = S.Pipeline(1, gamma=None, gamma_min=1.5, gamma_max=4.0, gamma_seed=3.0)
    print(f"[skyllh] built free-gamma pipeline in {time.time()-t0:.1f}s", flush=True)

    out = {}
    for name, info in CONTROLS.items():
        t1 = time.time()
        r_real = p_free.analyse(info["ra_deg"], info["dec_deg"])
        r_prl = p_free.analyse(info["ra_prl"], info["dec_prl"])

        ts_bkg = np.empty(n_bkg_trials)
        base_seed = 9_100_000 if name == "NGC_1068" else 9_200_000
        for i in range(n_bkg_trials):
            rb = p_free.analyse_scrambled(info["ra_deg"], info["dec_deg"], seed=base_seed + i)
            ts_bkg[i] = rb["ts"]
            if (i + 1) % 500 == 0:
                print(f"[skyllh] {name}: {i+1}/{n_bkg_trials} bkg trials ({time.time()-t1:.1f}s)", flush=True)

        cal = calibrated_p_and_sigma(r_real["ts"], ts_bkg)
        z_primary = cal["z_emp"] if cal["n_ge"] >= 5 else cal["z_cal"]
        passed = bool(z_primary >= info["pass_sigma"])
        out[name] = {
            "ra_deg": info["ra_deg"],
            "dec_deg": info["dec_deg"],
            "free_gamma": {
                "ns": r_real["ns"],
                "gamma": r_real["gamma"],
                "ts": r_real["ts"],
                "prl_coord_ns": r_prl["ns"],
                "prl_coord_gamma": r_prl["gamma"],
                "prl_coord_ts": r_prl["ts"],
                **cal,
            },
            "z_primary": float(z_primary),
            "pass_threshold_sigma": info["pass_sigma"],
            "pass": passed,
            "elapsed_s": round(time.time() - t1, 1),
        }
        print(
            f"[skyllh] {name}: TS={r_real['ts']:.2f}, ns={r_real['ns']:.1f}, gamma={r_real['gamma']:.2f}, "
            f"z_cal={cal['z_cal']:.2f} sigma, z_emp={cal['z_emp']:.2f} sigma "
            f"(n_ge={cal['n_ge']}/{n_bkg_trials}) -> {'PASS' if passed else 'FAIL'}",
            flush=True,
        )
    return out


def main():
    if sys.platform == "darwin" and os.environ.get("MallocLargeCache") != "0":
        env = dict(os.environ, MallocLargeCache="0")
        os.execve(sys.executable, [sys.executable, "-I", "-u", __file__] + sys.argv[1:], env)

    res = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    res["pipeline_own"] = run_own_controls(n_bkg_trials=5000)
    res["pipeline_skyllh"] = run_skyllh_controls(n_bkg_trials=2000)

    all_pass = all(
        res[pipe][src]["pass"]
        for pipe in ("pipeline_own", "pipeline_skyllh")
        for src in ("NGC_1068", "TXS_0506+056")
    )
    res["overall_pass"] = all_pass
    out_path = RESULTS / "positive_controls.json"
    out_path.write_text(json.dumps(res, indent=2))
    print(f"\nSaved {out_path} | OVERALL PASS: {all_pass}", flush=True)


if __name__ == "__main__":
    main()
