"""Busca candidatas con licencia, genera hojas de revisión y materializa la selección."""

import argparse
import csv
import hashlib
import html
import io
import json
import os
import random
import re
import shutil
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
import requests
from PIL import Image, ImageDraw, ImageOps
from scipy.fft import dctn

ROOT = Path(__file__).resolve().parent
CACHE = Path(tempfile.gettempdir()) / "riorutas-fotos-t08"
CAT = CACHE / "catalogo.json"
UA = "RioRutasDataset/1.0 (https://github.com/Neptali-Vargas/RioRutas)"
CLASES = ("lancha", "rapido", "ferry", "otro")
AMPLIACION = {
    "lancha": ['incategory:"Water transport in Iquitos"', 'incategory:"Boats on the Amazon"',
               'incategory:"Boats in Amazonas (Brazil)"', 'incategory:"Porto de Manaus"',
               "barcos Manaus", "barcos Belém", "barco Parintins", "boat Yurimaguas",
               "boat Tabatinga", "barcos Santarém", "boats Iquitos", "Pucallpa barcos"],
    "rapido": ["deslizador", "voadeira", "lancha Manaus", "lancha Santarém", "lancha Belém",
               "lancha Marajó", "lancha Macapá", "lancha Tabatinga", "lancha Leticia",
               "lancha Iquitos", "boat Tambopata", "boat Napo", "lancha Amazonas", "speedboat Amazon",
               "lancha rápida Pará", "expresso fluvial", "taxi fluvial Amazônia", "lancha escolar Amazonas",
               "lancha escolar Pará", "ambulancha", "lancha Manaus porto", "voadeiras rio",
               "expresso Manaus", "lancha Parintins", "lancha fluvial Loreto"],
    "ferry": ["balsa Amazonas", "balsa Pará", "balsa Manaus", "balsa Rondônia", "balsa Madeira",
              "balsa Tapajós", "balsa Marajó", "balsa Xingu", "barcaça Amazonas",
              "balsa Tocantins", "balsa Amapá", "balsa Araguaia", "cargo Santarém", "ship Itacoatiara",
              'incategory:"Ferries in Peru"', 'incategory:"Ferries in Pará"', "cargo Manaus"],
    "otro": ['incategory:"Streets in Iquitos"', "Iquitos street", "Loreto Peru river", "rio Nanay",
             "Rio Itaya", "Rio Marañón", "Rio Huallaga", "Rio Ucayali", "Pucallpa street"],
}
REGIONALES = {
    "lancha": ["Yurimaguas Iquitos", "Pucallpa lanchas puerto", "Eduardo Yurimaguas", "Iquitos riverboat",
               "Manaus barcos passageiros", "Manaus riverboat", "Santarém riverboat", "barco regional Amazonas",
               "Barcelos barcos", "Parintins porto barcos", "Tefé barcos", "Pará barco regional",
               "Macapá barcos", "Marajó barco passageiros", "Itacoatiara barco passageiros",
               'incategory:"Passenger ships of Brazil" Manaus', 'incategory:"Boats in Pará"'],
    "rapido": ["bote motor Loreto", "lancha rápida Iquitos", "deslizador Pucallpa", "botes Nanay",
               "speed boat Leticia", "Puerto Nariño lancha", "motorboat Amazonia", "Amazon river speedboat",
               "lancha Guaviare", "lancha Guainía", "lancha Caquetá", "lancha Putumayo", "lancha Pando",
               "Rurrenabaque motorboat", "Cuyabeno motorboat", "Cuyabeno motorized canoe",
               "pirogue taxi Maroni", "pirogue moteur Maroni", "pirogue Oyapock", "pirogue Kourou",
               "lancha Tefé", "voadeira Tapajós", "voadeira Xingu", "lancha Barcarena", "lancha escolar Marajó",
               "lancha escolar Amapá", "lancha escolar ribeirinha", "expresso Parintins", "lancha Manaquiri"],
    "ferry": ["barcaza Iquitos", "ferry Yurimaguas", "ferry Amazonas Iquitos", "balsa Guajará Mirim",
              "balsa Santarém", "balsa Humaitá", "balsa São Joaquim Careiro", "balsa Barcarena",
              "balsa Icoaraci", "balsa Oriximiná", "balsa Breves", "balsa Itaituba", "balsa Altamira",
              "navio graneleiro Santarém", "navio cargueiro Manaus", "ship Barcarena", "ship Trombetas",
              "Porto de Vila do Conde navio", "cargo Santana Amapá", "Itacoatiara graneleiro",
              'incategory:"São Geraldo do Araguaia–Xambioá ferry"', 'incategory:"Porto da Balsa de Icoaraci"'],
}
CONSULTAS = {
    "lancha": ["Iquitos boats", "Iquitos puerto lancha", "Yurimaguas barco", "Pucallpa puerto barcos",
               "Amazonas barco regional passageiros", "Manaus passenger boats", "Santarem barcos porto",
               "Belem barcos passageiros", "Amazon riverboat Brazil", "Tabatinga barco passageiros"],
    "rapido": ["Iquitos speedboat", "Iquitos deslizador", "Loreto lancha rapida", "Tambopata motorboat",
               "Puerto Maldonado motorboat", "Amazonas lancha expressa", "Manaus speedboat",
               "Amazonas voadeira", "Amazon jungle motorboat", "Napo motorized canoe", "Leticia speedboat"],
    "ferry": ["Iquitos ferry", "Loreto ferry Amazonas", "Pucallpa barcaza", "Manaus balsa travessia",
              "Amazon river ferry boat", "Amazonas balsa veiculos", "Belem balsa travessia",
              "Amazon river cargo ship", "Manaus container ship", "Santarem cargo ship", "Porto Velho balsa Madeira"],
    "otro": ["Iquitos calles", "Iquitos rio Nanay", "Loreto rio Ucayali paisaje", "Pacaya Samiria river",
             "Tambopata river Peru", "Yurimaguas calles", "Iquitos plaza calle", "Rio Amazonas Peru paisaje"],
}
CAMPOS = ("archivo", "clase", "conjunto", "titulo", "autor", "licencia", "url_licencia",
          "url_original", "url_imagen", "descarga", "fuente", "consulta", "grupo", "sha256", "phash")


