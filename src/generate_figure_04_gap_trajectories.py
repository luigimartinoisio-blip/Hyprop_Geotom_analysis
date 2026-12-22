"""
generate_figure_04_gap_trajectories.py
======================================
Generates publication-quality Figure 4 for Section 4.3:
Master panel of normalized electro-hydraulic desaturation trajectories [0, 1]
and visual GAP area across matric suction domain up to 10^4 kPa (10000 kPa).

Organizes the N=8 calibrated core suite strictly into the three diagnostic groups:
1. Synchronous Co-drainage (Sand_R)
2. Moderate Electro-Hydraulic Gap (ML4, ML3, ML5)
3. Pronounced Electro-Hydraulic Gap (ML8, ML1, ML10, ML9)

Balanced 4x3 Multi-Panel Layout:
- Row 1: Sand_R (col 0) + Master USDA Ternary Diagram (cols 1-2) + Progressive GAP Overlay (col 3)
- Row 2: ML4 (col 0) + ML3 (col 1) + ML5 (col 2) + D_EH' Clustering Bar Chart (col 3)
- Row 3: ML8 (col 0) + ML1 (col 1) + ML10 (col 2) + ML9 (col 3)

Outputs:
- output/figures/figure_04_gap_trajectories.png
- output/figures/figure_04_gap_trajectories_nobox.png
"""

import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
import mpltern
from mpltern.datasets import soil_texture_classes

# Publication styling
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10.5,
    "axes.labelsize": 11.5,
    "axes.titlesize": 12.0,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "legend.fontsize": 9.0,
    "axes.linewidth": 1.0,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.minor.width": 0.6,
    "ytick.minor.width": 0.6,
    "xtick.major.size": 4.0,
    "ytick.major.size": 4.0,
    "xtick.minor.size": 2.2,
    "ytick.minor.size": 2.2,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

# Paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "output" / "figures"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Calibrated Suite Samples (N = 8)
SAMPLES = {
    # Group 1: Synchronous Co-drainage
    'Sand_R': {
        'id': 'Sand_R',
        'group': 'Synchronous Co-drainage',
        'group_num': 1,
        'usda': 'Sand',
        'alpha_vg': 0.1825,
        'n_vg': 8.395,
        'm_vg': 0.8809,
        'nA_prime': 1.840,
        'D_EH_prime': 2.09,
        'R2': 0.889,
        'fines': 0.0,
        'sand': 100.0,
        'silt': 0.0,
        'clay': 0.0,
        'psi_aep': 5.48,
    },
    # Group 2: Moderate Electro-Hydraulic Gap
    'ML4': {
        'id': 'ML4',
        'group': 'Moderate Electro-Hydraulic Gap',
        'group_num': 2,
        'usda': 'Loam',
        'alpha_vg': 0.6434,
        'n_vg': 1.163,
        'm_vg': 0.1402,
        'nA_prime': 1.728,
        'D_EH_prime': 12.33,
        'R2': 0.927,
        'fines': 71.6,
        'sand': 28.4,
        'silt': 46.9,
        'clay': 24.7,
        'psi_aep': 1.55,
    },
    'ML3': {
        'id': 'ML3',
        'group': 'Moderate Electro-Hydraulic Gap',
        'group_num': 2,
        'usda': 'Clay Loam',
        'alpha_vg': 0.3783,
        'n_vg': 1.111,
        'm_vg': 0.0999,
        'nA_prime': 1.134,
        'D_EH_prime': 11.27,
        'R2': 0.961,
        'fines': 76.8,
        'sand': 23.2,
        'silt': 49.5,
        'clay': 27.3,
        'psi_aep': 2.64,
    },
    'ML5': {
        'id': 'ML5',
        'group': 'Moderate Electro-Hydraulic Gap',
        'group_num': 2,
        'usda': 'Silty Clay Loam',
        'alpha_vg': 0.0524,
        'n_vg': 1.239,
        'm_vg': 0.1929,
        'nA_prime': 1.853,
        'D_EH_prime': 9.61,
        'R2': 0.649,
        'fines': 85.0,
        'sand': 15.0,
        'silt': 53.5,
        'clay': 31.5,
        'psi_aep': 19.08,
    },
    # Group 3: Pronounced Electro-Hydraulic Gap
    'ML8': {
        'id': 'ML8',
        'group': 'Pronounced Electro-Hydraulic Gap',
        'group_num': 3,
        'usda': 'Silt Loam',
        'alpha_vg': 0.8555,
        'n_vg': 1.117,
        'm_vg': 0.1047,
        'nA_prime': 2.277,
        'D_EH_prime': 21.75,
        'R2': 0.955,
        'fines': 92.3,
        'sand': 7.7,
        'silt': 69.5,
        'clay': 22.8,
        'psi_aep': 1.17,
    },
    'ML1': {
        'id': 'ML1',
        'group': 'Pronounced Electro-Hydraulic Gap',
        'group_num': 3,
        'usda': 'Silt Loam',
        'alpha_vg': 0.2539,
        'n_vg': 1.120,
        'm_vg': 0.1071,
        'nA_prime': 2.859,
        'D_EH_prime': 26.72,
        'R2': 0.966,
        'fines': 79.3,
        'sand': 20.7,
        'silt': 53.1,
        'clay': 26.2,
        'psi_aep': 3.94,
    },
    'ML10': {
        'id': 'ML10',
        'group': 'Pronounced Electro-Hydraulic Gap',
        'group_num': 3,
        'usda': 'Silty Clay Loam',
        'alpha_vg': 0.2356,
        'n_vg': 1.159,
        'm_vg': 0.1372,
        'nA_prime': 3.633,
        'D_EH_prime': 26.48,
        'R2': 0.890,
        'fines': 93.2,
        'sand': 6.8,
        'silt': 60.2,
        'clay': 33.0,
        'psi_aep': 4.24,
    },
    'ML9': {
        'id': 'ML9',
        'group': 'Pronounced Electro-Hydraulic Gap',
        'group_num': 3,
        'usda': 'Silt Loam',
        'alpha_vg': 0.3732,
        'n_vg': 1.138,
        'm_vg': 0.1213,
        'nA_prime': 4.180,
        'D_EH_prime': 34.46,
        'R2': 0.979,
        'fines': 83.5,
        'sand': 16.5,
        'silt': 57.3,
        'clay': 26.2,
        'psi_aep': 2.68,
    },
}

# Colors
COLOR_SE    = "#1565C0"  # Dark Blue for Hydraulic SWRC
COLOR_EC    = "#1E824C"  # Forest Green for Coupled EC
COLOR_GAP   = "#80CBC4"  # Soft Mint/Teal for GAP area
COLOR_AEP   = "#C0392B"  # Crimson Red for Air Entry line

