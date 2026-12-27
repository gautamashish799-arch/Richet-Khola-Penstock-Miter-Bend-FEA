# Richet Khola penstock — numerical evidence consolidation

## Scope and provenance
This archive consolidates the user's original uploaded results without modifying their numerical values. New simulations were not executed during consolidation. Existing comparison figures are preserved for reference, not certified as final publication figures. The original supplementary Python source identifies scikit-fem, not CalculiX, as the computational implementation. The original archive contains additional studies outside the current 6, 10 and 12 mm scope; these are retained as provenance only.

## Findings supported by supplied CSVs
- Current matched study: 24 combinations of 6, 10 and 12 mm and 8 angles (2, 4.46, 6, 8, 9.84, 12, 15 and 19 degrees). Fine-mesh results use the original scaled pressure loading with thrust.
- Original 0.643 coefficient versus fine-mesh intrados: mean absolute percentage error 1.149%, maximum absolute error 2.943%, 8/24 underpredictions. Modified 0.70: 3.285%, 7.510%, 2/24 underpredictions.
- Against fine-mesh peak hoop stress: original coefficient MAPE 0.942%, 24/24 underpredictions; modified coefficient MAPE 1.522%, 2/24 underpredictions. Stress location and definition matter.
- For 6 mm / 19 degrees at actual bore pressure with thrust, the axial-refined and through-thickness-refined peak hoop stresses are 453.221 and 441.708 MPa; intrados stresses 449.389 and 433.166 MPa. The changes (2.54% and 3.61%, relative to axial-refined) preclude a blanket mesh-convergence claim. Latest peak mid-wall von Mises stress is 394.940 MPa.
- Length sensitivity (2 m to 3 m leg, fine mesh): peak hoop stress with thrust decreases from 438.455 to 436.574 MPa; without thrust it increases from 976.976 to 1363.506 MPa. The no-thrust configuration introduces a guide reaction and cannot represent a freely expanding closed-end pipe.
- Surface traction RMS discrepancies concentrate near the sharp joint: first 0–2 mm interval approximately 25.035 MPa (inner) and 24.436 MPa (outer); 2–5 mm interval approximately 2.005 and 2.385 MPa. This is not proof of a mathematical singularity.
- Offset hoop membrane stresses at 5 and 750 mm: 431.347 and 214.404 MPa. Offset paths are not equivalent to the theoretical stress exactly at the miter. The local nodal stress recovery has unresolved uncertainties.

## Manuscript decisions
1. Use 24 matched cases, not 48 validated simulations. The 48-case analytical file remains an original input.
2. Name the actual Python/scikit-fem method for these results. Do not represent these as CalculiX or independently verified ANSYS results.
3. Retain 0.643 as the baseline and 0.70 as a sensitivity comparison; neither universal conservatism nor a code change has been established.
4. Report the mesh sensitivity, pressure scaling and traction discrepancy explicitly; distinguish peak mid-wall hoop, exact intrados hoop, membrane and bending stress.
5. Material grade and yield strength remain unconfirmed from certificates. If the provisional yield strength is 300 MPa, the latest peak mid-wall elastic von Mises stress exceeds it by 31.65%. No post-yield or safety conclusion is supported.
6. Do not represent the uniform 2.6 MPa reference load as verified site-specific operating or design pressure. Verify bend geometry, local pressures, materials, support details and actual installed thicknesses from project records.
7. Before submission, audit the manuscript against these data, preserve the Colab notebook and solver execution logs, and seek independent numerical verification where appropriate. No new simulation is necessary for drafting the results and limitations sections.

## Directory guide
- data/: readable CSV copies of supplied results.
- figures_existing/: uploaded comparison plots (not revised).
- original_model_source/: original source scripts copied from the nested supplementary archive.
- original_uploads/: original files unchanged, including the complete supplementary archive.
- audit/: CSV structural inventory and SHA-256 manifest. Checksums verify file preservation, not scientific validity.
