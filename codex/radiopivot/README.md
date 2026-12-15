# A turn in the HIP 99572 frequencies fails to predict twelve more scans

A sinusoid fits the original three measured frequencies and the changes within each scan. **The fitted curve missed in both sets of six additional Green Bank pointings, 40° to 49° away.** A source confined to HIP 99572 could disappear when the telescope turns away. So could intermittent interference or a signal following a different curve. These tests cannot choose among those explanations.

## Can the turn distinguish a source?

The earlier [three measured peaks](../painter99572/peaks.csv) have local rates of +0.04, −0.07 and −0.09 Hz/s. We tested a sinusoidal frequency wobble both in telescope coordinates and after adding the expected effect of Earth’s motion toward HIP 99572. We allowed two frequency bins and 0.02 Hz/s of error at each of the three epochs. These tolerances are choices, without calibrated measurement uncertainties. The [forecast](model.txt) was frozen before downloading the additional spectra.

- Without the Earth term the lowest weighted loss occurred at 4,148 seconds. A purely Doppler interpretation would imply a peak line-of-sight acceleration of 0.019 m/s². **The period is poorly constrained.** Of 4,096 tested periods between 30 minutes and two days, 789 least-squares fits passed. Allowing alternative linear coefficients at each period yielded 1,107 feasible periods from 3,293 to 11,299 seconds. Predictions from accepted least-squares fits span as much as 336 Hz at the new scan midpoints.
- With the HIP 99572 Earth-motion term, no tested period passed at nominal inputs. Even a [minimum worst-error fit](feasibility.txt) needed 2.229 normalized units against a cutoff of two. This uses a discrete period grid and circular motion. It cannot rule out a celestial source. One of 4,096 perturbations within half a bin and 0.005 Hz/s gave a passing least-squares solution in this frame.
- Only 1,243 of 4,096 noisy synthetic curves recovered the planted period within 10%, even though all admitted acceptable fits. Shuffling frequencies and derivatives independently left 2,335 feasible. This is a counterexample to interpreting a short arc as evidence of an orbit. [Controls](verify.txt)

## New spectra

The [test plan](PLAN.md) fixed the telescope-frame least-squares curve as primary. Evaluating the predicted frequency in each integration and comparing pooled three-channel power against 3,010 frequency displacements produced these results.

| Scans | Scaled score | Displacements as strong | Positive scans | Clock rank of 720 |
|---|---:|---:|---:|---:|
| 3–8, before | 0.24 | 1,245 | 5 | 240 |
| 15–20, after | 0.29 | 1,170 | 5 | 148 |

The required score was above four with at most 15 displacements as strong, four positive scans and top-three timing rank. Neither width change, one-bin shift, sign reversal, the alternative frame nor a quadratic fit passed. Scores have no Gaussian interpretation. No stable narrow reference emerged and the direct reflected image falls outside these frequency extracts. [All locked outcomes](scoring.txt)

**The baseline varies strongly across the band.** One distant control block won repeatedly until we accounted for that gradient. Artificial signals of two standardized units per row passed the first power screen at only four of 8,192 translated positions across the two groups. After local normalization in 1,024-bin tiles, all 8,192 passed. The actual scores remained below one in both groups, while the original target visits scored 28.69, 39.66 and 21.33. The original comparison visits scored 3.45, 1.35 and −0.90. These checks followed inspection of the data. [Bandpass diagnosis](stress.txt) and [local sensitivity](local.txt).

## Replay

The [Breakthrough Listen archive](https://seti.berkeley.edu/opendata/) supplied 420 ranges totaling 638,278,238 bytes for 12 additional observations from 2016. The [catalogue](catalog.json) and [headers](headers.json) identify the files, timestamps, pointing directions and byte ranges. Independent [LZ4 and bit-plane decoding](independent.txt) reproduced all 6,291,456 extracted samples.

Run `sh replay.sh` using NumPy 2.5.5, SciPy 1.18.1 and Astropy 8.0.3 with Python 3.13.17 and the sibling [painter99572](../painter99572/README.md) folder. Add the original cache path as an argument for the independent raw decoder with Homebrew liblz4. Reacquisition is optional. Create a sibling cache folder, run `fetch.py` with requests, h5py and hdf5plugin, then `pack.py ../cache`. The [feasibility](FALSIFY.md), [background](STRESS.md) and [local](LOCAL.md) checks preserve their order relative to inspecting the data.
