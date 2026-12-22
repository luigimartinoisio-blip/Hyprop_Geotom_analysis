"""
Phase 03: Normalized Hydrogeophysical Comparison [0, 1], Azimuthal Anisotropy, and Plateau Delay Screening.

Purpose:
Merges Boyd and Coupled models in normalized [0, 1] space. Computes the Plateau Delay Index:
Lambda_EC = psi_EC / psi_AEP = alpha_VG / alpha_EC
and classifies all 80 quadripoles into 3 distinct regimes:
1. Canonical Regime (Lambda_EC <= 1.50)
2. Transition / Vertical Gradient Regime (1.50 < Lambda_EC <= 3.00)
3. EDL-Dominated / Plateau Extension Regime (Lambda_EC > 3.00)
Outputs:
- Table: output/tables/master_03_screening_anisotropia.csv
- Report: output/reports/03_normalized_comparison_and_plateau_screening_report.md
"""

import os, sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TABLES_DIR = PROJECT_ROOT / "output" / "tables"
REPORTS_DIR = PROJECT_ROOT / "output" / "reports"

BOYD_CSV = TABLES_DIR / "master_01_boyd_2024.csv"
COUPLED_CSV = TABLES_DIR / "master_02_accoppiato_archie_vg.csv"

df_boyd = pd.read_csv(BOYD_CSV)
df_coup = pd.read_csv(COUPLED_CSV)

print("=== EXECUTING PHASE 03: NORMALIZED COMPARISON AND PLATEAU DELAY SCREENING ===")

df_merged = pd.merge(
    df_coup[['Sample', 'QP_ID', 'Category', 'Layer', 'Depth_z_cm', 'Azimuth_deg', 'N_points', 'Dynamic_Ratio', 'Spearman_rho_s',
             'alpha_VG_kpa1', 'n_VG', 'm_VG', 'psi_AEP_kpa', 'K_amplification',
             'n_A_apparent', 'Gamma_slope', 'EC_sat_mS_m', 'EC_res_mS_m', 'R2_Coupled', 'Status']],
    df_boyd[['Sample', 'QP_ID', 'alpha_EC_kpa1', 'psi_EC_kpa', 'n_EC', 'm_EC', 'R2_Boyd', 'Status']],
    on=['Sample', 'QP_ID'],
    suffixes=('_Archie', '_Boyd')
)

df_merged['Lambda_EC_delay'] = round(df_merged['psi_EC_kpa'] / df_merged['psi_AEP_kpa'], 3)

def classify_plateau_regime(lam):
    if pd.isna(lam):
        return "INDETERMINATE"
    elif lam <= 1.50:
        return "Regime 1: Canonical Synchronous (Lambda <= 1.50)"
    elif lam <= 3.00:
        return "Regime 2: Transition / Valid on Basal L4 (1.50 < Lambda <= 3.00)"
    else:
        return "Regime 3: EDL Dominance / Extended Plateau (Lambda > 3.00)"

df_merged['Plateau_Regime'] = df_merged['Lambda_EC_delay'].apply(classify_plateau_regime)

out_csv = TABLES_DIR / "master_03_screening_anisotropia.csv"
df_merged.to_csv(out_csv, index=False, encoding='utf-8-sig')
print(f"Master Screening CSV saved to: {out_csv}")

l4_screen = df_merged[df_merged['QP_ID']=='qp5'].sort_values('K_amplification')

report_path = REPORTS_DIR / "03_normalized_comparison_and_plateau_screening_report.md"
with open(report_path, "w", encoding="utf-8") as f:
    f.write("# METHODOLOGICAL REPORT 03: NORMALIZED HYDROGEOPHYSICAL COMPARISON AND PLATEAU SCREENING\n\n")
    f.write("## 1. Mathematical Definition of the Plateau Delay Index ($\Lambda_{\text{EC}}$)\n")
    f.write("The dimensionless Plateau Delay Index $\Lambda_{\text{EC}}$ quantifies the microstructural desynchronization between ")
    f.write("macropore hydraulic drainage ($\psi_{\text{AEP}} = 1/\alpha_{\text{VG}}$) and conductive network disconnection ($\psi_{\text{EC}} = 1/\alpha_{\text{EC}}$):\n\n")
    f.write("$$\Lambda_{\text{EC}} = \frac{\psi_{\text{EC}}}{\psi_{\text{AEP}}} = \frac{\alpha_{\text{VG}}}{\alpha_{\text{EC}}}$$\n\n")
    
    f.write("### The Three Diagnostic Regimes:\n")
    f.write("1. **Regime 1: Canonical Synchronous Desaturation ($\Lambda_{\text{EC}} \le 1.50$)**: Electrical conductivity drops synchronously with hydraulic air entry (`Sand_R`, `ML9`, `ML8`);\n")
    f.write("2. **Regime 2: Transition / Vertical Gradient (1.50 < $\Lambda_{\text{EC}} \le 3.00$)**: Cortical layers exhibit delay while basal Layer 4 preserves valid Archie coupling (`ML1`, `ML7`, `ML10`);\n")
    f.write("3. **Regime 3: EDL Dominance / Surface Conduction ($\Lambda_{\text{EC}} > 3.00$)**: High smectite activity sustains electrical conductivity far beyond hydraulic desaturation, causing classic Archie collapse to $n_A = 1.001$ (`FAILED BOUNDS`), successfully captured by Boyd et al. (2024) (`ML5`, `ML6`).\n\n")
    
    f.write("## 2. Plateau Screening on Basal Benchmark (Layer 4 / `qp5`)\n\n")
    f.write(l4_screen[['Sample', 'psi_AEP_kpa', 'psi_EC_kpa', 'Lambda_EC_delay', 'n_A_apparent', 'R2_Coupled', 'R2_Boyd', 'Plateau_Regime']].to_markdown(index=False))
    f.write("\n\n## 3. Comprehensive Master Table for All 80 Quadripoles\n\n")
    f.write(df_merged.to_markdown(index=False))
print(f"Report Phase 03 saved to: {report_path}")
