# aliens: Open-Science Alien-Life, Technosignature & Biosignature Audits

This repository is the central hub indexing **43 reproducible open-science releases** on alien-life claims, technosignature searches, Solar System and exoplanet biosignature reanalyses, and blind NASA Earth-flyby positive controls.

Existing standalone public repositories stay live at their original URLs so published links and Zenodo DOIs remain intact. Going forward, new alien-life and SETI studies will be added as subfolders inside this hub repository.

---

## Summary of Verified Totals

Across all 43 indexed releases (December 2026), **0 extraterrestrial life or technology signals were confirmed**:

- **1,001,833** single-exposure DESI DR1 spectra searched for continuous-laser lines (`236,840` stars; `0` compelling technosignatures).
- **7,568,652,529** ZTF DR23 rows searched for deep, long fades (`1` new fading-star candidate, nature undetermined — astrophysical, not an alien claim).
- **210,477** GALAH DR4 dwarfs (`27,097` with sufficient heavy-element coverage) searched for nuclear fission-product "salted star" patterns (`0` candidates).
- **60,518** ESA Gaia DR3 Solar System Object reflectance spectra checked for spacecraft materials (`0` surviving candidates) and **24,264** Gaia DR3 SSO transits (`608` asteroids) checked for specular glints (`0` consensus candidates).
- **19,804** clean FGK main-sequence stars within 100 pc searched for partial Dyson-sphere waste heat (`0` unvetoed survivors; 95% CL upper limit `< 1.51–1.54e-4`), plus **3,309** non-Bulge 100 pc solar analogs tracked over 24.75 years between Hipparcos and Gaia DR3 (`0` slow faders).
- **14,545** joined Gaia DR3 + NEOWISE + Nesvorny V3.0 asteroids tested for metal-rich family mining depletion (calibrated null, `BF_01 = 5.6–7.1`), plus **642** JPL SBDB asteroids with non-gravitational fits (`0` compelling artificial objects).
- **8,119** Gaia DR3 stars within 30 pc cross-matched with Fermi-LAT 4FGL-DR4 for antimatter pion-bump gamma-ray sources (`0` surviving candidates).
- **698** Breakthrough Listen Exotica sidereal targets audited across Gaia DR3 + AllWISE/2MASS (`0` unexplained Galactic technosignatures).
- **67** published alien-life claims and signals audited in the 12–13 Dec synthesis (`59` Breakthrough Listen radio SOIs with `37` scorable, `24` infrared-excess claims, `3I/ATLAS` & `1I/'Oumuamua`), plus **107,875** 1950s Palomar (POSS-I) plate transients, **228** Borra & Trottier (2016) stars (`105` re-checked in independent LAMOST/DESI/SDSS spectra), **50** highest-gamma G-HAT galaxies, **558** multi-planet systems, **484** ATNF field pulsars, **67** NANOGrav 15-year millisecond pulsars, **323** public JWST exoplanet spectra (`75` planets) for industrial gases, and **11** Solar Gravitational Lens focal lines.
- **11** Solar System & exoplanet biosignature and habitability reanalyses (Venus phosphine in JCMT & ALMA, Venus Akatsuki UV absorber, Mars methane in MSL & ExoMars TGO, Enceladus Cassini INMS plumes, Europa Galileo MAG & HST/Keck plumes, Titan atmospheric disequilibrium, JWST temperate sub-Neptunes including K2-18 b & TOI-270 d, HWO Tier-1 TESS flares, and white-dwarf water accretion) — **0 confirmed biological signals**.
- **3** blind NASA Earth-flyby positive controls (**DSCOVR EPIC**, **Galileo NIMS**, and **MESSENGER MDIS WAC**): the pipelines cleanly rejected abiotic Solar System controls (`0` false positives on Venus, Mercury, Jupiter, and the Moon) and recovered Earth's biological signals on DSCOVR EPIC (`lnBF = +337.65`) and Galileo NIMS (`7/8` unsaturated Earth cubes, `AUROC = 1.000`), while MESSENGER MDIS WAC detected strong physical vegetation red-edge (`+12.5%` to `+17.7%`) and H2O (`+32σ` to `+52σ`) on `4/4` full-disk Earth stacks while exposing a frozen-gate threshold calibration miss (`0/6` under 2-of-3 consensus).

---

## Section 1 — Claims Audits & Scorecards (10)

