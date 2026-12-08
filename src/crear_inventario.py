"""Genera evidencia/inventario.txt con dimensiones, unidades, rangos y faltantes."""
from __future__ import annotations
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import BASE_CSV, SIM_CSV, EVIDENCE_DIR

UNITS = {
    "anio": "año", "mes": "mes (1–12)", "fecha": "fecha (AAAA-MM-DD)",
    "municipio": "nombre de municipio", "categoria": "categoría artesanal",
    "lat": "grados decimales", "lon": "grados decimales",
    "artesanos": "personas (base hipotética)",
    "produccion_piezas": "piezas/mes (base hipotética)",
    "ventas_piezas": "piezas/mes (base hipotética)",
    "precio_mxn": "MXN/pieza (base hipotético)",
    "ingreso_miles_mxn": "miles de MXN/mes (base hipotético)",
    "inegi_produccion_nacional_piezas": "piezas (etiquetado REAL INEGI en CSV base; referencia pendiente de completar)",
    "inegi_valor_produccion_nacional_miles_pesos": "miles de MXN (etiquetado REAL INEGI en CSV base; referencia pendiente de completar)",
    "produccion_piezas_simulada": "piezas/mes (SIMULADO)",
    "ventas_piezas_simuladas": "piezas/mes (SIMULADO)",
    "precio_unitario_hipotetico_mxn": "MXN/pieza (SIMULADO)",
    "ingreso_hipotetico_mxn": "MXN/mes (SIMULADO)",
    "participacion_produccion_pct_simulada": "% (SIMULADO)",
    "participacion_ventas_pct_simulada": "% (SIMULADO)",
    "total_produccion_base_hipotetico": "piezas/mes (HIPOTÉTICO)",
    "total_ventas_base_hipotetico": "piezas/mes (HIPOTÉTICO)",
    "precio_referencia_sombrero_base_mxn": "MXN/pieza (HIPOTÉTICO)",
    "origen": "etiqueta de procedencia", "origen_dato": "etiqueta de procedencia",
    "semilla_simulacion": "entero (semilla pseudoaleatoria)",
}


def describe_range(series: pd.Series) -> str:
    if pd.api.types.is_numeric_dtype(series):
        if series.notna().any():
            return f"mín={series.min():,.4f}; máx={series.max():,.4f}; únicos={series.nunique()}"
        return "sin valores numéricos"
    values = series.dropna().astype(str)
    if values.empty:
        return "sin valores"
    unique = sorted(values.unique())
    if len(unique) <= 8:
        return "valores=" + "; ".join(unique)
    return f"categorías únicas={len(unique)}; ejemplo=" + "; ".join(unique[:5])


def main() -> None:
    if not BASE_CSV.exists() or not SIM_CSV.exists():
        raise FileNotFoundError("Falta el CSV base o el CSV simulado; ejecuta reproducir.py.")
    EVIDENCE_DIR.mkdir(exist_ok=True)
    files = [BASE_CSV, SIM_CSV]
    lines = [
        "INVENTARIO DE DATOS Y EVIDENCIA",
        "Proyecto: examen-scc1010-9602 · Tarjeta 3",
        "Variable principal: ventas_piezas_simuladas (piezas/mes)",
        "" ,
    ]
    for path in files:
        df = pd.read_csv(path, encoding="utf-8-sig")
        lines.extend([
            f"ARCHIVO: {path.relative_to(ROOT)}",
            f"Tamaño: {path.stat().st_size:,} bytes",
            f"Dimensiones: {df.shape[0]} filas × {df.shape[1]} columnas",
            f"Valores faltantes globales: {int(df.isna().sum().sum()):,} ({df.isna().sum().sum() / max(df.size,1) * 100:.4f}% de celdas)",
            "Variables:",
        ])
        for col in df.columns:
            missing = int(df[col].isna().sum())
            pct = missing / max(len(df), 1) * 100
            unit = UNITS.get(col, "unidad/categoría según nombre de variable; verificar documentación")
            lines.append(
                f"  - {col}: dimensión={len(df)} valores; unidad={unit}; "
                f"rango={describe_range(df[col])}; faltantes={missing} ({pct:.3f}%)."
            )
        lines.append("")
    lines.extend([
        "NOTA DE PROCEDENCIA:",
        "El CSV municipal base marca sus variables como HIPOTÉTICAS; el CSV derivado por categorías es SIMULADO.",
        "Las columnas nacionales se etiquetan como REAL INEGI en el archivo base, pero la referencia bibliográfica exacta debe completarse.",
    ])
    target = EVIDENCE_DIR / "inventario.txt"
    target.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Inventario generado: {target.relative_to(ROOT)}")
    print(f"Archivos inventariados: {len(files)}; salida: {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
