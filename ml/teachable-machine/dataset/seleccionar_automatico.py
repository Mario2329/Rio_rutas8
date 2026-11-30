"""Selección automática de fotografías del catálogo para el flujo de publicación.

Lee catalogo.json, verifica que cada imagen descargada exista en caché,
y emite un CSV id,clase,grupo con hasta MAX_POR_CLASE entradas por clase.

Aplica un filtro léxico conservador para descartar evidentes falsos positivos
(fotos donde el título delata que NO es una embarcación de la clase propuesta).

Uso:
    python seleccionar_automatico.py [--max 60] [--salida seleccion.csv]
"""

import argparse
import csv
import json
import re
import tempfile
from pathlib import Path

CLASES = ("lancha", "rapido", "ferry", "otro")
CACHE = Path(tempfile.gettempdir()) / "riorutas-fotos-t08"
CAT = CACHE / "catalogo.json"

# Términos que indican que la foto no corresponde a la clase
# La clave es la clase PROPUESTA; el valor son patrones que fuerzan descarte
FALSO_POSITIVO = {
    "lancha": [
        r"\bairplane\b", r"\baircraft\b", r"\btrain\b", r"\btruck\b",
        r"\bbridge\b(?! .*(boat|barco|lancha))", r"\bstreet\b", r"\bcalle\b",
        r"\bplaza\b", r"\bmercado\b", r"\bmarket\b(?! .*fish)",
        r"\bportrait\b", r"\bperson\b", r"\bpersona\b(?! .*barca)",
        r"\bmap\b", r"\bmapa\b", r"\blogo\b", r"\bflag\b",
        r"\bhouse\b", r"\bcasa\b", r"\bchurch\b",
    ],
    "rapido": [
        r"\bairplane\b", r"\baircraft\b", r"\btrain\b", r"\btruck\b",
        r"\bstreet\b", r"\bcalle\b", r"\bplaza\b", r"\bmercado\b",
        r"\bportrait\b", r"\bmap\b", r"\bmapa\b", r"\blogo\b",
        r"\bhouse\b", r"\bcasa\b", r"\bchurch\b",
    ],
    "ferry": [
        r"\bairplane\b", r"\baircraft\b", r"\btrain\b", r"\btruck\b",
        r"\bstreet\b", r"\bcalle\b", r"\bplaza\b", r"\bportrait\b",
        r"\bmap\b", r"\bmapa\b", r"\blogo\b", r"\bhouse\b",
        r"\bcasa\b", r"\bchurch\b",
    ],
    "otro": [
        r"\bairplane\b", r"\baircraft\b", r"\btrain\b", r"\blogo\b",
        r"\bportrait\b",
    ],
}

# Para "otro" queremos escenas de río/paisaje sin embarcación, o calles:
REQUERIDO_OTRO = [
    r"\bstreet\b", r"\bcalle\b", r"\briver\b", r"\brio\b", r"\bríos?\b",
    r"\blandscape\b", r"\bpaisaje\b", r"\briverbank\b", r"\bshore\b",
    r"\bjungle\b", r"\bselva\b", r"\bforest\b", r"\bplaza\b",
    r"\bmarket\b", r"\bmercado\b", r"\bport\b", r"\bpuerto\b(?!.*barco)",
    r"\bairport\b", r"\baeropuerto\b",
]


def es_valido(row: dict) -> bool:
    """Devuelve True si la fila parece válida para su clase propuesta."""
    clase = row.get("propuesta", "")
    titulo = (row.get("titulo", "") + " " + row.get("consulta", "")).lower()

    # Descartar falsos positivos por título
    patrones_fp = FALSO_POSITIVO.get(clase, [])
    for pat in patrones_fp:
        if re.search(pat, titulo, re.I):
            return False

    # Para "otro" exigir que el título o consulta evoque escena sin embarcación
    if clase == "otro":
        # Si hay palabras de embarcación, descartar
        embarcaciones = [r"\bboat\b", r"\bbarco\b", r"\blancha\b", r"\bferry\b",
                         r"\bship\b", r"\bnavio\b", r"\bcanoe\b", r"\bcanoa\b",
                         r"\bbalsa\b", r"\bvoadeira\b", r"\bdeslizador\b"]
        for p in embarcaciones:
            if re.search(p, titulo, re.I):
                return False
        # Exigir al menos un indicador positivo de escena
        return any(re.search(p, titulo, re.I) for p in REQUERIDO_OTRO)

    return True


def cargar_catalogo() -> list:
    if not CAT.exists():
        raise FileNotFoundError(f"No encontré {CAT}. Primero ejecuta: preparar_fotos.py buscar")
    return json.loads(CAT.read_text(encoding="utf-8"))


def foto(row: dict) -> Path:
    return CACHE / f"{row['id']:04d}.jpg"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--max", type=int, default=60, help="Máximo de fotos por clase (default: 60)")
    p.add_argument("--salida", type=Path, default=Path(__file__).parent / "seleccion.csv",
                   help="Ruta del CSV de salida")
    args = p.parse_args()

    rows = cargar_catalogo()
    print(f"Catálogo total: {len(rows)} entradas")

    por_clase: dict[str, list] = {c: [] for c in CLASES}
    descartados = 0
    sin_descarga = 0

    for row in rows:
        clase = row.get("propuesta", "")
        if clase not in CLASES:
            continue
        if not foto(row).exists():
            sin_descarga += 1
            continue
        if not es_valido(row):
            descartados += 1
            continue
        por_clase[clase].append(row)

    print(f"Sin descarga aún: {sin_descarga} | Descartados por filtro léxico: {descartados}")
    print()

    seleccion = []
    for clase in CLASES:
        pool = por_clase[clase][: args.max]
        print(f"  {clase}: {len(por_clase[clase])} candidatas → seleccionando {len(pool)}")
        for r in pool:
            grupo = f"foto-{r['id']}"
            seleccion.append({"id": str(r["id"]), "clase": clase, "grupo": grupo})

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "clase", "grupo"])
        w.writeheader()
        w.writerows(seleccion)

    print(f"\nCSV guardado en: {args.salida}")
    print(f"Total seleccionadas: {len(seleccion)}")

    # Resumen de faltantes
    print("\n=== RESUMEN POR CLASE ===")
    for clase in CLASES:
        n = sum(1 for r in seleccion if r["clase"] == clase)
        falta = max(0, 60 - n)
        estado = "✓ COMPLETA" if falta == 0 else f"✗ FALTAN {falta}"
        print(f"  {clase:8s}: {n:3d}/60  {estado}")


if __name__ == "__main__":
    main()
