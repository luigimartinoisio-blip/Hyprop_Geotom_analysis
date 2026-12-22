"""
Master reproducibility script for:
"Linking Water Retention and Electrical Conductivity in Unsaturated Soils:
 A Coupled Petrophysical Framework" (Martino et al., Water Resources Research)

Runs the full analytical pipeline, exports manuscript and Open Research auxiliary
tables, and regenerates Figures 3 to 10 locally inside output/.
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
    "generate_lithology_benchmark_figure.py",
    "generate_ternary_diagrams.py",
    "generate_figure_03_excluded_cores.py",
    "generate_figure_06_boyd_benchmark_swrc.py",
    "generate_figure_04_gap_trajectories.py",
    "generate_scaling_figures.py",
    "generate_figure_07_desaturation_delay.py",
]


def main() -> int:
    print("=" * 72)
    print("RUNNING FULL REPRODUCIBILITY PIPELINE (Hyprop_Geotom_analysis)")
    print("=" * 72)

    for idx, script_name in enumerate(PIPELINE_SCRIPTS, start=1):
        script_path = SRC_DIR / script_name
        if not script_path.exists():
            print(f"[ERROR] Missing script: {script_path}")
            return 1

        print(f"\n[{idx}/{len(PIPELINE_SCRIPTS)}] Executing {script_name} ...")
        result = subprocess.run(
            [sys.executable, str(script_path)],
            cwd=str(PROJECT_ROOT),
        )
        if result.returncode != 0:
            print(f"[FAILED] {script_name} exited with code {result.returncode}")
            return result.returncode

    print("\n" + "=" * 72)
    print("ALL PIPELINE SCRIPTS COMPLETED SUCCESSFULLY (exit code 0).")
    print("Outputs saved in:")
    print(f"  - Tables:        {PROJECT_ROOT / 'output' / 'tables'}")
    print(f"  - Supplementary: {PROJECT_ROOT / 'output' / 'supplementary'}")
    print(f"  - Figures:       {PROJECT_ROOT / 'output' / 'figures'}")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
