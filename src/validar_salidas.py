"""Audita entregables raster, resoluciones, tamaño físico de A y copia en grises.
No reemplaza la inspección visual ni las dos operaciones manuscritas.
"""
from __future__ import annotations
import json
from pathlib import Path
from PIL import Image
import numpy as np
import imageio.v2 as imageio
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "salidas"
EVI = ROOT / "evidencia"
GRAY = EVI / "auditoria_grises"
DPI_MIN = 299.0
STATIC_FILES = [
    OUT / "A_decidida.png",
    OUT / "A_antes_despues.png",
    OUT / "B_superficie.png",
    OUT / "B_vista_opuesta.png",
    OUT / "B_transformacion.png",
    OUT / "B_luz_tarjeta.png",
    OUT / "B_luz_opuesta.png",
    OUT / "C_cortes.png",
    OUT / "C_sintesis.png",
    EVI / "B_referencia_2D.png",
    EVI / "D_fija_vs_libre.png",
]


def read_dpi(image: Image.Image) -> tuple[float, float]:
    dpi = image.info.get("dpi", (0.0, 0.0))
    if not isinstance(dpi, tuple) or len(dpi) < 2:
        return 0.0, 0.0
    return float(dpi[0]), float(dpi[1])


def main() -> None:
    EVI.mkdir(exist_ok=True)
    GRAY.mkdir(parents=True, exist_ok=True)
    results = []
    errors = []
    for path in STATIC_FILES:
        if not path.exists():
            errors.append(f"Falta figura estática: {path.relative_to(ROOT)}")
            continue
        with Image.open(path) as im:
            width, height = im.size
            dpi_x, dpi_y = read_dpi(im)
            record = {
                "archivo": str(path.relative_to(ROOT)).replace("\\", "/"),
                "ancho_px": width,
                "alto_px": height,
                "dpi_x": dpi_x,
                "dpi_y": dpi_y,
                "modo": im.mode,
            }
            results.append(record)
            if dpi_x < DPI_MIN or dpi_y < DPI_MIN:
                errors.append(
                    f"{path.relative_to(ROOT)}: resolución {dpi_x:.1f}×{dpi_y:.1f} dpi; se requieren 300 dpi."
                )
            gray = im.convert("L")
            gray_path = GRAY / f"{path.stem}_gris.png"
            gray.save(gray_path, dpi=(300, 300), optimize=True)
            record["copia_grises"] = str(gray_path.relative_to(ROOT)).replace("\\", "/")
            record["niveles_gris_distintos"] = int(np.unique(np.asarray(gray)).size)

    # La figura A decidida debe conservar 85 mm de anchura física a 300 dpi.
    a_path = OUT / "A_decidida.png"
    if a_path.exists():
        with Image.open(a_path) as im:
            dpi_x, _ = read_dpi(im)
            width_mm = im.width / dpi_x * 25.4 if dpi_x else 0.0
        if abs(width_mm - 85.0) > 0.5:
            errors.append(f"A_decidida.png: ancho físico {width_mm:.2f} mm; se esperan 85 mm ±0.5 mm.")
        a_result = next((x for x in results if x["archivo"].endswith("A_decidida.png")), None)
        if a_result is not None:
            a_result["ancho_fisico_mm"] = width_mm

    # Auditoría de los productos animados: cuadros, tamaño, duración y límite de tarjeta.
    animation_results = []
    expected_gifs = {"D_tween.gif": 7, "D_tween_libre.gif": 7, "D_final.gif": 67}
    for filename, expected_frames in expected_gifs.items():
        gif_path = OUT / filename
        if not gif_path.exists():
            errors.append(f"Falta animación: {gif_path.relative_to(ROOT)}")
            continue
        with Image.open(gif_path) as gif:
            frame_count = int(getattr(gif, "n_frames", 1))
            duration_ms = 0
            dimensions = gif.size
            for idx in range(frame_count):
                gif.seek(idx)
                duration_ms += int(gif.info.get("duration", 0))
            duration_seconds = duration_ms / 1000.0
        animation_results.append({
            "archivo": filename, "cuadros": frame_count,
            "ancho_px": dimensions[0], "alto_px": dimensions[1],
            "duracion_real_s": duration_seconds,
        })
        if frame_count != expected_frames:
            errors.append(f"{filename}: {frame_count} cuadros; se esperaban {expected_frames}.")
        if dimensions != (1280, 720):
            errors.append(f"{filename}: dimensiones {dimensions}; se esperan 1280×720.")
        if filename == "D_final.gif" and duration_seconds > 8.0:
            errors.append(f"D_final.gif: duración {duration_seconds:.3f}s supera los 8s de la tarjeta.")

    mp4_path = OUT / "D_final.mp4"
    if not mp4_path.exists():
        errors.append("Falta D_final.mp4.")
    else:
        mp4_frames, mp4_seconds = imageio_ffmpeg.count_frames_and_secs(str(mp4_path))
        metadata_reader = imageio_ffmpeg.read_frames(str(mp4_path))
        metadata = next(metadata_reader)
        metadata_reader.close()
        mp4_size = tuple(metadata.get("source_size", (0, 0)))
        animation_results.append({
            "archivo": "D_final.mp4", "cuadros": int(mp4_frames),
            "ancho_px": int(mp4_size[0]), "alto_px": int(mp4_size[1]),
            "duracion_real_s": float(mp4_seconds), "fps": float(metadata.get("fps", 0)),
        })
        if int(mp4_frames) != 67:
            errors.append(f"D_final.mp4: {mp4_frames} cuadros; se esperaban 67.")
        if mp4_size != (1280, 720):
            errors.append(f"D_final.mp4: dimensiones {mp4_size}; se esperan 1280×720.")
        if float(mp4_seconds) > 8.0:
            errors.append(f"D_final.mp4: duración {mp4_seconds:.3f}s supera los 8s de la tarjeta.")

    validation = {
        "dpi_minimo": DPI_MIN,
        "animaciones": animation_results,
        "ancho_requerido_A_mm": 85.0,
        "figuras_auditadas": results,
        "errores": errors,
        "nota": (
            "La copia en grises permite inspección visual; la cantidad de niveles de gris no demuestra por sí sola "
            "que toda codificación semántica sea distinguible. Revisar también etiquetas, símbolos y leyendas."
        ),
    }
    (EVI / "validacion_figuras.json").write_text(
        json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (GRAY / "LEEME.md").write_text(
        "# Auditoría en escala de grises\n\n"
        "Copias monocromáticas de las figuras raster finales. No sustituyen los originales. "
        "Revisar que categorías, intervalos, símbolos, líneas, leyendas y etiquetas sigan siendo distinguibles.\n",
        encoding="utf-8",
    )

    print("AUDITORÍA DE FIGURAS")
    for item in results:
        print(
            f"{item['archivo']}: {item['ancho_px']}×{item['alto_px']} px; "
            f"{item['dpi_x']:.1f}×{item['dpi_y']:.1f} dpi; "
            f"grises distintos={item['niveles_gris_distintos']}"
        )
    if errors:
        print("ERRORES:")
        for err in errors:
            print(" -", err)
        raise SystemExit(1)
    print("OK: todas las figuras raster finales cumplen 300 dpi y A_decidida mide 85 mm.")
    print("Copias en escala de grises guardadas en evidencia/auditoria_grises/.")


if __name__ == "__main__":
    main()
