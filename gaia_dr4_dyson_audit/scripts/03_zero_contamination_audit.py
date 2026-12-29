#!/usr/bin/env python3
"""Zero-Contamination Audit & Two-Component Planck Blackbody SED Engine (v2 — Refereed)

Applies a 100% uniform, reproducible archival audit across all 393 unique stars:
  - Part A1: All 10 Project Hephaistos M-dwarf candidates (A-G Suazo+2024; H-J Ren+2026)
  - Part A2: All 53 Contardo & Hogg (2024) FGK mid-IR excess candidates
  - Part B : All 331 fresh 150-pc volume-limited mid-IR excess stars (W1-W3 > 1.5 mag)
             from 158,870 quiet main-sequence stars (note: Hephaistos_A == Fresh_159,
             Gaia DR3 3496509309189181184, yielding 393 unique stars total).

Key v2 fixes from cross-lab adversarial refereeing:
  1. Uses raw_sources/uniform_vizier_393_unique.json keyed by dr3_source_id with
     explicit query_ok checks and strict separation of Radio vs QSO vs Known Disk/PMS.
  2. Excludes self in Gaia DR4 12.5" cones strictly by source_id != dr4_source_id.
  3. Separates hard archival contamination/quality vetoes from informational flags
     (generic Gaia DR4 VARIABLE flag and CatWISE2020 2-DOF PM chi2/p-value).
  4. Enforces AllWISE W4 95% upper-limit constraints in blackbody SED fitting and
     reports sed_ir_chi2 in output CSVs.
"""
import json
import math
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw_sources"
RES = ROOT / "results"
RES.mkdir(exist_ok=True)

H_PLANCK = 6.62607015e-34
C_LIGHT = 2.99792458e8
K_BOLTZ = 1.380649e-23

BANDS = [
    ("phot_bp_mean_mag", None, 0.5110, 3552.01),
    ("phot_g_mean_mag", None, 0.6218, 3228.75),
    ("phot_rp_mean_mag", None, 0.7769, 2554.95),
    ("j_m", "j_msigcom", 1.235, 1594.0),
    ("h_m", "h_msigcom", 1.662, 1024.0),
    ("ks_m", "ks_msigcom", 2.159, 666.7),
    ("w1mpro", "w1mpro_error", 3.3526, 309.540),
    ("w2mpro", "w2mpro_error", 4.6028, 171.787),
    ("w3mpro", "w3mpro_error", 11.5608, 31.674),
    ("w4mpro", "w4mpro_error", 22.0883, 8.363),
]

RADIO_TABLES = {
    "J/A+A/707/A198/lotssdr3",
    "J/ApJS/255/30/comp",
    "J/other/PASA/38.58/galcut",
    "J/other/PASA/41.3/sourcesm",
    "J/other/PASA/42.38/sourcesh",
    "VIII/65/nvss",
    "VIII/92/first14",
}
QSO_TABLES = {"VII/294/catalog"}
DISK_YSO_TABLES = {
    "J/ApJS/225/15/table3",
    "J/ApJS/225/15/table4",
    "J/A+A/620/A172/pms",
}

def planck_fnu_norm(lam_um: np.ndarray, T: float) -> np.ndarray:
    lam = lam_um * 1e-6
    nu = C_LIGHT / lam
    x = np.clip((H_PLANCK * nu) / (K_BOLTZ * T), 1e-6, 500.0)
    return (2.0 * H_PLANCK * nu**3 / C_LIGHT**2) / np.expm1(x)

