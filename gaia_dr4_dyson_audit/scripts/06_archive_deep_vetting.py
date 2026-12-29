#!/usr/bin/env python3
"""Archive DES DR2, VHS DR5, and Herschel/PACS 70um cross-matches within 12"
for all dual-band hard-veto survivors (plus Hephaistos D, E, F and Fresh_172)
into raw_sources/deep_vetting_des_vhs_herschel.json for 100% reproducibility.
"""
import json
import time
from pathlib import Path
import importlib.util
import pandas as pd
import requests

spec = importlib.util.spec_from_file_location(
    "vmod", Path(__file__).resolve().parent / "05_uniform_vizier_and_control.py"
)
vmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vmod)
parse_vizier_strict = vmod.parse_vizier_strict

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_sources"
RES = ROOT / "results"
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

DEEP_SOURCES = "II/371/des_dr2,II/367/vhs_dr5,VIII/106/hppsc070"

def main():
    pub = pd.read_csv(RES / "audit_published_63.csv")
    fr = pd.read_csv(RES / "audit_fresh_150pc.csv")
    targets = pd.concat([
        pub[pub["label"].isin(["Hephaistos_D", "Hephaistos_E", "Hephaistos_F", "Contardo_50"])][["label", "dr3_source_id", "ra", "dec"]],
        fr[(fr["survives_hard"]) & (fr["w4snr"] >= 3.5)][["label", "dr3_source_id", "ra", "dec"]],
        fr[fr["label"] == "Fresh_172"][["label", "dr3_source_id", "ra", "dec"]],
    ], ignore_index=True).drop_duplicates("dr3_source_id")

    out = {}
    for lbl, sid, ra, dec in zip(targets["label"], targets["dr3_source_id"], targets["ra"], targets["dec"]):
        coord = f"{float(ra):.6f} {float(dec):+.6f}"
        for attempt in range(3):
            r = requests.get(VIZ, params={
                "-source": DEEP_SOURCES, "-c": coord, "-c.rs": "12", "-out.max": "10", "-out.add": "_r"
            }, timeout=30)
            if r.status_code == 200 and "#INFO" in r.text:
                parsed = parse_vizier_strict(r.text)
                out[lbl] = {"dr3_source_id": int(sid), "ra": float(ra), "dec": float(dec), "query_ok": True, "tables": parsed}
                print(f"  {lbl:14s}: " + (", ".join(f"{k.split('/')[-1]}={len(v)}" for k,v in parsed.items()) or "none"), flush=True)
                break
            time.sleep(1.5)
    (RAW / "deep_vetting_des_vhs_herschel.json").write_text(json.dumps(out, indent=2))
    print(f"Archived deep DES/VHS/Herschel vetting for {len(out)} targets.")

if __name__ == "__main__":
    main()
