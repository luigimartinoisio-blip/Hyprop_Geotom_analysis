from __future__ import annotations

import numpy as np
import pandas as pd

from src.hydro.retention_models import van_genuchten_se


def calculate_ec_sat(
    ec_series: np.ndarray | pd.Series,
    time_series: np.ndarray | pd.Series,
    t_aep: float,
) -> float:
    ec_arr = np.asarray(ec_series, dtype=float)
    t_arr = np.asarray(time_series, dtype=float)
    pre_aep_mask = t_arr <= t_aep
    if not np.any(pre_aep_mask):
        pre_aep_mask[0] = True
    return float(np.mean(ec_arr[pre_aep_mask]))


def calculate_ec_res(ec_series: np.ndarray | pd.Series) -> float:
    ec_arr = np.asarray(ec_series, dtype=float)
    return float(ec_arr[-1])


def normalize_ec(
    ec_series: np.ndarray | pd.Series,
    time_series: np.ndarray | pd.Series,
    t_aep: float,
    ec_res: float | None = None,
) -> tuple[np.ndarray | pd.Series, float, float]:
    ec_arr = np.asarray(ec_series, dtype=float)
    ec_sat = calculate_ec_sat(ec_series, time_series, t_aep)
    if ec_res is None:
        ec_res = calculate_ec_res(ec_series)

    denom = ec_sat - ec_res
    if denom <= 0:
        denom = 1e-6

    ec_norm = np.clip((ec_arr - ec_res) / denom, 0.0, 1.0)

    if isinstance(ec_series, pd.Series):
        return pd.Series(ec_norm, index=ec_series.index, name="EC_norm"), ec_sat, ec_res
    return ec_norm, ec_sat, ec_res


def check_petrophysical_caveats(
    ec_sat: float,
    ec_res: float,
    n_a: float,
    r2: float,
) -> list[str]:
    caveats = []
    delta_ec = ec_sat - ec_res
    dynamic_ratio = delta_ec / ec_sat if ec_sat > 0 else 0.0

    if dynamic_ratio < 0.50 or delta_ec < 10.0:
        caveats.append(f"LOW_DYNAMIC_RANGE (Ratio={dynamic_ratio:.1%}, dEC={delta_ec:.1f} mS/m)")

    if n_a > 4.50:
        caveats.append(f"HIGH_NA (nA={n_a:.2f} > 4.5: Surface Cracking/Bottleneck)")

    if r2 < 0.70:
        caveats.append(f"MODERATE_FIT (R2={r2:.3f} < 0.70)")

    return caveats


def archie_van_genuchten_norm(
    h: np.ndarray | pd.Series | float,
    alpha: float,
    n_vg: float,
    n_a: float,
    m: float | None = None,
) -> np.ndarray | pd.Series | float:
    if m is None:
        m = 1.0 - 1.0 / n_vg

    h_arr = np.asarray(h, dtype=float)
    h_non_neg = np.maximum(h_arr, 0.0)

    denom = 1.0 + (alpha * h_non_neg) ** n_vg
    exponent = -m * n_a
    ec_norm = denom**exponent

    if isinstance(h, pd.Series):
        return pd.Series(ec_norm, index=h.index, name="EC_norm_ArchieVG")
    elif np.ndim(h) == 0:
        return float(ec_norm)
    return ec_norm


def archie_van_genuchten_ec(
    h: np.ndarray | pd.Series | float,
    ec_sat: float,
    ec_res: float,
    alpha: float,
    n_vg: float,
    n_a: float,
    m: float | None = None,
) -> np.ndarray | pd.Series | float:
    ec_norm = archie_van_genuchten_norm(h, alpha=alpha, n_vg=n_vg, n_a=n_a, m=m)
    return (ec_sat - ec_res) * ec_norm + ec_res


def boyd_2024_norm(
    h: np.ndarray | pd.Series | float,
    alpha_ec: float,
    n_ec: float,
    m_ec: float | None = None,
) -> np.ndarray | pd.Series | float:
    return van_genuchten_se(h, alpha=alpha_ec, n=n_ec, m=m_ec)
