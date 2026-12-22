"""
generate_scaling_figures.py
===========================
Generates the publication-quality scaling figures for the paper across the N=8 calibrated suite:
1. figure_03_decoupling_vs_grain_size.png / D'_EHvsSaSiCl.png (3-panel: D'_EH vs Sand, Silt, Clay)
2. figure_03_decoupling_vs_grain_size_clean.png (Clean 3-panel: borderless circles, 3 group colors, black fit lines)
3. figure_04_universal_scaling_law.png / Suite.png (Single panel: D'_EH vs Total Fines)
4. figure_04_universal_scaling_law_clean.png (Clean single panel: 'Suite Scaling Law', black fit line)
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy import stats
import shutil

# Paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "output" / "tables"
OUTPUT_DIR_DATA = PROJECT_ROOT / "output" / "figures"

OUTPUT_DIR_DATA.mkdir(parents=True, exist_ok=True)

# Load data (Calibrated Suite N = 8)
tbl1 = pd.read_csv(DATA_DIR / "master_table_01_parameters.csv")
grain = pd.read_csv(DATA_DIR / "grain_size_distribution.csv")
df = pd.merge(tbl1, grain[['Sample_ID', 'Sand_pct', 'Silt_pct', 'Clay_pct']], on='Sample_ID')

# Define groups, styling, and color gradations for standard version across N=8
SAMPLE_CONFIG = {
    'Sand_R': {
        'group': 'Group 1',
        'color': '#20B2AA',      # Verde acqua
        'edgecolor': '#004D40',
        'marker': 's',
        'markersize': 135,
        'label': 'Sand_R'
    },
    'ML4': {
        'group': 'Group 2',
        'color': '#F4511E',      # Arancio bruciato
        'edgecolor': '#BF360C',
        'marker': '^',
        'markersize': 135,
        'label': 'ML4'
    },
    'ML3': {
        'group': 'Group 2',
        'color': '#E53935',      # Rosso corallo/vermiglio
        'edgecolor': '#B71C1C',
        'marker': 'D',
        'markersize': 115,
        'label': 'ML3'
    },
    'ML5': {
        'group': 'Group 2',
        'color': '#B71C1C',      # Rosso mattone profondo
        'edgecolor': '#4A0E17',
        'marker': 'h',
        'markersize': 135,
        'label': 'ML5'
    },
    'ML8': {
        'group': 'Group 3',
        'color': '#CE93D8',      # Lilla chiaro
        'edgecolor': '#4A148C',
        'marker': 'p',
        'markersize': 135,
        'label': 'ML8'
    },
    'ML1': {
        'group': 'Group 3',
        'color': '#AB47BC',      # Viola lilla medio
        'edgecolor': '#4A148C',
        'marker': 'v',
        'markersize': 135,
        'label': 'ML1'
    },
    'ML10': {
        'group': 'Group 3',
        'color': '#6A1B9A',      # Viola ametista intenso
        'edgecolor': '#1A0033',
        'marker': 'd',
        'markersize': 135,
        'label': 'ML10'
    },
    'ML9': {
        'group': 'Group 3',
        'color': '#311B92',      # Viola scuro imperiale
        'edgecolor': '#000000',
        'marker': 'o',
        'markersize': 145,
        'label': 'ML9'
    }
}

# Group mapping for clean version:
GROUP_COLORS_CLEAN = {
    'Group 1': '#20B2AA',
    'Group 2': '#F4511E',
    'Group 3': '#AB47BC'
}

# Typography & Global Matplotlib style
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['axes.edgecolor'] = '#1A1A1A'
plt.rcParams['axes.linewidth'] = 1.2
plt.rcParams['xtick.direction'] = 'out'
plt.rcParams['ytick.direction'] = 'out'
plt.rcParams['xtick.major.size'] = 5
plt.rcParams['ytick.major.size'] = 5
plt.rcParams['xtick.minor.size'] = 3
plt.rcParams['ytick.minor.size'] = 3

log_deh = np.log10(df['D_EH_prime'])


def _fmt_p(p_val: float) -> str:
    if p_val < 0.01:
        return "p < 0.01"
    if p_val < 0.05:
        return "p < 0.05"
    return f"p = {p_val:.2f}"


def plot_three_grain_size_panels(clean=False, show_labels=True, custom_suffix=None):
    """
    Figure 5: 3-panel plot D'_EH vs. Sand, Silt, Clay across N=8 calibrated cores.
    """
    fig, axes = plt.subplots(1, 3, figsize=(16, 5.5), sharey=True, dpi=300)
    fig.subplots_adjust(wspace=0.08, left=0.08, right=0.97, bottom=0.14, top=0.92)

    panels = [
        {
            'ax': axes[0],
            'col': 'Sand_pct',
            'xlabel': 'Sand Content [%]',
            'xlim': (-4, 108),
            'fit_color': 'black' if clean else '#2980B9',
            'panel_letter': '(a)',
            'offsets': {
                'Sand_R': (-3.5, 0.95, 'right'),
                'ML4': (0.0, 1.15, 'center'),
                'ML3': (0.0, 0.82, 'center'),
                'ML1': (2.2, 0.98, 'left'),
                'ML9': (0.0, 1.15, 'center'),
                'ML5': (0.0, 0.82, 'center'),
                'ML8': (0.0, 0.82, 'center'),
                'ML10': (0.0, 1.15, 'center')
            }
        },
        {
            'ax': axes[1],
            'col': 'Silt_pct',
            'xlabel': 'Silt Content [%]',
            'xlim': (-4, 76),
            'fit_color': 'black' if clean else '#27AE60',
            'panel_letter': '(b)',
            'offsets': {
                'Sand_R': (2.5, 0.95, 'left'),
                'ML4': (-1.8, 1.14, 'center'),
                'ML3': (2.2, 1.02, 'left'),
                'ML1': (0.0, 1.15, 'center'),
                'ML9': (0.0, 1.15, 'center'),
                'ML5': (0.0, 0.82, 'center'),
                'ML8': (0.0, 0.82, 'center'),
                'ML10': (0.0, 1.15, 'center')
            }
        },
        {
            'ax': axes[2],
            'col': 'Clay_pct',
            'xlabel': 'Clay Content [%]',
            'xlim': (-2, 48),
            'fit_color': 'black' if clean else '#8E44AD',
            'panel_letter': '(c)',
            'offsets': {
                'Sand_R': (1.8, 0.95, 'left'),
                'ML4': (1.8, 1.10, 'left'),
                'ML3': (0.0, 0.82, 'center'),
                'ML1': (0.0, 1.15, 'center'),
                'ML9': (0.0, 1.15, 'center'),
                'ML5': (0.0, 0.82, 'center'),
                'ML8': (0.0, 0.82, 'center'),
                'ML10': (0.0, 0.82, 'center')
            }
        }
    ]

    for p in panels:
        ax = p['ax']
        col = p['col']
        x = df[col].values
        y = df['D_EH_prime'].values
        y_log = log_deh.values

        # Linear regression on log10(D_EH')
        slope, intercept, r_val, p_val, std_err = stats.linregress(x, y_log)

        # Regression line
        x_fit = np.linspace(p['xlim'][0] + 1, p['xlim'][1] - 1, 200)
        y_fit = 10 ** (intercept + slope * x_fit)
        
        lbl = f"Exponential Fit\n$R^2 = {r_val**2:.2f}$ (${_fmt_p(p_val)}$)"
        ax.plot(x_fit, y_fit, color=p['fit_color'], linestyle='--', linewidth=2.0,
                label=lbl, zorder=2)

        # Plot data points
        for _, row in df.iterrows():
            sid = row['Sample_ID']
            cfg = SAMPLE_CONFIG[sid]
            px = row[col]
            py = row['D_EH_prime']

            if clean:
                pt_color = GROUP_COLORS_CLEAN[cfg['group']]
                ax.scatter(px, py, s=125, c=pt_color, marker='o',
                           edgecolors='none', zorder=4)
            else:
                ax.scatter(px, py, s=cfg['markersize'], c=cfg['color'], marker=cfg['marker'],
                           edgecolors=cfg['edgecolor'], linewidths=1.3, zorder=4)

            if show_labels:
                dx, dy_mult, ha = p['offsets'].get(sid, (1.5, 1.0, 'left'))
                ax.text(px + dx, py * dy_mult, sid, fontsize=9.5, fontweight='bold',
                        color='#1C2833', ha=ha, va='center', zorder=5)

        # Panel letter
        ax.text(0.04, 0.93, p['panel_letter'], transform=ax.transAxes,
                fontsize=13, fontweight='bold', color='#1C2833', zorder=6)

        # Panel aesthetics
        ax.set_yscale('log')
        ax.set_xlim(p['xlim'])
        ax.set_ylim(1.6, 50.0)
        ax.set_xlabel(p['xlabel'], fontsize=12, fontweight='bold', labelpad=8)
        ax.grid(True, which='both', color='#EAEDED', linestyle='-', linewidth=0.7, zorder=1)
        ax.tick_params(axis='both', which='major', labelsize=10.5)

        # Legend position
        loc = 'lower right' if p['col'] in ['Silt_pct', 'Clay_pct'] else 'upper right'
        leg = ax.legend(loc=loc, frameon=True, facecolor='white', edgecolor='#BDC3C7',
                        framealpha=0.92, fontsize=10, handlelength=2.2)
        leg.get_frame().set_boxstyle('round,pad=0.4')

    # Y-axis ticks and labels on left panel
    axes[0].set_ylabel(r"Decoupling Index $D_{EH}' = n_A'/m_{\mathrm{VG}}$",
                       fontsize=12, fontweight='bold', labelpad=8)
    axes[0].set_yticks([2, 3, 4, 5, 6, 10, 20, 30, 40])
    axes[0].get_yaxis().set_major_formatter(plt.ScalarFormatter())

    # Save outputs
    if custom_suffix is not None:
        suffix = custom_suffix
    else:
        suffix = "_clean" if clean else ""
    filename = f"figure_03_decoupling_vs_grain_size{suffix}.png"
    out_data = OUTPUT_DIR_DATA / filename
    
    fig.savefig(out_data, format='png', dpi=300, bbox_inches='tight')
    
    # Also save as D'_EHvsSaSiCl.png if standard version
    if not clean and custom_suffix is None:
        alt_data = OUTPUT_DIR_DATA / "D'_EHvsSaSiCl.png"
        shutil.copy2(out_data, alt_data)
        
    plt.close(fig)
    print(f"Saved: {out_data}")


def plot_single_fines_panel(clean=False, show_labels=True, custom_suffix=None):
    """
    Figure 6: Single panel plot D'_EH vs. Total Fines (Silt + Clay) across N=8 calibrated cores.
    """
    fig, ax = plt.subplots(figsize=(8.5, 6.0), dpi=300)
    fig.subplots_adjust(left=0.12, right=0.95, bottom=0.12, top=0.92)

    x = df['Fines_pct'].values
    y = df['D_EH_prime'].values
    y_log = log_deh.values

    # Linear regression on log10(D_EH')
    slope, intercept, r_val, p_val, std_err = stats.linregress(x, y_log)
    c0 = 10 ** intercept

    # Regression line
    x_fit = np.linspace(-3, 103, 200)
    y_fit = 10 ** (intercept + slope * x_fit)

    law_title = "Exponential Trend:" if clean else "Exponential Trend:"
    fit_color = 'black' if clean else '#0E6655'

    fit_label = (
        f"{law_title}\n"
        rf"$D_{{EH}}' = {c0:.3f} \cdot 10^{{{slope:.4f} \cdot (\% \mathrm{{Fines}})}}$" "\n"
        rf"$R^2 = {r_val**2:.2f}\ ({_fmt_p(p_val)})$"
    )
    ax.plot(x_fit, y_fit, color=fit_color, linestyle='--', linewidth=2.3,
            label=fit_label, zorder=2)

    offsets = {
        'Sand_R': (2.2, 0.95, 'left'),
        'ML4': (0.0, 0.82, 'center'),
        'ML3': (0.0, 1.15, 'center'),
        'ML1': (0.0, 1.15, 'center'),
        'ML9': (0.0, 1.15, 'center'),
        'ML5': (0.0, 0.82, 'center'),
        'ML8': (0.0, 0.82, 'center'),
        'ML10': (0.0, 1.15, 'center')
    }

    # Plot data points
    for _, row in df.iterrows():
        sid = row['Sample_ID']
        cfg = SAMPLE_CONFIG[sid]
        px = row['Fines_pct']
        py = row['D_EH_prime']

        if clean:
            pt_color = GROUP_COLORS_CLEAN[cfg['group']]
            ax.scatter(px, py, s=130, c=pt_color, marker='o',
                       edgecolors='none', zorder=4)
        else:
            ax.scatter(px, py, s=cfg['markersize'], c=cfg['color'], marker=cfg['marker'],
                       edgecolors=cfg['edgecolor'], linewidths=1.3, zorder=4)

        if show_labels:
            dx, dy_mult, ha = offsets.get(sid, (2.0, 1.0, 'left'))
            ax.text(px + dx, py * dy_mult, sid, fontsize=10.5, fontweight='bold',
                    color='#1C2833', ha=ha, va='center', zorder=5)

    # Aesthetics
    ax.set_yscale('log')
    ax.set_xlim(-5, 105)
    ax.set_ylim(1.6, 52.0)
    ax.set_xlabel("Fines Fraction (Silt + Clay Content) [%]", fontsize=12, fontweight='bold', labelpad=9)
    ax.set_ylabel(r"Decoupling Index $D_{EH}' = n_A'/m_{\mathrm{VG}}$",
                  fontsize=12, fontweight='bold', labelpad=9)
    ax.set_yticks([2, 3, 4, 5, 6, 10, 20, 30, 40, 50])
    ax.get_yaxis().set_major_formatter(plt.ScalarFormatter())
    ax.grid(True, which='both', color='#EAEDED', linestyle='-', linewidth=0.7, zorder=1)
    ax.tick_params(axis='both', which='major', labelsize=10.5)

    leg = ax.legend(loc='upper left', bbox_to_anchor=(0.02, 0.98), frameon=True,
                    facecolor='white', edgecolor='#BDC3C7', framealpha=0.92,
                    fontsize=10.5, handlelength=2.5)
    leg.get_frame().set_boxstyle('round,pad=0.5')

    # Save outputs
    if custom_suffix is not None:
        suffix = custom_suffix
    else:
        suffix = "_clean" if clean else ""
    filename = f"figure_04_universal_scaling_law{suffix}.png"
    out_data = OUTPUT_DIR_DATA / filename
    
    fig.savefig(out_data, format='png', dpi=300, bbox_inches='tight')
    
    # Also save as Suite.png if standard version
    if not clean and custom_suffix is None:
        alt_data = OUTPUT_DIR_DATA / "Suite.png"
        shutil.copy2(out_data, alt_data)
        
    plt.close(fig)
    print(f"Saved: {out_data}")


if __name__ == '__main__':
    print("Generating Figure 5 (Bivariate Grain Size Scaling across N=8)...")
    plot_three_grain_size_panels(clean=False, show_labels=True, custom_suffix=None)
    plot_three_grain_size_panels(clean=True, show_labels=False, custom_suffix="_clean")
    plot_three_grain_size_panels(clean=True, show_labels=True, custom_suffix="_fin")

    print("Generating Figure 6 (Suite Fines Scaling Law across N=8)...")
    plot_single_fines_panel(clean=False, show_labels=True, custom_suffix=None)
    plot_single_fines_panel(clean=True, show_labels=False, custom_suffix="_clean")
    plot_single_fines_panel(clean=True, show_labels=True, custom_suffix="_fin")

    print("All scaling figures generated successfully!")
