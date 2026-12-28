#!/usr/bin/env python
"""Build the star TARGET LISTS for the alien_icecube_beacons lane.

Targets only. This script never touches IceCube / neutrino data and does no
cross-match with any event list. Gaia is used only as a target list
(positions, distances); no astrometric analysis.

Run:
  .venv/bin/python -I scripts/build_targets.py [--refresh]

Outputs go to data/targets/ (raw downloads in data/targets/raw/).
--refresh re-downloads the raw tables; otherwise cached raw files are reused.
--force rebuilds outputs that are already finished (default: resume, skipping
finished outputs recorded in data/targets/.state/).

Memory: kept under ~0.3 GB (machine memory guard). The GCNS table is streamed
in 40k-row chunks; pair flags and de-duplication work from a 5-column slice and
then stream the full file again. astropy is not imported (ecliptic latitude by
a fixed rotation, see ecl_lat()). Run one process at a time.
"""
import argparse
import datetime as dt
import hashlib
import io
import json
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "targets"
RAW = OUT / "raw"

# VizieR ASU mirrors, tried in order (CfA mirror first: CDS stalled on 2026-12-13).
MIRRORS = ["https://vizier.cfa.harvard.edu", "https://vizier.cds.unistra.fr"]
UA = {"User-Agent": "targets-build-script/1.0 (python urllib)"}

GCNS_TABLE = "J/A+A/649/A6/table1c"
GCNS_COLS = ["GaiaEDR3", "RA_ICRS", "DE_ICRS", "Plx", "e_Plx", "Gmag", "BPmag", "RPmag",
             "RUWE", "IPDfmp", "GCNSprob", "WDprob", "Dist1", "Dist16", "Dist50", "Dist84"]
KF_TABLE1 = "J/other/Nat/594.505/table1"
KF_TABLE2 = "J/other/Nat/594.505/table2"
KF_COLS1 = ["GaiaEDR3", "RA_ICRS", "DE_ICRS", "Plx", "e_Plx", "Dist", "Gmag", "RUWE",
            "Start264", "e_Start264", "End264", "e_End264", "Total264", "When264", "Both-ETZ?",
            "Start162", "End162", "Total162", "When132", "Teff", "SpType"]
KF_COLS2 = ["Name", "GaiaEDR3", "RA_ICRS", "DE_ICRS", "Plx", "Dist", "Start264", "End264",
            "Total264", "Start162", "End162", "Total162"]
KP_TABLE = "J/MNRAS/499/L111/table1"
KP_COLS = ["TIC", "GaiaDR2", "RAJ2000", "DEJ2000", "Dist", "e_Dist", "ELON", "ELAT", "Teff",
           "Tmag", "Vmag", "plx", "2MASS"]
HP_URL = "https://export.arxiv.org/e-print/1603.00776"   # Heller & Pudritz 2016 (arXiv serves PDF)

# Earth transit zone half-width: whole-Earth-transit strict zone ~ R_sun / 1 AU (radians).
R_SUN_M = 6.957e8          # IAU 2015 nominal solar radius
AU_M = 1.495978707e11      # IAU 2012 au
ETZ_HALF_RAD = R_SUN_M / AU_M
ETZ_HALF_DEG = float(np.degrees(ETZ_HALF_RAD))   # 0.26645 deg

DEDUP_DEG = 0.1        # merge targets within 0.1 deg (friends-of-friends)
PAIR_ARCMIN = 1.0      # flag close pairs within 1 arcmin

STATE = OUT / ".state"
LOG = {"run_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "downloads": [],
       "outputs": {}, "notes": []}


def load_state():
    """Merge counts and finished-output records from earlier (possibly killed) runs."""
    STATE.mkdir(parents=True, exist_ok=True)
    f = STATE / "counts.json"
    if f.exists():
        for k, v in json.loads(f.read_text()).items():
            LOG.setdefault(k, v)


def save_counts():
    keep = {k: v for k, v in LOG.items() if k not in ("outputs", "downloads", "run_utc", "notes")}
    (STATE / "counts.json").write_text(json.dumps(keep, indent=1, default=str))


def done(name):
    st = STATE / (name + ".json")
    return st.exists() and (OUT / name).exists() and json.loads(st.read_text()).get("sha256") == sha256(OUT / name)


def record(name, info):
    LOG["outputs"][name] = info
    (STATE / (name + ".json")).write_text(json.dumps(info, indent=1, default=str))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def fetch(url, dest, timeout=300):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r, open(dest, "wb") as f:
        while True:
            b = r.read(1 << 20)
            if not b:
                break
            f.write(b)


def _asu_once(table, cols, dest, extra=None):
    """One ASU request, trying mirrors in order. Returns the URL used."""
    q = {"-source": table, "-out": ",".join(cols), "-out.max": "unlimited"}
    if extra:
        q.update(extra)
    last = None
    for m in MIRRORS:
        url = f"{m}/viz-bin/asu-tsv?" + urllib.parse.urlencode(q)
        for attempt in range(2):
            try:
                tmp = dest.with_suffix(".part")
                fetch(url, tmp)
                if tmp.stat().st_size < 1000:
                    raise RuntimeError("response too small")
                tmp.replace(dest)
                return url
            except Exception as e:  # retry, then next mirror
                last = e
                print(f"  {m} attempt {attempt + 1} failed: {e}", file=sys.stderr)
    raise RuntimeError(f"all mirrors failed for {table}: {last}")


