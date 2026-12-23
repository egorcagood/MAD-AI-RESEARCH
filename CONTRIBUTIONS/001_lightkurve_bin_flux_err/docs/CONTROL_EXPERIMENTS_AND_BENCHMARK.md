# Control Experiments and Blind Synthetic Injection Benchmark

Raw auditable outputs are stored in `../data/control_experiments_summary.json` and `../data/blind_injection_benchmark.csv`.

## 1. Experiment A: Correlated ("Red") Noise Propagation (Pont et al. 2006)

On detrended out-of-eclipse segments of public MAST TESS FITS light curves (`wotan` biweight, 1.5 d window), we compared the 30-min binned `lightkurve==2.6.0` formal error (`sigma_lk`), exact white-noise quadrature error (`sigma_white`), and empirical 30-min out-of-transit scatter (`sigma_emp = 1.4826 * MAD`), along with correlated-noise factors `beta_30m` and `beta_3h`.

| Dataset (Public MAST FITS) | Cadence | `N_bin` | `sigma_raw` (ppm) | `sigma_lk` 2.6.0 (ppm) | `sigma_white` (ppm) | `sigma_emp,30m` (ppm) | `sigma_lk / sigma_emp` | `beta_30m` | `beta_3h` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| TOI-1338 S06 (2-min SPOC) | 2.0 min | 15 | 2193 | 2193 | 566 | 880 | 2.49x | 1.55 | 1.62 |
| TOI-1338 S34 (10-min TESS-SPOC) | 10.0 min | 3 | 967 | 967 | 558 | 747 | 1.29x | 1.34 | 1.56 |
| TOI-1338 S65 (200-s TESS-SPOC) | 3.3 min | 9 | 1726 | 1726 | 575 | 937 | 1.84x | 1.63 | 1.23 |
| Kepler-16 S14 (2-min SPOC) | 2.0 min | 15 | 1818 | 1818 | 473 | 566 | 3.21x | 1.20 | 1.43 |
| TIC 172900988 S21 (30-min TESS-SPOC) | 30.0 min | 1 | 380 | 380 | 380 | 4908 | 0.08x | 12.90 | 1.68 |

Takeaway: `lightkurve==2.6.0` overestimates binned errors by `1.29x` to `3.21x` on fast cadences, whereas pure white-noise propagation (`sigma_white`) underestimates real scatter by `beta_30m = 1.20` to `1.63` (and far more on active unbinned 30-min stars). Using `sigma_eff = max(sigma_white, 1.4826 * MAD_OOT)` addresses both failure modes.

## 2. Experiment B: Reproduction on Known Circumbinary Planets

All targets below are previously published, confirmed circumbinary planets used strictly as control benchmarks (not new discoveries).

![Real multi-CBP comparison and 200-s MRE](../figures/fig3_multi_cbp_and_mre_comparison.png)

### TOI-1338 b (10-min and 200-s TESS-SPOC FFI)

| Sector (Cadence) | `t0` (BTJD) | Depth (ppm) | Dur (h) | `orig` (`lightkurve 2.6.0`) | `corr_beta_mad` (fixed) |
|---|---:|---:|---:|---|---|
| S27 (10 min) | 2049.9857 | 1971 | 8.5 | `err=995`: `T`, `dAIC=-9.7`, `rmse=0.61` | `err=607`: `T`, `dAIC=-36.1`, `rmse=1.01` |
| S34 (10 min) | 2238.2092 | 2420 | 10.0 | `err=966`: `T`, `dAIC=-13.3`, `rmse=0.51` | `err=487`: `T`, `dAIC=-70.0`, `rmse=1.02` |
| S37 (10 min) | 2331.0140 | 2850 | 7.5 | `err=998`: `T`, `dAIC=-19.6`, `rmse=0.63` | `err=550`: `T`, `dAIC=-78.1`, `rmse=1.14` |
| S65 (200 s) | 3085.4184 | 3273 | 12.0 | `err=1724`: `T`, `dAIC=-4.0`, `rmse=0.32` | `err=476`: `T`, `dAIC=-124.4`, `rmse=1.16` |

