# Referee record: mlc8_ref

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: How robust is the HIP 62207 (MLc8) on-star-fitted drift prediction against local controls in the comparison rows (Ma et al. cutout)?
* Headline: Theil-Sen fit (+0.14302 Hz/s) predicts elevated power in 36/48 comparison rows, mean rank 69.6% (68.1/65.0/75.8%), 0/1986 shifted predictions match; strengthens the interference interpretation; emitter unknown
* Numbers rerun: rank.py rerun on scratch copy -> output byte-identical to results.txt (controls 0/2048/4; rank 0.69635, 36 rows, 0/1986; withheld/+-1 fits 0.65-0.70; OLS 0.17547 slope, mean rank 0.4526, fails)
* Referee notes: Reproduces fully from the shipped snippet.npz. Caveats: it is a robustness check on the same data used to fit (README: overlaps earlier analysis; "no search-wide probability"); OLS fails and the robust fit only survives because Theil-Sen ignores two outlier maxima (one 496 bins off) - a reader should know the result depends on that choice; +1 bin shift drops to 34/48. "Strengthens the interference interpretation" is a reasonable but interpretive phrase: the numbers show an on-star-fit line is also present in comparison rows, not that interference is established. No alien claim.

## Staging

Nothing was excluded.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
