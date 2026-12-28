#!/usr/bin/env python
"""Trial runner for controls C1 (null, RA-scrambled skies) and C2 (signal injection).

Each task appends one CSV row per fit and resumes from what is already on disk (a worker may be killed by the
host's memory guard at any time; rerunning the same command continues where it stopped). All randomness is
seeded: sky seed = base + index, positions from fixed seeds in positions.py.

    python -I run_trials.py c1_single --shard 0 --nshard 2
    python -I run_trials.py c1_stack
    python -I run_trials.py c2_single --shard 0 --nshard 2
    python -I run_trials.py c2_stack
"""
from __future__ import annotations

import argparse
import csv
import os
import resource
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

import positions  # noqa: E402

OUT = HERE / "out" / "trials"
OUT.mkdir(parents=True, exist_ok=True)

N_SKIES_C1 = 1000
N_TRIALS_C2 = 100
N_INJ = (0, 5, 10, 20, 40)
N_INJ_ALL = (0, 5, 10, 20, 40, 60, 80, 120, 160)  # canonical order, fixes the seed of each n_inj
GAMMA = 2.0
SEED_C1 = 1_000_000      # sky seeds 1_000_000 + i
SEED_C2 = 2_000_000      # 2_000_000 + 10_000*dec_idx + 1000*inj_idx + trial
SEED_C2S = 3_000_000     # stack injections
STACK_BOX_DEG = 5.0      # event-selection box for the 300-source stack (memory); single sources: SkyLLH's 10 deg


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6  # macOS: bytes


def done_keys(path, keycols):
    if not path.exists():
        return set()
    with open(path) as f:
        return {tuple(r[k] for k in keycols) for r in csv.DictReader(f)}


class Writer:
    def __init__(self, path, cols):
        new = not path.exists()
        self.f = open(path, "a", newline="")
        self.w = csv.DictWriter(self.f, fieldnames=cols)
        if new:
            self.w.writeheader()
            self.f.flush()

    def row(self, d):
        self.w.writerow(d)
        self.f.flush()
        os.fsync(self.f.fileno())


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def c1_single(shard, nshard, n_skies):
    import psllh
    pos = positions.single_positions()  # list of (pos_id, dec_idx, ra, dec)
    path = OUT / f"c1_single_s{shard}of{nshard}.csv"
    cols = ["sky_seed", "pos_id", "dec_idx", "ra", "dec", "ts", "ns", "gamma", "t_fit_s"]
    done = done_keys(path, ["sky_seed", "pos_id"])
    todo = [SEED_C1 + i for i in range(n_skies) if i % nshard == shard]
    todo = [s for s in todo if any((str(s), str(p[0])) not in done for p in pos)]
    log(f"c1_single shard {shard}/{nshard}: {len(todo)} skies to do")
    if not todo:
        return
    t0 = time.time()
    p = psllh.Pipeline(1, gamma=GAMMA)
    log(f"built in {time.time()-t0:.1f}s, maxrss {rss_mb():.0f} MB")
    w = Writer(path, cols)
    for k, seed in enumerate(todo):
        sky = p.generate_sky(seed)
        band, band_dec = None, None
        for pid, di, ra, dec in pos:
            if (str(seed), str(pid)) in done:
                continue
            t = time.time()
            if dec != band_dec:
                band, band_dec = p.band_sky(sky, dec), dec
            p.set_sources(ra, dec)
            r = p.fit_sky(band, seed=seed)
            w.row({"sky_seed": seed, "pos_id": pid, "dec_idx": di, "ra": ra, "dec": dec, "ts": r["ts"],
                   "ns": r["ns"], "gamma": r["gamma"], "t_fit_s": round(time.time() - t, 4)})
        if k % 10 == 0:
            log(f"sky {k+1}/{len(todo)} seed {seed} maxrss {rss_mb():.0f} MB elapsed {time.time()-t0:.0f}s")


def c1_stack(n_skies):
    import psllh
    ra, dec = positions.stack_positions()
    path = OUT / "c1_stack.csv"
    cols = ["sky_seed", "ts", "ns", "gamma", "t_trial_s"]
    done = done_keys(path, ["sky_seed"])
    todo = [SEED_C1 + i for i in range(n_skies) if (str(SEED_C1 + i),) not in done]
    log(f"c1_stack: {len(todo)} skies to do")
    if not todo:
        return
    t0 = time.time()
    p = psllh.Pipeline(len(ra), gamma=GAMMA, init_ra_dec=(ra, dec), evt_sel_delta_angle_deg=STACK_BOX_DEG)
    p.set_sources(ra, dec)
    log(f"built in {time.time()-t0:.1f}s, maxrss {rss_mb():.0f} MB")
    w = Writer(path, cols)
    for k, seed in enumerate(todo):
        t = time.time()
        r = p.analyse_scrambled(ra, dec, seed)
        w.row({"sky_seed": seed, "ts": r["ts"], "ns": r["ns"], "gamma": r["gamma"],
               "t_trial_s": round(time.time() - t, 4)})
        if k % 20 == 0:
            log(f"sky {k+1}/{len(todo)} maxrss {rss_mb():.0f} MB elapsed {time.time()-t0:.0f}s")


