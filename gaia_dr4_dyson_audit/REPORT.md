# Multi-Survey Archival Audit of Published Dyson-Sphere Candidates and a 150-pc Gaia DR4 x AllWISE Sample

**Status:** Independently checked empirical catalog audit (December 2026; 3-round blind cross-lab adversarial refereeing by Claude Opus 5.6 and GPT-6.3 Astra with zero remaining fatal errors; residual limitations stated explicitly below).
**Author:** Ricardo Pinho (ORCID: 0009-0006-2744-2599), with AI-assisted data retrieval, analysis, and cross-lab adversarial refereeing disclosed truthfully.

## Executive Summary

We perform a uniform archival audit of **393 unique mid-infrared-excess stars** (`63` published candidates + `331` fresh 150-pc `W1 - W3 > 1.5` mag stars, with 1 exact overlap: `Hephaistos_A == Fresh_159`, `Gaia DR3 3496509309189181184`) combining **ESA Gaia DR4** (66-month astrometry, non-single-star solutions, and YSO/binary tables), **LOFAR LoTSS DR3** (144 MHz, Shimwell et al. 2026, VizieR `J/A+A/707/A198`), **RACS-low/mid/high**, **VLASS**, **NVSS**, **FIRST**, **CatWISE2020**, **AllWISE**, **2MASS**, **DES DR2**, and **VHS DR5**:

