# RíoRutas · T07 + T08

Proyecto integrador del equipo. Un solo repositorio para las dos tareas:

- **T07** — Predicción del tiempo de viaje con ML, Django REST y React.
- **T08** — Clasificador de embarcaciones con Teachable Machine en React y Android
  (extiende la API Django de T07; se agregará después).

## Estructura

```
riorutas/
├── ml/                     dataset, cuaderno de Colab y capturas de T08
├── riorutas-ml/            API Django (predicciones + historial de T08)
├── frontend/               React 19 + Vite (RíoRutas)
├── android/                app Android de RíoRutas
└── referencia-tarea-07/    copia de la entrega de ejemplo del profesor
```

> `referencia-tarea-07/` es solo referencia: **no incluye `viajes.csv` ni el modelo
> entrenado**. Sus mejoras ya están fusionadas en `ml/`, `riorutas-ml/` y `frontend/`.

## T07 · Ejecutar en Antigravity

Abre dos terminales PowerShell. Para iniciar Django en la primera, ejecuta

```powershell
cd C:\Users\LENOVO\Desktop\RioRutas\riorutas-ml
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Para iniciar React en la segunda, ejecuta

```powershell
cd C:\Users\LENOVO\Desktop\RioRutas\frontend
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Abre http://127.0.0.1:5173/estimar. El formulario consulta la cobertura en
`GET /api/modelo/` y filtra las embarcaciones según el destino seleccionado.

**Primera instalación en otro equipo.** En la carpeta `riorutas-ml`, con
Python 3.12 de 64 bits, ejecuta los siguientes comandos antes de iniciar Django.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
```

En la carpeta `frontend`, ejecuta `npm.cmd ci` y copia `.env.example` a
`.env`. Vite lee `VITE_ML_URL=http://127.0.0.1:8000` al arrancar. Django
permite por defecto los orígenes `http://127.0.0.1:5173` y
`http://localhost:5173`. Puedes cambiarlos definiendo
`$env:RIORUTAS_CORS_ORIGINS` como lista separada por comas en su terminal.

### Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/predecir/` | Devuelve horas estimadas, MAE en horas, versión y procedencia sintética. Responde 400 ante datos inválidos o una combinación de ruta y embarcación ajena al ajuste |
| GET | `/api/modelo/` | Devuelve metadatos, evaluación por grupos y combinaciones de ruta y embarcación admitidas |
| GET/POST | `/api/clasificaciones/` | **T08**, se agregará después |

### Métricas del modelo

| Métrica | Valor |
| --- | --- |
| Versión del modelo | 1.0 |
| Filas sintéticas / salidas de referencia | 384 / 12 |
| Filas de prueba en la división aleatoria | 77 |
| MAE de la red / MAE base por filas | 1,7773 h / 30,3324 h |
| MAE de la red / MAE base al reservar salidas completas | 10,0562 h / 31,4874 h |

Fuente: `riorutas-ml/prediccion/modelos/metadata.json`, exportado desde Colab
con Python 3.13.18. La prueba agrupada reservó las salidas 1, 10 y 11 (96 filas).
El formulario muestra ±1,78 h como referencia del error absoluto medio en la
prueba por filas. Las variantes de una misma salida pueden aparecer a ambos lados
de esa partición. La evaluación sobre viajes reales sigue pendiente.

El ZIP original solo enumeraba los pares de origen y destino. La copia de
`metadata.json` de la API añade las combinaciones con embarcación observadas en
el subconjunto de ajuste del cuaderno, reconstruido con la semilla 42. El cuaderno
ya incluye esas combinaciones en futuras exportaciones.

### Pruebas de funcionamiento

En Windows con Python 3.12.10 de 64 bits se cargaron ambos artefactos y se
verificaron las siete versiones de ML de Colab. Por HTTP, Django devolvió 200 al
consultar el modelo y al predecir las ocho combinaciones admitidas. Devolvió 400
para una ruta desconocida, Requena en lancha, ferry, una distancia cero y una
temporada inválida. Se comprobó el preflight de CORS desde los dos orígenes locales.

En Edge se comprobó el recorrido desde Inicio hasta la estimación. Con temporada
creciente, el formulario mostró 3,9 h para Iquitos–Requena (rápido, surcada,
200 km) y 8,4 h para Iquitos–Caballococha (lancha, bajada, 350 km). En ambas
respuestas mostró ±1,78 h y la versión 1.0. Puedes repetir las pruebas de Django
desde `riorutas-ml` con `.\.venv\Scripts\python.exe manage.py test prediccion`.

## Estado

- [x] Esqueleto Django de T07 (`config`, `prediccion`, validación 400, CORS)
- [ ] Exportar `viajes.csv` (≥ 300 filas) desde MySQL
- [x] Cuaderno de Colab mejorado listo en `ml/` (genera ZIP con artefactos y pines)
- [x] Entrenar en Colab con el CSV sintético y copiar los 3 artefactos
- [x] Instalar las versiones de ML fijadas en el `requirements.txt` de Colab
- [x] Página React `EstimarTiempo.jsx` y ruta `/estimar` (build verificado)
- [ ] Video `S#_T07_Video_<Apellidos>.mp4`
- [ ] T08: dataset de fotos, Teachable Machine, app `vision`, React y Android

## Declaración de uso de IA

- Se utilizó Codex para generar variantes sintéticas de las 12 salidas de
  referencia, adaptar el cuaderno e integrar sus artefactos en Django y React.
- El entrenamiento se ejecutó en Colab. Los MAE de la tabla proceden de los
  metadatos de esa ejecución.
- Se añadió una prueba por salidas completas y se limitó el formulario a las
  combinaciones de ruta y embarcación observadas en el ajuste.

> Para T08 agregar además: «¿La IA nos ayudó a elegir o etiquetar fotos? Sí o no, y cómo».
