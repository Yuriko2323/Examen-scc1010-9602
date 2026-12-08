"""Genera un escenario SIMULADO de seis categorías artesanales para Bécal.

El CSV original no se modifica. Las cantidades municipales de Bécal del archivo
base ya son hipotéticas; este script las distribuye entre categorías mediante
supuestos explícitos y una semilla fija. El resultado NO es un registro real de
ventas por producto ni permite afirmar qué artesanía se vende más en la realidad.

Uso desde la raíz del repositorio:
    python src/generar_dataset.py

Entradas:
    datos/dataset_becal.csv

Salida:
    datos/dataset_becal_categorias_simulado.csv
"""
from __future__ import annotations

from pathlib import Path
import sys
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "datos" / "dataset_becal.csv"
OUTPUT = ROOT / "datos" / "dataset_becal_categorias_simulado.csv"
SEED = 20261207

# Supuestos ilustrativos del escenario. No son porcentajes observados en Bécal.
CATEGORIES = [
    "Sombreros de jipi",
    "Abanicos",
    "Bolsas y carteras",
    "Joyería y accesorios",
    "Canastos y artículos del hogar",
    "Figuras decorativas",
]

# Participaciones base hipotéticas. Deben leerse como parámetros de simulación.
BASE_SHARES = np.array([0.52, 0.13, 0.12, 0.08, 0.08, 0.07], dtype=float)

# Multiplicadores estacionales supuestos por categoría y mes (enero a diciembre).
# Se incluyen para construir variación temporal simulada; no provienen de encuestas.
SEASONAL = np.array([
    [0.96, 0.96, 0.98, 1.00, 1.02, 1.00, 1.02, 1.02, 1.00, 1.04, 1.10, 1.14],  # sombreros
    [0.94, 0.95, 1.04, 1.12, 1.17, 1.15, 1.10, 1.06, 1.00, 0.96, 0.98, 1.03],  # abanicos
    [0.96, 0.96, 0.98, 0.99, 1.00, 1.04, 1.03, 1.00, 1.00, 1.04, 1.10, 1.14],  # bolsas
    [0.92, 0.94, 0.98, 0.98, 0.98, 1.00, 1.00, 0.99, 1.00, 1.04, 1.14, 1.20],  # joyería
    [0.95, 0.96, 0.99, 1.03, 1.07, 1.08, 1.06, 1.03, 1.00, 1.00, 1.04, 1.09],  # canastos
    [0.91, 0.94, 0.96, 0.98, 0.99, 1.00, 1.00, 1.00, 1.00, 1.05, 1.14, 1.20],  # figuras
], dtype=float)

# Multiplicadores de precio ilustrativos relativos al precio de referencia
# mensual de sombrero del CSV base. No son precios observados por categoría.
PRICE_FACTORS = {
    "Sombreros de jipi": 1.00,
    "Abanicos": 0.42,
    "Bolsas y carteras": 1.28,
    "Joyería y accesorios": 0.58,
    "Canastos y artículos del hogar": 0.82,
    "Figuras decorativas": 0.64,
}


def allocate_integer_total(total: int, weights: np.ndarray) -> np.ndarray:
    """Reparte un total entero con método de restos mayores y conserva la suma."""
    if total < 0:
        raise ValueError(f"Total negativo no permitido: {total}")
    w = np.asarray(weights, dtype=float)
    if w.ndim != 1 or len(w) != len(CATEGORIES):
        raise ValueError("Los pesos deben tener una entrada por categoría.")
    if not np.isfinite(w).all() or (w < 0).any() or w.sum() <= 0:
        raise ValueError("Los pesos deben ser finitos, no negativos y sumar más de cero.")
    exact = total * w / w.sum()
    allocated = np.floor(exact).astype(int)
    remainder = int(total - allocated.sum())
    order = np.argsort(-(exact - allocated), kind="stable")
    if remainder:
        allocated[order[:remainder]] += 1
    if int(allocated.sum()) != int(total):
        raise AssertionError("El reparto no conservó el total de entrada.")
    return allocated


def load_becal_base() -> pd.DataFrame:
    if not INPUT.exists():
        raise FileNotFoundError(
            f"No se encontró {INPUT}. Coloca dataset_becal.csv dentro de datos/."
        )
    base = pd.read_csv(INPUT)
    required = {
        "anio", "mes", "municipio", "produccion_piezas", "ventas_piezas", "precio_mxn"
    }
    missing = required.difference(base.columns)
    if missing:
        raise ValueError(f"Faltan columnas requeridas en el CSV base: {sorted(missing)}")
    becal = base.loc[base["municipio"].astype(str).str.strip().str.casefold().eq("becal")].copy()
    if becal.empty:
        raise ValueError("El CSV base no contiene registros para el municipio Bécal.")
    if becal.duplicated(["anio", "mes"]).any():
        raise ValueError("Hay más de un registro de Bécal para el mismo año y mes.")
    becal = becal.sort_values(["anio", "mes"]).reset_index(drop=True)
    if len(becal) != 36:
        raise ValueError(f"Se esperaban 36 meses (2023-2025); se encontraron {len(becal)}.")
    if becal[["produccion_piezas", "ventas_piezas", "precio_mxn"]].isna().any().any():
        raise ValueError("Hay valores faltantes en las variables base de Bécal.")
    return becal


