"""Genera ml/viajes_sinteticos.csv a partir del catálogo de salidas de LanchaYa."""

import argparse
import csv
import json
import random
from pathlib import Path


# Parámetros de simulación por destino desde Iquitos (km y sentido).
RUTAS = {
    "Nauta": (100, "surcada"),
    "Yurimaguas": (700, "surcada"),
    "Requena": (200, "surcada"),
    "Santa Rosa": (480, "bajada"),
    "Pucallpa": (1000, "surcada"),
    "Caballococha": (350, "bajada"),
}
TIPOS = {"deslizador": "rapido", "rapido": "rapido", "lancha": "lancha", "ferry": "ferry"}
COLUMNAS = (
    "origen", "destino", "tipo_embarcacion", "sentido",
    "temporada", "distancia_km", "duracion_horas", "salida_id",
)


def generar(salidas):
    azar = random.Random(42)
    filas = []
    for salida in salidas:
        destino = salida["destino"]
        distancia, sentido = RUTAS[destino]
        tipo = TIPOS[salida["tipo"]]
        for temporada in ("creciente", "vaciante"):
            for _ in range(16):
                horas = salida["duracionHoras"] * azar.uniform(0.9, 1.1)
                filas.append((
                    "Iquitos", destino, tipo, sentido, temporada,
                    distancia, round(horas, 3), salida["id"],
                ))
    azar.shuffle(filas)
    return filas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salidas", type=Path, help="Ruta al archivo salidas.json de LanchaYa")
    archivo = parser.parse_args().salidas
    filas = generar(json.loads(archivo.read_text(encoding="utf-8-sig")))
    destino_csv = Path(__file__).resolve().with_name("viajes_sinteticos.csv")
    with destino_csv.open("w", encoding="utf-8", newline="") as csv_salida:
        escritor = csv.writer(csv_salida, lineterminator="\n")
        escritor.writerow(COLUMNAS)
        escritor.writerows(filas)
    print(f"{len(filas)} viajes sintéticos guardados en {destino_csv}")
