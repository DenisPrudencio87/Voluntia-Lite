# Ejecución universitaria

Ejecutar en PowerShell dentro de Voluntia-Lite. Requisitos: Node 24.21.0, npm 11.19.0, Python 3.13 y PostgreSQL 17. Docker es alternativa para la base o aplicación completa.
No se necesitan servicios de correo, Supabase ni Render para ejecutar localmente.

## Esta computadora
Se aprovisionó Python 3.13.11 portátil en `.local/tools/python`, no se añade al PATH.
La configuración y las credenciales están en archivos ignorados por Git.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

Abrir http://localhost:8000. Swagger: http://localhost:8000/docs.
Credenciales ficticias: consultar `.local/demo-credentials-local.json` localmente. No compartir ni subir ese archivo.
Si el puerto está ocupado usar `-Port 8001`; el origen CSRF se ajusta al puerto seleccionado. Usar siempre localhost en el navegador.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Port 8001
```

El script stop verifica PID, hora de creación, ejecutable y ruta de backend registrada antes de detener el servidor. No detiene otros proyectos ni PostgreSQL.

## Instalación desde clon nuevo
Instalar Python 3.13 y Node 24 por medios oficiales. Docker Desktop solo si se elige esta alternativa.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1 -DockerDatabase
.venv/Scripts/python.exe scripts/seed_demo.py
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

Setup crea venv, instala versiones fijadas, genera .env/test.env sin sobreescribir, inicia bases aisladas, aplica Alembic explícitamente y compila Angular con npm ci.
Seed solo admite base local `voluntia_lite` vacía; nunca borra registros. Si ya hay usuarios, se rechaza. Fechas relativas incluyen una actividad histórica lista para asistencia y finalización.
Para PostgreSQL instalado directamente omitir `-DockerDatabase`; configurar `.env` con base nueva propia y `.local/test.env` con otra base local terminada en `_test`. En ambos usar esquema public exclusivo del proyecto y un usuario PostgreSQL propio. Nunca copiar conexiones anteriores.

Puertos alternativos de base: configurar `DB_PORT` / `TEST_DB_PORT` en .env y actualizar las URLs privadas correspondientes antes de setup. No reutilizar una base ajena para resolver un puerto ocupado.

## Pruebas
Requieren que la base test esté iniciada y separada de local.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check.ps1
```

La base test pierde sus datos al recrearse su contenedor; las pruebas truncan únicamente esa base validada. `.local/pytest.xml` contiene el reporte real. No usar APP_ENV=test contra una base remota.

## Docker completo
Tras generar `.env` con `scripts/configure_local.py`:

```powershell
docker --config .local/docker compose --profile app build web
docker --config .local/docker compose up -d db --wait
docker --config .local/docker compose --profile app run --rm web python -m alembic -c backend/alembic.ini upgrade head
# Solo si la base está vacía; conserva credenciales privadas en .local del host:
docker --config .local/docker compose --profile app run --rm --volume "${PWD}/.local:/app/.local" web python scripts/seed_demo.py
docker --config .local/docker compose --profile app up -d web
```

No hay migraciones automáticas al arrancar. El seed se ejecuta solo una vez en una base vacía. El volumen explícito conserva el manifiesto privado al salir del contenedor efímero; también puede sembrarse desde el host con el comando de instalación nativa.
No ejecutar `down -v`: eliminaría datos del proyecto. Para detener solo web: `docker --config .local/docker compose stop web`.

## Diagnóstico
- `/api/health`: proceso vivo. `/api/ready`: conexión y revisión Alembic.
- Error de conexión: comprobar contenedores propios y URLs de .env, sin imprimir secretos.
- Error CSRF: acceder con el origen configurado, recargar sesión y no alternar localhost/127.0.0.1 en el navegador.
- Política PowerShell: los comandos anteriores aplican Bypass solo al proceso; no cambian la política global.
- Logs propios: `.runtime/server.err.log` y `.runtime/server.out.log`.
- Desarrollo Angular: `npm.cmd --prefix frontend start -- --proxy-config proxy.conf.json`; acceso local 4200 requiere PUBLIC_BASE_URL=http://localhost:4200 en backend.

No se ha verificado físicamente esta instalación en una computadora universitaria. Llevar dependencias preparadas y ensayar antes.