def plot_trajectory_panel(ax, d, letter, show_ylabel=True, show_info_box=False):
    h = np.logspace(-1, 4, 700)  # 0.1 to 10^4 kPa
    se = (1.0 + (d['alpha_vg'] * h)**d['n_vg'])**(-d['m_vg'])
    ec_norm = se**d['nA_prime']
    
    # 1. GAP area fill
    ax.fill_between(
        h, ec_norm, se,
        color=COLOR_GAP, alpha=0.55,
        label=r"GAP area",
        zorder=2
    )
    
    # 2. Hydraulic retention curve (blue)
    ax.plot(
        h, se,
        color=COLOR_SE, lw=2.1, ls="-",
        label=rf"Hydraulic $S_e(h)$ ($n_{{\mathrm{{VG}}}}={d['n_vg']:.3f}$)",
        zorder=4
    )
    
    # 3. Coupled geoelectrical curve (green)
    ax.plot(
        h, ec_norm,
        color=COLOR_EC, lw=2.1, ls="-",
        label=rf"Coupled EC ($n_A'={d['nA_prime']:.2f}$)",
        zorder=5
    )
    
    # 4. Air entry vertical line (red dashed)
    ax.axvline(
        d['psi_aep'],
        color=COLOR_AEP, lw=1.3, ls="--",
        label=rf"Air Entry $\psi_{{\mathrm{{AEP}}}}={d['psi_aep']:.2f}\text{{ kPa}}$",
        zorder=3
    )
    
    # Axes limits and scales
    ax.set_xscale("log")
    ax.set_xlim(0.1, 10000.0)
    ax.set_ylim(-0.02, 1.05)
    
    # Ticks
    ax.set_xticks([0.1, 1, 10, 100, 1000, 10000])
    ax.set_xticklabels(['0.1', '1', '10', '100', r'$10^3$', r'$10^4$'])
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    
    if show_ylabel:
        ax.set_ylabel(r"Normalized $S_e,\ \mathrm{EC}_{\mathrm{norm}}$ [-]", fontsize=10.5, fontweight='bold')
    else:
        ax.set_ylabel("")
        
    ax.set_xlabel(r"Matric Suction $h$ [kPa]", fontsize=10.5, fontweight='bold')
    
    # Title
    title_text = f"({letter}) {d['id']} — {d['usda']}"
    ax.set_title(title_text, fontsize=10.8, pad=8)
    
    # Grid
    ax.grid(True, which="major", ls=":", color="#D6D6D6", lw=0.7, zorder=1)
    ax.grid(True, which="minor", ls=":", color="#EEEEEE", lw=0.4, zorder=1)
    
    # Legend
    leg_loc = "lower left" if letter in ('f', 'i') else "upper right"
    leg = ax.legend(loc=leg_loc, framealpha=0.92, facecolor="#FAFAFA", edgecolor="#CCCCCC", handlelength=1.4)
    leg.get_frame().set_linewidth(0.6)
    
    # Bottom-left text box: Textural composition (optional)
    if show_info_box:
        info_box = (
            f"Texture: Sa {d['sand']:.1f}% | Si {d['silt']:.1f}% | Cl {d['clay']:.1f}%\n"
            f"Fines: {d['fines']:.1f}%  |  $R^2 = {d['R2']:.3f}$"
        )
        ax.text(
            0.035, 0.055, info_box,
            transform=ax.transAxes,
            fontsize=8.8,
            verticalalignment='bottom',
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#F8F9FA', edgecolor='#BDC3C7', lw=0.7, alpha=0.94),
            zorder=6
        )

