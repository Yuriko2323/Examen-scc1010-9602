"""Parte C · relleno por regiones con dos métodos de corte y Sankey medido (tarjeta 3).

Regiones: categoría × trimestre (1 categoría × 3 meses) = 6 × 12 = 72 regiones.
Se descartaron los bloques de 4 × 4 de la rejilla porque mezclaban categorías
distintas (Sombreros con Joyería) y su promedio no significa nada para el lector.
Seis clases (tarjeta 3) por intervalos iguales y por cuantiles.
El Sankey usa los conteos de src/medir_flujo.py; aquí no se escribe ningún número a mano.
"""
from __future__ import annotations
import io
import sys
import json
import html
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import OUT_DIR, EVIDENCE_DIR, load_simulated_data, sales_matrix, CATEGORY_SHORT
from medir_flujo import contar, prueba

N_CLASSES = 6
MESES_POR_REGION = 3
DPI = 300
F = 8.0
GRIS = "#BDBDBD"
CLASS_COLORS = ListedColormap(matplotlib.colormaps["viridis"](np.linspace(0, 1, N_CLASSES)))


def build_regions(Z: np.ndarray, dates: pd.DatetimeIndex):
    n_cat, n_month = Z.shape
    n_q = n_month // MESES_POR_REGION
    R = np.full((n_cat, n_q), np.nan)
    rows = []
    for i in range(n_cat):
        for q in range(n_q):
            block = Z[i, q * MESES_POR_REGION:(q + 1) * MESES_POR_REGION]
            vals = block[np.isfinite(block)]
            R[i, q] = vals.mean() if vals.size else np.nan
            d = dates[q * MESES_POR_REGION]
            rows.append({"categoria": CATEGORY_SHORT[i], "trimestre": f"{d.year}-T{(d.month - 1) // 3 + 1}",
                         "n_meses": int(vals.size), "media_piezas_mes": round(float(R[i, q]), 2)})
    labels = [f"T{(dates[q * 3].month - 1) // 3 + 1}\n{dates[q * 3]:%y}" for q in range(n_q)]
    return R, pd.DataFrame(rows), labels


def classify(values: np.ndarray, mode: str):
    v = values[np.isfinite(values)]
    if mode == "iguales":
        cuts = np.linspace(v.min(), v.max(), N_CLASSES + 1)
    else:
        cuts = np.quantile(v, np.linspace(0, 1, N_CLASSES + 1))
    ids = np.full(values.shape, -1, dtype=int)
    m = np.isfinite(values)
    ids[m] = np.clip(np.searchsorted(cuts[1:-1], values[m], side="right"), 0, N_CLASSES - 1)
    counts = np.bincount(ids[m], minlength=N_CLASSES)
    return ids, cuts, counts


def draw_map(ax, R, ids, labels, title, counts, n_missing):
    shown = np.ma.masked_less(ids, 0)
    ax.set_facecolor(GRIS)
    ax.imshow(shown, cmap=CLASS_COLORS, norm=BoundaryNorm(np.arange(-0.5, N_CLASSES), N_CLASSES),
              aspect="auto", interpolation="nearest")
    for (i, q), c in np.ndenumerate(ids):
        if c >= 0:
            ax.text(q, i, f"C{c + 1}", ha="center", va="center", fontsize=7.5,
                    color="white" if c < 3 else "black")
    ax.set_yticks(range(R.shape[0]))
    ax.set_yticklabels(CATEGORY_SHORT, fontsize=F)
    ax.set_xticks(range(R.shape[1]))
    ax.set_xticklabels(labels, fontsize=F)
    ax.set_xlabel("Trimestre (región = 1 categoría × 3 meses)", fontsize=9)
    ax.set_ylabel("Categoría", fontsize=9)
    ax.set_title(title, fontsize=11)
    handles = [Patch(facecolor=CLASS_COLORS(k), edgecolor="k", lw=0.4, label=f"C{k + 1} (n={counts[k]})")
               for k in range(N_CLASSES)]
    handles.append(Patch(facecolor=GRIS, edgecolor="k", lw=0.4, label=f"Sin dato (n={n_missing})"))
    ax.legend(handles=handles, ncol=7, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.27),
              frameon=False, handlelength=1.2, columnspacing=0.8)


def draw_hist(ax, values, cuts, title):
    v = values[np.isfinite(values)]
    bins = np.linspace(v.min(), v.max(), 91)
    n, edges, patches = ax.hist(v, bins=bins, edgecolor="white", lw=0.4)
    for p, left, right in zip(patches, edges[:-1], edges[1:]):
        c = np.clip(np.searchsorted(cuts[1:-1], (left + right) / 2, side="right"), 0, N_CLASSES - 1)
        p.set_facecolor(CLASS_COLORS(c))
    for k, cut in enumerate(cuts):
        ax.axvline(cut, color="#C0392B", ls="--", lw=0.9)
    ymax = ax.get_ylim()[1]
    for k in range(N_CLASSES):
        mid = (cuts[k] + cuts[k + 1]) / 2
        ax.text(mid, ymax * 0.97, f"C{k + 1}", ha="center", va="top", fontsize=7.5, color="#C0392B")
    ax.set_xlabel("Media de la región (piezas/mes)", fontsize=9)
    ax.set_ylabel("Regiones (conteo)", fontsize=9)
    ax.set_title(title, fontsize=9.5)
    ax.tick_params(labelsize=F)
    ax.text(0.99, 0.80, "Cortes:\n" + "\n".join(f"{c:,.0f}" for c in cuts), transform=ax.transAxes,
            ha="right", va="top", fontsize=7.5, color="#C0392B",
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85))


