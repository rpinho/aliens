#!/usr/bin/env python3
"""Unblinding + Controls C4/C5/A3/A5 + Per-Star 90% CL Flux & Luminosity Upper Limits.

Checkpoints EVERY step to results/ckpt/ and keeps peak RAM < 4 GiB (well below 12 GiB mem_guard).
Uses strict ts_inj > max(ts_obs, med_bkg) for Neyman 90% CL upper limits (TS >= 0 boundary safe).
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
from astropy.coordinates import SkyCoord, get_body, get_sun
from astropy.time import Time
import astropy.units as u
from scipy import stats

LANE = Path(__file__).resolve().parents[1]
TARGETS = LANE / "data" / "targets"
RESULTS = LANE / "results"
CKPT = RESULTS / "ckpt"
RESULTS.mkdir(exist_ok=True)
CKPT.mkdir(exist_ok=True)

sys.path.insert(0, str(LANE / "pipeline_own"))
sys.path.insert(0, str(LANE / "scripts"))

import psllh as P  # noqa: E402
import fast_psllh as FP  # noqa: E402

ERG_PER_TEV = 1.602176634
CM_PER_PC = 3.0856775814913673e18
FOUR_PI_PC2_ERG = 4.0 * np.pi * (CM_PER_PC ** 2) * ERG_PER_TEV

T1_NAMES = ["E20_eq", "E20_d2", "E25_eq", "E25_d2"]
T2_NAMES = ["SUM_1d", "SUM_30d", "SUM_full", "MAX_1d", "MAX_30d", "MAX_full"]


def ckpt_load(name):
    p = CKPT / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def ckpt_save(name, obj):
    p = CKPT / f"{name}.json"
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, indent=2))
    tmp.rename(p)


def check_gates(allow_exploratory_c1c2=False, own_sum=None, sky_sum=None):
    pc_path = RESULTS / "positive_controls.json"
    if not pc_path.exists():
        raise SystemExit("BLOCKED: results/positive_controls.json not found.")
    pc = json.loads(pc_path.read_text())
    if not pc.get("overall_pass", False):
        raise SystemExit("BLOCKED: positive controls did NOT pass.")

    if own_sum is None:
        own_sum_path = LANE / "pipeline_own" / "out" / "summary.json"
        if not own_sum_path.exists():
            raise SystemExit("BLOCKED: pipeline_own/out/summary.json not found.")
        own_sum = json.loads(own_sum_path.read_text())

    if sky_sum is None:
        sky_sum_path = LANE / "pipeline_skyllh" / "out" / "summary.json"
        if not sky_sum_path.exists():
            raise SystemExit("BLOCKED: pipeline_skyllh/out/summary.json not found.")
        sky_sum = json.loads(sky_sum_path.read_text())

    failures = []
    # pipeline_own C1 (T1 E20, E25, SP + T2)
    c1_t1 = own_sum.get("c1_T1", {})
    for key in ("overall_E20", "overall_E25", "overall_SP"):
        rec = c1_t1.get(key, {})
        nf = rec.get("n_fail", 1)
        if nf > 0:
            failures.append(f"own C1 {key}: {nf}/{rec.get('n_tests', '?')} failed")
    c1_t2 = own_sum.get("c1_T2", {}).get("overall", {})
    if c1_t2.get("n_fail", 1) > 0:
        failures.append(f"own C1 T2: {c1_t2.get('n_fail')}/{c1_t2.get('n_tests', '?')} failed")

    # pipeline_own C2 (single smear/data_angerr + stacked smear/data_angerr)
    c2_t1 = own_sum.get("c2_T1", {})
    for key in (
        "overall_single_smear_E20", "overall_single_smear_SP", "overall_single_smear_EFREE",
        "overall_single_data_angerr_E20", "overall_single_data_angerr_SP", "overall_single_data_angerr_EFREE",
    ):
        rec = c2_t1.get(key, {})
        n_pass, n_pos = rec.get("n_pass", 0), rec.get("n_pos", 21)
        if n_pass < n_pos:
            failures.append(f"own C2 {key}: {n_pass}/{n_pos} pass")
    for key in ("stack_smear_E20", "stack_smear_SP", "stack_data_angerr_E20", "stack_data_angerr_SP"):
        rec = c2_t1.get(key, {})
        if not rec.get("pass_bias", False):
            failures.append(f"own C2 {key}: pass_bias=False (worst_bias={rec.get('worst_bias_ge10')})")

    # pipeline_skyllh C1 & C2 verdicts
    sky_v = sky_sum.get("verdicts", {})
    for key in (
        "C1_single_empirical", "C1_single_chi2fit", "C1_stack_empirical", "C1_stack_chi2fit",
        "C2_single_bias", "C2_stack_bias",
    ):
        if not sky_v.get(key, False):
            failures.append(f"skyllh {key}: False")

    if failures and not allow_exploratory_c1c2:
        raise SystemExit(
            f"BLOCKED: {len(failures)} C1/C2 strict gate(s) failed: "
            + "; ".join(failures)
            + ". Pass --allow-exploratory-c1c2 for exploratory run."
        )
    print(
        f"GATES CHECKED: C3 positive controls PASS; {len(failures)} C1/C2 strict gate failures; "
        f"exploratory_c1c2={allow_exploratory_c1c2}.",
        flush=True,
    )


def galactic_lat_deg(ra_deg, dec_deg):
    c = SkyCoord(ra=np.asarray(ra_deg) * u.deg, dec=np.asarray(dec_deg) * u.deg, frame="icrs")
    return c.galactic.b.deg


def load_target_csv(fname):
    df = pd.read_csv(TARGETS / fname)
    ra = df["ra"].to_numpy(dtype=np.float64)
    dec = df["dec"].to_numpy(dtype=np.float64)
    if "distance_pc" in df.columns:
        dist = df["distance_pc"].fillna(df["distance_pc"].median()).to_numpy(dtype=np.float64)
    else:
        dist = np.full(len(df), 50.0, dtype=np.float64)
    return df, ra, dec, dist


def sample_dec_matched(df_pool, target_dec, seed):
    rng = np.random.default_rng(seed)
    pool_dec = df_pool["dec"].to_numpy(dtype=np.float64)
    edges = np.linspace(-90.0, 90.0, 181)
    t_bins = np.clip(np.digitize(target_dec, edges) - 1, 0, 179)
    p_bins = np.clip(np.digitize(pool_dec, edges) - 1, 0, 179)
    chosen = []
    for b in range(180):
        need = int(np.sum(t_bins == b))
        if need == 0:
            continue
        avail = np.flatnonzero(p_bins == b)
        chosen.append(rng.choice(avail, size=need, replace=(len(avail) < need)))
    idx = np.concatenate(chosen)
    sub = df_pool.iloc[idx].reset_index(drop=True)
    return sub, sub["ra"].to_numpy(float), sub["dec"].to_numpy(float), sub["distance_pc"].to_numpy(float)


def make_sun_moon_masks(data, exclude_deg=5.0):
    mjd_all = np.concatenate([d.mjd for d in data])
    mjd_min, mjd_max = float(mjd_all.min()) - 0.1, float(mjd_all.max()) + 0.1
    grid = np.arange(mjd_min, mjd_max + 0.1, 1.0 / 12.0)
    t_grid = Time(grid, format="mjd")
    sun_xyz = get_sun(t_grid).cartesian.xyz.value
    moon_xyz = get_body("moon", t_grid).cartesian.xyz.value
    cos_cut = np.cos(np.deg2rad(exclude_deg))

    masks = []
    n_drop_sun, n_drop_moon, n_drop_any = 0, 0, 0
    for d in data:
        sx = np.interp(d.mjd, grid, sun_xyz[0]); sy = np.interp(d.mjd, grid, sun_xyz[1]); sz = np.interp(d.mjd, grid, sun_xyz[2])
        sn = np.sqrt(sx * sx + sy * sy + sz * sz); sx /= sn; sy /= sn; sz /= sn
        mx = np.interp(d.mjd, grid, moon_xyz[0]); my = np.interp(d.mjd, grid, moon_xyz[1]); mz = np.interp(d.mjd, grid, moon_xyz[2])
        mn = np.sqrt(mx * mx + my * my + mz * mz); mx /= mn; my /= mn; mz /= mn
        ex = np.cos(d.dec) * np.cos(d.ra); ey = np.cos(d.dec) * np.sin(d.ra); ez = np.sin(d.dec)
        near_sun = (ex * sx + ey * sy + ez * sz) >= cos_cut
        near_moon = (ex * mx + ey * my + ez * mz) >= cos_cut
        keep = ~(near_sun | near_moon)
        masks.append(keep)
        n_drop_sun += int(near_sun.sum()); n_drop_moon += int(near_moon.sum()); n_drop_any += int((~keep).sum())
    return masks, {"n_drop_sun": n_drop_sun, "n_drop_moon": n_drop_moon, "n_drop_any": n_drop_any}


def load_strict_c2_ul_interpolator():
    """Strict ts_inj > max(ts_obs, med_bkg) Neyman 90% CL interpolator from C2 smear injections."""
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
    ts_grid = np.stack(ts_grid, axis=0)

    def ns90_at_dec_idx(i, ts_obs):
        thr = max(float(ts_obs), float(med_bkg[i]))
        frac = np.mean(ts_grid[i] > thr, axis=1)  # STRICT >
        f = np.maximum.accumulate(frac)
        if f[0] >= 0.9:
            return float(ngrid[0])
        if f[-1] < 0.9:
            slope = max((f[-1] - f[-2]) / max(ngrid[-1] - ngrid[-2], 1.0), 1e-4)
            return float(ngrid[-1] + (0.9 - f[-1]) / slope)
        j = int(np.argmax(f >= 0.9))
        x0, x1, y0, y1 = ngrid[j - 1], ngrid[j], f[j - 1], f[j]
        return float(x0 + (0.9 - y0) * (x1 - x0) / max(y1 - y0, 1e-12))

    def ns90_vector(dec_arr, ts_arr):
        out = np.empty(len(dec_arr), dtype=np.float64)
        for k, (dec, ts) in enumerate(zip(dec_arr, ts_arr)):
            idx = np.interp(dec, decs, np.arange(len(decs)))
            i0 = int(np.floor(idx))
            i1 = min(i0 + 1, len(decs) - 1)
            t = idx - i0
            v0 = ns90_at_dec_idx(i0, ts)
            v1 = ns90_at_dec_idx(i1, ts) if i1 != i0 else v0
            out[k] = v0 * (1.0 - t) + v1 * t
        return out

    return ns90_vector


def eval_suite(fic, name, ra, dec, dist, n_scrambles=10000, n_cal_t2=500, seed_base=1000, save_pmat=False):
    cached = ckpt_load(f"suite_{name}")
    pmat_path = CKPT / f"pmat_{name}.npy"
    if cached is not None and (not save_pmat or pmat_path.exists()):
        print(f"[{name}] loaded from checkpoint (p_set_global={cached['p_set_global']:.4f})", flush=True)
        pmat = np.load(pmat_path) if save_pmat else None
        preal = [cached["tests"][k]["p_local"] for k in T1_NAMES + T2_NAMES]
        return cached, pmat, preal

    t0 = time.time()
    prep = fic.prep_stacked(ra, dec, dist_pc=dist)
    ns_real, ts_real = fic.run_t1_stacked(prep, n_trials=1, scramble=False, seed=seed_base)

    t_a = time.time()
    _, ts_bkg = fic.run_t1_stacked(prep, n_trials=n_scrambles, scramble=True, seed=seed_base + 1)
    print(f"  [{name}] T1 {n_scrambles} scrambles done in {time.time()-t_a:.1f}s", flush=True)

    t_b = time.time()
    cal_full = fic.run_t2_full(ra, dec, n_trials=n_cal_t2, scramble=True, seed=seed_base + 2)
    cal = FP.build_t2_cal(cal_full)
    del cal_full
    gc.collect()
    t2_real_s = fic.run_t2_summary(ra, dec, cal, n_trials=1, scramble=False, seed=seed_base + 3)
    t2_bkg_s = fic.run_t2_summary(ra, dec, cal, n_trials=n_scrambles, scramble=True, seed=seed_base + 4)
    del cal
    gc.collect()
    print(f"  [{name}] T2 cal({n_cal_t2})+{n_scrambles} scrambles done in {time.time()-t_b:.1f}s", flush=True)

    tests = {}
    p_bkg_mat = []
    p_real_vec = []

    for j, tname in enumerate(T1_NAMES):
        obs = float(ts_real[0, j])
        bkg = ts_bkg[:, j]
        p_loc = float((1 + np.sum(bkg >= obs)) / (1 + n_scrambles))
        s_bkg = np.sort(bkg)
        p_b = (n_scrambles - np.searchsorted(s_bkg, bkg, side="left")) / float(n_scrambles)
        p_bkg_mat.append(p_b)
        p_real_vec.append(p_loc)
        tests[tname] = {
            "ns_real": float(ns_real[0, j]), "ts_real": obs, "p_local": p_loc,
            "bkg_median": float(np.median(bkg)), "bkg_q90": float(np.quantile(bkg, 0.90)),
            "bkg_q99": float(np.quantile(bkg, 0.99)), "acc_per_phi0": float(prep["acc"][tname]),
        }

    for tname in T2_NAMES:
        obs = float(t2_real_s[tname][0])
        bkg = t2_bkg_s[tname]
        p_loc = float((1 + np.sum(bkg >= obs)) / (1 + n_scrambles))
        s_bkg = np.sort(bkg)
        p_b = (n_scrambles - np.searchsorted(s_bkg, bkg, side="left")) / float(n_scrambles)
        p_bkg_mat.append(p_b)
        p_real_vec.append(p_loc)
        tests[tname] = {
            "stat_real": obs, "p_local": p_loc,
            "bkg_median": float(np.median(bkg)), "bkg_q90": float(np.quantile(bkg, 0.90)),
            "bkg_q99": float(np.quantile(bkg, 0.99)),
        }

    p_bkg_mat = np.stack(p_bkg_mat, axis=0)
    min_p_real = float(min(p_real_vec))
    p_set_global = float((1 + np.sum(np.min(p_bkg_mat, axis=0) <= min_p_real)) / (1 + n_scrambles))

    dt = time.time() - t0
    rec = {
        "name": name, "K": int(len(ra)), "n_scrambles": int(n_scrambles),
        "n_cal_t2": int(n_cal_t2), "tests": tests,
        "min_p_local": min_p_real, "p_set_global": p_set_global, "elapsed_s": round(dt, 1),
    }
    ckpt_save(f"suite_{name}", rec)
    if save_pmat:
        np.save(pmat_path, p_bkg_mat.astype(np.float32))
    print(f"[{name}] K={len(ra)} n_scr={n_scrambles} done in {dt:.1f}s | min_p_local={min_p_real:.4f}, p_set_global={p_set_global:.4f}", flush=True)
    return rec, p_bkg_mat, p_real_vec


def compute_stacked_ul_strict(data, fic, label, ra, dec, dist, ts_real_eq, ts_real_d2, n_inj_grid, n_trials=20):
    cached = ckpt_load(f"stacked_ul_{label}")
    if cached is not None:
        print(f"[UL {label}] loaded from checkpoint", flush=True)
        return cached
    prep = fic.prep_stacked(ra, dec, dist_pc=dist)
    out = {}
    for wname, w_arr, v_idx, ts_obs in [
        ("E20_eq", np.ones(len(ra)), 0, ts_real_eq),
        ("E20_d2", 1.0 / np.maximum(dist, 0.1) ** 2, 1, ts_real_d2),
    ]:
        t0 = time.time()
        thr = max(float(ts_obs), 0.0)
        fracs = []
        rng = np.random.default_rng(99100 + v_idx + (1000 if label == "ETZ" else 0))
        for n_inj in n_inj_grid:
            ts_inj = np.empty(n_trials)
            for t in range(n_trials):
                inj = P.make_injection(data, rng, ra, dec, int(n_inj), gamma=2.0, mode="smear", weights=w_arr)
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
            frac = float(np.mean(ts_inj > thr))  # STRICT >
            fracs.append(frac)
            print(f"  [{label} {wname}] n_inj={n_inj}: P(TS > {thr:.3f}) = {frac:.2f}", flush=True)
            if frac >= 0.92:
                break
        ng_used = np.array(n_inj_grid[:len(fracs)], float)
        f_env = np.maximum.accumulate(np.array(fracs))
        if f_env[-1] >= 0.9:
            j = int(np.argmax(f_env >= 0.9))
            ns90 = float(ng_used[0]) if j == 0 else float(ng_used[j - 1] + (0.9 - f_env[j - 1]) * (ng_used[j] - ng_used[j - 1]) / max(f_env[j] - f_env[j - 1], 1e-12))
        else:
            ns90 = float("nan")
        acc = prep["acc"][wname]
        e2f_total = float(1e3 * ns90 / acc) if np.isfinite(ns90) else float("nan")
        out[wname] = {
            "ns_90": ns90, "acc_per_phi0": float(acc),
            "e2f_total_TeV_cm2_s": e2f_total,
            "e2f_per_star_mean_TeV_cm2_s": float(e2f_total / len(ra)) if np.isfinite(e2f_total) else float("nan"),
            "n_inj_grid": ng_used.tolist(), "pass_frac": fracs,
            "n_trials_per_point": n_trials, "elapsed_s": round(time.time() - t0, 1),
        }
        print(f"  => [{label} {wname}] ns90={ns90:.1f}, E2F_total={e2f_total:.2e} TeV cm^-2 s^-1", flush=True)
    ckpt_save(f"stacked_ul_{label}", out)
    return out


def run_per_star_analysis(fic, label, df, ra, dec, dist, ns90_fn, n_scrambles_max=2000, seed=5000):
    cached = ckpt_load(f"per_star_{label}")
    if cached is not None:
        print(f"[per-star {label}] loaded from checkpoint (max_ts={cached['max_ts_obs']:.2f}, p_post={cached['p_post_best']:.4f})", flush=True)
        return cached
    t0 = time.time()
    ns_real, ts_real, _, acc = fic.run_per_star_t1(ra, dec, n_trials=1, scramble=False, summary_only=False)
    ns_r = ns_real[0]; ts_r = ts_real[0]

    _, max_ts_bkg, _, _ = fic.run_per_star_t1(ra, dec, n_trials=n_scrambles_max, scramble=True, seed=seed, summary_only=True)
    p_loc = np.where(ts_r > 0, 0.5 * stats.chi2.sf(np.maximum(ts_r, 1e-300), 1), 1.0)
    s_max = np.sort(max_ts_bkg)
    p_post = (1.0 + (n_scrambles_max - np.searchsorted(s_max, ts_r, side="left"))) / (1.0 + n_scrambles_max)

    ns90 = ns90_fn(dec, ts_r)
    e2f_90 = 1e3 * ns90 / acc
    lum_erg_s = FOUR_PI_PC2_ERG * (dist ** 2) * e2f_90
    lum_W = lum_erg_s * 1e-7

    out_df = pd.DataFrame({
        "source_id": df["source_id"].astype(str) if "source_id" in df.columns else np.arange(len(df)),
        "ra_deg": ra, "dec_deg": dec, "dist_pc": dist,
        "ts_E20": ts_r, "ns_E20": ns_r, "p_local_wilks": p_loc, "p_post_trial": p_post,
        "ns_90": ns90, "e2f_90_TeV_cm2_s": e2f_90, "lum_90_erg_s": lum_erg_s, "lum_90_W": lum_W,
    })
    csv_path = RESULTS / f"per_star_{label.lower()}.csv.gz"
    out_df.to_csv(csv_path, index=False, compression="gzip")

    top = out_df.sort_values("ts_E20", ascending=False).head(15)
    best = top.iloc[0]
    dt = time.time() - t0
    rec = {
        "K": int(len(ra)), "n_scrambles_max_ts": int(n_scrambles_max),
        "max_ts_obs": float(best["ts_E20"]), "max_ts_bkg_median": float(np.median(max_ts_bkg)),
        "max_ts_bkg_q90": float(np.quantile(max_ts_bkg, 0.90)), "max_ts_bkg_q99": float(np.quantile(max_ts_bkg, 0.99)),
        "p_post_best": float(best["p_post_trial"]), "ns_90_median": float(np.median(ns90)),
        "e2f_90_median_TeV_cm2_s": float(np.median(e2f_90)),
        "e2f_90_q10_TeV_cm2_s": float(np.quantile(e2f_90, 0.10)),
        "e2f_90_q90_TeV_cm2_s": float(np.quantile(e2f_90, 0.90)),
        "lum_90_median_erg_s": float(np.median(lum_erg_s)),
        "lum_90_min_erg_s": float(np.min(lum_erg_s)),
        "lum_90_median_W": float(np.median(lum_W)),
        "top15": top.to_dict(orient="records"), "csv_path": str(csv_path), "elapsed_s": round(dt, 1),
    }
    ckpt_save(f"per_star_{label}", rec)
    print(
        f"[per-star {label}] K={len(ra)} n_scr={n_scrambles_max} in {dt:.1f}s | "
        f"top {best['source_id']} (d={best['dist_pc']:.2f} pc, dec={best['dec_deg']:+.2f}): "
        f"TS={best['ts_E20']:.2f}, ns={best['ns_E20']:.1f}, p_post={best['p_post_trial']:.4f} | "
        f"median E2F_90={np.median(e2f_90):.2e} TeV cm^-2 s^-1, median L_90={np.median(lum_erg_s):.2e} erg/s",
        flush=True,
    )
    gc.collect()
    return rec


def run_skyllh_crosscheck(etz_ra, etz_dec, etz_dist, top_s50, top_etz):
    cached = ckpt_load("skyllh_crosscheck")
    if cached is not None:
        print("[skyllh crosscheck] loaded from checkpoint", flush=True)
        return cached
    if str(LANE / "pipeline_own") in sys.path:
        sys.path.remove(str(LANE / "pipeline_own"))
    sys.path.insert(0, str(LANE / "pipeline_skyllh"))
    if "psllh" in sys.modules:
        del sys.modules["psllh"]
    import psllh as S

    out = {}
    t0 = time.time()
    p1 = S.Pipeline(1, gamma=2.0)
    out["top_s50_skyllh"] = []
    for row in top_s50[:5]:
        r = p1.analyse(row["ra_deg"], row["dec_deg"])
        out["top_s50_skyllh"].append({
            "source_id": row["source_id"], "ra_deg": row["ra_deg"], "dec_deg": row["dec_deg"],
            "own_ts": row["ts_E20"], "own_ns": row["ns_E20"], "skyllh_ts": r["ts"], "skyllh_ns": r["ns"],
        })
    out["top_etz_skyllh"] = []
    for row in top_etz[:5]:
        r = p1.analyse(row["ra_deg"], row["dec_deg"])
        out["top_etz_skyllh"].append({
            "source_id": row["source_id"], "ra_deg": row["ra_deg"], "dec_deg": row["dec_deg"],
            "own_ts": row["ts_E20"], "own_ns": row["ns_E20"], "skyllh_ts": r["ts"], "skyllh_ns": r["ns"],
        })
    del p1
    p_etz = S.Pipeline(len(etz_ra), gamma=2.0, init_ra_dec=(etz_ra, etz_dec), evt_sel_delta_angle_deg=5.0)
    r_eq = p_etz.analyse(etz_ra, etz_dec, weights=np.ones(len(etz_ra)))
    r_d2 = p_etz.analyse(etz_ra, etz_dec, weights=1.0 / np.maximum(etz_dist, 0.1) ** 2)
    out["etz_stacked_skyllh_E20"] = {"equal": r_eq, "inv_d2": r_d2}
    out["elapsed_s"] = round(time.time() - t0, 1)
    ckpt_save("skyllh_crosscheck", out)
    print(f"[skyllh crosscheck] done in {out['elapsed_s']}s | ETZ eq TS={r_eq['ts']:.3f}, d2 TS={r_d2['ts']:.3f}", flush=True)
    return out


def main():
    if sys.platform == "darwin" and os.environ.get("MallocLargeCache") != "0":
        env = dict(os.environ, MallocLargeCache="0")
        os.execve(sys.executable, [sys.executable, "-I", "-u", __file__] + sys.argv[1:], env)

    check_gates(allow_exploratory_c1c2=("--allow-exploratory-c1c2" in sys.argv))
    t_start = time.time()
    data = P.load_data()
    fic = FP.FastIceCube(data, n_sdec=200)
    ns90_fn = load_strict_c2_ul_interpolator()

    df_s50, ra_s50, dec_s50, dist_s50 = load_target_csv("gcns_50pc_dedup0.1deg.csv")
    df_etz, ra_etz, dec_etz, dist_etz = load_target_csv("etz_kf2021_dedup0.1deg.csv")

    results = {"timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}

    # 1. Per-Star Unblinding FIRST (fast, < 5 min, low RAM!)
    print("\n=== Per-Star Unblinding & Strict 90% CL Flux / Luminosity Limits ===", flush=True)
    results["per_star"] = {
        "ETZ": run_per_star_analysis(fic, "ETZ", df_etz, ra_etz, dec_etz, dist_etz, ns90_fn, n_scrambles_max=2000, seed=30000),
        "S50": run_per_star_analysis(fic, "S50", df_s50, ra_s50, dec_s50, dist_s50, ns90_fn, n_scrambles_max=100, seed=31000),
    }

    # 2. Primary ETZ (10,000 scrambles, ~10 min) + Primary S50 (10,000 scrambles)
    print("\n=== PRIMARY UNBLINDING (10,000 RA scrambles) ===", flush=True)
    N_SCR = 10000
    res_etz, pmat_etz, preal_etz = eval_suite(fic, "ETZ", ra_etz, dec_etz, dist_etz, n_scrambles=N_SCR, n_cal_t2=500, seed_base=20000, save_pmat=True)
    res_s50, pmat_s50, preal_s50 = eval_suite(fic, "S50", ra_s50, dec_s50, dist_s50, n_scrambles=N_SCR, n_cal_t2=500, seed_base=10000, save_pmat=True)

    pmat_all20 = np.concatenate([pmat_s50, pmat_etz], axis=0)
    min_p_real_20 = float(min(preal_s50 + preal_etz))
    p_global_20 = float((1 + np.sum(np.min(pmat_all20, axis=0) <= min_p_real_20)) / (1 + N_SCR))
    print(f"\n>>> PRIMARY 20-TEST GLOBAL P-VALUE: min_p_local={min_p_real_20:.4f}, p_global={p_global_20:.4f} <<<\n", flush=True)
    results["primary"] = {
        "S50": res_s50, "ETZ": res_etz, "n_tests_family": 20, "n_scrambles": N_SCR,
        "min_p_local_20": min_p_real_20, "p_global_20": p_global_20,
        "exceeds_3sigma_threshold": bool(p_global_20 < 0.0027),
    }

    # 3. Stacked 90% CL Flux Upper Limits (strict >)
    print("\n=== Stacked 90% CL Flux Upper Limits (strict >) ===", flush=True)
    results["stacked_upper_limits"] = {
        "ETZ": compute_stacked_ul_strict(data, fic, "ETZ", ra_etz, dec_etz, dist_etz, res_etz["tests"]["E20_eq"]["ts_real"], res_etz["tests"]["E20_d2"]["ts_real"], n_inj_grid=(20, 40, 80, 140, 220, 350, 500), n_trials=20),
        "S50": compute_stacked_ul_strict(data, fic, "S50", ra_s50, dec_s50, dist_s50, res_s50["tests"]["E20_eq"]["ts_real"], res_s50["tests"]["E20_d2"]["ts_real"], n_inj_grid=(100, 300, 600, 1000, 1600, 2500, 4000), n_trials=15),
    }

    # 4. C4 Negative Population Controls
    print("\n=== C4: Negative Population Controls (C50_100 & RAND) ===", flush=True)
    df_pool = pd.read_csv(TARGETS / "control_gcns_50_100pc_nonetz_dedup0.1deg.csv")
    _, ra_c50_s50, dec_c50_s50, dist_c50_s50 = sample_dec_matched(df_pool, dec_s50, seed=4001)
    _, ra_c50_etz, dec_c50_etz, dist_c50_etz = sample_dec_matched(df_pool, dec_etz, seed=4002)
    del df_pool; gc.collect()
    rng_rand = np.random.default_rng(4003)
    ra_rand_s50 = rng_rand.uniform(0, 360, len(dec_s50))
    ra_rand_etz = rng_rand.uniform(0, 360, len(dec_etz))

    c4 = {}
    c4["C50_100_S50"], _, _ = eval_suite(fic, "C50_100_S50", ra_c50_s50, dec_c50_s50, dist_c50_s50, n_scrambles=1000, n_cal_t2=250, seed_base=4100)
    c4["C50_100_ETZ"], _, _ = eval_suite(fic, "C50_100_ETZ", ra_c50_etz, dec_c50_etz, dist_c50_etz, n_scrambles=2000, n_cal_t2=250, seed_base=4200)
    c4["RAND_S50"], _, _ = eval_suite(fic, "RAND_S50", ra_rand_s50, dec_s50, dist_s50, n_scrambles=1000, n_cal_t2=250, seed_base=4300)
    c4["RAND_ETZ"], _, _ = eval_suite(fic, "RAND_ETZ", ra_rand_etz, dec_etz, dist_etz, n_scrambles=2000, n_cal_t2=250, seed_base=4400)
    c4["all_pass_p_gt_001"] = all(v["p_set_global"] > 0.01 for v in c4.values())
    results["C4_negative_controls"] = c4

    # 5. C5 Galactic Plane Cut (|b| >= 10 deg)
    print("\n=== C5: Galactic Plane Cut (|b| >= 10 deg) ===", flush=True)
    b_s50 = np.abs(galactic_lat_deg(ra_s50, dec_s50)) >= 10.0
    b_etz = np.abs(galactic_lat_deg(ra_etz, dec_etz)) >= 10.0
    c5 = {}
    c5["S50_noGP"], _, _ = eval_suite(fic, "S50_noGP", ra_s50[b_s50], dec_s50[b_s50], dist_s50[b_s50], n_scrambles=1000, n_cal_t2=250, seed_base=50000)
    c5["ETZ_noGP"], _, _ = eval_suite(fic, "ETZ_noGP", ra_etz[b_etz], dec_etz[b_etz], dist_etz[b_etz], n_scrambles=2000, n_cal_t2=250, seed_base=51000)
    results["C5_galactic_plane"] = c5

    # 6. A3 Zhou & Beacom double-counted events check on T1
    print("\n=== A3: Zhou & Beacom Double-Counted Events Check on T1 ===", flush=True)
    a3_masks = [d.t2_keep.copy() for d in data]
    fic_a3 = FP.FastIceCube(data, n_sdec=200, event_mask_per_season=a3_masks)
    _, ts_s50_a3 = fic_a3.run_t1_stacked(fic_a3.prep_stacked(ra_s50, dec_s50, dist_s50), n_trials=1, scramble=False)
    _, ts_etz_a3 = fic_a3.run_t1_stacked(fic_a3.prep_stacked(ra_etz, dec_etz, dist_etz), n_trials=1, scramble=False)
    results["A3_zhou_beacom_t1_check"] = {
        "n_events_dropped": int(sum((~m).sum() for m in a3_masks)),
        "S50_ts_a3": {T1_NAMES[j]: float(ts_s50_a3[0, j]) for j in range(4)},
        "S50_ts_orig": {T1_NAMES[j]: res_s50["tests"][T1_NAMES[j]]["ts_real"] for j in range(4)},
        "ETZ_ts_a3": {T1_NAMES[j]: float(ts_etz_a3[0, j]) for j in range(4)},
        "ETZ_ts_orig": {T1_NAMES[j]: res_etz["tests"][T1_NAMES[j]]["ts_real"] for j in range(4)},
    }
    del fic_a3; gc.collect()

    # 7. A5 Sun/Moon 5 deg exclusion on ETZ
    print("\n=== A5: Sun & Moon 5-deg Exclusion on ETZ ===", flush=True)
    sm_masks, sm_info = make_sun_moon_masks(data, exclude_deg=5.0)
    fic_sm = FP.FastIceCube(data, n_sdec=200, event_mask_per_season=sm_masks)
    res_etz_sm, _, _ = eval_suite(fic_sm, "ETZ_noSunMoon", ra_etz, dec_etz, dist_etz, n_scrambles=2000, n_cal_t2=250, seed_base=60000)
    results["A5_sun_moon_etz"] = {"mask_stats": sm_info, "ETZ_noSunMoon": res_etz_sm}
    del fic_sm; gc.collect()

    # 8. Secondary ETZ Lists (A6, outside family-wise trials)
    print("\n=== A6: Secondary ETZ Lists ===", flush=True)
    sec = {}
    for sname, fname, sb in [
        ("ETZ_kf2021_now", "etz_kf2021_now_dedup0.1deg.csv", 70000),
        ("ETZ_kp2020", "etz_kp2020_dedup0.1deg.csv", 71000),
        ("ETZ_hp2016", "etz_hp2016_dedup0.1deg.csv", 72000),
        ("ETZ_geometric", "etz_geometric_gcns100pc_dedup0.1deg.csv", 73000),
    ]:
        _, r, d, dist = load_target_csv(fname)
        sec[sname], _, _ = eval_suite(fic, sname, r, d, dist, n_scrambles=2000, n_cal_t2=250, seed_base=sb)
    results["A6_secondary_etz"] = sec

    # 9. A2 SkyLLH cross-check on ETZ stacked & top candidates
    print("\n=== A2: SkyLLH Cross-Check on Real Targets ===", flush=True)
    del fic, data; gc.collect()
    results["A2_skyllh_crosscheck"] = run_skyllh_crosscheck(
        ra_etz, dec_etz, dist_etz,
        results["per_star"]["S50"]["top15"],
        results["per_star"]["ETZ"]["top15"],
    )
    results["total_elapsed_s"] = round(time.time() - t_start, 1)
    out_path = RESULTS / "unblind_results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nALL DONE in {results['total_elapsed_s']}s! Wrote {out_path}", flush=True)


if __name__ == "__main__":
    main()
