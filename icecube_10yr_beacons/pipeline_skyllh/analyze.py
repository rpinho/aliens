#!/usr/bin/env python
"""Summarise C1 (null) and C2 (injection) trials into out/*.csv, out/summary.json.

Local p-values (C1). Three ways, all tested out-of-sample (sky seeds split into halves A = even, B = odd; each half's
p-values come from the other half's background distribution, so no trial is scored against itself):
  empirical  p = (#{bkg > ts} + U * (#{bkg == ts} + 1)) / (n_bkg + 1), U ~ Uniform(0,1) breaks the TS=0 ties.
             This is how the real analysis gets local p-values (from scrambles).
  chi2fit    background TS ~ (1-eta) delta(0) + eta chi2(ndof); eta, ndof fitted on the other half;
             TS=0 -> p ~ Uniform(eta, 1). Needed for the 5-sigma threshold.
  wilks      p = 0.5 chi2_1.sf(ts) (Chernoff, ns >= 0), TS=0 -> Uniform(0.5, 1). Reported, not a criterion.
Criteria (FREEZE.md, Controls 1): KS p > 0.01 and FPR(p < 0.01) <= 1.5%. FPR(p < 0.0027) is reported.

C2: median fitted ns vs n_inj (bias, FREEZE: within 15% for n_inj >= 10); sensitivity = signal strength with 90% of
trials above the median background TS; 5-sigma discovery potential = 50% of trials above the TS whose
background p-value (chi2fit on all C1 trials at that declination) is 2.87e-7. Both given for fixed n_inj (linear
interpolation in n_inj) and for a Poisson mean (Poisson mixture of the interpolated fixed-n curve), as ns and as
E^2 dN/dE at 1 TeV [TeV cm^-2 s^-1].
"""
from __future__ import annotations

import glob
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import optimize, stats

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
TR = OUT / "trials"
P5 = stats.norm.sf(5.0)          # 2.87e-7, one-sided
RNG_SEED = 777


def load(pattern):
    fs = sorted(glob.glob(str(TR / pattern)))
    if not fs:
        return None
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)


def fit_chi2(ts):
    """MLE of eta (fraction TS>0) and ndof (chi2 fit to the TS>0 part)."""
    ts = np.asarray(ts, float)
    pos = ts[ts > 1e-10]
    eta = len(pos) / len(ts)
    if len(pos) < 10:
        return eta, 1.0
    nll = lambda k: -np.sum(stats.chi2.logpdf(pos, k))  # noqa: E731
    r = optimize.minimize_scalar(nll, bounds=(0.2, 6.0), method="bounded")
    return eta, float(r.x)


def ts_threshold(eta, ndof, p):
    if eta <= p:
        return 0.0
    return float(stats.chi2.isf(p / eta, ndof))


def pvals_empirical(test, bkg, rng):
    bkg = np.sort(np.asarray(bkg, float))
    test = np.asarray(test, float)
    n_gt = len(bkg) - np.searchsorted(bkg, test, side="right")
    n_eq = np.searchsorted(bkg, test, side="right") - np.searchsorted(bkg, test, side="left")
    return (n_gt + rng.uniform(size=len(test)) * (n_eq + 1)) / (len(bkg) + 1)


def pvals_chi2(test, eta, ndof, rng):
    test = np.asarray(test, float)
    p = eta * stats.chi2.sf(test, ndof)
    z = test <= 1e-10
    p[z] = rng.uniform(eta, 1.0, size=z.sum())
    return p


def pvals_wilks(test, rng):
    test = np.asarray(test, float)
    p = 0.5 * stats.chi2.sf(test, 1)
    z = test <= 1e-10
    p[z] = rng.uniform(0.5, 1.0, size=z.sum())
    return p


