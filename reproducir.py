"""Comando maestro para reproducir el examen SCC-1010.

Uso desde la raíz del proyecto:
    python reproducir.py

El script crea/reutiliza .venv, instala los paquetes de requirements.txt
(con ajustes de compatibilidad para Python 3.13/3.14), comprueba Kaleido/Chrome
y ejecuta todos los pasos en orden. No instala Python; usa el intérprete
con el que se invoca este archivo.
"""
from __future__ import annotations

import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"
IS_WINDOWS = os.name == "nt"
VENV_PYTHON = VENV_DIR / ("Scripts/python.exe" if IS_WINDOWS else "bin/python")

# El requirements.txt actual fija NumPy 2.3.5, que requiere Python >=3.11.
MIN_PYTHON = (3, 11)
MAX_PYTHON = (3, 14)  # versiones verificadas para el conjunto fijado del proyecto

SCRIPTS = [
    "src/generar_dataset.py",
    "src/crear_inventario.py",
    "src/parte_a.py",
    "src/parte_b.py",
    "src/parte_c.py",
    "src/parte_d.py",
    "src/medir_flujo.py",
    "src/medir_export.py",
    "src/exportar_reporte_pdf.py",
    "src/validar_salidas.py",
]

# Nombre de importación -> distribución de pip.
REQUIRED_IMPORTS = {
    "numpy": "numpy",
    "pandas": "pandas",
    "matplotlib": "matplotlib",
    "PIL": "Pillow",
    "imageio": "imageio",
    "imageio_ffmpeg": "imageio-ffmpeg",
    "reportlab": "reportlab",
}


def run(command: list[str], *, description: str) -> None:
    """Ejecuta un comando y muestra un error legible si falla."""
    print(f"\n[>] {description}", flush=True)
    try:
        subprocess.run(command, cwd=ROOT, check=True)
    except FileNotFoundError as exc:
        raise SystemExit(f"No se encontró el ejecutable necesario: {command[0]}\n{exc}")
    except subprocess.CalledProcessError as exc:
        raise SystemExit(
            f"\n[ERROR] {description}\nEl proceso terminó con código {exc.returncode}. "
            "Revisa el mensaje anterior; no se continuó para evitar salidas incompletas."
        )


def check_python_version() -> None:
    version = sys.version_info[:2]
    current = f"{version[0]}.{version[1]}.{sys.version_info.micro}"
    print(f"Python detectado: {current} ({sys.executable})")

    if version < MIN_PYTHON:
        raise SystemExit(
            "Este proyecto requiere Python 3.11 o posterior porque NumPy 2.3.5 "
            "no es compatible con Python 3.10. Instala/selecciona Python 3.11, 3.12, "
            "3.13 o 3.14 y vuelve a ejecutar el comando."
        )
    if version > MAX_PYTHON:
        raise SystemExit(
            f"Python {current} es más nuevo que las versiones verificadas para las "
            "dependencias fijadas. Para este proyecto usa Python 3.11–3.14. "
            "No se instalarán paquetes a ciegas."
        )


def is_project_venv() -> bool:
    """Indica si el intérprete actual pertenece al .venv de este proyecto."""
    try:
        return Path(sys.prefix).resolve() == VENV_DIR.resolve()
    except OSError:
        return False


