# Transcribe

Proyecto para transcribir archivos de audio y videos `.mp4` a subtítulos con
formato SRT guardados con extensión `.sub`. Usa FFmpeg para preparar y dividir
el audio, y Whisper (`faster-whisper`) para transcribirlo. Docker Compose monta
una carpeta del host en `/media`, así que los archivos generados aparecen allí
inmediatamente.

## Requisitos

- Git
- Docker Engine y el complemento Docker Compose

## Instalación y uso

1. Clona el repositorio y entra en su carpeta:

   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd s2026q4d-transcribe-erickbuitrago
   ```

   Si hiciste un fork, usa la URL de tu fork en el comando `git clone`.

2. Crea la carpeta `media` y copia allí el audio o video que quieres transcribir:

   ```bash
   mkdir -p media
   cp /ruta/a/tu/pelicula.mp4 media/pelicula.mp4
   ```

3. Configura la identidad del usuario del host para que los archivos creados
   desde Docker sean tuyos. Si usas `sudo` para Docker:

   ```bash
   export LOCAL_UID="$(id -u)"
   export LOCAL_GID="$(id -g)"
   sudo --preserve-env=LOCAL_UID,LOCAL_GID docker compose up --build -d
   ```

   Si tu usuario puede ejecutar Docker sin `sudo`, usa:

   ```bash
   export LOCAL_UID="$(id -u)"
   export LOCAL_GID="$(id -g)"
   docker compose up --build -d
   ```

4. Ejecuta la transcripción dentro del contenedor:

   ```bash
   docker exec -it transcriber transcribir /media/pelicula.mp4
   ```

   Al terminar, verás un mensaje de confirmación con la ruta del subtítulo. La
   primera ejecución puede tardar más porque Whisper descarga su modelo.

5. Encuentra el archivo junto al medio original:

   ```text
   media/pelicula.sub
   ```

   El bind mount de Compose conecta `./media` en el host con `/media` en el
   contenedor; por eso el `.sub` aparece y se actualiza inmediatamente en la
   carpeta `media` de tu equipo.

Si ya existe un `.sub` con ese nombre, el programa preguntará si deseas
sobrescribirlo. Responde `y` para continuar o `n` para cancelar.

Para detener el contenedor:

```bash
sudo --preserve-env=LOCAL_UID,LOCAL_GID docker compose down
```

El contenedor corre con tu UID/GID y Whisper guarda sus modelos en un volumen
persistente con permisos de escritura para ese usuario.
