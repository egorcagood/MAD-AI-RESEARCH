# Scope and Limitations

1. **Semantic Ambiguity in `LightCurve.bin()`:**
   The `LightCurve.bin()` docstring has historically stated that `flux_err` reports the "root-mean-square error". While Lightkurve `v1.11.3` through `v2.5.1` implemented standard error propagation of the mean (`sqrt(sum(sigma_i^2)) / N`), `v2.6.0` (PR #1499) changed the implementation to literal RMS (`sqrt(sum(sigma_i^2) / N)`). Only the Lightkurve maintainers can decide whether to restore mean-error propagation or keep literal RMS and clarify the API contract in documentation.

2. **No Unverified Attribution to Previously Published Surveys:**
   `arXiv:2604.09435` (Davies et al.) was submitted on 2026-04-10, six days prior to the PyPI release of `lightkurve==2.6.0` (2026-04-16). We do not know whether the authors used `lightkurve <= 2.5.1` or a pre-release `main` checkout, and we make no claim that their published catalog was degraded by PR #1499. Our findings apply strictly to environments running `lightkurve==2.6.0` (including standard `pip install mono-cbp` installations since 2026-04-16) and to the correlated-noise calibration behavior quantified in our benchmarks.

3. **Benchmark Sample Size and FPR Upper Bound:**
   Experiment C evaluated 45 injected transit windows and 45 paired inverted null controls across 6 real TESS eclipsing-binary FITS light curves (`270` `ModelComparator` evaluations). Observing `0/45` false positives yields a 95% upper confidence bound of `~6.7%` (rule of three, `3 / 45`), not proof of zero false positives.

4. **Non-Gaussian Instrumental Artifacts:**
   Photometric error calibration alone cannot reject instrumental ramps, reaction-wheel momentum dumps (`QUALITY` bits 32/128/512), scattered light, or background eclipsing binaries. For example, in our TOI-1338 control self-test, a Sector 6 systematic dip at `1471.55 BTJD` near `QUALITY=32/128` flags still achieved `dAIC = -55.7`. Full TPF centroid, quality-flag proximity, and external catalog vetting remain essential for any real planet search.

5. **Out-of-Transit MAD Floor Assumptions:**
   Estimating `sigma_eff = max(sigma_white, 1.4826 * MAD_OOT)` captures 30-minute bin-to-bin correlated scatter well, but very long-duration transits (`>= 10-12 h`) inside short snippets (`+/- 0.8 d`) can still have limited out-of-transit baseline and reduced `Delta AIC` contrast against a sinusoid, as seen in our TOI-1338 Sector 10 control (`12.5 h`, `dAIC = -5.77`).

6. **No Claim of Discovery or Priority:**
   All real TESS targets analyzed in this package (TOI-1338 b, TIC 172900988 b, Kepler-16 b) are previously published, confirmed exoplanets used exclusively as control benchmarks. No new exoplanet discovery or priority claim is made.
