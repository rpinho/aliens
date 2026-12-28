"""Independent unbinned point-source likelihood for the IceCube 10-yr PS public release.

Second code path for the alien_icecube_beacons lane (FREEZE.md, amendment A2). Written from the
Braun et al. (2008) recipe and the release documentation only; no SkyLLH code was read or imported.

Units: angles in radians inside the code (degrees only at the interface, marked *_deg), energies in
log10(E/GeV), effective areas cm^2, livetimes s, flux normalisation Phi0 in GeV^-1 cm^-2 s^-1 at
E0 = 1 TeV for a nu_mu + nubar_mu power law (E/E0)^-gamma.

Main pieces
  build_cache()         compact per-season event/IRF caches (pipeline_own/cache)
  load_data()           -> list[SeasonData] with background PDFs
  IRF                   effective area, season acceptance, signal energy PDF, injection sampler
  SourceSet             candidate pairs, per-trial scrambled evaluation of T1 and T2
  fit_ns / fit_gamma    likelihood maximisation
  t2_from_pairs         FREEZE T2 multiplet statistic (with A1 and A3)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

# scipy is deliberately not imported here (keeps each worker's memory footprint small on the
# shared machine); smoothing and root finding are implemented below.


def gaussian_smooth(h, sigma_bins, axis=-1, mode="constant"):
    """Gaussian smoothing along one axis (kernel truncated at 4 sigma). mode: 'constant' (zeros
    outside) or 'reflect' (mirror at the edges, like scipy's 'reflect')."""
    r = int(np.ceil(4 * sigma_bins))
    x = np.arange(-r, r + 1)
    ker = np.exp(-0.5 * (x / sigma_bins) ** 2)
    ker /= ker.sum()
    h = np.moveaxis(np.asarray(h, float), axis, -1)
    if mode == "reflect":
        hp = np.concatenate([h[..., :r][..., ::-1], h, h[..., -r:][..., ::-1]], axis=-1)
    else:
        z = np.zeros(h.shape[:-1] + (r,))
        hp = np.concatenate([z, h, z], axis=-1)
    out = np.apply_along_axis(lambda v: np.convolve(v, ker, mode="valid"), -1, hp)
    return np.moveaxis(out, -1, axis)


def newton_decreasing(fun, dfun, lo, hi, xtol=1e-7, maxit=100):
    """Root of a decreasing function on a bracket [lo, hi] (fun(lo) > 0 >= fun(hi)): Newton steps
    from the bracket's lower end, falling back to bisection whenever a step leaves the bracket."""
    x = lo
    for _ in range(maxit):
        f = fun(x)
        if f > 0:
            lo = x
        else:
            hi = x
        d = dfun(x)
        xn = x - f / d if d < 0 else 0.5 * (lo + hi)
        if not (lo < xn < hi):
            xn = 0.5 * (lo + hi)
        if abs(xn - x) < xtol * max(1.0, abs(x)):
            return xn
        x = xn
    return x

HERE = Path(__file__).resolve().parent
LANE = HERE.parent
CACHE = HERE / "cache"
A3_PAIRS = LANE / "data" / "raw" / "zhou_beacom_double_counting" / "double_counted_pairs.csv"

SEASONS = ["IC40", "IC59", "IC79", "IC86_I", "IC86_II", "IC86_III",
           "IC86_IV", "IC86_V", "IC86_VI", "IC86_VII"]
IRF_SEASONS = ["IC40", "IC59", "IC79", "IC86_I", "IC86_II"]
IRF_OF = {s: s for s in IRF_SEASONS}
IRF_OF.update({s: "IC86_II" for s in SEASONS[4:]})

DEG = np.pi / 180.0
SIGMA_FLOOR = 0.2 * DEG          # FREEZE: AngErr floor 0.2 deg
NSIG_TRUNC = 5.0                 # signal Gaussian truncated at 5 sigma (mass lost e^-12.5)
E0_GEV = 1000.0

# reconstructed-energy binning shared by signal and background energy PDFs
RECO_EDGES = np.round(np.linspace(0.8, 10.5, 98), 6)  # 0.1 dex; IC86_I smearing reaches 10.43
NE = len(RECO_EDGES) - 1
# background spatial PDF: histogram in sin(dec), smoothed
SPATIAL_NBINS = 100              # width 0.02 in sin(dec)
SPATIAL_SMOOTH_BINS = 1.0        # Gaussian kernel sigma in bins
# background energy PDF: declination bands uniform in sin(dec)
EBANDS = 20                      # width 0.1 in sin(dec)
E_SMOOTH_BINS = 1.0              # Gaussian kernel along log10E, in bins
BKG_VALID_COUNTS = 0.1           # smoothed count below which the bkg energy bin is "empty"
# smearing matrix: 3 true-dec bands and 14 true-energy cells (0.5 dex, 2..9)
SMEAR_BAND_EDGES_DEG = (-10.0, 10.0)
N_CELLS = 14
GAMMA_GRID = np.round(np.arange(1.5, 4.0 + 1e-9, 0.1), 3)

# T2 (FREEZE) and amendment A1
T2_RMIN = 1.0 * DEG
T2_NSIG = 2.0
T2_WINDOWS_D = (1.0, 30.0)       # plus the full 10 yr
A1_DT_D = 1.0 / 86400.0
A1_SEP = 1.0 * DEG


# ----------------------------------------------------------------------------- geometry
def angdist(ra1, dec1, ra2, dec2):
    """Great-circle distance (rad); inputs in rad; numerically safe for small angles (haversine)."""
    s = (np.sin(0.5 * (dec2 - dec1)) ** 2
         + np.cos(dec1) * np.cos(dec2) * np.sin(0.5 * (ra2 - ra1)) ** 2)
    return 2.0 * np.arcsin(np.sqrt(np.clip(s, 0.0, 1.0)))


def offset_position(ra0, dec0, psi, phi):
    """Point at angular distance psi and position angle phi from (ra0, dec0). All rad."""
    sd = np.sin(dec0) * np.cos(psi) + np.cos(dec0) * np.sin(psi) * np.cos(phi)
    dec = np.arcsin(np.clip(sd, -1, 1))
    y = np.sin(phi) * np.sin(psi) * np.cos(dec0)
    x = np.cos(psi) - np.sin(dec0) * sd
    ra = np.mod(ra0 + np.arctan2(y, x), 2 * np.pi)
    return ra, dec


def signal_spatial(psi, sigma):
    """2D Gaussian on the tangent plane, per steradian."""
    return np.exp(-0.5 * (psi / sigma) ** 2) / (2 * np.pi * sigma ** 2)


# ----------------------------------------------------------------------------- caches
def build_cache(force: bool = False):
    sys.path.insert(0, str(LANE / "scripts"))
    import load_icecube as LI
    CACHE.mkdir(exist_ok=True)
    up = LI.load_uptime()
    lt = LI.livetime_days(up)
    for s in SEASONS:
        f = CACHE / f"events_{s}.npz"
        if f.exists() and not force:
            continue
        ev = LI.load_events(seasons=[s])
        u = up[up.season == s].sort_values("mjd_start")
        np.savez(f, mjd=ev.mjd.to_numpy(), logE=ev.log10_e_gev.to_numpy(),
                 angerr=ev.ang_err_deg.to_numpy(), ra=ev.ra_deg.to_numpy(),
                 dec=ev.dec_deg.to_numpy(), row=ev.row_in_file.to_numpy(),
                 up_start=u.mjd_start.to_numpy(), up_stop=u.mjd_stop.to_numpy(),
                 livetime_days=float(lt[s]))
        del ev
    for c in IRF_SEASONS:
        f = CACHE / f"irf_{c}.npz"
        if f.exists() and not force and "reco_edges" in np.load(f).files and np.array_equal(np.load(f)["reco_edges"], RECO_EDGES):
            continue
        e_edges, d_edges, A = LI.effective_area_grid(c)
        sm = LI.load_smearing(c)
        a = {k: sm[k].to_numpy() for k in sm.columns}
        del sm
        cell = np.rint((a["log10_enu_min"] - 2.0) / 0.5).astype(int)
        band = np.where(a["dec_nu_min"] < -10 - 1e-6, 0, np.where(a["dec_nu_min"] < 10 - 1e-6, 1, 2))
        cid = band * N_CELLS + cell
        nz = a["frac_counts"] > 0
        marg, lost = _marginal_reco(cid[nz], a["log10_e_min"][nz], a["log10_e_max"][nz],
                                    a["frac_counts"][nz])
        order = np.argsort(cid[nz], kind="stable")
        rows = {k: a[k][nz][order] for k in ["log10_e_min", "log10_e_max", "psf_min", "psf_max",
                                             "angerr_min", "angerr_max", "frac_counts"]}
        np.savez(f, e_edges=e_edges, d_edges=d_edges, aeff=A, marg=marg, marg_lost=lost,
                 reco_edges=RECO_EDGES,
                 row_cell=cid[nz][order], **rows)


def _marginal_reco(cid, lo, hi, frac):
    """Fractional counts of each true cell, summed over PSF/AngErr, redistributed uniformly from
    the adaptive reco-energy bins onto RECO_EDGES. Returns (marg[42, NE] normalised per non-empty
    cell, mass outside RECO_EDGES per cell)."""
    marg = np.zeros((3 * N_CELLS, NE))
    tot = np.bincount(cid, frac, minlength=3 * N_CELLS)
    for i0 in range(0, len(cid), 20000):
        sl = slice(i0, i0 + 20000)
        w = np.maximum(hi[sl] - lo[sl], 1e-12)
        F = np.clip((RECO_EDGES[None, :] - lo[sl, None]) / w[:, None], 0, 1)
        np.add.at(marg, cid[sl], frac[sl, None] * np.diff(F, axis=1))
    inside = marg.sum(1)
    lost = np.where(tot > 0, 1 - inside / np.where(tot > 0, tot, 1), 0.0)
    marg = np.where(inside[:, None] > 0, marg / np.where(inside > 0, inside, 1)[:, None], 0.0)
    return marg, lost


# ----------------------------------------------------------------------------- IRF
def flux_int(lo, hi, gamma):
    """Integral of (E/E0)^-gamma dE over [10^lo, 10^hi] GeV, in GeV."""
    x1, x2 = 10.0 ** np.asarray(lo) / E0_GEV, 10.0 ** np.asarray(hi) / E0_GEV
    if abs(gamma - 1.0) < 1e-9:
        return E0_GEV * np.log(x2 / x1)
    return E0_GEV * (x2 ** (1 - gamma) - x1 ** (1 - gamma)) / (1 - gamma)


class IRF:
    def __init__(self, name):
        d = np.load(CACHE / f"irf_{name}.npz")
        assert np.array_equal(d["reco_edges"], RECO_EDGES), "stale IRF cache: run build_cache()"
        self.name = name
        self.e_edges = d["e_edges"]
        self.sd_edges = np.sin(d["d_edges"] * DEG)
        self.sd_cent = 0.5 * (self.sd_edges[1:] + self.sd_edges[:-1])
        self.aeff = d["aeff"]                       # (40, 50)
        self.marg = d["marg"]                       # (42, NE)
        self.marg_lost = d["marg_lost"]
        self.cell_ok = self.marg.sum(1) > 0
        self.row_cell = d["row_cell"]
        self.rows = {k: d[k] for k in ["log10_e_min", "log10_e_max", "psf_min", "psf_max",
                                       "angerr_min", "angerr_max", "frac_counts"]}
        starts = np.searchsorted(self.row_cell, np.arange(3 * N_CELLS + 1))
        self.cell_start = starts
        cdf = np.zeros(len(self.row_cell))
        for c in range(3 * N_CELLS):
            a, b = starts[c], starts[c + 1]
            if b > a:
                cs = np.cumsum(self.rows["frac_counts"][a:b])
                cdf[a:b] = cs / cs[-1]
        self.row_cdf = cdf
        # pieces: A_eff energy bins split at the 0.5-dex smearing cell edges
        brk = np.union1d(self.e_edges, np.arange(2.0, 9.0 + 1e-9, 0.5))
        lo, hi = brk[:-1], brk[1:]
        mid = 0.5 * (lo + hi)
        self.piece_lo, self.piece_hi = lo, hi
        self.piece_j = np.clip(np.searchsorted(self.e_edges, mid) - 1, 0, len(self.e_edges) - 2)
        self.piece_cell = np.clip(((mid - 2.0) // 0.5).astype(int), 0, N_CELLS - 1)  # >9 -> last cell

    def aeff_at(self, sindec):
        """A_eff (cm^2) per true-energy bin at sin(dec): linear interpolation between sin(dec) bin
        centres (clamped). Returns (40, n)."""
        sindec = np.atleast_1d(sindec)
        idx = np.interp(sindec, self.sd_cent, np.arange(len(self.sd_cent)))
        i0 = np.floor(idx).astype(int)
        i1 = np.minimum(i0 + 1, len(self.sd_cent) - 1)
        t = idx - i0
        return self.aeff[:, i0] * (1 - t) + self.aeff[:, i1] * t

    def acc_rate(self, sindec, gamma):
        """sum_j A_j * int (E/E0)^-gamma dE  (cm^2 GeV); times livetime gives ns per Phi0."""
        I = flux_int(self.e_edges[:-1], self.e_edges[1:], gamma)
        return (self.aeff_at(sindec) * I[:, None]).sum(0)

    def cell_weights(self, sindec, gamma):
        """Expected signal weight in each of the 14 smearing true-energy cells. (n, 14)."""
        A = self.aeff_at(sindec)                                  # (40, n)
        w = A[self.piece_j] * flux_int(self.piece_lo, self.piece_hi, gamma)[:, None]
        out = np.zeros((A.shape[1], N_CELLS))
        for c in range(N_CELLS):
            out[:, c] = w[self.piece_cell == c].sum(0)
        return out

    @staticmethod
    def band_of(sindec):
        dec = np.degrees(np.arcsin(np.clip(sindec, -1, 1)))
        return np.where(dec < SMEAR_BAND_EDGES_DEG[0], 0, np.where(dec < SMEAR_BAND_EDGES_DEG[1], 1, 2))

    def cell_probs(self, sindec, gamma):
        """Normalised cell probabilities for one source; cells with no MC (IC40) are dropped."""
        sindec = float(sindec)
        b = int(self.band_of(sindec))
        w = self.cell_weights(sindec, gamma)[0] * self.cell_ok[b * N_CELLS:(b + 1) * N_CELLS]
        return b, w / w.sum()

    def signal_epdf(self, sindec, gamma):
        """Signal reco-log10E probability per RECO bin (sums to 1) for a source at sin(dec)."""
        b, p = self.cell_probs(sindec, gamma)
        return p @ self.marg[b * N_CELLS:(b + 1) * N_CELLS]

    def sample(self, rng, sindec, gamma, n):
        """Draw (log10E_reco, psf_rad, angerr_rad) for n signal events from E^-gamma x A_eff at
        sin(dec), through the smearing matrix (uniform within each adaptive bin)."""
        b, p = self.cell_probs(sindec, gamma)
        cells = b * N_CELLS + rng.choice(N_CELLS, size=n, p=p)
        u = rng.random(n)
        r = np.empty(n, dtype=int)
        for c in np.unique(cells):
            m = cells == c
            a, e = self.cell_start[c], self.cell_start[c + 1]
            r[m] = a + np.minimum(np.searchsorted(self.row_cdf[a:e], u[m], side="right"), e - a - 1)
        R = self.rows
        U = rng.random((3, n))
        logE = R["log10_e_min"][r] + U[0] * (R["log10_e_max"][r] - R["log10_e_min"][r])
        psf = R["psf_min"][r] + U[1] * (R["psf_max"][r] - R["psf_min"][r])
        ae = R["angerr_min"][r] + U[2] * (R["angerr_max"][r] - R["angerr_min"][r])
        return logE, psf * DEG, np.maximum(ae * DEG, SIGMA_FLOOR)


# ----------------------------------------------------------------------------- data
def ebin_of(logE):
    return np.clip(np.searchsorted(RECO_EDGES, logE, side="right") - 1, 0, NE - 1)


def eband_of(sindec):
    return np.clip(((np.asarray(sindec) + 1.0) / 2.0 * EBANDS).astype(int), 0, EBANDS - 1)


class SeasonData:
    def __init__(self, name, irf: IRF):
        d = np.load(CACHE / f"events_{name}.npz")
        self.name = name
        self.irf = irf
        self.mjd = d["mjd"]
        self.logE = d["logE"].astype(np.float32)
        self.row = d["row"].astype(np.int32)
        self.sigma = np.maximum(d["angerr"] * DEG, SIGMA_FLOOR).astype(np.float32)
        self.ra = (d["ra"] * DEG).astype(np.float32)      # real-sky RA: only used by A1 at setup
        self.dec = (d["dec"] * DEG).astype(np.float32)
        sindec = np.sin(self.dec.astype(float))
        self.N = len(self.mjd)
        self.up_start, self.up_stop = d["up_start"], d["up_stop"]
        self.livetime_s = float(d["livetime_days"]) * 86400.0
        self._bkg_spatial(sindec)
        self._bkg_energy(sindec)
        self.invB = (1.0 / self.bkg_spatial(sindec)).astype(np.float32)
        self.band = eband_of(sindec).astype(np.int16)
        self.ebin = ebin_of(self.logE).astype(np.int16)
        self.t2_keep = np.ones(self.N, bool)          # set by apply_t2_dedup()

    # background spatial PDF per steradian: P(sin dec) / 2pi
    @property
    def sindec(self):
        return np.sin(self.dec.astype(float))

    def _bkg_spatial(self, sindec):
        h, _ = np.histogram(sindec, bins=SPATIAL_NBINS, range=(-1, 1))
        hs = gaussian_smooth(h.astype(float), SPATIAL_SMOOTH_BINS, mode="reflect")
        x = np.linspace(-1, 1, SPATIAL_NBINS + 1)
        self._sp_x = 0.5 * (x[1:] + x[:-1])
        dens = np.maximum(hs, 1e-3)
        grid = np.linspace(-1, 1, 20001)
        norm = np.trapezoid(np.interp(grid, self._sp_x, dens), grid)
        self._sp_y = dens / norm                     # integrates to 1 over sin(dec) in [-1, 1]

    def bkg_spatial(self, sindec):
        return np.interp(sindec, self._sp_x, self._sp_y) / (2 * np.pi)

    def _bkg_energy(self, sindec):
        h = np.zeros((EBANDS, NE))
        np.add.at(h, (eband_of(sindec), ebin_of(self.logE)), 1.0)
        hs = gaussian_smooth(h, E_SMOOTH_BINS, axis=1, mode="constant")
        self.bkg_e_counts = hs
        self.bkg_e_valid = hs >= BKG_VALID_COUNTS
        tot = hs.sum(1, keepdims=True)
        self.bkg_epdf = np.where(tot > 0, hs / np.where(tot > 0, tot, 1), 0.0)   # (EBANDS, NE)

    def energy_ratio_table(self, sindec_src, gamma):
        """S/B energy ratio table (EBANDS, NE) for a source: signal PDF at the source declination
        over the background PDF in each event-declination band. Empty background bins with signal
        get the largest ratio of the populated bins in that band."""
        pS = self.irf.signal_epdf(sindec_src, gamma)
        pB, ok = self.bkg_epdf, self.bkg_e_valid
        with np.errstate(divide="ignore", invalid="ignore"):
            r = np.where(ok, pS[None, :] / np.where(pB > 0, pB, 1.0), 0.0)
        rmax = r.max(1, keepdims=True)
        r = np.where(~ok & (pS[None, :] > 0), rmax, r)
        return r

    def acceptance(self, sindec, gamma):
        """cm^2 s GeV: expected ns for Phi0 = 1 GeV^-1 cm^-2 s^-1."""
        return self.livetime_s * self.irf.acc_rate(sindec, gamma)

    def random_times(self, rng, n):
        dur = self.up_stop - self.up_start
        k = rng.choice(len(dur), size=n, p=dur / dur.sum())
        return self.up_start[k] + rng.random(n) * dur[k]


def load_data():
    irfs = {c: IRF(c) for c in IRF_SEASONS}
    data = [SeasonData(s, irfs[IRF_OF[s]]) for s in SEASONS]
    apply_t2_dedup(data)
    return data


# ----------------------------------------------------------------------------- A1 / A3
def a1_pairs(mjd, ra, dec, max_neighbours=4):
    """Index pairs (i, j) with |dt| < 1 s and separation < 1 deg (amendment A1). Inputs flat arrays."""
    o = np.argsort(mjd, kind="stable")
    t = mjd[o]
    out = []
    for step in range(1, max_neighbours + 1):
        if len(t) <= step:
            break
        dt = t[step:] - t[:-step]
        c = np.where(dt < A1_DT_D)[0]
        if len(c) == 0:
            break
        i, j = o[c], o[c + step]
        sep = angdist(ra[i], dec[i], ra[j], dec[j])
        m = sep < A1_SEP
        out.append(np.stack([i[m], j[m]], 1))
    return np.concatenate(out) if out else np.zeros((0, 2), int)


def load_a3_pairs():
    """Zhou & Beacom double-counted pairs as [(season, row1, row2)] (amendment A3)."""
    out = []
    for line in A3_PAIRS.read_text().splitlines():
        if line.startswith("#") or line.startswith("pair"):
            continue
        p = line.split(",")
        s1, r1 = p[1].rsplit("_", 1)
        s2, r2 = p[2].rsplit("_", 1)
        assert s1 == s2
        out.append((s1, int(r1), int(r2)))
    return out


def apply_t2_dedup(data):
    """T2 event set: A3 pairs count as one event (the member with the smaller AngErr is kept, as
    in A1), then A1 on the unscrambled sky. Sets SeasonData.t2_keep. Returns a summary dict."""
    by = {d.name: d for d in data}
    a3 = load_a3_pairs()
    a3_set = set()
    for s, r1, r2 in a3:
        d = by[s]
        i1, i2 = np.searchsorted(d.row, r1), np.searchsorted(d.row, r2)
        assert d.row[i1] == r1 and d.row[i2] == r2
        assert d.mjd[i1] == d.mjd[i2], "A3 pair must share the MJD"
        drop = i2 if d.sigma[i2] > d.sigma[i1] else i1
        d.t2_keep[drop] = False
        a3_set.add((s, min(r1, r2), max(r1, r2)))
    # A1 over all seasons on the real (unscrambled) sky
    mjd = np.concatenate([d.mjd for d in data])
    ra = np.concatenate([d.ra for d in data])
    dec = np.concatenate([d.dec for d in data])
    sig = np.concatenate([d.sigma for d in data])
    sidx = np.concatenate([np.full(d.N, k) for k, d in enumerate(data)])
    loc = np.concatenate([np.arange(d.N) for d in data])
    pr = a1_pairs(mjd, ra, dec)
    n_a1_in_a3 = 0
    for i, j in pr:
        si, sj = data[sidx[i]], data[sidx[j]]
        key = (si.name, min(si.row[loc[i]], sj.row[loc[j]]), max(si.row[loc[i]], sj.row[loc[j]]))
        if si.name == sj.name and key in a3_set:
            n_a1_in_a3 += 1
            continue
        drop = j if sig[j] > sig[i] else i
        data[sidx[drop]].t2_keep[loc[drop]] = False
    return {"n_a3_pairs": len(a3), "n_a1_pairs": len(pr), "n_a1_also_in_a3": n_a1_in_a3,
            "n_dropped": int(sum((~d.t2_keep).sum() for d in data))}


# ----------------------------------------------------------------------------- fitting
def fit_ns(Xs, Ns, fs):
    """Maximise sum_s [sum_i ln(1 + a_s (X_i - 1)) + nfar_s ln(1 - a_s)], a_s = ns f_s / N_s,
    with ns >= 0. Xs: list of arrays of S/B for the events near the source(s) in each season
    (events not listed have X = 0). Returns (ns_hat, TS)."""
    Ns = np.asarray(Ns, float)
    fs = np.asarray(fs, float)
    c = fs / Ns
    nnear = np.array([len(x) for x in Xs], float)
    nfar = Ns - nnear
    X = np.concatenate(Xs) if len(Xs) else np.zeros(0)
    cX = np.repeat(c, nnear.astype(int))
    Xm1 = X - 1.0

    def grad(ns):
        return np.sum(cX * Xm1 / (1.0 + ns * cX * Xm1)) - np.sum(c * nfar / (1.0 - ns * c))

    def dgrad(ns):
        q = cX * Xm1 / (1.0 + ns * cX * Xm1)
        return -np.sum(q * q) - np.sum(c * c * nfar / (1.0 - ns * c) ** 2)

    def F(ns):
        return np.sum(np.log1p(ns * cX * Xm1)) + np.sum(nfar * np.log1p(-ns * c))

    if grad(0.0) <= 0:
        return 0.0, 0.0
    nsmax = np.min(1.0 / c[fs > 0]) * (1 - 1e-9)
    hi = min(max(4.0, 2.0 * float(np.sum(X > 1))), nsmax)
    while grad(hi) > 0 and hi < nsmax:
        hi = min(hi * 4.0, nsmax)
    if grad(hi) > 0:
        ns = hi
    else:
        ns = newton_decreasing(grad, dgrad, 0.0, hi, xtol=1e-8)
    return ns, max(2.0 * F(ns), 0.0)


def fit_gamma(X_by_gamma, Ns, f_by_gamma):
    """Profile over GAMMA_GRID; returns (ns, gamma, TS). gamma refined by a parabola through the
    best grid point and its neighbours (TS reported at the best grid point)."""
    res = [fit_ns(X_by_gamma[g], Ns, f_by_gamma[g]) for g in range(len(GAMMA_GRID))]
    ts = np.array([r[1] for r in res])
    g = int(np.argmax(ts))
    gam = GAMMA_GRID[g]
    if 0 < g < len(ts) - 1:
        y0, y1, y2 = ts[g - 1], ts[g], ts[g + 1]
        den = y0 - 2 * y1 + y2
        if den < 0:
            gam = GAMMA_GRID[g] + 0.5 * (y0 - y2) / den * (GAMMA_GRID[1] - GAMMA_GRID[0])
    return res[g][0], float(gam), float(ts[g])


# ----------------------------------------------------------------------------- source sets
PAIR_CHUNK = 250_000             # pairs processed per vector chunk (bounds per-trial memory)
# AngErr classes for candidate generation (ratio ~1.5, so <= 1.5x over-inclusion before the RA cut)
SIG_CLASS_EDGES = np.array([0.2, 0.3, 0.45, 0.7, 1.0, 1.5, 2.2, 3.3, 5.0, 7.5, 11.0, 15.1, 90.0]) * DEG


def _f16_ceil(x):
    """float16 copy of x rounded up (never below x), to store RA-window half-widths compactly."""
    h = np.asarray(x, np.float32).astype(np.float16)
    low = h.astype(np.float32) < np.asarray(x, np.float32)
    h[low] = np.nextafter(h[low], np.float16(np.inf))
    return h
class SourceSet:
    """K positions evaluated together on each sky.

    mode 'separate': K independent single-source analyses (one TS per position).
    mode 'stacked' : one analysis with shared ns; S_i = sum_k v_ks S_ik(.)  (v ~ w_k x acceptance).
    variants: list of dicts {name, gamma, energy(bool)}; plus gamma_free=True adds variant 'EFREE'
    (separate mode only).
    """

    def __init__(self, data, ra_deg, dec_deg, weights=None, mode="separate", variants=None,
                 gamma_free=False, t2=True):
        self.data = data
        self.mode = mode
        self.K = len(ra_deg)
        self.ra = np.asarray(ra_deg, float) * DEG
        self.dec = np.asarray(dec_deg, float) * DEG
        self.sd, self.cd = np.sin(self.dec), np.cos(self.dec)
        self.w = np.ones(self.K) if weights is None else np.asarray(weights, float)
        self.variants = variants if variants is not None else [dict(name="E20", gamma=2.0, energy=True),
                                     dict(name="SP", gamma=2.0, energy=False)]
        self.gamma_free = gamma_free and mode == "separate"
        self.t2 = t2
        self._setup()

    def _season_weights(self, gamma):
        R = np.array([[d.acceptance(sd, gamma) for d in self.data] for sd in self.sd])[:, :, 0]  # (K,S)
        if self.mode == "separate":
            f = R / R.sum(1, keepdims=True)                           # (K,S)
            v = np.ones_like(R)
            acc_tot = R.sum(1)                                        # ns per Phi0, per source
        else:
            wr = self.w[:, None] * R
            f = wr.sum(0) / wr.sum()                                  # (S,)
            v = wr / wr.sum(0, keepdims=True)                         # (K,S)
            acc_tot = np.array([wr.sum() / self.w.sum()])             # ns per Phi_total
        return R, f, v, acc_tot

    def _setup(self):
        self.vinfo = {}
        for var in self.variants:
            R, f, v, acc = self._season_weights(var["gamma"])
            rt = None
            if var["energy"]:
                rt = [np.stack([d.energy_ratio_table(sd, var["gamma"]) for sd in self.sd])
                      for d in self.data]                              # S x (K, EB, NE)
            self.vinfo[var["name"]] = dict(R=R, f=f, v=v, acc=acc, rtab=rt, **var)
        if self.gamma_free:
            self.gfree = []
            for g in GAMMA_GRID:
                R, f, v, acc = self._season_weights(g)
                rt = [np.stack([d.energy_ratio_table(sd, g) for sd in self.sd]) for d in self.data]
                self.gfree.append(dict(f=f, rtab=rt))
        # Candidates per season, generated on the fly each trial (no stored pair list, to stay
        # under the ~0.5 GB per-process limit): events sorted by (sigma class, dec); for each
        # source and class the dec slice |dec_i - dec_k| <= 5 sigma_class_max and a conservative
        # RA half-window arcsin(sin R / cos dec_k), R = 5 sigma_class_max.
        self.cand = []
        for d in self.data:
            cls = np.clip(np.searchsorted(SIG_CLASS_EDGES, d.sigma, side="right") - 1,
                          0, len(SIG_CLASS_EDGES) - 2)
            order = np.lexsort((d.dec, cls)).astype(np.int32)
            cs = cls[order]
            dsort = d.dec[order]
            cstart = np.searchsorted(cs, np.arange(len(SIG_CLASS_EDGES)))
            ga, gb, gk, gw = [], [], [], []
            for c in range(len(SIG_CLASS_EDGES) - 1):
                a0, b0 = cstart[c], cstart[c + 1]
                if b0 <= a0:
                    continue
                R = NSIG_TRUNC * SIG_CLASS_EDGES[c + 1]
                lo = a0 + np.searchsorted(dsort[a0:b0], self.dec - R, side="left")
                hi = a0 + np.searchsorted(dsort[a0:b0], self.dec + R, side="right")
                with np.errstate(invalid="ignore", divide="ignore"):
                    wa = np.where(np.abs(self.dec) + R >= np.pi / 2, np.pi,
                                  np.arcsin(np.clip(np.sin(min(R, np.pi / 2)) / self.cd, 0, 1)))
                ok = hi > lo
                ga.append(lo[ok]); gb.append(hi[ok]); gk.append(np.arange(self.K)[ok])
                gw.append(wa[ok] + 1e-9)
            ga, gb = np.concatenate(ga), np.concatenate(gb)
            gk, gw = np.concatenate(gk), np.concatenate(gw)
            o = np.argsort(gk, kind="stable")          # groups ordered by source
            ga, gb, gk, gw = ga[o], gb[o], gk[o], gw[o]
            mask = np.zeros(d.N, bool)
            for x, y in zip(ga, gb):
                mask[order[x:y]] = True
            u = np.flatnonzero(mask).astype(np.int32)
            lid_of = np.full(d.N, -1, np.int32)
            lid_of[u] = np.arange(len(u), dtype=np.int32)
            L = (gb - ga).astype(np.int64)
            cand = dict(u=u, cumL=np.concatenate([[0], np.cumsum(L)]))
            cand.update(self._cells(d, u, cls[u]))
            self.cand.append(cand)

    def _cells(self, d, u, cls_u):
        """2D cells for fast candidate search: for AngErr class c (R = 5 sigma_class_max), dec bands
        of height R and RA bins of width ~R/2 (wider near the poles). Each trial the scrambled
        candidate events are counting-sorted by cell; each (source, class) query is a fixed list of
        contiguous cell ranges covering |dec - dec_k| <= R and |dRA| <= arcsin(sin R / cos dec_k)."""
        ncls = len(SIG_CLASS_EDGES) - 1
        dec_u = d.dec[u].astype(float)
        cell_base = np.zeros(len(u), np.int64)
        nbins_u = np.ones(len(u), np.int64)
        q0, q1, qk = [], [], []
        off = 0
        for c in range(ncls):
            R = NSIG_TRUNC * SIG_CLASS_EDGES[c + 1]
            H = min(R, np.pi)
            nband = int(np.ceil(np.pi / H))
            bedges = -np.pi / 2 + H * np.arange(nband + 1)
            bedges[-1] = max(bedges[-1], np.pi / 2 + 1e-12)
            amax = np.maximum(np.abs(bedges[:-1]), np.abs(bedges[1:]))
            nb = np.clip((2 * np.pi * np.cos(np.minimum(amax, np.pi / 2)) / (R / 2)).astype(int), 1, 720)
            band_off = off + np.concatenate([[0], np.cumsum(nb)[:-1]])
            m = cls_u == c
            if m.any():
                bj = np.clip(np.searchsorted(bedges, dec_u[m], side="right") - 1, 0, nband - 1)
                cell_base[m] = band_off[bj]
                nbins_u[m] = nb[bj]
            for k in range(self.K):
                dk = self.dec[k]
                j0 = max(0, int(np.searchsorted(bedges, dk - R, side="right") - 1))
                j1 = min(nband - 1, int(np.searchsorted(bedges, dk + R, side="right") - 1))
                w = np.pi if abs(dk) + R >= np.pi / 2 else float(np.arcsin(min(1.0, np.sin(R) / np.cos(dk))))
                for j in range(j0, j1 + 1):
                    n = nb[j]
                    width = 2 * np.pi / n
                    blo = int(np.floor((self.ra[k] - w) / width)) - 1
                    bhi = int(np.floor((self.ra[k] + w) / width)) + 1
                    if bhi - blo + 1 >= n:
                        rngs = [(0, n)]
                    else:
                        a, b = blo % n, bhi % n
                        rngs = [(a, b + 1)] if a <= b else [(a, n), (0, b + 1)]
                    for a, b in rngs:
                        q0.append(band_off[j] + a); q1.append(band_off[j] + b); qk.append(k)
            off += int(nb.sum())
        return dict(cell_base=cell_base, nbins_u=nbins_u, ncell=off, q0=np.array(q0, np.int64),
                    q1=np.array(q1, np.int64), qk=np.array(qk, np.int64))

    def npairs(self):
        """Candidate (event, source) pairs scanned per trial (before the RA window)."""
        return int(sum(c["cumL"][-1] for c in self.cand))

    # ---- per-trial evaluation
    def _chunks(self, s, ra_u, inj):
        """Yield dicts of (event, source) rows with psi < 5 sigma for season s, chunk by chunk.
        ra_u: scrambled RA of the candidate events; inj: injected events of this season or None.
        Row keys: lid (local event id; injected events get ids >= len(u)), k, psi, sigma, band,
        ebin, invB, mjd, keep (T2 event set), dec, ra, S (signal spatial PDF)."""
        d, c = self.data[s], self.cand[s]
        # counting sort of the scrambled candidates by cell
        rb = np.minimum((ra_u * (c["nbins_u"] / (2 * np.pi))).astype(np.int64), c["nbins_u"] - 1)
        cell = (c["cell_base"] + rb).astype(np.int32)
        order = np.argsort(cell)          # order within a cell is irrelevant
        cstart = np.concatenate([[0], np.cumsum(np.bincount(cell, minlength=c["ncell"]))])
        qa, qb = cstart[c["q0"]], cstart[c["q1"]]
        L = qb - qa
        cumL = np.concatenate([[0], np.cumsum(L)])
        cuts = np.searchsorted(cumL, np.arange(0, cumL[-1] + PAIR_CHUNK, PAIR_CHUNK))
        cuts = np.unique(np.clip(cuts, 0, len(L)))
        if len(cuts) == 0 or cuts[-1] != len(L):
            cuts = np.append(cuts, len(L))
        for g0, g1 in zip(cuts[:-1], cuts[1:]):
            if g1 <= g0:
                continue
            Lg = L[g0:g1]
            tot = int(Lg.sum())
            if tot == 0:
                continue
            start = np.cumsum(Lg) - Lg
            pos = np.arange(tot) - np.repeat(start - qa[g0:g1], Lg)
            lid = order[pos]
            k = np.repeat(c["qk"][g0:g1], Lg)
            ev = c["u"][lid]
            decv = d.dec[ev].astype(float)
            m = np.abs(decv - self.dec[k]) <= NSIG_TRUNC * d.sigma[ev]
            lid, k, ev, decv = lid[m], k[m], ev[m], decv[m]
            psi = angdist(ra_u[lid], decv, self.ra[k], self.dec[k])
            sig = d.sigma[ev].astype(float)
            m = psi < NSIG_TRUNC * sig
            ev, lid, k, psi, sig = ev[m], lid[m].astype(np.int64), k[m], psi[m], sig[m]
            yield dict(lid=lid, k=k, psi=psi, sigma=sig, band=d.band[ev], ebin=d.ebin[ev],
                       invB=d.invB[ev].astype(float), mjd=d.mjd[ev], keep=d.t2_keep[ev],
                       dec=d.dec[ev].astype(float), ra=ra_u[lid], S=signal_spatial(psi, sig))
        if inj is not None and len(inj["ra"]):
            nU = len(c["u"])
            n = len(inj["ra"])
            kk = np.repeat(np.arange(self.K), n)
            jj = np.tile(np.arange(n), self.K)
            psi = angdist(inj["ra"][jj], inj["dec"][jj], self.ra[kk], self.dec[kk])
            m = psi < NSIG_TRUNC * inj["sigma"][jj]
            jj, kk, psi = jj[m], kk[m], psi[m]
            sdi = np.sin(inj["dec"][jj])
            sig = inj["sigma"][jj]
            yield dict(lid=nU + jj, k=kk, psi=psi, sigma=sig, band=eband_of(sdi),
                       ebin=ebin_of(inj["logE"][jj]), invB=1.0 / d.bkg_spatial(sdi),
                       mjd=inj["mjd"][jj], keep=np.ones(len(jj), bool), dec=inj["dec"][jj],
                       ra=inj["ra"][jj], S=signal_spatial(psi, sig))

    def _pairs(self, s, ra_u, inj):
        """All rows of season s concatenated (used in 'separate' mode and by tests)."""
        parts = list(self._chunks(s, ra_u, inj))
        if not parts:
            return {key: np.zeros(0) for key in ["lid", "k", "psi", "sigma", "band", "ebin", "invB",
                                                 "mjd", "keep", "dec", "ra", "S"]} | \
                   {"lid": np.zeros(0, np.int64), "k": np.zeros(0, np.int64),
                    "band": np.zeros(0, np.int16), "ebin": np.zeros(0, np.int16),
                    "keep": np.zeros(0, bool)}
        return {key: np.concatenate([p[key] for p in parts]) for key in parts[0]}

    def _coef(self, s, P, rtab, v):
        cf = v[P["k"], s] * P["invB"]
        if rtab is not None:
            cf = cf * rtab[s][P["k"], P["band"], P["ebin"]]
        return cf

    @staticmethod
    def _t2_rows(P):
        m = P["keep"] & (P["psi"] <= np.maximum(T2_RMIN, T2_NSIG * P["sigma"]))
        return {key: P[key][m] for key in ["psi", "sigma", "k", "mjd", "keep", "ra", "dec"]}

    def trial(self, rng, inj=None, do_t2=None):
        """One sky: RA-scramble the candidate events (uniform RA), add injected events
        (inj: list per season of dicts ra, dec, sigma, logE, mjd; or None) and evaluate.
        Returns dict: for each variant name -> (ns[K'], TS[K']) (K' = K or 1 for stacked);
        'EFREE' -> (ns, gamma, TS) per source; 't2' -> dict of per-source counts."""
        do_t2 = self.t2 if do_t2 is None else do_t2
        S = len(self.data)
        Ns, T2rows = [], []
        if self.mode == "stacked":
            # accumulate X_i = sum_k v_ks S_ik c_ik per event, chunk by chunk (bounded memory)
            Xacc = {name: [] for name in self.vinfo}
            for s in range(S):
                ra_u = rng.uniform(0, 2 * np.pi, len(self.cand[s]["u"]))
                ins = None if inj is None else inj[s]
                nloc = len(self.cand[s]["u"]) + (0 if ins is None else len(ins["ra"]))
                acc = {name: np.zeros(nloc) for name in self.vinfo}
                for P in self._chunks(s, ra_u, ins):
                    for name, vi in self.vinfo.items():
                        acc[name] += np.bincount(P["lid"], P["S"] * self._coef(s, P, vi["rtab"], vi["v"]),
                                                 minlength=nloc)
                    if do_t2:
                        T2rows.append(self._t2_rows(P))
                for name in self.vinfo:
                    x = acc[name]
                    Xacc[name].append(x[x > 0])
                Ns.append(self.data[s].N + (0 if ins is None else len(ins["ra"])))
            res = {}
            for name, vi in self.vinfo.items():
                ns, ts = fit_ns(Xacc[name], Ns, vi["f"])
                res[name] = (np.array([ns]), np.array([ts]))
        else:
            Ps = []
            for s in range(S):
                ra_u = rng.uniform(0, 2 * np.pi, len(self.cand[s]["u"]))
                ins = None if inj is None else inj[s]
                Ps.append(self._pairs(s, ra_u, ins))
                Ns.append(self.data[s].N + (0 if ins is None else len(ins["ra"])))
                if do_t2:
                    T2rows.append(self._t2_rows(Ps[-1]))
            res = {}
            for name, vi in self.vinfo.items():
                res[name] = self._fit_separate(Ps, Ns, vi["f"], vi["rtab"], vi["v"])
            if self.gamma_free:
                res["EFREE"] = self._fit_free(Ps, Ns)
        if do_t2:
            res["t2"] = t2_from_pairs(T2rows, self.K)
        return res

    def _fit_separate(self, Ps, Ns, f, rtab, v):
        S = len(Ps)
        nsv, tsv = np.zeros(self.K), np.zeros(self.K)
        Xk = [[None] * S for _ in range(self.K)]
        for s in range(S):
            P = Ps[s]
            w = P["S"] * self._coef(s, P, rtab, v)
            o = np.argsort(P["k"], kind="stable")
            bounds = np.searchsorted(P["k"][o], np.arange(self.K + 1))
            for k in range(self.K):
                Xk[k][s] = w[o[bounds[k]:bounds[k + 1]]]
        for k in range(self.K):
            nsv[k], tsv[k] = fit_ns(Xk[k], Ns, f[k])
        return nsv, tsv

    def _fit_free(self, Ps, Ns):
        S = len(Ps)
        out = np.zeros((self.K, 3))
        orders = []
        for s in range(S):
            o = np.argsort(Ps[s]["k"], kind="stable")
            orders.append((o, np.searchsorted(Ps[s]["k"][o], np.arange(self.K + 1))))
        for k in range(self.K):
            Xg, fg = [], []
            for gi in self.gfree:
                xs = []
                for s in range(S):
                    o, b = orders[s]
                    sel = o[b[k]:b[k + 1]]
                    P = Ps[s]
                    xs.append(P["S"][sel] * P["invB"][sel] *
                              gi["rtab"][s][k, P["band"][sel], P["ebin"][sel]])
                Xg.append(xs)
                fg.append(gi["f"][k])
            out[k] = fit_gamma(Xg, Ns, fg)
        return out


# ----------------------------------------------------------------------------- T2
def t2_from_pairs(Ps, K):
    """FREEZE T2 on one sky. Ps: per-season pair dicts (psi, sigma, k, mjd, keep, ra, dec).
    An event counts for target k if psi <= max(1 deg, 2 sigma). A1 is applied again on the
    selected events (|dt| < 1 s and sep < 1 deg -> keep smaller sigma); A3/A1 on the real data
    are already folded into 'keep'. Returns dict of int arrays (K,): n, P1, P30, Pfull, m1, m30."""
    cols = {key: np.concatenate([P[key] for P in Ps]) for key in
            ["psi", "sigma", "k", "mjd", "keep", "ra", "dec"]}
    m = cols["keep"] & (cols["psi"] <= np.maximum(T2_RMIN, T2_NSIG * cols["sigma"]))
    k, t, sg = cols["k"][m], cols["mjd"][m], cols["sigma"][m]
    ra, dec = cols["ra"][m], cols["dec"][m]
    key = k * 1.0e5 + (t - 54000.0)
    o = np.argsort(key, kind="stable")
    key, k, sg, ra, dec = key[o], k[o], sg[o], ra[o], dec[o]
    # A1 within targets (adjacent in time within the same target)
    if len(key) > 1:
        drop = np.zeros(len(key), bool)
        dt = np.diff(key)
        c = np.where(dt < A1_DT_D)[0]
        for i in c:
            j = i + 1
            if k[i] == k[j] and angdist(ra[i], dec[i], ra[j], dec[j]) < A1_SEP:
                drop[j if sg[j] > sg[i] else i] = True
        if drop.any():
            key, k = key[~drop], k[~drop]
    out = {"n": np.bincount(k, minlength=K)}
    out["Pfull"] = out["n"] * (out["n"] - 1) // 2
    idx = np.arange(len(key))
    for W in T2_WINDOWS_D:
        hi = np.searchsorted(key, key + W, side="right")
        cnt = hi - idx - 1                                   # later events within W, same target
        out[f"P{int(W)}"] = np.bincount(k, cnt, minlength=K).astype(np.int64)
        mm = np.zeros(K, np.int64)
        np.maximum.at(mm, k, cnt + 1)
        out[f"m{int(W)}"] = mm
    return out


# ----------------------------------------------------------------------------- injection
def make_injection(data, rng, ra_src_deg, dec_src_deg, n, gamma=2.0, mode="smear",
                   weights=None, t_cluster_days=None, src_choice=None):
    """Signal events for one trial.

    Sources: if several, each event picks a source with prob ~ w_k x acceptance (or src_choice).
    Season: multinomial with each season's expected signal fraction at that source.
    mode 'smear'      : log10E_reco, PSF (true offset) and AngErr drawn jointly from the
                        smearing matrix of the season's IRF (primary).
    mode 'data_angerr': log10E_reco from the smearing; AngErr drawn from data events of that season
                        at the source declination (|sin dec diff| < 0.05) and similar energy
                        (|dlog10E| <= 0.1, widened if empty); offset ~ 2D Gaussian with sigma = AngErr
                        (FREEZE wording "angular errors from the data at that declination").
    t_cluster_days: if given, all n events fall in one window of that length (T2 injections),
                    in one season; times otherwise uniform over the season's good runs.
    Returns list per season of dicts (ra, dec, sigma, logE, mjd, src)."""
    ra_s = np.atleast_1d(np.asarray(ra_src_deg, float)) * DEG
    de_s = np.atleast_1d(np.asarray(dec_src_deg, float)) * DEG
    K = len(ra_s)
    acc = np.array([[d.acceptance(np.sin(dd), gamma)[0] for d in data] for dd in de_s])  # (K,S)
    w = np.ones(K) if weights is None else np.asarray(weights, float)
    out = [dict(ra=np.zeros(0), dec=np.zeros(0), sigma=np.zeros(0), logE=np.zeros(0),
                mjd=np.zeros(0), src=np.zeros(0, int)) for _ in data]
    if n == 0:
        return out
    if src_choice is not None:
        src = np.full(n, src_choice)
    else:
        p = w * acc.sum(1)
        src = rng.choice(K, size=n, p=p / p.sum())
    if t_cluster_days is not None:
        k0 = src[0]
        s0 = rng.choice(len(data), p=acc[k0] / acc[k0].sum())
        seas = np.full(n, s0)
        t0 = data[s0].random_times(rng, 1)[0]
        times = t0 + np.concatenate([[0.0], rng.random(n - 1) * t_cluster_days])
    else:
        seas = np.array([rng.choice(len(data), p=acc[k] / acc[k].sum()) for k in src])
        times = None
    for s in np.unique(seas):
        d = data[s]
        for k in np.unique(src[seas == s]):
            m = np.where((seas == s) & (src == k))[0]
            nn = len(m)
            sd = np.sin(de_s[k])
            logE, psf, ae = d.irf.sample(rng, sd, gamma, nn)
            if mode == "data_angerr":
                ae = _data_angerr(d, rng, sd, logE)
                psf = ae * np.sqrt(-2.0 * np.log(rng.random(nn)))
            ra, dec = offset_position(ra_s[k], de_s[k], psf, rng.uniform(0, 2 * np.pi, nn))
            t = times[m] if times is not None else d.random_times(rng, nn)
            o = out[s]
            o["ra"] = np.concatenate([o["ra"], ra]); o["dec"] = np.concatenate([o["dec"], dec])
            o["sigma"] = np.concatenate([o["sigma"], ae]); o["logE"] = np.concatenate([o["logE"], logE])
            o["mjd"] = np.concatenate([o["mjd"], t]); o["src"] = np.concatenate([o["src"], np.full(nn, k)])
    return out


def _data_angerr(d, rng, sd, logE):
    near = np.where(np.abs(d.sindec - sd) < 0.05)[0]
    le = d.logE[near]
    o = np.argsort(le)
    le, near = le[o], near[o]
    out = np.empty(len(logE))
    for i, x in enumerate(logE):
        a, b = np.searchsorted(le, x - 0.1), np.searchsorted(le, x + 0.1, side="right")
        if b - a < 5:   # widen to the 20 nearest in energy
            c = np.searchsorted(le, x)
            a, b = max(0, c - 10), min(len(le), c + 10)
        out[i] = d.sigma[near[rng.integers(a, b)]]
    return out


def merge_injection(a, b):
    return [{key: np.concatenate([x[key], y[key]]) for key in x} for x, y in zip(a, b)]