| Sample | Input Stars | Hard Archival Vetoed | Hard-Veto Survivors (All W4) | Dual-Band (`W3 >= 5`, `W4 >= 3.5`) Hard Survivors | Key Outcome |
|---|---:|---:|---:|---:|---|
| **Project Hephaistos (A-J)** (Suazo+2024; Ren+2026) | 10 | **7 vetoed + 1 suggestive radio (D)** | **2 (E, F)** | **2 / 10 (E, F)** | A, B, C, G previously flagged; H, I, J have weak W3 SNR (2.2-2.4; I also has an 11.5" DR4 neighbor). **NEW:** LoTSS DR3 radio source `ILTJ232751.20+050628.0` lies 2.37" NW of **D** (suggestive; W3 centroid lies NE). **E & F remain unresolved** (both outside Northern LOFAR sky). |
| **Contardo & Hogg (2024)** (FGK W1/W2 ML candidates) | 53 | **40 (75.5%)** | **13 (24.5%)** | **1 / 53 (`Contardo_50`)** | 10 explicit radio hits (4 new in LoTSS DR3), 15 DR4 beam neighbors, 2 DR4 NSS binaries. Sole dual-band hard survivor (`Contardo_50`) is a known Moor et al. (2021) extreme debris disk. |
| **Fresh 150-pc WISE Sample** (`158,870` quiet MS stars, `\|b\| > 20 deg`, `RUWE < 1.2`) | 331 (`W1-W3 > 1.5`) / 136 dual-band | **239 / 331** (all) / **112 / 136 (82.4%)** dual-band | **92 / 331** (81 if H$\alpha$ vetoed) | **24 / 136** (15 if H$\alpha$ vetoed) | Automated hard vetoes remove 82.4% of dual-band excess stars (68 DR4 beam neighbors, 65 DR4 YSOs, 34 known disks/PMS, 12 radio hits including `RACS-MID` 8.48" from `Fresh_172`, 8 DR4 NSS binaries; 9 additional dual-band stars show only H$\alpha$ emission). |

**Key Takeaway:** Across the 10 Project Hephaistos M-dwarfs, **7 fail hard archival checks** (4 previously reported radio/blend contaminants A, B, C, G; 3 weak-W3-SNR sources H, I, J), **1 (Candidate D) has a newly identified suggestive 144 MHz LOFAR LoTSS DR3 radio source at 2.37" NW**, and **2 (Candidates E and F) remain unresolved** (both outside Northern LOFAR coverage). In our fresh 150-pc WISE-selected sample (`158,870` parent stars), **82.4% (112/136)** of dual-band `W1 - W3 > 1.5` stars fail automated hard archival vetoes (**89.0%, 121/136**, if H$\alpha$ emission is also vetoed). Because the parent sample is WISE-flux-censored and lacks injection-recovery completeness, we report exact conditional survival counts rather than a population occurrence upper limit.

---

## 1. Methodology & Separation of Hard Vetoes vs. Informational Flags

Every one of the **393 unique stars** is processed identically (`scripts/05_uniform_vizier_and_control.py` + `scripts/03_zero_contamination_audit.py`), guaranteeing identical outputs for the sole overlap (`Hephaistos_A == Fresh_159`). We strictly separate **hard archival vetoes** from **informational activity/kinematic flags**:

### Hard Archival Vetoes (`survives_hard == False`)
1. **AllWISE Quality & Blending:** `cc_flags != '0000'`, `ext_flag != 0`, PSF blend `nb > 1` (matched strictly on exact AllWISE designation), or marginal detection `W3 SNR < 3.5`.
2. **Gaia DR4 Astrometry & Multiplicity:** `DR4 RUWE >= 1.2`, membership in `gaiadr4.nss_two_body_orbit`, `nss_acceleration_astro`, or `nss_resolved_pair`, or `ipd_frac_multi_peak > 2`.
3. **Gaia DR4 Physical Youth / Extragalactic Classification:** Membership in `gaiadr4.vari_yso` (or `phot_variable_best_class == 'YSO'`), `vari_eclipsing_binary`, `vari_agn`, `galaxy_candidates`, or `qso_candidates`.
4. **WISE-Beam Optical Isolation:** Any distinct Gaia DR4 neighbor within 12.5 arcsec (`source_id != dr4_source_id`, preventing high-PM self-contamination between DR3 J2016.0 and DR4 J2017.5). Note that neighbors between 6.5" and 12.5" lie outside the 6.5" W3 FWHM and primarily test W4-beam isolation.
5. **Epoch-Propagated Astrometric Offset:** Gaia DR3 (J2016.0) propagated to AllWISE `w1mjd_mean` (~2010.5) with offset `> 1.0 arcsec`.
6. **Explicit Multi-Survey Radio, QSO & Known-Disk Cross-Match (12" radius, `query_ok == True` for 393/393):** Strictly queries explicit VizieR tables: `J/A+A/707/A198/lotssdr3` (LoTSS DR3), `J/ApJS/255/30/comp` (VLASS), `J/other/PASA/38.58/galcut` (RACS-low), `J/other/PASA/41.3/sourcesm` (RACS-mid), `J/other/PASA/42.38/sourcesh` (RACS-high), `VIII/65/nvss` (NVSS), `VIII/92/first14` (FIRST), `VII/294/catalog` (Milliquas v8), `J/ApJS/225/15/table3,table4` (Cotten & Song 2016 debris disks), and `J/A+A/620/A172/pms` (Zari et al. 2018 PMS).

### Informational Flags (Not Hard Contamination Vetoes)
- **Generic `DR4 phot_variable_flag == 'VARIABLE'` and `H-alpha > 3 sigma` emission:** Routine magnetic activity and rotational spot modulation in M-dwarfs do not by themselves explain strong W3/W4 excesses; both are recorded as informational flags (and we report fresh-sweep survival counts both with and without an H$\alpha$ veto).
- **CatWISE2020 2-DOF Proper-Motion Statistic ($\chi^2_{\rm PM}$, $p_{\rm PM} = \exp(-\chi^2_{\rm PM}/2)$):** Reported alongside explicit `catwise_present` status (never failing open) as supporting diagnostic context.

### Two-Component Blackbody SED Fitting
We fit a stellar photosphere (`BP, G, RP, J, H, Ks`) plus a single-temperature excess blackbody (`W1, W2, W3, W4`) using exact AllWISE `ph_qual == 'U'` censoring across all four WISE bands and enforcing a strict one-sided upper-limit barrier whenever W4 is a `U` upper limit. Both fitted parameters ($T_{\rm exc}$, $\gamma = L_{\rm IR}/L_\star$) and `sed_ir_chi2` are saved in `results/*.csv`. Because single-temperature blackbody models yield large `sed_ir_chi2` across most of the sample (e.g., 25-90 for Hephaistos D-F and >150 for many fresh stars), fitted $T_{\rm exc}$ and $\gamma$ values are indicative summaries only, not physical temperature determinations.

---

## 2. Part A1: Audit of All 10 Project Hephaistos Candidates (A-J)

| Cand. | Gaia DR3/DR4 ID | Dist (pc) | W3/W4 SNR | CatWISE $\chi^2_{\rm PM}$ ($p$) | Hard Archival Vetoes | Informational Flags / Deep-Catalog Context | Status |
|---|---|---:|---:|---:|---|---|---|
| **A** | `3496509309189181184` | 144.2 | 22.6 / 16.4 | 1.59 (0.450) | RACS-low (3.61"), RACS-mid (1.05"), RACS-high (1.99") | `DR4_VAR(SOLARLIKE)`; identical to `Fresh_159` | **VETOED (Radio)** |
| **B** | `4843191593270342656` | 213.6 | 13.9 / 3.8 | 16.05 (0.0003) | RACS-low (0.41"), RACS-mid (3.05"), RACS-high (2.23") | CatWISE PM tension (orthogonal to star PM) | **VETOED (Radio)** |
| **C** | `4649396037451459712` | 220.1 | 10.5 / 5.0 | 5.18 (0.075) | 3 DR4 neighbors in 12.5" (min 7.38"); Ren+2026 3.5" NIR interloper | None | **VETOED (Blend)** |
| **D** | `2660349163149053824` | 213.0 | 10.4 / 4.8 | 12.86 (0.0016) | **NEW: LoTSS DR3 `ILTJ232751.20+050628.0` (2.37" NW, 1.77 mJy, 8.26$\sigma$ peak)** | **Suggestive radio match** (Section 2.1; W3 centroid lies NE) | **SUGGESTIVE RADIO (NEW)** |
| **E** | `3190232820489766656` | 276.0 | 10.3 / 3.6 | 4.75 (0.093) | None (Dec = -10.91 deg: outside LoTSS DR3) | 2 other VHS sources (7.5", 9.9"); Ren+2026 note 1.15" W3 offset | **UNRESOLVED (SURVIVES)** |
| **F** | `2956570141274256512` | 268.3 | 5.7 / 4.5 | 0.48 (0.788) | None (Dec = -25.19 deg: outside LoTSS DR3) | `DR4_VAR(SOLARLIKE)`; 4 other DES (8.09-12.00") / 2 other VHS sources | **UNRESOLVED (SURVIVES)** |
| **G** | `2644370304260053376` | 252.0 | 5.0 / 3.5 | 6.12 (0.047) | VLASS (6.40") + LoTSS DR3 (6.23") + RACS/NVSS/FIRST confirmed AGN | `DR4_VAR(SOLARLIKE)` | **VETOED (Radio AGN)** |
| **H** | `2437221214075471744` | 271.7 | 2.4 / 3.3 | 0.35 (0.840) | Marginal `W3 SNR = 2.4` (< 3.5) | Weak detection (not proven contamination) | **VETOED (Low SNR)** |
| **I** | `3854090071297359616` | 169.7 | 2.4 / 3.3 | 3.01 (0.222) | Marginal `W3 SNR = 2.4` + 1 DR4 neighbor (11.53") | `DR4_VAR(untyped)`; weak detection | **VETOED (Low SNR + NB)** |
| **J** | `651765552072217216` | 292.1 | 2.2 / 2.8 | 0.02 (0.990) | Marginal `W3 SNR = 2.2` (< 3.5) | `DR4_VAR(untyped)`; weak detection | **VETOED (Low SNR)** |

### 2.1 Detailed Assessment of Candidate D (`Gaia DR3/DR4 2660349163149053824`)

LOFAR LoTSS DR3 (`J/A+A/707/A198/lotssdr3`) reveals a previously unreported 144 MHz radio source, **`ILTJ232751.20+050628.0`** (`RA = 351.96335 deg, Dec = +5.10780 deg`), located **2.37 arcsec north-west** of Candidate D (`SpeakTot = 1.769 mJy`, `Speak = 0.943 mJy/beam`, `Islrms = 0.114 mJy/beam`, **8.26 sigma peak**). From the archived 30-arcmin LoTSS DR3 control cone (`raw_sources/lotss_dr3_cone_30arcmin_hephaistos_d.csv`: `344` total sources = `438.0 deg^-2`; `137` sources with `SpeakTot >= 1.76895 mJy` = `174.4 deg^-2`), the local empirical Poisson chance-alignment probability within 2.37" is **$p_{\rm all} = 0.00060$ (0.060%)** for any LoTSS source and **$p_{\ge} = 0.00024$ (0.024%)** for a source at least as bright (these are local chance-alignment rates, distinct from posterior contamination or survey-wide false-alarm probabilities).

**Caveats (Why D Is Classified as Suggestive, Not Conclusively Debunked):**
- **Directional tension with W3:** Ren et al. (2026) measure Candidate D's AllWISE W3 centroid to the **north-east** (`+1.25", +0.43"` — though their control-star test does not find this W3 offset statistically significant), placing it **3.09"** from the north-west LoTSS peak (`-1.36", +1.95"`), while W4 (`±1.8"`) is compatible with either position and Legacy DR10 shows a faint extended source to the south-east.
- **Radio morphology & CatWISE PM:** At peak SNR 8.26, `ln(S_tot/S_peak) = 0.63` does not independently establish resolved extragalactic morphology without higher-resolution imaging. Likewise, Candidate D's CatWISE2020 PM discrepancy ($\chi^2_{\rm PM} = 12.86$, $p = 0.0016$) cannot physically be driven by a 179 K excess (which emits negligibly at W1/W2). High-resolution radio + MIR imaging (e.g., VLA/e-MERLIN + JWST/MIRI) is needed to test whether `ILTJ232751.20+050628.0`, the SE Legacy source, or the star produces the W3/W4 excess.

---

## 3. Part A2: Audit of All 53 Contardo & Hogg (2024) FGK Candidates

Contardo & Hogg (2024) targeted W1/W2 excesses rather than W3/W4 Dyson-sphere SEDs. Under our uniform hard archival vetoes:
- **40 / 53 (75.5%)** fail hard vetoes (22 `W3 SNR < 3.5`, 15 Gaia DR4 12.5" beam neighbors, **10 explicit radio counterparts** including 4 newly detected in LOFAR LoTSS DR3 [`Contardo_12`, `32`, `43`, `53`], 2 Gaia DR4 NSS binaries, 2 `DR4 RUWE >= 1.2`, 2 AllWISE `nb > 1` blends).
- **13 / 53 (24.5%)** survive hard vetoes across all W4. Eleven of the 53 candidates have `W4 SNR >= 3.5`, and **1 / 53** (`Contardo_50` = `Gaia DR3 2942418533272205312`, `W3/W4 SNR = 63.9/20.9`, $T_{\rm exc} = 385\text{ K}$, $\gamma = 0.031$, `sed_ir_chi2 = 4.67`) survives both hard vetoes and dual-band `W4 >= 3.5` — matching the known Moor et al. (2021) extreme debris disk noted in Contardo & Hogg (2024).

---

## 4. Part B: Fresh 150-pc Gaia DR3/DR4 x AllWISE Sample (`158,870` Stars)

We queried ESA Gaia DR3 x AllWISE for quiet, isolated stars within 150 pc (`parallax >= 6.6667`, `parallax/err > 10`, `|b| > 20 deg`, `DR3 RUWE < 1.2`, `non_single_star = 0`, `M_G > 2`, `0.5 <= BP-RP <= 4.5`, 1-to-1 AllWISE `cc_flags = '0000'`, `ext_flag = 0`, `W3 SNR >= 5`), yielding **`158,870`** WISE-selected parent stars:

- **`331`** stars have `W1 - W3 > 1.5` mag, of which **`92 / 331` (27.8%)** survive automated hard vetoes (`81 / 331` if H$\alpha$ emission is also vetoed).
- **`136`** stars have dual-band detections (`W3 SNR >= 5` and `W4 SNR >= 3.5`), of which **`112 / 136` (82.4%)** fail automated hard vetoes (non-exclusive: 68 DR4 12.5" beam neighbors, 65 DR4 YSOs, 34 known Cotten & Song disks / Zari PMS stars, 12 explicit radio counterparts, 9 AllWISE blends, 8 DR4 NSS binaries, 1 `DR4 RUWE >= 1.2`), leaving **`24 / 136` (17.6%)** dual-band hard survivors (**`15 / 136`**, 11.0%, unflagged for H$\alpha$ emission — 7 measured non-significant and 8 lacking Gaia H$\alpha$ measurements — if the 9 stars with `H-alpha > 3 sigma` emission are also excluded).
- **`Fresh_172` (`Gaia DR3 4667227504707875712`, 102.1 pc, `W3/W4 SNR = 12.5/7.2`)** is flagged within our 12" radio search cone by **`RACS-MID J032834.1-692533`** (`0.59 mJy` at 1368 MHz, **8.48"** offset — note this lies outside the 6.0" W4 HWHM and 3.25" W3 HWHM, so physical association with the IR excess is not proven).
- **Archived DES DR2 / VHS DR5 / Herschel-PACS deep vetting (`raw_sources/deep_vetting_des_vhs_herschel.json`, all 29 targets: 24 dual-band hard survivors + Hephaistos D, E, F, Contardo_50, Fresh_172; strictly excluding self via `_r > 0.5"`):** Herschel/PACS 70 um returned **0 matches** for all 29 queried targets. Among the 24 dual-band hard survivors, 9 show Gaia H$\alpha$ emission (`>3 sigma`), 7 are measured without significant H$\alpha$ emission, and 8 lack Gaia H$\alpha$ measurements (`Fresh_006, 008, 012, 017, 022, 095, 185, 283`). Among the 15 H$\alpha$-unflagged dual-band hard survivors:
  - **Pleiades (M45) region (4 stars):** `Fresh_006`, `Fresh_012`, `Fresh_169`, `Fresh_239` (`RA ~ 56 deg, Dec ~ +23.8 deg, d = 135-140 pc`; plus `Fresh_029`, `Fresh_238` among the 9 H$\alpha$-flagged stars).
  - **Foreground star projected toward Orion A (1 star):** `Fresh_047` (`d = 146.1 pc` vs. Orion A at ~400 pc; background dust projection hypothesis, not a physical Orion A member).
  - **Bright saturated / W1-censored stars with poor single-BB fits (2 stars):** `Fresh_027` (`d = 14.3 pc`, W1 flag `U`, `sed_ir_chi2 = 297`) and `Fresh_224` (W1 flag `U`, `sed_ir_chi2 = 162`).
  - **Fields with distinct (`_r > 0.5"`) DES DR2 / VHS DR5 neighbors within 12" (5 stars):** `Fresh_008` (3 VHS), `Fresh_017` (6 VHS), `Fresh_022` (2 DES), `Fresh_153` (2 DES, 2 VHS), `Fresh_185` (3 DES incl. `r=19.96` galaxy at 6.0", 1 VHS). Note that faint nearby sources do not by themselves prove contamination, and `Hephaistos_F` similarly has 4 distinct DES (8.09-12.00") / 2 VHS sources.
  - **Unexplained dual-band survivors with 0 distinct DES/VHS neighbors in our archive (3 non-H$\alpha$ stars):** `Fresh_051` (`99.4 pc, Dec = -58.4 deg`), `Fresh_095` (`83.7 pc, Dec = -38.3 deg`), and `Fresh_283` (`123.5 pc, Dec = -17.4 deg`), all in the Southern sky where empty DES/Herschel returns do not imply survey coverage.

---

## 5. Limitations & Reproduction

- **Conditional Survival Counts Only:** The 158,870-star parent denominator is an archived Gaia TAP aggregate count of a WISE-flux-censored subsample; we did not run injection-recovery completeness or apply identical vetoes to all 158,870 parent stars, so we claim no population occurrence upper limit.
- **One-Command Independent Verification:** Install dependencies from `requirements.txt` (`pip install -r requirements.txt` or `uv pip install -r requirements.txt`) and run `python3 verify_all.py` (using that environment's Python) to independently recompute every per-source hard-veto decision, LoTSS DR3 chance-alignment probability, CatWISE2020 2-DOF $\chi^2_{\rm PM}$, AllWISE `ph_qual` upper-limit count, `Hephaistos_A == Fresh_159` identity, and 29-target deep-vetting integrity directly from `raw_sources/`.
