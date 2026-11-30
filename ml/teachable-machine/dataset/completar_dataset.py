"""Completa el dataset T08 añadiendo fotografías faltantes de los candidatos
ya descargados, sin eliminar ni reemplazar ninguna imagen existente.

Lee fuentes.csv para saber qué IDs ya están en el dataset, luego busca
en el catálogo candidatos descargados (no usados aún) para las clases
que les faltan imágenes, aplicando filtrado léxico estricto por clase.

Uso:
    python completar_dataset.py
        [--necesita lancha=2,ferry=7,otro=3]
        [--fuentes  <ruta_fuentes.csv>]
"""

import argparse
import csv
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps
from scipy.fft import dctn

ROOT    = Path(__file__).resolve().parent
CACHE   = Path(tempfile.gettempdir()) / "riorutas-fotos-t08"
CAT     = CACHE / "catalogo.json"
CAMPOS  = ("archivo","clase","conjunto","titulo","autor","licencia","url_licencia",
           "url_original","url_imagen","descarga","fuente","consulta","grupo","sha256","phash")

# ---------------------------------------------------------------------------
# Filtros léxicos estrictos por clase (términos que DEBEN aparecer en título
# o consulta para ser considerados)
# ---------------------------------------------------------------------------
POSITIVOS = {
    "lancha": [
        r"\blancha[s]?\b", r"\briverboat\b", r"\bpassenger boat\b",
        r"\bbarco[s]?\b", r"\bboat[s]?\b", r"\bembarcac",
        r"\bships?\b", r"\bnavio\b", r"\bcanoe\b",
    ],
    "ferry": [
        r"\bferry\b", r"\bferri\b", r"\bbalsa\b", r"\bbarcaz",
        r"\bcargo\b", r"\bnavio\b", r"\bship\b", r"\bgraneleiro\b",
        r"\bcargueiro\b", r"\bbarcaça\b",
    ],
    "otro": [
        r"\bstreet\b", r"\bcalle\b", r"\briver\b(?!.*boat)", r"\brio\b(?!.*barco)",
        r"\blandscape\b", r"\bpaisaje\b", r"\bjungle\b",
        r"\bselva\b", r"\bforest\b", r"\bplaza\b",
        r"\bmarket\b", r"\bmercado\b",
    ],
}

# Términos que EXCLUYEN la imagen (falsos positivos)
NEGATIVOS_COMUNES = [
    r"\bairplane\b", r"\baircraft\b", r"\btrain\b", r"\btruck\b",
    r"\bportrait\b", r"\bmap\b", r"\bmapa\b", r"\blogo\b",
    r"\bhorse\b", r"\bcow\b", r"\bbird\b",
    r"AI.generated", r"stable diffusion", r"midjourney",
    r"\billustration\b", r"\bpainting\b", r"\brendering\b",
]
NEGATIVOS_BARCO_EN_OTRO = [
    r"\bboat\b", r"\bbarco\b", r"\blancha\b", r"\bferry\b",
    r"\bship\b", r"\bnavio\b", r"\bcanoe\b", r"\bcanoa\b",
    r"\bbalsa\b", r"\bvoadeira\b", r"\bdeslizador\b", r"\bremorc",
]


def phash(im: Image.Image) -> str:
    gray  = im.convert("L").resize((32, 32), Image.Resampling.LANCZOS)
    block = dctn(np.asarray(gray, dtype=float), norm="ortho")[:8, :8].flatten()
    bits  = block > np.median(block[1:])
    return np.packbits(bits).tobytes().hex()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def foto_cache(row: dict) -> Path:
    return CACHE / f"{int(row['id']):04d}.jpg"


def texto(row: dict) -> str:
    return (row.get("titulo", "") + " " + row.get("consulta", "")).lower()


def es_candidato(row: dict, clase: str) -> bool:
    t = texto(row)
    # Excluir por negativos comunes
    for pat in NEGATIVOS_COMUNES:
        if re.search(pat, t, re.I):
            return False
    # Para "otro" excluir si contiene términos de embarcación
    if clase == "otro":
        for pat in NEGATIVOS_BARCO_EN_OTRO:
            if re.search(pat, t, re.I):
                return False
    # Exigir al menos un término positivo
    positivos = POSITIVOS.get(clase, [])
    return any(re.search(pat, t, re.I) for pat in positivos)


def hamming_ok(h: int, hashes: list[int], umbral: int = 7) -> bool:
    return all((h ^ x).bit_count() > umbral for x in hashes)