def get(url, **kwargs):
    r = requests.get(url, headers={"User-Agent": UA}, timeout=(8, 24), **kwargs)
    if r.status_code == 429:
        raise RuntimeError(f"Límite de {urlsplit(url).hostname}. Reintentar tras {r.headers.get('Retry-After', 'una pausa')}.")
    r.raise_for_status()
    return r


def texto(value):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", str(value))).split())


def buscar(q, fuente, limite):
    if fuente == "Commons":
        params = dict(action="query", format="json", generator="search", gsrnamespace=6,
                      gsrsearch=q + " filetype:bitmap", gsrlimit=limite, prop="imageinfo",
                      iiprop="url|size|mime|extmetadata", iiurlwidth=960)
        data = get("https://commons.wikimedia.org/w/api.php", params=params).json()
        if "error" in data:
            raise ValueError(data["error"])
        for page in sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
            info = page["imageinfo"][0]
            meta = {k: texto(v.get("value", "")) for k, v in info["extmetadata"].items()}
            if info["mime"] != "image/jpeg" or min(info["height"], info["width"]) < 320:
                continue
            yield dict(titulo=page["title"][5:], autor=meta.get("Artist", ""), licencia=meta.get("LicenseShortName", ""),
                       url_licencia=meta.get("LicenseUrl", ""), url_original=info["descriptionurl"],
                       url_imagen=info["url"], descarga=info.get("thumburl", info["url"]))
    else:
        params = dict(q=q, page_size=min(20, limite), license="by,by-sa,cc0", source="flickr")
        for p in get("https://api.openverse.org/v1/images/", params=params).json()["results"]:
            url = p["url"]
            if not re.search(r"\.jpe?g$", url, re.I):
                continue
            mini = re.sub(r"(?:_[a-z0-9]+)?\.jpg$", "_z.jpg", url, flags=re.I) if "staticflickr.com" in url else url
            yield dict(titulo=p["title"], autor=p["creator"], licencia=f"CC {p['license'].upper()} {p['license_version']}",
                       url_licencia=p["license_url"], url_original=p["foreign_landing_url"], url_imagen=url, descarga=mini)


def catalogo():
    return json.loads(CAT.read_text(encoding="utf-8")) if CAT.exists() else []


