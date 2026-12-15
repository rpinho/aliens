# Referee report: lifeexclude

**Verdict: PASS-WITH-NOTES**

**Question.** Why does Kepler lack usable data at the predicted fifth (W5) repeat of Tabby's Star, and could the extra (compromised) raw pixel data recover or exclude a 1.1% transit there?

**Headline.** The lost interval (Q12 cadences 51465–51685) is a manual-exclusion block shared exactly by all 139 control stars and coincides with a documented coronal-mass-ejection interval; recovered raw counts cannot establish or exclude a 1.1% repeat (≥90% recovery with ≤1% false triggers fails for every method); W5 remains unresolved

**Numbers rerun.** `metrics.py`, `recovery.py`, `second.py` could NOT run: ensemble.npz is not shipped. SHA256SUMS passes for listed files. Recounted from shipped central.csv (nominal centre, median subtraction, controls only): published SAP 7/31, calibrated aperture 9/16, raw aperture 14/16, calibrated central 1.7 px 13/16, raw central 15/16 injected hits — exactly the README table. checks.csv/metrics.txt confirm 140 stars (105 on ch. 56), 44 event cadences, 0 manual-flag deviations and 0 pixel/light-curve flag disagreements, cosmic-ray aperture flags on 409 target cadences, calSAP coincident-sum max error 8.2×10⁻⁸ (README 7×10⁻⁸), supported-period count 0 for accepted SAP.

**Referee notes.** Title "Why Kepler missed…" is stronger than the body ("coincides with", "cannot establish"); the body is properly hedged and the cause rests on cited Kepler release notes/handbook (external, not checked). The false-trigger column, 8,192-draw recovery rates (88.8%/2.1%, 91.6%/80.9%, 71.3%), and 3/48 and 8/104 midpoint-test false triggers are shipped-only. Zero of 16 false triggers cannot validate 1% reliability; draws resample the same stars. Pixel-derived estimators (extra 14 sums on compromised cadences) are not validated; synthetic injections do not replay the pipeline. Post-look design (pixel extension motivated by finding finite pixels) is locally locked only. No technology claim.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `ensemble.npz` | 11810478 | `809acf1cc07860e7e3ad7b99c8feb71f4bc363ca54f2672c3a9ae563533595d0` | array file; only one .npz/.npy per study is staged |
| `pixels.npz` | 2293219 | `f47865c5d35868132a8f153920cd8afed94c0bf372ad5ea44819c3e75aaf2989` | array file; only one .npz/.npy per study is staged |

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `ensemble.npz` | 11810478 | 809acf1cc07860e7e3ad7b99c8feb71f4bc363ca54f2672c3a9ae563533595d0 | bundle |
| `pixels.npz` | 2293219 | f47865c5d35868132a8f153920cd8afed94c0bf372ad5ea44819c3e75aaf2989 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 2 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