def fit_two_component_sed(row) -> dict:
    """Fit photosphere + thermal excess blackbody using exact AllWISE ph_qual censoring."""
    lams, f_obs, f_err = [], [], []
    w4_ul_flux = None
    ph_qual = str(row.get("ph_qual", "")) if pd.notna(row.get("ph_qual")) else ""
    wise_idx = {"w1mpro": 0, "w2mpro": 1, "w3mpro": 2, "w4mpro": 3}

    for col_m, col_e, lam_um, f0 in BANDS:
        val = row.get(col_m)
        if pd.isna(val):
            continue
        mag = float(val)
        raw_err = row.get(col_e) if col_e else None
        qchar = ph_qual[wise_idx[col_m]] if (col_m in wise_idx and len(ph_qual) == 4) else ""
        # Exact AllWISE upper-limit definition: ph_qual == 'U' or null/missing uncertainty
        is_ul = (col_m in wise_idx) and (qchar == "U" or raw_err is None or pd.isna(raw_err))
        if is_ul:
            if col_m == "w4mpro":
                w4_ul_flux = f0 * 10.0 ** (-0.4 * mag)
            continue
        err = float(raw_err) if (raw_err is not None and pd.notna(raw_err) and float(raw_err) > 0) else 0.05
        err = max(err, 0.05)
        flux = f0 * 10.0 ** (-0.4 * mag)
        sig = flux * (0.921034 * err)
        lams.append(lam_um)
        f_obs.append(flux)
        f_err.append(sig)

    lams = np.array(lams)
    f_obs = np.array(f_obs)
    f_err = np.array(f_err)

    if len(lams) < 5 or (lams <= 2.5).sum() < 3:
        return {"sed_ok": False, "w4_is_upper_limit": w4_ul_flux is not None}

    opt_mask = lams <= 2.5
    t_init = float(row["teff_gspphot"]) if pd.notna(row.get("teff_gspphot")) else (
        float(row["dr4_teff"]) if pd.notna(row.get("dr4_teff")) else 4500.0
    )
    t_init = float(np.clip(t_init, 2600.0, 8000.0))

    def loss_phot(params):
        T_s, log_om = params
        if not (2400.0 <= T_s <= 9500.0):
            return 1e12
        mod = (10.0 ** log_om) * planck_fnu_norm(lams[opt_mask], T_s)
        return float(np.sum(((np.log10(f_obs[opt_mask]) - np.log10(np.maximum(mod, 1e-30))) / (f_err[opt_mask] / (f_obs[opt_mask] * 2.302585))) ** 2))

    b0 = planck_fnu_norm(lams[opt_mask], t_init)
    log_om0 = float(np.median(np.log10(f_obs[opt_mask] / b0)))
    res_p = minimize(loss_phot, [t_init, log_om0], method="Nelder-Mead", options={"maxiter": 800})
    T_star, log_om_star = float(res_p.x[0]), float(res_p.x[1])
    om_star = 10.0 ** log_om_star

    f_phot_all = om_star * planck_fnu_norm(lams, T_star)
    w3_idx = np.where(np.isclose(lams, 11.5608))[0]
    w4_idx = np.where(np.isclose(lams, 22.0883))[0]
    w3_ratio = float(f_obs[w3_idx[0]] / f_phot_all[w3_idx[0]]) if len(w3_idx) else np.nan
    w4_ratio = float(f_obs[w4_idx[0]] / f_phot_all[w4_idx[0]]) if len(w4_idx) else np.nan

    ir_mask = lams >= 3.0
    if ir_mask.sum() < 2:
        return {
            "sed_ok": True, "T_star_fit": round(T_star, 1),
            "w3_excess_ratio": round(w3_ratio, 2) if pd.notna(w3_ratio) else None,
            "w4_excess_ratio": round(w4_ratio, 2) if pd.notna(w4_ratio) else None,
            "T_exc_K": None, "gamma_Lir_Lstar": None, "sed_ir_chi2": None,
            "w4_is_upper_limit": w4_ul_flux is not None,
        }

    f_phot_w4 = float(om_star * planck_fnu_norm(np.array([22.0883]), T_star)[0])

    def loss_ir(params):
        T_e, log_g = params
        if not (60.0 <= T_e <= 1800.0 and -6.0 <= log_g <= 1.0):
            return 1e12
        gamma = 10.0 ** log_g
        om_e = gamma * om_star * (T_star / T_e) ** 4
        mod = f_phot_all[ir_mask] + om_e * planck_fnu_norm(lams[ir_mask], T_e)
        chi2 = float(np.sum(((np.log10(f_obs[ir_mask]) - np.log10(np.maximum(mod, 1e-30))) / (f_err[ir_mask] / (f_obs[ir_mask] * 2.302585))) ** 2))
        # Strict one-sided barrier if model exceeds AllWISE W4 95% upper limit
        if w4_ul_flux is not None:
            mod_w4 = f_phot_w4 + float(om_e * planck_fnu_norm(np.array([22.0883]), T_e)[0])
            if mod_w4 > w4_ul_flux:
                chi2 += ((mod_w4 - w4_ul_flux) / (0.01 * w4_ul_flux)) ** 2
        return chi2

    best_loss, best_p = 1e18, (250.0, -1.5)
    for t_try in (120.0, 220.0, 400.0, 750.0, 1200.0):
        for lg_try in (-3.0, -2.0, -1.0):
            r_ir = minimize(loss_ir, [t_try, lg_try], method="Nelder-Mead", options={"maxiter": 600})
            if r_ir.fun < best_loss:
                best_loss = r_ir.fun
                best_p = r_ir.x
    T_exc, gamma = float(best_p[0]), float(10.0 ** best_p[1])
    return {
        "sed_ok": True,
        "T_star_fit": round(T_star, 1),
        "T_exc_K": round(T_exc, 1),
        "gamma_Lir_Lstar": round(gamma, 4),
        "w3_excess_ratio": round(w3_ratio, 2) if pd.notna(w3_ratio) else None,
        "w4_excess_ratio": round(w4_ratio, 2) if pd.notna(w4_ratio) else None,
        "sed_ir_chi2": round(float(best_loss), 2),
        "w4_is_upper_limit": w4_ul_flux is not None,
    }

