"""Orquestador automático del dataset T08.

Después de que 'buscar' haya terminado, ejecuta en orden:
  1. descargar   - Descarga imágenes del catálogo (paralelo, 3 workers)
  2. hojas       - Genera hojas de contacto
  3. seleccionar - Crea seleccion.csv con filtro léxico automático
  4. publicar    - Materializa el dataset final
  5. verificar   - Comprueba integridad

Uso:
    python orquestar.py [--max-por-clase 60]

Requiere que el venv del dataset esté activo o que se llame con su python.
"""

import argparse
import subprocess
import sys
from pathlib import Path

PYTHON = sys.executable
DATASET = Path(__file__).resolve().parent
SCRIPT = DATASET / "preparar_fotos.py"
SELECTOR = DATASET / "seleccionar_automatico.py"
SELECCION = DATASET / "seleccion.csv"


def run(cmd, **kwargs):
    print(f"\n>>> {' '.join(str(c) for c in cmd)}\n")
    result = subprocess.run(cmd, **kwargs)
    if result.returncode != 0:
        print(f"[ERROR] El comando falló con código {result.returncode}", file=sys.stderr)
        sys.exit(result.returncode)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max-por-clase", type=int, default=60)
    p.add_argument("--skip-buscar", action="store_true",
                   help="Omite la etapa de buscar (ya ejecutada)")
    p.add_argument("--skip-descargar", action="store_true")
    p.add_argument("--skip-hojas", action="store_true")
    args = p.parse_args()

    # 1. Búsqueda (con ampliación para garantizar suficientes fotos)
    if not args.skip_buscar:
        print("=== BÚSQUEDA BASE ===")
        run([PYTHON, SCRIPT, "buscar", "--limite", "20"])
        print("=== BÚSQUEDA AMPLIADA ===")
        run([PYTHON, SCRIPT, "buscar", "--ampliar", "--limite", "20"])
        print("=== BÚSQUEDA REGIONAL ===")
        run([PYTHON, SCRIPT, "buscar", "--regional", "--limite", "20"])

    # 2. Descarga
    if not args.skip_descargar:
        print("=== DESCARGA ===")
        run([PYTHON, SCRIPT, "descargar"])

    # 3. Hojas de contacto
    if not args.skip_hojas:
        print("=== HOJAS DE CONTACTO ===")
        run([PYTHON, SCRIPT, "hojas"])

    # 4. Selección automática
    print("=== SELECCIÓN AUTOMÁTICA ===")
    run([PYTHON, SELECTOR, "--max", str(args.max_por_clase), "--salida", str(SELECCION)])

    # 5. Publicar
    print("=== PUBLICAR DATASET ===")
    run([PYTHON, SCRIPT, "publicar", "--seleccion", str(SELECCION)])

    # 6. Verificar
    print("=== VERIFICAR ===")
    run([PYTHON, SCRIPT, "verificar"])

    print("\n✓ Dataset T08 construido y verificado correctamente.")


if __name__ == "__main__":
    main()
