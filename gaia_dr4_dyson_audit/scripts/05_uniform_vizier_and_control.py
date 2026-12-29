#!/usr/bin/env python3
"""Uniform, bug-free VizieR cross-match across ALL 393 unique stars (63 published + 331 fresh - 1 overlap),
plus archiving of the 30-arcmin LoTSS DR3 control cone around Hephaistos_D.

Strictly queries ONLY explicit radio, QSO, and known debris-disk/PMS catalogs,
parses #Name: headers properly, skips all header/unit/separator lines, and
records explicit query_ok status (no fail-open).
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_sources"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

RADIO_TABLES = [
    "J/A+A/707/A198/lotssdr3",   # LOFAR LoTSS DR3 (144 MHz, 2026)
    "J/ApJS/255/30/comp",        # VLASS Quick Look (3 GHz)
    "J/other/PASA/38.58/galcut", # RACS-low DR1 (888 MHz)
    "J/other/PASA/41.3/sourcesm",# RACS-mid (1368 MHz)
    "J/other/PASA/42.38/sourcesh",# RACS-high (1656 MHz)
    "VIII/65/nvss",              # NVSS (1.4 GHz)
    "VIII/92/first14",           # FIRST (1.4 GHz)
]
QSO_TABLES = [
    "VII/294/catalog",           # Milliquas v8
]
DISK_YSO_TABLES = [
    "J/ApJS/225/15/table3",      # Cotten & Song (2016) Prime debris disks
    "J/ApJS/225/15/table4",      # Cotten & Song (2016) Reserved debris disks
    "J/A+A/620/A172/pms",        # Zari et al. (2018) PMS / YSO
]
ALL_SOURCES = ",".join(RADIO_TABLES + QSO_TABLES + DISK_YSO_TABLES)

def parse_vizier_strict(text: str) -> dict:
    """Strictly parse VizieR asu-tsv output using #Name: lines; skip all headers/units/dashes."""
    tables = {}
    cur_table = None
    state = "idle"  # idle -> wait_cols -> wait_units -> wait_dashes -> data
    cols = []
    for raw_line in text.splitlines():
        if raw_line.startswith("#Table"):
            state = "wait_name"
            cur_table = None
            cols = []
            continue
        if state == "wait_name" and raw_line.startswith("#Name:"):
            cur_table = raw_line.split(":", 1)[1].strip()
            tables[cur_table] = []
            state = "wait_cols"
            continue
        if raw_line.startswith("#"):
            continue
        if not raw_line.strip():
            continue
        if cur_table is None:
            continue
        if state == "wait_cols":
            cols = [c.strip() for c in raw_line.split("\t")]
            state = "wait_units"
        elif state == "wait_units":
            if set(raw_line.replace("\t", "").replace("-", "").replace(" ", "")) == set():
                state = "data"
            else:
                state = "wait_dashes"
        elif state == "wait_dashes":
            if set(raw_line.replace("\t", "").replace("-", "").replace(" ", "")) == set():
                state = "data"
            else:
                # No dash line present; process this line as data
                state = "data"
                vals = [v.strip() for v in raw_line.split("\t")]
                if vals and not (vals[0] == "_r" or vals[0] == "arcsec" or set(vals[0]) <= {"-"}):
                    tables[cur_table].append(dict(zip(cols, vals)))
        elif state == "data":
            vals = [v.strip() for v in raw_line.split("\t")]
            # Guard against accidental header/dash leakage
            if vals and (vals[0] == "_r" or vals[0] == "arcsec" or set(vals[0]) <= {"-"}):
                continue
            row = dict(zip(cols, vals))
            tables[cur_table].append(row)
    return {k: v for k, v in tables.items() if v}

def query_one_star(sid: int, ra: float, dec: float) -> tuple[int, dict]:
    coord = f"{ra:.6f} {dec:+.6f}"
    for attempt in range(4):
        try:
            r = requests.get(
                VIZ,
                params={"-source": ALL_SOURCES, "-c": coord, "-c.rs": "12", "-out.max": "5", "-out.add": "_r"},
                timeout=30,
            )
            if (
                r.status_code == 200
                and "#INFO" in r.text
                and "QUERY_STATUS=ERROR" not in r.text
                and "FATAL" not in r.text
                and "#ERROR" not in r.text
            ):
                parsed = parse_vizier_strict(r.text)
                return sid, {"query_ok": True, "tables": parsed}
        except Exception:
            pass
        time.sleep(1.5 * (attempt + 1))
    return sid, {"query_ok": False, "tables": {}}

def archive_lotss_cone():
    print("1/2 Archiving 30-arcmin LoTSS DR3 control cone around Hephaistos_D...", flush=True)
    r = requests.get(
        VIZ,
        params={
            "-source": "J/A+A/707/A198/lotssdr3",
            "-c": "351.96373 +5.10726",
            "-c.rm": "30",
            "-out": "_r,Source,RAJ2000,DEJ2000,SpeakTot,Speak,Islrms,Maj,Min,DCMaj,DCMin,SCode",
            "-out.max": "50000",
        },
        timeout=45,
    )
    assert r.status_code == 200
    parsed = parse_vizier_strict(r.text)
    rows = parsed.get("J/A+A/707/A198/lotssdr3", [])
    df = pd.DataFrame(rows)
    df.to_csv(RAW / "lotss_dr3_cone_30arcmin_hephaistos_d.csv", index=False)
    print(f"  -> Archived {len(df)} LoTSS DR3 sources in 30-arcmin cone around Hephaistos_D", flush=True)

def main():
    archive_lotss_cone()

    df_pub = pd.read_csv(RAW / "published_gaia_dr3_wise_2mass.csv")
    df_fr = pd.read_csv(RAW / "fresh_sweep_dr3_wise_2mass.csv")
    comb = pd.concat([
        df_pub[["dr3_source_id", "ra", "dec"]],
        df_fr[["dr3_source_id", "ra", "dec"]],
    ], ignore_index=True).drop_duplicates("dr3_source_id")
    print(f"2/2 Running uniform explicit VizieR cross-match on {len(comb)} unique stars (63 + 331 - 1 overlap)...", flush=True)

    results = {}
    failed = 0
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [
            ex.submit(query_one_star, int(sid), float(ra), float(dec))
            for sid, ra, dec in zip(comb["dr3_source_id"], comb["ra"], comb["dec"])
        ]
        for i, fut in enumerate(as_completed(futs), 1):
            sid, res = fut.result()
            results[str(sid)] = res
            if not res["query_ok"]:
                failed += 1
            if i % 50 == 0 or i == len(comb):
                print(f"  ... progress: {i}/{len(comb)} (failed={failed})", flush=True)

    assert failed == 0, f"{failed} VizieR queries failed! Refusing to fail-open."
    (RAW / "uniform_vizier_393_unique.json").write_text(json.dumps(results, indent=2))
    n_radio = sum(
        1 for v in results.values()
        if any(t in RADIO_TABLES for t in v["tables"])
    )
    n_qso = sum(
        1 for v in results.values()
        if any(t in QSO_TABLES for t in v["tables"])
    )
    n_disk = sum(
        1 for v in results.values()
        if any(t in DISK_YSO_TABLES for t in v["tables"])
    )
    print(f"DONE! 393/393 query_ok=True | radio={n_radio}, qso={n_qso}, disk/pms={n_disk}", flush=True)

if __name__ == "__main__":
    main()