### TIC 172900988 b (S21, 30-min TESS-SPOC)

- Real transit at `1883.9226 BTJD` (`18473 ppm`): `orig` (`err=380`) gave `AT`, `rmse=9.50`; `corr_beta_mad` (`err=4055`) gave clean `T`, `dAIC=-5.8`, `rmse=0.89`.
- Systematic dip at `1897.3809 BTJD` (`12584 ppm`): `orig` flagged it as `AT` (`dAIC=-814.0`, `rmse=18.07`); `corr_beta_mad` (`err=7199`) rejected it as `Sin` (`dAIC=+3.7`, `rmse=0.95`).

### Kepler-16 b (2-min TESS SPOC, S14-S53)

- Across all 7 detected transit events, `orig` produced depressed `rmse_transit = 0.25-0.38`, while `corr_beta_mad` restored `rmse_transit = 0.91-1.17`.
- On S53 (`t = 2750.7372`, `2355 ppm`, `9.0 h`), inflated `flux_err = 1953 ppm` lowered raw `SNR` to `4.96` (below `mono-cbp`'s default `min_snr = 5.0`), while `dAIC` moved from `-282.9` to `-4074.7`.

## 3. Experiment C: Blind Synthetic Injections and Matched-FPR Comparison

Using 6 real detached eclipsing-binary FITS light curves (3 two-minute SPOC, 2 two-hundred-second FFI, 1 ten-minute FFI), eclipses were masked and binned to 30 minutes. Forty-five clean windows received synthetic limb-darkened `batman` transits (`800-3000 ppm`, `4.0-11.0 h`), paired with 45 inverted null controls (`2.0 - flux_base`) preserving identical correlated noise (`90` windows x `3` methods = `270` `ModelComparator` runs).

### Overall Matched-FPR Summary

| Method | Default `T/AT` TPR | Observed Null FPR | Clean `T` (`rmse <= 1.2`) | Matched `FPR=0%` TPR (`dAIC <= -2.0`) |
|---|---:|---:|---:|---:|
| `orig_v019` (`lightkurve 2.6.0`) | 53.3% (24/45) | 0.0% (0/45) | 48.9% (22/45) | 53.3% |
| `naive_white` (`sigma / sqrt(N)` only) | 64.4% (29/45) | 0.0% (0/45) | 17.8% (8/45) | 64.4% |
| `corr_beta_mad` (SEM + OOT MAD floor) | 64.4% (29/45) | 0.0% (0/45) | 57.8% (26/45) | 64.4% |

### Cadence-Stratified Recovery (Matched Observed `FPR = 0%`)

| Cadence | Windows (Inj + Null) | `orig_v019` TPR | `corr_beta_mad` TPR | Gain |
|---|---:|---:|---:|---:|
| 10-min FFI (`N=3`) | 8 + 8 | 100.0% | 100.0% | 0.0 pp |
| 200-s FFI (`N=9`) | 13 + 13 | 61.5% | 69.2% | +7.7 pp |
| 2-min SPOC (`N=15`) | 24 + 24 | 33.3% | 50.0% | +16.7 pp (+50% rel) |

### Depth-Stratified Recovery (`best_fit` in `T/AT`, Observed `FPR = 0%`)

| Depth (ppm) | `n` | `orig_v019` | `naive_white` | `corr_beta_mad` |
|---:|---:|---:|---:|---:|
| 800 | 7 | 28.6% | 28.6% | 28.6% |
| 1200 | 11 | 45.5% | 45.5% | 45.5% |
| 1600 | 10 | 60.0% | 80.0% | 80.0% |
| 2200 | 11 | 63.6% | 81.8% | 81.8% |
| 3000 | 6 | 66.7% | 83.3% | 83.3% |
