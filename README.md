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

## T07 · Cómo levantar la API de predicción

```powershell
cd riorutas-ml
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver 8000
```

Necesitas copiar antes los artefactos entrenados en Colab a
`riorutas-ml/prediccion/modelos/` (`modelo_tiempo.keras`, `preprocesador.joblib`,
`metadata.json`). Ver `ml/README.md`.

### Endpoints

| Método | Ruta | Descripción |
| --- | --- | --- |
| POST | `/api/predecir/` | Estima horas de viaje |
| GET | `/api/modelo/` | Versión, MAE y número de filas |
| GET/POST | `/api/clasificaciones/` | **T08**, se agregará después |

### Métricas del modelo

| Métrica | Valor |
| --- | --- |
| MAE del modelo | Pendiente de entrenar en Colab |
| MAE base (promedio) | Pendiente de entrenar en Colab |
| Filas usadas | Pendiente de exportar de MySQL |

## Estado

- [x] Esqueleto Django de T07 (`config`, `prediccion`, validación 400, CORS)
- [ ] Exportar `viajes.csv` (≥ 300 filas) desde MySQL
- [x] Cuaderno de Colab mejorado listo en `ml/` (genera ZIP con artefactos y pines)
- [ ] Entrenar en Colab y copiar los 3 artefactos
- [ ] Reemplazar `requirements.txt` por el que genera el cuaderno
- [x] Página React `EstimarTiempo.jsx` y ruta `/estimar` (build verificado)
- [ ] Video `S#_T07_Video_<Apellidos>.mp4`
- [ ] T08: dataset de fotos, Teachable Machine, app `vision`, React y Android

## Declaración de uso de IA

```markdown
## Declaración de uso de IA
- Herramienta(s):
- Para qué la usamos (pasos concretos):
- Qué parte del código o del texto vino de la IA:
- Cómo verificamos que funcionaba:
- Qué cambiamos de lo que propuso:
```

> Para T08 agregar además: «¿La IA nos ayudó a elegir o etiquetar fotos? Sí o no, y cómo».
