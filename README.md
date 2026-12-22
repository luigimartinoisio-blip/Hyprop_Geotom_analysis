# Hyprop_Geotom_analysis

Clean laboratory dataset and Python analysis scripts supporting:

> Martino, L., Uhlemann, S., Calamita, G., Cavalcante, F., Lettino, A., Canora, F., & Perrone, A. *Linking Water Retention and Electrical Conductivity in Unsaturated Soils: A Coupled Petrophysical Framework*. Submitted to *Water Resources Research* (AGU).

## Repository Structure

```text
Hyprop_Geotom_analysis/
├── run_all.py                          # Executes the full screening and inversion pipeline
├── requirements.txt                    # Minimal Python dependencies
├── LICENSE                             # Dual license: MIT (code) and CC-BY 4.0 (data)
├── CITATION.cff                        # Citation metadata
├── data/
│   └── processed/
│       ├── tabelle_campioni/           # Synchronized HYPROP2–GeoTom hourly series (Sand_R, ML1–ML10)
│       ├── grain_size_distribution.csv # Grain-size fractions and USDA texture classes (Table 1)
│       ├── audit_qualita_desaturazione_campioni.csv
│       └── audit_qualita_esperimenti_hyprop.csv
├── src/
│   ├── 00_preliminary_lower_benchmark_validation.py   # Section 3.4.1 reciprocity screening (L1–L4)
│   ├── 01_phase1_boyd_empirical_fitting.py            # Section 2.1 / 4.3 2-DOF benchmark (Boyd et al., 2024)
│   ├── 02_phase2_coupled_vg_archie_fitting.py         # Section 3.5 / 4.3 1-DOF coupled inversion (Eq. 9)
│   ├── 03_phase3_normalized_comparison_screening.py   # Section 3.4.2 / 5.4 screening and onset-ratio diagnostics
│   └── export_reference_tables.py                     # Exports Table 1–2 and Open Research extended table
└── output/
    ├── tables/                         # Manuscript Tables 1–2 and per-quadrupole inversion CSVs
    └── supplementary/                  # Open Research auxiliary table (extended_parameters_1dof_vs_2dof.csv)
```

## Usage

```bash
pip install -r requirements.txt
python run_all.py
```

## License

- **Code (`src/`, `run_all.py`):** MIT License.
- **Data and Tables (`data/`, `output/`):** Creative Commons Attribution 4.0 International (CC-BY 4.0).
