# Does MLc8 follow Green Bank when the telescope moves?

**A weak signal appears in all three comparison scans at frequencies predicted using only the three scans of HIP 62207.** This supports an interference explanation. We cannot identify the emitter, and the narrow window is too small to run the full set of comparison tests.

We extracted the [Ma team’s published data](https://raw.githubusercontent.com/PetchMa/ML_GBT_SETI/5f9c006a2960683969d9face28119af4d5b410b5/data_archive/top_8_data.pkl) as a numeric buffer. A line fitted to the three on-star peaks rises by 0.1438 Hz per second in the telescope frame. The greatest departure from the predicted midpoint is 1.81 Hz, less than a 2.84 Hz channel. All three off-star scans showed positive power along that line, with individual standardized scores of 3.44, 2.68 and 4.06. Their sum, standardized against 498 shifted tracks, scored 6.31. No shifted track matched it.

Leaving any one comparison scan out gave pooled scores from 4.23 to 5.38. None of 4,096 within-scan row permutations or 2,048 dense frequency shifts matched the original sum. The five-channel score was 6.22. The one-channel score fell to 3.38, below the declared threshold of four. The checks use overlapping measurements and selected data. These scores are diagnostics and the counts are not independent trials.

The full 13-block training test requires a larger frequency interval. The compact extraction fits a single 1,024-channel training window centered on the requested label. It cannot establish whether this peak beats all twelve neighboring comparison blocks. The wider telescope data overlap these observations.

## Reproduction

Use Python with NumPy, then run `python3 tests.py`, `python3 interim.py` and `python3 challenge.py`. The included [numeric extract](snippet.npz) uses no pickle loading. For source verification, put the pinned download one directory above this one as top_8_data.pkl and run `python3 interim.py extract`. That command verifies length and SHA-256 before parsing byte records without executing pickle instructions.

[Original plan](PLAN.md) · [Compact protocol](FIRST.md) · [Measurements](interim.json) · [Sensitivity](interim_challenge.json)
