# riorutas-ml · API de predicción (T07)

Servicio Django separado del CRUD de Node. Solo responde predicciones del modelo
de tiempo de viaje de RíoRutas.

## Requisitos

- Python 3.12
- Los tres artefactos entrenados en Colab, dentro de `prediccion/modelos/`:
  - `modelo_tiempo.keras`
  - `preprocesador.joblib`
  - `metadata.json`
- Opcionalmente, la variable `RIORUTAS_MODELOS` para cambiar la carpeta de artefactos.

## Arrancar

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test prediccion
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

El entorno usa las versiones de ML de Colab. El modelo y el preprocesador se
cargan en la primera consulta y se reutilizan en las siguientes.

Probar en Postman/Thunder Client:

```http
POST http://localhost:8000/api/predecir/
Content-Type: application/json

{
  "origen": "Iquitos",
  "destino": "Requena",
  "tipo_embarcacion": "rapido",
  "sentido": "surcada",
  "temporada": "vaciante",
  "distancia_km": 160
}
```

La respuesta contiene `horas_estimadas`, `mae_horas`, `version_modelo` y
`datos_sinteticos`. La API responde **400** ante combinaciones de origen,
destino y embarcación fuera del ajuste. Si faltan los artefactos o el catálogo
de combinaciones, responde **503**.

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/predecir/` | Estima horas de viaje |
| GET | `/api/modelo/` | Metadatos; **503** si el modelo no está disponible |

> En T08 se agregará `/api/clasificaciones/` sin quitar estas rutas.
