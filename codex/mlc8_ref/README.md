# Robustness of the HIP 62207 comparison

A fit to 48 on-star row maxima predicted elevated power in 36 of 48 comparison rows. The predicted three-channel window beat 69.6% of the local controls on average, with 68.1%, 65.0% and 75.8% in the three visits. None of 1,986 shifted predictions matched this mean rank. This strengthens the interference interpretation for MLc8. The six [published scans](https://github.com/PetchMa/ML_GBT_SETI/tree/5f9c006a2960683969d9face28119af4d5b410b5/data_archive) overlap the earlier analysis. The emitter remains unknown.

The Theil–Sen slope was +0.14302 Hz/s. Each fit withholding an on-star visit passed, as did ±1 bin shifts. Ordinary least squares failed with a +0.17547 Hz/s slope and a 45.3% mean rank. Two on-star maxima exceeded three bins from the robust line, one by 496 bins.

All 2,048 synthetic injections passed, compared with zero unchanged and four scrambled positions. Synthetic controls test the rank threshold and the three positive visit averages. The scrambled case independently displaces each injected position by up to 30 channels, counting only contributions to the central aperture. The local comparison remains unchanged. Background offsets sample with replacement. These tests share data, and no search-wide probability is inferred.

Run `python3 -B rank.py` using SciPy and NumPy. [Plan](PLAN.md) · [Numerical results](results.txt). The numeric extract is the same as the Ma cutout in the MLc8 study.
