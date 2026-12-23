"""
Standalone reference implementation for photometric error propagation under
time-series binning with an optional correlated ("red") noise empirical floor.

License: MIT (MAD AI Research Center, 2026)
"""

import numpy as np
import pandas as pd


def propagate_mean_error(errors):
    """
    Propagate independent measurement uncertainties for an arithmetic mean.

    For finite uncertainties sigma_1, ..., sigma_N inside a bin, the standard
    error of the mean f_bar = (1/N) * sum(f_i) is:

        sigma_mean = sqrt(sum(sigma_i^2)) / N

    NaN and non-finite entries are excluded from both the sum and the count N.
    """
    arr = np.asarray(errors, dtype=np.float64)
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        return np.nan
    return float(np.sqrt(np.sum(finite ** 2)) / finite.size)


def proper_bin_lightcurve(t, f, fe, bin_minutes=30.0):
    """
    Bin a fast-cadence light curve to `bin_minutes` using exact quadrature
    uncertainty propagation for the arithmetic mean.

    Parameters
    ----------
    t : array-like
        Observation timestamps in days.
    f : array-like
        Normalized flux values.
    fe : array-like
        Per-cadence formal flux uncertainties.
    bin_minutes : float, optional
        Target bin width in minutes (default: 30.0).

    Returns
    -------
    tb, fb, fe_white : np.ndarray
        Binned timestamps, fluxes, and white-noise propagated uncertainties.
    n_median : float
        Median number of finite cadences per bin.
    """
    t = np.asarray(t, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    fe = np.asarray(fe, dtype=np.float64)

    order = np.argsort(t)
    t, f, fe = t[order], f[order], fe[order]
    cad_min = float(np.nanmedian(np.diff(t))) * 1440.0
    if cad_min >= bin_minutes * 0.85:
        return t, f, fe, 1.0

    dt_bin = bin_minutes / 1440.0
    bidx = np.floor((t - t[0]) / dt_bin).astype(int)
    df = pd.DataFrame({"b": bidx, "t": t, "f": f, "fe": fe})
    grouped = df.groupby("b").agg(
        t=("t", "mean"),
        f=("f", "mean"),
        fe_white=("fe", propagate_mean_error),
        n=("f", lambda x: int(np.sum(np.isfinite(x)))),
    ).reset_index(drop=True)

    return (
        grouped["t"].to_numpy(dtype=np.float64),
        grouped["f"].to_numpy(dtype=np.float64),
        grouped["fe_white"].to_numpy(dtype=np.float64),
        float(np.nanmedian(grouped["n"])),
    )


def apply_correlated_noise_floor(t, f, fe_white, event_time, event_width):
    """
    Apply a conservative out-of-transit empirical scatter floor to account for
    correlated ("red") noise (Pont, Zucker & Queloz 2006):

        sigma_eff = max(sigma_white, 1.4826 * MAD(flux_OOT))
    """
    t = np.asarray(t, dtype=np.float64)
    f = np.asarray(f, dtype=np.float64)
    fe_white = np.asarray(fe_white, dtype=np.float64)

    oot = np.abs(t - event_time) > max(0.35, 0.75 * float(event_width))
    if np.sum(oot) >= 5:
        med = float(np.nanmedian(f[oot]))
        emp_oot = 1.4826 * float(np.nanmedian(np.abs(f[oot] - med)))
    else:
        emp_oot = float(np.nanmedian(fe_white))
    return np.maximum(fe_white, emp_oot), emp_oot
