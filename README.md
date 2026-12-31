# Richet Khola Penstock Miter-Bend FEA

**Analytical and computational investigation of hoop-stress amplification in steel hydropower penstock miter bends, Richet Khola, Nepal.**

Research software and numerical evidence | proposed release v1.0.0 | preliminary, not independently validated.

## Manuscript development update — January 2027

**Stress at Small-Angle Miter Bends in a Steel Penstock: Finite-Element Case Study from Nepal**

Ashish Gautam (first and corresponding author) and Sandesh Acharya (co-author). Manuscript in preparation for submission; not peer reviewed, accepted or published.

The current manuscript extends the earlier Python archive through comparisons of analytical stress calculations, ANSYS Mechanical, CalculiX and scikit-fem, including axial end thrust, miter geometry, mesh sensitivity, anchor-block interaction and plastic limit pressure. Ashish leads the analytical and computational investigation and manuscript development; Sandesh performs ANSYS simulations and reviews calculations.

The numerical evidence and files described below refer to the existing 24-case archive, not the complete expanded manuscript. The expanded simulations have not been independently reproduced in this repository. The full manuscript, additional data and solver files are not released by this status update; author review and release permissions remain applicable. No DOI has been assigned to this manuscript or its expanded dataset.

## ANSYS screenshot evidence — December 2026

Selected ANSYS Mechanical 2024 R1 screenshots supplied by co-author Sandesh Acharya on 28–31 December 2026 document shell-model stress outputs and steel–concrete contact modelling. Values below are transcribed from screenshots, not independently reproduced solver results.

| Case and stress output | Minimum (MPa) | Maximum (MPa) | Average (MPa) |
| --- | ---: | ---: | ---: |
| 6 mm, 19° parametric bend — mid-surface hoop | 6.3201 | 440.10 | 217.77 |
| 6 mm, 19° parametric bend — mid-surface axial | 98.868 | 128.55 | 107.82 |
| Site Bend 19 — mid-surface axial | 34.760 | 36.407 | 35.500 |
| Site Bend 19 — bottom-surface axial | 0.023748 | 69.467 | 35.023 |
| Site Bend 19 — shell result labelled mid-surface radial | -0.42914 | 0.066085 | 0.0073907 |

The 6 mm, 19° case is a parametric benchmark, distinct from site Bend 19 (9.84°, 18 mm as specified in the manuscript). The reported maximum hoop stress in this benchmark is 440.1 MPa in ANSYS, compared with manuscript-reported 447 MPa (scikit-fem) and 448 MPa (CalculiX). The difference relative to CalculiX is 1.76%; equivalent loading and stress definitions must be checked. This elastic hoop stress exceeds the stated 250 MPa yield strength and is not evidence of safe operation.

Additional screenshots show 25 mm pipe-face sizing, 4 mm local miter-face sizing, a bare-bend mesh with 127,037 nodes and 127,572 elements, and a separate anchor-block mesh with 426,153 nodes and 278,084 elements. A site Bend 19 mesh shows 89,152 nodes. The screenshots alone do not establish case-to-mesh correspondence or mesh convergence. The contact model shows overconstrained regions; geometry-update scoping and solver warnings require review. Shell radial stress is not equivalent to through-thickness solid stress. An image showing 8% solver progress does not establish completion.

The original screenshots remain with the research team; this update records their observed outputs without releasing source images or solver project files. These are preliminary manuscript-supporting observations, not a new validated archive or design approval.

## Scope

| Parameter | Value |
| --- | --- |
| Internal diameter | 1,000 mm |
| Wall thickness | 6, 10, 12 mm |
| Deflection angle (total) | 2, 4.46, 6, 8, 9.84, 12, 15, 19 degrees |
| Reference pressure | 2.6 MPa |
| Primary study | 24 matched bare-pipe cases |
| Solver | Python / scikit-fem, linear-elastic 3D solids |

The primary fine-mesh simulations use shell-equivalent scaled bore pressure and closed-end axial thrust. Selected refinement and loading studies use actual bore pressure. These are different loading conventions. The 48-row historical analytical input is not a set of 48 validated FE simulations. The reference pressure and geometry are study inputs, not certified site conditions.

