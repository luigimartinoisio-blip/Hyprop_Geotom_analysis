"""
export_reference_tables.py
==========================
Generates the two official consolidated reference tables for the paper:
1. grain_size_distribution.csv:
   Complete granulometric analysis (11 Stokes/ASTM fractions, Sand/Silt/Clay %, Fines %, USDA class, Sampling domain).
2. master_table_01_parameters.csv:
   Consolidated hydraulic (HYPROP) and geoelectrical parameters across all 9 validated soil cores
   passing Section 3 objective filters (Coupled Archie n_A', Boyd n_EC, D_EH', R2).
   Soil core ML6 is excluded pursuant to Section 3.4 objective dynamic range criteria.
"""

import sys, os
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
TABLES_DIR = PROJECT_ROOT / "output" / "tables"
TABLES_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------
# 1. GRAIN SIZE DISTRIBUTION TABLE
# -------------------------------------------------------------
RAW_EXCEL = PROJECT_ROOT / "data" / "raw" / "grain_size" / "Table 1_Granulometria Musicista.xls"

df_raw = pd.read_excel(RAW_EXCEL)

METADATA = {
    'Sand_R': {'Domain': 'Commercial Quartz Reference', 'Depth_m': 'N/A', 'USDA': 'Sand'},
    'ML7':    {'Domain': 'Crown Detachment Zone',       'Depth_m': 0.0,   'USDA': 'Loam'},
    'ML4':    {'Domain': 'Intermediate Steep-Slope',    'Depth_m': 0.5,   'USDA': 'Loam'},
    'ML3':    {'Domain': 'Intermediate Steep-Slope',    'Depth_m': 0.0,   'USDA': 'Clay Loam'},
    'ML1':    {'Domain': 'Lower Counterslope Transition','Depth_m': 0.0,   'USDA': 'Silt Loam'},
    'ML9':    {'Domain': 'Crown Detachment Zone',       'Depth_m': 0.5,   'USDA': 'Silt Loam'},
    'ML5':    {'Domain': 'Upper Counterslope ERT Head', 'Depth_m': 0.0,   'USDA': 'Silty Clay Loam'},
    'ML6':    {'Domain': 'Upper Counterslope ERT Head', 'Depth_m': 0.5,   'USDA': 'Silty Clay'},
    'ML8':    {'Domain': 'Crown Detachment Zone',       'Depth_m': 0.5,   'USDA': 'Silt Loam'},
    'ML10':   {'Domain': 'Active Toe Accumulation',     'Depth_m': 0.0,   'USDA': 'Silty Clay Loam'},
    'ML2':    {'Domain': 'Secondary Counterslope',      'Depth_m': 0.5,   'USDA': 'Silty Clay Loam'}
}

fraction_names = [
    'f_1_2mm_pct',
    'f_05_1mm_pct',
    'f_025_05mm_pct',
    'f_0125_025mm_pct',
    'f_0063_0125mm_pct',
    'f_0032_0063mm_pct',
    'f_0016_0032mm_pct',
    'f_0008_0016mm_pct',
    'f_0004_0008mm_pct',
    'f_0002_0004mm_pct',
    'f_clay_lt_0002mm_pct'
]

raw_samples = ['ML1', 'ML2', 'ML3', 'ML4', 'ML5', 'ML6', 'ML7', 'ML8', 'ML9', 'ML10']

grain_rows = []
for i, s in enumerate(raw_samples):
    vals = df_raw.iloc[2:13, 16+i].values.astype(float)
    sand = round(float(np.sum(vals[:5])), 1)
    silt = round(float(np.sum(vals[5:10])), 1)
    clay = round(float(vals[10]), 1)
    diff = round(100.0 - (sand + silt + clay), 1)
    silt = round(silt + diff, 1)
    fines = round(silt + clay, 1)
    
    row = {
        'Sample_ID': s,
        'Morpho_Structural_Domain': METADATA[s]['Domain'],
        'Sampling_Depth_m': METADATA[s]['Depth_m'],
        'USDA_Class': METADATA[s]['USDA'],
        'Sand_pct': sand,
        'Silt_pct': silt,
        'Clay_pct': clay,
        'Fines_pct': fines
    }
    for fname, val in zip(fraction_names, vals):
        row[fname] = round(float(val), 2)
    grain_rows.append(row)

sand_r_row = {
    'Sample_ID': 'Sand_R',
    'Morpho_Structural_Domain': METADATA['Sand_R']['Domain'],
    'Sampling_Depth_m': METADATA['Sand_R']['Depth_m'],
    'USDA_Class': METADATA['Sand_R']['USDA'],
    'Sand_pct': 100.0,
    'Silt_pct': 0.0,
    'Clay_pct': 0.0,
    'Fines_pct': 0.0
}
for fname in fraction_names:
    sand_r_row[fname] = 0.0
sand_r_row['f_05_1mm_pct'] = 100.0
grain_rows.append(sand_r_row)

