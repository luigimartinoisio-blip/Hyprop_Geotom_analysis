"""
Phase 02: Coupled Hydrogeophysical Inversion via van Genuchten–Archie–Waxman-Smits Model.

Purpose:
Performs single-degree-of-freedom inversion of the apparent saturation exponent n_A
with hydraulic parameters (alpha_VG, n_VG, m_VG) strictly locked from HYPROP2.
Applies physical constraints: EC_sat leash [0.95, 1.10], EC_res anchored to theta = theta_r,
and lower bound n_A >= 1.001.
Outputs:
- Table: output/tables/master_02_accoppiato_archie_vg.csv
- Report: output/reports/02_coupled_van_genuchten_archie_report.md
"""

import os, sys
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
from scipy.stats import spearmanr

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed" / "tabelle_campioni"
TABLES_DIR = PROJECT_ROOT / "output" / "tables"
REPORTS_DIR = PROJECT_ROOT / "output" / "reports"
AUDIT_DESAT_CSV = PROJECT_ROOT / "data" / "processed" / "audit_qualita_desaturazione_campioni.csv"
AUDIT_HYPROP_CSV = PROJECT_ROOT / "data" / "processed" / "audit_qualita_esperimenti_hyprop.csv"

TABLES_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

df_desat = pd.read_csv(AUDIT_DESAT_CSV).set_index('Campione')
df_hyprop = pd.read_csv(AUDIT_HYPROP_CSV).set_index('Campione')

SAMPLES = ['ML1', 'ML3', 'ML4', 'ML5', 'ML6', 'ML7', 'ML8', 'ML9', 'ML10', 'Sand_R']

HORIZONTAL_QPS = {
    'qp1': {'layer': 'L1 (Top)', 'z_cm': 4.0, 'angle': '0°', 'col': 'rho25_qp1', 'h_col': 'suzione_top_estesa_kpa', 'cat': 'Upper'},
    'qp2': {'layer': 'L2 (Upper)', 'z_cm': 3.0, 'angle': '0°', 'col': 'rho25_qp2', 'h_col': 'suzione_top_estesa_kpa', 'cat': 'Upper'},
    'qp3': {'layer': 'L2 (Upper)', 'z_cm': 3.0, 'angle': '90°', 'col': 'rho25_qp3', 'h_col': 'suzione_top_estesa_kpa', 'cat': 'Upper'},
    'qp4': {'layer': 'L3 (Lower)', 'z_cm': 2.0, 'angle': '0°', 'col': 'rho25_qp4', 'h_col': 'suzione_bottom_estesa_kpa', 'cat': 'Lower'},
    'qp6': {'layer': 'L3 (Lower)', 'z_cm': 2.0, 'angle': '90°', 'col': 'rho25_qp6', 'h_col': 'suzione_bottom_estesa_kpa', 'cat': 'Lower'},
    'qp5': {'layer': 'L4 (Bottom)', 'z_cm': 1.0, 'angle': '0°', 'col': 'rho25_qp5', 'h_col': 'suzione_bottom_estesa_kpa', 'cat': 'Lower'},
    'geom_upper': {'layer': 'Macro Upper', 'z_cm': 3.5, 'angle': 'avg', 'col': 'rho25_geom_upper', 'h_col': 'suzione_top_estesa_kpa', 'cat': 'Upper'},
    'geom_lower': {'layer': 'Macro Lower', 'z_cm': 1.5, 'angle': 'avg', 'col': 'rho25_geom_lower', 'h_col': 'suzione_bottom_estesa_kpa', 'cat': 'Lower'}
}

def coupled_model(h, n_a, ec_sat, ec_res, alpha_vg, n_vg, m_vg):
    se = (1.0 + (alpha_vg * h) ** n_vg) ** (-m_vg)
    return ec_res + (ec_sat - ec_res) * (se ** n_a)

def compute_r2(y_obs, y_pred):
    ss_res = np.sum((y_obs - y_pred) ** 2)
    ss_tot = np.sum((y_obs - np.mean(y_obs)) ** 2)
    return float(1.0 - ss_res / ss_tot) if ss_tot > 0 else np.nan

def compute_rmse(y_obs, y_pred):
    return float(np.sqrt(np.mean((y_obs - y_pred) ** 2)))

print("=== EXECUTING PHASE 02: COUPLED VAN GENUCHTEN - ARCHIE INVERSION ===")
all_results = []