def monthly_weights(month: int, rng: np.random.Generator) -> np.ndarray:
    month_profile = SEASONAL[:, month - 1]
    # Ruido pequeño y reproducible para evitar cuotas idénticas todos los años.
    # Es variación simulada, no una medición ni un pronóstico.
    jitter = rng.lognormal(mean=0.0, sigma=0.035, size=len(CATEGORIES))
    weights = BASE_SHARES * month_profile * jitter
    return weights / weights.sum()


def generate() -> pd.DataFrame:
    base = load_becal_base()
    rng = np.random.default_rng(SEED)
    rows: list[dict] = []

    for _, record in base.iterrows():
        year = int(record["anio"])
        month = int(record["mes"])
        weights_production = monthly_weights(month, rng)
        weights_sales = monthly_weights(month, rng)

        production = allocate_integer_total(int(record["produccion_piezas"]), weights_production)
        sales = allocate_integer_total(int(record["ventas_piezas"]), weights_sales)
        reference_price = float(record["precio_mxn"])

        for i, category in enumerate(CATEGORIES):
            # Variación leve, fija por semilla, sobre el supuesto de precio relativo.
            price_noise = float(rng.normal(loc=1.0, scale=0.015))
            price = round(reference_price * PRICE_FACTORS[category] * price_noise, 2)
            income_mxn = round(int(sales[i]) * price, 2)
            rows.append({
                "anio": year,
                "mes": month,
                "fecha": f"{year:04d}-{month:02d}-01",
                "municipio": "Bécal",
                "categoria": category,
                "produccion_piezas_simulada": int(production[i]),
                "ventas_piezas_simuladas": int(sales[i]),
                "precio_unitario_hipotetico_mxn": price,
                "ingreso_hipotetico_mxn": income_mxn,
                "participacion_produccion_pct_simulada": round(100 * weights_production[i], 4),
                "participacion_ventas_pct_simulada": round(100 * weights_sales[i], 4),
                "total_produccion_base_hipotetico": int(record["produccion_piezas"]),
                "total_ventas_base_hipotetico": int(record["ventas_piezas"]),
                "precio_referencia_sombrero_base_mxn": reference_price,
                "origen_dato": "SIMULADO; distribuido desde totales municipales HIPOTETICOS",
                "semilla_simulacion": SEED,
            })

    result = pd.DataFrame(rows)
    result.to_csv(OUTPUT, index=False, encoding="utf-8-sig", float_format="%.4f")
    validate(result, base)
    return result


def validate(result: pd.DataFrame, base: pd.DataFrame) -> None:
    expected_rows = len(base) * len(CATEGORIES)
    if len(result) != expected_rows:
        raise AssertionError(f"Se esperaban {expected_rows} filas y hay {len(result)}.")
    if result.isna().any().any():
        raise AssertionError("El archivo generado contiene valores faltantes.")

    monthly = result.groupby(["anio", "mes"], as_index=False).agg(
        produccion_generada=("produccion_piezas_simulada", "sum"),
        ventas_generadas=("ventas_piezas_simuladas", "sum"),
    )
    check = monthly.merge(
        base[["anio", "mes", "produccion_piezas", "ventas_piezas"]],
        on=["anio", "mes"], how="left", validate="one_to_one"
    )
    if not (check["produccion_generada"] == check["produccion_piezas"]).all():
        raise AssertionError("La producción por categoría no conserva los totales base.")
    if not (check["ventas_generadas"] == check["ventas_piezas"]).all():
        raise AssertionError("Las ventas por categoría no conservan los totales base.")

    print("GENERACIÓN VALIDADA")
    print(f"Registros: {len(result)} ({len(base)} meses × {len(CATEGORIES)} categorías)")
    print(f"Periodo: {result['fecha'].min()} a {result['fecha'].max()}")
    print(f"Producción total distribuida: {int(result['produccion_piezas_simulada'].sum()):,} piezas")
    print(f"Ventas totales distribuidas: {int(result['ventas_piezas_simuladas'].sum()):,} piezas")
    print("Prueba mensual: producción y ventas por categoría = totales hipotéticos de Bécal: OK")
    print(f"Archivo: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        generated = generate()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
