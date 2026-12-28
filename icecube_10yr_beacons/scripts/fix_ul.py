#!/usr/bin/env python3
"""Fix Neyman 90% CL upper limits (strict ts_inj > thr on TS >= 0 boundary) for both per-star and stacked sets.

Updates:
  - results/per_star_s50.csv.gz
  - results/per_star_etz.csv.gz
  - results/unblind_results.json ("per_star" UL summary stats and "stacked_upper_limits")
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

LANE = Path(__file__).resolve().parents[1]
TARGETS = LANE / "data" / "targets"
RESULTS = LANE / "results"

sys.path.insert(0, str(LANE / "pipeline_own"))
sys.path.insert(0, str(LANE / "scripts"))

import psllh as P  # noqa: E402
import fast_psllh as FP  # noqa: E402

ERG_PER_TEV = 1.602176634
CM_PER_PC = 3.0856775814913673e18
FOUR_PI_PC2_ERG = 4.0 * np.pi * (CM_PER_PC ** 2) * ERG_PER_TEV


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
    ts_grid = np.stack(ts_grid, axis=0)  # (21, nI, 100)

    def ns90_at_dec_idx(i, ts_obs):
        thr = max(float(ts_obs), float(med_bkg[i]))
        frac = np.mean(ts_grid[i] > thr, axis=1)  # STRICT > so TS=0 does not trivially pass!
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


def compute_stacked_ul_strict(data, fic, label, ra, dec, dist, ts_real_eq, ts_real_d2, n_inj_grid, n_trials=25):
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
                ev_s = [fic.ev_season]
                ev_ra = [rng.uniform(0, 2 * np.pi, fic.N_ev)]
                ev_dec = [fic.ev_dec]
                ev_sig = [fic.ev_sigma]
                ev_invB = [fic.ev_invB]
                ev_band = [fic.ev_band]
                ev_ebin = [fic.ev_ebin]
                Ns = fic.Ns.copy()
                for s, ins in enumerate(inj):
                    m = len(ins["ra"])
                    if m == 0:
                        continue
                    Ns[s] += m
                    sdi = np.sin(ins["dec"])
                    ev_s.append(np.full(m, s, dtype=np.int32))
                    ev_ra.append(ins["ra"].astype(np.float64))
                    ev_dec.append(ins["dec"].astype(np.float64))
                    ev_sig.append(ins["sigma"].astype(np.float64))
                    ev_invB.append((1.0 / data[s].bkg_spatial(sdi)).astype(np.float64))
                    ev_band.append(P.eband_of(sdi).astype(np.int16))
                    ev_ebin.append(P.ebin_of(ins["logE"]).astype(np.int16))
                tmp = object.__new__(FP.FastIceCube)
                tmp.data = data
                tmp.n_sdec = fic.n_sdec
                tmp.Ns = np.ascontiguousarray(Ns, dtype=np.float64)
                tmp.ev_season = np.ascontiguousarray(np.concatenate(ev_s), dtype=np.int32)
                tmp.ev_ra = np.ascontiguousarray(np.concatenate(ev_ra), dtype=np.float64)
                tmp.ev_dec = np.ascontiguousarray(np.concatenate(ev_dec), dtype=np.float64)
                tmp.ev_cosd = np.ascontiguousarray(np.cos(tmp.ev_dec), dtype=np.float64)
                tmp.ev_sigma = np.ascontiguousarray(np.concatenate(ev_sig), dtype=np.float64)
                tmp.ev_invB = np.ascontiguousarray(np.concatenate(ev_invB), dtype=np.float64)
                tmp.ev_band = np.ascontiguousarray(np.concatenate(ev_band), dtype=np.int16)
                tmp.ev_ebin = np.ascontiguousarray(np.concatenate(ev_ebin), dtype=np.int16)
                tmp.N_ev = len(tmp.ev_ra)
                tmp.rtab20 = fic.rtab20
                tmp.rtab25 = fic.rtab25
                _, ts_one = tmp.run_t1_stacked(prep, n_trials=1, scramble=False, seed=1, n_variants=2)
                ts_inj[t] = ts_one[0, v_idx]
            frac = float(np.mean(ts_inj > thr))  # STRICT >
            fracs.append(frac)
            print(f"  [{label} {wname}] n_inj={n_inj}: P(TS > {thr:.3f}) = {frac:.2f}", flush=True)
            if frac >= 0.92:
                break

        ng_used = np.array(n_inj_grid[:len(fracs)], dtype=np.float64)
        f_env = np.maximum.accumulate(np.array(fracs))
        if f_env[-1] >= 0.9:
            j = int(np.argmax(f_env >= 0.9))
            if j == 0:
                ns90 = float(ng_used[0])
            else:
                x0, x1, y0, y1 = ng_used[j - 1], ng_used[j], f_env[j - 1], f_env[j]
                ns90 = float(x0 + (0.9 - y0) * (x1 - x0) / max(y1 - y0, 1e-12))
        else:
            ns90 = float("nan")
        acc = prep["acc"][wname]
        e2f_total = float(1e3 * ns90 / acc) if np.isfinite(ns90) else float("nan")
        out[wname] = {
            "ns_90": ns90,
            "acc_per_phi0": float(acc),
            "e2f_total_TeV_cm2_s": e2f_total,
            "e2f_per_star_mean_TeV_cm2_s": float(e2f_total / len(ra)) if np.isfinite(e2f_total) else float("nan"),
            "n_inj_grid": ng_used.tolist(),
            "pass_frac": fracs,
            "n_trials_per_point": n_trials,
            "elapsed_s": round(time.time() - t0, 1),
        }
        print(f"  => [{label} {wname}] ns90={ns90:.1f}, E2F_total={e2f_total:.2e} TeV cm^-2 s^-1", flush=True)
    return out


def main():
    res_path = RESULTS / "unblind_results.json"
    res = json.loads(res_path.read_text())
    data = P.load_data()
    fic = FP.FastIceCube(data, n_sdec=200)
    ns90_fn = load_strict_c2_ul_interpolator()

    # 1. Fix per-star 90% CL ULs (strict >)
    for label in ("S50", "ETZ"):
        p = RESULTS / f"per_star_{label.lower()}.csv.gz"
        df = pd.read_csv(p)
        dec = df["dec_deg"].to_numpy(dtype=np.float64)
        ts_r = df["ts_E20"].to_numpy(dtype=np.float64)
        dist = df["dist_pc"].to_numpy(dtype=np.float64)
        sd = np.sin(dec * np.pi / 180.0)
        acc = np.stack([d.acceptance(sd, 2.0) for d in data], axis=1).sum(1)

        ns90 = ns90_fn(dec, ts_r)
        e2f_90 = 1e3 * ns90 / acc
        lum_erg_s = FOUR_PI_PC2_ERG * (dist ** 2) * e2f_90
        lum_W = lum_erg_s * 1e-7

        df["ns_90"] = ns90
        df["e2f_90_TeV_cm2_s"] = e2f_90
        df["lum_90_erg_s"] = lum_erg_s
        df["lum_90_W"] = lum_W
        df.to_csv(p, index=False, compression="gzip")

        top15 = df.sort_values("ts_E20", ascending=False).head(15)
        res["per_star"][label].update({
            "ns_90_median": float(np.median(ns90)),
            "e2f_90_median_TeV_cm2_s": float(np.median(e2f_90)),
            "e2f_90_q10_TeV_cm2_s": float(np.quantile(e2f_90, 0.10)),
            "e2f_90_q90_TeV_cm2_s": float(np.quantile(e2f_90, 0.90)),
            "lum_90_median_erg_s": float(np.median(lum_erg_s)),
            "lum_90_min_erg_s": float(np.min(lum_erg_s)),
            "lum_90_median_W": float(np.median(lum_W)),
            "top15": top15.to_dict(orient="records"),
        })
        print(
            f"[fixed per-star {label}] median ns_90={np.median(ns90):.1f}, "
            f"median E2F_90={np.median(e2f_90):.2e} TeV cm^-2 s^-1, "
            f"median L_90={np.median(lum_erg_s):.2e} erg/s (min={np.min(lum_erg_s):.2e} erg/s)",
            flush=True,
        )

    # 2. Fix stacked 90% CL ULs (strict >)
    df_s50 = pd.read_csv(TARGETS / "gcns_50pc_dedup0.1deg.csv")
    df_etz = pd.read_csv(TARGETS / "etz_kf2021_dedup0.1deg.csv")
    res["stacked_upper_limits"] = {
        "ETZ": compute_stacked_ul_strict(
            data, fic, "ETZ",
            df_etz["ra"].to_numpy(float), df_etz["dec"].to_numpy(float), df_etz["distance_pc"].to_numpy(float),
            res["primary"]["ETZ"]["tests"]["E20_eq"]["ts_real"],
            res["primary"]["ETZ"]["tests"]["E20_d2"]["ts_real"],
            n_inj_grid=(20, 40, 80, 140, 220, 350, 500),
            n_trials=25,
        ),
        "S50": compute_stacked_ul_strict(
            data, fic, "S50",
            df_s50["ra"].to_numpy(float), df_s50["dec"].to_numpy(float), df_s50["distance_pc"].to_numpy(float),
            res["primary"]["S50"]["tests"]["E20_eq"]["ts_real"],
            res["primary"]["S50"]["tests"]["E20_d2"]["ts_real"],
            n_inj_grid=(100, 300, 600, 1000, 1600, 2500, 4000),
            n_trials=20,
        ),
    }

    res_path.write_text(json.dumps(res, indent=2))
    print(f"Updated {res_path} cleanly!", flush=True)


if __name__ == "__main__":
    main()
