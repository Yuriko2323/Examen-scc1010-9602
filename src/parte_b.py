"""Parte B · superficie 3D, cámara opuesta, transformación y luz.
Tarjeta 3: elev=15°, azim=135°; luz azim=135°, altura=30°;
rotación -30° alrededor del máximo P y traslación posterior (+10,-5).
Todas las figuras estáticas se exportan a 300 dpi.
"""
from __future__ import annotations
import sys
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize, LightSource
from matplotlib.cm import ScalarMappable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import (OUT_DIR, EVIDENCE_DIR, load_simulated_data, sales_matrix, CATEGORY_SHORT,
                    stepped_grid, stepped_facecolors)

DPI = 300
ELEV = 15
AZIM = 135
LIGHT_AZIM = 135
LIGHT_ALT = 30
VERT_EXAG = 1.0
SPECULAR = 0.0
MIN_FONT = 8.0
MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def configure_3d(ax, dates, vmax: float) -> None:
    ax.view_init(elev=ELEV, azim=AZIM)
    ax.set_proj_type("persp")
    ax.set_xlabel("Mes (x = índice 0–35)", labelpad=16, fontsize=9)
    ax.set_ylabel("Categoría (y = índice 0–5)", labelpad=16, fontsize=9)
    ax.set_zlabel("Ventas (piezas/mes)", labelpad=10, fontsize=9)
    ax.set_yticks(np.arange(6))
    ax.set_yticklabels(CATEGORY_SHORT, fontsize=MIN_FONT)
    tick_pos = np.arange(0, len(dates), 6)
    ax.set_xticks(tick_pos)
    ax.set_xticklabels([f"{MESES[dates[i].month - 1]}-{dates[i]:%y}" for i in tick_pos], fontsize=MIN_FONT)
    ax.tick_params(axis="z", labelsize=MIN_FONT)
    ax.set_zlim(0, vmax * 1.08)
    ax.set_box_aspect((3.0, 1.6, 1.0), zoom=1.15)
    ax.set_title(
        f"Ventas SIMULADAS · cámara elev={ELEV}°, azim={AZIM}° · perspectiva · exageración vertical ×{VERT_EXAG:g}",
        fontsize=11, pad=14,
    )


