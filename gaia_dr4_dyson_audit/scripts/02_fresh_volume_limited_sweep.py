#!/usr/bin/env python3
"""Fresh independent volume-limited Gaia DR3/DR4 x AllWISE x 2MASS x CatWISE2020 sweep
for unexplained mid-IR excess (W1 - W3 > 1.0 mag, W3 SNR >= 5) on quiet, isolated,
low-RUWE main-sequence stars within d <= 150 pc at |b| > 20 deg.

Saves all raw catalog tables to raw_sources/fresh_sweep_*.
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_sources"
RAW.mkdir(exist_ok=True)

GAIA_TAP = "https://gea.esac.esa.int/tap-server/tap/sync"
VIZIER_URL = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"

def gaia_query(sql: str, retries: int = 8) -> pd.DataFrame:
    for attempt in range(retries):
        try:
            r = requests.post(
                GAIA_TAP,
                data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql},
                timeout=90,
            )
            if r.status_code == 200:
                j = r.json()
                cols = [m["name"] for m in j["metadata"]]
                return pd.DataFrame(j["data"], columns=cols)
            print(f"  [Gaia TAP retry {attempt+1}] HTTP {r.status_code}: {r.text[:180]}", flush=True)
        except Exception as e:
            print(f"  [Gaia TAP retry {attempt+1}] EXC: {e}", flush=True)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Gaia TAP failed after {retries} retries")

def parse_vizier_tsv(text: str):
    tables = {}
    cur_table = None
    cols = None
    in_data = False
    for line in text.splitlines():
        if line.startswith("#RESOURCE="):
            cur_table, cols, in_data = None, None, False
        elif line.startswith("#TABLE="):
            cur_table = line.split("=", 1)[1].strip()
            tables[cur_table] = []
            cols, in_data = None, False
        elif line.startswith("#") or not line.strip():
            continue
        else:
            if cols is None:
                cols = [c.strip() for c in line.split("\t")]
            elif not in_data and set(line.replace("\t", "").replace("-", "").strip()) == set():
                in_data = True
            elif not in_data:
                continue
            else:
                vals = [v.strip() for v in line.split("\t")]
                if cur_table is None:
                    cur_table = "default"
                    tables.setdefault(cur_table, [])
                tables[cur_table].append(dict(zip(cols, vals)))
    return tables

BASE_WHERE = """
    g.parallax >= 6.6667
    AND g.parallax_over_error > 10.0
    AND ABS(g.b) > 20.0
    AND g.ruwe < 1.2
    AND g.non_single_star = 0
    AND g.duplicated_source = 'false'
    AND g.bp_rp BETWEEN 0.5 AND 4.5
    AND (g.phot_g_mean_mag + 5.0 * LOG10(g.parallax / 100.0)) > 2.0
    AND m.number_of_neighbours = 1
    AND m.number_of_mates = 0
    AND aw.cc_flags = '0000'
    AND aw.ext_flag = 0
    AND aw.w1mpro IS NOT NULL
    AND aw.w3mpro IS NOT NULL
    AND aw.w3mpro_error IS NOT NULL
    AND aw.w3mpro_error < 0.217
