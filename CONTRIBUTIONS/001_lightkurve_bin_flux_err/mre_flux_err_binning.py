#!/usr/bin/env python3
"""
Minimal Reproducible Example (MRE):
Photometric `flux_err` binning behavior in lightkurve==2.6.0 (PR #1499) and
downstream impact on mono-cbp==0.1.9 (`bin_to_long_cadence` and `ModelComparator`).

Zero network downloads required; runs deterministically in under 5 seconds.
License: MIT (MAD AI Research Center, 2026)
"""

import warnings
import numpy as np
import astropy.units as u
import lightkurve as lk
import batman
import mono_cbp
from mono_cbp.utils import bin_to_long_cadence
from mono_cbp import ModelComparator

from binning_fix import proper_bin_lightcurve, apply_correlated_noise_floor

warnings.filterwarnings("ignore")


def make_transit_dip(t, t0, depth, dur_days):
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


def main():
    rng = np.random.default_rng(42)
    print("=================================================================")
    print("MINIMAL REPRODUCIBLE EXAMPLE: lightkurve.bin() and mono-cbp")
    print(f"Versions: lightkurve=={lk.__version__} | mono-cbp=={mono_cbp.__version__} | numpy=={np.__version__}")
    print("=================================================================\n")

    print("[PART 1] Pure white-noise binning to 30 min (input sigma_0 = 2000 ppm)")
    for label, cad_sec in [("10-min FFI (N=3)", 600), ("200-s FFI (N=9)", 200), ("2-min SPOC (N=15)", 120)]:
        dt_days = cad_sec / 86400.0
        n_pts = int(round(10.0 / dt_days))
        t = np.arange(n_pts) * dt_days
        sigma0 = 2000e-6
        f = 1.0 + rng.normal(0.0, sigma0, size=n_pts)
        fe = np.full(n_pts, sigma0)

        lc = lk.LightCurve(time=t, flux=f, flux_err=fe)
        lc_lk = lc.bin(time_bin_size=30.0 * u.minute)
        tb, fb, fe_fix, n_med = proper_bin_lightcurve(t, f, fe, bin_minutes=30.0)

        theory = sigma0 / np.sqrt(n_med)
        emp_std = float(np.nanstd(lc_lk.flux.value))
        lk_err = float(np.nanmedian(lc_lk.flux_err.value))
        fix_err = float(np.nanmedian(fe_fix))
        print(
            f"  {label:18s} | theory={theory*1e6:6.1f} ppm | empirical_std={emp_std*1e6:6.1f} ppm "
            f"| lk.bin()={lk_err*1e6:6.1f} ppm ({lk_err/theory:.2f}x) | fixed={fix_err*1e6:6.1f} ppm ({fix_err/theory:.2f}x)"
        )

    vals = np.array([np.nan, 3.0, 4.0])
    from lightkurve.lightcurve import rmse as lk_rmse
    print("\n  PR #1499 unit-test vector [nan, 3.0, 4.0]:")
    print(f"    lightkurve.lightcurve.rmse = {lk_rmse(vals):.4f}  (RMS of inputs: sqrt((3^2 + 4^2) / 2))")
    print(f"    propagated error of mean   = {np.sqrt(3.0**2 + 4.0**2)/2.0:.4f}  (SEM: sqrt(3^2 + 4^2) / 2)")

    print("\n[PART 2] Downstream mono-cbp ModelComparator (2200 ppm, 7.5 h synthetic transit)")
    mc = ModelComparator()
    for label, cad_sec, sigma0 in [
        ("200-s FFI (N=9)", 200, 1750e-6),
        ("2-min SPOC (N=15)", 120, 2200e-6),
    ]:
        dt_days = cad_sec / 86400.0
        t = np.arange(0.0, 2.4, dt_days)
        t0 = 1.2
        dur_d = 7.5 / 24.0
        dip = make_transit_dip(t, t0, 2200e-6, dur_d)
        f = dip + rng.normal(0.0, sigma0, size=len(t))
        fe = np.full(len(t), sigma0)

        t_orig, f_orig, fe_orig = bin_to_long_cadence(t, f, fe)
        t_fix, f_fix, fe_white, _ = proper_bin_lightcurve(t, f, fe, bin_minutes=30.0)
        fe_eff, _ = apply_correlated_noise_floor(t_fix, f_fix, fe_white, t0, dur_d)

        r_orig = mc.compare_event({
            "time": t_orig, "flux": f_orig, "flux_err": fe_orig,
            "event_time": t0, "event_width": dur_d, "tic": 999999, "sector": 65
        })
        r_fix = mc.compare_event({
            "time": t_fix, "flux": f_fix, "flux_err": fe_eff,
            "event_time": t0, "event_width": dur_d, "tic": 999999, "sector": 65
        })
        daic_o = r_orig["aic_transit"] - min(r_orig["aic_sinusoidal"], r_orig["aic_linear"], r_orig["aic_step"])
        daic_f = r_fix["aic_transit"] - min(r_fix["aic_sinusoidal"], r_fix["aic_linear"], r_fix["aic_step"])
        print(f"  {label}:")
        print(f"    ORIG  mono-cbp (err={np.median(fe_orig)*1e6:6.1f} ppm): best_fit={r_orig['best_fit']:3s} | dAIC={daic_o:+7.2f} | rmse_T={r_orig['rmse_transit']:.3f}")
        print(f"    FIXED corr_mad (err={np.median(fe_eff)*1e6:6.1f} ppm): best_fit={r_fix['best_fit']:3s} | dAIC={daic_f:+7.2f} | rmse_T={r_fix['rmse_transit']:.3f}")


if __name__ == "__main__":
    main()
