# Third-Party Licenses

This repository (`egorcagood/MAD-AI-RESEARCH`) contains original analysis scripts, regression tests, documentation, benchmark outputs, and a unified diff patch released under the **MIT License** (see `LICENSE`).

No source code from GPL-licensed packages is copied or redistributed in this repository. External scientific Python packages are referenced solely as runtime dependencies in `requirements.txt` and installed separately from PyPI by the user.

| Package | Reference Version | License | Role in This Investigation |
|---|---:|---|---|
| `lightkurve` | `2.6.0` | MIT | Subject of `LightCurve.bin()` `flux_err` analysis |
| `mono-cbp` | `0.1.9` | GPL-3.0 | Downstream single-transit pipeline evaluated via public API |
| `batman-package` | `2.5.3` | GPL-3.0 | Limb-darkened transit model used for synthetic injections and `mono-cbp` |
| `astropy` | `7.2.4` | BSD-3-Clause | Time series and FITS I/O |
| `numpy` | `1.26.4` | BSD-3-Clause | Numerical array operations |
| `scipy` | `1.12.0` | BSD-3-Clause | Scientific optimization |
| `pandas` | `2.3.3` | BSD-3-Clause | Tabular binning and CSV handling |
| `lmfit` | `1.3.4` | BSD-3-Clause | Nonlinear least-squares fitting inside `mono-cbp` |
| `wotan` | `2.1.2` | MIT | Biweight detrending for control benchmarks |
| `matplotlib` | `3.11.2` | PSF | Comparative figure generation |
| `setuptools` | `84.2.1` | MIT | Required by `batman-package` on Python 3.12 (`distutils` shim) |

Note on GPL-3.0 runtime dependencies: Users who combine or distribute derivative works incorporating `mono-cbp` or `batman-package` source code must comply with the GNU General Public License v3.0. This repository distributes only original MIT-licensed scripts, tests, benchmark tables, and documentation.