def descubrir(args):
    rows = catalogo()
    conocidas = {r["url_original"] for r in rows}
    consultas = REGIONALES if args.regional else AMPLIACION if args.ampliar else CONSULTAS
    busquedas = [(args.clase, q) for q in args.consulta] if args.consulta else [
        (c, q) for c, qs in consultas.items()
        for q in qs if not args.clase or c == args.clase]
    for clase, q in busquedas:
        for fuente in args.fuente or ("Commons", "Openverse"):
            if fuente == "Openverse" and 'category:' in q:
                continue
            try:
                for r in buscar(q, fuente, args.limite):
                    if not r["autor"] or not r["url_original"] or r["url_original"] in conocidas:
                        continue
                    if not re.match(r"https?://creativecommons\.org/(licenses/by(?:-sa)?/|publicdomain/zero/)", r["url_licencia"] or ""):
                        continue
                    if re.search(r"AI.generated|stable diffusion|midjourney|illustration|painting|rendering|panoramio.*logo", r["titulo"], re.I):
                        continue
                    conocidas.add(r["url_original"])
                    rows.append(dict(id=len(rows)+1, propuesta=clase, fuente=fuente, consulta=q, **r))
                CAT.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
            except (requests.RequestException, ValueError, KeyError) as e:
                print(f"{fuente} {q}: {e}", flush=True)
            time.sleep(.5)
        print(clase, q, len(rows), flush=True)


def foto(row):
    return CACHE / f"{row['id']:04d}.jpg"


def descargar(row):
    path = foto(row)
    if path.exists():
        return True
    try:
        try:
            r = get(row["descarga"], stream=True)
        except requests.HTTPError as e:
            if e.response.status_code not in (400, 404) or row["descarga"] == row["url_imagen"]:
                raise
            r = get(row["url_imagen"], stream=True)
        with r:
            buf = io.BytesIO()
            for chunk in r.iter_content(65536):
                buf.write(chunk)
                if buf.tell() > 20_000_000:
                    raise ValueError("archivo demasiado grande")
        with Image.open(buf) as img:
            if img.format != "JPEG" or min(img.size) < 320 or max(img.size) < 600:
                return False
            im = ImageOps.exif_transpose(img).convert("RGB")
            im.thumbnail((1120, 1120), Image.Resampling.LANCZOS)
            if min(im.size) < 320:
                return False
            im.save(path.with_suffix(".part"), "JPEG", quality=90)
            os.replace(path.with_suffix(".part"), path)
        return True
    except (requests.RequestException, ValueError, OSError) as e:
        print(f"Imagen {row['id']}: {e}", flush=True)
        return False


