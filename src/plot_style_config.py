"""
Scientific Figure Style Guide and Design System Module
======================================================
Publication-Grade Visual Standardization for Integrated Hydrogeophysical Analysis.
Designed for high-impact journals: Nature Geoscience, Water Resources Research, Geophysics.

This module provides:
1. Global semantic color palettes (Colorblind-safe, WCAG AAA compliant, Okabe-Ito & ColorBrewer).
2. Standardized typography hierarchy and figure dimensions (Nature 1-col, 1.5-col, 2-col).
3. Matplotlib rcParams styling engine (`set_publication_style`).
4. Two-tier hierarchical header and subtitle formatting helpers.
5. Standardized metadata annotation boxes (Textural, Mineralogical, and Model Parameter cards).
6. Phase-specific graphical templates for Phases 00 through 06.
"""

from typing import Dict, Any, Tuple, Optional, List, Union
import numpy as np
import matplotlib as mpl
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.patheffects as pe
from matplotlib.ticker import AutoMinorLocator, LogLocator, NullFormatter, ScalarFormatter

# ==============================================================================
# 1. SEMANTIC COLOR PALETTES & DESIGN CONSTANTS
# ==============================================================================

PALETTES: Dict[str, Dict[str, str]] = {
    # Hydraulic / Water Retention Domain (Deep Blues, Cyans)
    "HYDRAULIC": {
        "primary": "#1B365D",       # Deep Navy (Primary retention Se)
        "secondary": "#205493",     # Cobalt Blue (Experimental theta)
        "accent": "#4A90E2",        # Light Steel Blue (Confidence interval / bounds)
        "fill": "#E1EEF6",          # Subtle Water Fill (alpha background)
        "air_entry": "#028090",     # Deep Teal (psi_AEP vertical threshold)
        "text": "#0C2340",          # Dark Navy Text
    },
    # Geoelectrical / Electrical Conductivity Domain (Warm Ambers, Charcoal)
    "GEOELECTRIC": {
        "obs_primary": "#222222",   # Dark Charcoal (Observed EC points)
        "obs_secondary": "#555555", # Medium Charcoal (Secondary quadripoles)
        "obs_fill": "#F0F0F0",      # Point Facecolor Fill
        "accent_orange": "#D95F02", # Vermilion / Amber (Key geoelectrical highlight)
        "sigma_sat": "#B35806",     # Raw Amber (EC_sat asymptotic line)
        "sigma_res": "#7F3B08",     # Burnt Umber (EC_res asymptotic line)
    },
    # Archie / Coupled van Genuchten-Archie Fit Domain (Forest / Emerald Greens)
    "ARCHIE": {
        "primary": "#1E824C",       # Deep Forest Green (Coupled fit curve)
        "secondary": "#2CA02C",     # Vibrant Emerald Green (Benchmark Layer 4)
        "accent": "#009E73",        # Sea Green (Alternative Archie)
        "fill": "#D4EFDF",          # Soft Green Shading
        "dashed": "#145A32",        # Dark Pine Green
    },
    # Boyd (2024) Empirical Formulation Domain (Royal Purples / Violets)
    "BOYD": {
        "primary": "#7570B3",       # Royal Slate Purple (Boyd empirical fit curve)
        "secondary": "#8E44AD",     # Rich Violet (psi_EC geoelectrical air entry)
        "accent": "#9467BD",        # Medium Violet (Plateau boundary)
        "fill": "#E8DAEF",          # Lavender Tint Fill
        "dashed": "#5B2C6F",        # Dark Eggplant
    },
    # Tortuosity Gap / Residuals Domain
    "GAP": {
        "area_fill": "#00A896",     # Muted Teal Area Shading (alpha = 0.22)
        "area_edge": "#028090",     # Dark Teal Boundary
        "positive": "#2E7D32",      # Positive Residuals
        "negative": "#C0392B",      # Negative Residuals / Deviation
        "highlight": "#E69F00",     # Amber Highlight for Extreme Gap
    },
    # Diagnostic Plateau Regimes (Phase 03 Screening)
    "REGIMES": {
        "regime_1": "#2E7D32",      # Regime 1: Canonical Synchronous (Lambda <= 1.50) -> Forest Green
        "regime_2": "#E67E22",      # Regime 2: Transition / L4 Benchmark (1.50 < Lambda <= 3.00) -> Amber
        "regime_3": "#C0392B",      # Regime 3: EDL Dominance / Delayed (Lambda > 3.00) -> Crimson
        "indeterminate": "#7F8C8D", # Neutral Gray
    },
    # Quadripole Categories & Geometric Rings
    "LAYERS": {
        "Upper_L1": "#7F7F7F",      # Ring 1 (z = 4.0 cm, 0°) - Medium Gray
        "Upper_L2_0": "#595959",    # Ring 2 (z = 3.0 cm, 0°) - Slate Gray
        "Upper_L2_90": "#333333",   # Ring 2 (z = 3.0 cm, 90°) - Charcoal
        "Lower_L3_0": "#CD5C5C",    # Ring 3 (z = 2.0 cm, 0°) - Indian Red
        "Lower_L3_90": "#B22222",   # Ring 3 (z = 2.0 cm, 90°) - Firebrick
        "Lower_L4_0": "#800000",    # Ring 4 (z = 1.0 cm, 0°) - Maroon / Dark Burgundy (Benchmark)
        "Macro_Upper": "#A0522D",   # Macro Upper Geometric Mean - Sienna
        "Macro_Lower": "#8B0000",   # Macro Lower Geometric Mean - Dark Red
        "Dipole": "#1B365D",        # Vertical Dipole-Dipole - Navy Blue
        "Wenner": "#2E7D32",        # Vertical Wenner - Dark Green
    },
    # Phase 06 Textural & Mineralogical Governing Vectors (USDA Ternary)
    "VECTORS": {
        "vector_k": "#D55E00",       # Vector K: Silt-driven Pore Polydispersity Gradient (Vermilion)
        "vector_ec_res": "#CC79A7",  # Vector EC_res: Clay / Smectite Surface Conduction Gradient (Reddish Purple)
        "vector_archie": "#0072B2",  # Vector Archie: Monodisperse Clean Sand Anchor Pole (Deep Blue)
    }
}

