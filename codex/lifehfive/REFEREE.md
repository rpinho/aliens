# Referee record: lifehfive

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Does the frozen 4500 K + 1150 K spectrum (lifehphys) predict five summer ZTF i observations without refitting?
* Headline: Yes, all five within ±0.10 mag (worst 0.089 PSF, 0.064 aperture), all with the same sign
* Numbers rerun: Pipeline blocked (ATLAS9, `pass/*.xml`, `../private`). The optical.csv deltas and no-colour 0.151, individual.csv shape counts (108/177) and every joint.csv verdict (all five fail at 1.25; 24/24 feasible after dropping Aug 8; 1.30 behaviour) match the README
* Referee notes: In i the 1150 K component contributes almost nothing (cool/star ≈ 1e-5 in r, cert_photo.csv). The test therefore checks the photosphere normalization and colour interpolation, already fit to ZTF g/r. It is not evidence for the thermal component. All residuals share one sign (model fainter by 0.01–0.09 mag), and the ±0.10 gate is wide

## Referee detail

- **Checks:** optical.csv deltas +0.013, +0.089, +0.061, +0.068, +0.034 (aperture max 0.0637, no-colour max 0.151). individual.csv: at the 27-min epoch, 108 aperture and 177 profile shapes pass ±0.10. joint.csv: all five fail at 1.25 for both methods; dropping Aug 8 gives 24/24 feasible; at 1.30 ±0.25 both pass and at ±0.10 only aperture passes.
- **Caveats:** the 1150 K component is negligible at optical wavelengths, so this "two-component" success is a photosphere-colour check whose stellar scale was already fit to ZTF g/r. The common sign of the residuals points to a shared offset that the ±0.10 gate cannot detect (the study acknowledges low power against common offsets). Aug 8 was known beforehand from lifehseason (disclosed).

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `ckp00_4500.fits`: type excluded (.fits) 69120 a1b405f4ddbbfaa76bce9d72262df75a1d39a25dc48c2769f46f4fe0b4c725af
- `ztf_exposure.out`: type excluded (.out) 77518 778751bf8cdc16d9d44d3cbd36ce3bf357f24cf51176bd7535f5d249b4ab0443
- `pass/SDSS.g.xml`: type excluded (.xml) 14873 ea4dc3871f0c5dcd9ef276fcebe5e9bca6abd80cdb18abf055bba207a92fc119
- `pass/ZTF.g.xml`: type excluded (.xml) 207388 93f3058382cab11609579f999178a527916a9f63f8be01dbca9ff1e46a9c0100
- `pass/ZTF.r.xml`: type excluded (.xml) 317585 754e2be11327a57dc7c3b04b264fad2209b31e3e2e6fff9789f9459836c13380
- `pass/g.xml`: type excluded (.xml) 21201 a12e92c519f4d5c078a0d235ad5e0ec8f2c5ee0a677e3b90ce290c9d551c0b2a
- `pass/i.xml`: type excluded (.xml) 20656 83f5ef8082c692964fbd0deca27a81d634b2e93d023ab2f2d7abcc672eebb66d
- `pass/r.xml`: type excluded (.xml) 21584 7ad21faca8bfee5d7d9c82a1aac51c2b1bbdd0ce23e57e17d5abc539823b4b6c
- `pass/z.xml`: type excluded (.xml) 19603 ec90e31ed4c0f9bd0454823444a61bff2893599dc050914fc7c4d92c6187d6be

`SHA256SUMS`: 9 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
