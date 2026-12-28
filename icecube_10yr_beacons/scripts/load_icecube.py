#!/usr/bin/env python
"""Loader for the IceCube 10-year all-sky point-source public data release.

Release: "All-sky point-source IceCube data: years 2008-2018", doi:10.21234/sxvs-mt83
(zip 20210126_PS-IC40-IC86_VII.zip; paper arXiv:2101.09836). Provenance and sha256 in
data/raw/icecube_10yr/PROVENANCE.md, structure in README_STRUCTURE.md.

Data only. This module deliberately contains no target lists and no source statistics.

Usage (as a module):
    from load_icecube import load_events, load_uptime, load_effective_area, load_smearing
    ev = load_events()                 # one DataFrame, all 10 seasons, ~1.13 M rows
    up = load_uptime()                 # good-run intervals, all seasons
    aeff = load_effective_area("IC86_V")   # -> IC86_II table (shared IRF), with a note
    sm = load_smearing("IC79")         # 5D smearing table (~370k rows, ~30 MB)

CLI:
    python -I scripts/load_icecube.py --selftest
    python -I scripts/load_icecube.py --summary
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

LANE = Path(__file__).resolve().parents[1]
RELEASE_DIR = LANE / "data" / "raw" / "icecube_10yr" / "icecube_10year_ps"

SEASONS = ["IC40", "IC59", "IC79", "IC86_I", "IC86_II", "IC86_III",
           "IC86_IV", "IC86_V", "IC86_VI", "IC86_VII"]

# The release ships IRFs (effective area + smearing) only for 5 detector configurations.
# Per readme.txt: IC86-2012 (IC86_II) IRFs apply to IC86_II ... IC86_VII.
IRF_SEASON = {s: s for s in SEASONS[:5]}
IRF_SEASON.update({s: "IC86_II" for s in SEASONS[4:]})

EVENT_COLS = ["mjd", "log10_e_gev", "ang_err_deg", "ra_deg", "dec_deg",
              "azimuth_deg", "zenith_deg"]
UPTIME_COLS = ["mjd_start", "mjd_stop"]
AEFF_COLS = ["log10_enu_min", "log10_enu_max", "dec_nu_min", "dec_nu_max", "aeff_cm2"]
SMEAR_COLS = ["log10_enu_min", "log10_enu_max", "dec_nu_min", "dec_nu_max",
              "log10_e_min", "log10_e_max", "psf_min", "psf_max",
              "angerr_min", "angerr_max", "frac_counts"]

# Reference numbers: arXiv:2101.09836 Table I (the release readme.txt itself gives no counts).
PAPER_TABLE1 = {
    # season: (events, livetime_days)
    "IC40": (36900, 376.4), "IC59": (107011, 352.6), "IC79": (93133, 316.0),
    "IC86_I": (136244, 332.9), "IC86_II": (112858, 332.0), "IC86_III": (122541, 362.9),
    "IC86_IV": (127045, 370.7), "IC86_V": (129311, 365.4), "IC86_VI": (123657, 357.3),
    "IC86_VII": (145750, 410.6),
}
PAPER_TOTAL_EVENTS = sum(v[0] for v in PAPER_TABLE1.values())  # 1,134,450

# Pre-agreed positive controls, used ONLY to check the coordinates read correctly.
CONTROLS = {"NGC 1068": (40.6696, -0.0133), "TXS 0506+056": (77.3582, 5.6931)}


def _read_table(path: Path, names: list[str]) -> pd.DataFrame:
    # Files are whitespace-aligned with a single '#'-prefixed header line.
    df = pd.read_csv(path, sep=r"\s+", comment="#", header=None, names=names,
                     dtype=np.float64, engine="c")
    return df


def load_events(release_dir: Path = RELEASE_DIR, seasons=SEASONS) -> pd.DataFrame:
    """All events as one DataFrame.

    Columns: event_id (str '<season>_<row>'), uid (int, global), season, season_idx,
    row_in_file, the 7 release columns (renamed, see EVENT_COLS), and duplicate flags:
      dup_group      : int id shared by events with identical (MJD, RA, Dec), else -1
      dup_n          : size of that group (1 = unique)
      dup_cross_season : group spans more than one season
      dup_keep       : False for every member of a duplicate group except the first
                       (season order, then row order) -> ev[ev.dup_keep] is de-duplicated
      same_mjd_n     : number of events sharing this exact MJD (coincident pairs, see README)
    """
    parts = []
    for i, s in enumerate(seasons):
        df = _read_table(release_dir / "events" / f"{s}_exp.csv", EVENT_COLS)
        df.insert(0, "row_in_file", np.arange(len(df), dtype=np.int64))
        df.insert(0, "season_idx", np.int8(i))
        df.insert(0, "season", s)
        parts.append(df)
    ev = pd.concat(parts, ignore_index=True)
    ev["season"] = pd.Categorical(ev["season"], categories=list(seasons), ordered=True)
    ev.insert(0, "uid", np.arange(len(ev), dtype=np.int64))
    ev.insert(0, "event_id", ev["season"].astype(str) + "_" +
              ev["row_in_file"].astype(str).str.zfill(6))

    key = ["mjd", "ra_deg", "dec_deg"]  # exact equality of the printed values
    n = ev.groupby(key, sort=False)["uid"].transform("size").to_numpy()
    ev["dup_n"] = n.astype(np.int16)
    ev["dup_group"] = -1
    d = n > 1
    if d.any():
        ev.loc[d, "dup_group"] = ev.loc[d].groupby(key, sort=False).ngroup().to_numpy()
        nseas = ev.loc[d].groupby("dup_group")["season_idx"].transform("nunique")
        ev["dup_cross_season"] = False
        ev.loc[d, "dup_cross_season"] = (nseas > 1).to_numpy()
    else:
        ev["dup_cross_season"] = False
    ev["dup_keep"] = ~ev.duplicated(subset=key, keep="first")
    # Coincident events: identical MJD (to the 1e-8 d print precision) but different
    # direction. Not duplicates; flagged because they matter for doublet/multiplet tests.
    ev["same_mjd_n"] = ev.groupby("mjd", sort=False)["uid"].transform("size").astype(np.int16)
    return ev


def load_uptime(release_dir: Path = RELEASE_DIR, seasons=SEASONS) -> pd.DataFrame:
    """Good-run intervals (MJD) per season: columns season, mjd_start, mjd_stop, dur_days."""
    parts = []
    for s in seasons:
        df = _read_table(release_dir / "uptime" / f"{s}_exp.csv", UPTIME_COLS)
        df.insert(0, "season", s)
        parts.append(df)
    up = pd.concat(parts, ignore_index=True)
    up["dur_days"] = up["mjd_stop"] - up["mjd_start"]
    return up


def livetime_days(up: pd.DataFrame | None = None) -> pd.Series:
    up = load_uptime() if up is None else up
    return up.groupby("season", sort=False)["dur_days"].sum()


def load_effective_area(season: str, release_dir: Path = RELEASE_DIR) -> pd.DataFrame:
    """Binned nu_mu effective area (true E_nu, true Dec_nu) for a season.

    IC86_III..VII transparently map to the IC86_II table (readme.txt). The returned
    frame has attrs['irf_season'] set to the table actually used.
    """
    irf = IRF_SEASON[season]
    df = _read_table(release_dir / "irfs" / f"{irf}_effectiveArea.csv", AEFF_COLS)
    df.attrs["irf_season"] = irf
    return df


def effective_area_grid(season: str, release_dir: Path = RELEASE_DIR):
    """Return (log10E_edges, dec_edges_deg, aeff_cm2[nE, nDec]) for a season."""
    df = load_effective_area(season, release_dir)
    e_edges = np.union1d(df.log10_enu_min.unique(), df.log10_enu_max.unique())
    d_edges = np.union1d(df.dec_nu_min.unique(), df.dec_nu_max.unique())
    ie = np.searchsorted(e_edges, df.log10_enu_min.to_numpy())
    idd = np.searchsorted(d_edges, df.dec_nu_min.to_numpy())
    grid = np.full((len(e_edges) - 1, len(d_edges) - 1), np.nan)
    grid[ie, idd] = df.aeff_cm2.to_numpy()
    return e_edges, d_edges, grid


def load_smearing(season: str, release_dir: Path = RELEASE_DIR) -> pd.DataFrame:
    """5D smearing table (E_nu, Dec_nu) -> (log10 E_reco, PSF, AngErr) fractional counts.

    ~370k rows x 11 float64 (~30 MB). IC86_III..VII map to IC86_II.
    """
    irf = IRF_SEASON[season]
    df = _read_table(release_dir / "irfs" / f"{irf}_smearing.csv", SMEAR_COLS)
    df.attrs["irf_season"] = irf
    return df


def _angdist_deg(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, (ra1, dec1, ra2, dec2))
    c = np.sin(dec1) * np.sin(dec2) + np.cos(dec1) * np.cos(dec2) * np.cos(ra1 - ra2)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))


def summary(ev: pd.DataFrame, up: pd.DataFrame) -> pd.DataFrame:
    lt = livetime_days(up)
    g = ev.groupby("season", observed=True, sort=False)
    out = pd.DataFrame({
        "n_events": g.size(),
        "mjd_min": g.mjd.min(), "mjd_max": g.mjd.max(),
        "dec_min": g.dec_deg.min(), "dec_max": g.dec_deg.max(),
        "angerr_min": g.ang_err_deg.min(),
        "angerr_median": g.ang_err_deg.median(),
        "angerr_p90": g.ang_err_deg.quantile(0.9),
        "angerr_max": g.ang_err_deg.max(),
        "log10E_min": g.log10_e_gev.min(), "log10E_max": g.log10_e_gev.max(),
        "n_dup_rows": g.apply(lambda x: int((x.dup_n > 1).sum()), include_groups=False),
        "uptime_runs": up.groupby("season", sort=False).size(),
        "livetime_d": lt,
    })
    return out


def selftest(release_dir: Path = RELEASE_DIR) -> int:
    fails = []

    def check(cond, msg):
        print(("PASS " if cond else "FAIL ") + msg)
        if not cond:
            fails.append(msg)

    # 1. file integrity vs recorded sha256
    shafile = release_dir.parent / "file_sha256.txt"
    if shafile.exists():
        bad = []
        for line in shafile.read_text().splitlines():
            h, rel = line.split()
            p = release_dir / rel
            if hashlib.sha256(p.read_bytes()).hexdigest() != h:
                bad.append(rel)
        check(not bad, f"sha256 of {len(shafile.read_text().splitlines())} release csv files"
              + (f" (bad: {bad})" if bad else ""))

    ev = load_events(release_dir)
    up = load_uptime(release_dir)

    # 2. counts per season vs arXiv:2101.09836 Table I
    cnt = ev.groupby("season", observed=True).size()
    for s, (n, _) in PAPER_TABLE1.items():
        check(int(cnt[s]) == n, f"{s:9s} events {int(cnt[s]):7d} == paper {n}")
    check(len(ev) == PAPER_TOTAL_EVENTS, f"total events {len(ev)} == {PAPER_TOTAL_EVENTS}")
    check(ev.event_id.is_unique and ev.uid.is_unique, "event_id / uid unique")

    # 3. livetime from good-run lists vs Table I (allow 1 day)
    lt = livetime_days(up)
    for s, (_, t) in PAPER_TABLE1.items():
        check(abs(lt[s] - t) < 1.0, f"{s:9s} livetime {lt[s]:.1f} d ~ paper {t} d")

    # 4. sanity of values
    check(ev[EVENT_COLS].notna().all().all(), "no NaN in event columns")
    check(ev.ra_deg.between(0, 360).all() and ev.dec_deg.between(-90, 90).all(),
          "RA in [0,360], Dec in [-90,90]")
    check((ev.ang_err_deg >= 0.2 - 1e-9).all(), "AngErr >= 0.2 deg floor (readme)")
    check((up.mjd_stop > up.mjd_start).all(), "uptime intervals positive")
    # events fall inside their season's good runs
    inside = []
    for s in SEASONS:
        u = up[up.season == s].sort_values("mjd_start")
        t = ev.loc[ev.season == s, "mjd"].to_numpy()
        k = np.searchsorted(u.mjd_start.to_numpy() - 1e-6, t, side="right") - 1
        ok = (k >= 0) & (t <= u.mjd_stop.to_numpy()[np.clip(k, 0, None)] + 1e-6)
        inside.append(ok.mean())
    check(min(inside) == 1.0, f"all events inside own season's good runs (+-1e-6 d)")

    # 5. duplicates: readme reports one duplicated event in IC86-2015 (IC86_IV)
    nd = int((ev.dup_n > 1).sum())
    print(f"INFO exact (MJD,RA,Dec) duplicate rows: {nd}; "
          f"cross-season: {int(ev.dup_cross_season.sum())}; "
          f"by season: {ev[ev.dup_n > 1].groupby('season', observed=True).size().to_dict()}")
    # The release readme mentions one duplicated event in IC86-2015; in the shipped files no
    # exact (MJD,RA,Dec) duplicate exists (checked 2026-12-13), so this is informational.
    check(nd == 0, "no exact (MJD,RA,Dec) duplicates in shipped files (as of 2026-12-13)")
    ns = int((ev.same_mjd_n > 1).sum())
    print(f"INFO rows sharing an identical MJD with another event (coincident pairs): {ns}")

    # 6. IRFs
    for s in ["IC40", "IC59", "IC79", "IC86_I", "IC86_II"]:
        e, d, g = effective_area_grid(s, release_dir)
        check(g.shape == (40, 50) and not np.isnan(g).any(),
              f"{s:9s} Aeff grid {g.shape} complete, log10E {e[0]}..{e[-1]}, Dec {d[0]}..{d[-1]}")
    check(load_effective_area("IC86_VII", release_dir).attrs["irf_season"] == "IC86_II",
          "IC86_VII maps to IC86_II IRF")

    # 7. coordinates read correctly: positive controls have events nearby (no statistics)
    for name, (ra, dec) in CONTROLS.items():
        m = _angdist_deg(ev.ra_deg.to_numpy(), ev.dec_deg.to_numpy(), ra, dec) < 1.0
        check(m.sum() > 0, f"{name}: events within 1 deg exist (n={int(m.sum())}; count only)")

    print(f"\nselftest: {'OK' if not fails else f'{len(fails)} FAILED'}")
    return 0 if not fails else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--release-dir", type=Path, default=RELEASE_DIR)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest(a.release_dir)
    if a.summary:
        ev, up = load_events(a.release_dir), load_uptime(a.release_dir)
        pd.set_option("display.width", 250, "display.max_columns", 30)
        print(summary(ev, up).round(3).to_string())
        print(f"\nTOTAL events {len(ev)}, after de-dup {int(ev.dup_keep.sum())}, "
              f"livetime {livetime_days(up).sum():.1f} d")
        dd = ev[ev.dup_n > 1].sort_values(["dup_group", "uid"])
        if len(dd):
            print("\nduplicate rows:\n" + dd[["event_id", "dup_group", "mjd", "ra_deg",
                  "dec_deg", "log10_e_gev", "ang_err_deg"]].to_string(index=False))
        return 0
    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