def vizier_asu(table, cols, dest, refresh, chunk=None, nrows_expected=None):
    """Download a VizieR table (selected columns, all rows) as ASU TSV.

    With chunk=N the table is fetched in recno ranges of N rows (the CfA mirror
    stalls on a single 331k-row request) and concatenated into one TSV.
    """
    meta = dest.with_name(dest.name + ".meta.json")
    if dest.exists() and not refresh:
        rec = json.loads(meta.read_text()) if meta.exists() else {"table": table}
        rec.update({"file": str(dest.relative_to(ROOT)), "cached": True,
                    "bytes": dest.stat().st_size, "sha256": sha256(dest)})
        LOG["downloads"].append(rec)
        return
    utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    if not chunk:
        url = _asu_once(table, cols, dest)
        urls = [url]
    else:
        urls, wrote_head, lo, total = [], False, 1, 0
        tmpdest = dest.with_suffix(".building")
        with open(tmpdest, "w", encoding="utf-8") as out:
            while True:
                part = dest.with_name(dest.stem + f".chunk{lo}.tsv")
                url = _asu_once(table, cols, part, {"recno": f"{lo}..{lo + chunk - 1}"})
                urls.append(url)
                nrow, ndata = 0, 0
                with open(part, encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("#") or not line.strip():
                            if not wrote_head and line.startswith("#"):
                                out.write(line)
                            continue
                        ndata += 1
                        if ndata <= 3:          # header, units, dashes
                            if not wrote_head:
                                out.write(line)
                            continue
                        out.write(line)
                        nrow += 1
                wrote_head = True
                part.unlink()  # scratch chunk created by this run
                total += nrow
                print(f"  recno {lo}..{lo + chunk - 1}: {nrow} rows")
                if nrow < chunk:
                    break
                lo += chunk
        tmpdest.replace(dest)
    rec = {"table": table, "urls": urls, "file": str(dest.relative_to(ROOT)), "utc": utc,
           "bytes": dest.stat().st_size, "sha256": sha256(dest)}
    meta.write_text(json.dumps(rec, indent=1))
    LOG["downloads"].append(rec)


def read_asu_tsv(path, str_cols=("GaiaEDR3", "GaiaDR2", "TIC", "Name", "When264", "Both-ETZ?",
                                  "When132", "SpType", "2MASS")):
    """Parse VizieR ASU TSV ('#' comments, header, units line, dashes line, data).

    Streams line numbers first so the file is never held as one big string
    (keeps the 331k-row GCNS parse well under 0.5 GB). Numeric columns are
    parsed as float; blanks become NaN. Text columns stay str ('' when blank).
    """
    skip, header_idx = [], None
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if header_idx is None:
                if line.startswith("#") or not line.strip():
                    skip.append(i)
                else:
                    header_idx = i
            elif i <= header_idx + 2:
                skip.append(i)          # units + dashes lines
            elif line.startswith("#") or not line.strip():
                skip.append(i)
    with open(path, encoding="utf-8", errors="replace") as f:
        for i, line in enumerate(f):
            if i == header_idx:
                header = line.rstrip("\n").split("\t")
                break
    skip = skip + [header_idx]
    dtypes = {c: str for c in header if c in str_cols}
    df = pd.read_csv(path, sep="\t", names=header, skiprows=skip, dtype=dtypes,
                     skipinitialspace=True, na_values=[""], keep_default_na=False)
    for c in header:
        if c in dtypes:
            df[c] = df[c].fillna("").str.strip()
        elif df[c].dtype == object:
            df[c] = pd.to_numeric(df[c].str.strip().replace("", np.nan), errors="coerce")
    return df


def num(s):
    if s.dtype == object:
        return pd.to_numeric(s.replace("", np.nan), errors="coerce")
    return s.astype(float)


# Mean obliquity of the ecliptic at J2000, IAU 2006 (84381.406 arcsec), as used by
# astropy's BarycentricMeanEcliptic(equinox=J2000). ICRS is treated as the J2000
# mean equator (differs from astropy by <0.03 arcsec, negligible next to the 0.266 deg zone).
OBLIQUITY_J2000_RAD = np.radians(84381.406 / 3600.0)


def ecl_lat(ra, dec):
    """Ecliptic latitude/longitude (deg) of ICRS positions, J2000 mean ecliptic."""
    ra = np.radians(np.asarray(ra, float))
    dec = np.radians(np.asarray(dec, float))
    ce, se = np.cos(OBLIQUITY_J2000_RAD), np.sin(OBLIQUITY_J2000_RAD)
    x = np.cos(dec) * np.cos(ra)
    y = np.cos(dec) * np.sin(ra)
    z = np.sin(dec)
    yy = ce * y + se * z
    zz = -se * y + ce * z
    lat = np.degrees(np.arcsin(np.clip(zz, -1, 1)))
    lon = np.degrees(np.arctan2(yy, x)) % 360
    return lat, lon


def unitvec(ra, dec):
    ra = np.radians(np.asarray(ra, float))
    dec = np.radians(np.asarray(dec, float))
    return np.column_stack([np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)])


def chord(deg):
    return 2 * np.sin(np.radians(deg) / 2)


def dec_stats(dec):
    dec = np.asarray(dec, float)
    n = len(dec)
    hist, edges = np.histogram(dec, bins=np.arange(-90, 91, 10))
    return {"n": int(n),
            "frac_north_dec_ge_0": round(float((dec >= 0).mean()), 4) if n else None,
            "frac_south_dec_lt_0": round(float((dec < 0).mean()), 4) if n else None,
            "frac_dec_gt_minus5": round(float((dec > -5).mean()), 4) if n else None,
            "hist_10deg_bins_from_-90": hist.tolist()}


CHUNK = 20000


