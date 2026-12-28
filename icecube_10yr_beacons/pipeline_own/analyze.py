"""Summarise the own-pipeline controls: C1 (null) and C2 (injection) for T1 and T2.

Reads pipeline_own/out/*, writes out/summary.json and out/tables.md.

Conventions
  * C1 uses 2,000 scrambled skies per test: trials 0-999 are the calibration set, 1000-1999 the test
    set. Local p of a test trial is computed against the calibration set only:
      p_cons = (1 + #cal >= x) / (1 + Ncal)                      (used for false-positive rates)
      p_rand = (#cal > x + U * (1 + #cal == x)) / (1 + Ncal)     (ties randomised; used for KS)
    Also reported for T1: the asymptotic p from 0.5 chi2_1 (Wilks with the ns >= 0 boundary).
  * FREEZE C1 pass: KS p > 0.01 and FPR(p_cons < 0.01) <= 1.5 %, for every test.
  * FREEZE C2 pass (T1): median fitted ns within 15 % of injected for n_inj >= 10.
  * Sensitivity: injected n (fixed, not Poisson) at which 90 % of trials have TS > median background
    TS; 5 sigma discovery potential: n at which 50 % have TS > TS_5sigma, where TS_5sigma solves
    eta * chi2_sf(TS, ndof) = 2.87e-7 with eta = P(TS > 0) and ndof fitted to the TS > 0 background
    trials (all 2,000). Linear interpolation in n between grid points. Flux: E^2 dN/dE at 1 TeV in
    TeV cm^-2 s^-1 = 1e3 * ns / acceptance (acceptance in cm^2 s GeV per unit Phi0 at 1 TeV).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import optimize, stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_trials as R  # noqa: E402

OUT = R.OUT
P5 = 2.866515719e-7
NCAL = 1000          # singles: trials 0-999 calibrate, 1000-1999 test
NCAL_STACK = 500     # stack: trials 0-499 calibrate, 500-1499 test (one-process budget)
RNG = np.random.default_rng(12345)


def load_blocks(task):
    files = sorted((OUT / task).glob("block_*.npz"))
    files = [f for f in files if "tmp" not in f.name]
    if not files:
        return None
    parts = [dict(np.load(f)) for f in files]
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    o = np.argsort(d["trials"])
    return {k: v[o] for k, v in d.items()}


def pvals(cal, x):
    cal = np.sort(np.asarray(cal, float))
    n = len(cal)
    ge = n - np.searchsorted(cal, x, side="left")
    gt = n - np.searchsorted(cal, x, side="right")
    eq = ge - gt
    p_cons = (1.0 + ge) / (1.0 + n)
    p_rand = (gt + RNG.random(len(x)) * (1.0 + eq)) / (1.0 + n)
    return p_cons, p_rand


def null_metrics(ts_all, chi2_p=True, ncal=NCAL):
    cal, test = ts_all[:ncal], ts_all[ncal:]
    pc, pr = pvals(cal, test)
    out = dict(n_test=int(len(test)), frac_ts0=float(np.mean(test <= 0)),
               ts_median=float(np.median(test)), ts_q90=float(np.quantile(test, 0.9)),
               ts_q99=float(np.quantile(test, 0.99)), ts_max=float(test.max()),
               ks_p=float(stats.kstest(pr, "uniform").pvalue),
               fpr_01=float(np.mean(pc < 0.01)), fpr_0027=float(np.mean(pc < 0.0027)))
    if chi2_p:
        pw = np.where(test > 0, 0.5 * stats.chi2.sf(np.maximum(test, 1e-300), 1), 1.0)
        out.update(fpr_01_wilks=float(np.mean(pw < 0.01)), fpr_0027_wilks=float(np.mean(pw < 0.0027)))
    out["pass"] = bool(out["ks_p"] > 0.01 and out["fpr_01"] <= 0.015)
    return out


def ts_threshold_5sigma(ts_bkg):
    pos = ts_bkg[ts_bkg > 0]
    eta = len(pos) / len(ts_bkg)
    if len(pos) < 20:
        return np.nan, eta, np.nan
    nll = lambda df: -np.sum(stats.chi2.logpdf(pos, df))  # noqa: E731
    df = optimize.minimize_scalar(nll, bounds=(0.1, 10), method="bounded").x
    thr = stats.chi2.isf(P5 / eta, df)
    return float(thr), float(eta), float(df)


def crossing(n_grid, frac, level):
    n_grid, frac = np.asarray(n_grid, float), np.asarray(frac, float)
    # monotone envelope to protect against trial noise
    f = np.maximum.accumulate(frac)
    if f[-1] < level:
        return np.nan
    i = int(np.argmax(f >= level))
    if i == 0:
        return float(n_grid[0])
    x0, x1, y0, y1 = n_grid[i - 1], n_grid[i], f[i - 1], f[i]
    return float(x0 + (level - y0) * (x1 - x0) / max(y1 - y0, 1e-12))


def sens_dp(n_grid, ts_inj, ts_bkg):
    med = float(np.median(ts_bkg))
    thr5, eta, df = ts_threshold_5sigma(ts_bkg)
    f_s = [np.mean(ts_inj[j] > med) for j in range(len(n_grid))]
    f_d = [np.mean(ts_inj[j] > thr5) for j in range(len(n_grid))] if np.isfinite(thr5) else None
    return dict(ts_median_bkg=med, ts_5sigma=thr5, eta=eta, chi2_ndof=df,
                ns_sens=crossing(n_grid, f_s, 0.9),
                ns_dp5=crossing(n_grid, f_d, 0.5) if f_d is not None else np.nan)


def flux(ns, acc):
    return float(1e3 * ns / acc) if np.isfinite(ns) else np.nan


# ------------------------------------------------------------------ T2 helpers
T2_SINGLE_STATS = ["P1", "P30", "Pfull", "m1", "m30"]


def t2_stack_stats(arr, calA, calB_idx=None):
    """Stack T2 statistics per sky. arr: dict key -> (n_sky, 300). calA: dict of calibration
    arrays (n_calA, 300) defining per-target means and null distributions.
    SUM_W = sum_k (P_k(W) - mean_k);  MAX_W = -log10(min_k p_k(m_k(W))), larger = more extreme."""
    out = {}
    for W, Pk, mk in (("1d", "P1", "m1"), ("30d", "P30", "m30"), ("full", "Pfull", "n")):
        mean = calA[Pk].mean(0)
        out[f"SUM_{W}"] = (arr[Pk] - mean[None, :]).sum(1)
        cal_sorted = np.sort(calA[mk], axis=0)
        n = cal_sorted.shape[0]
        pk = np.empty(arr[mk].shape)
        for k in range(arr[mk].shape[1]):
            ge = n - np.searchsorted(cal_sorted[:, k], arr[mk][:, k], side="left")
            pk[:, k] = (1.0 + ge) / (1.0 + n)
        out[f"MAX_{W}"] = -np.log10(pk.min(1))
    return out


def main():
    summ = {}
    lines = ["# Own pipeline: control results (generated by analyze.py)\n"]
    pos = R.positions()
    dec_s = np.array(pos["singles"]["dec"])

    # ================================================================ C1 T1
    c1s, c1k = load_blocks("c1_singles"), load_blocks("c1_stack")
    summ["c1_T1"] = {}
    lines.append("## C1 null, T1 (gamma = 2.0 and 2.5; E = with energy PDF, SP = spatial only)\n")
    lines.append(f"Scrambles: singles {0 if c1s is None else len(c1s['trials'])} (first {NCAL} = "
                 f"calibration), stack {0 if c1k is None else len(c1k['trials'])} (first {NCAL_STACK} = "
                 f"calibration).\n")
    lines.append("| test | dec | frac TS=0 | TS med | TS q99 | KS p | FPR p<0.01 | FPR p<0.0027 | "
                 "FPR(Wilks) p<0.01 | pass |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|")
    for v in ["E20", "E25", "SP"]:
        if c1s is not None and len(c1s["trials"]) > NCAL:
            for i, dec in enumerate(dec_s):
                m = null_metrics(c1s[f"{v}_ts"][:, i])
                summ["c1_T1"][f"single_{v}_{i:02d}"] = dict(dec=float(dec), **m)
                lines.append(f"| single {v} | {dec:+.0f} | {m['frac_ts0']:.2f} | {m['ts_median']:.2f} | "
                             f"{m['ts_q99']:.2f} | {m['ks_p']:.3f} | {100*m['fpr_01']:.1f}% | "
                             f"{100*m['fpr_0027']:.2f}% | {100*m['fpr_01_wilks']:.1f}% | "
                             f"{'PASS' if m['pass'] else 'FAIL'} |")
        if c1k is not None and len(c1k["trials"]) > NCAL_STACK:
            m = null_metrics(c1k[f"{v}_ts"][:, 0], ncal=NCAL_STACK)
            summ["c1_T1"][f"stack300_{v}"] = m
            lines.append(f"| **stack 300 {v}** | all-sky | {m['frac_ts0']:.2f} | {m['ts_median']:.2f} | "
                         f"{m['ts_q99']:.2f} | {m['ks_p']:.3f} | {100*m['fpr_01']:.1f}% | "
                         f"{100*m['fpr_0027']:.2f}% | {100*m['fpr_01_wilks']:.1f}% | "
                         f"{'PASS' if m['pass'] else 'FAIL'} |")
    for v in ["E20", "E25", "SP"]:
        ms = [x for k, x in summ["c1_T1"].items() if f"_{v}" in k]
        if ms:
            summ["c1_T1"][f"overall_{v}"] = dict(
                n_tests=len(ms), n_fail=int(sum(not x["pass"] for x in ms)),
                n_ks_below_001=int(sum(x["ks_p"] <= 0.01 for x in ms)),
                max_fpr_01=float(max(x["fpr_01"] for x in ms)),
                mean_fpr_01=float(np.mean([x["fpr_01"] for x in ms])),
                mean_fpr_0027=float(np.mean([x["fpr_0027"] for x in ms])))
    lines.append("")
    for v in ["E20", "E25", "SP"]:
        o = summ["c1_T1"].get(f"overall_{v}")
        if o:
            lines.append(f"- {v}: {o['n_fail']} of {o['n_tests']} tests fail; KS p <= 0.01 in "
                         f"{o['n_ks_below_001']}; FPR(p<0.01) mean {100*o['mean_fpr_01']:.2f}%, "
                         f"max {100*o['max_fpr_01']:.1f}%; FPR(p<0.0027) mean {100*o['mean_fpr_0027']:.2f}%.")
    lines.append("")

    # ================================================================ C1 T2
    summ["c1_T2"] = {}
    lines.append("## C1 null, T2 multiplets (A1 + A3 applied)\n")
    lines.append("| test | dec | mean | KS p | FPR p<0.01 | FPR p<0.0027 | pass |")
    lines.append("|---|---|---|---|---|---|---|")
    if c1s is not None and len(c1s["trials"]) > NCAL:
        for st in T2_SINGLE_STATS:
            for i, dec in enumerate(dec_s):
                x = c1s[f"t2_{st}"][:, i].astype(float)
                m = null_metrics(x, chi2_p=False)
                m["mean"] = float(x.mean())
                summ["c1_T2"][f"single_{st}_{i:02d}"] = dict(dec=float(dec), **m)
                lines.append(f"| single {st} | {dec:+.0f} | {m['mean']:.1f} | {m['ks_p']:.3f} | "
                             f"{100*m['fpr_01']:.1f}% | {100*m['fpr_0027']:.2f}% | "
                             f"{'PASS' if m['pass'] else 'FAIL'} |")
    stackT2 = None
    if c1k is not None and len(c1k["trials"]) > NCAL_STACK:
        h = NCAL_STACK // 2
        arr = {k: c1k[f"t2_{k}"].astype(float) for k in R.T2_KEYS}
        calA = {k: v[:h] for k, v in arr.items()}
        statsT2 = t2_stack_stats({k: v[h:] for k, v in arr.items()}, calA)
        stackT2 = dict(calA=calA, calB={k: v[:h] for k, v in statsT2.items()})
        for name, val in statsT2.items():
            calB, test = val[:h], val[h:]
            pc, pr = pvals(calB, test)
            m = dict(ks_p=float(stats.kstest(pr, "uniform").pvalue), fpr_01=float(np.mean(pc < 0.01)),
                     fpr_0027=float(np.mean(pc < 0.0027)), mean=float(test.mean()), n_test=int(len(test)))
            m["pass"] = bool(m["ks_p"] > 0.01 and m["fpr_01"] <= 0.015)
            summ["c1_T2"][f"stack300_{name}"] = m
            lines.append(f"| **stack 300 {name}** | all-sky | {m['mean']:.2f} | {m['ks_p']:.3f} | "
                         f"{100*m['fpr_01']:.1f}% | {100*m['fpr_0027']:.2f}% | "
                         f"{'PASS' if m['pass'] else 'FAIL'} |")
    ms = list(summ["c1_T2"].values())
    if ms:
        summ["c1_T2"]["overall"] = dict(n_tests=len(ms), n_fail=int(sum(not x["pass"] for x in ms)),
                                        max_fpr_01=float(max(x["fpr_01"] for x in ms)),
                                        n_ks_below_001=int(sum(x["ks_p"] <= 0.01 for x in ms)))
        o = summ["c1_T2"]["overall"]
        lines.append(f"\n- T2: {o['n_fail']} of {o['n_tests']} tests fail; KS p <= 0.01 in "
                     f"{o['n_ks_below_001']}; max FPR(p<0.01) {100*o['max_fpr_01']:.1f}%.\n")
    lines.append(f"(Stack T2: calibration trials split in two halves of {NCAL_STACK // 2}: half A defines "
                 "per-target means and null distributions, half B the null of the stacked statistic; "
                 f"test = trials {NCAL_STACK}-end.)\n")

    # ================================================================ C2 T1 singles
    summ["c2_T1"] = {}
    lines.append("## C2 injection, T1 single positions (gamma = 2; fixed n_inj, 100 trials each)\n")
    lines.append("Median fitted ns / n_inj - 1 (bias) for n_inj = 10, 20, 40; pass = |bias| <= 15 % for "
                 "all n_inj >= 10 (FREEZE C2). Sensitivity / 5sigma DP in ns and E^2 dN/dE at 1 TeV "
                 "[TeV cm^-2 s^-1].\n")
    lines.append("| dec | mode | var | bias@10 | bias@20 | bias@40 | bias@80 | pass | ns sens | ns DP5 | "
                 "E2F sens | E2F DP5 | gamma_hat@40 (free) |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, dec in enumerate(dec_s):
        for mode in R.MODES:
            f = OUT / "c2_singles" / f"pos{i:02d}_{mode}.npz"
            if not f.exists():
                continue
            d = np.load(f)
            ng = d["n_inj"]
            acc = float(np.atleast_1d(d["acc_per_phi0"])[0])
            for v in ["E20", "SP", "EFREE"]:
                ns = d["EFREE"][:, :, 0] if v == "EFREE" else d[f"{v}_ns"]
                ts = d["EFREE"][:, :, 2] if v == "EFREE" else d[f"{v}_ts"]
                med = np.median(ns, axis=1)
                bias = {int(n): float(med[j] / n - 1) for j, n in enumerate(ng) if n > 0}
                ok = all(abs(bias[n]) <= 0.15 for n in bias if n >= 10)
                rec = dict(dec=float(dec), mode=mode, var=v, n_inj=ng.tolist(), median_ns=med.tolist(),
                           q16_ns=np.quantile(ns, 0.16, 1).tolist(), q84_ns=np.quantile(ns, 0.84, 1).tolist(),
                           bias=bias, pass_bias=bool(ok))
                if v == "EFREE":
                    rec["median_gamma"] = np.median(d["EFREE"][:, :, 1], axis=1).tolist()
                if v != "EFREE" and mode == "smear" and c1s is not None and len(c1s["trials"]) >= 2 * NCAL:
                    sd = sens_dp(ng, ts, c1s[f"{v}_ts"][:, i])
                    sd.update(e2f_sens=flux(sd["ns_sens"], acc), e2f_dp5=flux(sd["ns_dp5"], acc))
                    rec.update(sd)
                summ["c2_T1"][f"single_{i:02d}_{mode}_{v}"] = rec
                g40 = ""
                if v == "EFREE":
                    g40 = f"{rec['median_gamma'][list(ng).index(40)]:.2f}"
                fmt = lambda x: "n/a" if not np.isfinite(x) else (f"{x:.1f}" if x > 0.1 else f"{x:.2e}")  # noqa: E731
                bs = lambda n: f"{100*bias[n]:+.0f}%" if n in bias else "-"  # noqa: E731
                lines.append(f"| {dec:+.0f} | {mode} | {v} | {bs(10)} | {bs(20)} | "
                             f"{bs(40)} | {bs(80)} | {'PASS' if ok else 'FAIL'} | "
                             f"{fmt(rec.get('ns_sens', np.nan))} | {fmt(rec.get('ns_dp5', np.nan))} | "
                             f"{rec.get('e2f_sens', np.nan):.2e} | {rec.get('e2f_dp5', np.nan):.2e} | {g40} |")
    for mode in R.MODES:
        for v in ["E20", "SP", "EFREE"]:
            rs = [x for k, x in summ["c2_T1"].items() if k.endswith(f"_{mode}_{v}") and k.startswith("single")]
            if rs:
                summ["c2_T1"][f"overall_single_{mode}_{v}"] = dict(
                    n_pos=len(rs), n_pass=int(sum(x["pass_bias"] for x in rs)),
                    worst_bias_ge10=float(max(abs(b) for x in rs for n, b in x["bias"].items() if n >= 10)),
                    sens_range=[float(np.nanmin([x.get("e2f_sens", np.nan) for x in rs])),
                                float(np.nanmax([x.get("e2f_sens", np.nan) for x in rs]))] if v != "EFREE" else None,
                    dp5_range=[float(np.nanmin([x.get("e2f_dp5", np.nan) for x in rs])),
                               float(np.nanmax([x.get("e2f_dp5", np.nan) for x in rs]))] if v != "EFREE" else None)
    lines.append("")
    for k, o in summ["c2_T1"].items():
        if k.startswith("overall_single"):
            lines.append(f"- {k}: bias pass at {o['n_pass']}/{o['n_pos']} positions, worst |bias| (n>=10) "
                         f"{100*o['worst_bias_ge10']:.0f}%"
                         + (f"; E2F sens {o['sens_range'][0]:.1e}-{o['sens_range'][1]:.1e}, "
                            f"DP5 {o['dp5_range'][0]:.1e}-{o['dp5_range'][1]:.1e} TeV cm^-2 s^-1"
                            if o["sens_range"] else ""))
    lines.append("")

    # ================================================================ C2 T1 stack
    lines.append("## C2 injection, T1 stack of 300 (gamma = 2, equal weights)\n")
    lines.append("| mode | var | n_inj | median ns | bias |")
    lines.append("|---|---|---|---|---|")
    for mode in R.MODES:
        ng, tsl, nsl = [], {"E20": [], "SP": []}, {"E20": [], "SP": []}
        acc = None
        for n in R.N_INJ_STACK[mode]:
            f = OUT / "c2_stack" / f"{mode}_n{n:03d}.npz"
            if not f.exists():
                continue
            d = np.load(f)
            acc = float(np.atleast_1d(d["acc_per_phi0"])[0])
            ng.append(n)
            for v in ["E20", "SP"]:
                tsl[v].append(d[f"{v}_ts"]); nsl[v].append(d[f"{v}_ns"])
                med = float(np.median(d[f"{v}_ns"]))
                summ["c2_T1"][f"stack_{mode}_{v}_n{n}"] = dict(median_ns=med, bias=med / n - 1)
                lines.append(f"| {mode} | {v} | {n} | {med:.1f} | {100*(med/n-1):+.0f}% |")
        if ng and c1k is not None and len(c1k["trials"]) > NCAL_STACK + 100:
            for v in ["E20", "SP"]:
                bias = [summ["c2_T1"][f"stack_{mode}_{v}_n{n}"]["bias"] for n in ng if n >= 10]
                rec = dict(pass_bias=bool(all(abs(b) <= 0.15 for b in bias)),
                           worst_bias_ge10=float(max(abs(b) for b in bias)) if bias else np.nan)
                if mode == "smear":
                    bkg = c1k[f"{v}_ts"][:, 0]
                    sd = sens_dp([0] + ng, [bkg[NCAL_STACK:NCAL_STACK + 100]] + tsl[v], bkg)
                    sd.update(e2f_sens_total=flux(sd["ns_sens"], acc), e2f_dp5_total=flux(sd["ns_dp5"], acc))
                    sd["e2f_sens_per_source"] = sd["e2f_sens_total"] / 300
                    sd["e2f_dp5_per_source"] = sd["e2f_dp5_total"] / 300
                    rec.update(sd)
                summ["c2_T1"][f"stack_{mode}_{v}"] = rec
    for mode in R.MODES:
        for v in ["E20", "SP"]:
            r = summ["c2_T1"].get(f"stack_{mode}_{v}")
            if r:
                s = (f"- stack {mode} {v}: bias {'PASS' if r['pass_bias'] else 'FAIL'} "
                     f"(worst {100*r['worst_bias_ge10']:.0f}%)")
                if "ns_sens" in r:
                    s += (f"; ns sens {r['ns_sens']:.1f}, DP5 {r['ns_dp5']:.1f}; summed E2F sens "
                          f"{r['e2f_sens_total']:.2e}, DP5 {r['e2f_dp5_total']:.2e} TeV cm^-2 s^-1 "
                          f"(per source /300)")
                lines.append(s)
    lines.append("")

    # ================================================================ C2 T2
    summ["c2_T2"] = {}
    lines.append("## C2 injection, T2 (injected clusters; fraction of trials with local p < 0.01 / 0.0027)\n")
    lines.append("Single positions: local p of each statistic against that position's 1,000 calibration "
                 "scrambles; averaged over the 21 positions.\n")
    lines.append("| scenario | " + " | ".join(T2_SINGLE_STATS) + " |")
    lines.append("|---|" + "---|" * len(T2_SINGLE_STATS))
    if c1s is not None and len(c1s["trials"]) >= NCAL:
        for scen in R.T2_SCEN:
            row = []
            for st in T2_SINGLE_STATS:
                r01, r27 = [], []
                for i in range(len(dec_s)):
                    f = OUT / "t2inj_singles" / f"pos{i:02d}.npz"
                    if not f.exists():
                        continue
                    x = np.load(f)[f"{scen}_{st}"].astype(float)
                    pc, _ = pvals(c1s[f"t2_{st}"][:NCAL, i], x)
                    r01.append(np.mean(pc < 0.01)); r27.append(np.mean(pc < 0.0027))
                if r01:
                    summ["c2_T2"][f"single_{scen}_{st}"] = dict(rec_p01=float(np.mean(r01)),
                                                               rec_p0027=float(np.mean(r27)),
                                                               per_pos_p01=[float(a) for a in r01])
                    row.append(f"{100*np.mean(r01):.0f}% / {100*np.mean(r27):.0f}%")
            if row:
                lines.append(f"| {scen} | " + " | ".join(row) + " |")
    if stackT2 is not None:
        lines.append("\nStack of 300 (one cluster injected at a random target):\n")
        names = list(stackT2["calB"])
        lines.append("| scenario | " + " | ".join(names) + " |")
        lines.append("|---|" + "---|" * len(names))
        for scen in R.T2_SCEN:
            f = OUT / "t2inj_stack" / f"{scen}.npz"
            if not f.exists():
                continue
            d = np.load(f)
            st = t2_stack_stats({k: d[k].astype(float) for k in R.T2_KEYS}, stackT2["calA"])
            row = []
            for name in names:
                pc, _ = pvals(stackT2["calB"][name], st[name])
                summ["c2_T2"][f"stack_{scen}_{name}"] = dict(rec_p01=float(np.mean(pc < 0.01)),
                                                            rec_p0027=float(np.mean(pc < 0.0027)))
                row.append(f"{100*np.mean(pc < 0.01):.0f}% / {100*np.mean(pc < 0.0027):.0f}%")
            lines.append(f"| {scen} | " + " | ".join(row) + " |")
    lines.append("")

    (OUT / "summary.json").write_text(json.dumps(summ, indent=1, default=float))
    (OUT / "tables.md").write_text("\n".join(lines) + "\n")
    write_report(summ, lines)
    print("\n".join(lines))


HEADER = """# Own point-source likelihood (second code path, no SkyLLH): design and controls

Generated by `analyze.py` from `report_methods.txt`, `report_findings.txt` and the trial outputs.
Lane: alien_icecube_beacons_1213; pre-registration `../FREEZE.md` (A1-A5). This is the
independent T1/T2 implementation required by A2. No SkyLLH code was read or imported.
Blindness: no target list was opened, nothing was evaluated on the unscrambled sky at any position,
and NGC 1068 / TXS 0506+056 were not run.

Rerun (fixed seeds): `./run_all.sh` (one trial process at a time; resumable: rerun after a kill).
Tests: `../.venv/bin/python -I tests/test_pipeline.py`. Full tables: `out/tables.md`; numbers:
`out/summary.json`; positions: `out/positions.json`.
"""


def write_report(summ, lines):
    here = Path(__file__).resolve().parent
    parts = [HEADER]
    f = here / "report_findings.txt"
    if f.exists():
        parts.append(f.read_text())
    parts.append((here / "report_methods.txt").read_text())
    parts.append("\n".join(lines).replace("# Own pipeline: control results (generated by analyze.py)",
                                          "# Control tables"))
    (here / "REPORT.md").write_text("\n\n".join(parts) + "\n")


if __name__ == "__main__":
    main()