# Standardized Journal Figure Dimensions (Width in inches)
FIGURE_WIDTHS: Dict[str, float] = {
    "single_col": 3.54,   # 90 mm (1-column Nature / WRR / Geophysics)
    "one_half_col": 5.51, # 140 mm (1.5-column)
    "double_col": 7.48,   # 190 mm (2-column full-width)
    "master_grid": 11.50, # Full-width multi-sample dashboard
    "full_page": 12.50,   # Full page landscape overview
}

# Standardized Typographic Hierarchy (Font Sizes in Points)
FONT_SIZES: Dict[str, float] = {
    "suptitle": 13.0,       # Main Figure Super-Title (Bold)
    "title": 11.5,          # Panel Main Title (Bold)
    "subtitle": 9.5,        # Informative Subtitle with Key Parameters (Regular/Italic)
    "panel_label": 12.0,    # Panel Identifiers '(a)', '(b)', '(c)' (Bold)
    "axis_title": 10.5,     # Axis Labels (Semi-bold, explicit units)
    "axis_tick": 9.0,       # Major & Minor Tick Labels
    "legend": 8.5,          # Legend Items
    "annotation": 8.0,      # In-plot callouts & thresholds
    "metadata_box": 8.0,    # Discrete Textural/Mineralogical Cards
    "subscript": 7.0,       # Subscripts & Secondary Details
}

# Quadripole Metadata Registry
QP_METADATA: Dict[str, Dict[str, Any]] = {
    "qp1": {"ring": 1, "z_cm": 4.0, "angle": 0, "cat": "Upper", "color": PALETTES["LAYERS"]["Upper_L1"], "label": "qp1 (L1, z=4.0 cm, 0°)"},
    "qp2": {"ring": 2, "z_cm": 3.0, "angle": 0, "cat": "Upper", "color": PALETTES["LAYERS"]["Upper_L2_0"], "label": "qp2 (L2, z=3.0 cm, 0°)"},
    "qp3": {"ring": 2, "z_cm": 3.0, "angle": 90, "cat": "Upper", "color": PALETTES["LAYERS"]["Upper_L2_90"], "label": "qp3 (L2, z=3.0 cm, 90°)"},
    "qp4": {"ring": 3, "z_cm": 2.0, "angle": 0, "cat": "Lower", "color": PALETTES["LAYERS"]["Lower_L3_0"], "label": "qp4 (L3, z=2.0 cm, 0°)"},
    "qp6": {"ring": 3, "z_cm": 2.0, "angle": 90, "cat": "Lower", "color": PALETTES["LAYERS"]["Lower_L3_90"], "label": "qp6 (L3, z=2.0 cm, 90°)"},
    "qp5": {"ring": 4, "z_cm": 1.0, "angle": 0, "cat": "Lower", "color": PALETTES["LAYERS"]["Lower_L4_0"], "label": "qp5 (L4, z=1.0 cm, 0° - Benchmark)"},
    "geom_upper": {"ring": 1.5, "z_cm": 3.5, "angle": None, "cat": "Upper", "color": PALETTES["LAYERS"]["Macro_Upper"], "label": "Macro Upper Geom. Mean"},
    "geom_lower": {"ring": 3.5, "z_cm": 1.5, "angle": None, "cat": "Lower", "color": PALETTES["LAYERS"]["Macro_Lower"], "label": "Macro Lower Geom. Mean"},
}

