"""C3 · Cuenta con código los registros del Sankey y prueba que cuadran.

Parte del archivo base completo (datos/dataset_becal.csv: 17 municipios × 36 meses),
no del CSV simulado, para que el Sankey muestre qué fracción del archivo se usó.
Ningún valor se escribe a mano: todo sale de este conteo.
"""
from __future__ import annotations
import sys
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import BASE_CSV, SIM_CSV, EVIDENCE_DIR

VARIABLE = "ventas_piezas"
RECORTE = "becal"


def contar() -> dict:
    df = pd.read_csv(BASE_CSV, encoding="utf-8-sig")
    total = int(len(df))
    valid_mask = df[VARIABLE].notna() & df["anio"].notna() & df["mes"].notna()
    valid = int(valid_mask.sum())
    missing = int((~valid_mask).sum())
    muni = df["municipio"].astype(str).str.strip().str.casefold()
    muni = muni.str.normalize("NFKD").str.encode("ascii", "ignore").str.decode("ascii")
    inside_mask = valid_mask & muni.eq(RECORTE)
    inside = int(inside_mask.sum())
    outside = int((valid_mask & ~inside_mask).sum())
    estado_a = int((inside_mask & (df["anio"] == 2023)).sum())
    estado_b = int((inside_mask & (df["anio"] == 2025)).sum())
    otros = int((inside_mask & ~df["anio"].isin([2023, 2025])).sum())
    sim = pd.read_csv(SIM_CSV, encoding="utf-8-sig")
    return {
        "archivo": BASE_CSV.name,
        "municipios": int(df["municipio"].nunique()),
        "meses": int(df[["anio", "mes"]].drop_duplicates().shape[0]),
        "total": total, "validos": valid, "faltantes": missing,
        "dentro": inside, "fuera": outside,
        "estado_A_2023": estado_a, "otros_2024": otros, "estado_B_2025": estado_b,
        "celdas_simuladas_por_categoria": int(len(sim)),
        "pct_no_usado": round(100.0 * outside / total, 2) if total else 0.0,
    }


def prueba(c: dict) -> list[str]:
    checks = [
        ("archivo = municipios × meses", c["total"], c["municipios"] * c["meses"]),
        ("total = válidos + faltantes", c["total"], c["validos"] + c["faltantes"]),
        ("válidos = dentro + fuera", c["validos"], c["dentro"] + c["fuera"]),
        ("dentro = 2023 + 2024 + 2025", c["dentro"], c["estado_A_2023"] + c["otros_2024"] + c["estado_B_2025"]),
        ("celdas simuladas = dentro × 6 categorías", c["celdas_simuladas_por_categoria"], c["dentro"] * 6),
    ]
    lines = ["PRUEBA DE QUE CUADRA (Sankey: lo que entra a cada nodo = lo que sale)"]
    for name, a, b in checks:
        ok = a == b
        lines.append(f"{name}: {a} = {b} -> {'OK' if ok else 'ERROR'}")
        if not ok:
            raise AssertionError(lines[-1])
    lines.append(
        f"Registros del archivo sin usar en mis figuras: {c['fuera']} de {c['total']} ({c['pct_no_usado']:.2f} %)"
    )
    return lines


def main() -> None:
    c = contar()
    lines = prueba(c)
    EVIDENCE_DIR.mkdir(exist_ok=True)
    (EVIDENCE_DIR / "flujo_validacion.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (EVIDENCE_DIR / "C_conteo_sankey.json").write_text(json.dumps(c, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
