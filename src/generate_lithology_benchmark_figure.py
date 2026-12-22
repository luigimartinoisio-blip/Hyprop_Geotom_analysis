"""
Script: generate_lithology_benchmark_figure.py
==============================================
Generates a multi-panel publication-grade boxplot figure comparing reciprocity errors
grouped by soil texture on a logarithmic vertical scale:
- Panel (a): Whole suite (All 10 tested cores, 60 horizontal qp, N=7,742)
- Panel (b1): Loams and silt loams (ML1, ML4, ML7, ML8, ML9)
- Panel (b2): Clay-rich soils (ML3, ML5, ML6, ML10)

Exported directly to JPG (300 DPI, white background, Word-ready), PNG, and PDF.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.ticker as mticker

# Paths
BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data" / "processed" / "tabelle_campioni"
FIG_DIR = BASE_DIR / "output" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

# Minimal rcParams
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 9.5,
    "axes.labelsize": 9.5,
    "axes.titlesize": 10.5,
    "xtick.labelsize": 9,
    "ytick.labelsize": 8.5,
    "axes.linewidth": 0.85,
    "xtick.major.width": 0.85,
    "ytick.major.width": 0.85,
    "xtick.major.size": 3.5,
    "ytick.major.size": 3.5,
})

# Subsets
all_samples = ['ML1', 'ML3', 'ML4', 'ML5', 'ML6', 'ML7', 'ML8', 'ML9', 'ML10', 'Sand_R']

litho_groups = [
    ("(b1) Loams and silt loams", ['ML1', 'ML4', 'ML7', 'ML8', 'ML9']),
    ("(b2) Clay-rich soils", ['ML3', 'ML5', 'ML6', 'ML10']),
]


def load_layer_arrays(samples):
    layer_errs = {'L1': [], 'L2': [], 'L3': [], 'L4': []}
    for s in samples:
        f = DATA_DIR / f"{s}_serie_integrata.csv"
        if not f.exists():
            continue
        df = pd.read_csv(f)
        layer_errs['L1'].extend(df['eps_qp1'].dropna().values)
        layer_errs['L2'].extend(np.concatenate([df['eps_qp2'].dropna().values, df['eps_qp3'].dropna().values]))
        layer_errs['L3'].extend(np.concatenate([df['eps_qp4'].dropna().values, df['eps_qp6'].dropna().values]))
        layer_errs['L4'].extend(df['eps_qp5'].dropna().values)
    # Clip exact zeros to 0.01% strictly for logarithmic display
    return [np.clip(np.array(layer_errs[k], dtype=float), 0.01, None) for k in ['L1', 'L2', 'L3', 'L4']]


layers = ['Layer 1', 'Layer 2', 'Layer 3', 'Layer 4']
colors = ['#52525B', '#A1A1AA', '#B91C1C', '#F87171']
flier_colors = ['#3F3F46', '#71717A', '#991B1B', '#DC2626']


def draw_boxplot(ax, data_list, title, ylabel, show_xticks=True):
    bp = ax.boxplot(
        data_list,
        positions=np.arange(1, 5),
        widths=0.46,
        patch_artist=True,
        showfliers=True,
        whis=1.5,
        medianprops=dict(color='#111111', linewidth=1.8),
        whiskerprops=dict(color='#1E293B', linewidth=1.05),
        capprops=dict(color='#1E293B', linewidth=1.05),
        flierprops=dict(marker='o', markersize=2.3, alpha=0.32, markeredgewidth=0),
    )
    for patch, fc, flc, flier in zip(bp['boxes'], colors, flier_colors, bp['fliers']):
        patch.set_facecolor(fc)
        patch.set_edgecolor('none')
        patch.set_linewidth(0)
        patch.set_alpha(0.95)
        flier.set_markerfacecolor(flc)

    ax.axhline(5.0, color='#991B1B', lw=1.3, linestyle='--', zorder=4)
    ax.set_yscale('log')
    ax.set_ylim(0.015, 300)
    ax.set_yticks([0.1, 1, 5, 10, 100])
    ax.get_yaxis().set_major_formatter(mticker.FuncFormatter(lambda y, _: f'{y:g}'))
    ax.set_ylabel(ylabel, fontsize=9.5)
    ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', pad=6)
    ax.set_xticks(np.arange(1, 5))
    ax.set_xticklabels(layers if show_xticks else [])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.yaxis.grid(True, which='major', linestyle=':', alpha=0.45, color='#94A3B8')
    ax.xaxis.grid(False)
    ax.set_axisbelow(True)


# Create Figure
fig = plt.figure(figsize=(10.0, 4.8), dpi=300)
gs = gridspec.GridSpec(2, 2, width_ratios=[1.15, 1.25], wspace=0.32, hspace=0.38)

ax_a = fig.add_subplot(gs[:, 0])
draw_boxplot(
    ax_a,
    load_layer_arrays(all_samples),
    "(a) Whole suite",
    r"Reciprocity Error $\varepsilon_{\mathrm{rec}}$ [%]",
    show_xticks=True,
)

for idx, (title, smps) in enumerate(litho_groups):
    ax = fig.add_subplot(gs[idx, 1])
    draw_boxplot(
        ax,
        load_layer_arrays(smps),
        title,
        r"$\varepsilon_{\mathrm{rec}}$ [%]",
        show_xticks=(idx == 1),
    )

# Save figures
out_jpg = FIG_DIR / "Layer_validation_by_lithology.jpg"
out_png = FIG_DIR / "Layer_validation_by_lithology.png"

fig.savefig(out_jpg, dpi=300, bbox_inches='tight', facecolor='white', pil_kwargs={'quality': 95})
fig.savefig(out_png, dpi=300, bbox_inches='tight', facecolor='white')
plt.close(fig)

print("Generated lithology boxplot figure successfully:")
print(f"JPG: {out_jpg}")
print(f"PNG: {out_png}")
