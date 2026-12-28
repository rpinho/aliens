# FREEZE: IceCube track clustering toward nearby and Earth-transit-zone stars

Frozen 2026-12-13, before any IceCube event was compared with any star. Changes after this point go in the
"Amendments" section at the end, dated, with the reason; nothing above that line is edited.

## Question

Do public IceCube track events cluster toward stars within 50 pc, or toward stars in the Earth transit zone (ETZ),
more than background predicts? The motivation is Learned, Pakvasa & Zee's suggestion that a civilisation could signal
with beamed neutrinos. A null result gives upper limits on TeV neutrino flux from each star and from the stacks.

## Data

- **Events:** IceCube all-sky point-source release, 2008–2018 (IC40 … IC86_VII; doi 10.21234/sxvs-mt83), with its
  public effective areas, smearing matrices and uptime. Exact duplicates across seasons are removed before analysis.
- **Targets (positions and distances only):**
  - `S50`: Gaia Catalogue of Nearby Stars, distance ≤ 50 pc, with the catalogue's recommended membership cut.
  - `ETZ`: Kaltenegger & Faherty (2021) stars that can see Earth transit (within 100 pc). If the table cannot be
    obtained, the geometric ETZ from GCNS ≤ 100 pc is used instead (an amendment will say so).
  - Targets closer than 0.1° to each other are merged into one position (IceCube cannot separate them).
- **Controls (targets):** GCNS stars at 50–100 pc outside the ETZ (`C50_100`); random sky positions with the same
  declination distribution as each target set (`RAND`).

## Statistics

### T1: stacked time-integrated likelihood (primary)
- Standard unbinned point-source likelihood (Braun et al. 2008): signal = spatial Gaussian with each event's angular
  error (floor 0.2°) × signal energy PDF for an E^−γ spectrum from the public IRFs; background = the data's own
  declination and energy distribution (RA-scrambled). Sources are stacked with one shared n_s.
- Weights: (a) equal per target, (b) 1/d². Spectral index: γ = 2.0 (primary) and γ = 2.5.
- If the IRF-based energy PDF fails the injection checks (below), the spatial-only likelihood is used for every test,
  and an amendment says so.

### T2: multiplets
- For each target, count events within ψ ≤ max(1.0°, 2σ_event) of the target and the number of event pairs among
  them separated by Δt ≤ W, with W ∈ {1 d, 30 d, the whole 10 yr}.
- Statistic: summed pair excess over all targets in a set, relative to the scramble mean; also the largest single-target
  multiplet.

### Trials
- Every test above (2 target sets × T1 [2 weightings × 2 indices] + T2 [3 windows × 2 statistics]) is run on each
  RA-scrambled sky. The global p-value is the fraction of scrambled skies whose **smallest** local p across all tests
  is at least as small as the real sky's smallest local p. At least 10,000 scrambles for the final numbers.

### Per-star results
- For each target: local TS, best-fit n_s and the 90% CL upper limit on the flux normalisation
  E²dN/dE at 1 TeV (γ = 2.0) from scrambles plus injections; also the isotropic-equivalent TeV neutrino luminosity
  4πd²F as a beacon-power limit.
- Per-star local p-values are corrected for the number of targets the same way (smallest p across targets, per
  scramble).

## Thresholds (decided now)

- Global p < 0.0027 (3σ): "excess", reported as such and followed up before any claim; no "detection" language below
  global 5σ (p < 2.9 × 10⁻⁷).
- Otherwise: a null result, reported with the stacked and per-star upper limits and the sensitivity.

## Controls (must pass before the real targets count)

1. **Null:** 1,000 RA-scrambled skies through the full pipeline. The local p-values of each test must be uniform
   (KS p > 0.01) and the false-positive rate at p < 0.01 must be ≤ 1.5%.
2. **Injection:** synthetic signal events injected at random target-like positions across declinations, with energies
   drawn from the signal PDF and angular errors from the data at that declination. The fitted n_s must be unbiased
   (median within 15% of injected for n_inj ≥ 10), and the sensitivity and 5σ discovery potential are reported per
   declination band. The same injections run through T2 at each window, with injected time clustering.
3. **Real positive controls:** NGC 1068 and TXS 0506+056 with the same code (single-source T1, γ free in 1.5–4 for
   this check only). Pass: each local significance is within 1σ of what IceCube published for the 10-year release
   (numbers recorded in `prior_art/PRIOR_ART.md` before the check is run).
