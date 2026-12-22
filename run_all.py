"""
Master analysis script for Hyprop_Geotom_analysis.
Runs the quality screening, 2-DOF empirical benchmark, 1-DOF coupled inversion,
and exports manuscript and Open Research auxiliary tables.
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
SRC_DIR = PROJECT_ROOT / "src"

PIPELINE_SCRIPTS = [
    "00_preliminary_lower_benchmark_validation.py",
    "01_phase1_boyd_empirical_fitting.py",
    "02_phase2_coupled_vg_archie_fitting.py",
    "03_phase3_normalized_comparison_screening.py",
    "export_reference_tables.py",
]


def main() -> int:
    print("=" * 68)
    print("RUNNING HYPROP_GEOTOM_ANALYSIS PIPELINE")
    print("=" * 68)

    for idx, script_name in enumerate(PIPELINE_SCRIPTS, start=1):
        script_path = SRC_DIR / script_name
        print(f"\n[{idx}/{len(PIPELINE_SCRIPTS)}] Executing {script_name} ...")
        result = subprocess.run([sys.executable, str(script_path)], cwd=str(PROJECT_ROOT))
        if result.returncode != 0:
            print(f"[FAILED] {script_name} exited with code {result.returncode}")
            return result.returncode

    print("\n" + "=" * 68)
    print("ALL ANALYSIS SCRIPTS COMPLETED SUCCESSFULLY (exit code 0).")
    print("=" * 68)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
