# RíoRutas

## Descripción general del proyecto

RíoRutas es un proyecto académico sobre el transporte fluvial amazónico. En la T07, la aplicación web estima la duración de un viaje desde Iquitos a partir de las características del trayecto. En la T08, la web y la aplicación Android identifican el tipo de embarcación que aparece en una fotografía. Ambas aplicaciones registran sus clasificaciones en un historial común.

## Objetivos

- Estimar la duración del viaje en horas y medir cuánto mejora la predicción frente a usar una duración constante.
- Clasificar fotografías en cuatro categorías y reconocer qué tipos de embarcaciones se confunden con mayor frecuencia.
- Consultar en un mismo historial la categoría predicha, la confianza y la plataforma desde la que se realizó cada clasificación.

## Tecnologías utilizadas

| Componente | Tecnologías | Función |
| --- | --- | --- |
| Regresión de tiempos | Python, Google Colab, pandas, scikit-learn, TensorFlow y Keras | Preparación de datos, entrenamiento y evaluación de la red |
| Clasificación de imágenes | Teachable Machine, TensorFlow.js y TensorFlow Lite | Entrenamiento del clasificador e inferencia local en web y Android |
| API y persistencia | Django 5.2, Django REST Framework y SQLite | Predicción de tiempos y almacenamiento del historial |
| Aplicación web | React 19, React Router y Vite | Estimación de viajes, selección de fotografías y consulta del historial |
| Aplicación Android | Kotlin, ViewBinding, ViewModel, repositorio y Retrofit | Selección desde la galería, presentación del resultado y registro mediante la API |

## Estructura del proyecto

```text
ml/                         Datos sintéticos, cuaderno de Colab y artefactos de T07
  teachable-machine/        Fotografías, fuentes, modelos exportados y evaluación de T08
riorutas-ml/                Proyecto Django
  prediccion/               API de T07, modelo Keras, preprocesador y metadatos
  vision/                   Modelo de datos y API del historial de T08
frontend/                   Aplicación React
android/                    Aplicación Kotlin con el modelo TFLite y sus etiquetas
referencia-tarea-07/        Material de referencia del profesor
```

## T07: Predicción del tiempo de viaje mediante Machine Learning

El equipo entrenó el modelo en **Google Colab** con 384 registros sintéticos derivados de 12 salidas de referencia de LanchaYa. Para cada viaje se utilizaron el origen, el destino, el tipo de embarcación, el sentido de navegación, la temporada y la distancia en kilómetros. El preprocesador codificó las variables categóricas y estandarizó la distancia. Con estas entradas se entrenó una red de dos capas ocultas (64 y 32 unidades) para estimar la duración en horas. La pérdida de validación determinó la parada temprana del entrenamiento. [Datos de entrenamiento](ml/viajes_sinteticos.csv) · [Cuaderno de Colab](ml/S%23_T07_Entrenamiento_Equipo.ipynb)

La integración con **Django REST Framework** utiliza el modelo Keras, el preprocesador y los metadatos exportados desde Colab. En la página **Estimar tiempo**, React consulta las rutas y embarcaciones admitidas. Cuando el usuario completa el formulario, Django valida los datos, aplica el mismo preprocesamiento del entrenamiento y devuelve la estimación. La página muestra las horas previstas junto con el MAE de referencia y la versión del modelo.

### Resultados del entrenamiento y la evaluación

El **error absoluto medio (MAE)** expresa en horas la diferencia absoluta promedio entre las duraciones estimadas y las de prueba. El modelo de referencia (*baseline*) predice siempre la media de las duraciones del conjunto de desarrollo de cada partición. La red y su referencia se evalúan sobre las mismas filas.

| Evaluación | Filas de prueba | MAE de la red (h) | MAE del baseline (h) |
| --- | ---: | ---: | ---: |
| Partición aleatoria por filas, 80 % para desarrollo y 20 % para prueba | 77 | 1,7773 | 30,3324 |
| Partición por salida, con las salidas 1, 10 y 11 reservadas completas | 96 | 10,0562 | 31,4874 |

En la primera partición, variantes de una misma salida pueden aparecer tanto en desarrollo como en prueba. Al reservar salidas completas, el error de la red aumenta a 10,0562 h y sigue por debajo del baseline. El valor de ±1,78 h que muestra la web resume el MAE por filas. La incertidumbre de un viaje individual queda sin cuantificar. [Metadatos del modelo 1.0](riorutas-ml/prediccion/modelos/metadata.json)

