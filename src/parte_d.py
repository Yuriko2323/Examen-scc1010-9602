"""Parte D · tween lineal, escalas fija/libre, rotación 3D y montaje.
Tarjeta 3: N=6 pasos de A a B (5 cuadros intermedios + 2 extremos),
15 fps, giro 90° con easing de entrada aplicado solo a la cámara; máximo 8 s.
El video se renderiza en 1280×720. La duración GIF usa centésimas de segundo.
"""
from __future__ import annotations
import sys
import json
import time
from pathlib import Path

import numpy as np
import matplotlib
import matplotlib.cm
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from PIL import Image
import imageio.v2 as imageio

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import (
    stepped_grid, stepped_facecolors,
    OUT_DIR, EVIDENCE_DIR, load_simulated_data, CATEGORIES, CATEGORY_SHORT,
    FPS, N_STEPS, ROTATION_DEGREES, MAX_DURATION_SECONDS,
)

FRAME_SIZE = (1280, 720)
DPI = 160
FIGSIZE = (FRAME_SIZE[0] / DPI, FRAME_SIZE[1] / DPI)
MIN_FONT = 8.0
MONTHS = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]


def fig_to_rgb(fig) -> np.ndarray:
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba()).copy()
    rgb = rgba[:, :, :3]
    plt.close(fig)
    return rgb


def render_heatmap(values: np.ndarray, title: str, vmin: float, vmax: float) -> np.ndarray:
    fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
    fig.subplots_adjust(left=0.17, right=0.84, bottom=0.25, top=0.83)
    im = ax.imshow(
        values, aspect="auto", cmap="viridis", vmin=vmin, vmax=vmax,
        interpolation="nearest", origin="upper",
    )
    ax.set_yticks(np.arange(6))
    ax.set_yticklabels(CATEGORY_SHORT, fontsize=MIN_FONT)
    ax.set_xticks(np.arange(12))
    ax.set_xticklabels(MONTHS, fontsize=MIN_FONT, rotation=35, ha="right")
    ax.set_xlabel("Mes del año (matriz 2023–2025)", fontsize=9)
    ax.set_ylabel("Categoría artesanal", fontsize=9)
    ax.set_title(title, fontsize=12, pad=10)
    ax.tick_params(labelsize=MIN_FONT)
    cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.04)
    cb.set_label("Piezas vendidas simuladas (piezas/mes)", fontsize=9)
    cb.ax.tick_params(labelsize=MIN_FONT)
    fig.text(
        0.015, 0.045,
        "Fuente: dataset_becal_categorias_simulado.csv · SIMULADO · Bécal · totales base HIPOTÉTICOS.\n"
        "No son ventas observadas; no se estiman intervalos de incertidumbre estadística.",
        fontsize=8.0, linespacing=1.25,
    )
    return fig_to_rgb(fig)


def render_card(title: str, subtitle: str, closing: bool = False,
                frame_index: int = 0, frame_count: int = 12) -> np.ndarray:
    fig, ax = plt.subplots(figsize=FIGSIZE, dpi=DPI)
    face = "#142536" if not closing else "#203B36"
    fig.patch.set_facecolor(face)
    ax.set_facecolor(face)
    ax.axis("off")
    ax.text(0.5, 0.64, title, transform=ax.transAxes, ha="center", va="center",
            color="white", fontsize=27, weight="bold", wrap=True)
    ax.text(0.5, 0.40, subtitle, transform=ax.transAxes, ha="center", va="center",
            color="#E8EDF2", fontsize=15, wrap=True)
    ax.text(0.5, 0.12, "SCC-1010 · Tarjeta 3 · Escenario SIMULADO",
            transform=ax.transAxes, ha="center", va="center",
            color="#B9C7D3", fontsize=9)
    progress = (frame_index + 1) / max(frame_count, 1)
    ax.add_patch(plt.Rectangle((0.12, 0.22), 0.76, 0.012, transform=ax.transAxes,
                               facecolor="#718096", edgecolor="none", alpha=0.45))
    ax.add_patch(plt.Rectangle((0.12, 0.22), 0.76 * progress, 0.012, transform=ax.transAxes,
                               facecolor="#F0C674" if not closing else "#9BD3A8", edgecolor="none"))
    return fig_to_rgb(fig)


