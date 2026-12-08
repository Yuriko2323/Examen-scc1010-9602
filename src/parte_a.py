"""Parte A · figura 2D por defecto y figura decidida (tarjeta 3).

Tarjeta 3: ancho final 85 mm y paleta jet. Se sustituye jet por viridis
(verificación 6: jet no es perceptualmente ordenada ni legible en grises).
La escala de color es logarítmica porque Sombreros (media 7,931 piezas/mes)
vale ~4–7 veces más que las demás categorías: con escala lineal, cinco de las
seis filas quedan en el mismo tono y la figura no responde la pregunta.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import OUT_DIR, EVIDENCE_DIR, load_simulated_data, sales_matrix, CATEGORY_SHORT

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
WIDTH_MM = 85.0
HEIGHT_MM = 122.0
PRINT_MM = 85.0      # ancho al que se imprime la figura (A en la fórmula)
FONT_MIN = 8.0       # letra más pequeña usada en la figura (f en la fórmula)


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    df = load_simulated_data()
    pivot = sales_matrix(df)
    Z = pivot.to_numpy(dtype=float)
    dates = pivot.columns

    # A.1 Figura por defecto: llamada mínima, sin decidir nada.
    plt.figure()
    plt.pcolormesh(Z)
    plt.savefig(OUT_DIR / "A_por_defecto.png")
    plt.close()

    # A.3 Figura decidida.
    plt.rcParams.update({"font.size": FONT_MIN, "font.family": "DejaVu Sans"})
    W = WIDTH_MM / 25.4
    H = HEIGHT_MM / 25.4
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0.30, 0.47, 0.50, 0.46])
    cax = fig.add_axes([0.30, 0.335, 0.50, 0.02])

    norm = LogNorm(vmin=600, vmax=12000)
    x_edges = np.arange(Z.shape[1] + 1)
    y_edges = np.arange(Z.shape[0] + 1)
    mesh = ax.pcolormesh(x_edges, y_edges, Z, cmap="viridis", norm=norm, shading="flat")
    ax.set_ylim(Z.shape[0], 0)
    ax.set_yticks(np.arange(6) + 0.5)
    ax.set_yticklabels(CATEGORY_SHORT)
    ax.set_ylabel("Categoría artesanal", labelpad=2)
    ax.set_xticks([6, 18, 30])
    ax.set_xticklabels(["2023", "2024", "2025"])
    ax.set_xticks(np.arange(0, 37, 3), minor=True)
    ax.tick_params(axis="x", which="major", length=0)
    ax.set_xlabel("Mes (marcas cada 3 meses; línea blanca = enero)")
    for yr in (12, 24):
        ax.axvline(yr, color="white", lw=0.8)

    # El color no es la única pista: media anual de cada categoría escrita al lado.
    means = Z.mean(axis=1)
    ax2 = ax.secondary_yaxis("right")
    ax2.set_yticks(np.arange(6) + 0.5)
    ax2.set_yticklabels([f"{m:,.0f}" for m in means])
    ax2.tick_params(length=0)
    ax2.set_ylabel("Media 2023–25 (piezas/mes)", labelpad=4)
    fig.text(0.03, 0.975, "Ventas mensuales SIMULADAS · Bécal", ha="left", va="top",
             fontsize=8.5, weight="bold")

    cb = fig.colorbar(mesh, cax=cax, orientation="horizontal")
    cb.ax.xaxis.set_major_locator(FixedLocator([1000, 2000, 5000, 10000]))
    cb.ax.xaxis.set_minor_locator(NullLocator())
    cb.ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    cb.set_label("Piezas vendidas (piezas/mes, escala log)")

    annual = [Z[:, i * 12:(i + 1) * 12].sum() for i in range(3)]
    caption = (
        f"Sombreros vende {means[0] / means[1]:.1f}× lo de Abanicos (medias\n"
        f"{means[0]:,.0f} y {means[1]:,.0f} piezas/mes) y las seis categorías\n"
        f"suben y bajan en los mismos meses. Total anual:\n"
        f"{annual[0]:,.0f} (2023) → {annual[2]:,.0f} (2025), {(annual[2] / annual[0] - 1) * 100:.0f} %.\n"
        "DATOS SIMULADOS (semilla 20261207) desde totales\n"
        "municipales HIPOTÉTICOS (datos/dataset_becal.csv);\n"
        "no son ventas observadas ni tienen incertidumbre\n"
        "estimada. Rejilla 6 × 36. Script: src/parte_a.py."
    )
    fig.text(0.03, 0.02, caption, ha="left", va="bottom", fontsize=FONT_MIN, linespacing=1.25)
    fig.savefig(OUT_DIR / "A_decidida.png", dpi=300)
    fig.savefig(OUT_DIR / "A_decidida.pdf")
    plt.close(fig)
    plt.rcdefaults()

    # A.5 Antes y después lado a lado.
    before = plt.imread(OUT_DIR / "A_por_defecto.png")
    after = plt.imread(OUT_DIR / "A_decidida.png")
    fig, axes = plt.subplots(1, 2, figsize=(11, 6.2), gridspec_kw={"width_ratios": [1.33, 1]})
    for a, img, title in zip(axes, (before, after),
                             ("a) Por defecto: plt.pcolormesh(Z)", "b) Decidida: 85 mm, viridis, escala log")):
        a.imshow(img)
        a.set_title(title, fontsize=11)
        a.axis("off")
    fig.text(0.01, 0.01, "Mismo dato en ambas: ventas mensuales SIMULADAS por categoría, Bécal 2023–2025.",
             fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(OUT_DIR / "A_antes_despues.png", dpi=300)
    plt.close(fig)

    f_final = FONT_MIN * PRINT_MM / (25.4 * W)
    lines = [
        "PARTE A · TAMAÑO DE LETRA",
        f"f = {FONT_MIN:.1f} pt (letra más pequeña: marcas de eje, pie, barra)",
        f"W = {WIDTH_MM:.0f} mm / 25.4 = {W:.4f} in",
        f"A = {PRINT_MM:.0f} mm (ancho de impresión)",
        f"f_final = {FONT_MIN:.1f} × {PRINT_MM:.0f} / (25.4 × {W:.4f}) = {f_final:.2f} pt  -> {'OK' if f_final >= 8 else 'FALLA'}",
        f"Medias por categoría (piezas/mes): " + ", ".join(f"{c} {m:,.0f}" for c, m in zip(CATEGORY_SHORT, means)),
        f"Totales anuales: 2023 {annual[0]:,.0f} · 2024 {annual[1]:,.0f} · 2025 {annual[2]:,.0f}",
    ]
    EVIDENCE_DIR.mkdir(exist_ok=True)
    (EVIDENCE_DIR / "A_tamano_letra.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