# ==============================================================================
# 2. PUBLICATION STYLE ENGINE (MATPLOTLIB RCPARAMS)
# ==============================================================================

def set_publication_style(font_family: str = "sans-serif") -> None:
    """
    Applies strict publication-grade Matplotlib rcParams for high-impact journals.
    Ensures vector-ready 300+ DPI, clean typography, subtle gridlines, and decluttered frames.
    
    Parameters
    ----------
    font_family : str, default='sans-serif'
        Font family choice: 'sans-serif' (Helvetica/Arial/DejaVu Sans) or 'serif' (DejaVu Serif/Times).
    """
    rc_custom = {
        # Rendering & Export
        "figure.dpi": 300,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "savefig.pad_inches": 0.04,
        "savefig.transparent": False,
        "figure.facecolor": "#FFFFFF",
        "figure.autolayout": False,
        
        # Typography & Fonts
        "font.family": font_family,
        "font.sans-serif": ["Helvetica", "Arial", "DejaVu Sans", "Liberation Sans"],
        "font.serif": ["Times New Roman", "DejaVu Serif", "Liberation Serif"],
        "font.size": FONT_SIZES["axis_tick"],
        "text.color": "#222222",
        "mathtext.fontset": "dejavusans" if font_family == "sans-serif" else "stix",
        
        # Axes & Frames
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#2B2B2B",
        "axes.linewidth": 0.85,
        "axes.grid": True,
        "axes.titlesize": FONT_SIZES["title"],
        "axes.titleweight": "bold",
        "axes.titlepad": 6.0,
        "axes.labelsize": FONT_SIZES["axis_title"],
        "axes.labelweight": "bold",
        "axes.labelpad": 5.0,
        "axes.labelcolor": "#222222",
        "axes.spines.top": True,
        "axes.spines.right": True,
        "axes.axisbelow": True, # Ensure grid sits strictly behind data
        
        # Subtle Grids (Low Cognitive Load)
        "grid.color": "#E5E5E5",
        "grid.linestyle": ":",
        "grid.linewidth": 0.65,
        "grid.alpha": 0.85,
        
        # Ticks (Inward facing, distinct hierarchy)
        "xtick.direction": "in",
        "ytick.direction": "in",
        "xtick.major.size": 4.5,
        "ytick.major.size": 4.5,
        "xtick.minor.size": 2.5,
        "ytick.minor.size": 2.5,
        "xtick.major.width": 0.85,
        "ytick.major.width": 0.85,
        "xtick.minor.width": 0.55,
        "ytick.minor.width": 0.55,
        "xtick.color": "#2B2B2B",
        "ytick.color": "#2B2B2B",
        "xtick.labelsize": FONT_SIZES["axis_tick"],
        "ytick.labelsize": FONT_SIZES["axis_tick"],
        "xtick.top": True,
        "ytick.right": True,
        
        # Lines & Scatters
        "lines.linewidth": 1.6,
        "lines.markersize": 5.2,
        "lines.markeredgewidth": 0.8,
        "lines.solid_capstyle": "round",
        "patch.linewidth": 0.8,
        "patch.edgecolor": "#2B2B2B",
        
        # Legends (Framed, discrete, semi-transparent)
        "legend.frameon": True,
        "legend.framealpha": 0.94,
        "legend.facecolor": "#FFFFFF",
        "legend.edgecolor": "#D0D0D0",
        "legend.fancybox": True,
        "legend.fontsize": FONT_SIZES["legend"],
        "legend.title_fontsize": FONT_SIZES["legend"],
        "legend.borderpad": 0.45,
        "legend.labelspacing": 0.35,
        "legend.handlelength": 1.6,
        "legend.handletextpad": 0.5,
        "legend.columnspacing": 0.8,
    }
    mpl.rcParams.update(rc_custom)