## T08: Clasificación de embarcaciones mediante Teachable Machine

El equipo preparó **240 fotografías** y registró la fuente, la autoría y la licencia de cada imagen. Las organizó en cuatro categorías: `lancha`, `rapido`, `ferry` y `otro`. Esta última incluye escenas como un muelle vacío o un tramo de río sin embarcaciones. De cada clase se destinaron 50 fotos al entrenamiento y se reservaron 10 para la prueba final. El clasificador se entrenó en **Teachable Machine** con las 200 imágenes de entrenamiento durante 50 épocas, con lotes de 16 imágenes y una tasa de aprendizaje de 0,001. [Descripción del conjunto fotográfico](ml/teachable-machine/dataset/README.md) · [Registro del entrenamiento y la evaluación](ml/teachable-machine/evaluacion/metricas.json)

En la web, TensorFlow.js clasifica la fotografía directamente en el navegador. Para Android se desarrolló una aplicación en Kotlin que permite elegir una imagen de la galería y ejecuta el modelo TensorFlow Lite en punto flotante. Ambos clientes procesan un recorte central de 224 × 224 píxeles RGB y muestran la fotografía, la categoría predicha y su porcentaje de confianza.

El equipo instaló la aplicación en un **Redmi Note 14 Pro**. Durante la prueba seleccionó fotografías de la galería, obtuvo las predicciones y comprobó que los registros enviados a Django aparecían automáticamente en el historial web con origen **Android**.

### Resultados de las 40 fotografías de prueba

La evaluación guardada corresponde a **TensorFlow.js**. El modelo acertó **28 de 40 fotografías (70 % de exactitud)**. La mayor tasa de acierto correspondió a «Otro» (8/10), seguida de «Lancha» y «Rápido» (7/10 cada una). De los diez ferris, identificó seis y clasificó los cuatro restantes como «Lancha» u «Otro», dos en cada categoría. [Matriz de confusión](ml/teachable-machine/evaluacion/matriz_confusion.csv)

La tabla reproduce la clase de referencia y la predicción de cada fotografía. La confianza es la puntuación de la clase elegida, expresada como porcentaje y redondeada a dos decimales. Por ejemplo, el clasificador asignó «Ferry» a `lancha-0138.jpg` con un 99,54 % de confianza, pese a que su etiqueta de referencia era «Lancha». [Predicciones originales](ml/teachable-machine/evaluacion/predicciones.csv)

| Fotografía | Clase de referencia | Predicción | Confianza |
| --- | --- | --- | ---: |
| `ferry-0081.jpg` | Ferry | Ferry | 84,40 % |
| `ferry-0088.jpg` | Ferry | Ferry | 100,00 % |
| `ferry-0096.jpg` | Ferry | Lancha | 75,81 % |
| `ferry-0099.jpg` | Ferry | Ferry | 82,60 % |
| `ferry-0244.jpg` | Ferry | Ferry | 99,99 % |
| `ferry-0378.jpg` | Ferry | Otro | 41,22 % |
| `ferry-0754.jpg` | Ferry | Lancha | 76,64 % |
| `ferry-0765.jpg` | Ferry | Otro | 99,46 % |
| `ferry-1272.jpg` | Ferry | Ferry | 95,28 % |
| `ferry-1324.jpg` | Ferry | Ferry | 82,72 % |
| `lancha-0038.jpg` | Lancha | Lancha | 100,00 % |
| `lancha-0138.jpg` | Lancha | Ferry | 99,54 % |
| `lancha-0205.jpg` | Lancha | Ferry | 87,21 % |
| `lancha-0209.jpg` | Lancha | Lancha | 99,94 % |
| `lancha-0246.jpg` | Lancha | Lancha | 99,55 % |
| `lancha-0247.jpg` | Lancha | Lancha | 77,31 % |
| `lancha-0248.jpg` | Lancha | Lancha | 99,23 % |
| `lancha-0258.jpg` | Lancha | Lancha | 99,92 % |
| `lancha-0260.jpg` | Lancha | Lancha | 99,94 % |
| `lancha-1234.jpg` | Lancha | Rápido | 60,63 % |
| `otro-0023.jpg` | Otro | Lancha | 89,03 % |
| `otro-0030.jpg` | Otro | Otro | 99,95 % |
| `otro-0119.jpg` | Otro | Otro | 99,58 % |
| `otro-0121.jpg` | Otro | Otro | 99,99 % |
| `otro-0133.jpg` | Otro | Otro | 65,47 % |
| `otro-0142.jpg` | Otro | Otro | 99,94 % |
| `otro-0143.jpg` | Otro | Otro | 99,79 % |
| `otro-0172.jpg` | Otro | Otro | 100,00 % |
| `otro-0174.jpg` | Otro | Otro | 99,82 % |
| `otro-0407.jpg` | Otro | Rápido | 66,16 % |
| `rapido-0201.jpg` | Rápido | Rápido | 87,66 % |
| `rapido-0417.jpg` | Rápido | Rápido | 100,00 % |
| `rapido-0503.jpg` | Rápido | Rápido | 99,96 % |
| `rapido-0562.jpg` | Rápido | Rápido | 77,13 % |
| `rapido-0563.jpg` | Rápido | Rápido | 54,62 % |
| `rapido-0569.jpg` | Rápido | Rápido | 88,24 % |
| `rapido-0599.jpg` | Rápido | Lancha | 96,93 % |
| `rapido-0610.jpg` | Rápido | Rápido | 99,94 % |
| `rapido-0612.jpg` | Rápido | Otro | 62,88 % |
| `rapido-1280.jpg` | Rápido | Otro | 99,90 % |

