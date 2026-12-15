# HIP 1444 and two nearby radio frequency windows

[Painter et al., Figure 21, p. 26](https://arxiv.org/pdf/2412.05786#page=26) shows HIP 1444 at a reference frequency of 1412.48555 MHz, close to the frequency reported for HIP 100064 and HIP 54677. The three examples occur on different dates. A shared display window alone cannot tell us whether the same emitter was present.

**The three peaks move in the same direction, but at changing rates.** The one-bin fits gave −0.13, −0.10 and −0.02 Hz/s. A single fitted straight line missed the middle visit by 15.18 Hz, above the 5.67 Hz tolerance. The printed slope, −0.071 Hz/s, predicts frequencies 36.13 and 26.76 Hz above the peaks on the second and final visits. One other frequency block was stronger in every scan. The three-bin diagnostic beat all comparison blocks but still failed the straight-line test. Consequently no predicted off-target trajectory was tested. A feature with variable drift or several different lines could cause this. A failure of the stronger constant-drift hypothesis does not contradict a local slope in the paper.

The nearest measured peak at either earlier star was more than 470 Hz away. Across six fixed earlier frequencies and slopes in each of the six scans, the strongest score was 2.19, with 18 of 782 shifted windows at least as strong. Neither check establishes a common signal. [Peaks](peaks.csv) · [Pairwise differences](pairs.csv) · [Fixed apertures](aperture.csv)

The initial image comparison failed on every panel at the assumed 512-bin grid point. A [separate fixed-center comparison](../hip1444_label/README.md) matched all six scans using the nearest raw channel to the printed plot center. The frequency offset was identified from metadata before assembling the complete observation. Neither image test changes which frequencies were used to search for peaks.

## Observations

The six files correspond to 14 May 2016. The published 57522.55365 is consistent with integer day 57522 plus 55,365 seconds (15:22:45 UTC). Interpreting it as a decimal MJD would put the start 7,529.64 seconds earlier. We checked the file names, target names and header times for all six visits. The spectrum contains 16 integrations of 17.986 s with a channel spacing of 2.8355 Hz. We compared the adjacent sky pointings using the elapsed seconds in the headers. These are telescope-frame frequencies.

The original [plan](PLAN.md) sets a fixed volume around the nearest 512-channel grid reference. We used one bin as primary and three as a check, searching 61 slopes and 1,536 bins per block. Twenty nearby blocks of equal width use the same search. We required a score above 8 in each on-target scan, greater than every comparison block. A fitted line through the three midpoints must be within two bins in every visit and have a slope within 0.03 Hz/s of the three individual estimates. The printed slope is separately checked against all three midpoints. A prediction for the comparison visits is allowed only if the primary line passed.

The prior observations from the [Green Bank comparison](../greenbank/REPORT.md) are [numbered](reference.json) 0, 2 and 4 for HIP 100064 and 6, 8 and 10 for HIP 54677. We compared their frequencies and slopes to the three peaks, also summing power at the exact earlier tracks translated to each scan midpoint. Those sums use 782 comparison shifts and are descriptive. [Further tests](TESTS.md)

## Reproduction

Run `sh verify.sh` in a working copy with Python 3.12 and NumPy. The controls include 2,048 random noise scans, 2,048 planted tracks and 2,048 scrambled scans. All planted tracks passed and neither negative control produced a trigger. Eleven of 2,048 randomized scan triples passed the linear fit. The panel comparison recovered 2,048 simulated images and no unrelated images or time- or frequency-shifted controls. Each hidden offset test checks the arithmetic of the pipeline. Real radio backgrounds violate Gaussian noise assumptions. The scores cannot be interpreted as significance levels.

For optional reacquisition, create an empty ../cache and run fetch.py with requests, NumPy, h5py and hdf5plugin, then pack.py and verify_cache.py. The cached [Green Bank archive index](times.json) came from [Breakthrough Listen](https://seti.berkeley.edu/opendata/). [Recorded byte ranges](headers.json) include every retrieved range and its hash. The optional PDF extraction in pdf.py uses PyMuPDF and the pinned PDF at ../../painter99572/paper.pdf in the research workspace.
