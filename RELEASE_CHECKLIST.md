# Release preparation — proposed v1.0.0

## Evidence checked during repository review

- [x] Primary FEA and comparison CSVs each have 24 unique expected thickness/angle combinations.
- [x] Shared FEA fields agree to numerical rounding (largest absolute difference approximately 5.7e-14).
- [x] Recomputed four MAPE and underprediction counts agree with archived Table02.
- [x] Original notebook and original model files retained for provenance.
- [x] Primary study explicitly distinguished from 48-row analytical input, ANSYS and broader concrete-contact research.
- [x] No Japan/karaoke text found in the inspected research notebook; no unrelated repository modified.

## Before creating a Zenodo-linked GitHub release

- [ ] Review the preparation changes and confirm all creators, order, contributions, affiliations/ORCIDs if applicable, and approval.
- [ ] Confirm project data, source code and figures may be redistributed; choose code and data licenses with rights holders. Do not infer consent from public visibility.
- [ ] Execute the clean workflow in a fresh environment. Record Python and all package versions; pin verified dependency versions. Run the full primary solver if claiming rerun reproducibility.
- [ ] Check remaining sensitivity workflows against the exploratory notebook; these are preserved, not all converted to standalone rerun scripts.
- [x] Run the archive verifier and figure generator; six regenerated tables match archived numerical values (see TEST_REPORT.md).
- [ ] Visually audit regenerated figures and execute the clean notebook.
- [ ] Review the historical SHA-256 manifest: it references the earlier consolidated package, including original_uploads/ which is not present here. Do not describe it as a verified manifest of the current repository.
- [ ] Confirm Zenodo metadata and license, connect this repository (not the previous optimisation repository), and create release v1.0.0 only after approval.
- [ ] Record the issued version DOI in future documentation.

No new solver run, journal peer review, ANSYS validation or release publication was performed during this preparation.
