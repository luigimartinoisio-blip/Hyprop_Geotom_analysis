# Linking Water Retention and Electrical Conductivity in Unsaturated Soils: A Coupled Petrophysical Framework

Data and code archive supporting the manuscript:

> Martino, L., Uhlemann, S., Calamita, G., Cavalcante, F., Lettino, A., Canora, F., & Perrone, A. *Linking Water Retention and Electrical Conductivity in Unsaturated Soils: A Coupled Petrophysical Framework*. Submitted to *Water Resources Research* (AGU).

## Repository Structure

```text
Hyprop_Geotom_analysis/
├── run_all.py                          # Master script reproducing all tables and Figures 3–10
├── requirements.txt                    # Minimal Python dependencies
├── LICENSE                             # Dual license: MIT (code) and CC-BY 4.0 (data)
├── CITATION.cff                        # Citation metadata for GitHub / Zenodo
├── data/
│   ├── raw/
│   │   ├── Measurement/                # Raw HYPROP2 (.xlsx) and GeoTom (.txt) laboratory logs
│   │   ├── Sequenze/                   # GeoTom quadrupolar acquisition sequences
│   │   └── grain_size/                 # ASTM sieve & Stokes sedimentation grain-size data
│   └── processed/                      # Synchronized core time series and quality audit CSVs
├── src/
│   ├── core_pipeline/                  # Raw-to-processed synchronization and HYPROP modules
│   ├── 00_preliminary_lower_benchmark_validation.py
│   ├── 01_phase1_boyd_empirical_fitting.py
│   ├── 02_phase2_coupled_vg_archie_fitting.py
│   ├── 03_phase3_normalized_comparison_screening.py
│   ├── export_reference_tables.py
│   ├── generate_lithology_benchmark_figure.py
│   ├── generate_ternary_diagrams.py
│   ├── generate_figure_03_excluded_cores.py
│   ├── generate_figure_06_boyd_benchmark_swrc.py
│   ├── generate_figure_04_gap_trajectories.py
│   ├── generate_scaling_figures.py
│   └── generate_figure_07_desaturation_delay.py
└── output/
    ├── tables/                         # Manuscript Tables 1–2 and per-quadrupole inversion CSVs
    ├── supplementary/                  # Open Research auxiliary extended table (1-DOF vs. 2-DOF)
    └── figures/                        # Reproduced Figures 3–10
```

## Manuscript Mapping

| Manuscript Item | Script | Output Path |
| :--- | :--- | :--- |
| Table 1 (Grain Size) | `src/export_reference_tables.py` | `output/tables/grain_size_distribution.csv` |
| Table 2 (Coupled Parameters) | `src/export_reference_tables.py` | `output/tables/master_table_01_parameters.csv` |
| Open Research Extended Table (1-DOF vs. 2-DOF) | `src/export_reference_tables.py` | `output/supplementary/extended_parameters_1dof_vs_2dof.csv` |
| Figure 3 (Reciprocity Errors by Texture) | `src/generate_lithology_benchmark_figure.py` | `output/figures/Layer_validation_by_lithology.jpg` |
| Figure 4 (USDA Ternary Classification) | `src/generate_ternary_diagrams.py` | `output/figures/figure_ternary_diagram.png` |
| Figure 5 (Excluded Cores ML7, ML6) | `src/generate_figure_03_excluded_cores.py` | `output/figures/figure_03_excluded_cores_ML7_ML6.png` |
| Figure 6 (1-DOF vs. 2-DOF Benchmark & SWRCs) | `src/generate_figure_06_boyd_benchmark_swrc.py` | `output/figures/figure_boyd_benchmark_Sand_R_ML9_ret_curv.png` |
| Figure 7 (Normalized Trajectories & GAP) | `src/generate_figure_04_gap_trajectories.py` | `output/figures/figure_04_gap_trajectories_nobox.png` |
| Figure 8 (Bivariate Grain-Size Regressions) | `src/generate_scaling_figures.py` | `output/figures/figure_03_decoupling_vs_grain_size_fin.png` |
| Figure 9 ($D_{EH}'$ vs. % Fines Trend) | `src/generate_scaling_figures.py` | `output/figures/figure_04_universal_scaling_law_fin.png` |
| Figure 10 (Desaturation Delay ML3, ML5) | `src/generate_figure_07_desaturation_delay.py` | `output/figures/figure_07_desaturation_delay_ML3_ML5_fin.png` |

*(Figures 1 and 2 are field site and laboratory apparatus schematics assembled externally.)*

## Usage

```bash
python -m venv .venv
# Activate virtual environment, then install dependencies:
pip install -r requirements.txt
python run_all.py
```

## License

- **Code (`src/`, `run_all.py`):** MIT License.
- **Data and Tables (`data/`, `output/tables/`, `output/supplementary/`):** Creative Commons Attribution 4.0 International (CC-BY 4.0).