def split_pvalues(df, rng):
    """df has columns sky_seed, ts. Returns dict method -> p array (aligned with df)."""
    a = (df["sky_seed"].to_numpy() % 2) == 0
    out = {k: np.empty(len(df)) for k in ("empirical", "chi2fit", "wilks")}
    ts = df["ts"].to_numpy()
    for test_m, bkg_m in ((a, ~a), (~a, a)):
        out["empirical"][test_m] = pvals_empirical(ts[test_m], ts[bkg_m], rng)
        eta, k = fit_chi2(ts[bkg_m])
        out["chi2fit"][test_m] = pvals_chi2(ts[test_m], eta, k, rng)
    out["wilks"] = pvals_wilks(ts, rng)
    return out


def pstats(p):
    return {"n": int(len(p)), "ks_p": float(stats.kstest(p, "uniform").pvalue),
            "fpr_0.01": float(np.mean(p < 0.01)), "fpr_0.0027": float(np.mean(p < 0.0027))}


def ts_stats(ts):
    ts = np.asarray(ts, float)
    eta, k = fit_chi2(ts)
    return {"n": int(len(ts)), "frac_ts0": float(np.mean(ts <= 1e-10)), "ts_median": float(np.median(ts)),
            "ts_p90": float(np.quantile(ts, 0.9)), "ts_p99": float(np.quantile(ts, 0.99)), "ts_max": float(ts.max()),
            "chi2_eta": eta, "chi2_ndof": k, "ts_5sigma": ts_threshold(eta, k, P5)}


def c1(rng):
    res = {}
    df = load("c1_single_s*.csv")
    if df is not None:
        df = df.drop_duplicates(["sky_seed", "pos_id"])
        rows, allp = [], {m: [] for m in ("empirical", "chi2fit", "wilks")}
        for di, g in df.groupby("dec_idx"):
            g = g.reset_index(drop=True)
            pv = split_pvalues(g, rng)
            row = {"dec_idx": int(di), "dec": float(g["dec"].iloc[0]), "n_skies": int(g["sky_seed"].nunique()),
                   **ts_stats(g["ts"]), "ns_median": float(np.median(g["ns"])),
                   "t_fit_median_s": float(g["t_fit_s"].median())}
            for m, p in pv.items():
                s = pstats(p)
                allp[m].append(p)
                row.update({f"{m}_{k}": v for k, v in s.items() if k != "n"})
            rows.append(row)
        tab = pd.DataFrame(rows)
        tab.to_csv(OUT / "c1_single_by_dec.csv", index=False)
        res["single"] = {"n_fits": int(len(df)), "n_skies": int(df["sky_seed"].nunique()),
                         "n_positions": int(df["pos_id"].nunique()),
                         "pooled": {m: pstats(np.concatenate(v)) for m, v in allp.items()},
                         "n_dec_ks_below_0.01": {m: int((tab[f"{m}_ks_p"] < 0.01).sum())
                                                 for m in ("empirical", "chi2fit", "wilks")},
                         "max_fpr_0.01_over_decs": {m: float(tab[f"{m}_fpr_0.01"].max())
                                                    for m in ("empirical", "chi2fit", "wilks")},
                         "frac_ts0_range": [float(tab.frac_ts0.min()), float(tab.frac_ts0.max())],
                         "t_fit_median_s": float(df["t_fit_s"].median())}
    st = load("c1_stack.csv")
    if st is not None:
        st = st.drop_duplicates(["sky_seed"]).reset_index(drop=True)
        pv = split_pvalues(st, rng)
        res["stack"] = {**ts_stats(st["ts"]), "ns_median": float(np.median(st["ns"])),
                        "t_trial_median_s": float(st["t_trial_s"].median()),
                        **{m: pstats(p) for m, p in pv.items()}}
        st.assign(**{f"p_{m}": p for m, p in pv.items()}).to_csv(OUT / "c1_stack_with_p.csv", index=False)
    return res


def frac_curve(n_list, frac):
    """monotone (cumulative max) linear interpolation of P(TS > thr | n)."""
    n = np.asarray(n_list, float)
    f = np.maximum.accumulate(np.asarray(frac, float))
    return lambda x: np.interp(x, n, f)