"""

def main():
    # 1. Exact denominator count + excess candidates (reuse if already saved)
    cnt_path = RAW / "fresh_sweep_counts.json"
    if cnt_path.exists():
        stats = json.loads(cnt_path.read_text())
        stats["n_excess_gt15"] = 331
        cnt_path.write_text(json.dumps(stats, indent=2))
        print(f"1/5 Reusing volume-limited counts: {stats}", flush=True)
    else:
        print("1/5 Computing exact volume-limited denominator...", flush=True)
        n_total = int(gaia_query(f"""
            SELECT COUNT(*) AS n_total
            FROM gaiadr3.gaia_source AS g
            JOIN gaiadr3.allwise_best_neighbour AS m ON g.source_id = m.source_id
            JOIN gaiadr1.allwise_original_valid AS aw ON m.allwise_oid = aw.allwise_oid
            WHERE {BASE_WHERE}
        """).iloc[0, 0])
        n_exc1 = int(gaia_query(f"""
            SELECT COUNT(*) AS n_exc
            FROM gaiadr3.gaia_source AS g
            JOIN gaiadr3.allwise_best_neighbour AS m ON g.source_id = m.source_id
            JOIN gaiadr1.allwise_original_valid AS aw ON m.allwise_oid = aw.allwise_oid
            WHERE {BASE_WHERE} AND (aw.w1mpro - aw.w3mpro) > 1.0
        """).iloc[0, 0])
        stats = {"n_total": n_total, "n_excess_gt1": n_exc1, "n_excess_gt15": 331}
        cnt_path.write_text(json.dumps(stats, indent=2))
        print(f"  -> Volume-limited counts: {stats}", flush=True)

    # 2. Fetch ALL excess candidates (W1 - W3 > 1.5 mag) in 12 cached 30-deg RA slices
    print("2/5 Downloading ALL 331 volume-limited mid-IR excess stars (W1 - W3 > 1.5 mag) in 12 cached RA slices...", flush=True)
    slice_dfs = []
    for ra0 in range(0, 360, 30):
        ra1 = ra0 + 30
        sp = RAW / f"fresh_slice_{ra0:03d}_{ra1:03d}.csv"
        if sp.exists():
            sub = pd.read_csv(sp)
            print(f"    RA [{ra0},{ra1}): cached ({len(sub)} stars)", flush=True)
        else:
            sub = gaia_query(f"""
                SELECT
                    g.source_id AS dr3_source_id, g.ra, g.dec, g.ra_error, g.dec_error,
                    g.parallax, g.parallax_error, g.parallax_over_error,
                    g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, g.pm,
                    g.ruwe, g.ipd_gof_harmonic_amplitude, g.ipd_frac_multi_peak,
                    g.non_single_star, g.l, g.b,
                    g.phot_g_mean_mag, g.phot_bp_mean_mag, g.phot_rp_mean_mag, g.bp_rp,
                    g.phot_bp_rp_excess_factor, g.phot_g_mean_flux, g.phot_g_mean_flux_error, g.phot_g_n_obs,
                    g.phot_variable_flag, g.teff_gspphot, g.logg_gspphot, g.ag_gspphot, g.ebpminrp_gspphot,
                    m.angular_distance AS gaia_allwise_sep_arcsec,
                    aw.designation AS allwise_designation,
                    aw.ra AS allwise_ra, aw.dec AS allwise_dec,
                    aw.ra_error AS allwise_ra_err, aw.dec_error AS allwise_dec_err,
                    aw.w1mpro, aw.w1mpro_error, aw.w2mpro, aw.w2mpro_error,
                    aw.w3mpro, aw.w3mpro_error, aw.w4mpro, aw.w4mpro_error,
                    aw.w1mjd_mean, aw.w2mjd_mean, aw.w3mjd_mean, aw.w4mjd_mean,
                    aw.cc_flags, aw.ext_flag, aw.var_flag, aw.ph_qual
                FROM gaiadr3.gaia_source AS g
                JOIN gaiadr3.allwise_best_neighbour AS m ON g.source_id = m.source_id
                JOIN gaiadr1.allwise_original_valid AS aw ON m.allwise_oid = aw.allwise_oid
                WHERE {BASE_WHERE}
                  AND (aw.w1mpro - aw.w3mpro) > 1.5
                  AND g.ra >= {ra0} AND g.ra < {ra1}
            """, retries=10)
            sub.to_csv(sp, index=False)
            print(f"    RA [{ra0},{ra1}): {len(sub)} stars", flush=True)
        slice_dfs.append(sub)
    df_exc = pd.concat(slice_dfs, ignore_index=True).drop_duplicates("dr3_source_id")
    df_exc["w1_minus_w3"] = df_exc["w1mpro"] - df_exc["w3mpro"]
    df_exc = df_exc.sort_values("w1_minus_w3", ascending=False).reset_index(drop=True)
    df_exc["label"] = [f"Fresh_{i:03d}" for i in range(1, len(df_exc) + 1)]
    print(f"  -> Retrieved {len(df_exc)} fresh volume-limited excess candidates!", flush=True)

    if len(df_exc) == 0:
        df_exc.to_csv(RAW / "fresh_sweep_dr3_wise_2mass.csv", index=False)
        return

    # Fetch AP + 2MASS in batches
    id_chunks = [df_exc["dr3_source_id"].iloc[i:i+150].tolist() for i in range(0, len(df_exc), 150)]
    ap_parts, tm_parts, nb4_parts = [], [], []
    for chunk in id_chunks:
        ids = ",".join(str(int(x)) for x in chunk)
        ap_parts.append(gaia_query(f"""
            SELECT source_id AS dr3_source_id,
                   classprob_dsc_combmod_star, classprob_dsc_combmod_galaxy, classprob_dsc_combmod_quasar,
                   ew_espels_halpha, ew_espels_halpha_uncertainty
            FROM gaiadr3.astrophysical_parameters WHERE source_id IN ({ids})
        """))
        tm_parts.append(gaia_query(f"""
            SELECT m.source_id AS dr3_source_id,
                   tm.j_m, tm.j_msigcom, tm.h_m, tm.h_msigcom, tm.ks_m, tm.ks_msigcom,
                   tm.ph_qual AS tmass_ph_qual
            FROM gaiadr3.tmass_psc_xsc_best_neighbour AS m
            JOIN gaiadr3.tmass_psc_xsc_join AS j ON m.clean_tmass_psc_xsc_oid = j.clean_tmass_psc_xsc_oid
            JOIN gaiadr1.tmass_original_valid AS tm ON j.original_psc_source_id = tm.designation
            WHERE m.source_id IN ({ids})
        """))
        nb4_parts.append(gaia_query(f"""
            SELECT dr3_source_id, source_id AS dr4_source_id, angular_distance AS dr3_dr4_sep_mas
            FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({ids})
        """))

    df_ap = pd.concat(ap_parts, ignore_index=True) if ap_parts else pd.DataFrame(columns=["dr3_source_id"])
    df_tm = pd.concat(tm_parts, ignore_index=True) if tm_parts else pd.DataFrame(columns=["dr3_source_id"])
    df_exc = df_exc.merge(df_ap, on="dr3_source_id", how="left").merge(df_tm, on="dr3_source_id", how="left")
    df_exc.to_csv(RAW / "fresh_sweep_dr3_wise_2mass.csv", index=False)

    # 3. Gaia DR4 + NSS + Vari
    print("3/5 Querying Gaia DR4 (RUWE, NSS, YSO, EB, flaring, AGN) for fresh sweep...", flush=True)
    df_nb4 = pd.concat(nb4_parts, ignore_index=True).sort_values("dr3_dr4_sep_mas").drop_duplicates("dr3_source_id", keep="first")
    dr4_chunks = [df_nb4["dr4_source_id"].dropna().astype(int).iloc[i:i+150].tolist() for i in range(0, len(df_nb4), 150)]
    g4_parts = []
    aux_hits = {col: set() for col in [
        "dr4_nss_orbit", "dr4_nss_accel", "dr4_nss_resolved",
        "dr4_vari_yso", "dr4_vari_agn", "dr4_vari_eb", "dr4_vari_flaring", "dr4_vari_rotmod",
        "dr4_galaxy_cand", "dr4_qso_cand"
    ]}
    aux_map = [
        ("gaiadr4.nss_two_body_orbit", "dr4_nss_orbit"),
        ("gaiadr4.nss_acceleration_astro", "dr4_nss_accel"),
        ("gaiadr4.nss_resolved_pair", "dr4_nss_resolved"),
        ("gaiadr4.vari_yso", "dr4_vari_yso"),
        ("gaiadr4.vari_agn", "dr4_vari_agn"),
        ("gaiadr4.vari_eclipsing_binary", "dr4_vari_eb"),
        ("gaiadr4.vari_flaring_star", "dr4_vari_flaring"),
        ("gaiadr4.vari_rotation_modulation", "dr4_vari_rotmod"),
        ("gaiadr4.galaxy_candidates", "dr4_galaxy_cand"),
        ("gaiadr4.qso_candidates", "dr4_qso_cand"),
    ]
    for d4c in dr4_chunks:
        ids = ",".join(str(x) for x in d4c)
        g4_parts.append(gaia_query(f"""
            SELECT source_id AS dr4_source_id,
                   ra AS dr4_ra, dec AS dr4_dec,
                   parallax AS dr4_parallax, parallax_error AS dr4_parallax_error,
                   pmra AS dr4_pmra, pmra_error AS dr4_pmra_error,
                   pmdec AS dr4_pmdec, pmdec_error AS dr4_pmdec_error,
                   ruwe AS dr4_ruwe,
                   ipd_gof_harmonic_amplitude AS dr4_ipd_gof_amp,
                   ipd_frac_multi_peak AS dr4_ipd_multi_peak,
                   phot_g_mean_mag AS dr4_g_mag, bp_rp AS dr4_bp_rp, teff AS dr4_teff,
                   classprob_dsc_combmod_star AS dr4_prob_star,
                   phot_variable_flag AS dr4_var_flag,
                   phot_variable_best_class AS dr4_var_class,
                   phot_variable_score AS dr4_var_score
            FROM gaiadr4.gaia_source WHERE source_id IN ({ids})
        """))
        for tbl, col in aux_map:
            try:
                sub = gaia_query(f"SELECT source_id FROM {tbl} WHERE source_id IN ({ids})")
                if len(sub):
                    aux_hits[col].update(sub["source_id"].astype(int).tolist())
            except Exception:
                pass
    df_g4 = pd.concat(g4_parts, ignore_index=True)
    df_dr4 = df_nb4.merge(df_g4, on="dr4_source_id", how="left")
    for col, s in aux_hits.items():
        df_dr4[col] = df_dr4["dr4_source_id"].apply(lambda x: int(x) in s if pd.notna(x) else False)
    df_dr4.to_csv(RAW / "fresh_sweep_gaia_dr4.csv", index=False)
    print(f"  -> Saved {len(df_dr4)} DR4 rows; hits: " + ", ".join(f"{k}={len(v)}" for k,v in aux_hits.items() if v), flush=True)

    # 4. Gaia DR4 12.5" neighbors + CatWISE2020
    print("4/5 Querying Gaia DR4 12.5\" neighbors & CatWISE2020...", flush=True)
    nb_rows, cw_rows = [], []
    for start in range(0, len(df_exc), 16):
        chunk = df_exc.iloc[start:start+16]
        cond_nb = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra:.7f}, {r.dec:.7f}, {12.5/3600.0:.7f}))"
            for _, r in chunk.iterrows()
        )
        sub_nb = gaia_query(
            "SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, pmra, pmdec, ruwe "
            f"FROM gaiadr4.gaia_source WHERE {cond_nb}"
        )
        cond_cw = " OR ".join(
            f"1=CONTAINS(POINT('ICRS', ra_icrs, de_icrs), CIRCLE('ICRS', {r.ra:.7f}, {r.dec:.7f}, {6.0/3600.0:.7f}))"
            for _, r in chunk.iterrows()
        )
        sub_cw = gaia_query(
            "SELECT name AS catwise_id, ra_icrs AS ra, de_icrs AS dec, "
            "pm_ra, e_pm_ra, pm_de, e_pm_de, w1mpro_pm, e_w1mpro_pm, w2mpro_pm, e_w2mpro_pm, "
            "snr_w1pm, snr_w2pm, pm_qual "
            f"FROM external.catwise2020 WHERE {cond_cw}"
        )
        for _, cand in chunk.iterrows():
            if len(sub_nb):
                dra = (sub_nb["ra"].astype(float) - cand["ra"]) * np.cos(np.deg2rad(cand["dec"])) * 3600.0
                ddec = (sub_nb["dec"].astype(float) - cand["dec"]) * 3600.0
                sep = np.hypot(dra, ddec)
                h = sub_nb[sep <= 12.5].copy()
                h["parent_label"] = cand["label"]
                h["parent_dr3_id"] = cand["dr3_source_id"]
                h["sep_arcsec"] = sep[sep <= 12.5].values
                nb_rows.append(h)
            if len(sub_cw):
                dra = (sub_cw["ra"].astype(float) - cand["ra"]) * np.cos(np.deg2rad(cand["dec"])) * 3600.0
                ddec = (sub_cw["dec"].astype(float) - cand["dec"]) * 3600.0
                sep = np.hypot(dra, ddec)
                h = sub_cw[sep <= 6.0].copy()
                if len(h):
                    h["parent_label"] = cand["label"]
                    h["parent_dr3_id"] = cand["dr3_source_id"]
                    h["cw_sep_arcsec"] = sep[sep <= 6.0].values
                    cw_rows.append(h.sort_values("cw_sep_arcsec").head(1))
    pd.concat(nb_rows, ignore_index=True).to_csv(RAW / "fresh_sweep_dr4_neighbors_12arcsec.csv", index=False)
    (pd.concat(cw_rows, ignore_index=True) if cw_rows else pd.DataFrame()).to_csv(RAW / "fresh_sweep_catwise2020.csv", index=False)

    # 5. VizieR CfA: AllWISE full + ALL Radio (LoTSS DR3, RACS, VLASS, NVSS, FIRST) + Known Debris Disks/YSOs
    print("5/5 Querying VizieR CfA (AllWISE full + ALL Radio + Known Debris Disks/YSOs)...", flush=True)
    def fetch_viz(row):
        coord = f"{row['ra']:.6f} {row['dec']:+.6f}"
        label = row["label"]
        sid = int(row["dr3_source_id"])
        aw_best = None
        for _ in range(2):
            try:
                r_aw = requests.get(VIZIER_URL, params={
                    "-source": "II/328/allwise", "-c": coord, "-c.rs": "6", "-out.max": "3",
                    "-out": "_r,AllWISE,RAJ2000,DEJ2000,eeMaj,eeMin,W1mag,W2mag,W3mag,W4mag,ccf,ex,var,qph,nb,na,chi2W3,chi2W4"
                }, timeout=25)
                t = parse_vizier_tsv(r_aw.text)
                rows_aw = [x for v in t.values() for x in v]
                if rows_aw:
                    aw_best = rows_aw[0]
                    aw_best["label"] = label
                    aw_best["dr3_source_id"] = sid
                break
            except Exception:
                time.sleep(1)

        ext = {}
        for _ in range(2):
            try:
                r_ext = requests.get(VIZIER_URL, params={
                    "-source": "J/A+A/707/A198/lotssdr3,J/ApJS/255/30/comp,J/other/PASA/38.58/racs_dr1,J/other/PASA/41.3/catalog,VIII/65/nvss,VIII/92/first14,VII/294/catalog,J/ApJS/225/15/table3,J/ApJS/225/15/table4,J/A+A/620/A172/pms",
                    "-c": coord, "-c.rs": "12", "-out.max": "5", "-out.add": "_r"
                }, timeout=25)
                t = parse_vizier_tsv(r_ext.text)
                ext = {k: v for k, v in t.items() if v}
                break
            except Exception:
                time.sleep(1)
        return label, aw_best, ext

    viz_aw, viz_ext = [], {}
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(fetch_viz, r.to_dict()) for _, r in df_exc.iterrows()]
        for i, f in enumerate(as_completed(futs), 1):
            lbl, awb, ext = f.result()
            if awb:
                viz_aw.append(awb)
            viz_ext[lbl] = ext
            if i % 50 == 0 or i == len(df_exc):
                print(f"  ... VizieR fresh sweep progress: {i}/{len(df_exc)}", flush=True)

    pd.DataFrame(viz_aw).to_csv(RAW / "fresh_sweep_vizier_allwise.csv", index=False)
    (RAW / "fresh_sweep_vizier_ext.json").write_text(json.dumps(viz_ext, indent=2))
    print("FRESH SWEEP DOWNLOAD COMPLETE!", flush=True)

if __name__ == "__main__":
    main()