def stage_csv(df, name):
    """Write a small in-memory list to the work dir as the base file for finish()."""
    work = STATE / "work"
    work.mkdir(parents=True, exist_ok=True)
    path = work / (name + ".base.csv")
    df.to_csv(path, index=False, float_format="%.8g")
    return path


def finish(base_csv, base, meta):
    """From a base CSV, write <base>.csv (with 1-arcmin pair flags) and
    <base>_dedup0.1deg.csv (friends-of-friends at 0.1 deg), streaming the base
    file so only a 5-column slice is ever held in memory."""
    name, dname = base + ".csv", base + "_dedup0.1deg.csv"
    if done(name) and done(dname):
        LOG["outputs"][name] = json.loads((STATE / (name + ".json")).read_text())
        LOG["outputs"][dname] = json.loads((STATE / (dname + ".json")).read_text())
        print(f"  {base}: already finished, skipped")
        return
    pos = pd.read_csv(base_csv, usecols=["source_id", "ra", "dec", "gmag", "distance_pc"])
    n = len(pos)
    xyz = unitvec(pos["ra"], pos["dec"])
    tree = cKDTree(xyz)
    ids = pos["source_id"].values            # int64 for Gaia lists, str otherwise
    pos = pos.drop(columns=["source_id"])
    # 1-arcmin pairs
    pairs = tree.query_pairs(chord(PAIR_ARCMIN / 60.0), output_type="ndarray")
    npair = np.zeros(n, np.int32)
    partners = {}
    for i, j in pairs:
        npair[i] += 1
        npair[j] += 1
        partners.setdefault(i, []).append(str(ids[j]))
        partners.setdefault(j, []).append(str(ids[i]))
    # 0.1-deg friends-of-friends groups
    gp = tree.query_pairs(chord(DEDUP_DEG), output_type="ndarray").astype(np.int32)
    del tree
    if len(gp):
        g = coo_matrix((np.ones(len(gp), np.int8), (gp[:, 0], gp[:, 1])), shape=(n, n))
        ncomp, lab = connected_components(g, directed=False)
        del g
    else:
        ncomp, lab = n, np.arange(n)
    del gp
    gm = pos["gmag"].fillna(99.0).values
    dist = pos["distance_pc"].values
    order = np.lexsort((dist, gm, lab))            # by group, then G, then distance
    first = np.ones(n, bool)
    first[1:] = lab[order][1:] != lab[order][:-1]
    rep_of_group = np.empty(ncomp, np.int64)
    rep_of_group[lab[order][first]] = order[first]
    nmem = np.bincount(lab, minlength=ncomp)
    vs = np.zeros((ncomp, 3))
    np.add.at(vs, lab, xyz)
    vs /= np.linalg.norm(vs, axis=1, keepdims=True)
    ra_mean = np.degrees(np.arctan2(vs[:, 1], vs[:, 0])) % 360
    dec_mean = np.degrees(np.arcsin(np.clip(vs[:, 2], -1, 1)))
    mind = np.full(ncomp, np.inf)
    np.minimum.at(mind, lab, dist)
    members = {}
    for idx in order:                               # group order, brightest first
        if nmem[lab[idx]] > 1:
            members.setdefault(lab[idx], []).append(str(ids[idx]))
    # group ids numbered by representative row position (file order)
    reps_sorted = np.sort(rep_of_group)
    gid_of_rep = {int(r): k for k, r in enumerate(reps_sorted)}
    is_rep = np.zeros(n, bool)
    is_rep[rep_of_group] = True
    rep_dec = pos["dec"].values[is_rep]
    all_dec = pos["dec"].values
    del pos, xyz, vs, ids, order, gm, dist
    # stream the base file -> outputs
    tmp_a, tmp_b = OUT / (name + ".tmp"), OUT / (dname + ".tmp")
    off = 0
    with open(tmp_a, "w") as fa, open(tmp_b, "w") as fb:
        for k, ch in enumerate(pd.read_csv(base_csv, chunksize=CHUNK, dtype={"source_id": str})):
            m = len(ch)
            sl = np.arange(off, off + m)
            ch["n_within_1arcmin"] = npair[sl]
            ch["partners_within_1arcmin"] = [";".join(partners.get(i, [])) for i in sl]
            ch.to_csv(fa, index=False, header=(k == 0), float_format="%.8g")
            sel = is_rep[sl]
            d = ch.loc[sel].drop(columns=["n_within_1arcmin", "partners_within_1arcmin"])
            rows = sl[sel]
            grp = lab[rows]
            d.insert(0, "group_id", [gid_of_rep[int(r)] for r in rows])
            d["ra_mean"] = ra_mean[grp]
            d["dec_mean"] = dec_mean[grp]
            d["n_members"] = nmem[grp]
            d["min_distance_pc"] = mind[grp]
            d["members"] = [";".join(members[gg]) if gg in members else str(i_) for gg, i_ in
                            zip(grp, d["source_id"].values)]
            d.to_csv(fb, index=False, header=(k == 0), float_format="%.8g")
            off += m
    tmp_a.replace(OUT / name)
    tmp_b.replace(OUT / dname)
    info = dict(meta, rows=int(n), sha256=sha256(OUT / name), dec=dec_stats(all_dec),
                n_pairs_within_1arcmin=int(len(pairs)),
                n_targets_with_partner_1arcmin=int((npair > 0).sum()))
    record(name, info)
    record(dname, {"derived_from": name, "rows": int(ncomp), "sha256": sha256(OUT / dname),
                   "dec": dec_stats(rep_dec),
                   "merge": f"friends-of-friends, linking {DEDUP_DEG} deg; representative = brightest "
                            "member (min G; ties and no-G lists by distance); members = ';'-joined ids",
                   "n_groups_multi": int((nmem > 1).sum())})
    print(f"  wrote {name}: {n} rows; {dname}: {ncomp} rows")


