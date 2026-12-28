"""SkyLLH point-source likelihood for the IceCube 10-yr public release (PublicData_10y_ps).

Single source, stacked sources (equal or user weights), fixed or free spectral index.

The single-source analysis is SkyLLH's own ``publicdata_ps.time_integrated_ps`` analysis. SkyLLH 26.2.0 has
no stacking version of it, because its public-data signal energy PDF ratio
(``PDSigSetOverBkgPDFRatio``) accepts one source declination only. Here the same analysis is assembled with
SkyLLH's multi-source class (``MultiSourceMultiDatasetLLHRatioAnalysis``) and one small subclass,
``MultiDecPDSigSetOverBkgPDFRatio``, which evaluates each source/event pair with the energy PDF of that
source's declination bin. Everything else (data, IRFs, spatial PDFs, background PDFs, detector signal yield,
stacking weights = source weight x detector yield, RA scrambling, signal injection) is stock SkyLLH.
For one source the result equals SkyLLH's ``create_analysis`` (checked in tests/test_equivalence.py).

Datasets: IC40, IC59, IC79, IC86_I, IC86_II-VII (the release's IC86_II..VII share the IC86_II IRFs; SkyLLH
merges them into one dataset with those IRFs). Data are kept as float32 (``compress_data``); this changes TS by <1e-3
relative (checked on scrambled skies). Memory: run with the environment variable MallocLargeCache=0 (macOS
libmalloc keeps ~240 MB of freed CSV-parsing buffers otherwise; footprint 0.43 GB -> 0.21 GB after build).
run_trials.py re-executes itself with it.

Public API:
    Pipeline(n_sources, gamma)                         build once (about 20 s, about 0.3 GB)
    p.analyse(ra_deg, dec_deg, weights=None)           real data: TS, ns, gamma_fit   (not called by controls)
    p.analyse_scrambled(ra_deg, dec_deg, seed, ...)    one RA-scrambled sky with a seed
    analyse(positions, weights, gamma) / analyse_scrambled(positions, weights, gamma, seed)   one-shot wrappers
"""
from __future__ import annotations

import logging
from pathlib import Path

import numpy as np

from skyllh.analyses.i3.publicdata_ps.backgroundpdf import PDDataBackgroundI3EnergyPDF
from skyllh.analyses.i3.publicdata_ps.detsigyield import PDSingleParamFluxPointLikeSourceI3DetSigYieldBuilder
from skyllh.analyses.i3.publicdata_ps.pdfratio import PDSigSetOverBkgPDFRatio
from skyllh.analyses.i3.publicdata_ps.signal_generator import PDDatasetSignalGenerator
from skyllh.analyses.i3.publicdata_ps.signalpdf import PDSignalEnergyPDFSet
from skyllh.analyses.i3.publicdata_ps.smearing_matrix import PDSmearingMatrix
from skyllh.analyses.i3.publicdata_ps.utils import create_energy_cut_spline
from skyllh.core.analysis import MultiSourceMultiDatasetLLHRatioAnalysis
from skyllh.core.background_generator import DatasetBackgroundGenerator
from skyllh.core.config import Config
from skyllh.core.event_selection import SpatialBoxEventSelectionMethod
from skyllh.core.flux_model import PowerLawEnergyFluxProfile, SteadyPointlikeFFM
from skyllh.core.minimizer import LBFGSMinimizerImpl, Minimizer
from skyllh.core.model import DetectorModel
from skyllh.core.parameters import Parameter, ParameterModelMapper
from skyllh.core.pdfratio import SigOverBkgPDFRatio
from skyllh.core.random import RandomStateService
from skyllh.core.scrambling import DataScrambler, UniformRAScramblingMethod
from skyllh.core.signal_generator import MultiDatasetSignalGenerator
from skyllh.core.signalpdf import RayleighPSFPointSourceSignalSpatialPDF
from skyllh.core.smoothing import BlockSmoothingFilter
from skyllh.core.source_hypo_grouping import SourceHypoGroup, SourceHypoGroupManager
from skyllh.core.source_model import PointLikeSource
from skyllh.core.test_statistic import WilksTestStatistic
from skyllh.core.trialdata import TrialDataManager
from skyllh.core.utils.analysis import pointlikesource_to_data_field_array
from skyllh.core.utils.tdm import get_tdm_field_func_psi
from skyllh.datasets.i3 import PublicData_10y_ps
from skyllh.i3.background_generation import FixedScrambledExpDataI3BkgGenMethod
from skyllh.i3.backgroundpdf import DataBackgroundI3SpatialPDF
from skyllh.i3.config import add_icecube_specific_analysis_required_data_fields