def render_surface(values: np.ndarray, azim: float, vmin: float, vmax: float) -> np.ndarray:
    cmap = matplotlib.colormaps["viridis"]
    norm = Normalize(vmin=vmin, vmax=vmax)
    XS, YS, ZS = stepped_grid(values)
    fig = plt.figure(figsize=FIGSIZE, dpi=DPI)
    ax = fig.add_axes([0.0, 0.12, 0.84, 0.80], projection="3d")
    ax.plot_surface(XS, YS, ZS, facecolors=stepped_facecolors(ZS, cmap, norm), linewidth=0.1,
                    edgecolor="0.4", antialiased=False, shade=False, rstride=1, cstride=1)
    ax.view_init(elev=15, azim=azim)
    ax.set_proj_type("persp")
    ax.set_box_aspect((2.2, 1.4, 1.0), zoom=1.2)
    ax.set_xlabel("Mes de 2025", labelpad=6, fontsize=9)
    ax.set_ylabel("Categoría", labelpad=10, fontsize=9)
    ax.set_zlabel("Ventas (piezas/mes)", labelpad=8, fontsize=9)
    ax.set_xticks(np.arange(0, 12, 2))
    ax.set_xticklabels([MONTHS[i] for i in range(0, 12, 2)], fontsize=MIN_FONT)
    ax.set_yticks(np.arange(6))
    ax.set_yticklabels(CATEGORY_SHORT, fontsize=MIN_FONT)
    ax.tick_params(axis="z", labelsize=MIN_FONT)
    ax.set_zlim(0, vmax * 1.05)
    fig.text(0.03, 0.95, f"Estado B (2025) · solo gira la cámara · elevación 15° · azimut {azim:.1f}°",
             fontsize=11, va="top")
    sm = matplotlib.cm.ScalarMappable(norm=norm, cmap=cmap)
    sm.set_array([])
    cb = fig.colorbar(sm, cax=fig.add_axes([0.88, 0.25, 0.015, 0.55]))
    cb.set_label("Piezas vendidas simuladas (piezas/mes)", fontsize=8)
    cb.ax.tick_params(labelsize=MIN_FONT)
    fig.text(
        0.02, 0.02,
        "Fuente: dataset_becal_categorias_simulado.csv · SIMULADO · totales base HIPOTÉTICOS.\n"
        "Rejilla 6 × 12 sin interpolar (una meseta por celda). Perspectiva; exageración vertical ×1; escala fija A+B.",
        fontsize=8.0, linespacing=1.25, ha="left", va="bottom",
    )
    return fig_to_rgb(fig)


def gif_delays(n_frames: int, fps: int) -> list[int]:
    """Retardos en ms, múltiplos de 10 (el GIF guarda centésimas), cuya suma acumulada
    sigue el reloj exacto de 1/fps: a 15 fps alterna 70, 60, 70 ms (= 200 ms cada 3 cuadros)."""
    ideal = np.round(np.arange(n_frames + 1) * 100.0 / fps).astype(int) * 10
    return np.diff(ideal).tolist()


def save_gif(path: Path, frames: list[np.ndarray], fps: int) -> float:
    if not frames:
        raise ValueError(f"No hay cuadros para exportar: {path.name}")
    expected_shape = frames[0].shape
    if any(frame.shape != expected_shape for frame in frames):
        raise ValueError(f"Los cuadros de {path.name} no tienen dimensiones iguales.")
    delays = gif_delays(len(frames), fps)
    start = time.perf_counter()
    images = [Image.fromarray(f) for f in frames]
    images[0].save(path, save_all=True, append_images=images[1:], duration=delays, loop=0, optimize=False)
    return time.perf_counter() - start