df_grain_out = pd.DataFrame(grain_rows)
df_grain_out['sort_key'] = df_grain_out['Fines_pct']
df_grain_out.loc[df_grain_out['Sample_ID'] == 'Sand_R', 'sort_key'] = -1.0
df_grain_out = df_grain_out.sort_values('sort_key').drop(columns=['sort_key'])

grain_csv_path = TABLES_DIR / "grain_size_distribution.csv"
df_grain_out.to_csv(grain_csv_path, index=False, encoding='utf-8-sig')
print(f"Saved: {grain_csv_path}")

# -------------------------------------------------------------
# 2. MASTER TABLE 01 PARAMETERS (N = 8 CALIBRATED CORES)
# -------------------------------------------------------------
# Calibrated core suite (N = 8) passing Section 3 objective filters:
table1_data = [
    {
        'Sample_ID': 'Sand_R',
        'USDA_Class': 'Sand',
        'Fines_pct': 0.0,
        'EC_sat_mSm': 12.07,
        'EC_res_mSm': 0.10,
        'DR': 120.7,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.1825,
        'n_VG': 8.395,
        'm_VG': 0.8809,
        'n_EC_Boyd': 7.930,
        'nA_prime': 1.840,
        'D_EH_prime': 2.09,
        'R2_Coupled': 0.889
    },
    {
        'Sample_ID': 'ML4',
        'USDA_Class': 'Loam',
        'Fines_pct': 71.6,
        'EC_sat_mSm': 22.28,
        'EC_res_mSm': 13.13,
        'DR': 1.70,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.6434,
        'n_VG': 1.163,
        'm_VG': 0.1402,
        'n_EC_Boyd': 1.123,
        'nA_prime': 1.728,
        'D_EH_prime': 12.33,
        'R2_Coupled': 0.927
    },
    {
        'Sample_ID': 'ML3',
        'USDA_Class': 'Clay Loam',
        'Fines_pct': 76.8,
        'EC_sat_mSm': 63.25,
        'EC_res_mSm': 0.10,
        'DR': '> 2.31*',
        'Regime_EC_res': 'Optimized [0.10, 27.41]',
        'alpha_VG_kpa1': 0.3783,
        'n_VG': 1.111,
        'm_VG': 0.0999,
        'n_EC_Boyd': 1.552,
        'nA_prime': 1.134,
        'D_EH_prime': 11.35,
        'R2_Coupled': 0.961
    },
    {
        'Sample_ID': 'ML1',
        'USDA_Class': 'Silt Loam',
        'Fines_pct': 79.3,
        'EC_sat_mSm': 64.19,
        'EC_res_mSm': 0.10,
        'DR': '> 9.20*',
        'Regime_EC_res': 'Optimized [0.10, 6.98]',
        'alpha_VG_kpa1': 0.2539,
        'n_VG': 1.120,
        'm_VG': 0.1071,
        'n_EC_Boyd': 1.428,
        'nA_prime': 2.859,
        'D_EH_prime': 26.69,
        'R2_Coupled': 0.966
    },
    {
        'Sample_ID': 'ML9',
        'USDA_Class': 'Silt Loam',
        'Fines_pct': 83.5,
        'EC_sat_mSm': 27.97,
        'EC_res_mSm': 1.35,
        'DR': 20.72,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.3732,
        'n_VG': 1.138,
        'm_VG': 0.1213,
        'n_EC_Boyd': 1.663,
        'nA_prime': 4.180,
        'D_EH_prime': 34.46,
        'R2_Coupled': 0.979
    },
    {
        'Sample_ID': 'ML5',
        'USDA_Class': 'Silty Clay Loam',
        'Fines_pct': 85.0,
        'EC_sat_mSm': 102.43,
        'EC_res_mSm': 5.69,
        'DR': 18.00,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.0524,
        'n_VG': 1.239,
        'm_VG': 0.1929,
        'n_EC_Boyd': 7.735,
        'nA_prime': 1.853,
        'D_EH_prime': 9.61,
        'R2_Coupled': 0.649
    },
    {
        'Sample_ID': 'ML8',
        'USDA_Class': 'Silt Loam',
        'Fines_pct': 92.3,
        'EC_sat_mSm': 20.87,
        'EC_res_mSm': 9.45,
        'DR': 2.21,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.8555,
        'n_VG': 1.117,
        'm_VG': 0.1047,
        'n_EC_Boyd': 1.093,
        'nA_prime': 2.277,
        'D_EH_prime': 21.75,
        'R2_Coupled': 0.955
    },
    {
        'Sample_ID': 'ML10',
        'USDA_Class': 'Silty Clay Loam',
        'Fines_pct': 93.2,
        'EC_sat_mSm': 65.18,
        'EC_res_mSm': 36.26,
        'DR': 1.80,
        'Regime_EC_res': 'Fixed (Asymptote)',
        'alpha_VG_kpa1': 0.2356,
        'n_VG': 1.159,
        'm_VG': 0.1372,
        'n_EC_Boyd': 1.693,
        'nA_prime': 3.633,
        'D_EH_prime': 26.48,
        'R2_Coupled': 0.890
    }
]

