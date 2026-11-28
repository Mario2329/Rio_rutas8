import json
import math
import os
from functools import lru_cache
from pathlib import Path

CARPETA = Path(os.getenv("RIORUTAS_MODELOS", Path(__file__).parent / "modelos"))


class ModeloNoDisponible(Exception):
    pass


class RutaDesconocida(Exception):
    pass


@lru_cache(maxsize=1)
def cargar():
    archivos = [CARPETA / nombre for nombre in (
        "modelo_tiempo.keras", "preprocesador.joblib", "metadata.json"
    )]
    if not all(archivo.is_file() for archivo in archivos):
        raise ModeloNoDisponible("El modelo todavía no está disponible.")

    import joblib
    import keras

    modelo, prep, meta = archivos
    metadata = json.loads(meta.read_text(encoding="utf-8"))
    if not metadata.get("combinaciones_entrenamiento"):
        raise ModeloNoDisponible("Falta la cobertura por ruta y embarcación del modelo.")
    return keras.models.load_model(modelo, compile=False), joblib.load(prep), metadata


def predecir(datos):
    modelo, prep, meta = cargar()
    import pandas as pd

    fila = {**datos, "origen": datos["origen"].strip().lower(),
            "destino": datos["destino"].strip().lower()}
    combinacion = {campo: fila[campo] for campo in ("origen", "destino", "tipo_embarcacion")}
    if combinacion not in meta["combinaciones_entrenamiento"]:
        raise RutaDesconocida("La combinación de ruta y embarcación no figura en el entrenamiento.")
    variables = prep.transform(pd.DataFrame([fila]))
    horas = float(modelo.predict(variables, verbose=0)[0][0])
    if not math.isfinite(horas) or horas <= 0:
        raise ModeloNoDisponible("El modelo no produjo una duración válida.")
    return horas, meta
