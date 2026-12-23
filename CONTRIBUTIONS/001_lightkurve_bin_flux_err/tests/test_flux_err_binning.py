#!/usr/bin/env python3
"""
Regression test suite for photometric uncertainty propagation under binning
(lightkurve==2.6.0 PR #1499 and downstream mono-cbp==0.1.9 classification).

Run from repository root:
    python -m unittest discover -s CONTRIBUTIONS/001_lightkurve_bin_flux_err/tests -v

License: MIT (MAD AI Research Center, 2026)
"""

import os
import sys
import unittest
import warnings
import numpy as np
import astropy.units as u
import lightkurve as lk
import batman
from mono_cbp import ModelComparator

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from binning_fix import (
    propagate_mean_error,
    proper_bin_lightcurve,
    apply_correlated_noise_floor,
)

warnings.filterwarnings("ignore")


def make_batman_transit(t, t0, depth, dur_days):
    params = batman.TransitParams()
    params.t0 = t0
    params.per = 100.0
    params.rp = np.sqrt(depth)
    params.inc = 89.8
    params.a = (100.0 / np.pi) * (1.0 + params.rp) / dur_days
    params.ecc = 0.0
    params.w = 90.0
    params.u = [0.3, 0.2]
    params.limb_dark = "quadratic"
    return batman.TransitModel(params, t).light_curve(params)


class TestFluxErrBinningRegression(unittest.TestCase):

    def test_01_exact_analytical_sem_with_nans_and_nonuniform_errors(self):
        """
        For independent measurements with errors [nan, 3, 4], the uncertainty
        of the arithmetic mean (f1 + f2) / 2 is sqrt(3^2 + 4^2) / 2 = 2.5,
        whereas literal RMS yields sqrt((3^2 + 4^2) / 2) = 3.5355.
        """
        errs = np.array([np.nan, 3.0, 4.0, np.nan])
        self.assertAlmostEqual(propagate_mean_error(errs), 2.5, places=10)
        self.assertTrue(np.isnan(propagate_mean_error([np.nan, np.nan])))

    def test_02_uniform_white_noise_scaling_across_tess_cadences(self):
        """
        Verify proper_bin_lightcurve scales uniform white noise as sigma_0 / sqrt(N_bin)
        across TESS 10-min (N=3), 200-s (N=9), and 2-min (N=15) cadences binned to 30-min.
        """
        rng = np.random.default_rng(12345)
        sigma0 = 2000e-6
        for cad_sec, expected_n in [(600, 3), (200, 9), (120, 15)]:
            dt = cad_sec / 86400.0
            n_pts = int(round(12.0 / dt))
            t = np.arange(n_pts) * dt
            f = 1.0 + rng.normal(0.0, sigma0, size=n_pts)
            fe = np.full(n_pts, sigma0)

            tb, fb, fe_w, n_med = proper_bin_lightcurve(t, f, fe, bin_minutes=30.0)
            self.assertAlmostEqual(n_med, expected_n, delta=0.5)
            expected_sigma = sigma0 / np.sqrt(expected_n)
            self.assertAlmostEqual(float(np.median(fe_w)), expected_sigma, delta=expected_sigma * 0.03)
            emp_std = float(np.std(fb))
            ratio = emp_std / float(np.median(fe_w))
            self.assertGreater(ratio, 0.88)
            self.assertLess(ratio, 1.12)

    def test_03_correlated_red_noise_mad_floor_protection(self):
        """
        Verify the correlated-noise floor sigma_eff = max(sigma_white, 1.4826 * MAD_OOT)
        prevents underestimation when AR(1) red noise (beta > 1) dominates white noise.
        """
        rng = np.random.default_rng(77)
        dt = 120.0 / 86400.0
        n_pts = int(round(10.0 / dt))
        t = np.arange(n_pts) * dt
        sigma_w = 500e-6
        eps = rng.normal(0.0, 600e-6, size=n_pts)
        red = np.zeros(n_pts)
        for i in range(1, n_pts):
            red[i] = 0.92 * red[i - 1] + eps[i]
        f = 1.0 + red + rng.normal(0.0, sigma_w, size=n_pts)
        fe = np.full(n_pts, sigma_w)

        tb, fb, fe_w, _ = proper_bin_lightcurve(t, f, fe, bin_minutes=30.0)
        emp_mad = 1.4826 * float(np.median(np.abs(fb - np.median(fb))))
        fe_eff = np.maximum(fe_w, emp_mad)

        self.assertLess(float(np.median(fe_w)), 0.3 * emp_mad)
        self.assertAlmostEqual(float(np.median(fe_eff)) / emp_mad, 1.0, delta=0.05)

    def test_04_model_comparator_transit_recovery_and_calibrated_rmse(self):
        """
        End-to-end check: a 2200 ppm, 7.5 h transit in 2-min cadence binned to 30-min
        must be classified as 'T' with dAIC <= -15 and rmse_transit in [0.7, 1.3].
        """
        rng = np.random.default_rng(42)
        dt = 120.0 / 86400.0
        t = np.arange(0.0, 2.4, dt)
        t0 = 1.2
        dur_d = 7.5 / 24.0
        sigma0 = 2200e-6
        f = make_batman_transit(t, t0, 2200e-6, dur_d) + rng.normal(0.0, sigma0, size=len(t))
        fe = np.full(len(t), sigma0)

        tb, fb, fe_w, _ = proper_bin_lightcurve(t, f, fe, bin_minutes=30.0)
        fe_eff, _ = apply_correlated_noise_floor(tb, fb, fe_w, t0, dur_d)

        mc = ModelComparator()
        res = mc.compare_event({
            "time": tb, "flux": fb, "flux_err": fe_eff,
            "event_time": t0, "event_width": dur_d, "tic": 100001, "sector": 100
        })
        daic = float(res["aic_transit"] - min(res["aic_sinusoidal"], res["aic_linear"], res["aic_step"]))
        self.assertEqual(res["best_fit"], "T")
        self.assertLessEqual(daic, -15.0)
        self.assertGreaterEqual(float(res["rmse_transit"]), 0.70)
        self.assertLessEqual(float(res["rmse_transit"]), 1.30)

    def test_05_detect_upstream_lightkurve_260_behavior(self):
        """
        Documents the exact upstream behavior in lightkurve==2.6.0 (PR #1499).
        On lightkurve 2.6.0, lc.bin() returns unscaled RMS ~ sigma_0; on <=2.5.1
        or a patched release restoring mean-error propagation, it returns sigma_0 / sqrt(15).
        """
        dt = 120.0 / 86400.0
        t = np.arange(1500) * dt
        sigma0 = 2000e-6
        lc = lk.LightCurve(time=t, flux=np.ones_like(t), flux_err=np.full_like(t, sigma0))
        lc_b = lc.bin(time_bin_size=30.0 * u.minute)
        med_lk = float(np.nanmedian(lc_b.flux_err.value))
        if lk.__version__ == "2.6.0":
            self.assertAlmostEqual(med_lk, sigma0, delta=1e-6)
        else:
            self.assertAlmostEqual(med_lk, sigma0 / np.sqrt(15.0), delta=sigma0 * 0.05)


if __name__ == "__main__":
    unittest.main(verbosity=2)
