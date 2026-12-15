# Referee record: lifehlow

**Verdict: PASS-WITH-NOTES** (blind clean-room referee, appeal round 2026-12-15)

* Question: Is the Jan 2011 W2 low real, and could a stationary neighbor supply the extra light?
* Headline: The low survives (8.69 % catalog, 6.87 % aperture vs 2016; 38.1 %/36.5 % vs 2019). Stationary-source fractions ≥10–20 % in 2011 are disfavored in the simulated cases; 0–5 % stay open
* Numbers rerun: **photo.py and fallback.py reran and rewrote paired/power/low and alt2/alt3 tables byte-identical**, so the aperture and Gaussian deficits reproduce from the bundled stamps. fallback.py also rebuilt the excluded `alt2_paired1.csv`, and baseline.py rebuilt `field2.csv`, both byte-identical to the manifest hashes. The catalog and motion steps are blocked (`unwise.csv`). catalog2.csv, gates.csv, measure.csv and challenge.csv match every table entry (e.g. 96/94, 105/105, 106/106 of 107; 4/128, 123/128, 23/128)
* Referee notes: "Disfavored" means sample performance on 107 field stars that share frames, not a confidence statement (stated). The 2016 aperture comparison passes only with the S/N ≥ 30 fallback, and the Gaussian counter-check fails its FP gate. The motion amplitude could not be re-executed here

## Referee detail

- **Reruns:** photo.py and fallback.py re-executed from the bundled 11×11 stamps and rewrote `paired*/power*/low*` and `alt2_*/alt3_*` byte-identical. The excluded `field2.csv` and `alt2_paired1.csv` were regenerated with the manifest hashes. catalog.py, baseline.py, injection.py, judge.py and review.py are blocked by the unstaged `unwise.csv`.
- **Checks:** catalog2.csv dips 0.0869/0.0929/0.3814, floor 0.0494, worst floor 0.0177/0.332, FP 4/128, recovery 123/128, worst FP 23/128. alt3_low2.csv aperture 0.0687 (e = 6, S/N 60, 31/35 recovery), 2019 aperture 0.3645, Gaussian 0.3734. measure.csv and gates.csv reproduce the motion table: S100 0.096/0.139 at 96/94; S90 105/105; adverse 0.983 at 10 %: 0.116/0.130 at 99/99; brighter 0.983 at 20 %: 0.090/0.095 at 106/106, min 105, ≤1 FP.
- **Caveats:** the 2016 aperture comparison relies on the S/N-30 fallback mask chosen after the primary mask failed (frozen before looking at the target, disclosed). "Disfavored" is per-scenario control performance. The motion amplitudes could not be re-executed here.

## Staging

Staged from Codex's working folder `src/` under the release rules. Absolute local paths were replaced with `<local>`.

Left out of the staged copy the referee saw (sha256 where a file):

- `.git/`: excluded dir (vendored/cache/git/raw)  
- `alt2_paired1.csv`: over 500 KB 675819 43fa79e019a9186cec9022ef9564f908c37016edfb2835d0d6b84463c6287fd2
- `cubicindiv2.csv`: over 500 KB 1460757 4ca2c59d8580f60dacfc14b4d770ae8d906a15dc831806a518bfcf00203a46a1
- `field2.csv`: over 500 KB 2675161 d71a1a24b872524cf0a29fbbcdaab1e93c4a7ecfab5bd0f4186847e66781e583
- `fourierindiv2.csv`: over 500 KB 1458793 4c6cf5a0017fd84e115d845282caac7bfc09ac588ac1b51bb9d3158439db1231
- `merged.tbl`: type excluded (.tbl) 13488 789c0e2fa8f17cca1a66de6bf483db2a017c0fe9e7ae179cafa7afeafc07b7ec
- `post.tbl`: type excluded (.tbl) 8945 c0bed1c76ca5fb0766cc8b3b6b356989b8232f54309ec2a424e3bf5c21ee9d79
- `post1.tbl`: type excluded (.tbl) 14165 bbb9acbe198cadae749de635c6067dcd64c081f005d6fe624f8c592477c424fe
- `post2.tbl`: type excluded (.tbl) 8945 c0bed1c76ca5fb0766cc8b3b6b356989b8232f54309ec2a424e3bf5c21ee9d79
- `unwise.csv`: over 500 KB 2056042 12082b7551b07960832de86766e74b2a7039dd13a4cce5ce839f3561727cf1d6

Seen by the referee but not in this repository (over 2 MB; they are in Zenodo version 1.1, doi:10.5281/zenodo.25249752):

* `field1.npz` (17090082 bytes) sha256 f9a55694503e0f2f7eab2b28f34174476186b5b059a1ce3ac3f1127043864682
* `field2.npz` (17406471 bytes) sha256 b47d20291049dbc85375ebfa0277b97eb46a2ad77de778508bd2d0ada0af03c3
* `object1.npz` (2069379 bytes) sha256 775f8fdffa3a64fb5f4d40e0402438e69267e5a4ed5e955d8c3c8a9de6d6defd
* `object2.npz` (2196535 bytes) sha256 c44dbce3a29b19427b6bcaab1d67de5878e0b938fe9b583685fe5d09ec60db17

`SHA256SUMS`: 13 lines removed for files not published here, 0 lines updated for files changed by the path scrub.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