def write_small(df, name, meta):
    path = OUT / name
    df.to_csv(path, index=False, float_format="%.8g")
    record(name, dict(meta, rows=int(len(df)), sha256=sha256(path), dec=dec_stats(df["dec"])))
    print(f"  wrote {name}: {len(df)} rows")


def parse_hp2016(pdf_path):
    import pypdf  # available in the lane venv
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    r = pypdf.PdfReader(str(pdf_path))
    text = "\n".join(p.extract_text() for p in r.pages)
    pat = re.compile(
        r"^(?P<name>.+?)(?P<rah>\d{2}) (?P<ram>\d{2}) (?P<ras>\d{2}\.\d{5}) "
        r"(?P<ded>[+-]\d{2}) (?P<dem>\d{2}) (?P<des>\d{2}\.\d{4})(?P<lon>\d{3}\.\d{7}) ?"
        r"(?P<lat>[+-]\d{2}\.\d{7}) ?(?P<pmra>-?\d+\.\d{2}) ?(?P<pmde>-?\d+\.\d{2}) ?"
        r"(?P<plx>\d+\.\d{2}) \(±(?P<eplx>[\d.]+)\)(?P<rest>.*)$")
    # Two table rows print with fewer decimals and spaces between fields; parse
    # them with a looser pattern and split the run-together "pmDE+plx" token so
    # that 1000/plx matches the printed distance column.
    pat2 = re.compile(
        r"^(?P<name>.+?)(?P<rah>\d{2}) (?P<ram>\d{2}) (?P<ras>\d{2}\.\d+) "
        r"(?P<ded>[+-]\d{2}) (?P<dem>\d{2}) (?P<des>\d{2}\.\d+) (?P<lon>\d{3}\.\d+) "
        r"(?P<lat>[+-]\d{2}\.\d+) (?P<pmra>-?\d+\.\d+) (?P<blob>-?\d+\.\d+?\d+\.\d{2}) "
        r"\(±(?P<eplx>[\d.]+)\) ?(?P<dist>\d+\.\d+)\+(?P<rest>.*)$")
    rows = []
    for line in text.splitlines():
        m = pat.match(line.strip())
        if not m:
            m = pat2.match(line.strip())
            if not m:
                continue
            g = m.groupdict()
            dist = float(g["dist"])
            best = None
            for k in range(2, len(g["blob"]) - 3):
                a, b = g["blob"][:k], g["blob"][k:]
                if re.fullmatch(r"-?\d+\.\d+", a) and re.fullmatch(r"\d+\.\d{2}", b) and float(b) > 0:
                    err = abs(1000.0 / float(b) - dist)
                    if best is None or err < best[0]:
                        best = (err, a, b)
            g["pmde"], g["plx"] = best[1], best[2]
        else:
            g = m.groupdict()
        sp = re.search(r"([KG][0-9]?(?:\.[0-9])?V?)(?:\d{2})?\s*$", g["rest"])
        sgn = -1 if g["ded"].startswith("-") else 1
        ra = 15 * (int(g["rah"]) + int(g["ram"]) / 60 + float(g["ras"]) / 3600)
        dec = sgn * (abs(int(g["ded"])) + int(g["dem"]) / 60 + float(g["des"]) / 3600)
        plx = float(g["plx"])
        rows.append({"source_id": g["name"].strip(), "ra": ra, "dec": dec,
                     "distance_pc": 1000.0 / plx, "plx_mas": plx, "e_plx_mas": float(g["eplx"]),
                     "ecl_lon_deg_paper": float(g["lon"]), "ecl_lat_deg_paper": float(g["lat"]),
                     "sptype": sp.group(1) if sp else ""})
    return pd.DataFrame(rows)


COLUMN_DOC = """\
| column | meaning |
|---|---|
| source_id | Gaia EDR3 source_id (GCNS, KF2021); `GaiaDR2_<id>` for KP2020; star name for HP2016 |
| ra, dec | ICRS degrees. Epoch J2016.0 for GCNS/KF2021 (Gaia EDR3), epoch 2000 for KP2020 (TIC), Hipparcos (J1991.25 assumed) for HP2016 |
| distance_pc | GCNS: Dist50*1000 (median of the GCNS distance posterior; catalogue unit is kpc). KF2021/KP2020: the table's `Dist` (1/parallax). HP2016: 1000/plx |
| distance16_pc, distance84_pc | GCNS 16th/84th percentile distance |
| gmag | Gaia G (NaN for KP2020/HP2016, which give Tmag/Vmag or nothing) |
| bp_rp, ruwe, ipd_frac_multi_peak | Gaia photometric colour and astrometric-quality flags, copied as given (not used for cuts) |
| gcns_prob | GCNS `GCNSprob` (probability of good astrometry); cut >= 0.38 |
| wd_prob, wd_candidate_wdprob_gt_0.5 | GCNS white-dwarf probability (the only object-type info GCNS carries), and wd_prob > 0.5 |
| ecl_lat_deg, ecl_lon_deg | J2000 mean-ecliptic coordinates of the listed position (rotation by obliquity 84381.406 arcsec) |
| in_etz_now | KF2021: Start264 <= 0 <= End264 (years from 2016); KP2020/HP2016: True by construction (present-day zone) |
| in_etz_now_or_past | KF2021: Start264 <= 0 (in the ETZ now or within the past 5,000 yr) |
| etz_start_yr_from_2016, etz_end_yr_from_2016, etz_total_yr, when_etz | KF2021 Start264/End264/Total264/When264 (ETZ, half-width 0.264 deg) |
| in_retz_too, retz_*, when_retz | KF2021 restricted-ETZ columns as given |
| n_within_1arcmin, partners_within_1arcmin | number and ids of other targets in the same list within 1 arcmin (likely binaries / co-moving pairs / duplicates) |
| *_dedup0.1deg.csv: group_id, n_members, members, ra_mean, dec_mean, min_distance_pc | friends-of-friends groups linked at 0.1 deg; the row's other columns are the brightest member (min G; ties and no-G lists by distance); members = ';'-joined source_ids; ra_mean/dec_mean = unit-vector mean of members |
"""