LANE = Path(__file__).resolve().parents[1]
DATA_BASE = LANE / "data" / "raw" / "icecube_10yr"
DS_NAMES = ["IC40", "IC59", "IC79", "IC86_I", "IC86_II-VII"]
E0_GEV = 1e3  # reference energy of the power law, 1 TeV

for _n in ("skyllh",):
    logging.getLogger(_n).setLevel(logging.ERROR)


class MultiDecPDSigSetOverBkgPDFRatio(PDSigSetOverBkgPDFRatio):
    """PDSigSetOverBkgPDFRatio for several sources at different declinations.

    The public-data signal energy PDF depends on the source declination only through the smearing-matrix
    declination band and the effective-area declination bin. SkyLLH's PDSignalEnergyPDFSet caches the PDFs per
    such bin pair; this class switches the set to each source's bin pair and fills the ratio for that source's
    (source, event) values only. The gamma grid parameters are global (one gamma for all sources).
    """

    def __init__(self, sig_pdf_set, bkg_pdf, shg_mgr, **kwargs):
        super().__init__(sig_pdf_set=sig_pdf_set, bkg_pdf=bkg_pdf, **kwargs)
        self._set_groups(shg_mgr)

    def _set_groups(self, shg_mgr):
        s = self._sig_pdf_set
        decs = np.array([src.dec for src in shg_mgr.source_list], dtype=np.float64)
        keys = [(s._sm.get_true_dec_idx(d), s._aeff.get_decnu_idx(d)) for d in decs]
        groups: dict = {}
        for i, k in enumerate(keys):
            groups.setdefault(k, []).append(i)
        self._groups = [(decs[idx[0]], np.array(idx)) for idx in groups.values()]
        self._group_of_src = np.empty(len(decs), dtype=np.int64)
        for g, (_, idx) in enumerate(self._groups):
            self._group_of_src[idx] = g
        self._n_src = len(decs)
        # invalidate cache
        self._cache_tdm_trial_data_state_id = None
        self._cache_fitparams_hash = None

    def change_shg_mgr(self, shg_mgr):
        self._set_groups(shg_mgr)

    def _get_ratio_values(self, tdm, eventdata, gridparams_recarray, n_values):
        pnames = list(gridparams_recarray.dtype.fields.keys())
        for pname in pnames:
            if not np.allclose(gridparams_recarray[pname], gridparams_recarray[pname][0]):
                raise ValueError("MultiDecPDSigSetOverBkgPDFRatio needs one global gamma for all sources")
        gridparams = dict(zip(pnames, gridparams_recarray[0], strict=True))
        src_idxs, evt_idxs = tdm.src_evt_idxs
        log_e = np.take(tdm["log_energy"], evt_idxs)
        ratio = np.empty((n_values,), dtype=np.double)
        if len(self._groups) == 1:
            self._sig_pdf_set.change_src_dec(self._groups[0][0])
            sig_pdf = self._sig_pdf_set.get_pdf(self._sig_pdf_set.make_key(gridparams))
            ratio[:] = sig_pdf.get_pd_by_log10_reco_e(log_e)
        else:
            grp = self._group_of_src[src_idxs]
            order = np.argsort(grp, kind="stable")
            bounds = np.searchsorted(grp[order], np.arange(len(self._groups) + 1))
            for g, (dec, _) in enumerate(self._groups):
                vi = order[bounds[g]:bounds[g + 1]]
                if len(vi) == 0:
                    continue
                self._sig_pdf_set.change_src_dec(dec)
                sig_pdf = self._sig_pdf_set.get_pdf(self._sig_pdf_set.make_key(gridparams))
                ratio[vi] = sig_pdf.get_pd_by_log10_reco_e(log_e[vi])

        (bkg_pd, _) = self.bkg_pdf.get_pd(tdm=tdm)
        (bkg_pd,) = tdm.broadcast_selected_events_arrays_to_values_arrays((bkg_pd,))
        nz = bkg_pd > 0
        np.divide(ratio, bkg_pd, where=nz, out=ratio)
        np.divide(ratio, np.finfo(np.double).resolution, where=~nz, out=ratio)
        ratio[np.isposinf(ratio)] = np.finfo(np.float32).max
        return ratio


