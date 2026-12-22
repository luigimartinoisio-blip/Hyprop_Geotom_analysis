from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / 'data' / 'processed' / 'tabelle_campioni'
OUTPUT_DIR = PROJECT_ROOT / 'output' / 'figures'
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

mpl.rcParams.update({
    'font.family': 'sans-serif',
    'font.sans-serif': ['Arial', 'Helvetica', 'DejaVu Sans'],
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 11.5,
    'xtick.labelsize': 9.5,
    'ytick.labelsize': 9.5,
    'legend.fontsize': 8.5,
    'axes.linewidth': 1.0,
    'xtick.major.width': 1.0,
    'ytick.major.width': 1.0,
    'xtick.minor.width': 0.6,
    'ytick.minor.width': 0.6,
    'xtick.major.size': 4.5,
    'ytick.major.size': 4.5,
    'xtick.minor.size': 2.5,
    'ytick.minor.size': 2.5,
    'figure.dpi': 300,
    'savefig.dpi': 300,
})

CONFIGS = {
    'ML3': {
        'panel': '(a)',
        'title': 'ML3 (Clay Loam, 76.8% Fines)',
        'qp': 'qp6',
        'alpha_vg': 0.3783,
        'n_vg': 1.111,
        'm_vg': 0.0999,
        'nA_prime': 1.134,
        'ec_sat': 63.25,
        'ec_res': 0.10,
        'h_aep': 2.64,
        'h_onset': 20.91,
        'lambda_delay': 7.92,
        'xlim': (0.2, 2000.0),
        'ylim': (20.0, 70.0),
        'aep_y_pos': 24.0,
        'onset_y_pos': 45.0,
    },
    'ML5': {
        'panel': '(b)',
        'title': 'ML5 (Silty Clay Loam, 85.0% Fines)',
        'qp': 'qp5',
        'alpha_vg': 0.0524,
        'n_vg': 1.239,
        'm_vg': 0.1929,
        'nA_prime': 1.853,
        'ec_sat': 102.43,
        'ec_res': 5.689,
        'h_aep': 19.08,
        'h_onset': 189.77,
        'lambda_delay': 9.95,
        'xlim': (0.2, 2000.0),
        'ylim': (-2.0, 135.0),
        'aep_y_pos': 12.0,
        'onset_y_pos': 60.0,
        'legend_loc': 'upper left',
    }
}

COLOR_COUPLED = '#1E824C'
COLOR_AEP     = '#C0392B'
COLOR_ONSET   = '#1565C0'
COLOR_OBS     = '#757575'
COLOR_OBS_EDGE = '#424242'

def plot_panel(ax, sample_id, cfg):
    df = pd.read_csv(DATA_DIR / f'{sample_id}_serie_integrata.csv')
    h_col = 'suzione_bottom_estesa_kpa'
    col = f'rho25_{cfg["qp"]}'
    sub = df[[h_col, col]].dropna().copy()
    sub = sub[(sub[h_col] > 0) & (sub[col] > 0)]
    h_obs = sub[h_col].values
    ec_obs = 1000.0 / sub[col].values

    h_dense = np.logspace(np.log10(cfg['xlim'][0]), np.log10(cfg['xlim'][1]), 600)
    se_dense = (1.0 + (cfg['alpha_vg'] * h_dense)**cfg['n_vg'])**(-cfg['m_vg'])
    ec_model = cfg['ec_res'] + (cfg['ec_sat'] - cfg['ec_res']) * (se_dense**cfg['nA_prime'])

    ax.scatter(h_obs, ec_obs, color=COLOR_OBS, s=26, alpha=0.85, edgecolors=COLOR_OBS_EDGE, linewidths=0.5, label='Experimental data', zorder=3)
    ax.plot(h_dense, ec_model, color=COLOR_COUPLED, lw=2.2, ls='-', label=r"Coupled fit ($n_A' = " + f"{cfg['nA_prime']:.2f}" + r"$)", zorder=4)

    ax.axvline(cfg['h_aep'], color=COLOR_AEP, lw=1.6, ls='--', zorder=2, label=r"$h_{\mathrm{AEP}} = " + f"{cfg['h_aep']:.2f}" + r"\ \mathrm{kPa}$")
    ax.axvline(cfg['h_onset'], color=COLOR_ONSET, lw=1.6, ls='--', zorder=2, label=r"$h_{\mathrm{onset,EC}} = " + f"{cfg['h_onset']:.1f}" + r"\ \mathrm{kPa}$")

    delay_box = r"$\Lambda_{\mathrm{delay}} = " + f"{cfg['lambda_delay']:.1f}" + r"$"
    ax.text(0.05, 0.08, delay_box, transform=ax.transAxes, fontsize=10.0, fontweight='bold', bbox=dict(boxstyle='round,pad=0.35', facecolor='white', edgecolor='#BDBDBD', alpha=0.92), zorder=5)

    ax.set_xscale('log')
    ax.set_xlim(cfg['xlim'])
    ax.set_ylim(cfg['ylim'])
    ax.set_xlabel(r"Matric Suction $h$ [kPa]")
    ax.set_ylabel(r"Electrical Conductivity $\sigma$ [mS/m]")
    ax.set_title(f"{cfg['panel']} {cfg['title']}", loc='left', fontweight='bold', pad=8)
    ax.grid(True, which='major', ls=':', lw=0.6, color='#CCCCCC', alpha=0.8)
    ax.grid(True, which='minor', ls=':', lw=0.4, color='#E0E0E0', alpha=0.5)
    leg_loc = cfg.get('legend_loc', 'upper right')
    ax.legend(loc=leg_loc, frameon=True, framealpha=0.92, edgecolor='#CCCCCC')

fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8), constrained_layout=True)
plot_panel(axes[0], 'ML3', CONFIGS['ML3'])
plot_panel(axes[1], 'ML5', CONFIGS['ML5'])

import shutil

out_file1 = OUTPUT_DIR / 'figure_07_desaturation_delay_ML3_ML5.png'
out_file1_fin = OUTPUT_DIR / 'figure_07_desaturation_delay_ML3_ML5_fin.png'

plt.savefig(out_file1, dpi=300)
plt.close()
shutil.copy2(out_file1, out_file1_fin)
print('DONE saving figure 7 (both standard and _fin)!')
