# Referee record: lifevisfield

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Is there a repeatable four-beam signal in the VISIR science field?
* Headline: One compact ~17 mJy signal at (410,305) repeats in discovery and held-out halves; no other peak replicates
* Numbers rerun: completeness.py rerun from m/q caches: completeness.csv/.txt byte-identical; held-out family counts [1,107,119,68] and grouped ranks 1/4…1/128 recomputed from events.csv/m.cache
* Referee notes: detect/verify/morphology/stress need raw FITS or the excluded f.cache.npy. This is a pointed observation of the target, so finding one source near the pointing is expected; the README correctly makes no identification. Per-event matched flux trends with time (ρ=0.73, verify.txt), which the README notes only as the half split

## Referee detail

- **Question:** with a frozen odd/even split, is there a replicating four-beam point source in the VISIR science field?
- **Rerun:** completeness.py from the staged m/q caches reproduced completeness.csv byte-for-byte, along with the README recovery figures (10 mJy 99.6–100%, 9 mJy 79.9–100%, 3.5 mJy masked 97.9–100%, 3 mJy 89.0–98.8%, zero-flux 0/1 hits). From events.csv and m.cache I recomputed the held-out family counts [1,107,119,68]/128, the event signs [14,11,11,12], the means 16.902/16.999/16.805, and the grouped ranks 1/4, 1/8, 1/16, 1/32, 1/128.
- **Not rerunnable:** detect, verify, morphology, stress and tests (FITS or the excluded f.cache.npy).
- **Caveats:**
  - The field is a pointed observation of the target, and the search rectangle surrounds the pointing. One ~17 mJy source there is the expected result, not an anomaly. The README properly declines to identify it.
  - The permutation ranks assume exchangeable block signs. With few effective units the rank is only 1/16–1/128 (stated).
  - The per-event matched flux correlates with time (ρ=0.73) while aperture flux falls. The README does not claim variability, correctly.
  - The calibration inherits all of lifeviscal's caveats.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.replay2/`: excluded dir (vendored/cache/git/raw)  
- `.git/`: excluded dir (vendored/cache/git/raw)  
- `.replay/`: excluded dir (vendored/cache/git/raw)  
- `.gitignore`: type excluded (noext) 35 f518c13d0002be614b9f9019ec25637efb4d8a826d7c09db85da438ac9699417
- `f.cache.npy`: array over limit 58720384 267cd91b8c5da069e936324f545daa2504294ce495cc6a4295543d066fa1949d

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `m.cache.npy` (5493840 bytes) sha256 94e6c704c71cdc371f47bcb8dfcd55d51d335162a8aefd99c754b4bb3e5d6ee4

`SHA256SUMS`: 1 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
