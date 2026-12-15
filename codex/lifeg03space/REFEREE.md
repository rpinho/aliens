# Referee record: lifeg03space

**Verdict: PASS-WITH-NOTES** (blind referee, batch 02)

* Question: Does the 1,119.45 d orbit candidate (G03) survive Kepler/TESS space coverage and an RV check?
* Headline: Fits Kepler gap; TESS missed both later repeats; RV check cannot identify the period (339/8192 global); no evidence for technology/life
* Numbers rerun: SHA256 check OK; coverage.py -> window.txt identical; orbit.py -> orbits.txt identical (G03 gain 5.6725, K 139.54, local 71/8192, global 339, Gaussian 236, injection 4460/359; eccentric example 21.0001 h, 404.4 kg/m3, K 239.9 at e=0.30)
* Referee notes: Reruns done with output to $TMPDIR (replay.sh would overwrite files). Shuffle/injection numbers rely on fixed seed (not varied). Candidate was chosen post hoc after seeing ground data; tests are exploratory (README says so). Best eccentricity sits at the grid edge 0.30, so the "feasible orbit" is only a consistency example. Wording is appropriately negative; TESS grazing overlap (3 timestamps at wide-interval edge) is disclosed. Full replay needs lifeperiod/data and the original env not present, so the Kepler re-extraction was not checked.

## Staging

Nothing was excluded.

No absolute local paths or personal details were found in the staged files; no text was scrubbed. Codex's findings and wording are unchanged.

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