def plot_comparison_panel(ax):
    """Synthetic comparison overlay showing the three group regimes on one plot."""
    h = np.logspace(-1, 4, 700)
    
    # 1. Sand_R (Group 1)
    s1 = SAMPLES['Sand_R']
    se1 = (1.0 + (s1['alpha_vg'] * h)**s1['n_vg'])**(-s1['m_vg'])
    ec1 = se1**s1['nA_prime']
    
    # 2. ML4 (Group 2)
    s2 = SAMPLES['ML4']
    se2 = (1.0 + (s2['alpha_vg'] * h)**s2['n_vg'])**(-s2['m_vg'])
    ec2 = se2**s2['nA_prime']
    
    # 3. ML9 (Group 3)
    s3 = SAMPLES['ML9']
    se3 = (1.0 + (s3['alpha_vg'] * h)**s3['n_vg'])**(-s3['m_vg'])
    ec3 = se3**s3['nA_prime']
    
    # Shading GAP: from widest (Group 3) to intermediate (Group 2) to narrowest (Group 1)
    ax.fill_between(h, ec3, se3, color='#BB8FCE', alpha=0.38, label='Group 3 GAP (ML9)')
    ax.fill_between(h, ec2, se2, color='#F5B041', alpha=0.45, label='Group 2 GAP (ML4)')
    ax.fill_between(h, ec1, se1, color=COLOR_GAP, alpha=0.70, label='Group 1 GAP (Sand_R)')
    
    # Curves
    ax.plot(h, se1, color='#2980B9', lw=2.0, ls='-', label=r'Sand_R: $S_e(h)$')
    ax.plot(h, ec1, color='#1E824C', lw=1.8, ls='--', label=r'Sand_R: $\mathrm{EC}_{\mathrm{norm}}$')
    
    ax.plot(h, se2, color='#D35400', lw=2.0, ls='-', label=r'ML4: $S_e(h)$')
    ax.plot(h, ec2, color='#E67E22', lw=2.0, ls=':', label=r'ML4: $\mathrm{EC}_{\mathrm{norm}}$')
    
    ax.plot(h, se3, color='#8E44AD', lw=2.2, ls='-', label=r'ML9: $S_e(h)$')
    ax.plot(h, ec3, color='#C0392B', lw=2.2, ls=':', label=r'ML9: $\mathrm{EC}_{\mathrm{norm}}$')
    
    ax.set_xscale("log")
    ax.set_xlim(0.1, 10000.0)
    ax.set_ylim(-0.02, 1.05)
    ax.set_xticks([0.1, 1, 10, 100, 1000, 10000])
    ax.set_xticklabels(['0.1', '1', '10', '100', r'$10^3$', r'$10^4$'])
    ax.set_yticks([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xlabel(r"Matric Suction $h$ [kPa]", fontsize=10.5, fontweight='bold')
    ax.set_ylabel(r"Normalized $S_e,\ \mathrm{EC}_{\mathrm{norm}}$ [-]", fontsize=10.5, fontweight='bold')
    
    ax.set_title(r"(c) Progressive Broadening of Visual GAP", fontsize=10.8, pad=8)
    
    ax.grid(True, which="major", ls=":", color="#D6D6D6", lw=0.7, zorder=1)
    ax.grid(True, which="minor", ls=":", color="#EEEEEE", lw=0.4, zorder=1)
    leg = ax.legend(loc="upper right", fontsize=8.0, framealpha=0.92, facecolor="#FAFAFA", edgecolor="#CCCCCC", handlelength=1.3)
    leg.get_frame().set_linewidth(0.6)

def plot_ternary_panel(ax):
    """Draws the USDA Soil Textural Classification directly in mpltern with large readable sample labels."""
    ticks = [10, 20, 30, 40, 50, 60, 70, 80, 90]
    for val in ticks:
        ax.plot([val, val], [0, 100 - val], [100 - val, 0],
                color='#888888', linestyle=':', linewidth=0.55, alpha=0.35, zorder=1)
        ax.plot([0, 100 - val], [val, val], [100 - val, 0],
                color='#888888', linestyle=':', linewidth=0.55, alpha=0.35, zorder=1)
        ax.plot([0, 100 - val], [100 - val, 0], [val, val],
                color='#888888', linestyle=':', linewidth=0.55, alpha=0.35, zorder=1)

    for class_name, pts in soil_texture_classes.items():
        poly_pts = pts + [pts[0]]
        clay_coords = [p[0] for p in poly_pts]
        sand_coords = [p[1] for p in poly_pts]
        silt_coords = [p[2] for p in poly_pts]
        ax.plot(clay_coords, sand_coords, silt_coords,
                color='#111111', linewidth=1.15, linestyle='-', zorder=3)

    ax.taxis.set_ticks([])
    ax.laxis.set_ticks([])
    ax.raxis.set_ticks([])
    ax.grid(False)
    ax.set_tlabel('')
    ax.set_llabel('')
    ax.set_rlabel('')

    for spine in ax.spines.values():
        spine.set_linewidth(1.3)
        spine.set_color('#111111')

    # Vertex labels (Clay, Sand, Silt)
    ax.text(101.5, -0.75, -0.75, 'Clay', fontsize=11.5, fontweight='bold', color='#000000',
            ha='center', va='bottom', clip_on=False, zorder=25)
    ax.text(0.0, 103.0, -3.0, 'Sand', fontsize=11.5, fontweight='bold', color='#000000',
            ha='right', va='center', clip_on=False, zorder=25)
    ax.text(0.0, -3.0, 103.0, 'Silt', fontsize=11.5, fontweight='bold', color='#000000',
            ha='left', va='center', clip_on=False, zorder=25)

    table_path = PROJECT_ROOT / "output" / "tables" / "grain_size_distribution.csv"
    df = pd.read_csv(table_path)
    valid_ids = ['Sand_R', 'ML7', 'ML4', 'ML3', 'ML1', 'ML9', 'ML5', 'ML8', 'ML10', 'ML6']
    df_paper = df[df['Sample_ID'].isin(valid_ids)].copy()

    # 2D Cartesian offsets (dx, dy, ha, va) converted via exact ternary basis:
    # dc = dy, ds = -0.5*dy - dx, dz = -0.5*dy + dx
    label_xy_offsets = {
        'Sand_R': (2.5, 0.8, 'left', 'bottom'),
        'ML7':    (0.0, -3.2, 'center', 'top'),
        'ML4':    (-3.2, -2.8, 'center', 'top'),
        'ML3':    (-3.8, 2.5, 'center', 'bottom'),
        'ML1':    (-2.6, -3.4, 'center', 'top'),
        'ML9':    (3.2, -3.4, 'center', 'top'),
        'ML5':    (-1.8, 2.8, 'center', 'bottom'),
        'ML10':   (2.2, 2.8, 'center', 'bottom'),
        'ML8':    (0.5, -3.2, 'center', 'top'),
        'ML6':    (0.0, 2.8, 'center', 'bottom'),
    }

    halo = [pe.withStroke(linewidth=2.6, foreground='white')]

    for _, row in df_paper.iterrows():
        sid = row['Sample_ID']
        c = row['Clay_pct']
        s = row['Sand_pct']
        z = row['Silt_pct']
        dx, dy, ha, va = label_xy_offsets[sid]
        dc = dy
        ds = -0.5 * dy - dx
        dz = -0.5 * dy + dx

        if sid == 'Sand_R':
            pt_c, pt_s, pt_z = 0.6, 98.8, 0.6
            ax.plot(pt_c, pt_s, pt_z, marker='o', markersize=7.5, color='#2ca02c',
                    markeredgecolor='black', markeredgewidth=1.0, zorder=15, clip_on=False)
            ax.text(pt_c + dc, pt_s + ds, pt_z + dz, sid, fontsize=10.8, fontweight='bold',
                    color='#000000', ha=ha, va=va, zorder=20, clip_on=False, path_effects=halo)
        else:
            ax.plot(c, s, z, marker='o', markersize=7.5, color='#1f77b4',
                    markeredgecolor='black', markeredgewidth=1.0, zorder=10, clip_on=False)
            ax.text(c + dc, s + ds, z + dz, sid, fontsize=10.8, fontweight='bold',
                    color='#000000', ha=ha, va=va, zorder=20, clip_on=False, path_effects=halo)

    ax.set_title(r"(b) USDA Soil Textural Classification", fontsize=10.8, pad=22)

def generate_layout_4x3(show_info_boxes=False, filename="figure_04_gap_trajectories.png"):
    """
    Balanced 4x3 multi-panel layout across the N=8 calibrated core suite:
    Row 0: Banner 1 (Synchronous Co-drainage & Diagnostic Overview)
    Row 1: Sand_R (col 0) + USDA Diagram (cols 1-2) + Progressive GAP Overlay (col 3)
    Row 2: Banner 2 (Group 2: Moderate GAP)
    Row 3: ML4 (col 0) + ML3 (col 1) + ML5 (col 2) + D_EH' Clusters Bar Chart (col 3)
    Row 4: Banner 3 (Group 3: Pronounced GAP)
    Row 5: ML8 (col 0) + ML1 (col 1) + ML10 (col 2) + ML9 (col 3)
    """
    fig = plt.figure(figsize=(20, 15.8))
    
    # 6 rows in GridSpec: alternating banner rows and subplot rows (no global suptitle)
    gs = fig.add_gridspec(
        nrows=6, ncols=4,
        height_ratios=[0.05, 1.0, 0.05, 1.0, 0.05, 1.0],
        top=0.975, bottom=0.045, left=0.055, right=0.98,
        hspace=0.35, wspace=0.22
    )
    
    # Banner 1
    ax_b1 = fig.add_subplot(gs[0, :])
    ax_b1.axis('off')
    ax_b1.text(0.0, 0.5, "  GROUP 1: SYNCHRONOUS CO-DRAINAGE & DIAGNOSTIC OVERVIEW  ", 
               va='center', ha='left', fontsize=11.5, fontweight='bold', color="#1B4F72",
               bbox=dict(boxstyle="square,pad=0.32", facecolor="#EBF5FB", edgecolor="#AED6F1", lw=1.2))
               
    # Row 1, Col 0: Sand_R (Panel a)
    ax_a = fig.add_subplot(gs[1, 0])
    plot_trajectory_panel(ax_a, SAMPLES['Sand_R'], 'a', show_ylabel=True, show_info_box=show_info_boxes)
    
    # Row 1, Cols 1-2: Master USDA Textural Diagram (Panel b, spanning 2 cols)
    ax_b = fig.add_subplot(gs[1, 1:3], projection='ternary')
    plot_ternary_panel(ax_b)
    
    # Row 1, Col 3: Progressive GAP Overlay (Panel c)
    ax_c = fig.add_subplot(gs[1, 3])
    plot_comparison_panel(ax_c)
    
    # Banner 2
    ax_b2 = fig.add_subplot(gs[2, :])
    ax_b2.axis('off')
    ax_b2.text(0.0, 0.5, r"  GROUP 2: MODERATE ELECTRO-HYDRAULIC GAP  (9.61 $\leq$ $D_{EH}'$ $\leq$ 12.33  |  $n_A'$ $\approx$ 1.13 to 1.85)  ", 
               va='center', ha='left', fontsize=11.5, fontweight='bold', color="#B9770E",
               bbox=dict(boxstyle="square,pad=0.32", facecolor="#FEF9E7", edgecolor="#F5B041", lw=1.2))
               
    # Row 2 Panels: Group 2 (ML4, ML3, ML5)
    ax_d = fig.add_subplot(gs[3, 0])
    plot_trajectory_panel(ax_d, SAMPLES['ML4'], 'd', show_ylabel=True, show_info_box=show_info_boxes)
    
    ax_e = fig.add_subplot(gs[3, 1])
    plot_trajectory_panel(ax_e, SAMPLES['ML3'], 'e', show_ylabel=False, show_info_box=show_info_boxes)
    
    ax_f = fig.add_subplot(gs[3, 2])
    plot_trajectory_panel(ax_f, SAMPLES['ML5'], 'f', show_ylabel=False, show_info_box=show_info_boxes)
    
    # Row 2, Col 3: Decoupling Index Bar Chart (Panel g)
    ax_g = fig.add_subplot(gs[3, 3])
    # Ordered by ascending D_EH' across calibrated suite (N = 8)
    sample_ids = ['Sand_R', 'ML5', 'ML3', 'ML4', 'ML8', 'ML10', 'ML1', 'ML9']
    deh_vals = [SAMPLES[s]['D_EH_prime'] for s in sample_ids]
    colors = ['#2980B9'] + ['#E67E22']*3 + ['#8E44AD']*4
    
    bars = ax_g.bar(range(len(sample_ids)), deh_vals, color=colors, edgecolor='#2C3E50', lw=0.7, width=0.65)
    ax_g.set_xticks(range(len(sample_ids)))
    ax_g.set_xticklabels(sample_ids, rotation=45, ha='right', fontsize=9.5)
    ax_g.set_ylabel(r"Decoupling Index $D_{EH}'$ [-]", fontsize=10.5, fontweight='bold')
    ax_g.set_title(r"(g) $D_{EH}'$ Groups across Calibrated Suite", fontsize=10.8, pad=8)
    ax_g.grid(True, axis='y', ls=':', color='#D6D6D6', lw=0.7)
    
    for bar in bars:
        yval = bar.get_height()
        ax_g.text(bar.get_x() + bar.get_width()/2.0, yval + 0.8, f"{yval:.1f}", ha='center', va='bottom', fontsize=8.5, fontweight='bold')
    ax_g.set_ylim(0, 42)
    
    g1_p = patches.Patch(color='#2980B9', label='Group 1 (Co-drainage)')
    g2_p = patches.Patch(color='#E67E22', label='Group 2 (Moderate GAP)')
    g3_p = patches.Patch(color='#8E44AD', label='Group 3 (Pronounced GAP)')
    ax_g.legend(handles=[g1_p, g2_p, g3_p], loc='upper left', fontsize=8.5, framealpha=0.9)
    
    # Banner 3
    ax_b3 = fig.add_subplot(gs[4, :])
    ax_b3.axis('off')
    ax_b3.text(0.0, 0.5, r"  GROUP 3: PRONOUNCED ELECTRO-HYDRAULIC GAP  (21.75 $\leq$ $D_{EH}'$ $\leq$ 34.46  |  $n_A'$ $\approx$ 2.28 to 4.18)  ", 
               va='center', ha='left', fontsize=11.5, fontweight='bold', color="#7D3C98",
               bbox=dict(boxstyle="square,pad=0.32", facecolor="#F4ECF7", edgecolor="#D2B4DE", lw=1.2))
               
    # Row 3 Panels: Group 3 (ML8, ML1, ML10, ML9)
    ax_h = fig.add_subplot(gs[5, 0])
    plot_trajectory_panel(ax_h, SAMPLES['ML8'], 'h', show_ylabel=True, show_info_box=show_info_boxes)
    
    ax_i = fig.add_subplot(gs[5, 1])
    plot_trajectory_panel(ax_i, SAMPLES['ML1'], 'i', show_ylabel=False, show_info_box=show_info_boxes)
    
    ax_j = fig.add_subplot(gs[5, 2])
    plot_trajectory_panel(ax_j, SAMPLES['ML10'], 'j', show_ylabel=False, show_info_box=show_info_boxes)
    
    ax_k = fig.add_subplot(gs[5, 3])
    plot_trajectory_panel(ax_k, SAMPLES['ML9'], 'k', show_ylabel=False, show_info_box=show_info_boxes)
    
    def safe_savefig(figure, target_path, dpi=300):
        import os, time, shutil
        target_path = Path(target_path)
        tmp_path = target_path.with_name(f"{target_path.stem}_tmp_{os.getpid()}{target_path.suffix}")
        figure.savefig(tmp_path, dpi=dpi)
        for attempt in range(6):
            try:
                if target_path.exists():
                    try:
                        target_path.unlink()
                    except Exception:
                        pass
                shutil.move(str(tmp_path), str(target_path))
                print(f"Saved: {target_path}")
                return
            except Exception as e:
                time.sleep(0.4)
        shutil.copy2(str(tmp_path), str(target_path))
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except Exception:
                pass
        print(f"Saved: {target_path}")
        
    out_path = OUTPUT_DIR / filename
    safe_savefig(fig, out_path, dpi=300)
    
    plt.close(fig)

if __name__ == "__main__":
    print("Generating Figure 4 (4x3 Balanced Layout for N=8 Suite)...")
    # 1. Version without texture info boxes (embedded in manuscript.md)
    generate_layout_4x3(show_info_boxes=False, filename="figure_04_gap_trajectories_nobox.png")
    
    # 2. Standard version with texture info boxes
    generate_layout_4x3(show_info_boxes=True, filename="figure_04_gap_trajectories.png")
    
    print("Figure 4 generation complete!")
