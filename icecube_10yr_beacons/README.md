# Exploratory Search for TeV Neutrino Beacons Toward Nearby Stars (< 50 pc) and the Earth Transit Zone (IceCube 10-Year Public Track Data)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25705929.svg)](https://doi.org/10.5281/zenodo.25705929) (Concept DOI: [10.5281/zenodo.25705928](https://doi.org/10.5281/zenodo.25705928))

**Author:** Ricardo Pinho (ORCID: [0009-0006-2744-2599](https://orcid.org/0009-0006-2744-2599))  
**License:** CC-BY-4.0 / MIT  
**Status:** Exploratory null result (Revision 4.2, dual clean-room refereed by Claude Opus 5.6 and GPT-6.3 Astra: both `VERDICT: ACCEPT`)

## Summary

We searched 10 years of public IceCube track data (`IceTracks-DR1`, 2008-2018; 1,134,450 events; 3,577.9 d livetime; `doi:10.21234/sxvs-mt83`) for continuous and time-clustered TeV neutrino beacons toward two nearby stellar catalogs:

1. **`S50` (Nearby Stars <= 50 pc):** 40,199 Gaia Catalogue of Nearby Stars (GCNS) members within 50 pc, merged at $0.1^\circ$ into 35,594 sky positions.
2. **`ETZ` (Earth Transit Zone):** 2,034 Kaltenegger & Faherty (2021) stars within 100 pc that can view Earth transiting the Sun within $\pm 5{,}000$ yr, merged at $0.1^\circ$ into 1,717 sky positions.

**Result:** **NULL RESULT.** Evaluating all 20 primary tests (`S50` + `ETZ`, T1 stacked + T2 multiplets, Zhou & Beacom pair-merged events in T2, band-exact energy lookup in T1) across 10,000 common event-level RA scrambles (`COMMON_SEED = 20261227`) yields smallest local $p = 0.1220$ (`ETZ SUM_full`) and joint global **$p = 0.4770$** (`ETZ` set $p = 0.3035$; `S50` set $p = 0.6059$). Both real positive controls (NGC 1068 and TXS 0506+056) pass in both independent pipelines (`pipeline_own` and `pipeline_skyllh`), and all four matched negative population controls pass ($p > 0.01$). No individual star exceeds background after trials (`S50` best $p_{\text{post}} = 0.5743$; `ETZ` best $p_{\text{post}} = 0.4633$).

Because strict C1/C2 calibration gates did not all pass and protocol deviations occurred, **confirmatory pre-registration compliance is explicitly withdrawn** and all results are presented as an **exploratory** analysis (see [REPORT.md](REPORT.md) Section 2.4).

## Key Artifacts

- [REPORT.md](REPORT.md): Full scientific report, tables, controls, and protocol deviation disclosures.
- [FREEZE.md](FREEZE.md) & [FREEZE.sha256](FREEZE.sha256): Original pre-registered protocol and SHA-256 hash.
- `results/referee_fixes_r4.json` & `results/unblind_results.json`: Complete reproducible R4 numerical results and synchronized consolidated archive.
- `results/per_star_s50.csv.gz` & `results/per_star_etz.csv.gz`: Per-star $TS$, $\hat{n}_s$, post-trial $p$-values, and nominal 90% CL band-aware Wilson-bounded Poisson-rate flux and luminosity limits for all 37,311 sky positions.
- `results/ckpt_r4/pmat_20x10k_common.npy`: Full $20 \times 10{,}000$ common-sky empirical $p$-value matrix.
- `results/referee_round4_opus.txt`, `results/referee_round4_astra.txt`, `results/referee_round4_1_astra.txt`, `results/referee_round4_2_astra.txt`: Independent clean-room referee reports (`VERDICT: ACCEPT` from both).

## Reproducing

1. Download the IceCube 10-year public point-source release (`doi:10.21234/sxvs-mt83`) into `data/raw/` and run `scripts/load_icecube.py --selftest`.
2. Build the target catalogs from VizieR with `scripts/build_targets.py`.
3. Compile the C accelerator:
   ```bash
   cc -O3 -shared -fPIC scripts/fast_psllh.c -o scripts/libfast_psllh.dylib -lm -lpthread
   ```
4. Run all tests:
   ```bash
   python3 -I pipeline_own/tests/test_pipeline.py
   python3 -I pipeline_own/tests/test_ul_strict_gt.py
   python3 -I scripts/fast_psllh.py --selftest
   ```

## AI Disclosure

Analysis code, dual-pipeline verification, statistical remediation, and independent clean-room adversarial refereeing were assisted by AI coding and reasoning systems (Gemini, Claude Opus 5.6, and GPT-6.3 Astra) under human direction and supervision by Ricardo Pinho. All numerical results, catalogs, and tests are deterministically reproducible from the archived scripts and public datasets.
