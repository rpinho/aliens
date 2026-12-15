# Tabby’s Star was watched. How much could those observations tell us?

**No convincing October 2026 transit appeared in this sample. The data were too noisy to rule out the proposed event across its predicted window.** An exposure overlaps 230 of 241 possible transit times. Yet when we simulate a 1.1% dip lasting 21 hours, the average chance of recovering it at its true time is only 5% with the selected global detection threshold. A cadence count would seriously overstate this test’s power.

[Madurga-Favieres et al., Table 1](https://academic.oup.com/mnras/article/550/3/stag1273/8725767) predict several possible windows for the return of a transit-like event. This tests window 3 only, using their rounded BJD limits as possible centers. The interpretation under test is a possible orbiting companion. This is not evidence for technology or life. An [earlier public analysis](https://mysteriesdept.com/mysteries/tabbys-star/sessions/SES0DEEC7KBTBAS/the-modern-record-assembled-the-fade-stopped-in-2018-and-the) was known in advance. We obtained separate observations directly from the public AAVSO tables. This is a replication with different sampling and statistical questions.

## Measurements and tests

We acknowledge with thanks the variable-star observations from the [AAVSO International Database](https://apps.aavso.org/v2/data/search/photometry/?target=KIC+8462852&start_date=2026-10-18&end_date=2026-10-24) contributed by observers worldwide. Retrieved December 13, 2026. [18 public result tables](archive.csv) provide 284 entries from October 5 through November 5 UTC. An independent parser checked every row. The browser export required sign-in, and a paginated query failed. Public date queries without pagination provided complete tables for the specified slices. The active window with transit wings contains 56 measurements from DFS, DUBF, FJQ and SJMJ on six UTC dates. DIL lacks enough comparison nights. No assumption of common zero point across observers is needed. The public tables may omit flags and other metadata available in a full export. All raw and derived rows are for private research only.

| Test | Result |
|---|---|
| Best dimming score, required global threshold | 1.289 versus 3.196 |
| Detection on fresh null draws | 69 of 8,192 scans |
| Direct raw injections recovered at injected center | 421 of 8,192 |
| Exact sign swaps of observer-night blocks reaching that peak | 602 of 1,024 |
| Permuted night offsets reaching that peak | 5,041 of 8,192 |
| Maximum recovery over tested times | 16.1% |
| Mean recovery with doubled nightly error or a 1% box | 2.2% or 5.6% |

[Plan](PLAN.md) and [locked method](METHOD.md). The center grid spans BJD TDB 2461332.2–2461337.3. Geocentric corrections use Astropy. At each time we test a 21-hour trapezoid with 0.18-day ingress and egress. We estimate each observer/filter baseline from medians of at least three comparison nights. The covariance combines per-measurement uncertainty floored at the larger of 0.003 mag or robust scatter, a 0.004 mag term shared across an observer’s UTC date, and uncertainty of that observer/filter median. A matched filter uses that full covariance. The threshold is the 99th percentile of the maximum score across the full window in 8,192 Gaussian noise trials. A second noise sample checks calibration. Recovery requires a threshold crossing at the injected center, a stricter test than finding any peak. Equal weighting of grid points is for comparison, not an orbital prior.

## Could specific times be excluded?

[This exploratory follow-up](EXCLUSION.md) asks whether the measured star was too bright for a specified dip. Of 241 tested centers, the nominal Gaussian model disfavors 95 at pointwise 95% and 32 at 99%. Doubling common nightly noise reduces these to 58 and zero. No 95% exclusion survives all four leave-one-observer-out checks and doubled noise. The largest shortfall, 3.091, is below the 3.206 global 99% threshold. Adjacent centers are correlated and counts do not give a probability that the orbit exists. Changes in transit shape, timing or calibration could alter these results.

[Independent calculation](exclusion.txt) uses a covariance factorization, simulated measurement-level injections and analytic Gaussian recovery. Mean analytic recovery was 4.89%. All 5,800 strong injections at well-sampled centers passed. This validates the arithmetic, without establishing that the chosen noise distribution describes this star. Ground data lack full weather and instrument histories. A single zero-point shift can affect several filters. The night shuffle leaves the lone DUBF night in place.

Run sh replay.sh with Python 3.12, NumPy, SciPy and Astropy 8.0.3. Pass the directory of original HTML files as an optional argument to check the second parser and original hashes. Retrieval and unsuccessful probes are preserved separately. No social media or external release.
