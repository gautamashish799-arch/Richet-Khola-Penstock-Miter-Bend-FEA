"""Verify archived primary-case consistency; optionally compare a fresh rerun."""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEYS = ["Thickness (mm)", "Angle (deg)"]
EXPECTED = {(t, a) for t in (6, 10, 12) for a in (2, 4.46, 6, 8, 9.84, 12, 15, 19)}


def load_cases(path):
    d = pd.read_csv(path)
    if len(d) != 24 or d.duplicated(KEYS).any() or set(map(tuple, d[KEYS].to_numpy())) != EXPECTED:
        raise ValueError(f"Unexpected case coverage: {path}")
    if not np.isfinite(d.select_dtypes(include="number").to_numpy()).all():
        raise ValueError(f"Non-finite numerical values: {path}")
    return d.set_index(KEYS).sort_index()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rerun-dir", type=Path)
    args = parser.parse_args()
    fea = load_cases(ROOT / "data" / "FEA_24_Cases.csv")
    comp = load_cases(ROOT / "data" / "Analytical_FEA_Comparison.csv")
    np.testing.assert_allclose(fea.to_numpy(), comp[fea.columns].to_numpy(), rtol=1e-10, atol=1e-10)
    stats = pd.read_csv(ROOT / "tables" / "Table02_Error_Statistics.csv")
    for reference in ("FEA Intrados (MPa)", "FEA Peak Hoop (MPa)"):
        for coeff, pred in ((0.643, "Intrados (MPa)"), (0.70, "Modified prediction (MPa)")):
            err = 100 * (comp[pred] - comp[reference]) / comp[reference]
            row = stats[(stats.Reference == reference) & np.isclose(stats.Coefficient, coeff)]
            if len(row) != 1:
                raise ValueError("Missing or repeated error statistics row")
            row = row.iloc[0]
            calc = [err.abs().mean(), np.sqrt((err**2).mean()), err.abs().max(), err.mean()]
            stored = [row[k] for k in ("MAPE (%)", "RMSPE (%)", "Maximum absolute error (%)", "Mean signed error (%)")]
            np.testing.assert_allclose(calc, stored, rtol=1e-9, atol=1e-9)
            if int((err < 0).sum()) != row.Underpredictions or row.N != 24:
                raise ValueError("Error count mismatch")
            print(f"{reference}; coefficient {coeff}: MAPE={calc[0]:.6f}%")
    print("Archive consistency checks passed (not physical validation).")
    if args.rerun_dir:
        fresh = load_cases(args.rerun_dir / "FEA_24_Cases.csv")
        fresh_comp = load_cases(args.rerun_dir / "Analytical_FEA_Comparison.csv")
        # Numerical regression tolerances, not engineering acceptance criteria.
        np.testing.assert_allclose(fresh[fea.columns].to_numpy(), fea.to_numpy(), rtol=1e-5, atol=1e-6)
        np.testing.assert_allclose(fresh_comp[comp.columns].to_numpy(), comp.to_numpy(), rtol=1e-5, atol=1e-6)
        print("Fresh primary-case results match archived numerical regression tolerances.")


if __name__ == "__main__":
    main()
