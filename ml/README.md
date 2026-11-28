# ml · entrenamiento del modelo T07

Aquí vive todo lo que se entrena fuera de la API: el dataset exportado de MySQL
y el cuaderno de Colab.

## Archivos

| Archivo | Para qué |
| --- | --- |
| `crear_tablas_mysql.sql` | Crea la base `riorutas` y las tablas `ruta`, `embarcacion`, `viaje` si no existen |
| `exportar_viajes.sql` | Consulta para sacar los viajes reales desde MySQL Workbench |
| `viajes.csv` | **Lo generas tú** exportando el recordset (no inventar datos) |
| `S#_T07_Entrenamiento_Equipo.ipynb` | Cuaderno de Colab: limpieza, EDA, modelo, métricas y artefactos |
| `solicitud_datos_apn.md` | Carta de solicitud de datos históricos a la APN (si hacen falta viajes) |

El cuaderno es la versión mejorada del profesor (tomada de `referencia-tarea-07/`).
Renómbralo con tu sección y equipo, por ejemplo `S5_T07_Entrenamiento_Lanchaya.ipynb`.

## Flujo

0. Si aún no existe la base, ejecuta primero `crear_tablas_mysql.sql`.
1. Ejecuta `exportar_viajes.sql` en tu base de datos de RíoRutas.
2. En MySQL Workbench: **Export recordset** → `viajes.csv` (UTF-8) y cópialo aquí.
   Verifica que tenga **300 filas válidas o más** y las columnas:
   `origen, destino, tipo_embarcacion, sentido, temporada, distancia_km, duracion_horas`.
3. Sube `viajes.csv` y el cuaderno a Google Colab y ejecuta todas las celdas.
   El cuaderno valida columnas, normaliza texto, descarta duraciones no positivas
   y exige que `MAE modelo < MAE base` antes de exportar.
4. Descarga `riorutas-artefactos.zip` del panel de archivos de Colab y descomprímelo.
5. Copia estos 4 archivos a `../riorutas-ml/`:
   - `modelo_tiempo.keras` y `preprocesador.joblib` y `metadata.json` →
     `../riorutas-ml/prediccion/modelos/`
   - `requirements.txt` → `../riorutas-ml/requirements.txt` (ya trae los pines exactos de Colab)
6. Reinstala en el entorno: `pip install -r ../riorutas-ml/requirements.txt`.

El `metadata.json` incluye `rutas_entrenamiento`; la API las usa para responder
**400** si piden una ruta que el modelo nunca vio.

> La carpeta `referencia-tarea-07/` es una copia de la entrega de ejemplo del
> profesor. **No contiene `viajes.csv` ni el modelo entrenado**: sigue siendo
> necesario exportar los datos reales.