def audit_dataset(name: str, df_dr3: pd.DataFrame, df_dr4: pd.DataFrame, df_cw: pd.DataFrame,
                  df_nb: pd.DataFrame, df_vaw: pd.DataFrame, viz_uniform: dict) -> pd.DataFrame:
    m = df_dr3.merge(df_dr4, on="dr3_source_id", how="left")
    if len(df_cw):
        cw_sub = df_cw[["parent_dr3_id", "pm_ra", "e_pm_ra", "pm_de", "e_pm_de", "pm_qual"]].drop_duplicates("parent_dr3_id")
        m = m.merge(cw_sub, left_on="dr3_source_id", right_on="parent_dr3_id", how="left")
    if len(df_vaw):
        # Match supplementary VizieR AllWISE strictly by exact AllWISE designation!
        vaw_sub = df_vaw[["dr3_source_id", "AllWISE", "nb", "na", "chi2W3", "chi2W4", "ccf", "ex", "qph"]].copy()
        vaw_sub["AllWISE_clean"] = vaw_sub["AllWISE"].astype(str).str.strip()
        m["allwise_des_clean"] = m["allwise_designation"].astype(str).str.strip()
        vaw_sub = vaw_sub.drop_duplicates(["dr3_source_id", "AllWISE_clean"])
        m = m.merge(
            vaw_sub,
            left_on=["dr3_source_id", "allwise_des_clean"],
            right_on=["dr3_source_id", "AllWISE_clean"],
            how="left",
            suffixes=("", "_viz"),
        )
        m["vizier_allwise_matched"] = m["AllWISE_clean"].notna()
    else:
        m["vizier_allwise_matched"] = False

    # Pre-index 12.5" neighbors by parent_dr3_id
    nb_map = {int(sid): grp for sid, grp in df_nb.groupby("parent_dr3_id")} if len(df_nb) else {}

    rows = []
    for _, r in m.iterrows():
        sid = int(r["dr3_source_id"])
        dr4_sid = int(r["dr4_source_id"]) if pd.notna(r.get("dr4_source_id")) else None
        lbl = r["label"]
        dist_pc = 1000.0 / r["parallax"] if pd.notna(r["parallax"]) and r["parallax"] > 0 else np.nan

        w3snr = 1.0857 / r["w3mpro_error"] if pd.notna(r["w3mpro_error"]) and r["w3mpro_error"] > 0 else 0.0
        w4snr = 1.0857 / r["w4mpro_error"] if pd.notna(r["w4mpro_error"]) and r["w4mpro_error"] > 0 else 0.0

        # Exact epoch-propagated Gaia DR3 (J2016.0 = MJD 57388.5) -> AllWISE W1 epoch
        dt_yr = (r["w1mjd_mean"] - 57388.5) / 365.25 if pd.notna(r.get("w1mjd_mean")) else -5.5
        ra_ep = r["ra"] + (r["pmra"] * dt_yr / 3600000.0) / math.cos(math.radians(r["dec"]))
        dec_ep = r["dec"] + (r["pmdec"] * dt_yr / 3600000.0)
        sep_ep_arcsec = float(np.hypot(
            (r["allwise_ra"] - ra_ep) * math.cos(math.radians(r["dec"])) * 3600.0,
            (r["allwise_dec"] - dec_ep) * 3600.0
        )) if pd.notna(r.get("allwise_ra")) else np.nan

        # CatWISE2020 2-DOF proper motion chi^2 & exact p-value (informational, NOT hard veto)
        pm_chi2, pm_sqrt, pm_p = np.nan, np.nan, np.nan
        catwise_present = pd.notna(r.get("pm_ra")) and pd.notna(r.get("e_pm_ra")) and float(r["e_pm_ra"]) > 0
        if catwise_present and pd.notna(r.get("dr4_pmra")):
            dra_pm = float(r["pm_ra"]) * 1000.0 - float(r["dr4_pmra"])
            dde_pm = float(r["pm_de"]) * 1000.0 - float(r["dr4_pmdec"])
            sra = math.hypot(float(r["e_pm_ra"]) * 1000.0, float(r.get("dr4_pmra_error", 0.1)))
            sde = math.hypot(float(r["e_pm_de"]) * 1000.0, float(r.get("dr4_pmdec_error", 0.1)))
            pm_chi2 = (dra_pm / sra) ** 2 + (dde_pm / sde) ** 2
            pm_sqrt = math.sqrt(pm_chi2)
            pm_p = math.exp(-0.5 * pm_chi2)

        # Gaia DR4 distinct optical neighbors (strictly excluding self by dr4_source_id!)
        cone = nb_map.get(sid, pd.DataFrame())
        if len(cone) and dr4_sid is not None:
            others = cone[cone["source_id"].astype(int) != dr4_sid]
        elif len(cone):
            others = cone[cone["sep_arcsec"] > 0.3]
        else:
            others = pd.DataFrame()
        n_nb_w3 = int((others["sep_arcsec"] <= 6.5).sum()) if len(others) else 0
        n_nb_w4 = int(len(others))
        min_nb_sep = float(others["sep_arcsec"].min()) if len(others) else np.nan

        # Uniform VizieR cross-match (strictly checked query_ok == True)
        v_rec = viz_uniform[str(sid)]
        assert v_rec["query_ok"] is True, f"VizieR query failed for {sid}"
        vtables = v_rec["tables"]

        radio_hits, qso_hits, disk_hits = [], [], []
        for tname, hit_rows in vtables.items():
            if not hit_rows:
                continue
            r_vals = [float(h["_r"]) for h in hit_rows if "_r" in h and h["_r"]]
            rmin = min(r_vals) if r_vals else 99.0
            short = tname.split("/")[-1]
            if tname in RADIO_TABLES:
                radio_hits.append(f"{short}({rmin:.2f}\")")
            elif tname in QSO_TABLES:
                qso_hits.append(f"milliquas({rmin:.2f}\")")
            elif tname in DISK_YSO_TABLES:
                disk_hits.append(f"{short}({rmin:.2f}\")")

        has_radio = len(radio_hits) > 0
        has_qso = len(qso_hits) > 0
        has_disk_yso = len(disk_hits) > 0

        # HARD archival contamination / quality vetoes (excluding generic DR4 VARIABLE & CatWISE PM!)
        hard_vetoes = []
        cc_raw = r.get("cc_flags", "0000")
        cc_str = "0000" if pd.isna(cc_raw) else str(cc_raw).strip().zfill(4)
        if cc_str != "0000":
            hard_vetoes.append(f"AllWISE_cc({cc_str})")
        if pd.notna(r.get("ext_flag")) and int(r["ext_flag"]) != 0:
            hard_vetoes.append(f"AllWISE_ext({int(r['ext_flag'])})")
        if pd.notna(r.get("nb")) and int(r["nb"]) > 1:
            hard_vetoes.append(f"AllWISE_blend(nb={int(r['nb'])})")
        if w3snr < 3.5:
            hard_vetoes.append(f"Low_W3_SNR({w3snr:.1f})")

        dr4_ruwe = float(r["dr4_ruwe"]) if pd.notna(r.get("dr4_ruwe")) else float(r["ruwe"])
        if dr4_ruwe >= 1.2:
            hard_vetoes.append(f"DR4_RUWE({dr4_ruwe:.2f})")
        if bool(r.get("dr4_nss_orbit")) or bool(r.get("dr4_nss_accel")) or bool(r.get("dr4_nss_resolved")):
            hard_vetoes.append("DR4_NSS_Binary")
        if pd.notna(r.get("dr4_ipd_multi_peak")) and float(r["dr4_ipd_multi_peak"]) > 2:
            hard_vetoes.append(f"DR4_MultiPeak({int(r['dr4_ipd_multi_peak'])})")

        if bool(r.get("dr4_vari_yso")) or str(r.get("dr4_var_class", "")) == "YSO":
            hard_vetoes.append("DR4_YSO")
        if bool(r.get("dr4_vari_eb")):
            hard_vetoes.append("DR4_EclipsingBinary")
        if bool(r.get("dr4_vari_agn")) or bool(r.get("dr4_galaxy_cand")) or bool(r.get("dr4_qso_cand")):
            hard_vetoes.append("DR4_Extragalactic")

        if n_nb_w4 > 0:
            hard_vetoes.append(f"DR4_BeamNeighbor({n_nb_w4} in 12.5\", min={min_nb_sep:.2f}\")")
        if pd.notna(sep_ep_arcsec) and sep_ep_arcsec > 1.0:
            hard_vetoes.append(f"WISE_CentroidOffset({sep_ep_arcsec:.2f}\")")

        if has_radio:
            hard_vetoes.append("Radio(" + ";".join(radio_hits[:2]) + ")")
        if has_qso:
            hard_vetoes.append("Milliquas(" + ";".join(qso_hits[:1]) + ")")
        if has_disk_yso:
            hard_vetoes.append("Known_Disk_PMS(" + ";".join(disk_hits[:2]) + ")")

        # Informational flags (activity / H-alpha / PM tension / missing aux — NOT hard contamination vetoes)
        info_flags = []
        if str(r.get("dr4_var_flag", "")) == "VARIABLE":
            vcls = str(r.get("dr4_var_class", ""))
            info_flags.append(f"DR4_VAR({vcls if vcls != 'nan' else 'untyped'})")
        if pd.notna(r.get("ew_espels_halpha")) and pd.notna(r.get("ew_espels_halpha_uncertainty")) and r["ew_espels_halpha_uncertainty"] > 0:
            if r["ew_espels_halpha"] < -3.0 * r["ew_espels_halpha_uncertainty"]:
                info_flags.append("Halpha_Emission(>3sig)")
        if not bool(r.get("vizier_allwise_matched", False)):
            info_flags.append("VizieR_AllWISE_Unmatched")
        if not catwise_present:
            info_flags.append("CatWISE_Missing")
        elif pd.notna(pm_p) and pm_p < 0.003:
            info_flags.append(f"CatWISE_PM_Tension(chi2={pm_chi2:.1f},p={pm_p:.4f})")

        sed = fit_two_component_sed(r)

        rows.append({
            "label": lbl,
            "catalog": r.get("catalog", name),
            "dr3_source_id": sid,
            "dr4_source_id": dr4_sid,
            "ra": round(float(r["ra"]), 6),
            "dec": round(float(r["dec"]), 6),
            "dist_pc": round(dist_pc, 1) if pd.notna(dist_pc) else None,
            "g_mag": round(float(r["phot_g_mean_mag"]), 2),
            "bp_rp": round(float(r["bp_rp"]), 2) if pd.notna(r.get("bp_rp")) else None,
            "w1mpro": round(float(r["w1mpro"]), 2) if pd.notna(r.get("w1mpro")) else None,
            "w3mpro": round(float(r["w3mpro"]), 2) if pd.notna(r.get("w3mpro")) else None,
            "w1_minus_w3": round(float(r["w1mpro"] - r["w3mpro"]), 2) if pd.notna(r.get("w1mpro")) and pd.notna(r.get("w3mpro")) else None,
            "w3snr": round(w3snr, 1),
            "w4snr": round(w4snr, 1),
            "w4_is_upper_limit": sed.get("w4_is_upper_limit"),
            "dr3_ruwe": round(float(r["ruwe"]), 2),
            "dr4_ruwe": round(dr4_ruwe, 2),
            "dr4_var_flag": str(r.get("dr4_var_flag", "")),
            "dr4_var_class": str(r.get("dr4_var_class", "")),
            "dr4_nss": bool(r.get("dr4_nss_orbit")) or bool(r.get("dr4_nss_accel")) or bool(r.get("dr4_nss_resolved")),
            "sep_ep_arcsec": round(sep_ep_arcsec, 3) if pd.notna(sep_ep_arcsec) else None,
            "catwise_present": catwise_present,
            "catwise_pm_chi2": round(pm_chi2, 2) if pd.notna(pm_chi2) else None,
            "catwise_pm_sqrt_chi2": round(pm_sqrt, 2) if pd.notna(pm_sqrt) else None,
            "catwise_pm_p": round(pm_p, 5) if pd.notna(pm_p) else None,
            "n_dr4_nb_6p5": n_nb_w3,
            "n_dr4_nb_12p5": n_nb_w4,
            "min_nb_sep_arcsec": round(min_nb_sep, 2) if pd.notna(min_nb_sep) else None,
            "has_radio": has_radio,
            "radio_hits": "; ".join(radio_hits),
            "has_qso": has_qso,
            "has_known_disk_yso": has_disk_yso,
            "disk_yso_hits": "; ".join(disk_hits),
            "T_star_fit": sed.get("T_star_fit"),
            "T_exc_K": sed.get("T_exc_K"),
            "gamma_Lir_Lstar": sed.get("gamma_Lir_Lstar"),
            "w3_excess_ratio": sed.get("w3_excess_ratio"),
            "w4_excess_ratio": sed.get("w4_excess_ratio"),
            "sed_ir_chi2": sed.get("sed_ir_chi2"),
            "n_hard_vetoes": len(hard_vetoes),
            "survives_hard": len(hard_vetoes) == 0,
            "hard_vetoes": " | ".join(hard_vetoes) if hard_vetoes else "NONE",
            "info_flags": " | ".join(info_flags) if info_flags else "NONE",
        })
    return pd.DataFrame(rows)