def own_field_memory(exp):
    """Memory fix (2026-12-13): SkyLLH reads a single-file season's event CSV with np.loadtxt into one structured
    float64 array and keeps each column as a view of it. With compress_data the float32 casts are copies, but
    'time' is excluded from the cast, so its view keeps the whole 7-column table alive (IC40, IC59, IC79, IC86_I:
    ~21 MB together). Copy every field that is a view so the table is freed."""
    fields = exp._data_fields
    for name in list(fields):
        a = fields[name]
        if isinstance(a, np.ndarray) and a.base is not None:
            fields[name] = np.array(a, copy=True, order="C")
    import gc
    gc.collect()


class MultinomialPDDatasetSignalGenerator(PDDatasetSignalGenerator):
    """Bug fix (2026-12-13) for stacked injection. SkyLLH 26.2.0 PDDatasetSignalGenerator.generate_signal_events
    gives each source int(round(n_events * a_k)) events. With many sources each share is < 0.5, so it rounds to 0:
    asking for 20 events at 300 stacked sources injected 0 (30 sources: 15). Here the dataset's n_events are split
    over the sources with a multinomial draw (weights a_k = source weight x detector yield, as SkyLLH), so exactly
    n_events are injected. For one source SkyLLH's own code is used unchanged (no extra random draws).
    Test: tests/test_stack_injection.py."""

    def generate_signal_events(self, rss, mean, poisson=True, src_detsigyield_weights_service=None):
        if self.shg_mgr.n_sources == 1:
            return super().generate_signal_events(rss, mean, poisson=poisson,
                                                  src_detsigyield_weights_service=src_detsigyield_weights_service)
        _mean = rss.random.poisson(float(mean)) if poisson else mean
        n_events = int(_mean)
        (a_jk, _) = src_detsigyield_weights_service.get_weights()
        a_k = np.array(a_jk[self.ds_idx], dtype=np.float64)
        a_k /= np.sum(a_k)
        n_per_src = rss.random.multinomial(n_events, a_k)
        n_signal = 0
        signal_events_dict = {}
        for src_idx in np.flatnonzero(n_per_src):
            src_events = self.generate_signal_events_for_source(rss=rss, src_idx=int(src_idx),
                                                                n_events=int(n_per_src[src_idx]))
            if src_events is None:
                continue
            n_signal += len(src_events)
            if self.ds_idx not in signal_events_dict:
                signal_events_dict[self.ds_idx] = src_events
            else:
                signal_events_dict[self.ds_idx].append(src_events)
        return (n_signal, signal_events_dict)


class SortedDecBoxEventSelectionMethod(SpatialBoxEventSelectionMethod):
    """Same selection as SkyLLH's SpatialBoxEventSelectionMethod (same box, same output order), but without the
    (N_sources, N_events) boolean masks. Memory fix (2026-12-13): for the 300-source stack those masks and the
    RA-difference batches peaked at ~3 GB per trial (any box size). Here events are sorted by declination once per
    call and each source only looks at its declination band. Falls back to SkyLLH's code for <= 8 sources.
    Equality with SkyLLH's method is checked in tests/test_event_selection.py."""

    def select_events(self, events, src_evt_idxs=None, ret_original_evt_idxs=False, tl=None):
        src_arr = self._src_arr
        n_sources = len(src_arr)
        if n_sources <= 8:
            return super().select_events(events, src_evt_idxs=src_evt_idxs,
                                         ret_original_evt_idxs=ret_original_evt_idxs, tl=tl)
        delta_angle = self._delta_angle
        srcs_ra = src_arr["ra"]
        srcs_dec = src_arr["dec"]
        src_dec_minus = np.maximum(-np.pi / 2, srcs_dec - delta_angle)
        src_dec_plus = np.minimum(srcs_dec + delta_angle, np.pi / 2)
        cosfact = np.amin(np.cos([src_dec_minus, src_dec_plus]), axis=0)
        dRA_half = np.amin([np.repeat(2 * np.pi, n_sources), np.fabs(delta_angle / cosfact)], axis=0)
        evts_ra = events["ra"]
        evts_dec = events["dec"]
        order = np.argsort(evts_dec, kind="stable")
        # float64 like SkyLLH's comparison (float32 data vs float64 bounds); one vectorised search for all sources
        # (a float64 scalar search in a float32 array re-casts the whole array on every call).
        dec_sorted = evts_dec[order].astype(np.float64)
        # strict inequalities as in SkyLLH: dec > minus and dec < plus
        los = np.searchsorted(dec_sorted, src_dec_minus, side="right")
        his = np.searchsorted(dec_sorted, src_dec_plus, side="left")
        per_src = []
        for k in range(n_sources):
            cand = order[los[k]:his[k]]
            ra_diff = np.fabs(evts_ra[cand] - srcs_ra[k])
            ra_mod = np.where(ra_diff >= np.pi, 2 * np.pi - ra_diff, ra_diff)
            sel = np.sort(cand[ra_mod < dRA_half[k]])
            per_src.append(sel)
        all_idx = np.concatenate(per_src) if per_src else np.empty(0, dtype=np.int64)
        n_ev = len(evts_dec)
        mask = np.zeros(n_ev, dtype=bool)
        mask[all_idx] = True
        selected_events_idxs = np.flatnonzero(mask)  # sorted, = events.indices[mask] in SkyLLH
        selected_events = events[selected_events_idxs]
        src_idxs = np.repeat(np.arange(n_sources), [len(x) for x in per_src])
        inv = np.empty(n_ev, dtype=np.int64)
        inv[selected_events_idxs] = np.arange(len(selected_events_idxs))
        evt_idxs = inv[all_idx]
        if ret_original_evt_idxs:
            return (selected_events, (src_idxs, evt_idxs), selected_events_idxs)
        return (selected_events, (src_idxs, evt_idxs))


