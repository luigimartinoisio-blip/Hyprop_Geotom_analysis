"""
generate_figure_06_boyd_benchmark_swrc.py
=========================================
Generates Figure 6 (2x2 multi-panel):
- Top panels (a, b): Benchmark comparison between Coupled 1-DOF Archie-van Genuchten
  formulation and Boyd et al. (2024a) unconstrained 2-DOF fit in dimensional space
  (sigma [mS/m] vs Matric Suction h [kPa]), with USDA ternary diagram insets.
- Bottom panels (c, d): Native Python plot of the experimental Soil Water Retention
  Curves (SWRC: Volumetric Water Content Theta [%] vs Soil Water Tension [hPa])
  exported from HYPROP LABROS SoilView (Evaluation-Retention Theta(pF) data points
  and Fitting-Retention Theta(pF) model curve), keeping the exact HYPROP axis extent
  (10^-3 to 10^7 hPa) and pF 4.2 vertical dashed line, with crisp readable axes.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import openpyxl
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
import matplotlib.image as mpimg

# Paths
PROJECT_DEH = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DEH / "data" / "processed" / "tabelle_campioni"
HYPROP_DIR = PROJECT_DEH / "data" / "raw" / "Measurement" / "Hyprop"
TERNARY_DIR = PROJECT_DEH / "output" / "figures" / "ternary_transparent"

OUTPUT_DEH_DIR = PROJECT_DEH / "output" / "figures" / "boyd_benchmark"
OUTPUT_DEH_DIR.mkdir(parents=True, exist_ok=True)

# Matplotlib Publication Styling
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
    "font.size": 10.5,
    "axes.labelsize": 11.5,
    "axes.titlesize": 12.0,
    "xtick.labelsize": 10.0,
    "ytick.labelsize": 10.0,
    "legend.fontsize": 9.2,
    "axes.linewidth": 1.0,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.minor.width": 0.6,
    "ytick.minor.width": 0.6,
    "xtick.major.size": 4.5,
    "ytick.major.size": 4.5,
    "xtick.minor.size": 2.5,
    "ytick.minor.size": 2.5,
    "figure.dpi": 300,
    "savefig.dpi": 300,
})

SAMPLE_CONFIGS = {
    'Sand_R': {
        'panel_top': '(a)',
        'panel_bot': '(c)',
        'title_top': '(a) Sand_R (Sand, 0.0% Fines)',
        'title_bot': r'(c) Sand_R — Retention $\Theta(h)$',
        'qps': ['qp4', 'qp6', 'qp5'],
        'alpha_vg': 0.1825,
        'n_vg': 8.395,
        'm_vg': 0.8809,
        'psi_aep': 5.48,
        'nA_prime': 1.840,
        'R2_coupled': 0.889,
        'ec_sat_c': 12.06716,
        'ec_res_c': 0.097688,
        'alpha_ec': 0.2049,
        'n_ec': 7.930,
        'm_ec': 1.0 - 1.0 / 7.930,
        'R2_boyd': 0.894,
        'ec_sat_b': 12.06716,
        'ec_res_b': 0.097688,
        'xlim_top': (0.1, 2000.0),
        'ylim_top': (-0.5, 18.0),
        'aep_y_pos': 3.5,
        'aep_x_factor': 0.78,
        'hyprop_xlsx': HYPROP_DIR / "Sand_R" / "260824_SandNWater.xlsx",
        'xlim_bot': (1e-4, 1e6),
        'ylim_bot': (0.0, 36.5),
        'pf42_y': 18.5,
        'ternary_png': TERNARY_DIR / "ternary_Sand_R.png",
    },
    'ML9': {
        'panel_top': '(b)',
        'panel_bot': '(d)',
        'title_top': '(b) ML9 (Silt Loam, 83.5% Fines)',
        'title_bot': r'(d) ML9 — Retention $\Theta(h)$',
        'qps': ['qp4', 'qp5'],
        'alpha_vg': 0.3732,
        'n_vg': 1.138,
        'm_vg': 0.1213,
        'psi_aep': 2.68,
        'nA_prime': 4.180,
        'R2_coupled': 0.979,
        'ec_sat_c': 27.96550,
        'ec_res_c': 1.354045,
        'alpha_ec': 0.3379,
        'n_ec': 1.663,
        'm_ec': 1.0 - 1.0 / 1.6626,
        'R2_boyd': 0.993,
        'ec_sat_b': 27.96550,
        'ec_res_b': 1.354045,
        'xlim_top': (0.1, 2000.0),
        'ylim_top': (-0.5, 33.0),
        'aep_y_pos': 12.0,
        'aep_x_factor': 0.78,
        'hyprop_xlsx': HYPROP_DIR / "ML9" / "260824_4B.xlsx",
        'xlim_bot': (1e-4, 1e6),
        'ylim_bot': (0.0, 44.5),
        'pf42_y': 22.5,
        'ternary_png': TERNARY_DIR / "ternary_ML9.png",
    }
}

COLOR_COUPLED  = "#1E824C"
COLOR_BOYD     = "#7570B3"
COLOR_AEP      = "#C0392B"
COLOR_OBS      = "#757575"
COLOR_OBS_EDGE = "#424242"
COLOR_SWRC_PTS = "#3B75AF"  # SoilView classic steel blue for experimental retention circles
COLOR_SWRC_FIT = "#111111"  # Crisp black for van Genuchten fitted curve

def load_dimensional_sample(sample_id, cfg):
    csv_file = DATA_DIR / f"{sample_id}_serie_integrata.csv"
    df = pd.read_csv(csv_file)
    h_col = "suzione_bottom_estesa_kpa"
    cols = [f"rho25_{qp}" for qp in cfg['qps']]
    sub = df[[h_col] + cols].dropna().copy()
    sub = sub[sub[h_col] > 0]
    for c in cols:
        sub = sub[sub[c] > 0]
    ec_mean = np.mean([1.0 / sub[c].values for c in cols], axis=0) * 1000.0
    h_obs = sub[h_col].values
    return h_obs, ec_mean

def load_hyprop_swrc(xlsx_path):
    wb = openpyxl.load_workbook(xlsx_path, data_only=True)
    ws_ev = wb["Evaluation-Retention Θ(pF)"]
    h_pts, th_pts = [], []
    for r in range(2, ws_ev.max_row + 1):
        h_val = ws_ev.cell(r, 1).value
        th_val = ws_ev.cell(r, 2).value
        if h_val is not None and th_val is not None:
            h_abs_hpa = abs(float(h_val))
            th_f = float(th_val)
            if h_abs_hpa >= 1e-3 and th_f >= 0.0:
                h_pts.append(h_abs_hpa / 10.0)  # Convert hPa -> kPa
                th_pts.append(th_f)

    ws_fit = wb["Fitting-Retention Θ(pF)"]
    h_fit, th_fit = [], []
    for r in range(2, ws_fit.max_row + 1):
        h_val = ws_fit.cell(r, 1).value
        th_val = ws_fit.cell(r, 2).value
        if h_val is not None and th_val is not None:
            h_fit.append(float(h_val) / 10.0)  # Convert hPa -> kPa
            th_fit.append(float(th_val))

    return np.array(h_pts), np.array(th_pts), np.array(h_fit), np.array(th_fit)

def style_axes(ax):
    ax.grid(True, which="major", linestyle=":", alpha=0.45, color="#B0BEC5")
    ax.grid(True, which="minor", linestyle=":", alpha=0.20, color="#ECEFF1")
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    ax.spines['top'].set_color('#888888')
    ax.spines['right'].set_color('#888888')
    ax.spines['left'].set_color('#333333')
    ax.spines['bottom'].set_color('#333333')

def plot_top_panel(ax, sample_id, cfg):
    h_obs, ec_obs = load_dimensional_sample(sample_id, cfg)
    h_dense = np.logspace(np.log10(cfg['xlim_top'][0]), np.log10(cfg['xlim_top'][1]), 600)

    se_dense = (1.0 + (cfg['alpha_vg'] * h_dense)**cfg['n_vg'])**(-cfg['m_vg'])
    ec_coupled = cfg['ec_res_c'] + (cfg['ec_sat_c'] - cfg['ec_res_c']) * (se_dense**cfg['nA_prime'])

    se_ec = (1.0 + (cfg['alpha_ec'] * h_dense)**cfg['n_ec'])**(-cfg['m_ec'])
    ec_boyd = cfg['ec_res_b'] + (cfg['ec_sat_b'] - cfg['ec_res_b']) * se_ec

    ax.scatter(
        h_obs, ec_obs,
        color=COLOR_OBS, s=28, alpha=0.85,
        edgecolors=COLOR_OBS_EDGE, linewidths=0.5,
        label="Experimental data", zorder=3
    )
    ax.plot(
        h_dense, ec_coupled,
        color=COLOR_COUPLED, lw=2.3, ls="-",
        label=rf"Coupled fit ($n_A'={cfg['nA_prime']:.2f}, R^2={cfg['R2_coupled']:.2f}$)",
        zorder=4
    )
    ax.plot(
        h_dense, ec_boyd,
        color=COLOR_BOYD, lw=2.1, ls="--",
        label=rf"Boyd fit ($n_{{\mathrm{{EC}}}}={cfg['n_ec']:.2f}, R^2={cfg['R2_boyd']:.2f}$)",
        zorder=5
    )
    ax.axvline(cfg['psi_aep'], color=COLOR_AEP, lw=1.3, ls="--", zorder=2)

    x_pos = cfg['psi_aep'] * cfg.get('aep_x_factor', 0.80)
    ax.text(
        x_pos, cfg['aep_y_pos'],
        r"$\psi_{\mathrm{AEP}}$",
        color=COLOR_AEP, fontsize=10.5, fontweight="bold",
        ha="right", va="center", zorder=6
    )

    ax.set_xscale("log")
    ax.set_xlim(cfg['xlim_top'])
    ax.set_ylim(cfg['ylim_top'])
    ax.set_xlabel("Matric Suction $h$ [kPa]")
    if sample_id == 'Sand_R':
        ax.set_ylabel(r"Electrical Conductivity $\sigma$ [mS/m]")
    else:
        ax.set_ylabel("")

    ax.set_title(cfg['title_top'], loc="left", fontsize=11.5, fontweight="bold", pad=10)
    style_axes(ax)
    ax.legend(loc="upper right", framealpha=0.92, edgecolor="#CCCCCC", fancybox=False, fontsize=8.8)

    # Add USDA ternary diagram inset
    if cfg['ternary_png'].exists():
        arr_img = mpimg.imread(str(cfg['ternary_png']))
        imagebox = OffsetImage(arr_img, zoom=0.095)
        ab = AnnotationBbox(
            imagebox, (0.86, 0.63),
            xycoords='axes fraction',
            frameon=False,
            zorder=7
        )
        ax.add_artist(ab)

def plot_bottom_panel(ax, sample_id, cfg):
    h_pts, th_pts, h_fit, th_fit = load_hyprop_swrc(cfg['hyprop_xlsx'])

    # Experimental HYPROP evaluation points (open blue circles like SoilView)
    ax.scatter(
        h_pts, th_pts,
        facecolors='none', edgecolors=COLOR_SWRC_PTS,
        s=32, linewidths=1.0,
        label="HYPROP data", zorder=3
    )

    # Fitted van Genuchten retention curve
    ax.plot(
        h_fit, th_fit,
        color=COLOR_SWRC_FIT, lw=2.0, ls="-",
        label=rf"van Genuchten fit ($n_{{\mathrm{{VG}}}}={cfg['n_vg']:.3f}$)",
        zorder=4
    )

    # Vertical dashed line at pF 4.2 (10^4.2 hPa = 1584.89 kPa)
    pf42_kpa = (10.0**4.2) / 10.0
    ax.axvline(pf42_kpa, color="#333333", lw=1.1, ls="--", zorder=2)
    ax.text(
        pf42_kpa * 1.45, cfg['pf42_y'],
        "pF 4.2",
        color="#222222", fontsize=9.5, fontweight="normal",
        ha="left", va="center", zorder=5
    )

    ax.set_xscale("log")
    ax.set_xlim(cfg['xlim_bot'])
    ax.set_ylim(cfg['ylim_bot'])
    ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1, 1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6])
    ax.set_xlabel("Matric Suction $h$ [kPa]")
    if sample_id == 'Sand_R':
        ax.set_ylabel(r"Volumetric Water Content $\theta$ [%]")
    else:
        ax.set_ylabel("")

    ax.set_title(cfg['title_bot'], loc="left", fontsize=11.5, fontweight="bold", pad=10)
    style_axes(ax)
    ax.legend(loc="upper right", framealpha=0.92, edgecolor="#CCCCCC", fancybox=False, fontsize=8.8)

def main():
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 9.2), dpi=300)

    for col_idx, (sid, cfg) in enumerate(SAMPLE_CONFIGS.items()):
        plot_top_panel(axes[0, col_idx], sid, cfg)
        plot_bottom_panel(axes[1, col_idx], sid, cfg)

    plt.tight_layout(h_pad=2.0, w_pad=1.8)

    out_deh = OUTPUT_DEH_DIR / "figure_boyd_benchmark_Sand_R_ML9_ret_curv.png"
    out_main = PROJECT_DEH / "output" / "figures" / "figure_boyd_benchmark_Sand_R_ML9_ret_curv.png"

    fig.savefig(out_deh, dpi=300, bbox_inches="tight")
    fig.savefig(out_main, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved: {out_deh}")
    print(f"Saved: {out_main}")

if __name__ == "__main__":
    main()
