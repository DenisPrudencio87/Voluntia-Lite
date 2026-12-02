# Ejecución universitaria

Ejecutar en PowerShell dentro de Voluntia-Lite. Requisitos: Node 24.21.0, npm 11.19.0, Python 3.13 y PostgreSQL 17. Docker es alternativa para la base o aplicación completa.
No se necesitan servicios de correo, Supabase ni Render para ejecutar localmente.

## Esta computadora
Validación final realizada con Python convencional **3.13.15** y `.venv`, creado mediante `py -3.13 -m venv .venv`. Setup prefiere el launcher instalado. El runtime portátil 3.13.11 se conserva como alternativa: al inicio el launcher no era accesible desde el usuario del sandbox; posteriormente sí se comprobó desde el contexto del usuario. No se modificó el PATH ni la instalación global.
La configuración y las credenciales están en archivos ignorados por Git.

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

Abrir http://localhost:8000. Swagger: http://localhost:8000/docs.
Credenciales de demostración: consultar `.local/demo-credentials-local.json` localmente. No compartir ni subir ese archivo.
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
- Logs propios: `.runtime/server-local.err.log` y `.runtime/server-local.out.log` (servidores nuevos); los logs anteriores conservan su nombre.
- Desarrollo Angular: `npm.cmd --prefix frontend start -- --proxy-config proxy.conf.json`; acceso local 4200 requiere PUBLIC_BASE_URL=http://localhost:4200 en backend.

No se ha verificado físicamente esta instalación en una computadora universitaria. Llevar dependencias preparadas y ensayar antes.

## Actualización fase 1.5 (sin reset)
Detener el servidor registrado con stop.ps1 antes de migrar y volver a iniciarlo. Ejecutar en el mismo contexto de permisos en que se inició; si Windows no permite verificar el ejecutable, stop.ps1 se niega a detener procesos. No borrar el registro ni matar un PID a ciegas.

```powershell
.local/tools/python/python.exe -m pip install -r backend/requirements-dev.txt
.local/tools/python/python.exe scripts/configure_identity_keys.py
.local/tools/python/python.exe -m alembic -c backend/alembic.ini upgrade head
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Build
```

En clones nuevos con venv sustituir el ejecutable por `.venv/Scripts/python.exe`; setup genera claves/configuración y migra antes de arrancar. No hay migraciones automáticas en el servidor.
`scripts/migrate_preserving.py` permite además verificar igualdad exacta de filas originales al aplicar una nueva migración en la base local exclusiva. `scripts/prepare_demo_profiles.py` es separado, idempotente y solo para fixtures conocidos: mejora nombres/descripciones y completa DNI sintético faltante sin cambiar contraseñas, fechas ni participaciones; no acepta privacidad. Para nuevas inscripciones, el voluntario debe entrar a Mi perfil y aceptar el aviso realmente en su sesión.
Actualizar base funcional existente sin reseed: `python scripts/functional.py --migrate`. `--prepare` solo para base vacía; no reiniciar ni truncar su volumen.
Readiness requiere revisión 0002 y diez tablas. Nuevas variables: DNI_ENCRYPTION_KEY, DNI_HMAC_KEY, PUBLIC_REGISTRATION_ENABLED (opcional; local/test true, demo false por defecto), IMAGE_ALLOWED_HOSTS. Claves privadas y rectificación: IDENTIDAD_PRIVACIDAD.md.
Las ilustraciones de categoría son SVG originales locales; sin dependencia remota ni atribución externa. URLs opcionales requieren host exacto HTTPS autorizado; el titular debe tener permiso de uso y conservar créditos cuando correspondan. No usar URL que requiera claves privadas.


## Validación final: entorno funcional separado

Usar el mismo contexto de Windows al iniciar y detener el proceso. La instancia local en 8000 y la funcional tienen registros de PID distintos.

```powershell
docker --config .local/docker compose --profile functional up -d functional-db --wait
# Solo en una base funcional nueva y vacía:
.venv/Scripts/python.exe scripts/functional.py --prepare
# Para una base existente: --migrate, nunca volver a sembrar ni truncar.
.venv/Scripts/python.exe scripts/prepare_validation.py
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Environment functional
node scripts/responsive.mjs
node scripts/browser_checks.mjs
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1 -Environment functional
```

Destino: http://localhost:8517, PostgreSQL funcional 55434. Preparar fixtures requiere `.local/functional.env` propio; el script comprueba destino y claves independientes, agrega datos sintéticos una sola vez y conserva manifiesto privado en `.local/phase2-credentials.json`. No compartirlo fuera del servicio de testing autorizado.

Las pruebas visuales usan Playwright como dependencia de desarrollo local y Chrome instalado, en contextos nuevos headless. Las capturas y reportes quedan en `.local`, sin perfiles personales. Ejecutarlas separadas de TestSprite para evitar superar conjuntamente diez accesos por minuto.
TestSprite debe invocarse con sus herramientas oficiales y autorización del túnel; no ejecutar bootstrap si ya existe su configuración. No versionar `testsprite_tests/`, no copiar secretos del entorno y no habilitar créditos de pago.