## Evidence at a glance

| Numerical comparison | Original coefficient (rounded 0.643) | Alternative 0.70 |
| --- | ---: | ---: |
| Intrados MAPE | 1.149% | 3.285% |
| Intrados underpredictions | 8/24 | 2/24 |
| Peak hoop MAPE | 0.942% | 1.522% |
| Peak hoop underpredictions | 24/24 | 2/24 |

These values were independently recalculated from the archived comparison CSV during repository preparation, not from a new FE run. Neither coefficient is universally conservative. Peak recovered mid-wall stress, exact intrados stress and membrane stress are distinct quantities.

![Parametric stress and amplification](figures/Fig01_Parametric_Stress.png)

## Repository map

| Path | Purpose |
| --- | --- |
| [Research_Workflow.ipynb](Research_Workflow.ipynb) | Clean entry point for data checks and optional reruns |
| [run_primary_study.py](run_primary_study.py) | Standalone 24-case workflow adapted from the original notebook |
| [verify_archive.py](verify_archive.py) | Check primary case coverage, numerical consistency and error statistics |
| [original_model_source/](original_model_source/) | Preserved solver and legacy companion scripts; the contact-study scripts have a broader scope than this release |
| [Research_Journal_pipe_and_bends.ipynb](Research_Journal_pipe_and_bends.ipynb) | Original exploratory Colab record, with historical/out-of-scope experiments and saved outputs; not a clean Run All workflow |
| [data/](data/) | Original CSV numerical results |
| [figures/](figures/) and [tables/](tables/) | Eight figure sets (PNG/SVG) and six derived tables |
| [build_figures.py](build_figures.py) | Rebuilds plots and derived tables from archived CSVs |
| [Figure_Captions.md](Figure_Captions.md) | Provisional scientific captions |
| [README_Research_Audit.md](README_Research_Audit.md) and [audit/](audit/) | Historical consolidation notes and integrity inventory |
| [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) | Outstanding publication decisions |

## Run locally

From the repository root, with Python 3:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python verify_archive.py
```

To rebuild the figures and derived tables from the archived data (updates files in figures/ and tables/):

```bash
python build_figures.py
```

To rerun the 24 primary numerical cases and compare against the archive:

```bash
python run_primary_study.py
python verify_archive.py --rerun-dir generated
```

The standalone driver writes to a new generated/ directory, not the archived data/. A full solve can require substantial RAM and compute time. The numerical comparison is a regression check against archived results, not an independent physical validation. The original source documents scikit-fem 12.0.2; other package versions remain unpinned until a verified execution environment is recorded. The archive verifier and figure generator were executed successfully, and all six regenerated tables matched the archived tables numerically. See [TEST_REPORT.md](TEST_REPORT.md). The standalone FE solver and clean notebook have not yet been executed in a fresh environment.

## Scientific limitations

- Mesh sensitivity is investigated; full convergence has not been established. At 6 mm and 19 degrees with actual pressure and thrust, axial-to-thickness refinement changes peak hoop stress from 453.221 to 441.708 MPa, and intrados stress from 449.389 to 433.166 MPa.
- Local stress recovery, traction discrepancies and the idealized sharp-joint geometry limit interpretation.
- The no-thrust case retains guide restraints and is a boundary-condition diagnostic, not a verified open-ended installation.
- Material grade, yield strength, operating pressures and installed geometry require project-record confirmation. Linear-elastic outputs cannot establish post-yield behaviour, allowable stress compliance or structural safety.
- No independently validated ANSYS or CalculiX results are included in the primary study. ANSYS work is reserved for a later release.
- Not peer reviewed; not a design approval or substitute for qualified engineering assessment.

## Contributors and citation

Ashish Gautam and Sandesh Acharya are the research contributors; creator order, release attribution and publication permissions are to be confirmed by both authors before archiving. See [CITATION.cff](CITATION.cff) for proposed software citation metadata. A DOI will be added only after Zenodo registration. AI tools assisted code development, numerical analysis and documentation; the original source also contains its own AI provenance statement. Authors remain responsible for verification.

No new license is granted by this preparation branch. Confirm rights and select suitable software/data licenses before public archival release.
