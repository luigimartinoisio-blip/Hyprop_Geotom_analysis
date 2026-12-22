from pathlib import Path
import shutil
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
    'axes.labelsize': 12,
    'axes.labelweight': 'bold',
    'axes.titlesize': 12.5,
    'axes.titleweight': 'bold',
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'legend.fontsize': 9.5,
    'axes.linewidth': 1.0,
    'figure.dpi': 300,
    'savefig.dpi': 300,
})

QP_STYLES = [
    ('qp4', 'qp4 (L3, z = 2.0 cm)', '#8B1A1A'),
    ('qp5', 'qp5 (L4, z = 1.0 cm)', '#E34A33'),
    ('qp6', 'qp6 (L3, z = 2.0 cm)', '#FC9272'),
]

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.0, 5.2), constrained_layout=True)

# Panel (a): ML7
df7 = pd.read_csv(DATA_DIR / 'ML7_serie_integrata.csv')
h_col = 'suzione_bottom_estesa_kpa'
for qp, label, color in QP_STYLES:
    col = f'rho25_{qp}'
    sub = df7[[h_col, col]].dropna()
    sub = sub[(sub[h_col] > 0) & (sub[col] > 0)]
    ax1.scatter(
        sub[h_col].values,
        1000.0 / sub[col].values,
        color=color,
        s=30,
        edgecolors='#222222',
        linewidths=0.45,
        label=label,
        zorder=3
    )

ax1.axvline(80.69, color='#111111', lw=1.6, ls='--', label='Interruption (h = 80.7 kPa)', zorder=4)
ax1.set_xscale('log')
ax1.set_yscale('log')
ax1.set_xlim(0.3, 200.0)
ax1.set_ylim(4.0, 30.0)
ax1.set_xlabel('Matric Suction h [kPa]', fontweight='bold')
ax1.set_ylabel('Apparent Electrical Conductivity [mS/m]', fontweight='bold')
ax1.set_title('(a) ML7: Loam (Premature Interruption)', fontweight='bold', pad=10)
ax1.grid(True, which='both', ls=':', lw=0.6, color='#CCCCCC', alpha=0.8)
ax1.legend(loc='lower left', frameon=True, framealpha=0.92, edgecolor='#CCCCCC')

# Panel (b): ML6
df6 = pd.read_csv(DATA_DIR / 'ML6_serie_integrata.csv')
for qp, label, color in QP_STYLES:
    col = f'rho25_{qp}'
    sub = df6[[h_col, col]].dropna()
    sub = sub[(sub[h_col] > 0) & (sub[col] > 0)]
    ax2.scatter(
        sub[h_col].values,
        1000.0 / sub[col].values,
        color=color,
        s=30,
        edgecolors='#222222',
        linewidths=0.45,
        label=label,
        zorder=3
    )

ax2.set_xscale('log')
ax2.set_yscale('log')
ax2.set_xlim(0.3, 1500.0)
ax2.set_ylim(40.0, 180.0)
ax2.set_xlabel('Matric Suction h [kPa]', fontweight='bold')
ax2.set_title('(b) ML6: Silty Clay (Suppressed Dynamic Range)', fontweight='bold', pad=10)
ax2.grid(True, which='both', ls=':', lw=0.6, color='#CCCCCC', alpha=0.8)
ax2.legend(loc='lower left', frameon=True, framealpha=0.92, edgecolor='#CCCCCC')

out1 = OUTPUT_DIR / 'figure_03_excluded_cores_ML7_ML6.png'
plt.savefig(out1, dpi=300)
plt.close()
print(f"Saved: {out1}")