def add_source_caption(fig, extra: str = "") -> None:
    text = (
        "Fuente: datos/dataset_becal_categorias_simulado.csv. Escenario SIMULADO, "
        "distribuido desde totales municipales HIPOTÉTICOS; no representa ventas observadas. "
        "No se estiman intervalos de incertidumbre."
    )
    if extra:
        text += " " + extra
    import textwrap
    fig.text(0.04, 0.02, "\n".join(textwrap.wrap(text, 150)), ha="left", va="bottom", fontsize=8.0)


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    EVIDENCE_DIR.mkdir(exist_ok=True)
    df = load_simulated_data()
    pivot = sales_matrix(df)
    Z = pivot.to_numpy(dtype=float)
    n_cat, n_month = Z.shape
    X, Y = np.meshgrid(np.arange(n_month), np.arange(n_cat))
    dates = pivot.columns
    vmax = float(np.nanmax(Z))
    vmin = 0.0
    cmap = matplotlib.colormaps["viridis"]
    norm = Normalize(vmin=vmin, vmax=vmax)

    # B1/B2. Superficie escalonada: una meseta por celda con el color exacto de su valor.
    XS, YS, ZS = stepped_grid(Z)
    face = stepped_facecolors(ZS, cmap, norm)
    mesh_note = ("Rejilla 6 categorías × 36 meses SIN interpolar: cada meseta de 1 × 1 es una celda del dato "
                 "(no hay rampas entre categorías porque es un eje ordinal).")
    for azim, fname, label in (
        (AZIM, "B_superficie.png", "Vista de la tarjeta"),
        (AZIM + 180, "B_vista_opuesta.png", "Vista opuesta (azimut + 180°)"),
    ):
        fig = plt.figure(figsize=(11, 6.2))
        ax = fig.add_axes([0.0, 0.1, 0.80, 0.85], projection="3d")
        ax.plot_surface(XS, YS, ZS, facecolors=face, linewidth=0.1, edgecolor="0.4",
                        antialiased=False, rstride=1, cstride=1, shade=False)
        configure_3d(ax, dates, vmax)
        ax.view_init(elev=ELEV, azim=azim)
        ax.set_title(f"{label} · elev={ELEV}°, azim={azim}° · perspectiva · exageración vertical ×{VERT_EXAG:g}",
                     fontsize=11, pad=10)
        sm = ScalarMappable(norm=norm, cmap=cmap)
        sm.set_array([])
        cb = fig.colorbar(sm, cax=fig.add_axes([0.89, 0.3, 0.014, 0.45]))
        cb.set_label("Piezas vendidas simuladas (piezas/mes)", fontsize=9)
        cb.ax.tick_params(labelsize=MIN_FONT)
        add_source_caption(fig, mesh_note)
        fig.savefig(OUT_DIR / fname, dpi=DPI, bbox_inches="tight")
        plt.close(fig)

    # B3. P es la celda de valor máximo en coordenadas (x=mes, y=categoría).
    iy, ix = np.unravel_index(np.nanargmax(Z), Z.shape)
    Px, Py = float(ix), float(iy)
    theta = np.deg2rad(-30.0)
    c, s = np.cos(theta), np.sin(theta)
    T_minus_P = np.array([[1, 0, -Px], [0, 1, -Py], [0, 0, 1]], dtype=float)
    R_minus_30 = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=float)
    T_plus_P = np.array([[1, 0, Px], [0, 1, Py], [0, 0, 1]], dtype=float)
    T_translate = np.array([[1, 0, 10], [0, 1, -5], [0, 0, 1]], dtype=float)
    # La multiplicación se lee de derecha a izquierda: rotar alrededor de P y luego trasladar.
    T = T_translate @ T_plus_P @ R_minus_30 @ T_minus_P

    points = {
        "esquina_00": np.array([0.0, 0.0, 1.0]),
        "esquina_opuesta": np.array([float(n_month - 1), float(n_cat - 1), 1.0]),
        "maximo_P": np.array([Px, Py, 1.0]),
    }
    numpy_results = {}
    lines = [
        "B3 · TRANSFORMACIÓN HOMOGÉNEA (cálculo NumPy)",
        f"P = (x=índice_mes {Px:.0f}, y=índice_categoría {Py:.0f})",
        f"Fecha y categoría de P: {dates[ix]:%Y-%m} · {CATEGORY_SHORT[iy]}",
        f"Valor máximo: {Z[iy, ix]:.0f} piezas/mes (SIMULADO)",
        "Orden: T = T_tras(+10,-5) · T_P · R(-30°) · T_-P",
        "T_-P =\n" + np.array2string(T_minus_P, precision=8),
        "R(-30°) =\n" + np.array2string(R_minus_30, precision=8),
        "T_P =\n" + np.array2string(T_plus_P, precision=8),
        "T_tras =\n" + np.array2string(T_translate, precision=8),
        "Matriz producto T =\n" + np.array2string(T, precision=8),
    ]
    for name, point in points.items():
        result = T @ point
        numpy_results[name] = result[:2]
        lines.append(
            f"{name}: entrada=({point[0]:.8f},{point[1]:.8f},1); "
            f"salida=({result[0]:.8f},{result[1]:.8f},1)"
        )

    manual_path = EVIDENCE_DIR / "B_manual.json"
    if manual_path.exists():
        manual = json.loads(manual_path.read_text(encoding="utf-8"))
        manual_matrix = manual.get("matriz_producto")
        if manual_matrix is not None:
            manual_matrix = np.asarray(manual_matrix, dtype=float)
            if manual_matrix.shape != (3, 3):
                raise ValueError("B_manual.json: matriz_producto debe ser de dimensión 3×3.")
            lines.append("Diferencia matriz manual − NumPy =\n" + np.array2string(manual_matrix - T, precision=10))
        for name in ("esquina_00", "esquina_opuesta"):
            if manual.get(name) is not None:
                manual_xy = np.asarray(manual[name], dtype=float)
                if manual_xy.shape != (2,):
                    raise ValueError(f"B_manual.json: {name} debe contener [x,y].")
                difference = manual_xy - numpy_results[name]
                lines.append(
                    f"{name}: manual={manual_xy.tolist()}, NumPy={numpy_results[name].tolist()}, "
                    f"diferencia={difference.tolist()}"
                )
    else:
        lines.append(
            "COMPARACIÓN MANUAL PENDIENTE: realizar las operaciones en hoja 2, "
            "fotografiar la hoja y completar B_manual.json con esos resultados propios."
        )
    (EVIDENCE_DIR / "B_transformacion_numpy.txt").write_text("\n\n".join(lines) + "\n", encoding="utf-8")

    corners = np.array([
        [0, 0], [n_month - 1, 0], [n_month - 1, n_cat - 1], [0, n_cat - 1], [0, 0]
    ], dtype=float)
    corners_h = np.column_stack([corners, np.ones(len(corners))])
    transformed = (T @ corners_h.T).T[:, :2]
    fig, ax = plt.subplots(figsize=(9, 6))
    fig.subplots_adjust(bottom=0.22)
    ax.plot(corners[:, 0], corners[:, 1], "o-", lw=2.2, label="Rejilla original", color="#2864A5")
    ax.plot(transformed[:, 0], transformed[:, 1], "s--", lw=2.2, label="Después de T", color="#D97706")
    ax.scatter([Px], [Py], marker="*", s=220, label="P: máximo de ventas", color="#17804A", edgecolor="black", zorder=5)
    ax.set_xlabel("Coordenada x · índice de mes", fontsize=9)
    ax.set_ylabel("Coordenada y · índice de categoría", fontsize=9)
    ax.set_title("Contorno de la rejilla antes y después de T", fontsize=12, pad=12)
    ax.tick_params(labelsize=MIN_FONT)
    ax.grid(alpha=0.25)
    ax.legend(fontsize=9, loc="best")
    ax.set_aspect("equal", adjustable="datalim")
    fig.text(
        0.02, 0.035,
        f"P=({Px:.0f},{Py:.0f}) · {CATEGORY_SHORT[iy]}, {dates[ix]:%Y-%m}, {Z[iy, ix]:,.0f} piezas/mes. "
        "T = T_tras(+10,−5) · T_P · R(−30°) · T_−P. Coordenadas en índices de rejilla. "
        "Datos derivados de un escenario SIMULADO; totales base HIPOTÉTICOS.",
        ha="left", va="bottom", fontsize=8.0, wrap=True,
    )
    fig.savefig(OUT_DIR / "B_transformacion.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    # B3 complementaria: mapa 2D para apoyar la identificación de rasgos en las dos cámaras.
    fig, ax = plt.subplots(figsize=(12, 4.8))
    im = ax.imshow(Z, aspect="auto", cmap=cmap, norm=norm, interpolation="nearest")
    ax.set_yticks(np.arange(n_cat))
    ax.set_yticklabels(CATEGORY_SHORT, fontsize=MIN_FONT)
    tick_idx = np.arange(0, n_month, 3)
    ax.set_xticks(tick_idx)
    ax.set_xticklabels([dates[i].strftime("%b-%Y") for i in tick_idx], rotation=35, ha="right", fontsize=MIN_FONT)
    ax.set_xlabel("Mes", fontsize=9)
    ax.set_ylabel("Categoría artesanal", fontsize=9)
    ax.set_title("Referencia 2D de ventas simuladas · rejilla completa", fontsize=12)
    cb = fig.colorbar(im, ax=ax, pad=0.02)
    cb.set_label("Piezas/mes", fontsize=9)
    cb.ax.tick_params(labelsize=MIN_FONT)
    fig.text(0.015, 0.015,
             "Referencia para localizar rasgos que una cámara 3D puede ocultar. Escenario SIMULADO; no ventas observadas.",
             fontsize=8.0)
    fig.savefig(EVIDENCE_DIR / "B_referencia_2D.png", dpi=DPI, bbox_inches="tight")
    plt.close(fig)

    # B4. Relieve sombreado en planta (hillshade) con la luz de la tarjeta y la opuesta.
    # El relieve se calcula con z en miles de piezas/mes y celdas de 1 × 1 (índices de rejilla).
    Zk = Z / 1000.0
    UP = 6
    norm_k = Normalize(vmin=vmin / 1000.0, vmax=vmax / 1000.0)
    # Hundimiento a localizar: el mínimo local más profundo de la fila Sombreros a lo largo del tiempo.
    row = Z[0]
    depth = np.full(row.shape, -np.inf)
    for j in range(1, len(row) - 1):
        if row[j] < row[j - 1] and row[j] < row[j + 1]:
            depth[j] = min(row[j - 1], row[j + 1]) - row[j]
    jd = int(np.argmax(depth))
    dip = {"x_indice_mes": jd, "y_indice_categoria": 0, "fecha": dates[jd].strftime("%Y-%m"),
           "categoria": CATEGORY_SHORT[0], "valor": int(row[jd]),
           "vecino_anterior": int(row[jd - 1]), "vecino_siguiente": int(row[jd + 1]),
           "profundidad": int(depth[jd])}

    def light_figure(azimuth: int, filename: str, title: str) -> None:
        light = LightSource(azdeg=azimuth, altdeg=LIGHT_ALT)
        # Cada celda se repite UP×UP veces (np.kron, sin interpolar valores) para que la luz
        # marque los escalones entre celdas vecinas, como en la superficie escalonada de B1.
        Zup = np.kron(Zk, np.ones((UP, UP)))
        rgb = light.shade(Zup, cmap=cmap, norm=norm_k, vert_exag=VERT_EXAG, dx=1 / UP, dy=1 / UP,
                          blend_mode="soft")
        fig, ax = plt.subplots(figsize=(11, 4.6))
        fig.subplots_adjust(left=0.1, right=0.9, bottom=0.30, top=0.88)
        ax.imshow(rgb, aspect="auto", interpolation="nearest",
                  extent=(-0.5, n_month - 0.5, n_cat - 0.5, -0.5))
        ax.set_yticks(np.arange(n_cat))
        ax.set_yticklabels([f"{i} · {c}" for i, c in enumerate(CATEGORY_SHORT)], fontsize=MIN_FONT)
        ticks = np.arange(0, n_month, 3)
        ax.set_xticks(ticks)
        ax.set_xticklabels([f"{i}\n{MESES[dates[i].month - 1]}-{dates[i]:%y}" for i in ticks], fontsize=MIN_FONT)
        ax.set_xlabel("Mes (índice x de la rejilla)", fontsize=9)
        ax.set_ylabel("Categoría (índice y)", fontsize=9)
        ax.add_patch(plt.Rectangle((jd - 0.8, -0.48), 1.6, 0.96, fill=False, ec="red", lw=1.0, ls="--"))
        ax.annotate(f"x={jd}, y=0: {row[jd]:,.0f} (vecinos {row[jd-1]:,.0f} y {row[jd+1]:,.0f})",
                    xy=(jd, 0.4), xytext=(jd + 2, 2.6), color="white", fontsize=8.5, weight="bold",
                    arrowprops=dict(arrowstyle="->", color="red"))
        # Flecha que indica de dónde viene la luz (0° = arriba, sentido horario).
        ang = np.deg2rad(azimuth)
        ax.annotate("", xy=(0.955, 0.5), xytext=(0.955 + 0.035 * np.sin(ang), 0.5 + 0.08 * np.cos(ang)),
                    xycoords="figure fraction", arrowprops=dict(arrowstyle="->", lw=2, color="#D97706"))
        fig.text(0.955, 0.66, f"luz\n{azimuth}°", ha="center", fontsize=8.5, color="#D97706")
        ax.set_title(title, fontsize=11)
        sm = ScalarMappable(norm=norm, cmap=cmap)
        sm.set_array([])
        cb = fig.colorbar(sm, ax=ax, pad=0.015, fraction=0.035)
        cb.set_label("Piezas/mes (color sin sombrear)", fontsize=8)
        cb.ax.tick_params(labelsize=MIN_FONT)
        add_source_caption(
            fig,
            f"LightSource(azdeg={azimuth}, altdeg={LIGHT_ALT}), blend_mode='soft', modelo difuso de Lambert sin "
            "término especular (especular = 0). Relieve con z en miles de piezas/mes, celdas de 1 × 1 repetidas 6 × 6 sin interpolar, "
            f"exageración ×{VERT_EXAG:g}. Misma paleta y misma normalización en las dos figuras de luz.",
        )
        fig.savefig(OUT_DIR / filename, dpi=DPI)
        plt.close(fig)

    light_figure(LIGHT_AZIM, "B_luz_tarjeta.png", f"Luz de la tarjeta · azimut {LIGHT_AZIM}°, altura {LIGHT_ALT}°")
    light_figure(LIGHT_AZIM + 180, "B_luz_opuesta.png",
                 f"Luz opuesta · azimut {LIGHT_AZIM + 180}°, altura {LIGHT_ALT}°")

    result_summary = {
        "P": {"x_indice_mes": int(Px), "y_indice_categoria": int(Py),
              "fecha": dates[ix].strftime("%Y-%m"), "categoria": CATEGORY_SHORT[iy],
              "ventas_simuladas_piezas_mes": int(Z[iy, ix])},
        "T": T.tolist(),
        "esquina_00_transformada": numpy_results["esquina_00"].tolist(),
        "esquina_opuesta_transformada": numpy_results["esquina_opuesta"].tolist(),
        "camara": {"elevacion": ELEV, "azimut": AZIM, "proyeccion": "perspectiva"},
        "luz": {"azimut_tarjeta": LIGHT_AZIM, "azimut_opuesta": LIGHT_AZIM + 180, "altura": LIGHT_ALT},
        "exageracion_vertical": VERT_EXAG,
        "especular": SPECULAR,
        "hundimiento_marcado_B4": dip,
    }
    (EVIDENCE_DIR / "B_resultados.json").write_text(json.dumps(result_summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("PARTE B · RESUMEN")
    print(f"Matriz: {n_cat} categorías × {n_month} meses; Z en piezas vendidas simuladas/mes.")
    print(f"Cámara: elev={ELEV}°, azim={AZIM}°, perspectiva; exageración vertical={VERT_EXAG:g}.")
    print(f"P máximo: categoría={CATEGORY_SHORT[iy]}, mes={dates[ix]:%Y-%m}, valor={Z[iy, ix]:.0f} piezas/mes.")
    print("Transformación: T = T_tras(+10,-5) · T_P · R(-30°) · T_-P; coordenadas en evidencia/B_transformacion_numpy.txt.")
    print(f"Luz: azimut {LIGHT_AZIM}°/{LIGHT_AZIM+180}°, altura {LIGHT_ALT}°; especular añadido={SPECULAR:.1f}.")
    if not manual_path.exists():
        print("PENDIENTE MANUAL: hoja2.jpg y B_manual.json deben completarse con operaciones manuscritas propias.")
    print(f"Hundimiento marcado en B4: x={dip['x_indice_mes']} ({dip['fecha']}), y=0 (Sombreros), "
          f"{dip['valor']:,} piezas/mes entre {dip['vecino_anterior']:,} y {dip['vecino_siguiente']:,}.")
    print("Archivos B generados a 300 dpi.")


if __name__ == "__main__":
    main()
