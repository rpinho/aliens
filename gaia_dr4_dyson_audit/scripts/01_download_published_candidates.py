#!/usr/bin/env python3
"""Download primary catalog data for all 63 published Dyson-sphere / mid-IR excess candidates:
- 10 Project Hephaistos M-dwarf candidates (A-G Suazo+2024; H-J Ren+2026)
- 53 Contardo & Hogg (2024) FGK mid-IR excess candidates

Uses fast indexed per-table TAP queries (no slow multi-way LEFT JOINs).
Saves all raw responses to raw_sources/ with full provenance.
"""
import json
import re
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

HEPHAISTOS = [
    ("Hephaistos_A", "Suazo2024", 3496509309189181184),
    ("Hephaistos_B", "Suazo2024", 4843191593270342656),
    ("Hephaistos_C", "Suazo2024", 4649396037451459712),
    ("Hephaistos_D", "Suazo2024", 2660349163149053824),
    ("Hephaistos_E", "Suazo2024", 3190232820489766656),
    ("Hephaistos_F", "Suazo2024", 2956570141274256512),
    ("Hephaistos_G", "Suazo2024", 2644370304260053376),
    ("Hephaistos_H", "Ren2026_Hephaistos", 2437221214075471744),
    ("Hephaistos_I", "Ren2026_Hephaistos", 3854090071297359616),
    ("Hephaistos_J", "Ren2026_Hephaistos", 651765552072217216),
]

