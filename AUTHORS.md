# Authors and Contributions

Project: MAD AI Research Center
Repository: https://github.com/egorcagood/MAD-AI-RESEARCH
Contribution: Scientific Contribution 001 (Lightkurve 2.6.0 `flux_err` Binning Analysis)

## Human Author

- **Egor Madyar** (`@egorcagood`, Project Director, MAD AI Research Center)
  - Defined research objectives, scientific guardrails, and methodological acceptance criteria.
  - Directed the primary-source audit of Lightkurve version history, required proof before classifying behavior as a regression, mandated blind synthetic injections with matched false-positive-rate (FPR) evaluation, and reviewed all deliverables prior to public release.
  - Holds sole authorship responsibility and final editorial approval for this repository and associated upstream communications.

## AI System Assistance (Disclosed Transparently)

In accordance with transparent scientific software reporting practices, AI assistants were used as computational research and verification tools under human supervision:

- **Gemini (Exploratory Science Assistant)**
  - Performed source-code inspection of `lightkurve` (v1.11.3 through v2.6.0) and `mono-cbp` (v0.1.9), retrieved public MAST FITS control light curves of known circumbinary planets (TOI-1338 b, TIC 172900988 b, Kepler-16 b), executed the red-noise and synthetic injection benchmarks, drafted the minimal reproducible example, regression tests, patch, and technical documentation.
- **Hermes (Independent Verification Assistant)**
  - Conducted an independent audit of the error-propagation formulas, reproduced benchmark counts from raw JSON/CSV artifacts, verified file checksums, checked statistical FPR upper bounds (rule of three), and identified key methodological limitations included in `docs/HERMES_INDEPENDENT_AUDIT.md` and `docs/LIMITATIONS.md`.

All automated outputs, code snippets, tests, and quantitative results were executed locally and verified against primary sources (GitHub commits, PyPI release records, and public MAST FITS files) before publication.
