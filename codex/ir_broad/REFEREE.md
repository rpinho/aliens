# Referee report: ir_broad

**Verdict: PASS-WITH-NOTES**

**Question.** Is Hestia-2's SPHEREx 1.9–4.7 µm spectrum redder than 12 Gaia-matched field analogs (D5/D3 >1.18 and D6/D3 >1.35, frozen)?

**Headline.** D5/D3 ≈ 2.32× and D6/D3 ≈ 3.0× the peer level (PSF and aperture agree); relative ratios only, origin not established

**Numbers rerun.** `fixtures.py` and `tests.py` run (OK). Independently recomputed from object.csv: epochs per detector 20/24/23/39, median λ 1.887/2.878/4.051/4.703 µm, raw 4500 K-normalised ratio to D3 = 1.185/1.776/2.125 (PSF), 1.187/1.800/2.139 (aperture) — consistent with the reported 1.42/2.32/3.02 after dividing by a peer level of ~1.2–1.4. From control_photometry.csv: 96 eligible controls, max D5/D3 1.095 (<1.106), p90

**Referee notes.** D6/D3−1

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `field.csv` | 2812400 | `a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d` | over 500 KB |
| `field.npz` | 29478348 | `7ce913e8ef265892b0ae3b2c3b2bfb303da394305593dfb5d99a5cc0df59c27c` | array file; only one .npz/.npy per study is staged |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `field.csv` | 2812400 | a286a13d68c41f95ca37af6e26d6dce4642efe173161bae3e35bfea9c444107d | bundle |

Still excluded: `field.npz` (29.5 MB, over the 25 MB per-file limit) is still left out.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
