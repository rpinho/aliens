"""Trial runner for the own-pipeline controls (C1 null, C2 injection, T2 injection).

Every trial has its own seed, SeedSequence([SEED, task_id, ...indices, trial]), so results do not
depend on how the work is split into processes. Output goes to pipeline_own/out/<task>/ in small
block files; a block that already exists is skipped, so a killed process can simply be rerun.

  run_trials.py positions
  run_trials.py c1 singles|stack START STOP
  run_trials.py c2 singles POS0 POS1          (all modes / n_inj for positions POS0..POS1-1)
  run_trials.py c2 stack MODE N_INJ
  run_trials.py t2inj singles POS0 POS1
  run_trials.py t2inj stack SCENARIO

Blindness: positions are random (seeded) sky positions only; no target list is read and nothing
is evaluated on the unscrambled sky.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import psllh as P  # noqa: E402

OUT = P.HERE / "out"
SEED = 20261213
BLOCK = 25
TASK_ID = {"c1_singles": 1, "c1_stack": 2, "c2_singles": 3, "c2_stack": 4,
           "t2inj_singles": 5, "t2inj_stack": 6, "positions": 7}
VARIANTS = [dict(name="E20", gamma=2.0, energy=True),
            dict(name="E25", gamma=2.5, energy=True),
            dict(name="SP", gamma=2.0, energy=False)]
C2_VARIANTS = [dict(name="E20", gamma=2.0, energy=True), dict(name="SP", gamma=2.0, energy=False)]
N_INJ_SINGLES = {"smear": [0, 5, 10, 20, 40, 80, 160], "data_angerr": [10, 20, 40]}
N_INJ_STACK = {"smear": [10, 20, 40, 80, 160], "data_angerr": [40]}
N_TRIALS_INJ = 100
N_TRIALS_INJ_STACK = 50
MODES = ["smear", "data_angerr"]
# T2 injection scenarios: (n events, cluster window in days or None = spread over the livetime)
T2_SCEN = {"c3_1d": (3, 1.0), "c3_30d": (3, 30.0), "c5_30d": (5, 30.0), "c3_spread": (3, None)}
N_TRIALS_T2 = 100
N_TRIALS_T2_STACK = 50
T2_KEYS = ["n", "P1", "P30", "Pfull", "m1", "m30"]


def rng_for(task, *idx):
    return np.random.default_rng(np.random.SeedSequence([SEED, TASK_ID[task], *idx]))


def positions():
    f = OUT / "positions.json"
    if f.exists():
        return json.loads(f.read_text())
    rng = rng_for("positions", 0)
    dec_s = np.linspace(-80.0, 80.0, 21)
    ra_s = rng.uniform(0, 360, 21)
    # stack: 300 positions isotropic on the sphere (uniform in RA and sin dec)
    ra_k = rng.uniform(0, 360, 300)
    dec_k = np.degrees(np.arcsin(rng.uniform(-1, 1, 300)))
    pos = dict(singles=dict(ra=ra_s.round(4).tolist(), dec=dec_s.round(4).tolist()),
               stack=dict(ra=ra_k.round(4).tolist(), dec=dec_k.round(4).tolist()),
               note="random positions (seed 20261213); no target list used")
    OUT.mkdir(exist_ok=True)
    f.write_text(json.dumps(pos, indent=1))
    return pos


def _save(path, **arrs):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, **arrs)
    tmp.rename(path)


def c1(which, start, stop):
    pos = positions()[which]
    data = P.load_data()
    ss = P.SourceSet(data, pos["ra"], pos["dec"], mode="separate" if which == "singles" else "stacked",
                     variants=VARIANTS)
    task = f"c1_{which}"
    for b0 in range(start, stop, BLOCK):
        f = OUT / task / f"block_{b0:05d}.npz"
        if f.exists():
            continue
        t0 = time.time()
        rec = {f"{v['name']}_{q}": [] for v in VARIANTS for q in ("ts", "ns")}
        rec.update({f"t2_{k}": [] for k in T2_KEYS})
        trials = list(range(b0, min(b0 + BLOCK, stop)))
        for t in trials:
            r = ss.trial(rng_for(task, t))
            for v in VARIANTS:
                rec[f"{v['name']}_ns"].append(r[v["name"]][0])
                rec[f"{v['name']}_ts"].append(r[v["name"]][1])
            for k in T2_KEYS:
                rec[f"t2_{k}"].append(r["t2"][k].astype(np.int32))
        _save(f, trials=np.array(trials), **{k: np.array(v) for k, v in rec.items()})
        print(f"{task} block {b0} done in {time.time() - t0:.1f}s", flush=True)


def c2_singles(p0, p1):
    pos = positions()["singles"]
    data = P.load_data()
    for i in range(p0, p1):
        ss = P.SourceSet(data, [pos["ra"][i]], [pos["dec"][i]], variants=C2_VARIANTS,
                         gamma_free=True, t2=False)
        for mi, mode in enumerate(MODES):
            f = OUT / "c2_singles" / f"pos{i:02d}_{mode}.npz"
            if f.exists():
                continue
            t0 = time.time()
            ngrid = N_INJ_SINGLES[mode]
            nI = len(ngrid)
            res = {f"{v['name']}_{q}": np.zeros((nI, N_TRIALS_INJ)) for v in C2_VARIANTS for q in ("ts", "ns")}
            res["EFREE"] = np.zeros((nI, N_TRIALS_INJ, 3))
            for j, n in enumerate(ngrid):
                for t in range(N_TRIALS_INJ):
                    rng = rng_for("c2_singles", i, mi, n, t)
                    inj = P.make_injection(data, rng, pos["ra"][i], pos["dec"][i], n, mode=mode)
                    r = ss.trial(rng, inj=inj)
                    for v in C2_VARIANTS:
                        res[f"{v['name']}_ns"][j, t] = r[v["name"]][0][0]
                        res[f"{v['name']}_ts"][j, t] = r[v["name"]][1][0]
                    res["EFREE"][j, t] = r["EFREE"][0]
            vi = ss.vinfo["E20"]
            _save(f, n_inj=np.array(ngrid), acc_per_phi0=vi["acc"], **res)
            print(f"c2 singles pos {i} {mode} done in {time.time() - t0:.1f}s", flush=True)


def c2_stack(mode, n):
    f = OUT / "c2_stack" / f"{mode}_n{n:03d}.npz"
    if f.exists():
        return
    pos = positions()["stack"]
    data = P.load_data()
    ss = P.SourceSet(data, pos["ra"], pos["dec"], mode="stacked", variants=C2_VARIANTS, t2=False)
    mi = MODES.index(mode)
    part = OUT / "c2_stack" / f"{mode}_n{n:03d}_partial.npz"
    res = {f"{v['name']}_{q}": np.full(N_TRIALS_INJ_STACK, np.nan) for v in C2_VARIANTS for q in ("ts", "ns")}
    if part.exists():
        old = np.load(part)
        res = {k: old[k].copy() for k in res}
    t0 = time.time()
    for t in range(N_TRIALS_INJ_STACK):
        if not np.isnan(res["E20_ts"][t]):
            continue
        rng = rng_for("c2_stack", mi, n, t)
        inj = P.make_injection(data, rng, pos["ra"], pos["dec"], n, mode=mode)
        r = ss.trial(rng, inj=inj)
        for v in C2_VARIANTS:
            res[f"{v['name']}_ns"][t] = r[v["name"]][0][0]
            res[f"{v['name']}_ts"][t] = r[v["name"]][1][0]
        if t % 10 == 9:
            _save(part, **res)
    _save(f, n_inj=np.array(n), acc_per_phi0=ss.vinfo["E20"]["acc"], **res)
    if part.exists():
        part.unlink()
    print(f"c2 stack {mode} n={n} done in {time.time() - t0:.1f}s", flush=True)


def t2inj_singles(p0, p1):
    pos = positions()["singles"]
    data = P.load_data()
    for i in range(p0, p1):
        f = OUT / "t2inj_singles" / f"pos{i:02d}.npz"
        if f.exists():
            continue
        t0 = time.time()
        ss = P.SourceSet(data, [pos["ra"][i]], [pos["dec"][i]], variants=[], t2=True)
        res = {}
        for si, (name, (n, W)) in enumerate(T2_SCEN.items()):
            arr = {k: np.zeros(N_TRIALS_T2, np.int64) for k in T2_KEYS}
            for t in range(N_TRIALS_T2):
                rng = rng_for("t2inj_singles", i, si, t)
                inj = P.make_injection(data, rng, pos["ra"][i], pos["dec"][i], n, t_cluster_days=W)
                r = ss.trial(rng, inj=inj)
                for k in T2_KEYS:
                    arr[k][t] = r["t2"][k][0]
            res.update({f"{name}_{k}": v for k, v in arr.items()})
        _save(f, **res)
        print(f"t2inj singles pos {i} done in {time.time() - t0:.1f}s", flush=True)


def t2inj_stack(scen):
    f = OUT / "t2inj_stack" / f"{scen}.npz"
    if f.exists():
        return
    pos = positions()["stack"]
    data = P.load_data()
    ss = P.SourceSet(data, pos["ra"], pos["dec"], mode="stacked", variants=[], t2=True)
    si = list(T2_SCEN).index(scen)
    n, W = T2_SCEN[scen]
    arr = {k: np.zeros((N_TRIALS_T2_STACK, 300), np.int32) for k in T2_KEYS}
    src = np.full(N_TRIALS_T2_STACK, -1)
    part = OUT / "t2inj_stack" / f"{scen}_partial.npz"
    if part.exists():
        old = np.load(part)
        arr = {k: old[k].copy() for k in T2_KEYS}
        src = old["src"].copy()
    t0 = time.time()
    for t in range(N_TRIALS_T2_STACK):
        if src[t] >= 0:
            continue
        rng = rng_for("t2inj_stack", si, t)
        src[t] = rng.integers(300)
        inj = P.make_injection(data, rng, pos["ra"], pos["dec"], n, t_cluster_days=W,
                               src_choice=src[t])
        r = ss.trial(rng, inj=inj)
        for k in T2_KEYS:
            arr[k][t] = r["t2"][k]
        if t % 10 == 9:
            _save(part, src=src, **arr)
    _save(f, src=src, **arr)
    if part.exists():
        part.unlink()
    print(f"t2inj stack {scen} done in {time.time() - t0:.1f}s", flush=True)


def main(argv):
    cmd = argv[0]
    if cmd == "positions":
        positions()
    elif cmd == "c1":
        c1(argv[1], int(argv[2]), int(argv[3]))
    elif cmd == "c2" and argv[1] == "singles":
        c2_singles(int(argv[2]), int(argv[3]))
    elif cmd == "c2" and argv[1] == "stack":
        c2_stack(argv[2], int(argv[3]))
    elif cmd == "t2inj" and argv[1] == "singles":
        t2inj_singles(int(argv[2]), int(argv[3]))
    elif cmd == "t2inj" and argv[1] == "stack":
        t2inj_stack(argv[2])
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