# ==============================================================================
# 3. FIGURE FACTORY & LAYOUT BUILDERS
# ==============================================================================

def create_figure(
    width_type: str = "double_col",
    height: Optional[float] = None,
    aspect_ratio: Optional[float] = None,
    nrows: int = 1,
    ncols: int = 1,
    sharex: bool = False,
    sharey: bool = False,
    gridspec_kw: Optional[Dict[str, Any]] = None,
) -> Tuple[plt.Figure, Union[plt.Axes, np.ndarray]]:
    """
    Creates a publication-standard figure with exact physical dimensions in inches.
    """
    set_publication_style()
    width = FIGURE_WIDTHS.get(width_type, 7.48)
    
    if height is None:
        if aspect_ratio is not None:
            height = width / aspect_ratio
        else:
            if nrows == 1 and ncols == 1:
                height = width * 0.70 if width <= 4.0 else width * 0.58
            elif nrows == 1 and ncols == 2:
                height = width * 0.52
            elif nrows == 2 and ncols == 2:
                height = width * 0.78
            elif nrows == 2 and ncols == 3:
                height = width * 0.65
            else:
                height = (width / ncols) * nrows * 0.75

    fig, axes = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=(width, height),
        sharex=sharex,
        sharey=sharey,
        gridspec_kw=gridspec_kw,
        layout="constrained"
    )
    return fig, axes


# ==============================================================================
# 4. HIERARCHICAL HEADER & SUBTITLE FORMATTER
# ==============================================================================

def set_hierarchical_header(
    ax: plt.Axes,
    title: str,
    subtitle: Optional[str] = None,
    sample_id: Optional[str] = None,
    texture: Optional[str] = None,
    hydraulic_params: Optional[Dict[str, Any]] = None,
    model_params: Optional[Dict[str, Any]] = None,
    y_offset: float = 1.03,
) -> None:
    """
    Applies the standardized Two-Tier Hierarchical Header to reduce cognitive load:
    - Tier 1 (Main Title): Descriptive physical process and focus.
    - Tier 2 (Informative Subtitle): Key quantitative parameters, sample metadata, and indices.
    """
    ax.set_title(title, fontsize=FONT_SIZES["title"], fontweight="bold", pad=18 if subtitle or hydraulic_params or model_params else 8)
    
    if subtitle is None and (hydraulic_params or model_params or sample_id):
        parts = []
        if sample_id and texture:
            parts.append(f"[{sample_id} - {texture}]")
            
        if hydraulic_params:
            h_parts = []
            if "n_vg" in hydraulic_params:
                h_parts.append(f"$n_{{VG}} = {hydraulic_params['n_vg']:.3f}$")
            if "alpha_vg" in hydraulic_params:
                h_parts.append(f"$\\alpha_{{VG}} = {hydraulic_params['alpha_vg']:.3f}$ kPa$^{{-1}}$")
            if "psi_aep" in hydraulic_params:
                h_parts.append(f"$\\psi_{{AEP}} = {hydraulic_params['psi_aep']:.1f}$ kPa")
            if h_parts:
                parts.append("HYPROP: " + ", ".join(h_parts))
                
        if model_params:
            m_parts = []
            if "n_a" in model_params:
                m_parts.append(f"$n_A = {model_params['n_a']:.2f}$")
            if "k_factor" in model_params:
                m_parts.append(f"$\\mathcal{{K}} = {model_params['k_factor']:.2f}$")
            if "lambda_ec" in model_params:
                m_parts.append(f"$\\Lambda_{{EC}} = {model_params['lambda_ec']:.2f}$")
            if "r2" in model_params:
                m_parts.append(f"$R^2 = {model_params['r2']:.3f}$")
            if m_parts:
                parts.append("Model: " + ", ".join(m_parts))
                
        subtitle = " | ".join(parts)
        
    if subtitle:
        ax.text(
            0.5, y_offset, subtitle,
            transform=ax.transAxes,
            fontsize=FONT_SIZES["subtitle"],
            fontstyle="normal",
            color="#444444",
            ha="center", va="bottom"
        )


