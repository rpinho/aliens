# Referee report: ir_late

**Verdict: PASS-WITH-NOTES**

**Question.** With W2 imaging extended to Jan 2024 (13.95 yr), does the 4.6 µm centre of light of Hestia-2 still move at the Gaia rate (vs a constant 50% stationary blend)?

**Headline.** 103.15 mas/yr (Gaussian) and 103.37 mas/yr (moment/median) along Gaia's 104.31 mas/yr direction (98.9–99.1%); disfavours a constant-half stationary blend; no source identification or technology claim

**Numbers rerun.** `coverage.py` (SPHEREx footprints 75+39=114, 37+19=56 spanning 4.6 µm) and `test.py` (synthetic 5000 full/half pairs all classified) run and match. `audit.py`, `validation.py open`, `measure.py` fail: controls.csv / validation.csv (per-frame measurements) not shipped. Independent refit from holdout_months.csv (11 visit-months, scan-orientation intercepts, LS): east/north +42.413/−94.180, along 103.155 mas/yr — exact match to holdout_stars.csv; moment LS 102.62 (shipped 103.37 is the ≥5-yr median-secant variant). validation_gates.csv: 443 selected, 67 eligible, abs90 7.73/8.63, max 16.59/21.85, false_half 0 — matches README (zero of 67 → 4.37% upper 95%).

**Referee notes.** Target trend is reproducible from monthly positions; per-frame fits and the 67-control calibration are shipped results only. README is candid: two earlier endpoint designs failed (retained in original/), 11 visits only, moment method falsely flags 41/5000 full-speed masked pairs, only 13 controls as bright as target, 15 controls equal/exceed the 5.28 mas/yr perpendicular component, shared detector frames with earlier analyses, a varying blend or two fixed emitters straddling the path could mimic motion. "Disfavours half-stationary" is the right strength; fraction of motion ≠ fraction of light.

## What was excluded from staging and why

| file | bytes | sha256 | reason |
|---|---:|---|---|
| `controls.csv` | 690127 | `a534c9619263b2b74474a13ba7dc365455767e4e309abe7c3fca9e3fd2bbb93f` | over 500 KB |
| `target.npz` | 1015795 | `7e104f2b3c9c5706825d3405b9d60c5a42e9773000c36d56e0f5693472138629` | array file; only one .npz/.npy per study is staged |
| `validation.csv` | 1309277 | `5f7b0e75a5bc50fd22cb7497fc6c55da6e858794adffd29f4f0a8de702825884` | over 500 KB |
| `validation.npz` | 5656178 | `e5ace90cad45e563910d454b21cd15ab07dbf875d5c13d7909e32004a6f3c71c` | array file; only one .npz/.npy per study is staged |

Scrub: no local paths, hostnames or personal details were found, so no file text was changed.

Not included here: the referee's batch-level tables. Reruns were done on copies; staged files were not modified by the referee.

## Amendment 3 (combined re-run)

Files added under Amendment 3 (from Codex's bundle, or its work folder where marked):

| file | bytes | SHA256 | source |
|---|---|---|---|
| `controls.csv` | 690127 | a534c9619263b2b74474a13ba7dc365455767e4e309abe7c3fca9e3fd2bbb93f | bundle |
| `target.npz` | 1015795 | 7e104f2b3c9c5706825d3405b9d60c5a42e9773000c36d56e0f5693472138629 | bundle |
| `validation.csv` | 1309277 | 5f7b0e75a5bc50fd22cb7497fc6c55da6e858794adffd29f4f0a8de702825884 | bundle |
| `validation.npz` | 5656178 | e5ace90cad45e563910d454b21cd15ab07dbf875d5c13d7909e32004a6f3c71c | bundle |

Analysis by Codex (OpenAI) under Ricardo Pinho's direction; refereed blind by Claude (Anthropic) on 2026-12-15. Not peer reviewed.
