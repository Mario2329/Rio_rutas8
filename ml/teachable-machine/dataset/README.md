# T08 · Dataset de fotografías de embarcaciones

La selección actual utiliza fotografías de Internet (Wikimedia Commons y Openverse). Consulta las fuentes, autores y licencias en `fuentes.csv`. Las imágenes apartadas están fuera del dataset, en `../apartadas/`. El profesor solicita fotografías propias para la entrega.

Reúne al menos **60 fotografías propias por clase**. De cada clase, reserva **10 para la prueba final** y coloca las restantes en entrenamiento. Con el mínimo indicado en el PDF de la T08 (págs. 3–4), el reparto es de 200 fotos de entrenamiento y 40 de prueba.

| Clase | Qué fotografiar | Carpeta de entrenamiento | Carpeta de prueba |
| --- | --- | --- | --- |
| `lancha` | Lanchas de pasajeros y carga, de uno o varios pisos | `entrenamiento/lancha/` | `prueba/lancha/` |
| `rapido` | Deslizadores y rápidos de pasajeros | `entrenamiento/rapido/` | `prueba/rapido/` |
| `ferry` | Ferris y embarcaciones grandes de carga | `entrenamiento/ferry/` | `prueba/ferry/` |
| `otro` | Muelle vacío, río sin embarcaciones, calle o peque-peque | `entrenamiento/otro/` | `prueba/otro/` |

## Preparar y separar las fotos

1. Toma fotos reales con el celular o la cámara del equipo. Varía el ángulo, la distancia, la hora del día y el fondo dentro de cada clase. Evita rostros reconocibles. Si alguien aparece en primer plano, pide permiso o descarta esa toma.
2. Revisa la clase de cada foto y elimina los duplicados. Si tienes varias tomas casi idénticas de una ráfaga, consérvalas en un solo conjunto para que la prueba mida el reconocimiento de imágenes nuevas.
3. Antes de cargar archivos, separa las 10 fotos de prueba de cada clase. Por ejemplo, una foto reservada de un deslizador va en `prueba/rapido/`. Comprueba que cada carpeta de entrenamiento tenga al menos 50 fotos y cada carpeta de prueba tenga 10.

## Cargar las imágenes en Teachable Machine

1. Abre Teachable Machine y elige **Image Project → Standard image model**.
2. Crea las cuatro clases con sus nombres exactos, en minúsculas y sin tildes: `lancha`, `rapido`, `ferry` y `otro`.
3. En cada clase, pulsa **Upload** y selecciona únicamente las imágenes de su carpeta `entrenamiento/`. Los archivos ocultos `.gitkeep` sirven para conservar las carpetas vacías en Git.
4. Revisa que las miniaturas y el número de imágenes de cada clase coincidan con su carpeta. Guarda las 40 fotos de `prueba/` para evaluar el modelo después del entrenamiento y registrar cuántas acierta en cada clase.