def add_panel_label(
    ax: plt.Axes,
    label: str = "a",
    loc: str = "upper left",
    offset: Tuple[float, float] = (-0.10, 1.05),
    fontsize: float = FONT_SIZES["panel_label"]
) -> None:
    """Standardizes panel labels '(a)', '(b)', '(c)'."""
    text_label = label if label.startswith("(") and label.endswith(")") else f"({label})"
    ax.text(
        offset[0], offset[1], text_label,
        transform=ax.transAxes,
        fontsize=fontsize,
        fontweight="bold",
        color="#111111",
        va="bottom", ha="left"
    )


# ==============================================================================
# 5. METADATA CARDS & PARAMETER ANNOTATIONS
# ==============================================================================

def add_metadata_box(
    ax: plt.Axes,
    text: str,
    loc: str = "upper right",
    pad: float = 0.40,
    fontsize: float = FONT_SIZES["metadata_box"],
    alpha: float = 0.92,
    border_color: str = "#CCCCCC",
    face_color: str = "#FFFFFF"
) -> patches.FancyBboxPatch:
    """Draws a clean, non-intrusive metadata/parameter card inside the axis."""
    loc_coords = {
        "upper right": (0.96, 0.95, "top", "right"),
        "upper left": (0.04, 0.95, "top", "left"),
        "lower right": (0.96, 0.05, "bottom", "right"),
        "lower left": (0.04, 0.05, "bottom", "left"),
        "middle right": (0.96, 0.50, "center", "right"),
    }
    x, y, va, ha = loc_coords.get(loc, (0.96, 0.95, "top", "right"))
    
    bbox_props = dict(
        boxstyle=f"round,pad={pad},rounding_size=0.25",
        facecolor=face_color,
        edgecolor=border_color,
        linewidth=0.8,
        alpha=alpha
    )
    
    return ax.text(
        x, y, text,
        transform=ax.transAxes,
        fontsize=fontsize,
        va=va, ha=ha,
        bbox=bbox_props,
        linespacing=1.35
    )


def add_texture_mineralogy_box(
    ax: plt.Axes,
    sample_data: Dict[str, Any],
    loc: str = "lower left",
    compact: bool = False
) -> patches.FancyBboxPatch:
    """Constructs a discrete dual-block Textural & Mineralogical Metadata Card."""
    sand = sample_data.get("sand", np.nan)
    silt = sample_data.get("silt", np.nan)
    clay = sample_data.get("clay", np.nan)
    usda = sample_data.get("usda_class", "N/A")
    phyllo = sample_data.get("phyllo", np.nan)
    is_smectite = sample_data.get("is_smectite", np.nan)
    kaol = sample_data.get("kaol", np.nan)
    qv = sample_data.get("qv", np.nan)
    cec = sample_data.get("cec", np.nan)
    
    if compact:
        text = (
            f"$\\mathbf{{Texture:}}$ Sa {sand:.1f}% | Si {silt:.1f}% | Cl {clay:.1f}% ({usda})\n"
            f"$\\mathbf{{Mineralogy:}}$ Phyllo {phyllo:.1f}% (I/S {is_smectite:.0f}%, Kaol {kaol:.0f}%) | $Q_v$: {qv:.2f} meq/cm³"
        )
    else:
        text = (
            f"$\\mathbf{{Textural\\ Breakdown:}}$\n"
            f"  • Sand: {sand:.1f}% | Silt: {silt:.1f}% | Clay: {clay:.1f}%\n"
            f"  • USDA Class: {usda}\n"
            f"$\\mathbf{{Mineralogy\\ &\\ Charge:}}$\n"
            f"  • Phyllosilicates: {phyllo:.1f}%\n"
            f"  • Clay Composition: {is_smectite:.0f}% I/S, {kaol:.0f}% Kaol\n"
            f"  • $Q_v = {qv:.2f}\\ \\mathrm{{meq/cm^3}}$ | $\\mathrm{{CEC}} = {cec:.1f}\\ \\mathrm{{meq/100g}}$"
        )
    
    return add_metadata_box(ax, text, loc=loc, fontsize=FONT_SIZES["metadata_box"])


# ==============================================================================
# 6. MATHEMATICAL MODELS & FORWARD OPERATORS
# ==============================================================================

def van_genuchten_se(h: np.ndarray, alpha_vg: float, n_vg: float) -> np.ndarray:
    """Calculates Effective Saturation Se(h) via van Genuchten (1980)."""
    m_vg = 1.0 - 1.0 / n_vg
    return (1.0 + (alpha_vg * np.maximum(h, 1e-6)) ** n_vg) ** (-m_vg)