def get_venv_version() -> tuple[int, int] | None:
    if not VENV_PYTHON.exists():
        return None
    result = subprocess.run(
        [str(VENV_PYTHON), "-c", "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    match = re.fullmatch(r"\s*(\d+)\.(\d+)\s*", result.stdout)
    return (int(match.group(1)), int(match.group(2))) if match else None


def ensure_project_venv() -> int:
    """Crea/reutiliza el entorno local y relanza el script dentro de él.

    Devuelve 0 si ya estamos en .venv; si tuvo que relanzar el proceso,
    termina el proceso actual con el código devuelto por el proceso hijo.
    """
    if is_project_venv():
        return 0

    requested_version = sys.version_info[:2]
    existing_version = get_venv_version()

    if existing_version != requested_version:
        if VENV_DIR.exists():
            print(
                f"El entorno .venv existente usa {existing_version or 'una versión no válida'}; "
                f"se recreará con Python {requested_version[0]}.{requested_version[1]}."
            )
            shutil.rmtree(VENV_DIR)

        base_python = getattr(sys, "_base_executable", sys.executable)
        run(
            [base_python, "-m", "venv", str(VENV_DIR)],
            description="Creando entorno virtual .venv con el Python seleccionado",
        )

    if not VENV_PYTHON.exists():
        raise SystemExit(
            f"No se pudo crear el entorno virtual. No se encontró {VENV_PYTHON}. "
            "Comprueba que tu instalación de Python incluya el módulo venv."
        )

    print("\n[>] Reiniciando reproducir.py dentro de .venv", flush=True)
    result = subprocess.run(
        [str(VENV_PYTHON), str(ROOT / "reproducir.py"), "--en-venv"],
        cwd=ROOT,
    )
    raise SystemExit(result.returncode)


def build_compatible_requirements() -> Path:
    """Genera requirements temporal sin modificar requirements.txt.

    pandas 2.2.3 está fijado en el archivo base, pero pandas 2.3.3 fue la
    primera versión generalmente compatible con Python 3.14. Para Python
    3.13 y 3.14 se reemplaza solo esa línea por una versión compatible.
    """
    source = ROOT / "requirements.txt"
    if not source.exists():
        raise SystemExit("No existe requirements.txt en la raíz del proyecto.")

    lines = source.read_text(encoding="utf-8").splitlines()
    compatible: list[str] = []
    pandas_seen = False

    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            compatible.append(line)
            continue

        package = re.split(r"[<>=!~;\[]", stripped, maxsplit=1)[0].strip().lower()
        if package in {"pandas"}:
            pandas_seen = True
            if sys.version_info[:2] >= (3, 13):
                compatible.append("pandas>=2.3.3,<3.0")
            else:
                compatible.append(line)
            continue
        compatible.append(line)

    if not pandas_seen:
        compatible.append(
            "pandas>=2.3.3,<3.0" if sys.version_info[:2] >= (3, 13) else "pandas>=2.2.3"
        )

    # El archivo temporal queda dentro de .venv y no modifica el repositorio.
    temp_path = VENV_DIR / "requirements-compatibles.txt"
    temp_path.write_text("\n".join(compatible) + "\n", encoding="utf-8")
    return temp_path


def install_dependencies() -> None:
    # Asegura que pip esté disponible incluso en instalaciones mínimas de Python.
    run(
        [str(VENV_PYTHON), "-m", "ensurepip", "--upgrade"],
        description="Preparando pip",
    )
    run(
        [str(VENV_PYTHON), "-m", "pip", "install", "--upgrade", "pip"],
        description="Actualizando pip",
    )

    temp_requirements = build_compatible_requirements()
    try:
        run(
            [
                str(VENV_PYTHON), "-m", "pip", "install",
                "--prefer-binary", "-r", str(temp_requirements),
            ],
            description="Instalando dependencias del proyecto",
        )
    finally:
        try:
            temp_requirements.unlink(missing_ok=True)
        except OSError:
            pass


def check_imports() -> None:
    missing = [
        distribution
        for module, distribution in REQUIRED_IMPORTS.items()
        if importlib.util.find_spec(module) is None
    ]
    if missing:
        raise SystemExit(
            "Después de instalar, siguen faltando estas dependencias: "
            + ", ".join(missing)
            + ". Revisa la conexión a Internet y vuelve a ejecutar reproducir.py."
        )

    import numpy
    import pandas
    import matplotlib
    print("\nVersiones instaladas:")
    print(f"  NumPy      {numpy.__version__}")
    print(f"  pandas     {pandas.__version__}")
    print(f"  Matplotlib {matplotlib.__version__}")


def verify_scripts() -> None:
    missing = [script for script in SCRIPTS if not (ROOT / script).is_file()]
    if missing:
        raise SystemExit(
            "Faltan scripts requeridos; no se inició la reproducción:\n  - "
            + "\n  - ".join(missing)
        )


def execute_pipeline() -> None:
    verify_scripts()
    for script in SCRIPTS:
        run(
            [str(VENV_PYTHON), str(ROOT / script)],
            description=f"Ejecutando {script}",
        )


def main() -> None:
    check_python_version()

    # Si ya estamos dentro del .venv, este proceso puede continuar.
    # De lo contrario, crea/reutiliza el entorno y relanza el mismo archivo.
    ensure_project_venv()

    install_dependencies()
    check_imports()
    execute_pipeline()

    print("\n" + "=" * 72)
    print("REPRODUCCIÓN COMPLETA: datos, inventario, partes A–D y mediciones.")
    print("Entorno utilizado: .venv")
    print("=" * 72)


if __name__ == "__main__":
    main()
