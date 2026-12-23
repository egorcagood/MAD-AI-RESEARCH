# Prepared GitHub Issue Texts

These texts were submitted to `lightkurve/lightkurve` (Issue #1609: https://github.com/lightkurve/lightkurve/issues/1609) and `bdrdavies/mono-cbp` (Issue #1: https://github.com/bdrdavies/mono-cbp/issues/1) following human review by Egor Madyar.

---

## Issue 1: `lightkurve/lightkurve`

**Title:** `Possible regression in v2.6.0 (PR #1499): LightCurve.bin() flux_err no longer scales by 1/sqrt(N)`

**Body:**

Hello Lightkurve maintainers,

Thank you for the performance improvements and NaN-handling fixes in `LightCurve.bin()` introduced in PR #1499 (commit `79f804a56772505d5b4ab7fb36d7a00e96e2d2b1`, released in `v2.6.0`).

While testing TESS single-transit model comparison pipelines, we noticed a change in `LightCurve.bin().flux_err` between `v2.5.1` and `v2.6.0`, and we would appreciate confirmation on the intended semantics of `flux_err` after binning.

### Background and Version History

From `v1.11.3` (2020-10-07) through `v2.5.1` (2025-05-20), `LightCurve.bin()` aggregated `flux_err` with:

```python
np.sqrt(np.nansum(x ** 2)) / len(np.atleast_1d(x))
```

Aside from the `NaN`-counting bug fixed in #1493, dividing by `N` outside the square root propagates independent measurement errors for the arithmetic mean `f_bar = (1 / N) * sum(f_i)`:

```text
sigma_mean = sqrt(sum(sigma_i^2)) / N = sigma_0 / sqrt(N)   (for uniform sigma_i = sigma_0)
```

In `v2.6.0` (PR #1499), `count` was moved inside the square root in `src/lightkurve/lightcurve.py` (`rmse` lines 167-172 and `rmse_reduceat` lines 175-196):

```python
def rmse(x):
    if np.any(np.isfinite(x)):
        return np.sqrt(np.nansum(x**2) / np.nansum(np.isfinite(x)))
    else:
        return np.nan
```

This computes the literal root-mean-square of the input errors (`sigma_0` for uniform errors), so `lc.bin().flux_err` no longer decreases as `1 / sqrt(N)` with bin size `N`.

We recognize that the `LightCurve.bin()` docstring has long said "the binned lightcurve will report the root-mean-square error", which creates ambiguity between literal RMS of input uncertainties and propagated standard error of the binned mean.

### Minimal Reproducible Example

Environment: `Python 3.12.10`, `lightkurve==2.6.0`, `numpy==1.26.4`, `astropy==7.2.4`.

```python
import numpy as np
import astropy.units as u
import lightkurve as lk

rng = np.random.default_rng(42)
dt = 120.0 / 86400.0  # 2-min cadence (N = 15 points per 30-min bin)
t = np.arange(7200) * dt
sigma0 = 2000e-6
f = 1.0 + rng.normal(0.0, sigma0, size=len(t))
fe = np.full(len(t), sigma0)

lc = lk.LightCurve(time=t, flux=f, flux_err=fe)
lc_bin = lc.bin(time_bin_size=30.0 * u.minute)

print(f"lightkurve version      : {lk.__version__}")
print(f"Expected sigma/sqrt(15) : {sigma0 / np.sqrt(15) * 1e6:.1f} ppm")
print(f"Empirical std(binned)   : {np.nanstd(lc_bin.flux.value) * 1e6:.1f} ppm")
print(f"lc.bin().flux_err       : {np.nanmedian(lc_bin.flux_err.value) * 1e6:.1f} ppm")
```

**Observed output (`lightkurve==2.6.0`):**

```text
lightkurve version      : 2.6.0
Expected sigma/sqrt(15) : 516.4 ppm
Empirical std(binned)   : 513.1 ppm
lc.bin().flux_err       : 2000.0 ppm
```

**Expected output (under standard error propagation of the mean, as in `v1.11.3` through `v2.5.1`):**

```text
lc.bin().flux_err       : 516.4 ppm
```

Similarly, for the PR #1499 test vector `[np.nan, 3.0, 4.0]`, the propagated error of the mean `(f1 + f2) / 2` is `sqrt(3^2 + 4^2) / 2 = 2.5`, whereas `v2.6.0` returns `sqrt((3^2 + 4^2) / 2) = 3.5355`.

### Question and Proposed Patch

Could the maintainers confirm whether `LightCurve.bin().flux_err` is intended to represent the propagated uncertainty of the binned mean (`sqrt(sum(sigma_i^2)) / N`, matching `v1.11.3` through `v2.5.1`) or the unscaled RMS of input uncertainties (`sqrt(sum(sigma_i^2) / N)`)?

If mean-error propagation is intended, the fast `reduceat` implementation and finite-only `NaN` counting from PR #1499 can be kept intact by moving `/ count` back outside `np.sqrt(...)` in `rmse()` and `rmse_reduceat()`.

A full reproducible package (MRE, 5 regression tests, proposed patch, and real TESS benchmarks) is available at:
https://github.com/egorcagood/MAD-AI-RESEARCH

Disclosure: This investigation was led and reviewed by Egor Madyar (MAD AI Research Center) with computational analysis and verification assistance from AI tools.

---

## Issue 2: `bdrdavies/mono-cbp`

**Title:** `Downstream impact of lightkurve 2.6.0 LightCurve.bin() flux_err scaling on bin_to_long_cadence() and ModelComparator`

**Body:**

Hello Benjamin Davies and `mono-cbp` contributors,

Thank you for making `mono-cbp` publicly available. While benchmarking `mono-cbp==0.1.9` on known TESS circumbinary planets and synthetic injections, we encountered an upstream dependency change in `lightkurve==2.6.0` that affects `bin_to_long_cadence()` and downstream transit classification in `ModelComparator`.

### Summary of the Interaction

In `pyproject.toml`, `mono-cbp==0.1.9` declares `lightkurve>=2.0.0` with no upper version pin. On 2026-04-16, `lightkurve==2.6.0` was released with PR #1499, which changed `LightCurve.bin()` from computing the propagated error of the mean (`sqrt(sum(sigma_i^2)) / N`) to computing the unscaled RMS of input errors (`sqrt(sum(sigma_i^2) / N)`).

We have opened an upstream issue asking the Lightkurve maintainers to clarify this behavior: https://github.com/lightkurve/lightkurve/issues/1609.

Because `mono_cbp/utils/data.py:226` (`bin_to_long_cadence`, called from `data.py:301` and `transit_finding/finder.py:283-284`) uses `lc.bin(time_bin_size=30 * u.minute)`, fresh installations running `lightkurve==2.6.0` receive `flux_err` inflated by `sqrt(N_bin)` relative to the white-noise standard error of the mean:

- 10-min FFI to 30-min (`N = 3`): `1.73x` larger `flux_err` (`3x` compression in `Delta(-2 ln L)`)
- 200-s FFI to 30-min (`N = 9`): `3.00x` larger `flux_err` (`9x` compression in `Delta(-2 ln L)`)
- 2-min SPOC to 30-min (`N = 15`): `3.87x` larger `flux_err` (`15x` compression in `Delta(-2 ln L)`)

In `ModelComparator` (`mono_cbp/model_comparison/comparator.py:138-160`), this compresses the likelihood difference while AIC complexity penalties (`+6` vs `Sin`, `+8` vs `St`, `+10` vs `L`) stay constant, reducing transit preference and pushing `rmse_transit` down to roughly `0.25-0.38`.

Note: Because `arXiv:2604.09435` was submitted on 2026-04-10 (six days before `lightkurve==2.6.0` reached PyPI), we make no assumption about which `lightkurve` version was used for the published paper. This report concerns current `mono-cbp==0.1.9` installations using `lightkurve==2.6.0`.

### Reproducible Examples

Environment: `Python 3.12.10`, `mono-cbp==0.1.9`, `lightkurve==2.6.0`, `numpy==1.26.4`, `astropy==7.2.4`, `batman-package==2.5.3`, `lmfit==1.3.4`.

1. **Synthetic 200-s FFI transit** (`2200 ppm`, `7.5 h`, input `sigma_0 = 1750 ppm`, binned to 30 min):
   - `mono-cbp==0.1.9` + `lightkurve==2.6.0` (`err = 1750 ppm`): `best_fit = A`, `dAIC = -1.25`, `rmse_transit = 0.342`
   - Quadrature SEM + out-of-transit MAD floor (`err = 583 ppm`): `best_fit = T`, `dAIC = -58.04`, `rmse_transit = 1.011`
2. **Real TOI-1338 b Sector 65 (200-s TESS-SPOC FFI, `t = 3085.42 BTJD`, `3273 ppm`):**
   - `mono-cbp==0.1.9` + `lightkurve==2.6.0` (`err = 1724 ppm`): `T`, `dAIC = -4.0`, `rmse_transit = 0.32`
   - Quadrature SEM + OOT MAD floor (`err = 476 ppm`): `T`, `dAIC = -124.4`, `rmse_transit = 1.16`
3. **Blind synthetic injection benchmark** (`45` injected transits + `45` inverted null controls on real detached TESS eclipsing binaries, `0/45` observed null false positives across all methods):
   - `orig` (`lightkurve==2.6.0`): `53.3%` `T/AT` recall (`48.9%` clean `T` with `rmse <= 1.2`; `33.3%` on 2-min SPOC, `61.5%` on 200-s FFI).
   - Pure white-noise `sigma / sqrt(N)` (as in `lightkurve <= 2.5.1`): `64.4%` `T/AT` recall, but clean `T` drops to `17.8%` because correlated red noise (`beta > 1`) pushes `rmse_transit` above `1.2`.
   - Quadrature SEM + empirical OOT MAD floor (`max(sigma_white, 1.4826 * MAD_OOT)`): `64.4%` `T/AT` recall and `57.8%` clean `T` (`50.0%` on 2-min SPOC, `69.2%` on 200-s FFI).

### Suggested Mitigation

1. Compute the quadrature mean error directly in `bin_to_long_cadence()` (`sqrt(sum(sigma_i^2)) / N_finite`) instead of relying on `lc.bin().flux_err`, or temporarily constrain `lightkurve!=2.6.0` in `pyproject.toml` until upstream clarifies PR #1499.
2. Optionally apply an out-of-transit correlated-noise floor (`max(sigma_white, 1.4826 * MAD_OOT)`) before `ModelComparator` so `rmse_transit` stays calibrated near `1.0` when stellar or instrumental red noise (`beta > 1`) is present.

The full reproducible package (MRE, 5 regression tests, raw benchmark CSV/JSON, and comparative plots) is published at:
https://github.com/egorcagood/MAD-AI-RESEARCH

Disclosure: This investigation was led and reviewed by Egor Madyar (MAD AI Research Center) with computational analysis and verification assistance from AI tools.