| Study | Sample / Scope | Plain-Language Verdict | Zenodo DOI |
|---|---|---|---|
| [`alien-life-claims-audit-2026`](https://github.com/rpinho/alien-life-claims-audit-2026) | 67 claims/signals checked 12–13 Dec 2026 (radio SOIs, IR excess, 3I/ATLAS) + DESI/ZTF summary | None of the audited claims held up (v1.1 corrects scope and credits). | [10.5281/zenodo.25153151](https://doi.org/10.5281/zenodo.25153151) |
| [`technosignature-claims-scorecard-2026`](https://github.com/rpinho/technosignature-claims-scorecard-2026) | 24 IR-excess / Dyson-sphere claims from Skydex, pharaouk ELGs, and X | 5 no excess at 5σ; remaining real excesses consistent with warm dust or contamination. | [10.5281/zenodo.25147066](https://doi.org/10.5281/zenodo.25147066) |
| [`breakthrough-listen-soi-rfi-battery-2026`](https://github.com/rpinho/breakthrough-listen-soi-rfi-battery-2026) | 59 published Breakthrough Listen radio SOIs (37 scorable in public data) | 23 RFI SECURE, 8 RFI LIKELY, 6 UNEXPLAINED under frozen rule (2 already called RFI by authors; 4 not re-detected). | [10.5281/zenodo.25146703](https://doi.org/10.5281/zenodo.25146703) |
| [`exotica-multimessenger-audit-2026`](https://github.com/rpinho/exotica-multimessenger-audit-2026) | 698 sidereal targets in Breakthrough Listen Exotica Catalog v20E (70 clean Galactic) | 0 unexplained Galactic technosignature anomalies (all 8 multi-detector triggers are known astrophysical objects). | [10.5281/zenodo.25161316](https://doi.org/10.5281/zenodo.25161316) |
| [`interstellar-orbit-check`](https://github.com/rpinho/interstellar-orbit-check) | 3I/ATLAS and 1I/'Oumuamua non-gravitational orbits + control objects | Consistent with natural outgassing; no artificial-object support (v1.1 credits Hibberd & Novella). | [10.5281/zenodo.25140777](https://doi.org/10.5281/zenodo.25140777) |
| [`jpl-sbdb-hyperbolic-nongrav-2026`](https://github.com/rpinho/jpl-sbdb-hyperbolic-nongrav-2026) | 97 hyperbolic (e >= 0.99) JPL SBDB objects with non-grav fits (incl. 1I, 2I, 3I) | None of 1I, 2I, or 3I is a population outlier; pure r^-2 fit is not unique to radiation pressure. | [10.5281/zenodo.25161082](https://doi.org/10.5281/zenodo.25161082) |
| [`vasco-possi-transient-tests-2026`](https://github.com/rpinho/vasco-possi-transient-tests-2026) | 107,875 POSS-I transients on 635 plates + 176 nuclear tests | Null on Earth-shadow deficit (p = 0.28), nuclear-test nights (p = 0.69), and alignments (v1.1 fixes UT plate dates). | [10.5281/zenodo.25160787](https://doi.org/10.5281/zenodo.25160787) |
| [`spherex-hephaistos`](https://github.com/rpinho/spherex-hephaistos) | 10 Project Hephaistos M-dwarf Dyson candidates (A–J), SPHEREx 0.75–5.0 um + 293 archive queries | 5 contaminated below 5 um (A, B, D, E, G; B is an AGN); C has external mid-IR prior; F, H, I, J unresolved at 12–22 um. | [10.5281/zenodo.25075224](https://doi.org/10.5281/zenodo.25075224) |
| [`tic-203332157-blind-ir-excess-check-2026`](https://github.com/rpinho/tic-203332157-blind-ir-excess-check-2026) | K dwarf TIC 203332157 (105 pc) vs 17,935 field dwarfs + 500 matched controls | 12 um (W3) excess is real (30.6σ, no contaminant > ~1.4"); 22 um (W4) fails frozen artifact rule; warm dust default. | [10.5281/zenodo.25213967](https://doi.org/10.5281/zenodo.25213967) |
| [`tic-203332157-midir-excess-audit-2026`](https://github.com/rpinho/tic-203332157-midir-excess-audit-2026) | Independent forensic audit of TIC 203332157 (WISEA J131338.96-193804.5) | Confirmed ~220–229 K, ~1.1% L* mid-IR excess on an old single star; hidden background blend < 0.5" remains open. | [10.5281/zenodo.25192322](https://doi.org/10.5281/zenodo.25192322) |

---

## Section 2 — Technosignature Searches (19)

| Study | Sample / Scope | Plain-Language Verdict | Zenodo DOI |
|---|---|---|---|
| [`desi-laser-line-search-2026`](https://github.com/rpinho/desi-laser-line-search-2026) | 1,001,833 single-exposure DESI DR1 spectra (236,840 stars) + 159,819 sky fibers | No compelling evidence of continuous-laser technosignatures (bright-star excess concentrated in 3 backup exposures). | [10.5281/zenodo.25151007](https://doi.org/10.5281/zenodo.25151007) |
| [`borra-trottier-modulations-recheck-2026`](https://github.com/rpinho/borra-trottier-modulations-recheck-2026) | 105 of 228 Borra & Trottier (2016) stars in LAMOST DR10 (58), DESI (26), and repeat SDSS (52) | Null: no excess at the claimed 1.6465e-12 s delay in independent spectra (LAMOST p = 0.999, DESI p = 0.68, SDSS p = 0.13). | [10.5281/zenodo.25212044](https://doi.org/10.5281/zenodo.25212044) |
| [`galah-salted-stars-2026`](https://github.com/rpinho/galah-salted-stars-2026) | 210,477 GALAH DR4 F8–K5 dwarfs (27,097 with 12-element fission-test coverage) | Null: 0 dwarfs show a U-235/Pu-239 fission-product abundance pattern (max LR 14.4 vs null threshold 17.0). | [10.5281/zenodo.25212322](https://doi.org/10.5281/zenodo.25212322) |
| [`dyson-100pc-gaia-allwise-2026`](https://github.com/rpinho/dyson-100pc-gaia-allwise-2026) | 19,804 clean FGK main-sequence stars within 100 pc (from 53,850 Gaia+AllWISE matches) | Clean null: 0 / 19,804 unvetoed partial Dyson-sphere candidates (95% CL upper limit < 1.51–1.54e-4). | [10.5281/zenodo.25159814](https://doi.org/10.5281/zenodo.25159814) |
| [`ghat-waste-heat-audit-2026`](https://github.com/rpinho/ghat-waste-heat-audit-2026) | 50 highest-gamma G-HAT galaxies (Griffith et al. 2015 Table 6) | Clean null: 0 / 50 Type-III Kardashev waste-heat anomalies (both pipeline survivors are known starburst/IRAS galaxies). | [10.5281/zenodo.25158971](https://doi.org/10.5281/zenodo.25158971) |
| [`jwst-industrial-gases-2026`](https://github.com/rpinho/jwst-industrial-gases-2026) | 323 public JWST exoplanet spectra (75 planets, 649 tests) for NO2, CFC-11/12, CF4, NF3, SF6 | Clean null: 0 industrial-gas candidates; per-planet 95% upper limits published. | [10.5281/zenodo.25191852](https://doi.org/10.5281/zenodo.25191852) |
| [`fermi-30pc-antimatter-seti-2026`](https://github.com/rpinho/fermi-30pc-antimatter-seti-2026) | 8,119 clean Gaia DR3 stars within 30 pc vs Fermi-LAT 4FGL-DR4 | Clean null: 0 / 8,119 pion-bump gamma-ray matches (95% CL upper limit < 5.22e-4). | [10.5281/zenodo.25162624](https://doi.org/10.5281/zenodo.25162624) |
| [`pulsar-spinup-census-2026`](https://github.com/rpinho/pulsar-spinup-census-2026) | 484 ATNF v2.9.0 field pulsars across 3 Galactic potentials | Null: no field pulsar shows an unexplained spin-up passing all pre-registered checks (1 known wide binary, 1 unresolved). | [10.5281/zenodo.25161638](https://doi.org/10.5281/zenodo.25161638) |
| [`nanograv-15yr-beacon-search-2026`](https://github.com/rpinho/nanograv-15yr-beacon-search-2026) | 67 / 68 NANOGrav 15-year millisecond pulsars (v2.1.0) | Clean null: 0 artificial harmonic-comb, chirp, pulse-train, or prime-interval timing beacons (median 95% UL 232.5 ns). | [10.5281/zenodo.25159356](https://doi.org/10.5281/zenodo.25159356) |
| [`ztf-optical-flash-seti-2026`](https://github.com/rpinho/ztf-optical-flash-seti-2026) | 200 public ZTF / ANTARES alert loci + Gaia DR3 / Pan-STARRS DR2 vetting | Clean null: 0 / 200 repeating fast optical flash or orphan transient candidates survive physical vetting. | [10.5281/zenodo.25159909](https://doi.org/10.5281/zenodo.25159909) |
| [`kepler-bright-f-dippers-2026`](https://github.com/rpinho/kepler-bright-f-dippers-2026) | 25 bright F-type Kepler DR25 stars (Q0–Q17) + Boyajian's Star positive control | Clean null: 0 / 25 Boyajian-class dipper analogs; KIC 8462852 positive control cleanly recovered. | [10.5281/zenodo.25163987](https://doi.org/10.5281/zenodo.25163987) |
| [`hipparcos-gaia-100pc-faders-2026`](https://github.com/rpinho/hipparcos-gaia-100pc-faders-2026) | 3,309 non-Bulge 100 pc solar analogs (from 20,874 Hipparcos–Gaia DR3 matches, 24.75 yr) | Clean null: 0 slow-fading solar analogs (95% CL upper limit < 0.091%). | [10.5281/zenodo.25163598](https://doi.org/10.5281/zenodo.25163598) |
| [`catwise-sgl-focal-lines-2026`](https://github.com/rpinho/catwise-sgl-focal-lines-2026) | 11 Solar Gravitational Lens focal lines (28,818 CatWISE2020 sources vs 56,228 off-line) | Clean null: 0 surviving SGL thermal probe candidates (both raw hits falsified as deblending/PM artifacts). | [10.5281/zenodo.25163331](https://doi.org/10.5281/zenodo.25163331) |
| [`gaia-sso-spacecraft-colors-2026`](https://github.com/rpinho/gaia-sso-spacecraft-colors-2026) | 60,518 ESA Gaia DR3 Solar System Object reflectance spectra (53,344 quality-eligible) | Clean null: 0 spacecraft-material candidates (both raw survivors refuted as hydrated carbonaceous asteroids). | [10.5281/zenodo.25163258](https://doi.org/10.5281/zenodo.25163258) |
| [`gaia-sso-specular-glints-2026`](https://github.com/rpinho/gaia-sso-specular-glints-2026) | 24,264 ESA Gaia DR3 SSO transits across 608 asteroids (344 primary) | Clean null: 0 / 344 primary and 0 / 608 exploratory consensus single-transit specular glint candidates. | [10.5281/zenodo.25163690](https://doi.org/10.5281/zenodo.25163690) |
| [`asteroid-mining-depletion-2026`](https://github.com/rpinho/asteroid-mining-depletion-2026) | 14,545 joined Gaia DR3 + NEOWISE + Nesvorny V3.0 Main-Belt asteroids | Calibrated null: no depletion of metal-rich asteroids in older families (BF_01 = 5.6–7.1). | [10.5281/zenodo.25165630](https://doi.org/10.5281/zenodo.25165630) |
| [`asteroid-area-to-mass-census-2026`](https://github.com/rpinho/asteroid-area-to-mass-census-2026) | 642 JPL SBDB asteroids with non-gravitational fits (23 A1, 637 A2) | No compelling artificial object (flagged objects are 1 active comet and published dark comets). | [10.5281/zenodo.25159253](https://doi.org/10.5281/zenodo.25159253) |
| [`resonant-chain-sequence-search-2026`](https://github.com/rpinho/resonant-chain-sequence-search-2026) | 558 multi-planet systems (from 1,744 Exoplanet Archive/KOI/TOI systems) vs 202 OEIS sequences | Null: no system unexplained (3 threshold matches are ordinary natural resonant chains). | [10.5281/zenodo.25161944](https://doi.org/10.5281/zenodo.25161944) |
| [`deep-dimmers-ztf-2026`](https://github.com/rpinho/deep-dimmers-ztf-2026) | 7,568,652,529 ZTF DR23 rows searched for >= 1 mag, >= 10 d two-band fades | 1 new fading-star candidate (`Gaia DR4 1842873159934811136`); astrophysical nature undetermined, needs a spectrum (not an alien claim). | [10.5281/zenodo.25142129](https://doi.org/10.5281/zenodo.25142129) |

---

## Section 3 — Solar System & Exoplanet Biosignatures & Habitability (11)

| Study | Sample / Scope | Plain-Language Verdict | Zenodo DOI |
|---|---|---|---|
| [`venus-phosphine-frozen-family-2026`](https://github.com/rpinho/venus-phosphine-frozen-family-2026) | Public JCMT 2017 and ALMA 2019 Venus 266.94 GHz cubes (648–1,296 frozen pipeline configs) | No robust PH3 detection in either dataset (ALMA median z = 0.67; JCMT median z = -0.59, sensitivity-limited). | [10.5281/zenodo.25192116](https://doi.org/10.5281/zenodo.25192116) |
| [`venus-phosphine-alma-qa3-2026`](https://github.com/rpinho/venus-phosphine-alma-qa3-2026) | Official ALMA 2019 QA3 recalibrated Venus SPW25 cube (3 independent estimators) | No statistically significant PH3 absorption (calibrated SNR -0.52σ to +1.38σ; 95% UL 1.54–5.28 ppb). | [10.5281/zenodo.25159245](https://doi.org/10.5281/zenodo.25159245) |
| [`venus-akatsuki-uvi-absorber-2026`](https://github.com/rpinho/venus-akatsuki-uvi-absorber-2026) | 38 paired JAXA Akatsuki UVI L3b maps (283 nm & 365 nm, 19 orbits, 44,730 cells) | Equatorial afternoon brightening (+4.4% to +7.1%, lag ~8.5 hr) matches abiotic photochemistry/convection; no evidence for aerial biology. | [10.5281/zenodo.25167840](https://doi.org/10.5281/zenodo.25167840) |
| [`mars-methane-msl-tgo-2026`](https://github.com/rpinho/mars-methane-msl-tgo-2026) | 22 enriched MSL Curiosity SAM-TLS L2 sols + ExoMars TGO upper limits | No single physical model explains all data; exposes 100% daytime foreoptics pressure collinearity and `2g` vs `e` line discrepancy. | [10.5281/zenodo.25158957](https://doi.org/10.5281/zenodo.25158957) |
| [`enceladus-inms-methanogenesis-2026`](https://github.com/rpinho/enceladus-inms-methanogenesis-2026) | Cassini INMS L1A plume data (E14, E17, E18 closed-source; E21 open-source) | Pre-registered methanogenesis energy verdict is inconclusive (ΔG = -74 kJ/mol, 95% CI -129 to +7); H2 uncertain by ~10x. | [10.5281/zenodo.25191905](https://doi.org/10.5281/zenodo.25191905) |
| [`enceladus-plume-inms-2026`](https://github.com/rpinho/enceladus-plume-inms-2026) | 8 Cassini INMS Enceladus flybys (E2–E21, L1A spectra) | Separates Ti-wall H2 artifact (53.8σ velocity rise) from wall-free E21 H2/H2O (0.315%); H2S < 5 ppm, PH3 < 6 ppm. | [10.5281/zenodo.25159210](https://doi.org/10.5281/zenodo.25159210) |
| [`europa-plume-galileo-hst-2026`](https://github.com/rpinho/europa-plume-galileo-hst-2026) | 7 NASA PDS Galileo MAG flybys + 34 UV/IR HST/Keck plume epochs | No orbital tidal-phase lock (BF_apo,0 = 0.638, p = 0.191); Galileo E12 & E26 magnetic anomalies confirmed with low-altitude ionosphere caveat. | [10.5281/zenodo.25159372](https://doi.org/10.5281/zenodo.25159372) |
| [`titan-atmospheric-disequilibrium-2026`](https://github.com/rpinho/titan-atmospheric-disequilibrium-2026) | Cassini-Huygens H2, C2H2, and C2H6 vertical profiles | No statistically significant evidence for a biological/catalytic surface sink once K_zz and cross-instrument offsets are free (H2 lnB_10 = -0.344). | [10.5281/zenodo.25161034](https://doi.org/10.5281/zenodo.25161034) |
| [`jwst-exoplanet-disequilibrium-2026`](https://github.com/rpinho/jwst-exoplanet-disequilibrium-2026) | Temperate JWST sub-Neptunes/super-Earths (K2-18 b, TOI-270 d, LHS 1140 b, GJ 9827 d) + WASP-39 b control | WASP-39 b control passes; K2-18 b shows CH4 (2.5–4.6σ) but weak CO2 (< 3σ); TOI-270 d CH4+CO2 is reduction-dependent & abiotic; no biosignature pair. | [10.5281/zenodo.25164112](https://doi.org/10.5281/zenodo.25164112) |
| [`hwo-tier1-tess-flares-2026`](https://github.com/rpinho/hwo-tier1-tess-flares-2026) | 46 / 47 NASA ExEP Habitable Worlds Observatory Tier-1 stars (234 TESS sectors, 5,272 star-days) | Habitability census: 32 quiet stars; highest Tier-1 flare-only atmospheric escape is 0.298 Earth-atm/Gyr (HD 10361). | [10.5281/zenodo.25166519](https://doi.org/10.5281/zenodo.25166519) |
| [`wd-water-accretion-2026`](https://github.com/rpinho/wd-water-accretion-2026) | 47 clean metal-polluted white dwarfs (PEWDD + Koester 2020/2013) | Strict Koester 2020 in-grid sample (N = 40) is indistinguishable from dry asynchronous settling (lnBF_10 = -0.68); full N = 47 signal driven by 7 hot DAs. | [10.5281/zenodo.25165028](https://doi.org/10.5281/zenodo.25165028) |

---

## Section 4 — Blind Earth-Life Positive Controls (3)

To verify that our pre-registered blind pipelines can actually detect life when it is present — and reject abiotic planets when it is not — we ran three independent benchmarks on real NASA spacecraft Earth-flyby and Earth-observation data:

| Study | Spacecraft & Sample | Plain-Language Verdict | Zenodo DOI |
|---|---|---|---|
| [`dscovr-epic-earth-biosignature-2026`](https://github.com/rpinho/dscovr-epic-earth-biosignature-2026) | 144 NASA DSCOVR EPIC 2016 Earth granules (777,178 sunlit pixels) + Jupiter & Moon abiotic controls | **Life detected:** seasonal vegetation red-edge (peak July 8, p_perm = 0.0005) + O2-A/O2-B (Z_sys = 14.0 / 8.2) yield `lnBF = +337.65` (`BIOSIGNATURE_STRONG`); 100% rejection of Jupiter & Moon. | [10.5281/zenodo.25165576](https://doi.org/10.5281/zenodo.25165576) |
| [`galileo-nims-earth-biosignature-2026`](https://github.com/rpinho/galileo-nims-earth-biosignature-2026) | 23 NASA PDS Galileo NIMS 408-band cubes (9 Earth, 7 Venus, 7 Moon) | **Life detected:** `7/8` unsaturated Earth cubes pass 2-of-3 consensus (`8/8` Model A, `AUROC = 1.000`); `0/7` Venus and `0/7` Moon false positives. | [10.5281/zenodo.25166492](https://doi.org/10.5281/zenodo.25166492) |
| [`messenger-mdis-earth-biosignature-2026`](https://github.com/rpinho/messenger-mdis-earth-biosignature-2026) | 231 NASA PDS MESSENGER MDIS WAC flyby frames (6 Earth, 6 Venus, 6 Mercury, 3 Moon stacks) | **Physical signal detected, frozen gate missed:** `4/4` full-disk Earth stacks show strong `+12.5%..+17.7%` red-edge and `+32σ..+52σ` H2O with `0/15` abiotic FPs, but strictly frozen 2-of-3 consensus scored `0/6` Earth (Model A `1/6`), documented as an honest threshold-calibration lesson. | [10.5281/zenodo.25167507](https://doi.org/10.5281/zenodo.25167507) |

---

## Scope, Caveats & Credits

- **"None held up" is not "we proved we are alone."** Every study here bounds a specific channel, dataset, sensitivity floor, and pre-registered hypothesis. Null results narrow parameter space; they do not rule out life or technology outside those limits.
- **Not peer-reviewed.** Each release passed internal pre-registration (`FREEZE.md`) and independent blind `CLEAN_ROOM` AI refereeing, with corrections and self-falsifications logged in public version histories (e.g., v1.1 scope/date/credit fixes in `alien-life-claims-audit-2026`, `interstellar-orbit-check`, and `vasco-possi-transient-tests-2026`). External peer review by domain specialists is welcome.
- **Credits.** Full credit belongs to the original discoverers, claimants, and public archive teams whose data and problem statements made these checks possible, including SETI Commons, Breakthrough Listen, Project Hephaistos (Suazo et al.), G-HAT (Griffith et al.), VASCO, NASA PDS, NASA Exoplanet Archive, NASA ASDC, ESA Gaia, DESI, ZTF/ANTARES, GALAH, LAMOST, SDSS, JAXA DARTS, ALMA, JCMT, JWST, TESS, Kepler, Fermi-LAT, NANOGrav, and ATNF.

## Authorship & AI-Assistance Disclosure

Directed by Ricardo Pinho ([ORCID: 0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599)); analyses and blind referee checks conducted with AI agents across Claude and Gemini/Antigravity lanes. Not peer-reviewed.

## License

Code and hub documentation are released under the [MIT License](LICENSE). Individual archived releases and Zenodo deposits carry their own stated licenses (typically MIT for code and CC-BY-4.0 for data/reports).