## Instalación y ejecución

Los comandos corresponden a PowerShell en Windows. Para cada componente, abre una terminal desde la raíz del repositorio. Los modelos entrenados ya están incluidos.

### Django

Utiliza Python 3.12 de 64 bits. Crea el entorno e instala las dependencias la primera vez. Las migraciones preparan la base SQLite del historial.

```powershell
cd riorutas-ml
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

### React

Con Node.js 22.12 o posterior y npm, inicia la web en una segunda terminal y deja Django en ejecución. La configuración de ejemplo apunta a `http://127.0.0.1:8000`. Si la API se encuentra en otro servidor, ajusta `VITE_ML_URL` en `frontend/.env` antes de iniciar Vite.

```powershell
cd frontend
npm.cmd ci
if (!(Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd run dev -- --host 127.0.0.1 --port 5173 --strictPort
```

Abre `http://127.0.0.1:5173`. En **Estimar tiempo**, elige la ruta y las condiciones de viaje. En **Clasificar embarcación**, selecciona o arrastra una fotografía JPG, PNG o WebP. La página **Historial** reúne los resultados guardados.

### Android

Abre la carpeta `android/` en Android Studio, selecciona JDK 17 para Gradle e instala el SDK 34. Elige un emulador o dispositivo con Android 9 o posterior y pulsa **Run**. También puedes compilar el APK de depuración desde la raíz del repositorio.

```powershell
cd android
.\gradlew.bat :app:assembleDebug
```

El APK queda en `android/app/build/outputs/apk/debug/app-debug.apk`. En el **emulador**, la app utiliza `http://10.0.2.2:8000` para conectarse al Django de la PC. Usa **Seleccionar fotografía** para abrir la galería.

En un **celular físico**, conecta ambos equipos a la misma red Wi-Fi. Desde `riorutas-ml/`, inicia Django con la IPv4 de la PC en la lista de hosts permitidos. Sustituye la dirección de ejemplo por la que indique `ipconfig`.

```powershell
$env:RIORUTAS_ALLOWED_HOSTS = "192.168.1.20"
.\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

En **Configurar conexión**, guarda la URL de la PC con su puerto, por ejemplo `http://192.168.1.20:8000`. El puerto debe ser accesible desde el celular. [Guía de demostración de Android](android/README.md)

## Endpoints disponibles de la API REST

| Método | Ruta | Entrada y respuesta |
| --- | --- | --- |
| GET | `/api/modelo/` | Devuelve la versión, las métricas de evaluación y las combinaciones de ruta y embarcación admitidas. |
| POST | `/api/predecir/` | Recibe `origen`, `destino`, `tipo_embarcacion`, `sentido`, `temporada` y `distancia_km`. Devuelve `horas_estimadas`, `mae_horas`, `version_modelo` y `datos_sinteticos`. |
| POST | `/api/clasificaciones/` | Recibe `categoria`, `confianza` (entre 0 y 1) y `origen` (`web` o `android`). Responde con HTTP 201 y el registro creado, incluidos `id` y `fecha_hora`. |
| GET | `/api/clasificaciones/` | Devuelve las clasificaciones de ambas plataformas, ordenadas desde la más reciente. |

