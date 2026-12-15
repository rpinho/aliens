# One channel changes the HIP 100064 comparison

**The additional 30 measurements pass with two predictions for the frequency track and fail with the third.** Thus the positive result depends on how we connect the three measured peaks. All three predictions use the same target measurements and the same three-channel aperture. The largest difference from the initial prediction is one bin, about 2.84 Hz.

| Prediction | Joint score | Equal or stronger shifted tracks out of 1,120 | Pass |
|---|---:|---:|---|
| Original adjacent pairs | 3.46 | 1 | Yes |
| Single fitted line | 2.42 | 23 | No |
| Quadratic through the three centers | 4.19 | 1 | Yes |

The [original result](../hip100064/README.md) was already known before this comparison. These outcomes are correlated. The stronger quadratic result offers no independent confirmation. An additional observation in another direction or a separate telescope would carry more weight. None of these tracks currently identifies the emitter.

Run `sh verify.sh` with Python, NumPy, SciPy and the hip100064 folder alongside this one. Two independent polynomial implementations agree on 2,048 injected trajectories. In 2,048 simulated positive tracks all detected the planted power and none matched a displacement of eight channels. These tests check indexing and signal recovery in idealized conditions. [Plan](PLAN.md) · [Results](scores.csv)