def write_provenance():
    L = LOG
    o = L["outputs"]
    lines = ["# Target lists: provenance", "",
             f"Generated by `scripts/build_targets.py` at {L['run_utc']} (UTC). Re-run with "
             "`.venv/bin/python -I scripts/build_targets.py` "
             "(add `--refresh` to re-download raw tables; otherwise the cached files in `raw/` are reused).", "",
             "**Blindness.** Targets only. No IceCube or neutrino data was downloaded, read or cross-matched. "
             "Gaia is used only as a target list (positions, distances); no astrometric analysis.", "",
             "## Sources and queries", ""]
    for d in L["downloads"]:
        lines.append(f"- **{d['table']}** -> `{d['file']}`" + (" (raw file reused from the download below)" if d.get("cached") else ""))
        if d.get("utc"):
            lines.append(f"  - downloaded {d['utc']} UTC, {d.get('bytes')} bytes, sha256 `{d['sha256']}`")
        else:
            lines.append(f"  - sha256 `{d['sha256']}`")
        for url in d.get("urls", [d["url"]] if d.get("url") else []):
            lines.append(f"  - `{url}`")
    lines += ["", "VizieR ASU (`/viz-bin/asu-tsv`) on the CfA mirror (vizier.cfa.harvard.edu) first, CDS "
              "(vizier.cds.unistra.fr) as fallback. GCNS table1c is fetched in recno chunks of 20,000 rows "
              "because one 331k-row request stalled on 2026-12-13.", "",
              "## Cuts and definitions", "",
              f"- GCNS table1c raw rows: {L.get('gcns_rows_raw')}; rows with GCNSprob < 0.38 in table1c: "
              f"{L.get('gcns_rows_gcnsprob_lt_0.38_in_table1c')}; rows without Dist50: {L.get('gcns_rows_missing_dist50')}; "
              f"after `GCNSprob >= 0.38` and Dist50 present: {L.get('gcns_rows_after_prob_cut')}.",
              "- 50 pc sample: `GCNSprob >= 0.38 AND Dist50 <= 0.050 kpc` (Dist50 = median of the GCNS distance "
              f"posterior). For reference, `Plx >= 20 mas` on the same rows gives {L.get('gcns_alt_count_plx_ge_20mas')}.",
              f"- Earth transit zone (geometric): |ecliptic latitude| <= R_sun / 1 AU = {R_SUN_M:.4e} m / {AU_M:.9e} m "
              f"= {ETZ_HALF_RAD:.6e} rad = {ETZ_HALF_DEG:.5f} deg (strict zone from which the whole Earth disc transits "
              "the Sun, ignoring Earth's radius and orbital eccentricity; KF2021 use 0.264 deg). Applied to GCNS "
              "rows with GCNSprob >= 0.38 and Dist50 <= 100 pc, ecliptic = J2000 mean ecliptic (fixed rotation by the IAU 2006 obliquity 84381.406\" about the ICRS x-axis; matches astropy BarycentricMeanEcliptic to <0.03\" (checked on the geometric list)), positions J2016.0.",
              f"- KF2021 table1: {L.get('kf2021_table1_rows_raw')} rows (paper: 2,034). in_etz_now = Start264 <= 0 <= End264: "
              f"{L.get('kf2021_in_etz_now')}; in_etz_now_or_past = Start264 <= 0: {L.get('kf2021_in_etz_now_or_past')} "
              f"(paper: 1,715). When264 counts: {L.get('kf2021_when_counts')}.",
              f"- KF2021 'now' stars that are also in the geometric GCNS list (same EDR3 ids): "
              f"{L.get('overlap_kf2021_now_vs_geometric_ids')} (target-list vs target-list comparison only).",
              "- KP2020 (Kaltenegger & Pepper 2020): VizieR J/MNRAS/499/L111/table1, restricted ETZ stars from the TESS CTL "
              "within 100 pc; positions are TIC J2000.",
              f"- HP2016 (Heller & Pudritz 2016): no machine-readable table exists; Table 1 parsed from the arXiv PDF text "
              f"({L.get('hp2016_rows_parsed')} rows parsed; paper lists 82). Max |ecl lat (recomputed) - ecl lat (paper)| = "
              f"{L.get('hp2016_max_abs_lat_diff_deg')} deg. Most are beyond 100 pc (see within_100pc).",
              f"- Control: GCNSprob >= 0.38, 50 < Dist50 <= 100 pc, |ecl lat| > {ETZ_HALF_DEG:.5f} deg, and not in KF2021 "
              "table1 at any epoch.",
              "- Close pairs: other targets in the same list within 1 arcmin (flag only). De-duplication: friends-of-friends "
              "linking length 0.1 deg (IceCube track resolution is ~0.5-1 deg, so these are one target).",
              "- Row order: KF2021/KP2020 lists by distance; GCNS-derived lists in GCNS catalogue order (streamed); "
              "de-duplicated lists in order of their representative row.",
              f"- HP2016 stars within 100 pc: {L.get('hp2016_within_100pc')}.", "",
              "## Outputs", "",
              "| file | rows | N frac (dec>=0) | S frac | frac dec>-5 | pairs <1' | multi-member groups | sha256 |",
              "|---|---|---|---|---|---|---|---|"]
    for name, i in o.items():
        d = i["dec"]
        lines.append(f"| `{name}` | {i['rows']} | {d['frac_north_dec_ge_0']} | {d['frac_south_dec_lt_0']} | "
                     f"{d['frac_dec_gt_minus5']} | {i.get('n_pairs_within_1arcmin', '')} | {i.get('n_groups_multi', '')} | "
                     f"`{i['sha256']}` |")
    lines += ["", "Cuts per file:", ""]
    for name, i in o.items():
        lines.append(f"- `{name}`: {i.get('cuts', i.get('merge', ''))} Source: {i.get('source', i.get('derived_from', ''))}. "
                     f"Epoch: {i.get('epoch', 'as parent')}." + (f" Note: {i['note']}" if i.get("note") else ""))
    lines += ["", "Declination histograms (10-degree bins from -90 to +90) are in `targets_summary.json`.", "",
              "## Columns", "", COLUMN_DOC]
    (OUT / "PROVENANCE.md").write_text("\n".join(lines) + "\n")
    print("  wrote PROVENANCE.md")


