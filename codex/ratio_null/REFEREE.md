# Referee record: ratio_null

**Verdict: PASS-WITH-NOTES**

## Referee notes (blind run)

- Question: How surprising is the 5:2 drift ratio between MLc3 and MLc8?
- Headline: Not very. A pre-chosen 5:2 match occurs in 0.90% of simulated unrelated pairs. Allowing any of 25 fractions gives 23.59%. Constrained to the same endpoints, 58.10% agree as well.
- Numbers rerun: `run.py` in a temporary copy: 295 of 32,768 (0.009), 7,731 (0.23593), 58.10% (19,039), 14,832 (0.45264) and all other model rows. The regenerated `sensitivity.csv` is byte-identical to the shipped one. Tolerance 3/7 channel reproduced.
- Notes: The 9-point input is a hand-copied list of peaks. The simulation models (smooth quadratic drifts) are illustrative, and the README says so. It makes no claim about a source.

## Excluded from staging

Nothing. Every file in the Codex bundle was staged.

No text was scrubbed: the staged files carried no local paths or personal details. All source files kept Codex's wording unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