def own_array_memory(obj):
    """Bug fix (2026-12-13): PDSmearingMatrix keeps ``histogram`` (and other arrays) as reshaped views of the
    structured array np.loadtxt returned for the 369,600-row smearing CSV, so each matrix holds the whole 32.5 MB
    11-column float64 table (5 matrices: ~160 MB; process footprint 0.47 GB). Copy every ndarray attribute that
    is a view so the raw table is freed."""
    for k, v in list(vars(obj).items()):
        if isinstance(v, np.ndarray) and v.base is not None:
            setattr(obj, k, np.array(v, copy=True, order="C"))
    import gc
    gc.collect()


def _make_sources(ra_deg, dec_deg, weights=None):
    ra_deg = np.atleast_1d(np.asarray(ra_deg, dtype=float))
    dec_deg = np.atleast_1d(np.asarray(dec_deg, dtype=float))
    if weights is None:
        weights = np.ones(len(ra_deg))
    weights = np.atleast_1d(np.asarray(weights, dtype=float))
    if not (len(ra_deg) == len(dec_deg) == len(weights)):
        raise ValueError("ra, dec, weights must have the same length")
    if np.any(weights < 0) or weights.sum() <= 0:
        raise ValueError("weights must be >= 0 with positive sum")
    return [PointLikeSource(ra=float(np.deg2rad(r)), dec=float(np.deg2rad(d)), name=f"src{i}", weight=float(w))
            for i, (r, d, w) in enumerate(zip(ra_deg, dec_deg, weights))]


