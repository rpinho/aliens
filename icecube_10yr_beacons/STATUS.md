# Lane Status: `alien_icecube_beacons_1213`

- **State:** Unblinded exploratory analysis complete (Revision 4.2, post-Round-4.1 dual clean-room audit).
- **Pre-registration:** `FREEZE.md` (Amendments A1-A6, SHA-256 in `FREEZE.sha256`). Confirmatory pre-registration compliance is explicitly withdrawn due to C1/C2 gate failures and protocol deviations (see `REPORT.md` Section 2.4); all findings are reported as an exploratory analysis.
- **Primary Result:** **NULL RESULT** (complete 20-test x 10,000 common-sky joint global $p = 0.4770$, `ETZ` set $p = 0.3035$, `S50` set $p = 0.6059$; `results/referee_fixes_r4.json`).
- **Controls:** C3 positive controls PASS in both `pipeline_own` and `pipeline_skyllh` (NGC 1068: $4.46\sigma$ / $4.25\sigma$; TXS 0506+056: $3.38\sigma$ / $3.40\sigma$). All four C4 negative controls PASS ($p_{\text{global}} > 0.01$).
- **Upper Limits:** Nominal 90% CL band-aware Wilson-bounded Poisson-rate per-star upper limits archived in `results/per_star_s50.csv.gz` and `results/per_star_etz.csv.gz`. Direct coverage checks comprised 13 experiments at 11 distinct $(\delta, \mu)$ combinations spanning 10 sky positions (all 11 in Python, plus 2 in compiled C), with observed coverage `90.87%` to `96.90%`.
- **Full Report:** See `REPORT.md`.
