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
py -3.12 -m venv .venv
.venv\Scripts\activate
python --version          # debe mostrar Python 3.12.x
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

> El cuaderno de Colab genera un ZIP con los artefactos **y un `requirements.txt`
> con las versiones exactas de ML**. Cópialo aquí para reemplazar el archivo base.
> Sin los artefactos, la API responde con estimaciones referenciales (ver abajo).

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

Respuesta cuando el modelo está cargado:

```json
{
  "horas_estimadas": 11.5,
  "mae_horas": 1.8,
  "version_modelo": "1.0"
}
```

Si aún no hay modelo, responde una estimación de referencia (`metodo: "publicado"`
o `"referencial"`). Si la ruta no existe en el entrenamiento, responde **400**.

## Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/predecir/` | Estima horas de viaje |
| GET | `/api/modelo/` | Metadatos; **503** si el modelo no está disponible |

> En T08 se agregará `/api/clasificaciones/` sin quitar estas rutas.