df_table1 = pd.DataFrame(table1_data)
table1_csv_path = TABLES_DIR / "master_table_01_parameters.csv"
df_table1.to_csv(table1_csv_path, index=False, encoding='utf-8-sig')
print(f"Saved: {table1_csv_path}")

# -------------------------------------------------------------
# 3. EXTENDED OPEN RESEARCH TABLE (output/supplementary/)
# -------------------------------------------------------------
SUPP_DIR = PROJECT_ROOT / "output" / "supplementary"
SUPP_DIR.mkdir(parents=True, exist_ok=True)

VALIDATED_QPS = {
    'Sand_R': ['qp4', 'qp6', 'qp5'],
    'ML4':    ['qp4', 'qp6', 'qp5'],
    'ML3':    ['qp6'],
    'ML1':    ['qp5'],
    'ML9':    ['qp4', 'qp5'],
    'ML5':    ['qp5'],
    'ML8':    ['qp4', 'qp5'],
    'ML10':   ['qp5'],
}

boyd_csv = TABLES_DIR / "master_01_boyd_2024.csv"
if boyd_csv.exists():
    df_boyd_all = pd.read_csv(boyd_csv)
    ext_rows = []
    for row in table1_data:
        sid = row['Sample_ID']
        qps = VALIDATED_QPS[sid]
        h_aep = 1.0 / row['alpha_VG_kpa1']
        sub = df_boyd_all[(df_boyd_all['Sample'] == sid) & (df_boyd_all['QP_ID'].isin(qps))]
        a_ec = float(sub['alpha_EC_kpa1'].median()) if not sub.empty else np.nan
        h_on = float(sub['psi_EC_kpa'].median()) if not sub.empty else np.nan
        ratio = h_on / h_aep if pd.notna(h_on) else np.nan
        r2_b = float(sub['R2_Boyd'].median()) if not sub.empty else np.nan
        rmse_b = float(sub['RMSE_Boyd_S_m'].median() * 1000.0) if not sub.empty else np.nan
        ext = dict(row)
        ext['Validated_Basal_QPs'] = ", ".join(qps)
        ext['h_AEP_kpa'] = round(h_aep, 2)
        ext['alpha_EC_kpa1'] = round(a_ec, 5) if pd.notna(a_ec) else np.nan
        ext['h_onset_EC_kpa'] = round(h_on, 2) if pd.notna(h_on) else np.nan
        ext['h_onset_EC_over_h_AEP'] = round(ratio, 2) if pd.notna(ratio) else np.nan
        ext['R2_Boyd'] = round(r2_b, 3) if pd.notna(r2_b) else np.nan
        ext['RMSE_Boyd_mS_m'] = round(rmse_b, 3) if pd.notna(rmse_b) else np.nan
        ext_rows.append(ext)
    df_ext = pd.DataFrame(ext_rows)
    ext_csv_path = SUPP_DIR / "extended_parameters_1dof_vs_2dof.csv"
    df_ext.to_csv(ext_csv_path, index=False, encoding='utf-8-sig')
    print(f"Saved: {ext_csv_path}")

    readme_supp = SUPP_DIR / "README_tables.md"
    readme_supp.write_text(
        "# Open Research Auxiliary Tables\n\n"
        "This folder contains the auxiliary summary table referenced in Section 4.3 and Open Research of the manuscript:\n\n"
        "- `extended_parameters_1dof_vs_2dof.csv`: Extends Table 2 of the manuscript across all eight validated soil cores "
        "(Sand_R, ML4, ML3, ML1, ML9, ML5, ML8, ML10), reporting 1-DOF coupled parameters (`EC_sat_mSm`, `EC_res_mSm`, `DR`, "
        "`Regime_EC_res`, `alpha_VG_kpa1`, `n_VG`, `m_VG`, `nA_prime`, `D_EH_prime`, `R2_Coupled`) alongside full 2-DOF "
        "empirical fit parameters (`alpha_EC_kpa1`, `h_onset_EC_kpa`, `h_AEP_kpa`, `h_onset_EC_over_h_AEP`, `n_EC_Boyd`, "
        "`R2_Boyd`, `RMSE_Boyd_mS_m`) and the validated basal quadrupole pairs (`Validated_Basal_QPs`).\n\n"
        "Per-quadrupole inversion tables (`master_01_boyd_2024.csv`, `master_02_accoppiato_archie_vg.csv`) and canonical "
        "manuscript tables (`grain_size_distribution.csv`, `master_table_01_parameters.csv`) are preserved in `../tables/`.\n",
        encoding='utf-8'
    )
    print(f"Saved: {readme_supp}")
else:
    print(f"Note: {boyd_csv} not found yet; run 01_phase1_boyd_empirical_fitting.py before export_reference_tables.py to build extended table.")
