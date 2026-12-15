# Can the strongest peaks come from one continuously drifting signal?

**One scan breaks the sequence.** The largest fitted peak in scan 36 sits 210 Hz above the frequency interpolated from its neighbors. It is weak enough that two of 36 comparison windows beat it. At the frequency predicted from those neighbors, scan 36 has weaker excess power that beats every comparison. This can happen if an unrelated peak wins the search while a common feature continues underneath. The observations cannot establish whether any emitter was continuously active.

## Local clocks

The 32 scans span 190 minutes between midpoints. We fitted each independently over ±80 channels about the nine-peak line, testing slopes from −0.24 to +0.24 Hz/s with a one-channel Gaussian kernel. No slope sign, neighboring measurement or continuity constraint entered the local fit. The earlier-selected frequency window does favor investigating this particular pattern. Thirty of 32 local fits beat all 36 translated searches. The exceptions are scans 34 and 36. All fitted slopes are positive. The scan 36 slope is only 0.0023 Hz/s and its score is nearly identical to the stationary fit.

We compared each frequency increment against the elapsed time multiplied by the mean of the local slopes. A quadratic frequency curve would match exactly with error-free instantaneous slopes. Our slopes average 16 rows and our rows each integrate for nearly 18 seconds, so curvature and profile evolution matter.

| Diagnostic | Result |
|---|---:|
| Median absolute discrepancy across 31 joins | 0.848 channels |
| Median with fixed slope from endpoints | 2.173 channels |
| Random slope permutations matching or beating observed median | 1 of 4,096 |
| Nonzero circular shifts doing as well | 2 of 31 |
| Absolute discrepancy over two channels | 5 of 31 |
| Same count with a narrower kernel | 6 of 31 |

The five large discrepancies lead into scans 36, 37, 38, 41 and 49. The first two are dominated by the same weak peak. The five changes between observing blocks show signed discrepancies of −1.465, −0.415, −0.166, +0.462 and +1.901 bins. The last rises above two with the narrower kernel. One bin spans 2.8355 Hz.

## Counterexamples and limitations

- Interpolating each interior scan from the two on either side gives the strongest three-channel sum among 37 windows in 28 of 30 cases. Both misses use the scan 36 outlier as input. The correlation of within-scan slopes and two-neighbor slopes is only 0.097 overall. It rises to 0.815 for the 25 comparisons whose three input scans all beat their translated searches. That subset is a sensitivity check.
- For 518 strong simulated continuous joins with no imposed jump, none exceeded two channels. All 495 imposed four-channel steps did. At lower amplitudes 127 of 519 unbroken joins exceeded two. Even bright tones with smooth 530-second frequency oscillations exceeded that threshold in 1,495 of 2,048 pairs. A doublet with variable relative intensity did so in 1,527 of 2,048. A large discrepancy does not demonstrate a physical jump.
- A phase concentration of 0.501 at period 64 channels initially stood out against uniform phases. A smooth alias-free quadratic fitted after interpolating the scan 36 outlier produced 0.603. Concentration continues rising at 128 and 256 channels. The uniform-phase benchmark fails to account for correlated, bounded residuals. We found no persuasive evidence for a fixed channel alias.
- These are retrospective, correlated comparisons. The fitted peak can be noise, an overlapping feature, a changing transmission or part of a different sequence. Neither the frequency agreement nor the mismatches distinguish celestial emission from interference.

Run `sh replay.sh` with Python 3.13.17, NumPy 2.5.5 and SciPy 1.18.1 alongside [radioarc](../radioarc/README.md), [mlc8](../mlc8/README.md) and [radionext](../radionext/README.md). The [plan](PLAN.md), [full fit log](joins.txt), [simulation](simulation.txt), [follow-up plan](CHALLENGE.md) and [counterexamples](challenge.txt) separate initial and subsequent work.