def boyd_model_ec(
    h: np.ndarray, alpha_ec: float, n_ec: float, ec_sat: float, ec_res: float
) -> np.ndarray:
    """Calculates Electrical Conductivity EC(h) [mS/m] via Boyd et al. (2024)."""
    m_ec = 1.0 - 1.0 / n_ec
    se_ec = (1.0 + (alpha_ec * np.maximum(h, 1e-6)) ** n_ec) ** (-m_ec)
    return ec_res + (ec_sat - ec_res) * se_ec


def coupled_archie_vg_ec(
    h: np.ndarray, n_a: float, ec_sat: float, ec_res: float, alpha_vg: float, n_vg: float
) -> np.ndarray:
    """Calculates Electrical Conductivity EC(h) [mS/m] via Coupled van Genuchten-Archie model."""
    se = van_genuchten_se(h, alpha_vg, n_vg)
    return ec_res + (ec_sat - ec_res) * (se ** n_a)


def k_amplification_factor(n_vg: Union[float, np.ndarray]) -> Union[float, np.ndarray]:
    """Calculates Pore Geometry Amplification Factor K(n_vg) = 1/m_vg = n_vg / (n_vg - 1)."""
    return n_vg / (n_vg - 1.0)


# ==============================================================================
# 7. PHASE-SPECIFIC GRAPHICAL TEMPLATES (00 to 06)
# ==============================================================================

def setup_phase00_benchmark_axes(
    fig: plt.Figure,
    ax_mono: plt.Axes,
    ax_recip: plt.Axes,
) -> None:
    """Standardizes axes for Phase 00 (Benchmark Validation of Lower Layers L3-L4)."""
    ax_mono.set_xlabel("Depth below Evaporating Boundary $z$ [cm]", fontweight="bold")
    ax_mono.set_ylabel("Monotonicity Correlation $|\\rho_s|$ [-]", fontweight="bold")
    ax_mono.set_ylim(0.70, 1.02)
    ax_mono.axhline(0.95, color=PALETTES["REGIMES"]["regime_1"], linestyle="--", linewidth=1.0, alpha=0.7, label="Benchmark Threshold (0.95)")
    ax_mono.axvspan(0.5, 2.5, color=PALETTES["HYDRAULIC"]["fill"], alpha=0.35, label="Lower Layers (Undisturbed Matrix)")
    ax_mono.axvspan(2.5, 4.5, color="#FDF2E9", alpha=0.35, label="Upper Layers (Evaporating Boundary)")
    
    ax_recip.set_xlabel("Quadripole Category / Layer", fontweight="bold")
    ax_recip.set_ylabel("Mean Reciprocity Error $\\varepsilon_{\\mathrm{recip}}$ [%]", fontweight="bold")
    ax_recip.set_yscale("log")
    ax_recip.axhline(5.0, color="#C0392B", linestyle=":", linewidth=1.1, label="Quality Limit (5.0%)")


def setup_phase01_boyd_axes(ax: plt.Axes) -> None:
    """Standardizes axes for Phase 01 (Boyd 2024 Empirical Curves in Physical Space)."""
    ax.set_xscale("log")
    ax.set_xlabel("Matric Suction $\\psi$ [kPa]", fontweight="bold")
    ax.set_ylabel("Apparent Conductivity $\\sigma_{\\mathrm{app}}$ [mS/m]", fontweight="bold")
    ax.set_xlim(0.08, 1500)
    ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=6))


def setup_phase02_coupled_axes(ax: plt.Axes) -> None:
    """Standardizes axes for Phase 02 (Coupled van Genuchten-Archie Physical Comparison)."""
    ax.set_xscale("log")
    ax.set_xlabel("Matric Suction $\\psi$ [kPa]", fontweight="bold")
    ax.set_ylabel("Apparent Conductivity $\\sigma_{\\mathrm{app}}$ [mS/m]", fontweight="bold")
    ax.set_xlim(0.08, 1500)
    ax.xaxis.set_major_locator(LogLocator(base=10.0, numticks=6))