def gcns_stage(kf_ids, force):
    """Stream GCNS table1c in chunks; append rows to three base files."""
    work = STATE / "work"
    work.mkdir(parents=True, exist_ok=True)
    bases = {k: work / f"{k}.base.csv" for k in ("gcns_50pc", "etz_geometric_gcns100pc",
                                                  "control_gcns_50_100pc_nonetz")}
    marker = STATE / "gcns_stage.done"
    if marker.exists() and all(p.exists() for p in bases.values()) and not force:
        print("  GCNS stage already finished, skipped")
        return bases
    path = RAW / "gcns_table1c.tsv"
    header_idx, header = None, None
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f):
            if not line.startswith("#") and line.strip():
                header_idx, header = i, line.rstrip("\n").split("\t")
                break
    cnt = {"gcns_rows_raw": 0, "gcns_rows_missing_dist50": 0, "gcns_rows_gcnsprob_lt_0.38_in_table1c": 0,
           "gcns_rows_after_prob_cut": 0, "gcns_alt_count_plx_ge_20mas": 0}
    tmp = {k: p.with_suffix(".tmp") for k, p in bases.items()}
    fhs = {k: open(p, "w") for k, p in tmp.items()}
    first = {k: True for k in bases}
    reader = pd.read_csv(path, sep="\t", names=header, skiprows=header_idx + 3, chunksize=CHUNK,
                         dtype={"GaiaEDR3": str}, skipinitialspace=True, na_values=[""],
                         keep_default_na=False, skip_blank_lines=True)
    for g in reader:
        g = g[g["GaiaEDR3"].notna() & (g["GaiaEDR3"].str.strip() != "")]
        nm = lambda c: pd.to_numeric(g[c], errors="coerce")
        gc = pd.DataFrame({
            "source_id": pd.to_numeric(g["GaiaEDR3"]).astype("int64").values,
            "ra": nm("RA_ICRS").values, "dec": nm("DE_ICRS").values,
            "distance_pc": (nm("Dist50") * 1000.0).values,        # catalogue Dist50 is in kpc
            "distance16_pc": (nm("Dist16") * 1000.0).values,
            "distance84_pc": (nm("Dist84") * 1000.0).values,
            "plx_mas": nm("Plx").values, "gmag": nm("Gmag").values,
            "bp_rp": (nm("BPmag") - nm("RPmag")).values,
            "ruwe": nm("RUWE").values, "ipd_frac_multi_peak": nm("IPDfmp").values,
            "gcns_prob": nm("GCNSprob").values, "wd_prob": nm("WDprob").values,
        })
        gc["wd_candidate_wdprob_gt_0.5"] = gc["wd_prob"] > 0.5
        gc["ecl_lat_deg"], gc["ecl_lon_deg"] = ecl_lat(gc["ra"], gc["dec"])
        cnt["gcns_rows_raw"] += len(gc)
        cnt["gcns_rows_missing_dist50"] += int(gc["distance_pc"].isna().sum())
        cnt["gcns_rows_gcnsprob_lt_0.38_in_table1c"] += int((gc["gcns_prob"] < 0.38).sum())
        good = gc[(gc["gcns_prob"] >= 0.38) & gc["distance_pc"].notna()]
        cnt["gcns_rows_after_prob_cut"] += len(good)
        cnt["gcns_alt_count_plx_ge_20mas"] += int((good["plx_mas"] >= 20.0).sum())
        absb = np.abs(good["ecl_lat_deg"])
        parts = {
            "gcns_50pc": good[good["distance_pc"] <= 50.0],
            "etz_geometric_gcns100pc": good[(good["distance_pc"] <= 100.0) & (absb <= ETZ_HALF_DEG)],
            "control_gcns_50_100pc_nonetz": good[(good["distance_pc"] > 50.0) & (good["distance_pc"] <= 100.0)
                                                 & (absb > ETZ_HALF_DEG) & (~good["source_id"].isin(kf_ids))],
        }
        for k, d in parts.items():
            d.to_csv(fhs[k], index=False, header=first[k], float_format="%.8g")
            first[k] = False
        print(f"  GCNS rows streamed: {cnt['gcns_rows_raw']}")
    for k in bases:
        fhs[k].close()
        tmp[k].replace(bases[k])
    LOG.update(cnt)
    save_counts()
    marker.write_text(LOG["run_utc"])
    return bases


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="re-download raw tables")
    ap.add_argument("--force", action="store_true", help="rebuild finished outputs")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    RAW.mkdir(parents=True, exist_ok=True)
    load_state()
    if args.force:
        for f in STATE.glob("*.json"):
            if f.name != "counts.json":
                f.unlink()   # state records only; outputs are overwritten in place

    # ---------------- downloads ----------------
    print("downloading / reusing raw tables")
    vizier_asu(GCNS_TABLE, GCNS_COLS, RAW / "gcns_table1c.tsv", args.refresh, chunk=20000)
    vizier_asu(KF_TABLE1, KF_COLS1, RAW / "kf2021_table1.tsv", args.refresh)
    vizier_asu(KF_TABLE2, KF_COLS2, RAW / "kf2021_table2.tsv", args.refresh)
    vizier_asu(KP_TABLE, KP_COLS, RAW / "kp2020_table1.tsv", args.refresh)
    hp_pdf = RAW / "heller_pudritz2016_arXiv1603.00776.pdf"
    hp_meta = hp_pdf.with_name(hp_pdf.name + ".meta.json")
    if not hp_pdf.exists() or args.refresh:
        fetch(HP_URL, hp_pdf, timeout=120)
        rec = {"table": "Heller & Pudritz 2016 Table 1 (PDF)", "urls": [HP_URL],
               "file": str(hp_pdf.relative_to(ROOT)), "bytes": hp_pdf.stat().st_size, "sha256": sha256(hp_pdf),
               "utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        hp_meta.write_text(json.dumps(rec, indent=1))
    else:
        rec = json.loads(hp_meta.read_text()) if hp_meta.exists() else {"table": "Heller & Pudritz 2016 Table 1 (PDF)"}
        rec.update({"cached": True, "file": str(hp_pdf.relative_to(ROOT)), "sha256": sha256(hp_pdf)})
    LOG["downloads"].append(rec)

    # ---------------- Kaltenegger & Faherty 2021 (small) ----------------
    print("KF2021")
    k = read_asu_tsv(RAW / "kf2021_table1.tsv")
    LOG["kf2021_table1_rows_raw"] = int(len(k))
    start, end = num(k["Start264"]), num(k["End264"])
    kf = pd.DataFrame({
        "source_id": pd.to_numeric(k["GaiaEDR3"]).astype("int64"), "ra": num(k["RA_ICRS"]),
        "dec": num(k["DE_ICRS"]), "distance_pc": num(k["Dist"]), "plx_mas": num(k["Plx"]),
        "gmag": num(k["Gmag"]),
        "etz_start_yr_from_2016": start, "etz_end_yr_from_2016": end,
        "etz_total_yr": num(k["Total264"]), "when_etz": k["When264"],
        "in_etz_now": (start <= 0) & (end >= 0),
        "in_etz_now_or_past": start <= 0,
        "in_retz_too": k["Both-ETZ?"], "retz_start_yr": num(k["Start162"]),
        "retz_end_yr": num(k["End162"]), "when_retz": k["When132"],
        "teff_K": num(k["Teff"]), "sptype_cmd": k["SpType"],
    })
    kf["ecl_lat_deg"], _ = ecl_lat(kf["ra"], kf["dec"])
    LOG["kf2021_in_etz_now"] = int(kf["in_etz_now"].sum())
    LOG["kf2021_in_etz_now_or_past"] = int(kf["in_etz_now_or_past"].sum())
    LOG["kf2021_when_counts"] = kf["when_etz"].value_counts().to_dict()
    kf = kf.sort_values("distance_pc")
    kf_ids = set(kf["source_id"])
    kf_now_ids = set(kf.loc[kf["in_etz_now"], "source_id"])
    finish(stage_csv(kf, "etz_kf2021"), "etz_kf2021", {
        "source": "Kaltenegger & Faherty 2021, Nature 594, 505; VizieR J/other/Nat/594.505/table1",
        "cuts": "none (all rows); in_etz_now = Start264<=0<=End264 (years from 2016); "
                "in_etz_now_or_past = Start264<=0",
        "epoch": "J2016.0 (Gaia EDR3); distance = 1/parallax as given"})
    finish(stage_csv(kf[kf["in_etz_now"]], "etz_kf2021_now"), "etz_kf2021_now", {
        "source": "subset of etz_kf2021.csv", "cuts": "in_etz_now", "epoch": "J2016.0"})
    k2 = read_asu_tsv(RAW / "kf2021_table2.tsv")
    s2, e2 = num(k2["Start264"]), num(k2["End264"])
    kf2 = pd.DataFrame({"source_id": pd.to_numeric(k2["GaiaEDR3"]).astype("int64"), "name": k2["Name"],
                        "ra": num(k2["RA_ICRS"]), "dec": num(k2["DE_ICRS"]), "distance_pc": num(k2["Dist"]),
                        "etz_start_yr_from_2016": s2, "etz_end_yr_from_2016": e2,
                        "in_etz_now": (s2 <= 0) & (e2 >= 0), "in_etz_now_or_past": s2 <= 0})
    write_small(kf2, "etz_kf2021_exoplanet_hosts.csv", {
        "source": "VizieR J/other/Nat/594.505/table2 (exoplanet hosts)", "epoch": "J2016.0",
        "note": "VizieR column labels in table2 are shifted vs content for some photometry columns; "
                "only id/position/distance/ETZ timing used"})
    del k, k2, kf, kf2
    save_counts()

    # ---------------- Kaltenegger & Pepper 2020 (small) ----------------
    print("KP2020")
    p = read_asu_tsv(RAW / "kp2020_table1.tsv")
    kp = pd.DataFrame({"source_id": "GaiaDR2_" + p["GaiaDR2"], "tic": p["TIC"],
                       "ra": num(p["RAJ2000"]), "dec": num(p["DEJ2000"]),
                       "distance_pc": num(p["Dist"]), "ecl_lat_deg": num(p["ELAT"]),
                       "teff_K": num(p["Teff"]), "tmag": num(p["Tmag"]), "gmag": np.nan,
                       "vmag": num(p["Vmag"]), "in_etz_now": True}).sort_values("distance_pc")
    finish(stage_csv(kp, "etz_kp2020"), "etz_kp2020", {
        "source": "Kaltenegger & Pepper 2020, MNRAS 499, L111; VizieR J/MNRAS/499/L111/table1 "
                  "(restricted ETZ stars from TESS CTL, <=100 pc)",
        "epoch": "TIC RA/Dec (J2000 equinox, epoch 2000); source_id = Gaia DR2 id (prefixed)",
        "note": "gmag not in table (Tmag/Vmag given); de-dup representative chosen by distance"})
    del p, kp

    # ---------------- Heller & Pudritz 2016 (small) ----------------
    print("HP2016")
    hp = parse_hp2016(hp_pdf)
    hp["within_100pc"] = hp["distance_pc"] <= 100.0
    hp["gmag"] = np.nan
    hp["in_etz_now"] = True
    LOG["hp2016_rows_parsed"] = int(len(hp))
    hp["ecl_lat_deg_recomputed"], _ = ecl_lat(hp["ra"], hp["dec"])
    LOG["hp2016_max_abs_lat_diff_deg"] = float(np.max(np.abs(hp["ecl_lat_deg_recomputed"]
                                                             - hp["ecl_lat_deg_paper"])))
    LOG["hp2016_within_100pc"] = int(hp["within_100pc"].sum())
    finish(stage_csv(hp, "etz_hp2016"), "etz_hp2016", {
        "source": "Heller & Pudritz 2016, Astrobiology 16, 259, Table 1, parsed from arXiv:1603.00776 PDF text "
                  "(no machine-readable table exists)",
        "epoch": "Hipparcos positions as printed in the paper (ICRS; Hipparcos epoch J1991.25 assumed, not stated "
                 "per row); distance = 1000/plx",
        "note": "82 K/G dwarfs in the restricted ETZ within 1 kpc; source_id = star name"})
    del hp
    save_counts()

    # ---------------- GCNS (streamed) ----------------
    print("GCNS")
    bases = gcns_stage(kf_ids, args.force)
    finish(bases["gcns_50pc"], "gcns_50pc", {
        "source": "GCNS table1c (J/A+A/649/A6/table1c)",
        "cuts": "GCNSprob >= 0.38 AND Dist50*1000 <= 50 pc (Dist50 = median of distance posterior, kpc)",
        "epoch": "ra/dec ICRS at epoch J2016.0 as given (Gaia EDR3)"})
    finish(bases["etz_geometric_gcns100pc"], "etz_geometric_gcns100pc", {
        "source": "GCNS table1c",
        "cuts": f"GCNSprob >= 0.38 AND Dist50 <= 100 pc AND |ecliptic latitude| <= {ETZ_HALF_DEG:.5f} deg "
                f"(= R_sun/1 AU = {ETZ_HALF_RAD:.6e} rad; J2000 mean ecliptic, positions at J2016.0)",
        "epoch": "J2016.0"})
    geo_ids = set(pd.read_csv(bases["etz_geometric_gcns100pc"], usecols=["source_id"])["source_id"])
    LOG["overlap_kf2021_now_vs_geometric_ids"] = int(len(kf_now_ids & geo_ids))
    save_counts()
    finish(bases["control_gcns_50_100pc_nonetz"], "control_gcns_50_100pc_nonetz", {
        "source": "GCNS table1c",
        "cuts": f"GCNSprob >= 0.38 AND 50 < Dist50(pc) <= 100 AND |ecl lat| > {ETZ_HALF_DEG:.5f} deg "
                "AND not in KF2021 table1 (any epoch)",
        "epoch": "J2016.0"})

    LOG["etz_half_width"] = {"formula": "R_sun / 1 AU (radians)", "R_sun_m": R_SUN_M, "AU_m": AU_M,
                             "rad": ETZ_HALF_RAD, "deg": ETZ_HALF_DEG}
    order = ["gcns_50pc", "etz_geometric_gcns100pc", "etz_kf2021", "etz_kf2021_now", "etz_kp2020",
             "etz_hp2016", "control_gcns_50_100pc_nonetz"]
    ordered = {}
    for b in order:
        for nm in (b + ".csv", b + "_dedup0.1deg.csv"):
            ordered[nm] = LOG["outputs"][nm]
        if b == "etz_kf2021_now":
            ordered["etz_kf2021_exoplanet_hosts.csv"] = LOG["outputs"]["etz_kf2021_exoplanet_hosts.csv"]
    LOG["outputs"] = ordered
    with open(OUT / "targets_summary.json", "w") as f:
        json.dump(LOG, f, indent=1, default=str)
    write_provenance()
    print(json.dumps({k: v for k, v in LOG.items() if k not in ("outputs", "downloads")}, indent=1,
                     default=str))


if __name__ == "__main__":
    main()
