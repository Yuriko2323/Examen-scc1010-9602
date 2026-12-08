"""Funciones compartidas del examen SCC-1010, tarjeta 3."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "datos"
OUT_DIR = ROOT / "salidas"
EVIDENCE_DIR = ROOT / "evidencia"
REPORT_DIR = ROOT / "reporte"
BASE_CSV = DATA_DIR / "dataset_becal.csv"
SIM_CSV = DATA_DIR / "dataset_becal_categorias_simulado.csv"
SEED = 20261207
FPS = 15
N_STEPS = 6
ROTATION_DEGREES = 90
MAX_DURATION_SECONDS = 8
CATEGORIES = [
    "Sombreros de jipi",
    "Abanicos",
    "Bolsas y carteras",
    "Joyería y accesorios",
    "Canastos y artículos del hogar",
    "Figuras decorativas",
]
CATEGORY_SHORT = ["Sombreros", "Abanicos", "Bolsas", "Joyería", "Canastos", "Figuras"]
VALUE_COL = "ventas_piezas_simuladas"


def ensure_directories() -> None:
    for path in (DATA_DIR, OUT_DIR, EVIDENCE_DIR, REPORT_DIR):
        path.mkdir(parents=True, exist_ok=True)


def load_simulated_data() -> pd.DataFrame:
    if not SIM_CSV.exists():
        raise FileNotFoundError(
            f"No existe {SIM_CSV.name}. Ejecuta primero: python src/generar_dataset.py"
        )
    df = pd.read_csv(SIM_CSV, encoding="utf-8-sig")
    required = {"anio", "mes", "fecha", "categoria", VALUE_COL, "origen_dato"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en {SIM_CSV.name}: {sorted(missing)}")
    if set(df["origen_dato"].dropna().unique()) != {
        "SIMULADO; distribuido desde totales municipales HIPOTETICOS"
    }:
        raise ValueError("La etiqueta de procedencia no coincide con el esquema esperado.")
    df["fecha"] = pd.to_datetime(df["fecha"], errors="raise")
    df["categoria"] = pd.Categorical(df["categoria"], categories=CATEGORIES, ordered=True)
    df = df.sort_values(["fecha", "categoria"]).reset_index(drop=True)
    if len(df) != 216:
        raise ValueError(f"Se esperaban 216 registros y se encontraron {len(df)}.")
    return df


def sales_matrix(df: pd.DataFrame | None = None):
    if df is None:
        df = load_simulated_data()
    pivot = df.pivot_table(
        index="categoria", columns="fecha", values=VALUE_COL, aggfunc="sum", observed=False
    ).reindex(CATEGORIES)
    pivot = pivot.sort_index(axis=1)
    if pivot.shape != (6, 36):
        raise ValueError(f"La matriz esperada es 6×36; se obtuvo {pivot.shape}.")
    if pivot.isna().any().any():
        raise ValueError("La matriz categoría-mes tiene celdas faltantes; revisar el CSV.")
    return pivot


def month_edges(dates: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Límites de celdas mensuales: inicio de cada mes y el siguiente enero."""
    return pd.date_range(dates[0], periods=len(dates) + 1, freq="MS")


def stepped_grid(Z: np.ndarray):
    """Rejilla 'escalonada' para plot_surface.

    Cada celda (categoría, mes) se dibuja como una meseta plana de 1 × 1 a la
    altura de su valor. Así cada cara superior tiene exactamente el color de su
    dato (plot_surface promedia las cuatro esquinas) y no se dibujan rampas
    inventadas entre categorías, que son un eje ordinal, no continuo.
    """
    n_rows, n_cols = Z.shape
    eps = 1e-3
    xs = np.repeat(np.arange(n_cols, dtype=float), 2)
    xs[0::2] -= 0.5 - eps
    xs[1::2] += 0.5 - eps
    ys = np.repeat(np.arange(n_rows, dtype=float), 2)
    ys[0::2] -= 0.5 - eps
    ys[1::2] += 0.5 - eps
    X, Y = np.meshgrid(xs, ys)
    ZZ = np.repeat(np.repeat(Z, 2, axis=0), 2, axis=1)
    return X, Y, ZZ


def stepped_facecolors(ZZ: np.ndarray, cmap, norm) -> np.ndarray:
    """Color de cada cara = color del valor de su esquina inferior-izquierda.

    En una meseta las cuatro esquinas valen lo mismo, así que la cara superior
    recibe el color exacto de su dato. Las paredes verticales toman el color
    de la celda de la que salen.
    """
    return cmap(norm(ZZ))
