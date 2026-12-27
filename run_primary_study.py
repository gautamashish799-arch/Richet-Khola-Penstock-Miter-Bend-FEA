"""Re-run the 24 bare-pipe cases from the original Colab workflow (cell 41).

Preserves the original scaled-pressure and closed-end-thrust convention.
Writes new outputs only; does not modify the archived CSVs.
"""
import argparse
import gc
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "original_model_source"))
from Mitre_Joint_Contact_Model import Joint

THICKNESSES = (6, 10, 12)
ANGLES = (2, 4.46, 6, 8, 9.84, 12, 15, 19)
KEYS = ["Thickness (mm)", "Angle (deg)"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "generated")
    args = parser.parse_args()
    out = args.output_dir.resolve()
    if out == ROOT or out == ROOT / "data" or (ROOT / "data") in out.parents:
        parser.error("Choose a separate output directory, not the repository root or data/.")
    out.mkdir(parents=True, exist_ok=True)
    if any((out / f).exists() for f in ("FEA_24_Cases.csv", "Analytical_FEA_Comparison.csv")):
        parser.error("Output files already exist; choose a new --output-dir to preserve them.")

    j = Joint(theta=4.5, t=0.012, mesh="fine", block=False)
    benchmark = j.report(j.free())["max"]
    expected = 127.49500091581876
    error = abs(benchmark - expected) / expected * 100
    print(f"Historical solver regression difference: {error:.6g}%")
    if not error < 0.1:
        raise RuntimeError("Historical solver regression check failed")
    del j
    gc.collect()

    rows = []
    for t in THICKNESSES:
        for angle in ANGLES:
            j = Joint(theta=angle, t=t / 1000, mesh="fine", block=False)
            u = j.free()
            r = j.report(u)
            rows.append({
                "Thickness (mm)": t, "Angle (deg)": angle,
                "FEA Intrados (MPa)": r["inside"],
                "FEA Extrados (MPa)": r["outside"],
                "FEA Peak Hoop (MPa)": r["max"],
                "FEA Straight Hoop (MPa)": r["straight"],
                "FEA Mean Axial (MPa)": r["axial"],
                "FEA Peak VM (MPa)": r["vm"],
                "Steel DOF": j.dofs["steel"],
            })
            pd.DataFrame(rows).to_csv(out / "FEA_24_Cases.csv", index=False)
            del j, u
            gc.collect()
            print(f"Completed {len(rows)}/24: {t} mm, {angle} degrees", flush=True)

    analytical = pd.read_csv(ROOT / "data" / "Parametric_48_Cases_original.csv")
    analytical = analytical[analytical[KEYS[0]].isin(THICKNESSES)]
    merged = analytical.merge(pd.DataFrame(rows), on=KEYS, validate="one_to_one")
    if len(merged) != 24:
        raise RuntimeError("Expected 24 matched cases")
    for label, col in (("Original", "Intrados (MPa)"), ("Modified", "Modified prediction (MPa)")):
        merged[f"{label} Error (%)"] = 100 * (merged[col] - merged["FEA Intrados (MPa)"]) / merged["FEA Intrados (MPa)"]
    merged.to_csv(out / "Analytical_FEA_Comparison.csv", index=False)
    print(f"Outputs: {out}")


if __name__ == "__main__":
    main()
