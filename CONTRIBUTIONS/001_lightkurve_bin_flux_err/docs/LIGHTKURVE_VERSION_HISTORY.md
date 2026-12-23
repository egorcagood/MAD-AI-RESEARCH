# Lightkurve `LightCurve.bin()` and `flux_err` Version History

## 1. Primary-Source Source-Code Audit (`v1.11.3` through `v2.6.0`)

Each release tag of `lightkurve/lightkurve` was inspected directly from GitHub source files and PyPI release metadata.

| Lightkurve Version | PyPI Release Date (UTC) | Source Location | `flux_err` Binning Formula | Uniform Error Result (`N` pts/bin) |
|---|---|---|---|---|
| `v1.11.3` | 2020-10-07 | `lightkurve/lightcurve.py:989` | `np.sqrt(np.nansum(x**2)) / len(x)` | `sigma_0 / sqrt(N)` |
| `v2.0.0` | 2021-02-16 | `src/lightkurve/lightcurve.py:1300-1301` | `np.sqrt(np.nansum(x**2)) / len(np.atleast_1d(x))` | `sigma_0 / sqrt(N)` |
| `v2.0.11` | 2021-09-23 | `src/lightkurve/lightcurve.py:1418-1419` | `np.sqrt(np.nansum(x**2)) / len(np.atleast_1d(x))` | `sigma_0 / sqrt(N)` |
| `v2.4.0` | 2023-02-14 | `src/lightkurve/lightcurve.py:1571-1572` | `np.sqrt(np.nansum(x**2)) / len(np.atleast_1d(x))` | `sigma_0 / sqrt(N)` |
| `v2.5.0` | 2024-08-29 | `src/lightkurve/lightcurve.py:1577-1578` | `np.sqrt(np.nansum(x**2)) / len(np.atleast_1d(x))` | `sigma_0 / sqrt(N)` |
| `v2.5.1` | 2025-05-20 | `src/lightkurve/lightcurve.py:1603-1604` | `np.sqrt(np.nansum(x**2)) / len(np.atleast_1d(x))` | `sigma_0 / sqrt(N)` |
| `v2.6.0` | 2026-04-16 | `src/lightkurve/lightcurve.py:167-172, 175-196` | `np.sqrt(np.nansum(x**2) / np.nansum(np.isfinite(x)))` | `sigma_0` (no `1 / sqrt(N)` reduction) |

## 2. Origin of the Change: Issue #1493 and PR #1499

1. **Issue #1493 (opened 2025-05-15):** Reported that `len(x)` in the legacy denominator counted `np.nan` entries, making binned `flux_err` slightly too small when `NaN` values appeared inside a bin.
2. **PR #1499 (opened 2025-06-09, merged 2025-10-30, commit `79f804a56772505d5b4ab7fb36d7a00e96e2d2b1`, released in `v2.6.0` on 2026-04-16):**
   - Implemented vectorized `reduceat` helpers (`rmse_reduceat`, `nanstd_reduceat`) that improved TESS 2-minute binning speed from roughly 18 s to 0.1 s and fixed `NaN`/masked counting.
   - During PR review, the author noted that the existing helper was named `rmse_func` and asked whether `n` belonged inside the square root, noting that existing unit tests explicitly checked `sqrt(sum_of_squares) / n`.
   - Following reviewer discussion on 2025-10-21, `count` was moved inside `np.sqrt(...)` in both `rmse()` and `rmse_reduceat()`, and `tests/test_lightcurve.py` (`test_rmse`) was updated so `[nan, 3, 4]` expects `sqrt((3^2 + 4^2) / 2) = 3.5355` rather than `sqrt(3^2 + 4^2) / 2 = 2.5`.

## 3. Intended Semantics in Lightkurve Documentation

Both `v2.5.1` (`src/lightkurve/lightcurve.py:1454-1457`) and `v2.6.0` (`src/lightkurve/lightcurve.py:1570-1573`) carry the same docstring on `LightCurve.bin()`:

> "If the original light curve contains flux uncertainties (`flux_err`), the binned lightcurve will report the root-mean-square error. If no uncertainties are included, the binned curve will return the standard deviation of the data."

This creates a clear semantic ambiguity:
- Under a literal reading of "root-mean-square" applied to the input error array, `sqrt(mean(sigma_i^2))` matches the words of the docstring, but produces an unscaled value (`sigma_0`) that does not represent the uncertainty of the binned mean flux (`f_bar = mean(f_i)`).
- Under standard Gaussian error propagation for an arithmetic mean of `N` independent measurements, the uncertainty of the binned flux is `sqrt(sum(sigma_i^2)) / N = sigma_0 / sqrt(N)`, which is what Lightkurve computed for over five years (`v1.11.3` through `v2.5.1`) and what downstream likelihood/chi-squared tools assume.

For this reason, our upstream issue asks the Lightkurve maintainers to clarify the intended contract of `LightCurve.bin().flux_err` explicitly.

## 4. Duplicate Check Across Issues, PRs, and Discussions (Checked 2026-12-23)

- **`lightkurve/lightkurve` Issues and Pull Requests (open and closed):** Searched for `1499`, `rmse bin`, `flux_err bin sqrt`, and all issues/PRs created after `2025-05-01`. Only Issue #1493 and PR #1499 itself appeared; no subsequent issue or open PR addresses the `v2.6.0` change in `flux_err` scaling.
- **`lightkurve/lightkurve` GitHub Discussions (30 total discussions):** Searched for `flux_err` (0 matches), `rmse` (0 matches), `1499` (0 matches), and `bin` (3 unrelated threads from 2022-2024: #1187, #1252, #1431).
- **`bdrdavies/mono-cbp` Issues, PRs, and Discussions:** 0 open issues, 0 closed issues, 0 PRs, Discussions disabled.

## 5. Chronological Note on Downstream `mono-cbp`

- `mono-cbp` `v0.1.9` (released on PyPI 2026-06-12) specifies `"lightkurve>=2.0.0"` in `pyproject.toml` with no upper version pin. Standard installations since 2026-04-16 install `lightkurve==2.6.0` and encounter the changed `flux_err` scaling inside `mono_cbp/utils/data.py:226` (`bin_to_long_cadence`).
- The companion paper Davies et al. (`arXiv:2604.09435`) was submitted on `2026-04-10`, six days before `lightkurve==2.6.0` was uploaded to PyPI (`2026-04-16`). Without knowing the exact `lightkurve` commit or version used by those authors, we do not claim that their published April 2026 results were affected by PR #1499.