def solve_fixed(n_list, frac, target):
    f = np.maximum.accumulate(np.asarray(frac, float))
    n = np.asarray(n_list, float)
    if f[-1] < target:
        return float("nan")  # not reached within the injected range
    i = int(np.argmax(f >= target))
    if i == 0:
        return float(n[0])
    return float(n[i - 1] + (target - f[i - 1]) * (n[i] - n[i - 1]) / (f[i] - f[i - 1]))


def solve_poisson(n_list, frac, target):
    nmax = max(n_list)
    f = frac_curve(n_list, frac)
    if np.maximum.accumulate(np.asarray(frac, float))[-1] < target:
        return float("nan")
    ks = np.arange(0, int(3 * nmax) + 50)
    fk = f(np.minimum(ks, nmax))

    def P(mu):
        return float(np.sum(stats.poisson.pmf(ks, mu) * fk))
    if P(nmax) < target:
        return float("nan")  # the Poisson tail beyond the largest n_inj would be extrapolated
    return float(optimize.brentq(lambda mu: P(mu) - target, 1e-3, nmax))


def c2_table(g, ts_med, ts5):
    rows = []
    for n, h in g.groupby("n_inj"):
        rows.append({"n_inj": int(n), "n_trials": int(len(h)), "ns_median": float(np.median(h["ns"])),
                     "ns_mean": float(np.mean(h["ns"])),
                     "ns_bias_median": float((np.median(h["ns"]) - n) / n) if n > 0 else float("nan"),
                     "gamma_median": float(np.median(h["gamma"])),
                     "frac_above_bkg_median": float(np.mean(h["ts"] > ts_med)),
                     "frac_above_5sigma": float(np.mean(h["ts"] > ts5)),
                     "t_trial_median_s": float(h["t_trial_s"].median())})
    return pd.DataFrame(rows).sort_values("n_inj")