def leer_fuentes(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def escribir_fuentes(path: Path, rows: list[dict]):
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def proximo_indice(clase: str, conjunto: str, existentes: list[dict]) -> int:
    """Devuelve el próximo número libre para nombrar el archivo."""
    patron = re.compile(rf"^{re.escape(conjunto)}/{re.escape(clase)}/{re.escape(clase)}-(\d+)\.jpg$")
    ids_usados = set()
    for r in existentes:
        m = patron.match(r["archivo"])
        if m:
            ids_usados.add(int(m.group(1)))
    for i in range(1, 10000):
        if i not in ids_usados:
            return i
    raise RuntimeError("No hay índice libre")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--necesita", default="lancha=2,ferry=7,otro=3",
                   help="cuántas faltan por clase, ej: lancha=2,ferry=7,otro=3")
    p.add_argument("--fuentes", type=Path,
                   default=ROOT / "fuentes.csv")
    args = p.parse_args()

    # Parsear cuántas faltan
    necesita: dict[str, int] = {}
    for parte in args.necesita.split(","):
        clase, n = parte.strip().split("=")
        necesita[clase.strip()] = int(n)

    print(f"Faltan: {necesita}")

    # Cargar dataset existente
    filas_existentes = leer_fuentes(args.fuentes)
    # Extraer IDs ya usados desde el campo "grupo" (formato "foto-NNN")
    ids_usados = set()
    for r in filas_existentes:
        g = r.get("grupo", "")
        if g.startswith("foto-"):
            try:
                ids_usados.add(int(g.split("-")[-1]))
            except ValueError:
                pass

    print(f"IDs ya en el dataset: {len(ids_usados)}")

    # pHashes existentes para deduplicación
    hashes_existentes = [int(r["phash"], 16) for r in filas_existentes if r.get("phash")]

    # Cargar catálogo
    cat = json.loads(CAT.read_text(encoding="utf-8"))
    print(f"Catálogo: {len(cat)} entradas\n")

    filas_nuevas: list[dict] = []

    for clase, n_faltan in necesita.items():
        if n_faltan <= 0:
            continue
        print(f"=== {clase.upper()} — necesita {n_faltan} ===")

        hashes_clase = list(hashes_existentes)  # copia mutable por clase
        encontradas = 0

        for row in cat:
            if encontradas >= n_faltan:
                break

            # Solo candidatos de la clase correcta, no usados, ya descargados
            if row.get("propuesta") != clase:
                continue
            if int(row["id"]) in ids_usados:
                continue
            ruta_cache = foto_cache(row)
            if not ruta_cache.exists():
                continue

            # Filtro léxico estricto
            if not es_candidato(row, clase):
                continue

            # Abrir imagen y calcular pHash
            try:
                with Image.open(ruta_cache) as im:
                    im_rgb = ImageOps.exif_transpose(im).convert("RGB")
                    h_int  = int(phash(im_rgb), 16)
            except Exception as e:
                print(f"  [skip] id={row['id']} error al abrir imagen: {e}")
                continue

            # Deduplicación perceptual
            if not hamming_ok(h_int, hashes_clase):
                print(f"  [dup]  id={row['id']} duplicado perceptual omitido")
                continue

            # Determinar conjunto (prueba o entrenamiento) y nombre
            # Se agrega a entrenamiento (prueba ya está completa con 10 cada una)
            conjunto = "entrenamiento"
            idx = proximo_indice(clase, conjunto, filas_existentes + filas_nuevas)
            nombre_archivo = f"{conjunto}/{clase}/{clase}-{idx:04d}.jpg"
            destino = ROOT / nombre_archivo
            destino.parent.mkdir(parents=True, exist_ok=True)

            shutil.copyfile(ruta_cache, destino)

            sha = sha256(destino)
            ph  = phash(Image.open(destino).convert("RGB"))  # releer del destino

            fila = {
                "archivo":     nombre_archivo,
                "clase":       clase,
                "conjunto":    conjunto,
                "titulo":      row.get("titulo", ""),
                "autor":       row.get("autor", ""),
                "licencia":    row.get("licencia", ""),
                "url_licencia":row.get("url_licencia", ""),
                "url_original":row.get("url_original", ""),
                "url_imagen":  row.get("url_imagen", ""),
                "descarga":    row.get("descarga", ""),
                "fuente":      row.get("fuente", ""),
                "consulta":    row.get("consulta", ""),
                "grupo":       f"foto-{row['id']}",
                "sha256":      sha,
                "phash":       ph,
            }
            filas_nuevas.append(fila)
            ids_usados.add(int(row["id"]))
            hashes_clase.append(h_int)
            hashes_existentes.append(h_int)
            encontradas += 1

            print(f"  [+] id={row['id']}  titulo={row['titulo'][:60]}")

        print(f"  Añadidas: {encontradas}/{n_faltan}\n")

    # Actualizar fuentes.csv
    if filas_nuevas:
        todas = filas_existentes + filas_nuevas
        escribir_fuentes(args.fuentes, todas)
        print(f"fuentes.csv actualizado: {len(todas)} filas total")
    else:
        print("No se añadió ninguna fotografía.")

    # Resumen final
    total_filas = leer_fuentes(args.fuentes)
    from collections import Counter
    conteo = Counter((r["clase"], r["conjunto"]) for r in total_filas)
    print("\n=== CONTEO FINAL ===")
    print(conteo)
    for clase in ("lancha", "rapido", "ferry", "otro"):
        ent  = conteo.get((clase, "entrenamiento"), 0)
        pru  = conteo.get((clase, "prueba"), 0)
        tot  = ent + pru
        flag = "✓" if tot >= 60 else f"✗ faltan {60-tot}"
        print(f"  {clase:8s}: entrenamiento={ent:3d}  prueba={pru:2d}  total={tot:3d}  {flag}")


if __name__ == "__main__":
    main()