for sample in SAMPLES:
    csv_path = DATA_DIR / f"{sample}_serie_integrata.csv"
    if not csv_path.exists():
        continue
    df = pd.read_csv(csv_path)
    
    is_complete_desat = df_desat.loc[sample, 'Stato_Desaturazione_Finale'] == 'Desaturazione Completa'
    alpha_vg = float(df_hyprop.loc[sample, 'alpha_hyprop_kpa1'])
    n_vg = float(df_hyprop.loc[sample, 'n_hyprop'])
    m_vg = 1.0 - 1.0 / n_vg
    psi_aep = float(df_hyprop.loc[sample, 'psi_aep_kpa'])
    k_amplif = 1.0 / m_vg
    
    for qp_name, qp_meta in HORIZONTAL_QPS.items():
        col = qp_meta['col']
        h_col = qp_meta['h_col']
        
        if col not in df.columns or h_col not in df.columns:
            continue
            
        sub = df[[h_col, col, 'time_step_id']].dropna().copy()
        sub = sub[(sub[h_col] > 0) & (sub[col] > 0)]
        sub['EC'] = 1.0 / sub[col] # S/m
        sub = sub.sort_values(by=h_col)
        
        if len(sub) < 5:
            continue
            
        h_obs = sub[h_col].values
        ec_obs = sub['EC'].values
        
        ec_max_obs = float(np.max(ec_obs))
        ec_min_obs = float(np.min(ec_obs))
        ec_end_obs = float(ec_obs[-1])
        
        pre_aep_mask = h_obs <= max(psi_aep, h_obs[0] * 1.5)
        ec_pre_aep = float(np.mean(ec_obs[pre_aep_mask])) if np.any(pre_aep_mask) else ec_max_obs
        ec_sat_lower = ec_pre_aep * 0.95
        ec_sat_upper = ec_pre_aep * 1.10
        
        if sample == 'Sand_R':
            row_147 = sub[sub['time_step_id'] == 147]
            ec_res_fixed = float(1.0 / row_147[col].values[0]) if not row_147.empty else 0.000471
            is_sample_fixed_ecres = True
        elif is_complete_desat:
            ec_res_fixed = ec_end_obs
            is_sample_fixed_ecres = True
        else:
            is_sample_fixed_ecres = False
            
        dyn_ratio = ec_max_obs / ec_min_obs if ec_min_obs > 0 else np.nan
        warnings_list = []
        if not np.isnan(dyn_ratio) and dyn_ratio < 1.2:
            warnings_list.append(f"Low Dynamic Range ({dyn_ratio:.3f})")
            
        try:
            rho_s, _ = spearmanr(h_obs, ec_obs)
        except Exception:
            rho_s = np.nan
            
        status = "UNKNOWN"
        n_A_fit, ec_sat_fit, ec_res_fit = np.nan, np.nan, np.nan
        r2_fit, rmse_fit = np.nan, np.nan
        
        if not np.isnan(rho_s) and rho_s > 0:
            status = "INVERTED"
        else:
            try:
                if is_sample_fixed_ecres:
                    p0 = [2.0, ec_pre_aep]
                    bounds = ([1.001, ec_sat_lower], [10.0, ec_sat_upper])
                    popt, _ = curve_fit(
                        lambda h, n_a, sat: coupled_model(h, n_a, sat, ec_res_fixed, alpha_vg, n_vg, m_vg),
                        h_obs, ec_obs, p0=p0, bounds=bounds, maxfev=30000, method='trf'
                    )
                    n_A_fit, ec_sat_fit = popt
                    ec_res_fit = ec_res_fixed
                else:
                    p0 = [2.0, ec_pre_aep, ec_end_obs * 0.5]
                    bounds = ([1.001, ec_sat_lower, 0.0], [10.0, ec_sat_upper, ec_end_obs])
                    popt, _ = curve_fit(
                        lambda h, n_a, sat, res: coupled_model(h, n_a, sat, res, alpha_vg, n_vg, m_vg),
                        h_obs, ec_obs, p0=p0, bounds=bounds, maxfev=30000, method='trf'
                    )
                    n_A_fit, ec_sat_fit, ec_res_fit = popt
                    
                if n_A_fit <= 1.01 or n_A_fit >= 9.99:
                    status = "FAILED BOUNDS"
                else:
                    ec_pred = coupled_model(h_obs, n_A_fit, ec_sat_fit, ec_res_fit, alpha_vg, n_vg, m_vg)
                    r2_fit = compute_r2(ec_obs, ec_pred)
                    rmse_fit = compute_rmse(ec_obs, ec_pred)
                    status = "VALID (Low Dynamic Range)" if warnings_list else "VALID"
            except Exception as e:
                status = "FIT ERROR"
                warnings_list.append(f"FitExc: {str(e)[:40]}")
                
        gamma_val = m_vg * n_A_fit if pd.notna(n_A_fit) else np.nan
        
        all_results.append({
            'Sample': sample,
            'QP_ID': qp_name,
            'Category': qp_meta['cat'],
            'Layer': qp_meta['layer'],
            'Depth_z_cm': qp_meta['z_cm'],
            'Azimuth_deg': qp_meta['angle'],
            'N_points': len(h_obs),
            'Dynamic_Ratio': round(dyn_ratio, 2) if pd.notna(dyn_ratio) else np.nan,
            'Spearman_rho_s': round(rho_s, 3) if pd.notna(rho_s) else np.nan,
            'alpha_VG_kpa1': round(alpha_vg, 5),
            'n_VG': round(n_vg, 4),
            'm_VG': round(m_vg, 4),
            'psi_AEP_kpa': round(psi_aep, 2),
            'K_amplification': round(k_amplif, 3),
            'n_A_apparent': round(n_A_fit, 4) if pd.notna(n_A_fit) else np.nan,
            'Gamma_slope': round(gamma_val, 4) if pd.notna(gamma_val) else np.nan,
            'EC_sat_mS_m': round(ec_sat_fit * 1000.0, 3) if pd.notna(ec_sat_fit) else np.nan,
            'EC_res_mS_m': round(ec_res_fit * 1000.0, 3) if pd.notna(ec_res_fit) else np.nan,
            'R2_Coupled': round(r2_fit, 4) if pd.notna(r2_fit) else np.nan,
            'RMSE_Coupled_S_m': round(rmse_fit, 6) if pd.notna(rmse_fit) else np.nan,
            'Status': status,
            'Warnings': "; ".join(warnings_list)
        })

