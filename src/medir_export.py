"""Mide bytes, cuadros, duración esperada/real, colores y tiempo de exportación."""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
from PIL import Image
import imageio.v2 as imageio
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "salidas"
EVIDENCE = ROOT / "evidencia"
FPS = 15
FRAME_K = 3
FILES = ["D_tween.gif", "D_tween_libre.gif", "D_final.gif", "D_final.mp4"]


def gif_info(path: Path):
    with Image.open(path) as im:
        count = int(getattr(im, "n_frames", 1))
        duration_ms = 0
        for i in range(count):
            im.seek(i)
            duration_ms += int(im.info.get("duration", 0))
        k = min(FRAME_K, count - 1)
        im.seek(k)
        frame = np.asarray(im.convert("RGB"))
    return count, duration_ms / 1000.0, frame, k


def mp4_info(path: Path):
    count, duration = imageio_ffmpeg.count_frames_and_secs(str(path))
    reader = imageio.get_reader(path, format="FFMPEG")
    try:
        k = min(FRAME_K, int(count) - 1)
        frame = reader.get_data(k)
    finally:
        reader.close()
    return int(count), float(duration), np.asarray(frame)[..., :3], k


def main() -> None:
    timings_path = EVIDENCE / "D_tiempos_exportacion.json"
    timings = json.loads(timings_path.read_text(encoding="utf-8")) if timings_path.exists() else {}
    lines = [
        "ARCHIVO | BYTES | CUADROS | DURACIÓN ESPERADA (s) | DURACIÓN REAL (s) | k | COLORES EN CUADRO k | EXPORTACIÓN (s)",
        "-" * 130,
    ]
    for name in FILES:
        path = OUT / name
        if not path.exists():
            lines.append(f"{name}: NO EXISTE")
            continue
        if name.endswith(".gif"):
            count, real_duration, frame, k = gif_info(path)
        else:
            count, real_duration, frame, k = mp4_info(path)
        expected = count / FPS
        flat = np.asarray(frame, dtype=np.uint8).reshape(-1, 3)
        colors = int(np.unique(flat, axis=0).shape[0])
        export_seconds = float(timings.get(name, float("nan")))
        lines.append(
            f"{name} | {path.stat().st_size} | {count} | {expected:.3f} | {real_duration:.3f} | "
            f"{k} | {colors} | {export_seconds:.4f}"
        )
    report = "\n".join(lines) + "\n"
    (EVIDENCE / "D_medicion_exportacion.txt").write_text(report, encoding="utf-8")
    print(report)
    print("Nota: duración GIF = suma de duraciones leídas por Pillow; MP4 = conteo/tiempo de imageio-ffmpeg.")


if __name__ == "__main__":
    main()
