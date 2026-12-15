# What a moving photocenter can tell us

**Conditional synthetic result.** A detectable offset can warn of blending. The absence of an offset gives little evidence of co-motion in the 50 mas example. No source identity, association with a star, or origin of its light follows. No real targets, external analyses, or instrument performance measurements were used.

## Test and limits

A star moves 100 mas/year along the x axis for ten years. There are 17 evenly spaced visits in alternating scan directions. The unresolved system has mean linear flux densities (1.30,1.22) at 3.4 and 4.6 μm, red variation of RMS (0.06,0.12) and independent errors (0.01,0.02). Positions have Gaussian noise per axis per visit. The star's track is known exactly. These are design assumptions. They omit parallax error, irregular cadence, resolution changes, asymmetric point-spread functions, and survey-dependent centroid or flux biases.

For a component at relative position D(t), its contribution to the first moment M=flux × centroid is its flux times D. Thus static light at a stationary sky position contributes a straight line in the stellar frame. A varying component adds δF × (R+vt). Fitting out intercept and time separately in both scan directions removes the static contribution. Fitting F and tF in the other band then tests for an offset or drift in variable light. A simultaneous variable star or multiple changing sources need not obey this single-component model.

- The [initial plan](FREEZE.md) and code were fixed at commits a845ae6 and a0c3e2b. Model A tests changes in the W2 moment against W1 brightness and time times brightness. B independently requires agreement in the two scan directions using W1 moments against W2 brightness. Both failed on shuffled moments. A flagged 12,392 of 29,922 red-selected controls and B flagged 794. They underestimated unrelated centroid scatter.
- The [second plan](REFEREE.md) and code were fixed at 9f2dca5 and 2228610 after inspecting those failures. C keeps A and requires an added two-term F test with residual scatter estimated per axis. On new seeds C flagged 65 of 29,913 shuffled controls (0.217%, 95% Wilson interval 0.171–0.277%), 2 of 29,914 co-located controls, and 2 of 29,915 with a static blend. C passed the restricted screen and failed the physical-origin gate. It remains exploratory.
- X and Y separately test stationary drift by adding 0.1 t F₂ to the x moment, removing the unknown constant position times F₂ and scan-specific trends, and looking for a remaining t F₁ effect. X uses a conservative formal error bound. Y estimates residual scatter. Both fail the required power at 50 mas. Rejection is evidence against the single stationary model only. Neither non-rejection nor a failed cut identifies a source.

### Detectable offsets depend on precision and matching

Each scenario uses 30,000 draws. C rates below are conditional on passing the position and color cuts. Radius is the stellar separation at the midpoint, averaged over random angles. The last column gives the fraction of **co-located** variables where Y rejected a stationary source. All precision levels are hypothetical.

| Error per axis per visit | C at 0″ | C at 0.5″ | C at 1″ | C at 2″ | Y at co-location |
|---|---:|---:|---:|---:|---:|
| 10 mas | 94.64% | 99.91% | 100% | 100% | 97.27% |
| 20 mas | 43.18% | 93.77% | 99.91% | 100% | 64.14% |
| 50 mas | 0.95% | 15.96% | 75.63% | 99.55% | 6.72% |
| 100 mas | 0.06% | 0.77% | 10.91% | 73.31% | 1.24% |
| 200 mas | 0.01% | 0.03% | 0.43% | 7.91% | 0.42% |

At 50 mas the first sampled radius clearing 80% with its lower pointwise 95% bound was 1.25″ (90.86%, interval 90.53–91.18%). At 15 mas a midpoint crossing reached only 72.78%, though Y reached 85.24% for co-location. **10 mas** was the largest sampled error clearing 80% in both directions at a midpoint crossing. This is a design target for these amplitudes, cadence and idealized controls. It is not an empirical instrument floor.

At 1.5″ a 1.5″ matching radius yielded 28,926 C flags in 30,000 draws. Tightening the match to 0.75″ left only 2,123 matched and 1,736 red-selected, with 490 flags (1.63% of all draws). At 3″ with the default cut just 2,171 of 30,000 were flagged. A pure scan-alternating variable never survived the red cut. Detection fractions among survivors can severely overstate completeness.

## Remaining counterexamples

- A shared 100 mas RMS flux-dependent centroid shift fooled C in 80.52% of selected co-located cases. Reversing the sign between scans reduced this to 0.27%. A constant direction offset alone gave 0.010%. Repeated noise realizations raised false flags to 1.30%. A bias identical to the theoretical centroid displacement reproduces both observed bands exactly.
- A **co-moving** variable displaced by 1″ was flagged 73.70% of the time, close to a stationary variable at 1″. An unrelated object moving 90 mas/year and crossing the track at midpoint triggered just 1 of 29,892. Relative position can be measurable while relative velocity is unconstrained.
- Two stationary sources at sky positions −1″ and +1″ can exactly reproduce a source moving with the star. For stellar coordinate s in arcseconds and positive total red flux L, assign L(1−s)/2 and L(1+s)/2 to the two sources. Their sum is L and their stellar-frame moment is zero at every visit. Both weights stay positive. The same construction holds in each band. This is an identifiability counterexample, with no claim about prevalence.
- The F and t reference distributions assume independent correctly modeled residuals. Products of noisy flux and position, noisy nuisance fits, and selection make them approximations. These simulations do not establish rates for a catalog. Real use would need local controls matched in brightness, color, crowding, scan geometry and cadence, a calibrated motion solution and error covariance, and independent image-level validation. No real object was scored.

## Reproduce offline

Run `./run.sh` with a POSIX shell, Python 3.8+ and C++17. Each stage runs three seeds in parallel. The first grid has 1,620,000 draws and the second 2,220,000 fresh draws. The software sees fluxes, positions and errors without labels. The designer knows the simulations. This is outcome-blind within each stage. Reproduce in a fresh local Git clone with `git clone --no-local . ../check && cd ../check && ./run.sh && git diff --exit-code -- results`. For an archive, compare results before and after running. Reference environment was Apple clang 21.0.0 and Python 3.15.2 on arm64. Floating-point thresholds may vary across systems.

[Initial counts and intervals](results/pooled.csv) · [Initial gates](results/decision.txt) · [Held-out counts and intervals](results/referee.csv) · [Held-out gates](results/referee_decision.txt)

Columns ending in `_all` divide by all draws. Model columns ending in `_rate` divide by red-selected draws. Blank indicates no selected draws. The initial `both` counts A and B together, the second counts C and Y. Intervals are pointwise. The seed-level CSVs and all regression tests are included.