def c2_single(shard, nshard, n_trials, n_inj_list):
    import psllh
    pos = positions.injection_positions()  # (dec_idx, ra, dec), one per declination
    path = OUT / f"c2_single_s{shard}of{nshard}.csv"
    cols = ["seed", "dec_idx", "ra", "dec", "n_inj", "n_sig", "ts", "ns", "gamma", "flux_per_ns", "t_trial_s"]
    done = done_keys(path, ["seed"])
    jobs = []
    for di, ra, dec in pos:
        for n in n_inj_list:
            ii = N_INJ_ALL.index(n)
            for t in range(n_trials):
                seed = SEED_C2 + 10_000 * di + 1000 * ii + t
                if seed % nshard == shard and (str(seed),) not in done:
                    jobs.append((di, ra, dec, n, seed))
    log(f"c2_single shard {shard}/{nshard}: {len(jobs)} trials to do")
    if not jobs:
        return
    t0 = time.time()
    p = psllh.Pipeline(1, gamma=GAMMA)
    log(f"built in {time.time()-t0:.1f}s, maxrss {rss_mb():.0f} MB")
    w = Writer(path, cols)
    for k, (di, ra, dec, n, seed) in enumerate(jobs):
        t = time.time()
        p.set_sources(ra, dec)
        r = p.analyse_scrambled(ra, dec, seed, n_inj=n, poisson=False)
        w.row({"seed": seed, "dec_idx": di, "ra": ra, "dec": dec, "n_inj": n, "n_sig": r["n_sig"], "ts": r["ts"],
               "ns": r["ns"], "gamma": r["gamma"], "flux_per_ns": p.flux_per_ns(),
               "t_trial_s": round(time.time() - t, 4)})
        if k % 50 == 0:
            log(f"trial {k+1}/{len(jobs)} maxrss {rss_mb():.0f} MB elapsed {time.time()-t0:.0f}s")


def c2_stack(n_trials, n_inj_list):
    import psllh
    ra, dec = positions.stack_positions()
    path = OUT / "c2_stack.csv"
    cols = ["seed", "n_inj", "n_sig", "ts", "ns", "gamma", "flux_per_ns", "t_trial_s"]
    done = done_keys(path, ["seed"])
    jobs = [(n, SEED_C2S + 1000 * n + t) for n in n_inj_list for t in range(n_trials)]
    jobs = [j for j in jobs if (str(j[1]),) not in done]
    log(f"c2_stack: {len(jobs)} trials to do")
    if not jobs:
        return
    t0 = time.time()
    p = psllh.Pipeline(len(ra), gamma=GAMMA, init_ra_dec=(ra, dec), evt_sel_delta_angle_deg=STACK_BOX_DEG)
    p.set_sources(ra, dec)
    fpn = p.flux_per_ns()
    log(f"built in {time.time()-t0:.1f}s, maxrss {rss_mb():.0f} MB")
    w = Writer(path, cols)
    for k, (n, seed) in enumerate(jobs):
        t = time.time()
        r = p.analyse_scrambled(ra, dec, seed, n_inj=n, poisson=False)
        w.row({"seed": seed, "n_inj": n, "n_sig": r["n_sig"], "ts": r["ts"], "ns": r["ns"], "gamma": r["gamma"],
               "flux_per_ns": fpn, "t_trial_s": round(time.time() - t, 4)})
        if k % 20 == 0:
            log(f"trial {k+1}/{len(jobs)} maxrss {rss_mb():.0f} MB elapsed {time.time()-t0:.0f}s")


def ensure_malloc_env():
    """macOS libmalloc keeps freed large blocks (the CSV parsing buffers, ~240 MB) unless MallocLargeCache=0 is set
    at process start; with it the footprint after building is ~0.21 GB instead of ~0.43 GB. Re-exec once."""
    if sys.platform == "darwin" and os.environ.get("MallocLargeCache") != "0":
        env = dict(os.environ, MallocLargeCache="0")
        os.execve(sys.executable, [sys.executable, "-I", "-u", __file__] + sys.argv[1:], env)


def main(argv=None):
    ensure_malloc_env()
    ap = argparse.ArgumentParser()
    ap.add_argument("task", choices=["c1_single", "c1_stack", "c2_single", "c2_stack"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshard", type=int, default=1)
    ap.add_argument("--n-skies", type=int, default=N_SKIES_C1)
    ap.add_argument("--n-trials", type=int, default=N_TRIALS_C2)
    ap.add_argument("--n-inj", type=str, default=",".join(map(str, N_INJ)))
    a = ap.parse_args(argv)
    n_inj = tuple(int(x) for x in a.n_inj.split(","))
    if a.task == "c1_single":
        c1_single(a.shard, a.nshard, a.n_skies)
    elif a.task == "c1_stack":
        c1_stack(a.n_skies)
    elif a.task == "c2_single":
        c2_single(a.shard, a.nshard, a.n_trials, n_inj)
    else:
        c2_stack(a.n_trials, n_inj)
    log("DONE")


if __name__ == "__main__":
    main()