def main() -> None:
    OUT_DIR.mkdir(exist_ok=True)
    EVIDENCE_DIR.mkdir(exist_ok=True)
    df = load_simulated_data()
    matrices = {}
    for year in (2023, 2025):
        part = df.loc[df["anio"] == year]
        pivot = part.pivot_table(
            index="categoria", columns="mes", values="ventas_piezas_simuladas",
            aggfunc="sum", observed=False,
        ).reindex(index=CATEGORIES, columns=range(1, 13))
        if pivot.shape != (6, 12) or pivot.isna().any().any():
            raise ValueError(f"El estado {year} debe ser una matriz completa de 6×12.")
        matrices[year] = pivot.to_numpy(dtype=float)
    A, B = matrices[2023], matrices[2025]
    vmin = float(min(A.min(), B.min()))
    vmax = float(max(A.max(), B.max()))
    if vmax <= vmin:
        raise ValueError("El rango conjunto de los estados A y B debe ser positivo.")

    # N=6 pasos implica 6 intervalos, 5 posiciones interpoladas y 7 cuadros totales.
    t_values = np.linspace(0.0, 1.0, N_STEPS + 1)
    tween_values = [(1.0 - t) * A + t * B for t in t_values]
    tween_frames_fixed: list[np.ndarray] = []
    tween_frames_free: list[np.ndarray] = []
    for i, (t, values) in enumerate(zip(t_values, tween_values)):
        if i == 0:
            label = "DATO · Estado A · 2023"
        elif i == len(t_values) - 1:
            label = "DATO · Estado B · 2025"
        else:
            label = f"INTERPOLADO {i}/{N_STEPS-1} · t={t:.3f} · 2023→2025"
        tween_frames_fixed.append(render_heatmap(values, label + " · escala FIJA A+B", vmin, vmax))
        lo, hi = float(values.min()), float(values.max())
        if hi <= lo:
            hi = lo + 1.0
        tween_frames_free.append(render_heatmap(values, label + " · escala LIBRE por cuadro", lo, hi))

    export_times = {}
    export_times["D_tween.gif"] = save_gif(OUT_DIR / "D_tween.gif", tween_frames_fixed, FPS)
    export_times["D_tween_libre.gif"] = save_gif(OUT_DIR / "D_tween_libre.gif", tween_frames_free, FPS)

    # D2. Comparación del mismo cuadro k=3, extraído con Pillow de ambos GIF.
    k = N_STEPS // 2
    with Image.open(OUT_DIR / "D_tween.gif") as fixed_gif:
        fixed_gif.seek(k)
        fixed_frame = np.asarray(fixed_gif.convert("RGB")).copy()
    with Image.open(OUT_DIR / "D_tween_libre.gif") as free_gif:
        free_gif.seek(k)
        free_frame = np.asarray(free_gif.convert("RGB")).copy()
    fig, axes = plt.subplots(1, 2, figsize=(16, 5.5))
    fig.subplots_adjust(left=0.02, right=0.98, bottom=0.16, top=0.82, wspace=0.04)
    for ax, frame, title in zip(
        axes, (fixed_frame, free_frame),
        (f"Escala FIJA A+B · cuadro k={k}", f"Escala LIBRE · cuadro k={k}"),
    ):
        ax.imshow(frame)
        ax.set_title(title, fontsize=11)
        ax.axis("off")
    fig.suptitle("Mismo cuadro interpolado, dos normalizaciones", fontsize=14)
    mid_values = tween_values[k]
    fig.text(
        0.5, 0.035,
        f"Rango del cuadro k={k}: [{mid_values.min():,.2f}, {mid_values.max():,.2f}] piezas/mes. "
        f"Rango global A+B: [{vmin:,.2f}, {vmax:,.2f}] piezas/mes. "
        "Los valores son simulados; los colores de escala libre no son comparables entre cuadros.",
        ha="center", va="bottom", fontsize=8.5,
    )
    fig.savefig(EVIDENCE_DIR / "D_fija_vs_libre.png", dpi=300, bbox_inches="tight")
    plt.close(fig)

    range_note = {
        "cuadro_k": int(k),
        "t": float(t_values[k]),
        "rango_cuadro": [float(mid_values.min()), float(mid_values.max())],
        "rango_global_A_B": [vmin, vmax],
        "interpretacion": (
            "La escala libre usa el rango completo de cada cuadro; comparar colores entre cuadros "
            "puede sugerir cambios de magnitud no comparables. Usar la escala fija para comparar tiempo."
        ),
    }
    (EVIDENCE_DIR / "D_rangos_escala.json").write_text(
        json.dumps(range_note, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # D3. Montaje completo: título → tween → fundido → giro de cámara → cierre.
    title_frames = [
        render_card("Artesanías de Bécal", "Evolución mensual simulada · 2023 frente a 2025",
                    frame_index=i, frame_count=12)
        for i in range(12)
    ]
    rotation_frames = []
    n_rotation = 30
    for t in np.linspace(0.0, 1.0, n_rotation):
        eased = float(t ** 3)  # Easing de entrada solo en la cámara, no en el dato.
        azim = 135.0 + ROTATION_DEGREES * eased
        rotation_frames.append(render_surface(B, azim, vmin, vmax))

    # Seis cuadros interiores del fundido, sin duplicar los dos extremos.
    fade_frames = []
    fade_start, fade_end = tween_frames_fixed[-1], rotation_frames[0]
    for alpha in np.linspace(0.0, 1.0, 8)[1:-1]:
        blend = (1.0 - alpha) * fade_start.astype(float) + alpha * fade_end.astype(float)
        fade_frames.append(np.clip(blend, 0, 255).astype(np.uint8))

    close_frames = [
        render_card("Fin del recorrido", "Escenario hipotético · no representa ventas reales observadas",
                    closing=True, frame_index=i, frame_count=12)
        for i in range(12)
    ]
    final_frames = title_frames + tween_frames_fixed + fade_frames + rotation_frames + close_frames
    expected_seconds = len(final_frames) / FPS
    if expected_seconds > MAX_DURATION_SECONDS:
        raise AssertionError(
            f"La duración prevista {expected_seconds:.3f}s excede el máximo de {MAX_DURATION_SECONDS}s."
        )

    export_times["D_final.gif"] = save_gif(OUT_DIR / "D_final.gif", final_frames, FPS)
    mp4_start = time.perf_counter()
    imageio.mimsave(
        OUT_DIR / "D_final.mp4", final_frames, fps=FPS,
        codec="libx264", quality=8, macro_block_size=16,
    )
    export_times["D_final.mp4"] = time.perf_counter() - mp4_start

    (EVIDENCE_DIR / "D_tiempos_exportacion.json").write_text(
        json.dumps(export_times, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    total_frames = len(final_frames)
    print("PARTE D · RESUMEN")
    print("Estados A=2023 y B=2025; matriz fija de 6 categorías × 12 meses.")
    print(f"N={N_STEPS} pasos: {N_STEPS-1} interpolados + 2 extremos = {N_STEPS+1} cuadros tween.")
    print(f"FPS={FPS}; giro={ROTATION_DEGREES}°; easing t³ aplicado solo al azimut de cámara.")
    print(
        f"Montaje: 12 título + 7 tween + {len(fade_frames)} fundido + "
        f"{n_rotation} rotación + 12 cierre = {total_frames} cuadros."
    )
    print(f"Duración MP4 esperada: {total_frames}/{FPS} = {expected_seconds:.3f} s; máximo: {MAX_DURATION_SECONDS} s.")
    print(f"GIF: retardos alternados {gif_delays(3, FPS)} ms para sumar exactamente 1/{FPS} s por cuadro.")
    print(f"Rango global A+B: [{vmin:.2f}, {vmax:.2f}] piezas/mes.")
    print(f"Cuadro k={k}: [{mid_values.min():.2f}, {mid_values.max():.2f}] piezas/mes.")
    print(f"Resolución de video: {FRAME_SIZE[0]}×{FRAME_SIZE[1]} píxeles.")
    print("Archivos: D_tween.gif, D_tween_libre.gif, D_final.gif, D_final.mp4 y D_fija_vs_libre.png.")


if __name__ == "__main__":
    main()