def create_phase03_dual_panel(
    width_type: str = "double_col",
    height: Optional[float] = None
) -> Tuple[plt.Figure, plt.Axes, plt.Axes, plt.Axes]:
    """Creates the standardized Phase 03 layout."""
    fig, axes = create_figure(
        width_type=width_type,
        height=height if height else 4.6,
        nrows=1, ncols=2,
        gridspec_kw={"width_ratios": [1.15, 1.0]}
    )
    ax_a, ax_b = axes[0], axes[1]
    
    ax_a.set_xscale("log")
    ax_a.set_xlabel("Matric Suction $\\psi$ [kPa]", fontweight="bold")
    ax_a.set_ylabel("Normalized Response $[-]$", fontweight="bold")
    ax_a.set_ylim(-0.04, 1.06)
    ax_a.set_xlim(0.08, 1500)
    
    ax_b.set_xscale("log")
    ax_b.set_xlabel("Matric Suction $\\psi$ [kPa]", fontweight="bold")
    ax_b.set_ylabel("Tortuosity Gap $\\Delta = S_e - \\mathrm{EC}_{\\mathrm{norm}}$ $[-]$", fontweight="bold")
    ax_b.set_ylim(-0.15, 0.70)
    ax_b.set_xlim(0.08, 1500)
    ax_b.axhline(0.0, color="#666666", linestyle="-", linewidth=0.8, alpha=0.7)
    
    ax_inset = ax_b.inset_axes([0.48, 0.52, 0.48, 0.44])
    ax_inset.set_title("Anisotropy $\\lambda(\\psi) = \\rho_{90^\\circ} / \\rho_{0^\\circ}$", fontsize=FONT_SIZES["annotation"], fontweight="bold", pad=3)
    ax_inset.set_xscale("log")
    ax_inset.set_xlim(0.08, 1500)
    ax_inset.set_ylim(0.7, 1.6)
    ax_inset.axhline(1.0, color="#888888", linestyle=":", linewidth=0.8)
    ax_inset.tick_params(labelsize=FONT_SIZES["subscript"], pad=2)
    ax_inset.grid(True, linestyle=":", alpha=0.6)
    
    return fig, ax_a, ax_b, ax_inset


def create_phase05_gap_figure(
    width_type: str = "double_col",
    height: Optional[float] = None
) -> Tuple[plt.Figure, plt.Axes, plt.Axes]:
    """Creates standardized layout for Phase 05."""
    fig, axes = create_figure(
        width_type=width_type,
        height=height if height else 4.2,
        nrows=1, ncols=2,
        gridspec_kw={"width_ratios": [1.0, 1.15]}
    )
    ax_k, ax_area = axes[0], axes[1]
    
    ax_k.set_xlabel("van Genuchten Exponent $n_{\\mathrm{VG}}$ $[-]$", fontweight="bold")
    ax_k.set_ylabel("Pore Geometry Factor $\\mathcal{K}(n_{\\mathrm{VG}})$ $[-]$", fontweight="bold")
    ax_k.set_xlim(1.0, 5.0)
    ax_k.set_ylim(0.8, 12.0)
    
    ax_area.set_xscale("log")
    ax_area.set_xlabel("Matric Suction $\\psi$ [kPa]", fontweight="bold")
    ax_area.set_ylabel("Normalized Response $[0, 1]$", fontweight="bold")
    ax_area.set_xlim(0.08, 1500)
    ax_area.set_ylim(-0.02, 1.05)
    
    return fig, ax_k, ax_area


def create_phase06_ternary_bivariate_figure(
    width_type: str = "double_col",
    height: Optional[float] = None
) -> Tuple[plt.Figure, plt.Axes, plt.Axes]:
    """Creates standardized layout for Phase 06."""
    fig, axes = create_figure(
        width_type=width_type,
        height=height if height else 4.6,
        nrows=1, ncols=2,
        gridspec_kw={"width_ratios": [1.1, 1.0]}
    )
    return fig, axes[0], axes[1]


# ==============================================================================
# 8. USDA TERNARY CONVERSION & GEOMETRY HELPERS
# ==============================================================================

def ternary_to_cartesian(sand_pct: float, silt_pct: float, clay_pct: float) -> Tuple[float, float]:
    """Transforms Sand-Silt-Clay percentages into 2D Cartesian coordinates (x, y)."""
    tot = sand_pct + silt_pct + clay_pct
    if tot <= 0:
        return np.nan, np.nan
    s = sand_pct / tot
    si = silt_pct / tot
    c = clay_pct / tot
    
    x = si + 0.5 * c
    y = c * (np.sqrt(3.0) / 2.0)
    return x, y


