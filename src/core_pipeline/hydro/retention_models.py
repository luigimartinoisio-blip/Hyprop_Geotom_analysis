from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd


def van_genuchten_se(
    h: np.ndarray | pd.Series | float,
    alpha: float,
    n: float,
    m: float | None = None,
) -> np.ndarray | pd.Series | float:
    if m is None:
        m = 1.0 - 1.0 / n

    h_arr = np.asarray(h, dtype=float)
    h_non_neg = np.maximum(h_arr, 0.0)

    denom = (1.0 + (alpha * h_non_neg) ** n) ** m
    se = 1.0 / denom

    if isinstance(h, pd.Series):
        return pd.Series(se, index=h.index, name="Se")
    elif np.ndim(h) == 0:
        return float(se)
    return se


def van_genuchten_theta(
    h: np.ndarray | pd.Series | float,
    alpha: float,
    n: float,
    theta_s: float,
    theta_r: float,
    m: float | None = None,
) -> np.ndarray | pd.Series | float:
    se = van_genuchten_se(h, alpha=alpha, n=n, m=m)
    return theta_r + (theta_s - theta_r) * se


def load_hyprop_retention_data(
    sample_id: str,
    base_dir: str | None = None,
) -> tuple[np.ndarray, np.ndarray, dict[str, float]]:
    if base_dir is None:
        base_dir = os.path.abspath("projects/Hyprop_geotom_01Carl/data/raw/Measurement/Hyprop")

    sample_dir = os.path.join(base_dir, sample_id)
    excels = glob.glob(os.path.join(sample_dir, "*.xlsx"))
    if not excels:
        raise FileNotFoundError(f"No HYPROP Excel file found in: {sample_dir}")

    excel_path = excels[0]
    try:
        import openpyxl

        wb = openpyxl.load_workbook(excel_path, data_only=True)

        target_sheet = None
        for sn in wb.sheetnames:
            if "Evaluation-Retention" in sn:
                target_sheet = sn
                break
    except Exception:
        wb = None
        target_sheet = None

    if target_sheet is None:
        raise ValueError(f"Sheet Evaluation-Retention not found in: {excel_path}")

    ws = wb[target_sheet]
    h_kpa_list = []
    theta_list = []

    for r in range(2, ws.max_row + 1):
        h_val = ws.cell(r, 1).value
        th_val = ws.cell(r, 2).value
        if h_val is not None and th_val is not None:
            try:
                h_hpa = abs(float(h_val))
                h_kpa = h_hpa / 10.0  # 1 kPa = 10 hPa
                theta = float(th_val)
                h_kpa_list.append(h_kpa)
                theta_list.append(theta)
            except (ValueError, TypeError):
                continue

    h_arr = np.asarray(h_kpa_list, dtype=float)
    theta_arr = np.asarray(theta_list, dtype=float)

    # Read Fitting Parameters if available
    fit_params = {}
    if "Fitting-Parameter value" in wb.sheetnames:
        ws_p = wb["Fitting-Parameter value"]
        for r in range(1, ws_p.max_row + 1):
            name_val = ws_p.cell(r, 1).value
            val = ws_p.cell(r, 2).value
            if name_val is not None and val is not None:
                try:
                    fit_params[str(name_val).strip()] = float(val)
                except (ValueError, TypeError):
                    pass

    return h_arr, theta_arr, fit_params