4. **Matched negative populations:** `C50_100` and `RAND` run through every test; they must look null (global
   p > 0.01). An excess there means a systematic, not a beacon.
5. **Galactic plane:** IceCube sees diffuse Galactic-plane neutrinos, and RA-scrambling smears that emission, so
   targets near the plane could show a false excess. Every test is repeated with targets at |b| < 10° removed; a result
   that appears only with the plane included is attributed to the plane.

## Software and checks

- Python, numpy/scipy/pandas/astropy; SkyLLH if it supports this release, otherwise our own likelihood validated by the
  controls above. Where both are available, both are run and compared (swarm rule 1).
- Every bug found becomes a test in `tests/`.
- Final numbers must be reproduced from a fresh clone before the referee sees them.

## Amendments

- **A1 (2026-12-13, before any star–event comparison).** The release has no exact duplicate events, but 29 event pairs
  fall within 1 ms of each other (about 6× chance), 3 of them < 1° apart, probably one event reconstructed as two
  tracks. In T2, two events with |Δt| < 1 s **and** separation < 1° count as one event (the one with the smaller angular
  error is kept). T1 keeps all events, as IceCube's own analyses do. Source: worker report on the data
  (`data/raw/icecube_10yr/README_STRUCTURE.md`).
- **A2 (2026-12-13, before any star–event comparison).** SkyLLH 26.2.0 ships a loader for this exact release
  (`PublicData_10y_ps`). T1 is run with SkyLLH **and** with our own likelihood; both must pass the controls, and the
  results are compared. If they disagree on a real target, that is reported, not resolved by picking one.
- **A3 (2026-12-13, before any star–event comparison).** Zhou & Beacom (PRD 105, 093005, 2022) identified 19 muons
  that this release counts twice (38 events). Their corrected list
  (github.com/beizhouphys/IceCube_data_2008--2018_double_counting_corrected) is used for T2: each of those pairs
  counts as one event, on top of A1's rule. T1 is run on the original release (primary, to compare with published
  numbers) and on the corrected list (check); a T1 result that changes between them is reported.
- **A4 (2026-12-13, before the positive controls are run).** Reference numbers for control 3, recorded from
  `prior_art/PRIOR_ART.md`: IceCube's own 10-yr analysis (PRL 124, 051103) gives NGC 1068 local 4.1σ (p = 1.8e-5,
  n_s 50.4, γ 3.2) and TXS 0506+056 local 3.6σ (n_s 12.3, γ 2.1). Pass, as frozen: our local significance ≥ 3.1σ for
  NGC 1068 and ≥ 2.6σ for TXS. The public files are known to give up to ~0.5σ less than IceCube's internal analysis
  (Bellenghi et al. 2023, arXiv:2308.12733; NGC 1068 n_s 60.1, γ 3.2), so a miss for TXS by less than that margin is
  reported as a public-IRF limitation rather than a pipeline failure. Extra reproduction check (reported, not
  pass/fail): Norton's `seti-tools` stacked likelihood on the 271 systems within 10 pc, p = 0.26.
- **A5 (2026-12-13, before any star–event comparison).** The ETZ lies along the ecliptic, where the Sun and Moon
  shadow cosmic-ray muons. Every ETZ test is repeated with events within 5° of the Sun or the Moon at their arrival time
  removed; a result that changes is reported.
- **A6 (2026-12-13, before any star–event comparison).** Target sets fixed from `data/targets/` (built blind, see its
  PROVENANCE.md): `S50` = GCNS ≤ 50 pc, 40,199 stars, 35,594 positions after 0.1° merging. `ETZ` (primary) = the whole
  Kaltenegger & Faherty (2021) list, 2,034 stars, 1,717 positions after merging. Secondary ETZ lists, reported with
  their own local p-values but **outside** the family-wise trials: K&F "in the ETZ now" (1,402), Kaltenegger & Pepper
  (2020, 1,004), Heller & Pudritz (2016, 82) and the geometric ETZ from GCNS ≤ 100 pc (1,415). Control `C50_100` =
  GCNS 50–100 pc outside the ETZ (216,058 merged positions); for tests that need a set of the same size as a target set,
  a random subsample of `C50_100` with the same declination distribution is drawn (seed fixed in code).
