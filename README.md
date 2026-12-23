# MAD AI Research Center

## About MAD AI Research Center

MAD AI Research Center is an independent research initiative founded and directed by Egor Madyar (`@egorcagood`). Our work focuses on analyzing public astronomical archives (such as TESS and Kepler), testing the reproducibility and statistical behavior of open-source exoplanet search pipelines, and exploring systematic blind spots in transit detection using AI-assisted workflows under human oversight.

We publish self-contained technical notes, minimal reproducible examples, regression tests, and control benchmarks whenever our verification work uncovers behavior that may be useful to scientific software maintainers or the broader research community.

## Scientific Contribution 001: Photometric Error Propagation in `lightkurve==2.6.0` (`LightCurve.bin()`) and Downstream Effect on `mono-cbp==0.1.9`

**Directory:** [`CONTRIBUTIONS/001_lightkurve_bin_flux_err/`](CONTRIBUTIONS/001_lightkurve_bin_flux_err/)

### Summary

In `lightkurve` releases from `v1.11.3` (2020-10-07) through `v2.5.1` (2025-05-20), `LightCurve.bin()` propagated `flux_err` using `np.sqrt(np.nansum(x**2)) / len(...)`, which reduces uniform uncertainties by `1 / sqrt(N)` for a bin of `N` cadences (matching Gaussian standard error propagation for the arithmetic mean, aside from counting `NaN` values in `len()`).

In `lightkurve==2.6.0` (released 2026-04-16 via PR #1499, commit `79f804a56772505d5b4ab7fb36d7a00e96e2d2b1`), the `NaN`-counting fix and `reduceat` speedup moved the sample count `N` inside the square root (`np.sqrt(np.nansum(x**2) / np.nansum(np.isfinite(x)))`). This computes the literal root-mean-square (RMS) of the input uncertainties, matching the literal wording of the `LightCurve.bin()` docstring ("report the root-mean-square error"), rather than the propagated uncertainty of the binned mean (`sigma_0 / sqrt(N)`).

As a consequence, `lc.bin().flux_err` in `lightkurve==2.6.0` no longer decreases with bin size `N`. For fast-cadence TESS photometry binned to 30 minutes, `flux_err` is larger than the white-noise standard error of the mean by:

- `1.73x` for 10-minute FFI data (`N = 3`)
- `3.00x` for 200-second FFI data (`N = 9`)
- `3.87x` for 2-minute SPOC data (`N = 15`)

Downstream pipelines that pass `lc.bin().flux_err` directly into likelihood, chi-squared, or AIC/BIC model comparison, such as `mono-cbp==0.1.9` (`bin_to_long_cadence` in `mono_cbp/utils/data.py:226` and `ModelComparator` in `mono_cbp/model_comparison/comparator.py:138-160`), experience an `N`-fold compression of `Delta(-2 ln L)` while AIC complexity penalties remain fixed.

At the same time, our benchmarks on real TESS eclipsing-binary light curves show that pure white-noise propagation (`sigma_0 / sqrt(N)` alone, as in `lightkurve <= 2.5.1`) underestimates correlated ("red") noise (`beta > 1`, Pont et al. 2006), causing clean transit classifications (`rmse_transit <= 1.2`) to drop to `17.8%`. Combining exact quadrature binning with an empirical out-of-transit scatter floor (`sigma_eff = max(sigma_white, 1.4826 * MAD_OOT)`) restores both recall and reduced-chi-squared calibration.

This package documents the version history, provides a zero-download minimal reproducible example, a five-test regression suite, a proposed two-line patch for `lightkurve`, real-data control experiments, a blind synthetic injection benchmark, an independent verification audit, and explicit limitations. We do not claim priority or an astronomical discovery, and we do not assert that previously published papers were affected without confirmation of the dependency versions used in their analyses.

### Key Results at a Glance

![Error propagation across cadences](CONTRIBUTIONS/001_lightkurve_bin_flux_err/figures/fig1_error_propagation_cadences.png)

![Matched-FPR blind injection benchmark](CONTRIBUTIONS/001_lightkurve_bin_flux_err/figures/fig2_matched_fpr_benchmark.png)

| Method (`N = 45` injected + `45` inverted null windows) | Overall TPR (`T` or `AT`) | Observed Null FPR | Clean `T` (`rmse <= 1.2`) | 200-s FFI TPR (`FPR=0%`) | 2-min SPOC TPR (`FPR=0%`) |
|---|---:|---:|---:|---:|---:|
| `orig` (`mono-cbp 0.1.9` + `lightkurve 2.6.0`) | 53.3% (24/45) | 0.0% (0/45) | 48.9% (22/45) | 61.5% | 33.3% |
| `naive_white` (`sigma / sqrt(N)` only) | 64.4% (29/45) | 0.0% (0/45) | 17.8% (8/45) | 69.2% | 50.0% |
| `corr_beta_mad` (quadrature SEM + OOT MAD floor) | 64.4% (29/45) | 0.0% (0/45) | 57.8% (26/45) | 69.2% | 50.0% |

Note: An observed `0/45` false-positive rate corresponds to a 95% upper bound of `~6.7%` by the rule of three (`3 / 45`), not proof of zero false positives. See `docs/LIMITATIONS.md`.

### Quick Reproduction

```bash
python -m venv .venv
# Activate virtual environment, then install pinned dependencies:
pip install -r requirements.txt

# 1. Run Minimal Reproducible Example (no downloads, < 5 seconds)
python CONTRIBUTIONS/001_lightkurve_bin_flux_err/mre_flux_err_binning.py

# 2. Run all 5 regression tests (< 1 second)
python -m unittest discover -s CONTRIBUTIONS/001_lightkurve_bin_flux_err/tests -v
```

### Package Contents

- `AUTHORS.md` - Human authorship and transparent disclosure of AI assistant roles.
- `CITATION.cff` - Standard citation metadata.
- `LICENSE` and `THIRD_PARTY_LICENSES.md` - MIT license for this repository and license inventory of runtime dependencies.
- `requirements.txt` - Exact pinned dependency versions (`Python 3.12.10`, `lightkurve==2.6.0`, `mono-cbp==0.1.9`).
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/mre_flux_err_binning.py` - Standalone minimal reproducible example.
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/binning_fix.py` - Standalone reference implementation (quadrature SEM + OOT MAD floor).
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/tests/test_flux_err_binning.py` - Five regression tests.
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/patches/lightkurve_pr1499_flux_err_fix.patch` - Proposed unified diff for `lightkurve`.
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/data/` - Raw JSON and CSV benchmark outputs (`control_experiments_summary.json`, `blind_injection_benchmark.csv`).
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/figures/` - Comparative figures (`fig1`, `fig2`, `fig3`).
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/docs/` - Version history, benchmark report, independent audit, limitations, and upstream issue texts.
- `CONTRIBUTIONS/001_lightkurve_bin_flux_err/CHECKSUMS_SHA256.txt` - SHA-256 verification manifest.