def parse_contardo_ids():
    tex = (RAW / "contardo2024_tex" / "main.tex").read_text()
    m = re.search(r"\\label\{tab:candisummary\}.*?\\startdata(.*?)\\enddata", tex, re.S)
    assert m, "Could not locate Contardo & Hogg candidate table"
    rows = []
    for i, line in enumerate(m.group(1).strip().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        parts = [p.strip() for p in line.split("&")]
        sid = int(parts[0])
        rows.append((f"Contardo_{i:02d}", "ContardoHogg2024", sid))
    return rows

def gaia_query(sql: str, retries: int = 6) -> pd.DataFrame:
    for attempt in range(retries):
        r = requests.post(
            GAIA_TAP,
            data={"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "json", "QUERY": sql},
            timeout=60,
        )
        if r.status_code == 200:
            j = r.json()
            cols = [m["name"] for m in j["metadata"]]
            return pd.DataFrame(j["data"], columns=cols)
        print(f"  [Gaia TAP retry {attempt+1}] HTTP {r.status_code}: {r.text[:220]}", flush=True)
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Gaia TAP failed: {r.text[:400]}")

def parse_vizier_tsv(text: str):
    tables = {}
    cur_table = None
    cols = None
    in_data = False
    for line in text.splitlines():
        if line.startswith("#RESOURCE="):
            cur_table = None
            cols = None
            in_data = False
        elif line.startswith("#TABLE="):
            cur_table = line.split("=", 1)[1].strip()
            tables[cur_table] = []
            cols = None
            in_data = False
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

def main():
    contardo = parse_contardo_ids()
    assert len(contardo) == 53, f"Expected 53 Contardo candidates, got {len(contardo)}"
    all_cands = HEPHAISTOS + contardo
    df_meta = pd.DataFrame(all_cands, columns=["label", "catalog", "dr3_source_id"])
    df_meta.to_csv(RAW / "published_candidates_master.csv", index=False)
    print(f"Master list saved: {len(df_meta)} candidates", flush=True)

    id_list = ",".join(str(x) for x in df_meta["dr3_source_id"].tolist())

    # 1a. Gaia DR3 core (skip if already downloaded)
    dr3_path = RAW / "published_gaia_dr3_wise_2mass.csv"
    if dr3_path.exists():
        df_dr3 = pd.read_csv(dr3_path)
        print(f"1/5 Reusing existing {dr3_path.name} ({len(df_dr3)} rows)", flush=True)
    else:
        print("1/5 Querying Gaia DR3 core, AP, AllWISE, 2MASS (indexed)...", flush=True)
        df_g3 = gaia_query(f"""
            SELECT source_id AS dr3_source_id, ra, dec, ra_error, dec_error,
                   parallax, parallax_error, parallax_over_error,
                   pmra, pmra_error, pmdec, pmdec_error, pm,
                   ruwe, ipd_gof_harmonic_amplitude, ipd_frac_multi_peak,
                   non_single_star, duplicated_source, l, b,
                   phot_g_mean_mag, phot_bp_mean_mag, phot_rp_mean_mag, bp_rp,
                   phot_bp_rp_excess_factor, phot_g_mean_flux, phot_g_mean_flux_error, phot_g_n_obs,
                   phot_variable_flag, teff_gspphot, logg_gspphot, mh_gspphot,
                   ag_gspphot, ebpminrp_gspphot, distance_gspphot
            FROM gaiadr3.gaia_source
            WHERE source_id IN ({id_list})
        """)
        df_ap = gaia_query(f"""
            SELECT source_id AS dr3_source_id,
                   classprob_dsc_combmod_star, classprob_dsc_combmod_galaxy, classprob_dsc_combmod_quasar,
                   ew_espels_halpha, ew_espels_halpha_uncertainty
            FROM gaiadr3.astrophysical_parameters
            WHERE source_id IN ({id_list})
        """)
        df_aw = gaia_query(f"""
            SELECT m.source_id AS dr3_source_id,
                   m.angular_distance AS gaia_allwise_sep_arcsec,
                   m.number_of_neighbours AS allwise_n_neigh,
                   m.number_of_mates AS allwise_n_mates,
                   aw.designation AS allwise_designation,
                   aw.ra AS allwise_ra, aw.dec AS allwise_dec,
                   aw.ra_error AS allwise_ra_err, aw.dec_error AS allwise_dec_err,
                   aw.w1mpro, aw.w1mpro_error, aw.w2mpro, aw.w2mpro_error,
                   aw.w3mpro, aw.w3mpro_error, aw.w4mpro, aw.w4mpro_error,
                   aw.w1mjd_mean, aw.w2mjd_mean, aw.w3mjd_mean, aw.w4mjd_mean,
                   aw.cc_flags, aw.ext_flag, aw.var_flag, aw.ph_qual
            FROM gaiadr3.allwise_best_neighbour AS m
            JOIN gaiadr1.allwise_original_valid AS aw ON m.allwise_oid = aw.allwise_oid
            WHERE m.source_id IN ({id_list})
        """)
        df_tm = gaia_query(f"""
            SELECT m.source_id AS dr3_source_id,
                   tm.j_m, tm.j_msigcom, tm.h_m, tm.h_msigcom, tm.ks_m, tm.ks_msigcom,
                   tm.ph_qual AS tmass_ph_qual
            FROM gaiadr3.tmass_psc_xsc_best_neighbour AS m
            JOIN gaiadr3.tmass_psc_xsc_join AS j ON m.clean_tmass_psc_xsc_oid = j.clean_tmass_psc_xsc_oid
            JOIN gaiadr1.tmass_original_valid AS tm ON j.original_psc_source_id = tm.designation
            WHERE m.source_id IN ({id_list})
        """)
        df_dr3 = (
            df_meta.merge(df_g3, on="dr3_source_id", how="left")
                   .merge(df_ap, on="dr3_source_id", how="left")
                   .merge(df_aw, on="dr3_source_id", how="left")
                   .merge(df_tm, on="dr3_source_id", how="left")
        )
        df_dr3.to_csv(dr3_path, index=False)
        print(f"  -> Saved {len(df_dr3)} DR3+AllWISE+2MASS rows", flush=True)

    # 2. Gaia DR4 match + separate indexed NSS/Vari tables
    print("2/5 Querying Gaia DR4 (66-month astrometry, RUWE, NSS, variability)...", flush=True)
    df_nb4 = gaia_query(f"""
        SELECT dr3_source_id, source_id AS dr4_source_id, angular_distance AS dr3_dr4_sep_mas
        FROM gaiadr4.dr3_neighbourhood
        WHERE dr3_source_id IN ({id_list})
    """)
    df_nb4 = df_nb4.sort_values("dr3_dr4_sep_mas").drop_duplicates("dr3_source_id", keep="first")
    dr4_ids = ",".join(str(int(x)) for x in df_nb4["dr4_source_id"].dropna().tolist())

    df_g4 = gaia_query(f"""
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
               classprob_dsc_combmod_galaxy AS dr4_prob_galaxy,
               classprob_dsc_combmod_quasar AS dr4_prob_qso,
               phot_variable_flag AS dr4_var_flag,
               phot_variable_best_class AS dr4_var_class,
               phot_variable_score AS dr4_var_score,
               radial_velocity AS dr4_rv, radial_velocity_error AS dr4_rv_err,
               fraction_double_lined AS dr4_frac_sb2,
               fraction_emission_lines AS dr4_frac_em
        FROM gaiadr4.gaia_source
        WHERE source_id IN ({dr4_ids})
    """)
    df_dr4 = df_nb4.merge(df_g4, on="dr4_source_id", how="left")

    # Check auxiliary DR4 tables cleanly
    for tbl, col_out in [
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
    ]:
        try:
            sub = gaia_query(f"SELECT source_id FROM {tbl} WHERE source_id IN ({dr4_ids})")
            hit_set = set(sub["source_id"].astype(int).tolist()) if len(sub) else set()
            df_dr4[col_out] = df_dr4["dr4_source_id"].apply(lambda x: int(x) in hit_set)
            if hit_set:
                print(f"    DR4 {tbl}: {len(hit_set)} hits!", flush=True)
        except Exception as e:
            print(f"    [warn] {tbl}: {e}", flush=True)
            df_dr4[col_out] = False

    df_dr4.to_csv(RAW / "published_gaia_dr4.csv", index=False)
    print(f"  -> Saved {len(df_dr4)} Gaia DR4 rows", flush=True)

    # 3. Gaia DR4 12.5-arcsec cone neighbors
    print("3/5 Querying Gaia DR4 12.5-arcsec cone neighbors...", flush=True)
    neighbor_rows = []
    for start in range(0, len(df_dr3), 16):
        chunk = df_dr3.iloc[start:start+16]
        conds = [
            f"1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {r.ra:.7f}, {r.dec:.7f}, {12.5/3600.0:.7f}))"
            for _, r in chunk.iterrows()
        ]
        sub = gaia_query(
            "SELECT source_id, ra, dec, phot_g_mean_mag, bp_rp, parallax, pmra, pmdec, ruwe "
            "FROM gaiadr4.gaia_source WHERE " + " OR ".join(conds)
        )
        for _, cand in chunk.iterrows():
            dra = (sub["ra"].astype(float) - cand["ra"]) * np.cos(np.deg2rad(cand["dec"])) * 3600.0
            ddec = (sub["dec"].astype(float) - cand["dec"]) * 3600.0
            sep = np.hypot(dra, ddec)
            hits = sub[sep <= 12.5].copy()
            hits["parent_label"] = cand["label"]
            hits["parent_dr3_id"] = cand["dr3_source_id"]
            hits["sep_arcsec"] = sep[sep <= 12.5].values
            neighbor_rows.append(hits)
    df_nb = pd.concat(neighbor_rows, ignore_index=True)
    df_nb.to_csv(RAW / "published_gaia_dr4_neighbors_12arcsec.csv", index=False)
    print(f"  -> Saved {len(df_nb)} DR4 sources inside 12.5\" cones", flush=True)

    # 4. CatWISE2020 on ESA Gaia TAP
    print("4/5 Querying external.catwise2020...", flush=True)
    cw_rows = []
    for start in range(0, len(df_dr3), 16):
        chunk = df_dr3.iloc[start:start+16]
        conds = [
            f"1=CONTAINS(POINT('ICRS', ra_icrs, de_icrs), CIRCLE('ICRS', {r.ra:.7f}, {r.dec:.7f}, {6.0/3600.0:.7f}))"
            for _, r in chunk.iterrows()
        ]
        sub = gaia_query(
            "SELECT name AS catwise_id, ra_icrs AS ra, de_icrs AS dec, "
            "ra_pm_deg, de_pm_deg, e_ra_pm_deg, e_de_pm_deg, "
            "pm_ra, e_pm_ra, pm_de, e_pm_de, w1mpro_pm, e_w1mpro_pm, w2mpro_pm, e_w2mpro_pm, "
            "snr_w1pm, snr_w2pm, pm_qual "
            "FROM external.catwise2020 WHERE " + " OR ".join(conds)
        )
        for _, cand in chunk.iterrows():
            dra = (sub["ra"].astype(float) - cand["ra"]) * np.cos(np.deg2rad(cand["dec"])) * 3600.0
            ddec = (sub["dec"].astype(float) - cand["dec"]) * 3600.0
            sep = np.hypot(dra, ddec)
            hits = sub[sep <= 6.0].copy()
            if len(hits):
                hits["parent_label"] = cand["label"]
                hits["parent_dr3_id"] = cand["dr3_source_id"]
                hits["cw_sep_arcsec"] = sep[sep <= 6.0].values
                cw_rows.append(hits.sort_values("cw_sep_arcsec").head(1))
    df_cw = pd.concat(cw_rows, ignore_index=True) if cw_rows else pd.DataFrame()
    df_cw.to_csv(RAW / "published_catwise2020.csv", index=False)
    print(f"  -> Saved {len(df_cw)} CatWISE2020 matches", flush=True)

    # 5. VizieR CfA (parallelized 6 workers) for AllWISE full SNR/nb/na + Radio + Milliquas
    print("5/5 Querying VizieR CfA (AllWISE full + VLASS/RACS/NVSS/FIRST/LoTSS + Milliquas)...", flush=True)
    def fetch_vizier(cand_dict):
        coord = f"{cand_dict['ra']:.6f} {cand_dict['dec']:+.6f}"
        label = cand_dict["label"]
        sid = int(cand_dict["dr3_source_id"])
        aw_best = None
        for _ in range(2):
            try:
                r_aw = requests.get(VIZIER_URL, params={
                    "-source": "II/328/allwise",
                    "-c": coord, "-c.rs": "6", "-out.max": "3",
                    "-out": "_r,AllWISE,RAJ2000,DEJ2000,eeMaj,eeMin,W1mag,W2mag,W3mag,W4mag,W1snr,W2snr,W3snr,W4snr,ccf,ex,var,qph,nb,na,chi2W3,chi2W4"
                }, timeout=25)
                t_aw = parse_vizier_tsv(r_aw.text)
                rows_aw = [row for v in t_aw.values() for row in v]
                if rows_aw:
                    aw_best = rows_aw[0]
                    aw_best["label"] = label
                    aw_best["dr3_source_id"] = sid
                break
            except Exception:
                time.sleep(1)

        rad_non_empty = {}
        for _ in range(2):
            try:
                r_rad = requests.get(VIZIER_URL, params={
                    "-source": "J/ApJS/255/30/comp,J/other/PASA/38.58/racs_dr1,J/other/PASA/41.3/catalog,VIII/65/nvss,VIII/92/first14,J/A+A/659/A1/catalog,VII/294/catalog",
                    "-c": coord, "-c.rs": "15", "-out.max": "10",
                    "-out.add": "_r"
                }, timeout=25)
                t_rad = parse_vizier_tsv(r_rad.text)
                rad_non_empty = {k: v for k, v in t_rad.items() if v}
                break
            except Exception:
                time.sleep(1)
        return label, aw_best, rad_non_empty

    viz_allwise = []
    viz_radio = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(fetch_vizier, row.to_dict()) for _, row in df_dr3.iterrows()]
        for i, fut in enumerate(as_completed(futs), 1):
            label, aw_best, rad_non_empty = fut.result()
            if aw_best:
                viz_allwise.append(aw_best)
            viz_radio[label] = rad_non_empty
            if i % 20 == 0 or i == len(df_dr3):
                print(f"  ... VizieR progress: {i}/{len(df_dr3)}", flush=True)

    pd.DataFrame(viz_allwise).to_csv(RAW / "published_vizier_allwise.csv", index=False)
    (RAW / "published_vizier_radio_qso.json").write_text(json.dumps(viz_radio, indent=2))
    print(f"ALL DONE! {len(viz_allwise)} VizieR AllWISE + {sum(1 for v in viz_radio.values() if v)} radio/QSO hits.", flush=True)

if __name__ == "__main__":
    main()