def c2(c1res):
    out = {}
    bkg = load("c1_single_s*.csv")
    df = load("c2_single_s*.csv")
    if df is not None and bkg is not None:
        df = df.drop_duplicates(["seed"])
        rows, per = [], []
        for di, g in df.groupby("dec_idx"):
            b = bkg.loc[bkg.dec_idx == di, "ts"].to_numpy()
            ts_med = float(np.median(b))
            eta, k = fit_chi2(b)
            ts5 = ts_threshold(eta, k, P5)
            t = c2_table(g, ts_med, ts5)
            t.insert(0, "dec", float(g["dec"].iloc[0]))
            t.insert(0, "dec_idx", int(di))
            per.append(t)
            fpn = float(g["flux_per_ns"].median())
            nl, fs, fd = t.n_inj.to_list(), t.frac_above_bkg_median.to_list(), t.frac_above_5sigma.to_list()
            row = {"dec_idx": int(di), "dec": float(g["dec"].iloc[0]), "bkg_ts_median": ts_med, "ts_5sigma": ts5,
                   "flux_per_ns_TeVcm2s": fpn,
                   "sens_ns_fixed": solve_fixed(nl, fs, 0.9), "sens_ns_poisson": solve_poisson(nl, fs, 0.9),
                   "dp5_ns_fixed": solve_fixed(nl, fd, 0.5), "dp5_ns_poisson": solve_poisson(nl, fd, 0.5)}
            for kk in ("sens_ns_fixed", "sens_ns_poisson", "dp5_ns_fixed", "dp5_ns_poisson"):
                row[kk.replace("_ns_", "_flux_")] = row[kk] * fpn
            for n in (10, 20, 40):
                m = t.n_inj == n
                row[f"bias_n{n}"] = float(t.loc[m, "ns_bias_median"].iloc[0]) if m.any() else float("nan")
            rows.append(row)
        pd.concat(per).to_csv(OUT / "c2_single_by_dec_ninj.csv", index=False)
        tab = pd.DataFrame(rows)
        tab.to_csv(OUT / "c2_single_sens_dp.csv", index=False)
        biases = pd.concat(per)
        big = biases[biases.n_inj >= 10]
        out["single"] = {"n_trials": int(len(df)),
                         "max_abs_bias_ninj_ge10": float(np.nanmax(np.abs(big.ns_bias_median))),
                         "n_cells_bias_gt_15pct": int((np.abs(big.ns_bias_median) > 0.15).sum()),
                         "n_cells_ninj_ge10": int(len(big)),
                         "sens_flux_poisson_range": [float(np.nanmin(tab.sens_flux_poisson)),
                                                     float(np.nanmax(tab.sens_flux_poisson))],
                         "dp5_flux_poisson_range": [float(np.nanmin(tab.dp5_flux_poisson)),
                                                    float(np.nanmax(tab.dp5_flux_poisson))],
                         "sens_ns_poisson_range": [float(np.nanmin(tab.sens_ns_poisson)),
                                                   float(np.nanmax(tab.sens_ns_poisson))],
                         "dp5_ns_poisson_range": [float(np.nanmin(tab.dp5_ns_poisson)),
                                                  float(np.nanmax(tab.dp5_ns_poisson))],
                         "n_dec_dp5_not_reached": int(tab.dp5_ns_poisson.isna().sum()),
                         "t_trial_median_s": float(df["t_trial_s"].median())}
    st = load("c2_stack.csv")
    sb = load("c1_stack.csv")
    if st is not None and sb is not None:
        st = st.drop_duplicates(["seed"])
        b = sb["ts"].to_numpy()
        eta, k = fit_chi2(b)
        ts5 = ts_threshold(eta, k, P5)
        t = c2_table(st, float(np.median(b)), ts5)
        t.to_csv(OUT / "c2_stack_by_ninj.csv", index=False)
        fpn = float(st["flux_per_ns"].median())
        nl = t.n_inj.to_list()
        r = {"bkg_ts_median": float(np.median(b)), "ts_5sigma": ts5, "flux_per_ns_TeVcm2s": fpn,
             "sens_ns_fixed": solve_fixed(nl, t.frac_above_bkg_median, 0.9),
             "sens_ns_poisson": solve_poisson(nl, t.frac_above_bkg_median, 0.9),
             "dp5_ns_fixed": solve_fixed(nl, t.frac_above_5sigma, 0.5),
             "dp5_ns_poisson": solve_poisson(nl, t.frac_above_5sigma, 0.5),
             "table": t.to_dict(orient="records")}
        for kk in ("sens_ns_fixed", "sens_ns_poisson", "dp5_ns_fixed", "dp5_ns_poisson"):
            r[kk.replace("_ns_", "_flux_")] = r[kk] * fpn
        big = t[t.n_inj >= 10]
        r["max_abs_bias_ninj_ge10"] = float(np.nanmax(np.abs(big.ns_bias_median))) if len(big) else float("nan")
        out["stack"] = r
    return out


def verdicts(s):
    v = {}
    c1s = s.get("c1", {})
    for name in ("single", "stack"):
        if name not in c1s:
            continue
        d = c1s[name]["pooled"] if name == "single" else c1s[name]
        for m in ("empirical", "chi2fit"):
            v[f"C1_{name}_{m}"] = bool(d[m]["ks_p"] > 0.01 and d[m]["fpr_0.01"] <= 0.015)
    c2s = s.get("c2", {})
    for name in ("single", "stack"):
        if name in c2s:
            v[f"C2_{name}_bias"] = bool(c2s[name]["max_abs_bias_ninj_ge10"] <= 0.15)
    return v


def main():
    rng = np.random.default_rng(RNG_SEED)
    s = {"c1": c1(rng)}
    s["c2"] = c2(s["c1"])
    s["verdicts"] = verdicts(s)
    (OUT / "summary.json").write_text(json.dumps(s, indent=1, default=float))
    print(json.dumps(s["verdicts"], indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