def draw_usda_ternary_base(ax: plt.Axes) -> None:
    """Renders USDA ternary boundaries, gridlines, and axis labels."""
    h_tri = np.sqrt(3.0) / 2.0
    
    triangle = patches.Polygon(
        [[0.0, 0.0], [1.0, 0.0], [0.5, h_tri]],
        closed=True, edgecolor="#222222", facecolor="#FAFAFA", linewidth=1.2, zorder=1
    )
    ax.add_patch(triangle)
    
    for p in [0.2, 0.4, 0.6, 0.8]:
        x_s1, y_s1 = ternary_to_cartesian(p * 100, (1 - p) * 100, 0)
        x_s2, y_s2 = ternary_to_cartesian(p * 100, 0, (1 - p) * 100)
        ax.plot([x_s1, x_s2], [y_s1, y_s2], color="#E0E0E0", linestyle=":", linewidth=0.6, zorder=2)
        
        x_si1, y_si1 = ternary_to_cartesian((1 - p) * 100, p * 100, 0)
        x_si2, y_si2 = ternary_to_cartesian(0, p * 100, (1 - p) * 100)
        ax.plot([x_si1, x_si2], [y_si1, y_si2], color="#E0E0E0", linestyle=":", linewidth=0.6, zorder=2)
        
        x_c1, y_c1 = ternary_to_cartesian((1 - p) * 100, 0, p * 100)
        x_c2, y_c2 = ternary_to_cartesian(0, (1 - p) * 100, p * 100)
        ax.plot([x_c1, x_c2], [y_c1, y_c2], color="#E0E0E0", linestyle=":", linewidth=0.6, zorder=2)

    ax.text(-0.04, -0.04, "Sand (100%)", fontsize=FONT_SIZES["axis_title"], fontweight="bold", ha="right", va="top")
    ax.text(1.04, -0.04, "Silt (100%)", fontsize=FONT_SIZES["axis_title"], fontweight="bold", ha="left", va="top")
    ax.text(0.50, h_tri + 0.05, "Clay (100%)", fontsize=FONT_SIZES["axis_title"], fontweight="bold", ha="center", va="bottom")
    
    ax.set_xlim(-0.15, 1.15)
    ax.set_ylim(-0.10, h_tri + 0.12)
    ax.set_aspect("equal")
    ax.axis("off")


def overlay_usda_physical_vectors(ax: plt.Axes) -> None:
    """Overlays the three fundamental governing hydrogeophysical vectors onto the ternary diagram."""
    h_tri = np.sqrt(3.0) / 2.0
    
    # Vector K: Sand -> Silt
    ax.annotate(
        "", xy=(0.85, 0.04), xytext=(0.15, 0.04),
        arrowprops=dict(arrowstyle="-|>", color=PALETTES["VECTORS"]["vector_k"], lw=2.2, mutation_scale=14),
        zorder=5
    )
    ax.text(
        0.50, -0.06, "$\\mathbf{\\vec{V}_{\\mathcal{K}}}$: Silt-Driven Amplification ($r = +0.94$)",
        color=PALETTES["VECTORS"]["vector_k"], fontsize=FONT_SIZES["annotation"], fontweight="bold", ha="center", va="top"
    )
    
    # Vector EC_res: Sand -> Clay
    x_c, y_c = ternary_to_cartesian(10, 10, 80)
    x_s, y_s = ternary_to_cartesian(80, 10, 10)
    ax.annotate(
        "", xy=(x_c, y_c), xytext=(x_s, y_s),
        arrowprops=dict(arrowstyle="-|>", color=PALETTES["VECTORS"]["vector_ec_res"], lw=2.2, mutation_scale=14),
        zorder=5
    )
    ax.text(
        0.18, 0.45, "$\\mathbf{\\vec{V}_{\\sigma_{res}}}$: Smectite / EDL Conduction",
        color=PALETTES["VECTORS"]["vector_ec_res"], fontsize=FONT_SIZES["annotation"], fontweight="bold", ha="right", va="center", rotation=60
    )
    
    # Archie Anchor Pole at Sand Apex
    ax.plot(0.0, 0.0, marker="*", markersize=14, color=PALETTES["VECTORS"]["vector_archie"], zorder=6, markeredgecolor="#FFFFFF", markeredgewidth=1.2)
    ax.text(
        0.02, 0.08, "$\\mathbf{P}_{\\mathrm{Archie}}$\n($n_A \\approx 1.95, \\mathcal{K} \\approx 1.14$)",
        color=PALETTES["VECTORS"]["vector_archie"], fontsize=FONT_SIZES["subscript"], fontweight="bold", ha="left", va="bottom"
    )
