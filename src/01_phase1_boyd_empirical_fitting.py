"""
Phase 01: Empirical Hydrogeophysical Fitting using the Formulation of Boyd et al. (2024).

Purpose:
Performs unconstrained non-linear fitting of apparent electrical conductivity EC(h)
against matric suction h for all 80 horizontal quadripoles, estimating the empirical
geoelectrical air entry alpha_EC (and psi_EC = 1/alpha_EC) and slope exponent n_EC.
Outputs:
- Table: output/tables/master_01_boyd_2024.csv
- Report: output/reports/01_boyd_2024_empirical_model_report.md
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

def boyd_model(h, alpha_ec, n_ec, ec_sat, ec_res):
    m_ec = 1.0 - 1.0 / n_ec
    se_ec = (1.0 + (alpha_ec * h) ** n_ec) ** (-m_ec)
    return ec_res + (ec_sat - ec_res) * se_ec

def compute_r2(y_obs, y_pred):
    ss_res = np.sum((y_obs - y_pred) ** 2)
    ss_tot = np.sum((y_obs - np.mean(y_obs)) ** 2)
    return float(1.0 - ss_res / ss_tot) if ss_tot > 0 else np.nan

def compute_rmse(y_obs, y_pred):
    return float(np.sqrt(np.mean((y_obs - y_pred) ** 2)))

print("=== EXECUTING PHASE 01: BOYD ET AL. (2024) EMPIRICAL FITTING ===")
all_results = []

for sample in SAMPLES:
    csv_path = DATA_DIR / f"{sample}_serie_integrata.csv"
    if not csv_path.exists():
        continue
    df = pd.read_csv(csv_path)
    
    is_complete_desat = df_desat.loc[sample, 'Stato_Desaturazione_Finale'] == 'Desaturazione Completa'
    psi_aep_hyprop = float(df_hyprop.loc[sample, 'psi_aep_kpa'])
    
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
        
        pre_aep_mask = h_obs <= max(psi_aep_hyprop, h_obs[0] * 1.5)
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
        alpha_fit, n_fit, ec_sat_fit, ec_res_fit = np.nan, np.nan, np.nan, np.nan
        r2_fit, rmse_fit = np.nan, np.nan
        
        if not np.isnan(rho_s) and rho_s > 0:
            status = "INVERTED"
        else:
            try:
                if is_sample_fixed_ecres:
                    p0 = [0.1, 2.0, ec_pre_aep]
                    bounds = ([1e-4, 1.001, ec_sat_lower], [10.0, 15.0, ec_sat_upper])
                    popt, _ = curve_fit(
                        lambda h, a, n, sat: boyd_model(h, a, n, sat, ec_res_fixed),
                        h_obs, ec_obs, p0=p0, bounds=bounds, maxfev=30000, method='trf'
                    )
                    alpha_fit, n_fit, ec_sat_fit = popt
                    ec_res_fit = ec_res_fixed
                else:
                    p0 = [0.1, 2.0, ec_pre_aep, ec_end_obs * 0.5]
                    bounds = ([1e-4, 1.001, ec_sat_lower, 0.0], [10.0, 15.0, ec_sat_upper, ec_end_obs])
                    popt, _ = curve_fit(
                        boyd_model,
                        h_obs, ec_obs, p0=p0, bounds=bounds, maxfev=30000, method='trf'
                    )
                    alpha_fit, n_fit, ec_sat_fit, ec_res_fit = popt
                    
                if n_fit <= 1.01 or n_fit >= 14.99 or alpha_fit <= 1.01e-4 or alpha_fit >= 9.99:
                    status = "FAILED BOUNDS"
                else:
                    ec_pred = boyd_model(h_obs, alpha_fit, n_fit, ec_sat_fit, ec_res_fit)
                    r2_fit = compute_r2(ec_obs, ec_pred)
                    rmse_fit = compute_rmse(ec_obs, ec_pred)
                    status = "VALID (Low Dynamic Range)" if warnings_list else "VALID"
            except Exception as e:
                status = "FIT ERROR"
                warnings_list.append(f"FitExc: {str(e)[:40]}")
                
        psi_ec = 1.0 / alpha_fit if (pd.notna(alpha_fit) and alpha_fit > 0) else np.nan
        m_fit = 1.0 - 1.0 / n_fit if (pd.notna(n_fit) and n_fit > 0) else np.nan
        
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
            'alpha_EC_kpa1': round(alpha_fit, 5) if pd.notna(alpha_fit) else np.nan,
            'psi_EC_kpa': round(psi_ec, 2) if pd.notna(psi_ec) else np.nan,
            'n_EC': round(n_fit, 4) if pd.notna(n_fit) else np.nan,
            'm_EC': round(m_fit, 4) if pd.notna(m_fit) else np.nan,
            'EC_sat_mS_m': round(ec_sat_fit * 1000.0, 3) if pd.notna(ec_sat_fit) else np.nan,
            'EC_res_mS_m': round(ec_res_fit * 1000.0, 3) if pd.notna(ec_res_fit) else np.nan,
            'R2_Boyd': round(r2_fit, 4) if pd.notna(r2_fit) else np.nan,
            'RMSE_Boyd_S_m': round(rmse_fit, 6) if pd.notna(rmse_fit) else np.nan,
            'Status': status,
            'Warnings': "; ".join(warnings_list)
        })

df_boyd = pd.DataFrame(all_results)
out_csv = TABLES_DIR / "master_01_boyd_2024.csv"
df_boyd.to_csv(out_csv, index=False, encoding='utf-8-sig')
print(f"Master Boyd CSV saved to: {out_csv} (Total {len(df_boyd)} QPs)")

report_path = REPORTS_DIR / "01_boyd_2024_empirical_model_report.md"
with open(report_path, "w", encoding="utf-8") as f:
    f.write("# METHODOLOGICAL REPORT 01: EMPIRICAL FITTING VIA BOYD ET AL. (2024) FORMULATION\n\n")
    f.write("## 1. Analytical Formulation and Mathematical Basis\n")
    f.write("The empirical formulation of Boyd et al. (2024) adapts the van Genuchten (1980) sigmoidal structure directly into the geoelectrical domain, ")
    f.write("treating the geoelectrical air entry parameter ($\alpha_{\text{EC}}$) and slope exponent ($n_{\text{EC}}$) as unconstrained degrees of freedom:\n\n")
    f.write("$$\text{EC}(h) = \text{EC}_{\text{res}} + (\text{EC}_{\text{sat}} - \text{EC}_{\text{res}}) \cdot \left[ 1 + (\alpha_{\text{EC}} \cdot h)^{n_{\text{EC}}} \right]^{-m_{\text{EC}}}$$\n\n")
    f.write("where $m_{\text{EC}} = 1 - 1/n_{\text{EC}}$ and $\psi_{\text{EC}} = 1/\alpha_{\text{EC}}$ denotes the matric suction threshold at which the conductive network begins desaturating.\n\n")
    
    f.write("## 2. Sample-Level Performance Summary (Validated Quadripoles)\n\n")
    valid_df = df_boyd[df_boyd['Status'].str.startswith('VALID')]
    samp_summary = valid_df.groupby('Sample').agg({
        'R2_Boyd': ['mean', 'min', 'max', 'count'],
        'psi_EC_kpa': ['mean', 'median'],
        'n_EC': ['mean', 'median']
    })
    f.write(samp_summary.to_markdown())
    f.write("\n\n## 3. Comprehensive Master Table for All 80 Quadripoles\n\n")
    f.write(df_boyd.to_markdown(index=False))
print(f"Report Phase 01 saved to: {report_path}")
