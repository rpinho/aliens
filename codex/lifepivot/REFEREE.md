# Referee record: lifepivot

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Do VISTA VIKING images show extra light north of the DESI 8378 A source, along the previously predicted direction?
* Headline: Z and Y show the strongest excess along the predicted direction (1.26"), none of 27/28 comparison stars matches it; strengthens the case for blended light but cannot say which object emitted the line; primary J/Ks colour test failed S/N; no artificial-source evidence
* Numbers rerun: Scratch copy: SHA256SUMS OK; direction, fit, blindnoise, coherent, baseline .py -> .txt all byte-identical. Z S/N 30.3, excess 12.31% vs max control 8.55%; Y 17.9, 18.46% vs 15.40%; 0 control hits; same-sky mean score (5.252+3.575+3.956+2.961+2.481)/5 = 3.65
* Referee notes: stamps.py/wcscheck.py (need raw cache) not run; J S/N 10.0 and Ks 5.1 not found in any shipped output (cannot be verified here). field.png embedded in README is not in the folder; links to ../imaging, ../spectra (KiDS control list, earlier Legacy prediction) point outside the folder, so the "predicted position fixed before VISTA" and the KiDS/Legacy support cannot be checked. Per-band same-sky tests: in baseline.txt 3 (Z), 2 (Y), 0 (J), 4 (H), 21 (Ks) patches exceed the target, so single-band evidence for H/Ks is weak and the "strengthens" claim rests on the Z/Y direction test plus a post-hoc average on reused sky; README admits no false-alarm probability. Ratios (0.16/0.25 Z, 0.55/0.87 Ks) are model-dependent. Wording OK.

## Staging

Excluded from this bundle (SHA256 of the original file given so it can be matched later):

* `field.png` (322,418 bytes): file type .png not staged (archive-data excerpt/image). SHA256 d7f572701e814ccf03d07ae1918cf7723d381dd944425346acb2df1977b1ae6a

Checksum lists edited: the lines for the excluded files above were removed from `SHA256SUMS`; all other lines are unchanged.

The README embeds `field.png`, a figure of VISTA archive images made by `chart.py`; the image is not in this bundle and the link will not render.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

## Amendment 3 (combined re-run)

Still excluded: `field.png` (a figure image) is still left out.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
