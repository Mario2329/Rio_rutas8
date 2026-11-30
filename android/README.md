# RíoRutas para Android

Abre esta carpeta en Android Studio. El proyecto usa JDK 17, SDK 34 y Gradle Wrapper. Admite Android 9 o posterior. Para generar el APK de demostración desde esta carpeta, ejecuta `.\gradlew.bat :app:assembleDebug`. El archivo queda en `app/build/outputs/apk/debug/app-debug.apk`.

## Demostración en el emulador

1. En la carpeta `riorutas-ml`, con el entorno Python del proyecto instalado, ejecuta `.\.venv\Scripts\python.exe manage.py migrate` y luego `.\.venv\Scripts\python.exe manage.py runserver 127.0.0.1:8000`.
2. Ejecuta la app en el emulador. La dirección predeterminada es `http://10.0.2.2:8000`. Arrastra la foto `frontend/src/assets/eduardo-viii.webp` desde la PC al emulador para que esté disponible en Descargas.
3. Pulsa **Seleccionar fotografía**. Si la foto no aparece en la galería, usa **Explorar** en el selector para abrir Descargas.
4. Muestra la foto, la categoría y la confianza. Tras ver **Clasificación guardada en el historial**, abre o actualiza el historial de RíoRutas en la web para ver la fila con origen Android.

## Demostración en un celular

Conecta la PC y el celular a la misma red Wi-Fi. En PowerShell, desde `riorutas-ml`, sustituye la IP del ejemplo por la IPv4 de la PC que muestra `ipconfig` e inicia Django con estos comandos.

```powershell
$env:RIORUTAS_ALLOWED_HOSTS = "192.168.1.20"
.\.venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000
```

En la app, pulsa **Configurar conexión**, introduce `http://192.168.1.20:8000` con la IP de tu PC y guarda. La app recuerda la dirección. Si el teléfono no llega a Django, comprueba desde su navegador que abre `http://192.168.1.20:8000/api/clasificaciones/` y que el firewall permite el puerto 8000 en la red privada.