La API de predicción responde con HTTP 400 ante entradas inválidas o combinaciones ajenas al ajuste. Si los artefactos necesarios para la predicción están indisponibles, responde con HTTP 503.

## Historial de clasificaciones web y Android

Cada cliente procesa la fotografía localmente y envía automáticamente a Django la categoría, la confianza y el origen. La fotografía permanece en el cliente. Django asigna un identificador y la fecha y hora del registro. Mientras la página `/historial` está abierta, React consulta la API cada 2 segundos. Los nuevos registros aparecen arriba sin recargar la página. Cada fila muestra la categoría, la confianza en porcentaje, la fecha, la hora de Lima y el origen **Web** o **Android**.

La confirmación «Clasificación guardada en el historial» indica que Django recibió el resultado. Si falla la conexión, la predicción sigue visible. En Android se puede corregir la dirección del servidor y pulsar **Reintentar registro**.

## Limitaciones del proyecto

- **T07.** Las distancias, las condiciones de navegación y las variaciones de duración se simularon a partir de 12 salidas de referencia. Los errores medidos describen ese conjunto. La validación con duraciones observadas en viajes reales queda pendiente.
- **T08.** Las imágenes proceden de Wikimedia Commons y Openverse. La consigna académica solicita fotografías propias. Con diez fotos de prueba por clase, un solo acierto cambia la tasa de esa clase en diez puntos porcentuales. La evaluación con fotografías tomadas por el equipo en condiciones locales queda pendiente. [Fuentes, autores y licencias](ml/teachable-machine/dataset/fuentes.csv)

## Video demostrativo y enlaces del proyecto

El equipo grabó un video demostrativo de la estimación de viajes de T07 y la clasificación de embarcaciones de T08.

| Recurso | Enlace |
| --- | --- |
| Proyecto de Teachable Machine | Pendiente de incorporar |
| Video demostrativo de T07 y T08 | Pendiente de incorporar |

## Declaración de uso de IA

El equipo utilizó tres herramientas durante el proyecto.

- **ChatGPT** nos orientó en la interpretación de los requisitos, la planificación de las tareas, la resolución de problemas y la preparación del guion de exposición.
- **Codex** nos ayudó a generar las variantes sintéticas de los viajes, adaptar el cuaderno de Colab, integrar el modelo con Django y React e implementar la aplicación Android. También lo utilizamos para corregir errores, realizar pruebas y redactar la documentación a partir de los archivos del proyecto.
- **Gemini** nos apoyó en la automatización de la búsqueda y selección de fotografías para el conjunto de datos de T08.

- **Modificaciones a las propuestas.** Incorporamos la evaluación por salidas completas para medir el efecto de agrupar las variantes de un mismo viaje. En el formulario y en la API restringimos las combinaciones de ruta y embarcación a las observadas durante el ajuste.
- **Selección, organización y etiquetado de imágenes.** La IA ayudó a preparar scripts que proponen una clase a partir de las búsquedas y filtran candidatos mediante palabras del título y de la consulta. El proceso deja constancia de la selección, organiza las fotos por clase y por conjunto, y conserva la procedencia y la licencia. Las etiquetas obtenidas de esos metadatos pueden contener errores. [Script de selección](ml/teachable-machine/dataset/seleccionar_automatico.py) · [Registro de selección](ml/teachable-machine/dataset/seleccion.csv)
- **Verificación.** Probamos con éxito la API de Django en **Postman**. Las comprobaciones HTTP de T07 cubrieron las ocho combinaciones admitidas y el rechazo de entradas inválidas. En Edge verificamos el recorrido desde el formulario hasta la estimación. En T08 contrastamos las predicciones web con las etiquetas de las 40 fotos reservadas y comprobamos la firma del APK y el modelo empaquetado. En la prueba local previa a la instalación en el celular, TensorFlow Lite identificó la foto del Eduardo VIII como «Lancha» con un 99,8 % de confianza y Django guardó y devolvió el registro en una base temporal.
