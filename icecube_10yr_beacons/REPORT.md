# Exploratory Search for TeV Neutrino Beacons Toward Nearby Stars (< 50 pc) and the Earth Transit Zone Using 10 Years of Public IceCube Track Data

**Date:** 2026-12-27 (Revision 4.2, post-Round-4.1 dual clean-room audit)  
**Lane:** `alien_icecube_beacons_1213` (`LEADS.md` #6)  
**Pre-registration & Classification:** Protocol pre-registered in `FREEZE.md` (Amendments A1-A6, SHA-256 recorded in `FREEZE.sha256` on 2026-12-13). **Confirmatory pre-registration compliance is explicitly withdrawn** because strict C1/C2 calibration gates did not all pass and protocol deviations occurred (Section 2.4); all results are presented as an **exploratory** analysis.  
**Verdict:** **NULL RESULT** (no compelling excess observed; complete 20-test x 10,000 common-sky joint global $p = 0.4770$ with Zhou & Beacom pair-merged events in T2 and band-exact energy lookup in T1; spatial-only fallback null; no individual star exceeds background after trials; nominal 90% CL band-aware Wilson-bounded Poisson-rate per-star upper limits reported, with 13 direct coverage experiments across 11 distinct $(\delta, \mu)$ combinations spanning 10 sky positions (all 11 in Python, plus 2 in compiled C) consistent with nominal $\ge 90\%$ coverage).

---

## 1. Executive Summary

We report an exploratory, dual-pipeline search (following the pre-registered `FREEZE.md` protocol with explicit deviations documented in Section 2.4) for continuous and time-clustered (doublet/multiplet) TeV neutrino beacons (Learned, Pakvasa & Zee 2009; Silagadze 2008) toward two nearby stellar catalogs using the 10-year IceCube all-sky point-source track release (`IceTracks-DR1`, 2008-2018; 1,134,450 events; 3,577.9 d livetime; `doi:10.21234/sxvs-mt83`):

1. **`S50` (Nearby Stars <= 50 pc):** 40,199 Gaia Catalogue of Nearby Stars (GCNS) members within 50 pc, merged at $0.1^\circ$ into 35,594 distinct sky positions.
2. **`ETZ` (Earth Transit Zone, primary):** 2,034 Kaltenegger & Faherty (2021) stars within 100 pc that can observe Earth transiting the Sun within +-5,000 yr, merged at $0.1^\circ$ into 1,717 distinct sky positions.

Key findings:

- **Real positive controls (C3 / A4) PASS in both independent pipelines** (deterministic seed archive in `results/positive_controls.json`):
  - **NGC 1068:** `pipeline_own` recovers $TS = 22.24$, $\hat{n}_s = 59.8$, $\hat{\gamma} = 3.39$, **$4.46\sigma$** calibrated ($0/5{,}000$ background scrambles, $Z_{\text{emp}} = 3.54\sigma$); `pipeline_skyllh` recovers $TS = 19.44$, $\hat{n}_s = 54.8$, $\hat{\gamma} = 3.16$, **$4.25\sigma$** calibrated ($0/2{,}000$, $Z_{\text{emp}} = 3.29\sigma$). Both clear the $\ge 3.1\sigma$ gate.
  - **TXS 0506+056:** `pipeline_own` recovers $TS = 12.37$, $\hat{n}_s = 11.4$, $\hat{\gamma} = 2.14$, **$3.38\sigma$** calibrated ($1/5{,}000$, $Z_{\text{emp}} = 3.35\sigma$); `pipeline_skyllh` recovers $TS = 13.31$, $\hat{n}_s = 10.1$, $\hat{\gamma} = 2.05$, **$3.40\sigma$** calibrated ($1/2{,}000$, $Z_{\text{emp}} = 3.09\sigma$). Both clear the $\ge 2.6\sigma$ gate.
- **Matched negative populations (C4, regenerated with final spherical A1 + band-exact `FastIceCube`):** Declination-matched 50-100 pc non-ETZ stars (`C50_100`) and random sky positions (`RAND`) all exceed $p_{\text{global}} > 0.01$ (`0.4815`, `0.4283`, `0.0480`, `0.6017`; `results/referee_fixes_r4.json`).
- **Primary joint common-sky unblinded result (ALL 20 tests evaluated on ALL 10,000 common event-level RA scrambles, `COMMON_SEED = 20261227`, exact spherical A1 on real and scrambled skies, band-exact smearing lookup in T1, Zhou & Beacom A3 pair-merged events throughout T2 with aligned event IDs across T1 and T2; archived in `results/referee_fixes_r4.json`):**
  - Smallest local $p$-value across the 20-test family (`S50` + `ETZ`, T1 stacked + T2 multiplets): $p_{\min,\text{local}} = 0.1220$ (`ETZ SUM_full`).
  - Joint 20-test common-sky global $p$-value: **$p_{\text{global}} = 0.4770$** (`ETZ` set $p = 0.3035$; `S50` set $p = 0.6059$).
  - All 8 stacked T1 energy-PDF tests yield $TS = 0.00$ ($p_{\text{local}} = 1.0000$), confirmed across all 4 `ETZ` stacks by `pipeline_skyllh` ($TS = 0.000$ for `E20_eq`, `E20_d2`, `E25_eq`, `E25_d2`).
  - **Spatial-only (`SP`) stacked robustness check:** also null on both catalogs (`ETZ_SP_eq` $TS = 0.013, p = 0.4146$; `ETZ_SP_d2` $TS = 0.000, p = 1.000$; `S50_SP_eq` $TS = 0.000, p = 1.000$; `S50_SP_d2` $TS = 0.014, p = 0.3383$). Note that `SP` also fails C2 bias gates (Section 2.4) and serves only as a limited stacked robustness check; the main search family and per-star limits retain the energy likelihood.
- **Per-star scan and nominal 90% CL band-aware Poisson-rate upper limits ($\gamma = 2.0$, $E_0 = 1\text{ TeV}$, regenerated with final band-exact `FastIceCube` and R4 Wilson-bounded 32-node calibrator):**
  - Top `S50` candidate: `Gaia EDR3 3640828731549972480` ($d = 22.02\text{ pc}$, $\delta = -6.00^\circ$), $TS = 13.33$, $\hat{n}_s = 20.2$, **$p_{\text{post}} = 0.5743$** (100 full-sky scrambles, background median $\max TS = 13.68$).
  - Top `ETZ` candidate: `Gaia EDR3 55978202851286144` ($d = 73.78\text{ pc}$, $\delta = +18.50^\circ$), $TS = 8.31$, $\hat{n}_s = 8.1$, **$p_{\text{post}} = 0.4633$** (2,000 full-sky scrambles, background median $\max TS = 8.10$).
  - Direct coverage checks comprised 13 experiments at 11 distinct $(\delta, \mu)$ combinations spanning 10 sky positions (all 11 evaluated in Python, with the 2 previously failing combinations additionally evaluated in compiled C; exact per-trial evaluation, no TS-grid approximation), including `Gaia EDR3 3603247011795346560` ($\delta = -18.197682^\circ, \mu = 10$: `91.27%` Python, `90.87%` compiled C; 3,000 trials each) and `Gaia EDR3 3294429586086462848` ($\delta = +10.150264^\circ, \mu = 14$: `92.40%` Python, `92.75%` compiled C; 2,000 trials each). Observed coverage ranged from `90.87%` to `96.90%` (Section 5.1).
  - Median of per-star Poisson-rate 90% CL differential flux limits $E^2 dN/dE$ at 1 TeV: **$1.23 \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$** for `S50` ($q_{10} = 5.19 \times 10^{-13}$, $q_{90} = 9.23 \times 10^{-12}$) and **$7.91 \times 10^{-13}\text{ TeV cm}^{-2}\text{ s}^{-1}$** for `ETZ` ($q_{10} = 4.83 \times 10^{-13}$, $q_{90} = 3.34 \times 10^{-12}$).
  - Median of per-star Poisson-rate 90% CL isotropic-equivalent differential TeV luminosities $4\pi d^2 (E^2 dN/dE)$ at 1 TeV: **$3.60 \times 10^{29}\text{ erg s}^{-1}$** ($3.60 \times 10^{22}\text{ W}$; tightest star $2.96 \times 10^{26}\text{ erg s}^{-1}$) for `S50`, and **$1.03 \times 10^{30}\text{ erg s}^{-1}$** ($1.03 \times 10^{23}\text{ W}$; tightest star $5.19 \times 10^{26}\text{ erg s}^{-1}$) for `ETZ`.
  - Stacked Poisson-rate 90% CL total flux limits ($\gamma = 2.0$, first-order two-endpoint MC uncertainty propagation):
    - `ETZ` equal: $\mu_{90} = 70.3 \pm 2.0$, $E^2 dN/dE_{\text{tot}} = (6.48 \pm 0.18) \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$ (100 Poisson trials/point).
    - `ETZ` $1/d^2$: $\mu_{90} = 22.0 \pm 5.7$, $E^2 dN/dE_{\text{tot}} = (1.55 \pm 0.40) \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$ (100 Poisson trials/point).
    - `S50` equal: $\mu_{90} = 1{,}177.8 \pm 68.7$, $E^2 dN/dE_{\text{tot}} = (1.31 \pm 0.08) \times 10^{-10}\text{ TeV cm}^{-2}\text{ s}^{-1}$ (50 Poisson trials/point).
    - `S50` $1/d^2$: $\mu_{90} = 311.1 \pm 31.5$, $E^2 dN/dE_{\text{tot}} = (3.52 \pm 0.36) \times 10^{-11}\text{ TeV cm}^{-2}\text{ s}^{-1}$ (50 Poisson trials/point).

---

## 2. Data, Target Catalogs, Pipelines, and Protocol Deviations

### 2.1 IceCube 10-Year Public Track Release
We use the official IceCube 2008-2018 all-sky point-source track dataset (`IC40`, `IC59`, `IC79`, `IC86_I`, and `IC86_II` through `IC86_VII`; 1,134,450 track events; 3,577.9 days total good-run uptime) together with its public effective areas, smearing matrices, and good-run lists (`scripts/load_icecube.py --selftest` passes; per-season counts match Abbasi et al. 2021 Table I).

Per Amendments A1 and A3:
- **A1 (coincident track pairs):** In `T2`, any two events within $|\Delta t| < 1\text{ s}$ and spherical angular separation $< 1^\circ$ are collapsed to a single event (keeping the smaller angular error). Both real and scrambled skies apply the identical spherical angular-separation rule (`scripts/fast_psllh.c`, verified on both `scramble=0` and genuine `scramble=1` paths in `pipeline_own/tests/test_ul_strict_gt.py`).
- **A3 (Zhou & Beacom 2022 double-counted muons):** The 19 confirmed double-counted single-muon pairs (38 tracks) from Zhou & Beacom (PRD 105, 093005, 2022) are merged using spherical mean direction and summed linear energy $\log_{10}(10^{\log_{10} E_1} + 10^{\log_{10} E_2})$ (following the published corrected-dataset description), retaining the smaller angular error (this lane's choice, since the published description specifies direction averaging and energy summing; `build_a3_merged_data` in `scripts/run_referee_fixes_r3.py`). These pair-merged events are used throughout primary `T2` calibration, observed statistics, and all 10,000 common-sky background trials while keeping event indices aligned with `T1` so every surviving event receives the identical scrambled RA across `T1` and `T2`. In `T1`, original, track-deletion, and pair-merged datasets all yield $TS = 0.00$ across all 8 stacked tests.

### 2.2 Target and Control Catalogs (Amendment A6)
All catalogs were built blind from VizieR and published tables (`scripts/build_targets.py`, SHA-256 hashes in `data/targets/targets_summary.json`), with friends-of-friends merging at $0.1^\circ$ (brightest $G$-band representative):

| Catalog | Role | Raw Stars | Merged Positions ($0.1^\circ$) | Source |
|---|---|---:|---:|---|
| `S50` | Primary | 40,199 | 35,594 | GCNS `J/A+A/649/A6` (`Dist50 <= 50 pc`, `GCNSprob >= 0.38`) |
| `ETZ` | Primary | 2,034 | 1,717 | Kaltenegger & Faherty (2021), `J/other/Nat/594.505` |
| `ETZ_kf2021_now` | Secondary (A6) | 1,402 | 1,177 | K&F (2021) currently in ETZ |
| `ETZ_kp2020` | Secondary (A6) | 1,004 | 889 | Kaltenegger & Pepper (2020), `J/MNRAS/499/L111` |
| `ETZ_hp2016` | Secondary (A6) | 82 | 81 | Heller & Pudritz (2016), Table 1 |
| `ETZ_geometric` | Secondary (A6) | 1,415 | 1,191 | GCNS `<= 100 pc`, $|\beta_{\text{ecl}}| \le 0.26645^\circ$ |
| `C50_100` | Negative control (C4) | 258,739 | 216,058 | GCNS 50-100 pc outside ETZ (dec-matched subsamples, fixed seeds) |

### 2.3 Dual Independent Pipelines
Per Amendment A2, two independent unbinned likelihood implementations were built:
1. **`pipeline_own` (`pipeline_own/psllh.py` + `scripts/fast_psllh.c`):** Independent Braun et al. (2008) implementation with $0.2^\circ$ angular-error floor, $5\sigma$ spatial truncation, public-IRF signal energy PDFs, and data-driven smoothed declination/energy background PDFs. The compiled C accelerator (`scripts/fast_psllh.c` + `scripts/fast_psllh.py`, verified via `scripts/fast_psllh.py --selftest`) partitions its 200-bin $\sin\delta$ energy-ratio lookup strictly inside the three DR1 smearing bands ($\delta < -10^\circ$, $-10^\circ \le \delta < +10^\circ$, $\delta \ge +10^\circ$; 0/35,594 band mismatches on `S50`, 0/1,717 on `ETZ`; `Gaia EDR3 3759118521793220864` at $\delta = -9.924117^\circ$ agrees with Python within $\Delta TS = 0.0016$), matches Python `psllh.py` with bit-exact 0 diff on all 6 `T2` statistics, and uses a stateless deterministic per-(seed, trial, event) RA scrambler so `S50` and `ETZ` share exact common event-level scrambled skies. Within-band energy-table discretization on the 200-bin $\sin\delta$ grid ($\approx 0.56^\circ$ spacing in $[-10^\circ, +10^\circ]$) is the dominant source of residual C-vs-Python `T1` discrepancy (at the $-10.05^\circ$ self-test point, substituting a source-specific energy table reduces $|\Delta TS|$ from `0.0206` to `0.00025`). Across all 364 `ETZ` stars with $TS > 0$, median $|\Delta TS| = 0.0020$, $q_{95} = 0.0191$, max `0.2118` ($\delta = -6.34^\circ$; max $|\Delta\mu_{90}/\mu_{90}| = 2.42\%$, $q_{95} = 0.73\%$); across 937 `S50` stars with $TS > 0$ covering the steep $[-10^\circ, 0^\circ]$ horizon gradient plus the top 200 stars, median $|\Delta TS| = 0.0064$, $q_{95} = 0.0900$, max `0.3026` (`Gaia EDR3 3640722937915211776`, $\delta = -6.31^\circ$, C `3.978` vs. Python `4.281`; $q_{95}$ $|\Delta\mu_{90}/\mu_{90}| = 1.63\%$, max `5.48%`). The top-5 candidate rankings are unchanged (`3640828731549972480`: C `13.330` vs. Python `13.299`), and compiled C interval coverage is checked directly with this production lookup in Section 5.1.
2. **`pipeline_skyllh` (`pipeline_skyllh/psllh.py`):** Built on IceCube's `SkyLLH 26.2.0` `PublicData_10y_ps` with `MultiDecPDSigSetOverBkgPDFRatio` for multi-declination stacking.

### 2.4 Explicit Protocol Deviations and Exploratory Classification
Because strict pre-registered gates did not all pass, **we explicitly withdraw confirmatory pre-registration compliance and present this study as an exploratory analysis** guided by `FREEZE.md`:
1. **C1/C2 gate outcomes and full enforcement:**
   - **C1:** `pipeline_skyllh` passed all C1 empirical and $\chi^2$-fit gates. `pipeline_own` had finite-sample per-slice failures in C1: 4/22 `E20`, 4/22 `E25`, 5/22 `SP`, and 15/111 `T2` (including stacked `SUM_30d` KS $p = 0.0086$).
   - **C2 (energy-PDF & free-$\gamma$):** Both pipelines failed the strict 15% fitted-$\hat{n}_s$ bias gate. In `pipeline_own` single-source `E20`, 13/21 positions pass under `smear` (worst bias $36.4\%$) and 5/21 under `data_angerr` (worst bias $79.6\%$); free-$\gamma$ `EFREE` (used in C3 positive controls) passes only 2/21 under `smear` and 10/21 under `data_angerr`; stacked `smear` `E20` bias spans **$-100\%$ at $n_{\text{inj}}=10$, $-99.1\%$ at $20$, $-62.9\%$ at $40$, $-46.0\%$ at $80$, and $-25.6\%$ at $160$** (the `ETZ` stacked limits of 22 and 70 events lie inside this badly biased range). In `pipeline_skyllh`, single-source `C2_single_bias: false` (45/60 cells pass, worst single-source bias $30.3\%$), and stacked `C2_stack_bias: false` with stacked bias reaching **$-100\%$ at $n_{\text{inj}}=5$ and $10$, $-69.8\%$ at $20$, and $-55.1\%$ at $40$**.
   - **C2 (spatial-only `SP` fallback):** `SP` also fails C2 in `pipeline_own` (single-source: 7/21 pass under `smear`, 4/21 under `data_angerr`; stacked `smear` bias spans **$-100\%$ at $n_{\text{inj}}=10$, $+152.3\%$ at $20$, $+41.0\%$ at $40$, $+81.5\%$ at $80$, and $+109.9\%$ at $160$**; only `stack_data_angerr_SP` at $n_{\text{inj}}=40$ passes at $-5.4\%$). Accordingly, `SP` is reported only as a limited stacked robustness check, while the primary search family and per-star limits retain the energy likelihood (with single-source limits calibrated directly on `TS` via Poisson injection rather than fitted $\hat{n}_s$).
   - **Gate enforcement:** `check_gates()` in `scripts/run_unblind.py` (and invoked by `scripts/run_referee_fixes_r4.py`) checks **all** applicable C1 and C2 verdicts across both `pipeline_own/out/summary.json` (C1 `E20`, `E25`, `SP`, `T2`; C2 single and stacked `smear`/`data_angerr`) and `pipeline_skyllh/out/summary.json` (`C1_*`, `C2_single_bias`, `C2_stack_bias`), reporting all 15 failing strict gates and aborting unless `--allow-exploratory-c1c2` is explicitly passed (regression-tested in `pipeline_own/tests/test_ul_strict_gt.py`).
2. **Unblinding execution order:** In the original checkpointed `run_unblind.py` run, per-star and primary unblinding executed before `C4` (`C50_100` / `RAND`) was re-run in the same script (`C4` had run first in an earlier pass before `per_star_S50` hit the host 12 GiB memory guard).
3. **A2 SkyLLH scope on `S50`:** `pipeline_skyllh` cross-checked all 4 primary `ETZ` stacked T1 variants (`E20_eq`, `E20_d2`, `E25_eq`, `E25_d2`) plus the top 5 `S50` and top 5 `ETZ` single-source candidates, but did not run the 35,594-source `S50` stack (exceeds SkyLLH's single-process memory footprint on this host).
4. **Robustness suite A3 representation and global-$p$ decomposition:** Primary `T2` (`S50` and `ETZ`, 10,000 common skies) uses the Zhou & Beacom pair-merged event dataset (`build_a3_merged_data`). All ten `C4`, `C5`, and `A6` suites (`results/unblind_results.json`, `results/referee_fixes_r4.json`) and both per-star post-trial scramble sets were regenerated in Round 4 with the final deterministic code (identical spherical A1 on real and scrambled skies + band-exact `FastIceCube`), using the A1 + A3 track-deletion representation in `T2`. On primary `T2` + `T1`, moving from the Round 2 track-deletion / approximated-S50-T1 result (`0.4760`) to the final Round 4 result (`0.4770`) reflects three distinct effects: `+4` qualifying skies from A3 pair-merging (`0.4760 -> 0.4764`), `+7` qualifying skies from evaluating all 4 `S50` `T1` rows on all 10,000 common skies (`0.4764 -> 0.4771`), and `-1` qualifying sky from fixing the compiled smearing-band lookup (`0.4771 -> 0.4770`).
5. **Fresh-clone reproduction status:** This directory is a standalone working lane prior to commit into the public `rpinho/aliens` repository; fresh-clone reproduction will be executed upon repository integration.

---

## 3. Controls (C1-C4)

### 3.1 C1 Null Calibration (RA-Scrambled Skies)
- **`pipeline_skyllh`** (60,000 single fits across 20 declinations; 1,000 stack skies):
  - Single empirical pooled: KS $p = 0.824$, $\text{FPR}(p < 0.01) = 0.98\%$, 0/20 declinations with KS $p < 0.01$, max FPR $1.1\%$ (**PASS**).
  - Stack empirical: KS $p = 0.991$, $\text{FPR}(p < 0.01) = 1.0\%$ (**PASS**).
- **`pipeline_own`** (2,000 single scrambles: 1,000 cal / 1,000 test across 21 declinations; 1,500 stack scrambles: 500 cal / 1,000 test):
  - Stack 300 `E20`: KS $p = 0.749$, $\text{FPR}(p < 0.01) = 0.9\%$ (**PASS**); `E25`: KS $p = 0.159$, FPR $0.1\%$ (**PASS**); `SP`: KS $p = 0.211$, FPR $0.6\%$ (**PASS**).
  - Mean $\text{FPR}(p < 0.01)$ across all 22 `E20` tests is **1.00%** (`E25`: 0.98%, `SP`: 0.97%), matching nominal 1.0%. Individual slice failures (4/22 E20, 4/22 E25, 5/22 SP, 15/111 T2 including `SUM_30d` KS $p = 0.0086$) are disclosed in Section 2.4.

### 3.2 C2 Signal-Injection Calibration & Sensitivity
Single-source $\gamma = 2.0$ sensitivity ($E^2 dN/dE$ at 1 TeV) agrees between both pipelines and matches IceCube's published 10-year sensitivity curve:
- **`pipeline_own` (`smear`, `E20`):** fixed-count sensitivity $3.6 \times 10^{-13}$ (north) to $8.1 \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$ (south); $5\sigma$ discovery potential $6.8 \times 10^{-13}$ to $1.7 \times 10^{-11}\text{ TeV cm}^{-2}\text{ s}^{-1}$.
- **`pipeline_skyllh` (Poisson):** sensitivity $4.0 \times 10^{-13}$ to $9.4 \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$; $5\sigma$ discovery potential $4.8 \times 10^{-13}$ to $1.4 \times 10^{-11}\text{ TeV cm}^{-2}\text{ s}^{-1}$.
- Because both pipelines fail the 15% fitted-$\hat{n}_s$ bias threshold on both single and stacked tests (Section 2.4), per-star limits in Section 5.1 are constructed via band-aware Wilson-bounded Poisson-rate `TS` calibration with 13 direct interval coverage experiments (11 distinct $(\delta, \mu)$ combinations across 10 sky positions: all 11 in Python, plus 2 in compiled C) rather than assuming unbiased $\hat{n}_s$; stacked limits in Section 5.2 are obtained from direct stacked Poisson injection grids (and do not include an independent stacked interval coverage study).

### 3.3 C3 Real Positive Controls (Amendment A4)
All four positive-control gates passed in both independent pipelines (free $\gamma \in [1.5, 4.0]$, deterministic-seed archive in `results/positive_controls.json`):

| Source | Pipeline | RA, Dec (deg) | $TS$ | $\hat{n}_s$ | $\hat{\gamma}$ | $n_{\text{ge}}/N_{\text{bkg}}$ | $Z_{\text{emp}}$ ($\sigma$) | $Z_{\text{cal}}$ ($\sigma$) | Gate ($\sigma$) | Verdict |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| **NGC 1068** | `pipeline_own` | 40.6696, -0.0133 | 22.24 | 59.8 | 3.39 | 0 / 5,000 | 3.54 | **4.46** | $\ge 3.1$ | **PASS** |
| **NGC 1068** | `pipeline_skyllh` | 40.6696, -0.0133 | 19.44 | 54.8 | 3.16 | 0 / 2,000 | 3.29 | **4.25** | $\ge 3.1$ | **PASS** |
| **TXS 0506+056** | `pipeline_own` | 77.3582, +5.6931 | 12.37 | 11.4 | 2.14 | 1 / 5,000 | 3.35 | **3.38** | $\ge 2.6$ | **PASS** |
| **TXS 0506+056** | `pipeline_skyllh` | 77.3582, +5.6931 | 13.31 | 10.1 | 2.05 | 1 / 2,000 | 3.09 | **3.40** | $\ge 2.6$ | **PASS** |
| *Reference (PRL 124)* | *IceCube internal* | *40.67, -0.01 / 77.35, 5.70* | - | *50.4 / 12.3* | *3.2 / 2.1* | - | - | *4.1 / 3.6* | - | *Ref* |
| *Reference (ICRC 2023)* | *Public DR1 SkyLLH* | *NGC 1068* | - | *60.1* | *3.2* | - | - | *~4.0* | - | *Ref* |

Using the exact PRL Table III coordinates `(40.67, -0.01)` and `(77.35, 5.70)` changes $TS$ by $< 0.07$ in both pipelines. Our A4 reproduction of Norton's 10 pc sample (310 GCNS stars $\le 10\text{ pc}$, merged at $1^\circ$ into 267 systems) yields $TS = 0.000$ ($p = 1.000$ for both spatial-only `SP` and energy `E20`, consistent with Norton's null $p = 0.26$).

### 3.4 C4 Matched Negative Populations
All four matched negative control suites were regenerated with the final deterministic code (spherical A1 on real and scrambled skies + band-exact `FastIceCube`) and all exceed $p_{\text{global}} > 0.01$ (`results/referee_fixes_r4.json`, synced to `results/unblind_results.json`):

| Control Set | $K$ | Scrambles | `E20_eq` $TS$ | Smallest Local $p$ | Set Global $p$ | Gate |
|---|---:|---:|---:|---:|---:|---|
| `C50_100_S50` (50-100 pc dec-matched) | 35,594 | 1,000 | 0.00 | 0.2488 | **0.4815** | **PASS** |
| `C50_100_ETZ` (50-100 pc dec-matched) | 1,717 | 2,000 | 0.00 | 0.2569 | **0.4283** | **PASS** |
| `RAND_S50` (random RA, `S50` dec) | 35,594 | 1,000 | 0.00 | 0.0180 | **0.0480** | **PASS** |
| `RAND_ETZ` (random RA, `ETZ` dec) | 1,717 | 2,000 | 0.00 | 0.3028 | **0.6017** | **PASS** |

---

## 4. Primary Unblinded Results (Complete 20-Test x 10,000 Common Event-Level RA Scrambles)

All 20 tests (`S50` and `ETZ`, T1 stacked and T2 multiplets) were evaluated on all 10,000 common event-level RA scrambles (`COMMON_SEED = 20261227`, accounting for the 328 representative source IDs shared between `S50` and `ETZ`, with identical spherical A1 coincidence handling on real and scrambled skies, band-exact smearing lookup in T1, and Zhou & Beacom A3 pair-merged events throughout T2; trial matrix archived in `results/ckpt_r4/pmat_20x10k_common.npy` and `results/ckpt_r3/pmat_20x10k_common.npy`, summary and exact quantiles in `results/referee_fixes_r4.json`). No excess is observed. The smallest local $p$-value is $p_{\min,\text{local}} = 0.1220$ (`ETZ SUM_full`), giving a joint 20-test global $p$-value of **$p_{\text{global}} = 0.4770$** (`ETZ` set $p = 0.3035$; `S50` set $p = 0.6059$).

| Target Set | Test | Real Statistic | Background Median | Background $q_{90}$ | Background $q_{99}$ | Local $p$ (10,000 common) |
|---|---|---:|---:|---:|---:|---:|
| **`S50`** ($K=35{,}594$) | `T1 E20_eq` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`S50`** | `T1 E20_d2` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`S50`** | `T1 E25_eq` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`S50`** | `T1 E25_d2` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`S50`** | `T2 SUM_1d` | $-4{,}501.7$ | $+548.3$ | $+26{,}282.0$ | $+47{,}108.1$ | 0.5963 |
| **`S50`** | `T2 SUM_30d` | $+83{,}953.9$ | $+18{,}710.9$ | $+240{,}368.7$ | $+419{,}425.9$ | 0.3484 |
| **`S50`** | `T2 SUM_full` | $-1{,}143{,}838.5$ | $+411{,}355.0$ | $+8{,}291{,}232.7$ | $+15{,}275{,}547.5$ | 0.6029 |
| **`S50`** | `T2 MAX_1d`* | $2.6998$ | $2.6998$ | $2.6998$ | $2.6998$ | 0.9999 |
| **`S50`** | `T2 MAX_30d`* | $2.6998$ | $2.6998$ | $2.6998$ | $2.6998$ | 1.0000 |
| **`S50`** | `T2 MAX_full`* | $2.6998$ | $2.6998$ | $2.6998$ | $2.6998$ | 1.0000 |
| **`ETZ`** ($K=1{,}717$) | `T1 E20_eq` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`ETZ`** | `T1 E20_d2` | $TS = 0.00$ | 0.00 | 0.00 | 1.47 | 1.0000 |
| **`ETZ`** | `T1 E25_eq` | $TS = 0.00$ | 0.00 | 0.00 | 0.00 | 1.0000 |
| **`ETZ`** | `T1 E25_d2` | $TS = 0.00$ | 0.00 | 0.21 | 2.30 | 1.0000 |
| **`ETZ`** | `T2 SUM_1d` | $+1{,}722.3$ | $+16.8$ | $+4{,}232.3$ | $+7{,}648.3$ | 0.3021 |
| **`ETZ`** | `T2 SUM_30d` | $+62{,}909.5$ | $+147.0$ | $+98{,}522.5$ | $+178{,}285.4$ | 0.2050 |
| **`ETZ`** | `T2 SUM_full` | $+4{,}284{,}365.8$ | $-85{,}782.7$ | $+4{,}711{,}858.7$ | $+8{,}608{,}881.2$ | **0.1220** |
| **`ETZ`** | `T2 MAX_1d` | $2.0009$ | $2.3988$ | $2.6998$ | $2.6998$ | 0.8767 |
| **`ETZ`** | `T2 MAX_30d`* | $2.6998$ | $2.6998$ | $2.6998$ | $2.6998$ | 0.5607 |
| **`ETZ`** | `T2 MAX_full`* | $2.6998$ | $2.6998$ | $2.6998$ | $2.6998$ | 0.6908 |

*\*Saturation note on `MAX_W`: With $N_{\text{calA}} = 500$, the discrete per-target $p_k$ floor is $1/501$ ($-\log_{10} p_k = 2.69984$), saturating `MAX_W` on `S50` ($K = 35{,}594$). `SUM_W` and the per-star `T1` scan (Section 5) are unsaturated and confirm the null. Nonzero background fractions across the 10,000 common skies for stacked `T1` are: `S50` `0.00%, 0.13%, 0.00%, 0.10%` and `ETZ` `0.16%, 8.80%, 0.98%, 18.86%` across `E20_eq, E20_d2, E25_eq, E25_d2` (for `ETZ E20_d2`, $q_{99} = 1.4721$; for `ETZ E25_d2`, $q_{90} = 0.2069, q_{99} = 2.2954$).*

**Spatial-only (`SP`) stacked robustness check (`results/referee_fixes_r2.json`):** `ETZ_SP_eq`: $TS = 0.013, p = 0.4146$ (1,000 scrambles); `ETZ_SP_d2`: $TS = 0.000, p = 1.000$; `S50_SP_eq`: $TS = 0.000, p = 1.000$ (200 scrambles); `S50_SP_d2`: $TS = 0.014, p = 0.3383$.

**SkyLLH independent cross-check (Amendment A2):** On the 1,717 merged `ETZ` positions, `pipeline_skyllh` returns $TS = 0.000, \hat{n}_s = 0.00$ on **all 4** primary stacked T1 variants (`E20_eq`, `E20_d2`, `E25_eq`, `E25_d2`), in exact agreement with `pipeline_own`.

---

## 5. Per-Star Unblinding and Nominal 90% CL Poisson-Rate Upper Limits

Full per-star catalogs with nominal 90% CL band-aware Wilson-bounded Poisson-rate upper limits (regenerated with the final band-exact `FastIceCube`) are archived in `results/per_star_s50.csv.gz` (35,594 rows) and `results/per_star_etz.csv.gz` (1,717 rows).

### 5.1 Band-Aware Calibration and Direct Interval Coverage Checks
Because the IceCube DR1 smearing response changes bands at $\delta = \pm 10^\circ$ and acceptance varies steeply approaching the southern horizon ($-24^\circ$ to $-10^\circ$), the Round 4 calibrator (`load_band_aware_poisson_ul_r4` in `scripts/run_referee_fixes_r4.py`) combines 32 declination nodes: the 21 original C2 nodes, 6 Round 3 band-edge/polar 200-trial nodes ($\delta = -85^\circ, -10.5^\circ, -9.5^\circ, +9.5^\circ, +10.5^\circ, +85^\circ$), and 5 Round 4 dense south-horizon 300-trial nodes ($\delta = -22^\circ, -20^\circ, -18^\circ, -14^\circ, -12^\circ$ on a dense 11-point $n_{\text{inj}}$ grid; `results/ckpt_r4/c2_extra_r4/`). Calibration nodes are partitioned strictly matching `IRF.band_of` ($\delta < -10^\circ$, $-10^\circ \le \delta < +10^\circ$, $\delta \ge +10^\circ$), each finite-sample MC passing fraction $P(TS > \max(TS_{\text{obs}}, TS_{\text{med,bkg}}) \mid k)$ uses an exact $1\sigma$ ($z=1.0$) Wilson lower confidence bound, and the root-finding upper bracket expands dynamically when needed.

Direct single-source interval coverage checks $P_\mu[\mu_{90}(TS_{\text{trial}}, \delta) \ge \mu]$ comprised **13 experiments at 11 distinct $(\delta, \mu)$ combinations spanning 10 sky positions** (exact per-trial evaluation, no TS-grid approximation; `results/referee_fixes_r4.json`). All 11 combinations were evaluated in Python, with the 2 previously failing combinations (`Gaia EDR3 3603247011795346560` at $\delta = -18.197682^\circ, \mu = 10$ and `Gaia EDR3 3294429586086462848` at $\delta = +10.150264^\circ, \mu = 14$) additionally evaluated in compiled C (`FastIceCube`):

| Test Case | Backend | RA, Dec (deg) | Injected $\mu$ | Trials | Covered ($\mu_{90} \ge \mu$) | Coverage $\pm$ MC SE |
|---|---|---|---:|---:|---:|---:|
| South horizon (`Gaia 3603247011795346560`) | Python | 201.611, -18.198 | 10.0 | 3,000 | 2,738 / 3,000 | **91.27% $\pm$ 0.52%** |
| South horizon (`Gaia 3603247011795346560`) | Compiled C | 201.611, -18.198 | 10.0 | 3,000 | 2,726 / 3,000 | **90.87% $\pm$ 0.53%** |
| North band edge (`Gaia 3294429586086462848`) | Python | 73.724, +10.150 | 14.0 | 2,000 | 1,848 / 2,000 | **92.40% $\pm$ 0.59%** |
| North band edge (`Gaia 3294429586086462848`) | Compiled C | 73.724, +10.150 | 14.0 | 2,000 | 1,855 / 2,000 | **92.75% $\pm$ 0.58%** |
| North band edge (`Gaia 3294429586086462848`) | Python | 73.724, +10.150 | 25.0 | 1,000 | 950 / 1,000 | **95.00% $\pm$ 0.69%** |
| South horizon intra-band | Python | 150.000, -14.500 | 10.0 | 1,000 | 942 / 1,000 | **94.20% $\pm$ 0.74%** |
| South horizon intra-band | Python | 180.000, -21.000 | 10.0 | 1,000 | 928 / 1,000 | **92.80% $\pm$ 0.82%** |
| South band edge | Python | 120.000, -10.150 | 14.0 | 1,000 | 948 / 1,000 | **94.80% $\pm$ 0.70%** |
| Deep south | Python | 123.450, -72.003 | 8.0 | 1,000 | 941 / 1,000 | **94.10% $\pm$ 0.75%** |
| Mid south | Python | 123.450, -32.000 | 14.0 | 1,000 | 951 / 1,000 | **95.10% $\pm$ 0.68%** |
| Horizon band | Python | 90.000, +0.500 | 10.0 | 1,000 | 969 / 1,000 | **96.90% $\pm$ 0.55%** |
| North | Python | 123.450, +63.998 | 14.0 | 1,000 | 939 / 1,000 | **93.90% $\pm$ 0.76%** |
| North polar | Python | 123.450, +84.000 | 14.0 | 1,000 | 946 / 1,000 | **94.60% $\pm$ 0.71%** |

All 13/13 tested benchmark cases are consistent with nominal $\ge 90\%$ coverage (point estimates `90.87%` to `96.90%`; weakest 95% exact binomial interval `89.78%–91.87%`). These checks verify nominal behavior at the tested $(\delta, \mu)$ points rather than proving a universal mathematical guarantee across every uninspected $(\delta, \mu)$ pair.

### 5.2 Stacked Poisson-Rate 90% CL Flux Upper Limits ($\gamma = 2.0$, $E_0 = 1\text{ TeV}$)
Stacked limits are obtained from direct stacked Poisson injection grids (`results/ckpt_r2/stacked_ul_poisson_*.json`, predating the R4 band-aware lookup fix; paired checks confirm identical pass counts under old and new lookups) with first-order two-endpoint MC uncertainty propagation using Laplace-adjusted binomial standard errors (`results/referee_fixes_r3.json`). These represent stacked injection-grid crossings conditional on the bracketing points rather than an independent stacked Neyman interval coverage study:

| Stack | Weighting | $K$ | Trials / $\mu$ | $\mu_{90} \pm \text{MC SE}$ | Total $E^2 dN/dE$ ($\text{TeV cm}^{-2}\text{ s}^{-1}$) | Mean per Target ($\text{TeV cm}^{-2}\text{ s}^{-1}$) |
|---|---|---:|---:|---:|---:|---:|
| **`ETZ`** | Equal | 1,717 | 100 | $70.3 \pm 2.0$ | $(6.48 \pm 0.18) \times 10^{-12}$ | $3.77 \times 10^{-15}$ |
| **`ETZ`** | $1/d^2$ | 1,717 | 100 | $22.0 \pm 5.7$ | $(1.55 \pm 0.40) \times 10^{-12}$ | $9.02 \times 10^{-16}$ |
| **`S50`** | Equal | 35,594 | 50 | $1{,}177.8 \pm 68.7$ | $(1.31 \pm 0.08) \times 10^{-10}$ | $3.69 \times 10^{-15}$ |
| **`S50`** | $1/d^2$ | 35,594 | 50 | $311.1 \pm 31.5$ | $(3.52 \pm 0.36) \times 10^{-11}$ | $9.88 \times 10^{-16}$ |

### 5.3 Per-Star Summary and Top 5 Candidates (with SkyLLH Cross-Check)

Both per-star real-sky scans and full-sky max-TS post-trial scrambles were regenerated in Round 4 using the final band-exact `FastIceCube` and R4 Wilson-bounded calibrator (`results/referee_fixes_r4.json`):
- **`S50` ($K = 35{,}594$, 100 full-sky max-TS scrambles, seed `31000`):** Observed $\max TS = 13.33$ vs. background median $13.68$ ($q_{90} = 17.35$), **$p_{\text{post}} = 0.5743$**. Median per-star $\mu_{90} = 9.02$, median 90% CL flux limit **$1.23 \times 10^{-12}\text{ TeV cm}^{-2}\text{ s}^{-1}$** ($q_{10} = 5.19 \times 10^{-13}$, $q_{90} = 9.23 \times 10^{-12}$), median of per-star 90% CL isotropic differential TeV luminosities **$3.60 \times 10^{29}\text{ erg s}^{-1}$** (tightest star: $2.96 \times 10^{26}\text{ erg s}^{-1}$).
- **`ETZ` ($K = 1{,}717$, 2,000 full-sky max-TS scrambles, seed `30000`):** Observed $\max TS = 8.31$ vs. background median $8.10$ ($q_{90} = 11.90$), **$p_{\text{post}} = 0.4633$**. Median per-star $\mu_{90} = 8.91$, median 90% CL flux limit **$7.91 \times 10^{-13}\text{ TeV cm}^{-2}\text{ s}^{-1}$** ($q_{10} = 4.83 \times 10^{-13}$, $q_{90} = 3.34 \times 10^{-12}$), median of per-star 90% CL isotropic differential TeV luminosities **$1.03 \times 10^{30}\text{ erg s}^{-1}$** (tightest star: $5.19 \times 10^{26}\text{ erg s}^{-1}$).

*(Luminosity definition: $L_{90} = 4\pi d^2 (E^2 dN/dE)$ is the differential luminosity $E L_E$ at 1 TeV. For an $E^{-2}$ spectrum integrated over 1 decade, multiply by $\ln 10 = 2.303$; over 1-1,000 TeV, multiply by $\ln 1000 = 6.908$.)*

#### Top 5 `S50` Candidates (`E20`, $\gamma = 2.0$, Band-Aware Wilson-Bounded Poisson-Rate 90% CL Limits)

| Rank | Gaia EDR3 ID | RA, Dec (deg) | $d$ (pc) | `own` $TS$ ($\hat{n}_s$) | `SkyLLH` $TS$ ($\hat{n}_s$) | $p_{\text{local}}$ (Wilks) | $p_{\text{post}}$ | $\mu_{90}$ | $E^2 F_{90}$ ($\text{TeV cm}^{-2}\text{ s}^{-1}$) | $L_{90}$ ($\text{erg s}^{-1}$) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `3640828731549972480` | 214.0035, -6.0024 | 22.02 | 13.33 (20.2) | 7.86 (14.3) | $1.31 \times 10^{-4}$ | 0.5743 | 20.35 | $2.11 \times 10^{-12}$ | $1.96 \times 10^{29}$ |
| 2 | `960994676169989632` | 92.7282, +42.4389 | 47.08 | 11.80 (20.5) | 13.10 (21.7) | $2.95 \times 10^{-4}$ | 0.8911 | 35.59 | $2.80 \times 10^{-12}$ | $1.19 \times 10^{30}$ |
| 3 | `6537886289844411136` | 355.3728, -38.4676 | 28.04 | 10.21 (16.6) | 11.75 (18.0) | $6.98 \times 10^{-4}$ | 0.9802 | 18.58 | $1.92 \times 10^{-11}$ | $2.89 \times 10^{30}$ |
| 4 | `2652433473998070912` | 344.7255, +1.2299 | 36.33 | 9.96 (5.6) | 8.54 (5.2) | $8.01 \times 10^{-4}$ | 1.0000 | 18.31 | $8.92 \times 10^{-13}$ | $2.26 \times 10^{29}$ |
| 5 | `304897327457263232` | 29.0509, +32.8570 | 43.37 | 9.82 (13.7) | 7.48 (12.4) | $8.65 \times 10^{-4}$ | 1.0000 | 31.28 | $2.24 \times 10^{-12}$ | $8.09 \times 10^{29}$ |

#### Top 5 `ETZ` Candidates (`E20`, $\gamma = 2.0$, Band-Aware Wilson-Bounded Poisson-Rate 90% CL Limits)

| Rank | Gaia EDR3 ID | RA, Dec (deg) | $d$ (pc) | `own` $TS$ ($\hat{n}_s$) | `SkyLLH` $TS$ ($\hat{n}_s$) | $p_{\text{local}}$ (Wilks) | $p_{\text{post}}$ | $\mu_{90}$ | $E^2 F_{90}$ ($\text{TeV cm}^{-2}\text{ s}^{-1}$) | $L_{90}$ ($\text{erg s}^{-1}$) |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | `55978202851286144` | 50.9743, +18.4962 | 73.78 | 8.31 (8.1) | 6.76 (7.6) | $1.97 \times 10^{-3}$ | 0.4633 | 27.29 | $1.66 \times 10^{-12}$ | $1.73 \times 10^{30}$ |
| 2 | `6306575947034553728` | 222.5876, -16.6261 | 42.76 | 8.29 (6.8) | 4.38 (5.0) | $1.99 \times 10^{-3}$ | 0.4668 | 10.09 | $4.13 \times 10^{-12}$ | $1.45 \times 10^{30}$ |
| 3 | `56010947681911424` | 51.2641, +18.7209 | 98.25 | 8.20 (7.9) | 6.64 (7.7) | $2.10 \times 10^{-3}$ | 0.4813 | 26.56 | $1.62 \times 10^{-12}$ | $2.99 \times 10^{30}$ |
| 4 | `6306531382454942976` | 222.6657, -16.9448 | 46.27 | 8.03 (6.5) | 4.09 (4.9) | $2.30 \times 10^{-3}$ | 0.5122 | 10.31 | $4.31 \times 10^{-12}$ | $1.77 \times 10^{30}$ |
| 5 | `6866098001161215616` | 299.8672, -20.7901 | 77.16 | 7.36 (5.0) | 10.03 (7.3) | $3.33 \times 10^{-3}$ | 0.6377 | 10.70 | $5.71 \times 10^{-12}$ | $6.51 \times 10^{30}$ |

---

## 6. Robustness Checks (C5, A3, A5) and Secondary ETZ Lists (A6)

All `C5` and `A6` suites below were regenerated in Round 4 with the final deterministic code (spherical A1 on real and scrambled skies + band-exact `FastIceCube`; `results/referee_fixes_r4.json`, synced to `results/unblind_results.json`):

- **C5 (Galactic plane cut $|b| \ge 10^\circ$):**
  - `S50_noGP` ($K = 29{,}442$, 1,000 scrambles): $p_{\min,\text{local}} = 0.5255$, $p_{\text{set,global}} = 0.6913$.
  - `ETZ_noGP` ($K = 1{,}468$, 2,000 scrambles): $p_{\min,\text{local}} = 0.2194$, $p_{\text{set,global}} = 0.4603$.
- **A3 (Zhou & Beacom 2022 double-counted muons):** Pair-merged events (spherical mean direction, summed energy, smaller angular error) are used throughout primary `T2` (Section 4), contributing `+4` qualifying skies (`0.4760 -> 0.4764`) within the total `0.4760 -> 0.4770` revision shift (Section 2.4). In `T1`, original, track-deletion, and pair-merged datasets all yield identically $TS = 0.00$ across all 8 stacked tests (`results/referee_fixes_r2.json`).
- **A5 (Matched time-dependent Sun & Moon $5^\circ$ exclusion on `ETZ`):** Applying the $5^\circ$ Sun/Moon cone exclusion identically to both observed events and each of 2,000 RA-scrambled skies (`results/referee_fixes_r2.json`, evaluated prior to the R4 band-aware lookup fix) yields $p_{\min,\text{local}} = 0.1989$, $p_{\text{set,global}} = 0.3308$, consistent with the unmasked `ETZ` result ($0.3035$).
- **A6 (Secondary ETZ catalogs, outside family-wise trials, 2,000 scrambles each):**
  - `ETZ_kf2021_now` ($K = 1{,}177$): $p_{\min,\text{local}} = 0.1314$, $p_{\text{set,global}} = 0.3238$.
  - `ETZ_kp2020` ($K = 889$): $p_{\min,\text{local}} = 0.1009$, $p_{\text{set,global}} = 0.2524$.
  - `ETZ_hp2016` ($K = 81$): $p_{\min,\text{local}} = 0.0775$, $p_{\text{set,global}} = 0.2884$.
  - `ETZ_geometric` ($K = 1{,}191$): $p_{\min,\text{local}} = 0.1179$, $p_{\text{set,global}} = 0.3088$.

---

## 7. Discussion, Limitations, and Credits

No compelling excess of TeV neutrino tracks or temporal multiplets is identified toward stars within 50 pc or within the Earth Transit Zone in 10 years of public IceCube data. Under a persistent $E^{-2}$ point-source model, the individual per-star nominal 90% CL band-aware Wilson-bounded Poisson-rate upper limits (with 13 direct coverage experiments across 11 distinct $(\delta, \mu)$ combinations spanning 10 sky positions (all 11 in Python and 2 additionally in compiled C) yielding `90.87%` to `96.90%` in Section 5.1) have a median value across the catalog of $3.60 \times 10^{29}\text{ erg s}^{-1}$ for `S50` and $1.03 \times 10^{30}\text{ erg s}^{-1}$ for `ETZ` (note that the median of individual 90% CL upper limits summarizes the distribution of per-star bounds rather than constituting a 90% confidence bound on a population median), reaching $2.96 \times 10^{26}\text{ erg s}^{-1}$ ($2.96 \times 10^{19}\text{ W}$) for the nearest well-placed northern stars. Repeating this protocol on the 14-year `IceTracks-DR2` release (Abbasi et al. 2026, `arXiv:2605.19040`, finer declination smearing bins) is registered as `LEADS.md` #58.

We gratefully acknowledge **Charles C. Norton** (`CharlesCNorton/seti-tools`, 2026) for the prior unrefereed 10 pc spatial-only stack and ecliptic strip check, **Bei Zhou & John F. Beacom** (PRD 105, 093005, 2022) for identifying the 19 double-counted muon pairs in `IceTracks-DR1`, the **IceCube Collaboration** for the 10-year public release and `SkyLLH`, and the **Gaia Collaboration** / **Kaltenegger & Faherty (2021)** for the stellar catalogs.

---

## 8. Reproducibility & Archived Artifacts
- Pre-registration freeze & hash: `FREEZE.md`, `FREEZE.sha256`
- Control summaries: `pipeline_own/out/summary.json`, `pipeline_own/out/tables.md`, `pipeline_skyllh/out/summary.json`, `results/positive_controls.json`
- Unblinding & Round 2/3/4 remediation outputs: `results/unblind_results.json`, `results/referee_fixes_r2.json`, `results/referee_fixes_r3.json`, `results/referee_fixes_r4.json`, `results/ckpt_r4/pmat_20x10k_common.npy`, `results/per_star_s50.csv.gz`, `results/per_star_etz.csv.gz`
- Production-invoking tests: `pipeline_own/tests/test_pipeline.py`, `pipeline_own/tests/test_ul_strict_gt.py`, `scripts/fast_psllh.py --selftest`, `scripts/load_icecube.py --selftest`
