# Multi-Survey Archival Audit of Published Dyson-Sphere Candidates and a 150-pc Gaia DR4 x AllWISE Sample

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25736487.svg)](https://doi.org/10.5281/zenodo.25736487)

![Multi-Survey Archival Audit Summary Card](assets/dyson_zero_contamination_card.png)

## Summary

Uniform archival audit of **393 unique mid-infrared-excess stars** (`10` Project Hephaistos M-dwarfs, `53` Contardo & Hogg 2024 FGK candidates, and `331` fresh 150-pc `W1 - W3 > 1.5` mag stars from `158,870` WISE-selected quiet main-sequence stars; 1 exact overlap: `Hephaistos_A == Fresh_159`) combining **ESA Gaia DR4**, **LOFAR LoTSS DR3** (144 MHz, Shimwell et al. 2026), **RACS-low/mid/high**, **VLASS**, **NVSS**, **FIRST**, **CatWISE2020**, **AllWISE**, **2MASS**, **DES DR2**, and **VHS DR5**:

- **Project Hephaistos (A-J):** **7 vetoed** (`A, B, C, G` published radio/blend; `H, I, J` marginal W3 SNR 2.2-2.4 + `I` has an 11.5" Gaia DR4 neighbor), **1 new suggestive radio match (`D`: LOFAR LoTSS DR3 `ILTJ232751.20+050628.0` at 2.37" NW, 1.77 mJy, 8.26 sigma peak, local Poisson $p_{\rm all}=0.00060$, $p_{\ge}=0.00024$; W3 centroid lies NE so high-resolution radio/MIR imaging is required)**, and **2 unresolved (`E, F`)** outside Northern LOFAR coverage.
- **Contardo & Hogg (2024) (53 FGK):** **40/53** fail hard vetoes (10 explicit radio hits including 4 new in LoTSS DR3; 15 DR4 beam neighbors; 2 DR4 NSS binaries); **13/53** survive W3 checks; **1/53** (`Contardo_50`, known Moor et al. 2021 extreme debris disk) survives dual-band (`W4 >= 3.5`).
- **Fresh 150-pc WISE Sample (`158,870` stars):** **331** with `W1 - W3 > 1.5` mag (`92/331` hard-survive); **136** dual-band (`W3 >= 5`, `W4 >= 3.5`), of which **112/136 (82.4%)** fail automated hard vetoes (**121/136, 89.0%** if Gaia H-alpha emission is also vetoed).

## One-Command Offline Verification

```bash
pip install -r requirements.txt
python3 verify_all.py
```

See [REPORT.md](REPORT.md) for the full methodology, tables, and limitations, and [PRIOR_ART.md](PRIOR_ART.md) for literature context.

**Zenodo Archive:** Version DOI [10.5281/zenodo.25736487](https://doi.org/10.5281/zenodo.25736487) | Concept DOI [10.5281/zenodo.25736486](https://doi.org/10.5281/zenodo.25736486) (CC-BY-4.0).