def main():
    viz_uniform = json.loads((RAW / "uniform_vizier_393_unique.json").read_text())

    df_pub = audit_dataset(
        "Published",
        pd.read_csv(RAW / "published_gaia_dr3_wise_2mass.csv"),
        pd.read_csv(RAW / "published_gaia_dr4.csv"),
        pd.read_csv(RAW / "published_catwise2020.csv"),
        pd.read_csv(RAW / "published_gaia_dr4_neighbors_12arcsec.csv"),
        pd.read_csv(RAW / "published_vizier_allwise.csv"),
        viz_uniform,
    )
    df_pub.to_csv(RES / "audit_published_63.csv", index=False)

    df_fresh = audit_dataset(
        "Fresh150pc",
        pd.read_csv(RAW / "fresh_sweep_dr3_wise_2mass.csv"),
        pd.read_csv(RAW / "fresh_sweep_gaia_dr4.csv"),
        pd.read_csv(RAW / "fresh_sweep_catwise2020.csv"),
        pd.read_csv(RAW / "fresh_sweep_dr4_neighbors_12arcsec.csv"),
        pd.read_csv(RAW / "fresh_sweep_vizier_allwise.csv"),
        viz_uniform,
    )
    df_fresh.to_csv(RES / "audit_fresh_150pc.csv", index=False)

    hep = df_pub[df_pub["catalog"].str.contains("Suazo|Hephaistos")]
    print("=== PART A1: PROJECT HEPHAISTOS (10 CANDIDATES, HARD VETOES) ===")
    for _, r in hep.iterrows():
        print(f"{r['label']:13s} | d={r['dist_pc']:5.1f}pc | W3/4={r['w3snr']:4.1f}/{r['w4snr']:4.1f} | chi2={str(r['sed_ir_chi2']):>5s} | SURV={str(r['survives_hard']):5s} | HARD={r['hard_vetoes']} | INFO={r['info_flags']}")
    print(f"Hephaistos hard-veto survivors: {hep['survives_hard'].sum()} / {len(hep)}")

    con = df_pub[df_pub["catalog"] == "ContardoHogg2024"]
    con_s = con[con["survives_hard"]]
    print(f"\n=== PART A2: CONTARDO & HOGG (53 FGK CANDIDATES) ===")
    print(f"Hard-veto survivors: {len(con_s)}/53 | Dual-band (W4>=3.5) hard survivors: {(con_s['w4snr']>=3.5).sum()}/53 | Total Contardo with W4>=3.5: {(con['w4snr']>=3.5).sum()}/53")
    print(f"  Radio hits: {con['has_radio'].sum()} | QSO hits: {con['has_qso'].sum()} | Disk/PMS: {con['has_known_disk_yso'].sum()} | DR4 NB12.5: {(con['n_dr4_nb_12p5']>0).sum()} | DR4 NSS: {con['dr4_nss'].sum()}")

    fr_s = df_fresh[df_fresh["survives_hard"]]
    fr_dual = df_fresh[df_fresh["w4snr"] >= 3.5]
    fr_dual_s = fr_dual[fr_dual["survives_hard"]]
    print(f"\n=== PART B: FRESH 150-PC SWEEP (331 W1-W3>1.5 | 136 DUAL-BAND) ===")
    print(f"All W1-W3>1.5 hard survivors: {len(fr_s)} / {len(df_fresh)}")
    print(f"Dual-band (W3>=5 & W4>=3.5) hard survivors: {len(fr_dual_s)} / {len(fr_dual)}")
    print(f"  Dual-band breakdown: radio={fr_dual['has_radio'].sum()}, qso={fr_dual['has_qso'].sum()}, disk/pms={fr_dual['has_known_disk_yso'].sum()}, DR4_YSO={fr_dual['hard_vetoes'].str.contains('DR4_YSO').sum()}, DR4_NB12.5={(fr_dual['n_dr4_nb_12p5']>0).sum()}, DR4_NSS={fr_dual['dr4_nss'].sum()}")
    for _, r in fr_dual_s.iterrows():
        print(f"  DUAL SURV: {r['label']} (DR3 {r['dr3_source_id']}) | d={r['dist_pc']}pc | ({r['ra']:.2f},{r['dec']:+.2f}) | W3/4={r['w3snr']}/{r['w4snr']} | T_exc={r['T_exc_K']}K gam={r['gamma_Lir_Lstar']} chi2={r['sed_ir_chi2']} | INFO={r['info_flags']}")

if __name__ == "__main__":
    main()