def hojas(rows):
    for start in range(0, len(rows), 35):
        parte = rows[start:start+35]
        sheet = Image.new("RGB", (7*158, ((len(parte)+6)//7)*122), "white")
        draw = ImageDraw.Draw(sheet)
        for i, r in enumerate(parte):
            x, y = i % 7*158, i//7*122
            with Image.open(foto(r)) as im:
                im.thumbnail((154, 99))
                sheet.paste(im, (x+(158-im.width)//2, y))
            draw.text((x+4, y+100), str(r["id"]), fill="black")
        out = CACHE / f"hoja-{parte[0]['id']:04d}-{parte[-1]['id']:04d}.jpg"
        sheet.save(out, quality=90)
        print(out.name, flush=True)


def phash(im):
    gray = im.convert("L").resize((32, 32), Image.Resampling.LANCZOS)
    block = dctn(np.asarray(gray, dtype=float), norm="ortho")[:8, :8].flatten()
    bits = block > np.median(block[1:])
    return np.packbits(bits).tobytes().hex()


def leer_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def materializar(muestra, root=ROOT):
    rows = []
    for r in muestra:
        if r["clase"] not in CLASES or r["conjunto"] not in ("entrenamiento", "prueba"):
            raise ValueError("Clase o conjunto inválido")
        expected = Path(r["conjunto"], r["clase"], Path(r["archivo"]).name)
        if expected.as_posix() != r["archivo"] or expected.suffix != ".jpg":
            raise ValueError(r["archivo"])
        path = root / expected
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            shutil.copyfile(foto(r), path)
        r["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        with Image.open(path) as im:
            r["phash"] = phash(im)
        rows.append(r)
    return rows


def publicar(args):
    index = {str(r["id"]): r for r in catalogo()}
    revisadas = leer_csv(args.seleccion)
    seleccion = []
    anteriores = []
    for item in revisadas:
        r = index[item["id"]].copy()
        clase = item["clase"]
        grupo = item["grupo"] or f"foto-{r['id']}"
        with Image.open(foto(r)) as im:
            h = int(phash(im), 16)
        if min(Image.open(foto(r)).size) < 320:
            continue
        if any((old ^ h).bit_count() <= 7 for old in anteriores):
            print(f"Duplicado perceptual omitido: {r['id']}")
            continue
        anteriores.append(h)
        seleccion.append(dict(r, clase=clase, grupo=grupo))
    distribuidas = []
    grupos = set()
    for clase in CLASES:
        pool = []
        for r in seleccion:
            if r["clase"] == clase and r["grupo"] not in grupos:
                pool.append(r)
                grupos.add(r["grupo"])
            if len(pool) == 60:
                break
        random.Random(42).shuffle(pool)
        n_prueba = min(10, len(pool)//2)
        for n, r in enumerate(pool):
            conjunto = "prueba" if n < n_prueba else "entrenamiento"
            r.update(conjunto=conjunto, archivo=f"{conjunto}/{clase}/{clase}-{r['id']:04d}.jpg")
            distribuidas.append(r)
    if (ROOT/"fuentes.csv").exists() or any(ROOT.glob("*/*/*.jpg")):
        raise ValueError("Ya existe una selección publicada. Usa verificar o restaurar.")
    with tempfile.TemporaryDirectory(dir=ROOT) as temporal:
        stage = Path(temporal)
        rows = materializar(distribuidas, stage)
        with (stage/"fuentes.csv").open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS, extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        verificar(stage)
        for r in rows:
            (stage/r["archivo"]).replace(ROOT/r["archivo"])
        (stage/"fuentes.csv").replace(ROOT/"fuentes.csv")
    verificar()


def verificar(root=ROOT):
    rows = leer_csv(root/"fuentes.csv")
    archivos = {p.relative_to(root).as_posix() for part in ("entrenamiento","prueba")
                for p in (root/part).rglob("*") if p.is_file() and p.name != ".gitkeep"}
    assert archivos == {r["archivo"] for r in rows} and len(archivos) == len(rows)
    for campo in ("sha256", "grupo", "url_original"):
        assert len({r[campo] for r in rows}) == len(rows), campo
    hashes = []
    for r in rows:
        p = root / r["archivo"]
        assert p.parent.name == r["clase"] and p.parent.parent.name == r["conjunto"]
        assert hashlib.sha256(p.read_bytes()).hexdigest() == r["sha256"]
        with Image.open(p) as im:
            assert min(im.size) >= 320 and phash(im) == r["phash"]
        h = int(r["phash"], 16)
        assert all((x ^ h).bit_count() > 7 for x in hashes)
        hashes.append(h)
    print(Counter((r["clase"], r["conjunto"]) for r in rows))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("accion", choices=["buscar", "descargar", "hojas", "publicar", "verificar", "restaurar"])
    p.add_argument("--clase", choices=CLASES)
    p.add_argument("--consulta", action="append")
    p.add_argument("--fuente", action="append", choices=["Commons", "Openverse"])
    p.add_argument("--limite", type=int, default=16)
    p.add_argument("--ampliar", action="store_true")
    p.add_argument("--regional", action="store_true")
    p.add_argument("--desde", type=int, default=1)
    p.add_argument("--hasta", type=int, default=1000000)
    p.add_argument("--seleccion", type=Path)
    args = p.parse_args()
    CACHE.mkdir(exist_ok=True)
    if args.accion == "buscar":
        if args.consulta and not args.clase:
            p.error("--consulta requiere --clase")
        descubrir(args)
    elif args.accion in ("descargar","hojas"):
        rows = [r for r in catalogo() if args.desde <= r["id"] <= args.hasta and
                (not args.clase or args.clase == r["propuesta"])]
        if args.accion == "descargar":
            with ThreadPoolExecutor(max_workers=3) as workers:
                print("Descargadas:", sum(workers.map(descargar, rows)))
        hojas([r for r in rows if foto(r).exists()])
    elif args.accion == "publicar":
        if not args.seleccion:
            p.error("Se necesita el CSV de revisión con id,clase,grupo")
        publicar(args)
    elif args.accion == "verificar":
        verificar()
    else:
        for r in leer_csv(ROOT/"fuentes.csv"):
            dest = ROOT/r["archivo"]
            if dest.exists():
                continue
            url = r["url_imagen"]
            r["id"] = int(dest.stem.split("-")[-1])
            if not descargar(r):
                raise RuntimeError(url)
            if hashlib.sha256(foto(r).read_bytes()).hexdigest() != r["sha256"]:
                raise ValueError(f"La copia descargada ha cambiado: {url}")
            materializar([r])
        verificar()


if __name__ == "__main__":
    main()
