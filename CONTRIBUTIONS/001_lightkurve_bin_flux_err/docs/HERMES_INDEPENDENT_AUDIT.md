# Independent Verification Audit (Hermes)

**Date:** 2026-12-23
**Scope:** Independent verification of the `lightkurve==2.6.0` / `mono-cbp==0.1.9` `flux_err` binning findings, benchmark tables, statistical FPR limits, and published-work attribution.
**Auditor Role:** Hermes (Independent Verification Assistant, MAD AI Research Center).

*(This is a sanitized public English record of the independent audit conducted prior to release; internal file paths and non-public downstream pilot plans have been omitted.)*

## 1. Verification of `flux_err` Binning Mechanism

- **Confirmed:** In `lightkurve==2.6.0`, `LightCurve.bin()` aggregates `flux_err` via `rmse(x) = sqrt(sum(x^2) / N)` (literal RMS, without `1 / sqrt(N)` scaling), whereas earlier versions computed `sqrt(sum(x^2)) / N` (standard error of the mean).
- **Bug vs. Semantic Contract Mismatch:** The audit emphasizes that this is a semantic/interface-contract mismatch rather than a coding typo in isolation, because `LightCurve.bin()`'s docstring explicitly mentions "root-mean-square error". Regardless of terminology, passing an unscaled RMS into `mono-cbp`'s `ModelComparator` (`Delta AIC` proportional to `1 / sigma^2`) compresses `Delta(-2 ln L)` by `N_bin` (`3x`, `9x`, `15x`) while keeping AIC parameter penalties fixed, causing intermediate-SNR transits to lose to simpler models (`Sin`, `Step`, `Linear`).
- **Assessment of Proposed Fix:** Exact quadrature error propagation (`sigma_white = sqrt(sum(sigma_i^2)) / N`) combined with an empirical out-of-transit correlated-noise floor (`sigma_eff = max(sigma_white, 1.4826 * MAD_OOT)`) is mathematically sound and consistent with Pont, Zucker & Queloz (2006). Rejecting pure `sigma / sqrt(N)` without a red-noise floor is supported by measured `beta_30m = 1.2-1.6` (and `12.9` on active TIC 172900988).

## 2. Independent Reproduction of Benchmark Tables

- Reproduced directly from raw JSON and CSV artifacts:
  - Overall `T/AT` recall increases from `24/45` (`53.3%`) under `orig_v019` to `29/45` (`64.4%`, `+11.1 pp`) under `corr_beta_mad` at `0/45` observed null false positives.
  - Clean `T` classification rate (`rmse_transit <= 1.2`): `orig_v019` `48.9%`, `naive_white` `17.8%`, `corr_beta_mad` `57.8%`. The collapse of `naive_white` to `17.8%` provides decisive evidence in favor of the empirical MAD floor.
  - Gains concentrate in 200-s FFI (`+7.7 pp`) and 2-min SPOC (`+16.7 pp`), consistent with `sqrt(N_bin)` scaling.

## 3. Critical Statistical Caveats Flagged by Audit

1. **False Positive Rate Upper Bound:** Observing `0/45` false positives on inverted null controls does **not** prove `FPR = 0%`. By the statistical rule of three, the 95% upper confidence bound is `3 / 45` (`~6.7%`).
2. **Operational Systematics:** In the TOI-1338 end-to-end self-test, one real spacecraft/quality artifact in Sector 6 (`1471.55 BTJD`, adjacent to `QUALITY = 32/128` flags) passed automated photometric gates (`dAIC = -55.7`), demonstrating that operational FPR is strictly greater than zero and that `QUALITY`/momentum-dump and TPF-centroid vetting remain mandatory.
3. **Completeness Tradeoff on Long Transits:** In the same TOI-1338 self-test, all 3 known transits (`S03`, `S06`, `S10`) were classified as `T`, while the 12.5-hour `S10` transit (`dAIC = -5.77`) narrowly missed a strict `-6.0` gate (honestly recorded as `passes_all_gates = False`).

## 4. Published-Work Attribution Check

- Actual runtime dependency versions used during the original Davies et al. (`arXiv:2604.09435`) search cannot be verified from the paper alone. Subsequent commit-date auditing confirmed `arXiv:2604.09435` was submitted on `2026-04-10`, six days before `lightkurve==2.6.0` was released on PyPI (`2026-04-16`). Accordingly, this publication package restricts its claim to verifiable current installations (`mono-cbp==0.1.9` + `lightkurve==2.6.0`) and does not assert that earlier published searches were degraded.

## 5. Audit Verdict

- **Verified (GO for technical publication / research-only methodology):** Code citations, MRE, regression tests, matched-FPR benchmark tables, and SHA-256 checksums match disk artifacts. All caveats above are retained transparently in `LIMITATIONS.md`.