df_coupled = pd.DataFrame(all_results)
out_csv = TABLES_DIR / "master_02_accoppiato_archie_vg.csv"
df_coupled.to_csv(out_csv, index=False, encoding='utf-8-sig')
print(f"Master Coupled CSV saved to: {out_csv} (Total {len(df_coupled)} QPs)")

report_path = REPORTS_DIR / "02_coupled_van_genuchten_archie_report.md"
with open(report_path, "w", encoding="utf-8") as f:
    f.write("# METHODOLOGICAL REPORT 02: COUPLED VAN GENUCHTEN - ARCHIE INVERSION\n\n")
    f.write("## 1. Physical Theory and Formulation\n")
    f.write("The coupled hydrogeophysical model strictly binds the independent water retention parameters ($\alpha_{\text{VG}}, n_{\text{VG}}, m_{\text{VG}}$) ")
    f.write("from HYPROP2, resolving parameter equifinality down to a single physical degree of freedom ($n_A$):\n\n")
    f.write("$$\text{EC}(h) = \text{EC}_{\text{res}} + (\text{EC}_{\text{sat}} - \text{EC}_{\text{res}}) \cdot \left[ 1 + (\alpha_{\text{VG}} \cdot h)^{n_{\text{VG}}} \right]^{-m_{\text{VG}} \cdot n_A}$$\n\n")
    f.write("where the compound exponent $\Gamma = m_{\text{VG}} \cdot n_A$ governs the true physical slope, and $n_A = \Gamma \cdot \mathcal{K}(n_{\text{VG}})$ ")
    f.write("reflects the apparent Archie saturation exponent amplified by the pore-geometry factor $\mathcal{K} = 1/m_{\text{VG}}$.\n\n")
    
    f.write("## 2. Inversion Results on Undisturbed Basal Benchmark (Layer 4 / `qp5`)\n\n")
    l4_df = df_coupled[df_coupled['QP_ID']=='qp5'].sort_values('K_amplification')
    f.write(l4_df[['Sample', 'alpha_VG_kpa1', 'n_VG', 'K_amplification', 'n_A_apparent', 'Gamma_slope', 'EC_sat_mS_m', 'EC_res_mS_m', 'R2_Coupled', 'Status']].to_markdown(index=False))
    f.write("\n\n## 3. Comprehensive Master Table for All 80 Quadripoles\n\n")
    f.write(df_coupled.to_markdown(index=False))
print(f"Report Phase 02 saved to: {report_path}")
