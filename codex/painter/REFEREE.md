# Referee record: painter

**Verdict: PASS-WITH-NOTES**

## Referee notes (blind run)

- Question: Does HIP 116215's P24-06 drifting line (Green Bank) reappear in off-star pointings 39/41/43?
- Headline: Predicted track carries excess in the off-star scans 39 and 41 but not 43. This favors interference. No adjacent-scan continuation. Not a stationary carrier.
- Numbers rerun: Reproduced from `spectra.npz`: on-star slopes and offsets (−0.192/−0.132/−0.172 Hz/s; +581.2/452.7/363.3 Hz), near-control counts 0/2/302 and combined 0 of 1,182, quadratic-model counts, one-channel counts (0/146/962), alternate-fit consistency (16/16/12) and the 99.72 Hz and 196.85 Hz Doppler bounds.
- Notes: `replay.py` **aborts**: `controls39/41/43.npz` are absent. The "wider controls" column (0/5/1330 of 4,096, pooled 25) can only be compared with the stored `broad.csv`, where it matches. The README says the replay checks those files. They are not shipped. The exploratory, post-hoc and unblinded framing is stated honestly. The prediction rests on selected maxima and the slopes differ from the paper (−0.212 Hz/s). The HIP 22044 check is sparse and the text says it cannot test the paper.

## Excluded from staging

- `controls39.npz` (1,469,827 bytes, SHA256 `5711b311262df8c836f4513b13e8ee25c7c0d5861fbb4c03fa3eed0609ed8c71`): second binary array: only one .npz/.npy per study is staged.
- `controls41.npz` (1,469,775 bytes, SHA256 `04d38fb8c4562c6cc24ab3b481f59068ef3947a11efe926bca37bfb28c7ddf02`): second binary array: only one .npz/.npy per study is staged.
- `controls43.npz` (1,469,470 bytes, SHA256 `74b5917a16228413c1bfc8e0cabac8568322419ff93228032a970c7752a07ef1`): second binary array: only one .npz/.npy per study is staged.

Checksum files are Codex's originals (restored 2026-12-15): lines for files not published here are kept.npz; removed line for excluded controls41.npz; removed line for excluded controls43.npz. The original hashes are listed above.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `controls39.npz` | 1469827 | 5711b311262df8c836f4513b13e8ee25c7c0d5861fbb4c03fa3eed0609ed8c71 | bundle |
| `controls41.npz` | 1469775 | 04d38fb8c4562c6cc24ab3b481f59068ef3947a11efe926bca37bfb28c7ddf02 | bundle |
| `controls43.npz` | 1469470 | 74b5917a16228413c1bfc8e0cabac8568322419ff93228032a970c7752a07ef1 | bundle |

`SHA256SUMS`: Codex's original lines for the added files were restored (restored 3 lines); each was checked against the file.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
