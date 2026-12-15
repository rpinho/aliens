# Power on a revised track almost 30° from HIP 62207

**In the next available scan, Green Bank recorded excess power at the newly predicted frequency while pointing at HIP 68634, 29.71° away.** Fifteen of sixteen integrations were above their comparison medians. None of 3,010 translated three-channel windows was as strong. The original forecast without the five-channel adjustment failed here.

About 190 minutes earlier, while pointing 47.09° away at HIP 46304, Green Bank showed excess power at the frequency predicted by the original nine-peak fit. Fourteen of sixteen integrations were above their comparison medians. This earlier point may be less specific. Of 4,096 permutations of row order, 102 scored at least as high compared with zero in the later pointing. Permutations retain some of the tested channels.

## What this tests

Both [schedules](PLAN.md) were fixed before fetching these two scans. We tested the original early straight line on scan 26. For scan 57, we took the [revised schedule](../radionext/README.md) plus five channel indices, the median residual in scans 54–56. This puts the window about 14.18 Hz lower. A secondary quadratic correction also passes on scan 57 while a linear one fails. These data support interference as an explanation for similar signals away from the star. Neither observation establishes the identity of an emitter, an uninterrupted three-hour signal, or a connection to the star.

The forecast for the previous twelve scans failed. Changing the model and getting one later prediction right cannot turn the previous test into a success. The number of shifted windows is not a false-alarm probability. The same time series underlies both the candidate and the neighboring controls.

Run `sh replay.sh` alongside mlc8 and radionext. The [record](results.txt) includes separate trials with 4,096 injected tones per pointing and disjoint rotated schedules. All 8,192 strong injections passed and one rotated control passed. The power is simulated by adding four robust noise units at the center each row with reference spectra fixed. [Green Bank files for scan 26](original_query.json) and [scan 57](times.json) have their data ranges and hashes in [headers.json](headers.json). Only the relevant band was acquired. The selected 70 byte ranges total 100,380,343 bytes.