class Pipeline:
    """One SkyLLH analysis for ``n_sources`` stacked point sources (n_sources=1: single source).

    gamma: a number -> fixed spectral index; None -> free gamma in [gamma_min, gamma_max] (seed gamma_seed).
    Positions are set per call (moving the sources reuses the loaded data and the energy-PDF cache).
    """

    def __init__(self, n_sources=1, gamma=2.0, gamma_min=1.0, gamma_max=4.0, gamma_seed=3.0,
                 ns_max=1e3, evt_sel_delta_angle_deg=10.0, compress_data=True, init_ra_dec=None,
                 full_gamma_grid=False):
        self.n_sources = int(n_sources)
        self.gamma = gamma
        self.box_deg = float(evt_sel_delta_angle_deg)
        cfg = Config()
        self.cfg = cfg
        add_icecube_specific_analysis_required_data_fields(cfg)
        cfg["datafields"].pop("run", None)
        dsc = PublicData_10y_ps.create_dataset_collection(cfg, base_path=str(DATA_BASE),
                                                          sub_path_fmt="icecube_10year_ps")
        datasets = dsc.get_datasets(DS_NAMES)
        if init_ra_dec is None:  # placeholder positions; moved before any fit
            init_ra = np.linspace(0, 360, self.n_sources, endpoint=False)
            init_dec = np.zeros(self.n_sources)
        else:
            init_ra, init_dec = init_ra_dec
        self.sources = _make_sources(init_ra, init_dec)

        ref_gamma = 2.0 if gamma is None else float(gamma)
        fluxmodel = SteadyPointlikeFFM(Phi0=1.0, energy_profile=PowerLawEnergyFluxProfile(
            E0=E0_GEV, gamma=ref_gamma, cfg=cfg), cfg=cfg)
        self.fluxmodel = fluxmodel
        param_ns = Parameter(name="ns", initial=10.0, valmin=0.0, valmax=ns_max)
        if gamma is None or full_gamma_grid:
            grid_param = Parameter(name="gamma", initial=gamma_seed, valmin=gamma_min, valmax=gamma_max)
        else:
            # Speed (2026-12-13): with gamma fixed, the detector-yield and energy-PDF grids only need points around
            # it (moving a source rebuilds the detector yield on every grid point: 33 -> 5 points). gamma itself is
            # a grid point, so values are unchanged (tests/test_fixed_grid.py).
            grid_param = Parameter(name="gamma", initial=float(gamma), valmin=float(gamma) - 0.2,
                                   valmax=float(gamma) + 0.2)
        gamma_grid = grid_param.as_linear_grid(delta=0.1)
        param_gamma = grid_param if gamma is None else Parameter(name="gamma", initial=float(gamma))

        detsigyield_builder = PDSingleParamFluxPointLikeSourceI3DetSigYieldBuilder(cfg=cfg, param_grid=gamma_grid)
        shg_mgr = SourceHypoGroupManager(SourceHypoGroup(sources=self.sources, fluxmodel=fluxmodel,
                                                         detsigyield_builders=detsigyield_builder))
        self.shg_mgr = shg_mgr
        detector_model = DetectorModel("IceCube")
        pmm = ParameterModelMapper(models=[detector_model] + self.sources)
        pmm.map_param(param_ns, models=detector_model)
        pmm.map_param(param_gamma, models=self.sources)
        self.pmm = pmm

        ana = MultiSourceMultiDatasetLLHRatioAnalysis(cfg=cfg, shg_mgr=shg_mgr, pmm=pmm,
                                                      test_statistic=WilksTestStatistic(),
                                                      sig_generator_cls=MultiDatasetSignalGenerator)
        ana.energy_range = None
        bkg_gen_method = FixedScrambledExpDataI3BkgGenMethod(cfg=cfg,
                                                             data_scrambler=DataScrambler(UniformRAScramblingMethod()))
        evt_sel = SortedDecBoxEventSelectionMethod(shg_mgr=shg_mgr, delta_angle=np.deg2rad(evt_sel_delta_angle_deg))
        dtc_dict = {np.dtype(np.float64): np.dtype(np.float32)} if compress_data else None
        dtc_except = ["mcweight", "time"] if compress_data else None
        for ds_idx, ds in enumerate(datasets):
            data = ds.load_and_prepare_data(dtc_dict=dtc_dict, dtc_except_fields=dtc_except)
            own_field_memory(data.exp)
            sin_dec_binning = ds.get_binning_definition("sin_dec")
            log_energy_binning = ds.get_binning_definition("log_energy")
            spatial_pdfratio = SigOverBkgPDFRatio(
                cfg=cfg,
                sig_pdf=RayleighPSFPointSourceSignalSpatialPDF(cfg=cfg,
                                                               dec_range=tuple(np.arcsin(sin_dec_binning.range))),
                bkg_pdf=DataBackgroundI3SpatialPDF(cfg=cfg, data_exp=data.exp, sin_dec_binning=sin_dec_binning))
            sm = PDSmearingMatrix(pathfilenames=ds.get_abs_pathfilename_list(
                ds.get_aux_data_definition("smearing_datafile")))
            own_array_memory(sm)
            energy_sigpdfset = PDSignalEnergyPDFSet(cfg=cfg, ds=ds, src_dec=self.sources[0].dec,
                                                    fluxmodel=fluxmodel, param_grid_set=gamma_grid, sm=sm)
            energy_bkgpdf = PDDataBackgroundI3EnergyPDF(cfg=cfg, data_exp=data.exp, logE_binning=log_energy_binning,
                                                        sinDec_binning=sin_dec_binning,
                                                        smoothing_filter=BlockSmoothingFilter(nbins=1),
                                                        kde_smoothing=False)
            energy_pdfratio = MultiDecPDSigSetOverBkgPDFRatio(cfg=cfg, sig_pdf_set=energy_sigpdfset,
                                                             bkg_pdf=energy_bkgpdf, shg_mgr=shg_mgr)
            tdm = TrialDataManager()
            tdm.add_source_data_field(name="src_array", func=pointlikesource_to_data_field_array)
            tdm.add_data_field(name="psi", func=get_tdm_field_func_psi(), dt="dec", is_srcevt_data=True)
            energy_cut_spline = create_energy_cut_spline(ds=ds, exp_data=data.exp,
                                                         spl_smooth=ds.get_aux_data("spline_smoothing"),
                                                         cumulative_thr=ds.get_aux_data("cumulative_threshold"))
            ana.add_dataset(dataset=ds, data=data, pdfratio=spatial_pdfratio * energy_pdfratio, tdm=tdm,
                            event_selection_method=evt_sel,
                            bkg_generator=DatasetBackgroundGenerator(cfg=cfg, dataset=ds, data=data,
                                                                     bkg_gen_method=bkg_gen_method),
                            sig_generator=MultinomialPDDatasetSignalGenerator(cfg=cfg, shg_mgr=shg_mgr, ds=ds, ds_idx=ds_idx,
                                                                   energy_cut_spline=energy_cut_spline, sm=sm))
        ana.construct_services()
        minimizer = Minimizer(LBFGSMinimizerImpl(cfg=cfg), max_repetitions=100)
        ana.llhratio = ana.construct_llhratio(minimizer=minimizer)
        ana.construct_signal_generator()
        self.ana = ana
        self._pos = None
        self._siggen_dirty = False

    # ---------------------------------------------------------------- positions
    def set_sources(self, ra_deg, dec_deg, weights=None):
        ra_deg = np.atleast_1d(np.asarray(ra_deg, dtype=float))
        dec_deg = np.atleast_1d(np.asarray(dec_deg, dtype=float))
        if len(ra_deg) != self.n_sources or len(dec_deg) != self.n_sources:
            raise ValueError(f"this Pipeline was built for {self.n_sources} sources, got {len(ra_deg)}")
        if weights is None:
            weights = np.ones(self.n_sources)
        weights = np.atleast_1d(np.asarray(weights, dtype=float))
        if len(weights) != self.n_sources or np.any(weights < 0) or weights.sum() <= 0:
            raise ValueError("weights must be n_sources non-negative numbers with positive sum")
        key = (ra_deg.tobytes(), dec_deg.tobytes(), weights.tobytes())
        if key == self._pos:
            return
        if np.any(np.abs(dec_deg) > 90) or np.any(~np.isfinite(ra_deg)):
            raise ValueError("bad position")
        for s, r, d, w in zip(self.sources, ra_deg, dec_deg, weights):
            s.ra = float(np.deg2rad(r % 360.0))
            s.dec = float(np.deg2rad(d))
            s.weight = float(w)
        # Speed (2026-12-13): updating SkyLLH's signal generator re-reads the effective-area CSVs and rebuilds the
        # energy splines (~0.17 s of the 0.22 s per move). Background-only fits never use it, so it is updated
        # lazily, right before signal is injected (tests/test_lazy_siggen.py checks the result is unchanged).
        sg = self.ana._sig_generator
        self.ana._sig_generator = None
        try:
            self.ana.change_shg_mgr(self.shg_mgr)
        finally:
            self.ana._sig_generator = sg
        self._siggen_dirty = True
        self._pos = key

    # ---------------------------------------------------------------- fits
    def _result(self, rec):
        rec = rec[0]
        ns = float(rec["ns"])
        g = float(rec["gamma"]) if "gamma" in rec.dtype.names else float(self.gamma)
        return {"ts": float(rec["ts"]), "ns": ns, "gamma": g, "n_sig": int(rec["n_sig"])}

    def analyse(self, ra_deg, dec_deg, weights=None, minimizer_seed=1):
        """Real (unscrambled) data. Not used by the controls."""
        self.set_sources(ra_deg, dec_deg, weights)
        ts, pdict, _ = self.ana.unblind(minimizer_rss=RandomStateService(minimizer_seed))
        return {"ts": float(ts), "ns": float(pdict["ns"]),
                "gamma": float(pdict.get("gamma", self.gamma)), "n_sig": 0}

    def generate_sky(self, seed, n_inj=0, poisson=False):
        """RA-scrambled sky (+ n_inj signal events injected at the current sources, SkyLLH signal generator)."""
        if n_inj > 0 and self._siggen_dirty:
            self.ana._sig_generator.change_shg_mgr(shg_mgr=self.shg_mgr)
            self._siggen_dirty = False
        rss = RandomStateService(seed)
        n_sig, n_ev, evl = self.ana.generate_pseudo_data(rss=rss, mean_n_sig=n_inj,
                                                         sig_kwargs={"poisson": poisson})
        # Guard against float32 rounding of injected RA >= 2*pi (SkyLLH assert_is_valid_for_trial_data)
        two_pi_hi = np.nextafter(np.float32(2.0 * np.pi), np.float32(0.0))
        for ev in evl:
            ra = ev["ra"]
            if np.any((ra < 0.0) | (ra >= 2.0 * np.pi)):
                ra = np.mod(ra, 2.0 * np.pi)
                ev["ra"] = np.minimum(ra, two_pi_hi).astype(ev["ra"].dtype, copy=False)
        return n_sig, n_ev, evl

    def fit_sky(self, sky, seed=0, mean_n_sig=0.0):
        n_sig, n_ev, evl = sky
        rec = self.ana.do_trial_with_given_pseudo_data(seed=seed, mean_n_sig=mean_n_sig, n_sig=n_sig,
                                                       n_events_list=n_ev, events_list=evl,
                                                       minimizer_rss=RandomStateService(seed))
        return self._result(rec)

    def band_sky(self, sky, dec_deg):
        """Speed (2026-12-13): keep only events within box + 0.5 deg in declination of a single source. The event
        selection can never pick events outside its box, and SkyLLH takes the total event count from n_events_list
        (unselected events enter as pure background), so the fit is unchanged (tests/test_band_sky.py) while the
        per-fit event selection runs on ~10% of the events."""
        n_sig, n_ev, evl = sky
        half = np.deg2rad(self.box_deg + 0.5)
        d = np.deg2rad(dec_deg)
        out = []
        for ev in evl:
            dec = ev["dec"]
            out.append(ev[np.flatnonzero((dec > d - half) & (dec < d + half))])
        return n_sig, n_ev, out

    def analyse_scrambled(self, ra_deg, dec_deg, seed, weights=None, n_inj=0, poisson=False):
        """Fit one RA-scrambled sky (seeded). Signal (if n_inj>0) is injected at the given sources."""
        self.set_sources(ra_deg, dec_deg, weights)
        sky = self.generate_sky(seed, n_inj=n_inj, poisson=poisson)
        if self.n_sources == 1:
            sky = self.band_sky(sky, float(np.atleast_1d(dec_deg)[0]))
        return self.fit_sky(sky, seed=seed, mean_n_sig=n_inj)

    # ---------------------------------------------------------------- flux
    def flux_per_ns(self):
        """E^2 dN/dE at 1 TeV [TeV cm^-2 s^-1], summed over the stacked sources, that gives one expected signal event
        for the current sources and weights (flux split between sources in proportion to the weights)."""
        fitparam_values = np.array([1.0]) if self.gamma is not None else np.array([1.0, 2.0])
        f = self.ana.calculate_fluxmodel_scaling_factors(mean_ns=1.0, fitparam_values=fitparam_values)
        y = 1.0 / np.asarray(f, dtype=float)  # expected events per unit Phi0 for each source alone
        w = np.array([s.weight for s in self.sources])
        w = w / w.sum()
        phi0_tot = 1.0 / np.sum(w * y)      # GeV^-1 cm^-2 s^-1 at E0 = 1 TeV, summed over sources
        return phi0_tot * E0_GEV ** 2 / 1e3  # -> TeV cm^-2 s^-1


def analyse(positions, weights=None, gamma=2.0, **kw):
    """positions: (N,2) array of (ra_deg, dec_deg). Real data. Returns dict(ts, ns, gamma)."""
    pos = np.atleast_2d(np.asarray(positions, dtype=float))
    p = Pipeline(n_sources=len(pos), gamma=gamma, **kw)
    return p.analyse(pos[:, 0], pos[:, 1], weights)


def analyse_scrambled(positions, weights=None, gamma=2.0, seed=0, **kw):
    pos = np.atleast_2d(np.asarray(positions, dtype=float))
    p = Pipeline(n_sources=len(pos), gamma=gamma, **kw)
    return p.analyse_scrambled(pos[:, 0], pos[:, 1], seed, weights)
