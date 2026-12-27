# Computational archive checks — 27 December 2026

## Executed checks

The local test used the original uploaded consolidated and figure ZIPs. All 15 input CSVs and all six reference table CSVs had Git blob hashes matching the repository inventory. The executed verifier and figure generator also matched the GitHub blob hashes.

- `python verify_archive.py`: PASS; 24 matched cases, no duplicate keys, finite numerical values, shared fields, four MAPE/RMSPE/maximum/signed error statistics and underprediction counts.
- `python build_figures.py`: PASS; regenerated all eight figures in PNG and SVG (16 files) and six tables in a temporary directory, leaving the repository archive unchanged.
- All six regenerated tables matched their reference CSVs in numerical comparison (relative and absolute tolerance 1e-9).
- Rendered figure files were not compared pixel-for-pixel or independently visually audited in this run.

| Reference | Coefficient | MAPE (%) |
| --- | ---: | ---: |
| Intrados | 0.643 | 1.149225 |
| Intrados | 0.70 | 3.285055 |
| Peak hoop | 0.643 | 0.941772 |
| Peak hoop | 0.70 | 1.521622 |

## Local test environment

Python 3.13.5; NumPy 2.3.5; pandas 2.2.3; Matplotlib 3.10.8; SciPy 1.17.0.

scikit-fem was not installed locally and network access was unavailable. No fresh solver rerun or notebook execution was completed. The standalone solver remains untested in a fresh environment. These checks establish archive consistency and table regeneration, not independent physical validation or mesh convergence.
