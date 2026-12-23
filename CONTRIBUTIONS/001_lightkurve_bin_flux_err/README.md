# Contribution 001: Lightkurve 2.6.0 `flux_err` Binning Analysis

This directory holds the complete reproducible package for Scientific Contribution 001 from MAD AI Research Center.

## Files

- `mre_flux_err_binning.py` - Zero-download minimal reproducible example for `lightkurve==2.6.0` and `mono-cbp==0.1.9`.
- `binning_fix.py` - Reference quadrature binning and correlated-noise floor functions.
- `tests/test_flux_err_binning.py` - Five unit and integration regression tests.
- `patches/lightkurve_pr1499_flux_err_fix.patch` - Proposed patch restoring mean-error propagation while retaining PR #1499's `reduceat` speedup and finite-only `NaN` counting.
- `data/control_experiments_summary.json` - Raw outputs of Experiments A (red-noise `beta`) and B (known circumbinary planets).
- `data/blind_injection_benchmark.csv` - Raw 270-row evaluation table for Experiment C (45 injected + 45 inverted null windows across 3 methods).
- `figures/` - Three comparative PNG plots generated from the benchmark data.
- `docs/LIGHTKURVE_VERSION_HISTORY.md` - Primary-source version history from `v1.11.3` to `v2.6.0`, docstring semantics analysis, and duplicate check.
- `docs/CONTROL_EXPERIMENTS_AND_BENCHMARK.md` - Quantitative summary of Experiments A, B, and C.
- `docs/HERMES_INDEPENDENT_AUDIT.md` - Independent verification audit.
- `docs/LIMITATIONS.md` - Explicit statistical, methodological, and attribution limitations.
- `docs/GITHUB_ISSUES_READY.md` - Upstream issue texts prepared for `lightkurve/lightkurve` and `bdrdavies/mono-cbp`.
- `CHECKSUMS_SHA256.txt` - File integrity hashes.