def band(ax, x0, x1, a0, b0, a1, b1, color, alpha=0.55):
    t = np.linspace(0, 1, 60)
    s = 3 * t ** 2 - 2 * t ** 3
    x = x0 + (x1 - x0) * t
    ax.fill_between(x, a0 + (a1 - a0) * s, b0 + (b1 - b0) * s, color=color, alpha=alpha, lw=0)


def draw_sankey(c: dict):
    T = c["total"]
    h = lambda n: n / T
    fig, ax = plt.subplots(figsize=(11, 6))
    fig.subplots_adjust(left=0.03, right=0.97, top=0.86, bottom=0.17)
    ax.set_xlim(-0.2, 3.75)
    ax.set_ylim(-0.08, 1.16)
    ax.axis("off")
    w = 0.09
    gap = 0.06
    node = "#4A6B8A"

    def box(x, y0, y1, color=node):
        ax.add_patch(Rectangle((x, y0), w, max(y1 - y0, 0.002), facecolor=color, edgecolor="black", lw=0.6))

    # Columna 0 y 1: archivo y válidos.
    box(0, 0, 1)
    box(1, 0, h(c["validos"]))
    band(ax, w, 1, 0, 1, 0, h(c["validos"]), "#9DB4C8")
    # Columna 2: fuera (abajo) y dentro (arriba).
    y_out = (0, h(c["fuera"]))
    y_in = (h(c["fuera"]) + gap, h(c["fuera"]) + gap + h(c["dentro"]))
    box(2, *y_out, color="#9E9E9E")
    box(2, *y_in, color="#2E7D5B")
    band(ax, 1 + w, 2, 0, h(c["fuera"]), *y_out, "#BDBDBD")
    band(ax, 1 + w, 2, h(c["fuera"]), h(c["validos"]), *y_in, "#7FBF9F")
    # Columna 3: tres años del recorte, separados para poder leerlos.
    parts = [("Estado A · 2023", c["estado_A_2023"], "#7B5EA7"),
             ("2024 (otros pasos)", c["otros_2024"], "#9E9E9E"),
             ("Estado B · 2025", c["estado_B_2025"], "#D9822B")]
    y_src = y_in[0]
    y_dst = y_in[0] - 0.06
    for label, n, col in parts:
        d0, d1 = y_dst, y_dst + h(n)
        band(ax, 2 + w, 3, y_src, y_src + h(n), d0, d1, col, 0.75)
        box(3, d0, d1, col)
        ax.text(3 + w + 0.04, (d0 + d1) / 2, f"{label}: {n} registros", va="center", fontsize=9)
        y_src += h(n)
        y_dst = d1 + 0.045

    ax.text(w / 2, 0.5, f"Archivo · {c['total']} registros", ha="center", va="center", fontsize=9,
            color="white", rotation=90, weight="bold")
    ax.text(1 + w / 2, 0.5, f"Válidos {c['validos']}", ha="center", va="center", fontsize=9,
            color="white", rotation=90, weight="bold")
    ax.text(1 + w / 2, -0.04, f"Faltantes: {c['faltantes']}", ha="center", va="top", fontsize=9)
    ax.text(2 + w + 0.05, y_out[1] / 2, f"Fuera del recorte: {c['fuera']} registros\n"
            f"(otros {c['municipios'] - 1} municipios, {c['pct_no_usado']:.1f} % del archivo)",
            ha="left", va="center", fontsize=9, color="#555555")
    ax.text(2 - 0.04, (y_in[0] + y_in[1]) / 2, f"Dentro: Bécal {c['dentro']}", ha="right", va="center",
            fontsize=9, weight="bold", color="#2E7D5B")
    for x, t in zip([0, 1, 2, 3], ["Archivo base", "Validez de la variable", "Recorte (municipio)",
                                   "Estados de la animación"]):
        ax.text(x + w / 2, 1.13, t, ha="center", va="bottom", fontsize=10, weight="bold")
    fig.suptitle(f"¿Qué hice con mi archivo? Registros mensuales de {c['archivo']} (unidad: registros = municipio × mes)",
                 fontsize=11.5)
    fig.text(0.03, 0.03,
             f"Conteos impresos por src/medir_flujo.py. {c['total']} = {c['municipios']} municipios × {c['meses']} meses; "
             f"usé {c['dentro']} ({100 * c['dentro'] / c['total']:.1f} %). Cada registro de Bécal se repartió en 6 categorías "
             f"SIMULADAS ({c['celdas_simuladas_por_categoria']} celdas).\nLos totales municipales del archivo son HIPOTÉTICOS. "
             "Ancho de cada banda proporcional al número de registros.", fontsize=8.5)
    return fig


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    EVIDENCE_DIR.mkdir(exist_ok=True)
    pivot = sales_matrix(load_simulated_data())
    Z = pivot.to_numpy(dtype=float)
    R, table, labels = build_regions(Z, pivot.columns)
    table.to_csv(EVIDENCE_DIR / "C_regiones.csv", index=False, encoding="utf-8")
    n_missing = int(np.isnan(R).sum())
    n_missing_cells = int(np.isnan(Z).sum())

    res = {}
    for mode in ("iguales", "cuantiles"):
        res[mode] = classify(R, mode)

    fig = plt.figure(figsize=(16, 9.5))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.25, 1], hspace=0.62, wspace=0.18,
                          left=0.07, right=0.98, top=0.90, bottom=0.10)
    titles = {"iguales": "Intervalos iguales · 6 clases", "cuantiles": "Cuantiles · 6 clases"}
    for col, mode in enumerate(("iguales", "cuantiles")):
        ids, cuts, counts = res[mode]
        draw_map(fig.add_subplot(gs[0, col]), R, ids, labels, titles[mode], counts, n_missing)
        draw_hist(fig.add_subplot(gs[1, col]), R, cuts, "Histograma de las 72 regiones con los cortes de " +
                  ("intervalos iguales" if mode == "iguales" else "cuantiles"))
    fig.suptitle("Mismas 72 regiones (categoría × trimestre), dos formas de cortar en 6 clases", fontsize=14)
    fig.text(0.07, 0.015,
             f"Valor de cada región = media de 3 meses de ventas SIMULADAS (piezas/mes), Bécal 2023–2025, a partir de "
             f"totales municipales HIPOTÉTICOS.\nRegiones sin dato (gris): {n_missing} de {R.size}; celdas sin dato en la "
             f"rejilla 6 × 36: {n_missing_cells}. Fuente: datos/dataset_becal_categorias_simulado.csv · src/parte_c.py.",
             fontsize=8.5)
    fig.savefig(OUT_DIR / "C_cortes.png", dpi=DPI)
    plt.close(fig)

    # Números para las frases falsas del reporte.
    ids_i, cuts_i, counts_i = res["iguales"]
    ids_q, cuts_q, counts_q = res["cuantiles"]
    som = R[0]
    resto = R[1:]
    notes = {
        "regiones": int(R.size), "sin_dato": n_missing,
        "iguales": {"cortes": [round(float(x), 1) for x in cuts_i], "conteos": counts_i.tolist(),
                    "regiones_en_C1": int(counts_i[0]),
                    "regiones_no_sombreros_en_C1": int((ids_i[1:] == 0).sum()),
                    "rango_no_sombreros": [round(float(np.nanmin(resto)), 1), round(float(np.nanmax(resto)), 1)]},
        "cuantiles": {"cortes": [round(float(x), 1) for x in cuts_q], "conteos": counts_q.tolist(),
                      "C6_rango": [round(float(cuts_q[5]), 1), round(float(cuts_q[6]), 1)],
                      "C5_rango": [round(float(cuts_q[4]), 1), round(float(cuts_q[5]), 1)],
                      "sombreros_min_region": round(float(np.nanmin(som)), 1),
                      "abanicos_max_region": round(float(np.nanmax(R[1])), 1)},
    }
    (EVIDENCE_DIR / "C_cortes_interpretacion.json").write_text(json.dumps(notes, ensure_ascii=False, indent=2),
                                                              encoding="utf-8")

    # C3. Sankey con los conteos de medir_flujo.py.
    c = contar()
    lines = prueba(c)
    fig = draw_sankey(c)
    fig.savefig(OUT_DIR / "C_sintesis.png", dpi=DPI)
    buf = io.StringIO()
    fig.savefig(buf, format="svg")
    plt.close(fig)
    svg = buf.getvalue()
    svg = svg[svg.index("<svg"):]
    page = f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><title>C_sintesis · Sankey medido</title>
<style>body{{font-family:sans-serif;max-width:1100px;margin:2em auto;padding:0 1em}}
svg{{width:100%;height:auto}} pre{{background:#f3f3f3;padding:1em;overflow-x:auto}}</style></head>
<body><h1>Sankey medido · registros de {html.escape(c['archivo'])}</h1>
{svg}
<h2>Prueba de que cuadra (salida de src/medir_flujo.py)</h2>
<pre>{html.escape(chr(10).join(lines))}</pre>
<p>Datos municipales HIPOTÉTICOS; reparto por categoría SIMULADO.</p></body></html>"""
    (OUT_DIR / "C_sintesis.html").write_text(page, encoding="utf-8")

    print("PARTE C · RESUMEN")
    print(f"Regiones: {R.size} (6 categorías × {R.shape[1]} trimestres); sin dato: {n_missing}.")
    print(f"Intervalos iguales · cortes {np.round(cuts_i).astype(int).tolist()} · conteos {counts_i.tolist()}")
    print(f"Cuantiles · cortes {np.round(cuts_q).astype(int).tolist()} · conteos {counts_q.tolist()}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
