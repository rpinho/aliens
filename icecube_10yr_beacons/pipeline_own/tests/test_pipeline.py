"""Tests for pipeline_own/psllh.py. Run: .venv/bin/python -I pipeline_own/tests/test_pipeline.py
(no pytest in the lane venv; every test_* function is run by the small runner at the bottom)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import psllh as P  # noqa: E402

_DATA = None


def data():
    global _DATA
    if _DATA is None:
        _DATA = P.load_data()
    return _DATA


# ---------------------------------------------------------------- PDFs
def test_signal_energy_pdf_integrates_to_one():
    for c in P.IRF_SEASONS:
        irf = P.IRF(c)
        for dec in (-85, -60, -30, -11, -5, 0, 5, 11, 30, 60, 85):
            for g in (1.5, 2.0, 2.5, 3.2, 4.0):
                p = irf.signal_epdf(np.sin(np.radians(dec)), g)
                assert np.all(p >= 0)
                # probabilities per 0.1-dex bin; as a density (p / 0.1) it integrates to 1
                assert abs(p.sum() - 1) < 1e-9, (c, dec, g, p.sum())
                assert abs(np.sum(p / np.diff(P.RECO_EDGES) * np.diff(P.RECO_EDGES)) - 1) < 1e-9


def test_smearing_reco_mass_inside_binning():
    # Bug found 2026-12-13: RECO_EDGES ended at 9.0 but the IC86_I smearing reaches log10E 10.43,
    # so 6e-4 of some cells' mass fell outside the binning. Edges now run to 10.5.
    for c in P.IRF_SEASONS:
        irf = P.IRF(c)
        assert irf.marg_lost.max() < 1e-9, (c, irf.marg_lost.max())


def test_irf_cache_matches_binning():
    # Bug found 2026-12-13: changing RECO_EDGES left a stale IRF cache built with the old edges.
    for c in P.IRF_SEASONS:
        d = np.load(P.CACHE / f"irf_{c}.npz")
        assert np.array_equal(d["reco_edges"], P.RECO_EDGES)
        assert d["marg"].shape[1] == P.NE


def test_bkg_spatial_normalised_on_sphere():
    for d in data():
        x = np.linspace(-1, 1, 200001)
        integral = np.trapezoid(d.bkg_spatial(x), x) * 2 * np.pi    # dOmega = dsin(dec) dRA
        assert abs(integral - 1) < 1e-3, (d.name, integral)


def test_bkg_energy_pdf_rows_sum_to_one():
    for d in data():
        s = d.bkg_epdf.sum(1)
        assert np.allclose(s[s > 0], 1.0)


def test_signal_spatial_normalised():
    for sig_deg in (0.2, 1.0, 3.0):
        sig = np.radians(sig_deg)
        psi = np.linspace(0, min(np.pi, 8 * sig), 200001)
        integral = np.trapezoid(P.signal_spatial(psi, sig) * 2 * np.pi * np.sin(psi), psi)
        assert abs(integral - 1) < 2e-3 * sig_deg ** 2 + 1e-4, (sig_deg, integral)


def test_energy_ratio_finite_and_positive_at_data():
    d = data()[4]
    r = d.energy_ratio_table(np.sin(np.radians(10)), 2.0)
    assert np.isfinite(r).all() and (r >= 0).all()
    assert (r[d.band, d.ebin] > 0).mean() > 0.5


# ---------------------------------------------------------------- geometry and flux
def test_offset_position_roundtrip():
    rng = np.random.default_rng(0)
    ra0 = rng.uniform(0, 2 * np.pi, 1000)
    de0 = np.arcsin(rng.uniform(-1, 1, 1000))
    psi = rng.uniform(0, np.radians(20), 1000)
    ra, de = P.offset_position(ra0, de0, psi, rng.uniform(0, 2 * np.pi, 1000))
    assert np.allclose(P.angdist(ra0, de0, ra, de), psi, atol=1e-9)


def test_flux_int_analytic():
    # (E/E0)^-2 from 1 to 10 TeV: E0 * (1 - 0.1) GeV
    assert abs(P.flux_int(3.0, 4.0, 2.0) - 900.0) < 1e-9
    assert abs(P.flux_int(3.0, 4.0, 1.0) - 1000 * np.log(10)) < 1e-9


def test_acceptance_magnitude():
    # IC86-2012, horizon, E^-2: E^2 dN/dE = 1e-12 TeV cm^-2 s^-1 at 1 TeV is Phi0 = 1e-15
    # GeV^-1 cm^-2 s^-1 (about IceCube's 10-yr sensitivity), which should give O(1) events per year.
    # (Bug found 2026-12-13: the first version of this test used Phi0 = 1e-18 and a wrong expectation.)
    d = data()[4]
    ns = d.acceptance(0.0, 2.0)[0] * 1e-15
    assert 0.3 < ns < 30, ns


# ---------------------------------------------------------------- likelihood
def test_fit_ns_null_and_signal():
    rng = np.random.default_rng(1)
    ns, ts = P.fit_ns([np.full(10, 0.5)], [1000], [1.0])
    assert ns == 0 and ts == 0
    # one season, 5 events with X=1e7 >> N: ns close to 5 (X must exceed N/ns for a signal)
    ns, ts = P.fit_ns([np.concatenate([np.full(5, 1e7), rng.random(100)])], [100000], [1.0])
    assert 4.0 < ns < 6.0 and ts > 50, (ns, ts)


def test_fit_ns_season_split_consistent():
    # splitting one season into two identical halves with f=0.5 each gives the same result
    X = np.array([300.0, 50.0, 2.0, 0.1])
    a = P.fit_ns([X], [2000], [1.0])
    b = P.fit_ns([X[:2], X[2:]], [1000, 1000], [0.5, 0.5])
    assert np.allclose(a, b, rtol=1e-6), (a, b)


def test_fit_ns_matches_grid_maximum():
    # the Newton root finder must land on the maximum of the log-likelihood ratio
    rng = np.random.default_rng(5)
    for trial in range(20):
        X = np.concatenate([rng.exponential(1.0, 300), rng.exponential(2e4, rng.integers(0, 8))])
        Xs, Ns, fs = [X[:150], X[150:]], [50000, 70000], [0.4, 0.6]
        ns, ts = P.fit_ns(Xs, Ns, fs)
        grid = np.linspace(0, 40, 40001)
        c = np.array(fs) / np.array(Ns)
        F = [sum(np.sum(np.log1p(g * c[s] * (Xs[s] - 1))) + (Ns[s] - len(Xs[s])) * np.log1p(-g * c[s])
                 for s in range(2)) for g in grid[::100]]
        assert ts >= 2 * max(F) - 1e-6, (ts, 2 * max(F))


def test_gaussian_smooth_matches_reference():
    # own smoothing (no scipy in the core): conserves mass with reflect, matches a direct sum
    h = np.zeros(50); h[[0, 10, 49]] = [5, 3, 2]
    r = P.gaussian_smooth(h, 1.0, mode="reflect")
    assert abs(r.sum() - h.sum()) < 1e-9
    x = np.arange(-4, 5); k = np.exp(-0.5 * x ** 2); k /= k.sum()
    assert abs(r[10] - 3 * k[4]) < 1e-12


def test_candidate_generation_complete():
    # every (event, source) pair within 5 sigma must be found, incl. near the pole and RA wrap
    d = data()
    ss = P.SourceSet(d, [0.5, 180.0, 359.7, 33.0], [85.0, -0.2, 20.0, -70.0], t2=False)
    rng = np.random.default_rng(7)
    for s in (0, 4, 9):
        c = ss.cand[s]
        ra_u = rng.uniform(0, 2 * np.pi, len(c["u"]))
        Pp = ss._pairs(s, ra_u, None)
        found = set(zip(c["u"][Pp["lid"]].tolist(), Pp["k"].tolist()))
        D = d[s]
        dec = D.dec.astype(float); sig = D.sigma.astype(float)
        outside = np.ones(D.N, bool); outside[c["u"]] = False
        for k in range(ss.K):
            assert np.all(np.abs(dec[outside] - ss.dec[k]) > P.NSIG_TRUNC * sig[outside] - 1e-6)
            psi = P.angdist(ra_u, dec[c["u"]], ss.ra[k], ss.dec[k])
            want = set(c["u"][psi < P.NSIG_TRUNC * sig[c["u"]]].tolist())
            got = {e for e, kk in found if kk == k}
            assert want == got, (s, k, len(want), len(got), len(want ^ got))


def test_sourceset_empty_variants_means_none():
    # Bug found 2026-12-13: `variants or default` turned an explicit [] into the default variants
    ss = P.SourceSet(data(), [10.0], [10.0], variants=[], t2=True)
    assert ss.vinfo == {}
    r = ss.trial(np.random.default_rng(0))
    assert set(r) == {"t2"}


# ---------------------------------------------------------------- A1 / A3 / T2
def test_a3_pairs_and_a1_overlap():
    pairs = P.load_a3_pairs()
    assert len(pairs) == 19
    D = {d.name: d for d in data()}
    n_a1 = 0
    for s, r1, r2 in pairs:
        d = D[s]
        i, j = np.searchsorted(d.row, r1), np.searchsorted(d.row, r2)
        assert d.mjd[i] == d.mjd[j]
        if P.angdist(d.ra[i], d.dec[i], d.ra[j], d.dec[j]) < P.A1_SEP:
            n_a1 += 1
    assert n_a1 == 3
    # T2 event set drops one member of each of the 19 pairs, and A1 adds nothing beyond them
    assert sum((~d.t2_keep).sum() for d in data()) == 19


def test_t2_counts_toy():
    # target 0: events at t = 0, 0.5, 10, 40 d (all within radius); target 1: two at 0 and 2 d
    deg = P.DEG
    Pd = dict(psi=np.array([0.1, 0.1, 0.1, 0.1, 0.1, 0.1]) * deg,
              sigma=np.full(6, 0.5 * deg), k=np.array([0, 0, 0, 0, 1, 1]),
              mjd=54000 + np.array([0.0, 0.5, 10.0, 40.0, 0.0, 2.0]),
              keep=np.ones(6, bool), ra=np.array([0, 1, 2, 3, 4, 5.0]), dec=np.zeros(6))
    out = P.t2_from_pairs([Pd], 2)
    assert list(out["n"]) == [4, 2]
    assert list(out["P1"]) == [1, 0]          # (0, 0.5)
    assert list(out["P30"]) == [4, 1]         # (0,.5) (0,10) (.5,10) (10,40) ; (0,2)
    assert list(out["Pfull"]) == [6, 1]
    assert list(out["m1"]) == [2, 1] and list(out["m30"]) == [3, 2]


def test_t2_radius_and_a1_within_target():
    deg = P.DEG
    # event 0 outside 1 deg but inside 2 sigma (sigma 0.8 -> 1.6 deg); event 1 outside both;
    # events 2 and 3 are 0.5 s apart and 0.3 deg apart -> count as one (A1)
    Pd = dict(psi=np.array([1.5, 1.7, 0.2, 0.4]) * deg, sigma=np.array([0.8, 0.8, 0.3, 0.5]) * deg,
              k=np.zeros(4, int), mjd=54000 + np.array([0.0, 1.0, 5.0, 5.0 + 0.5 / 86400]),
              keep=np.ones(4, bool), ra=np.array([0.0, 0.0, 0.0, 0.3]) * deg, dec=np.zeros(4))
    out = P.t2_from_pairs([Pd], 1)
    assert out["n"][0] == 2, out


# ---------------------------------------------------------------- injection
def test_injected_energy_matches_signal_pdf():
    rng = np.random.default_rng(2)
    irf = P.IRF("IC86_II")
    sd = np.sin(np.radians(20))
    logE, psf, ae = irf.sample(rng, sd, 2.0, 200000)
    h = np.histogram(logE, P.RECO_EDGES)[0] / 200000
    p = irf.signal_epdf(sd, 2.0)
    assert np.abs(h - p).max() < 0.005, np.abs(h - p).max()
    assert (ae >= P.SIGMA_FLOOR - 1e-12).all() and (psf >= 0).all()


def test_injection_lands_near_source():
    rng = np.random.default_rng(3)
    inj = P.make_injection(data(), rng, 100.0, 30.0, 200)
    ra = np.concatenate([x["ra"] for x in inj]); de = np.concatenate([x["dec"] for x in inj])
    assert len(ra) == 200
    psi = np.degrees(P.angdist(ra, de, np.radians(100), np.radians(30)))
    assert np.median(psi) < 2.0


def _run():
    fails = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print("PASS", name)
            except Exception as e:  # noqa: BLE001
                fails += 1
                print("FAIL", name, repr(e))
    print("tests:", "OK" if not fails else f"{fails} FAILED")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(_run())
