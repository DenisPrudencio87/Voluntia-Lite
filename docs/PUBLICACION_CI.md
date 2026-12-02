# Publicación e integración continua

Repositorio público independiente: https://github.com/DenisPrudencio87/Voluntia-Lite. La publicación pública fue autorizada expresamente en fase 3. No se modificó Voluntia original ni se desplegaron servicios.

## Historial y Pull Requests

| PR | Hito y origen real |
|---|---|
| [#1](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/1) | Implementación local, rama `feat/implementacion-local`, cabeza original `d7b7087` |
| [#2](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/2) | Diez tablas, identidad y perfiles, `feat/fortalecimiento-voluntarios`, `90cf414` |
| [#3](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/3) | Textos y validación final, `feat/validacion-final`, `e1454e2` |
| [#4](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/4) | Auditoría independiente, `feat/auditoria-independiente`, `aac3c63` |
| [#5](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/5) | Publicación documentada y claves efímeras de CI, `ci/publicacion-github` |

Los PR de hitos se integraron secuencialmente mediante merge commits; se conservan los commits, autores, fechas y ramas originales. No se utilizó force push. La referencia definitiva integrada se consulta en [main](https://github.com/DenisPrudencio87/Voluntia-Lite/commits/main); el SHA exacto validado figura en cada ejecución de Actions, evitando referencias autorreferenciales en los commits de documentación.

## CI observada

Primera integración real aprobada: [ejecución 46801295113](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/runs/46801295113), sobre `dfe3de144f4a0f546c74f8ee697318872547ba7d`. Resultado: **62 Pytest, 11 Angular, npm ci y compilación production satisfactorios**. Se aplicó Alembic head, incluida 0002, a una base PostgreSQL independiente. Los mismos casos no se contabilizan otra vez como cobertura nueva.

La ejecución vigente sobre la integración definitiva está en [Actions de main](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/workflows/ci.yml?query=branch%3Amain). El PR #5 genera JWT, Fernet y HMAC aleatorios, independientes y enmascarados en cada job; no requiere secretos del entorno local ni Supabase. `ci_test_only` es exclusivamente una contraseña sintética del contenedor efímero de CI, sin uso en infraestructura real. No se eliminan ni filtran pruebas. Se cancelaron ejecuciones intermedias superpuestas para priorizar main.

El workflow mantiene Python 3.13.15, Node 24.21.0 y PostgreSQL 17.9. La batería existente incluye certificados privados y ajenos, fechas inválidas, emisión repetida idempotente y restricciones SQL. Logs completos de consulta local permanecen privados; los resultados reales del job son consultables en Actions.

La revisión focalizada previa de archivos e historial no encontró secretos conocidos. `.local`, `.runtime`, `.env`, `testsprite_tests` y los 36 vídeos originales siguen excluidos. Las matrices históricas de 137 y 59 filas no fueron modificadas.

## Dependencias: observación actualizada

El primer `npm ci` remoto detectó **13 alertas de desarrollo: ocho moderadas y cinco altas**, frente a la observación histórica anterior de diez moderadas. La comprobación focalizada `npm audit --omit=dev` devolvió **cero alertas de producción y cero críticas**. Las cinco altas afectan a `@angular/cli`, `@npmcli/run-script`, `node-gyp`, `pacote` y `tar`; la remediación propuesta requiere CLI 22.3.0, versión mayor. Se conservan las versiones fijadas y el riesgo de herramientas de desarrollo queda pendiente; sin `audit fix --force` ni actualización mayor. La advertencia de presupuesto Angular no impide el build.

## Despliegue Supabase y Render

La fase 4 autoriza recursos nuevos gratuitos y exclusivos; la autorización sustituye la restricción anterior de no desplegar. Proyecto [Voluntia-Lite en Supabase](https://supabase.com/dashboard/project/mushnozhjegogcijtsrk), referencia `mushnozhjegogcijtsrk`, aprovisionado por Session pooler 5432 con TLS. Alembic ejecutado explícitamente hasta **0002**; consulta independiente confirma **diez tablas y tres funciones SQL**, usuario runtime sin CREATE de esquema y cero acceso de anon/authenticated a las tablas. Cuentas y escenarios exclusivamente sintéticos, con contraseñas remotas independientes.

Render: servicio Docker Free creado por el usuario en **https://voluntia-lite.onrender.com**, desde main, commit de aplicación `3a01a8ba80744cf1f061ca86060d0d15eaf899b8`. Primer arranque fallido por variables ausentes, corregido tras importar `.local/deploy/render.env` y redeploy confirmado por el usuario. Archivo con nueve variables, origen HTTPS real y conexión `vl_runtime`; sin acceso administrador ni migrador. **Health y readiness HTTP 200**, revisión 0002 y diez tablas.

Validación remota observada: 30 comprobaciones registradas por `scripts/smoke_remote.py`, incluidos tres roles, denegación entre roles, inscripciones, certificado privado y verificación pública, cookies Secure/HttpOnly/SameSite Strict, CSRF ausente/origen ajeno rechazados, registro deshabilitado y Open-Meteo real disponible. Resultados completos privados en `.local/deploy/remote-checks.json`; sin contraseñas en documentación ni pruebas destructivas en Supabase.

Comprobación visual completada con Playwright/Chrome aislado, autorizado expresamente, sin perfiles personales: inicio y catálogo con dos actividades e imágenes cargadas (tres imágenes en inicio, dos en catálogo). Evidencias públicas: [inicio](evidencias/fase4/inicio.png), [catálogo](evidencias/fase4/catalogo.png) y [resumen observado](evidencias/fase4/comprobaciones.json). El primer intento del observador capturó la carga inicial y esperaba h1 en catálogo, cuyo título es h2; se ajustaron las esperas, conservando la captura inicial privada. Sin cambio de aplicación ni nueva auditoría general.

Limitación del plan gratuito: Render suspende el servicio tras 15 minutos sin tráfico y su reactivación puede tardar aproximadamente un minuto; abrir la URL antes de la sustentación. Los datos persisten en Supabase. [Condiciones oficiales de Render Free](https://render.com/docs/free).

Procedimiento preparado: `scripts/provision_remote.py prepare` genera archivos privados sin conectar a una base. Ya ejecutado una vez; no sobrescribir `.local/deploy/credentials.json`. Completar `.local/deploy/connection.json` con el host Session pooler y la contraseña de administrador del **proyecto nuevo**; referencia y `dedicated_new_project=true` ya fijadas tras confirmación del usuario. `public_base_url` puede permanecer vacío mientras se crea Render. No introducir datos de Voluntia original. Después, `python scripts/provision_remote.py provision --project-ref mushnozhjegogcijtsrk` separa roles, ejecuta Alembic explícitamente, aprovisiona fixtures y restringe permisos. Tras éxito y con URL real, `python scripts/provision_remote.py render-env --public-base-url https://SERVICIO_REAL.onrender.com` genera `.local/deploy/render.env`, sin credenciales de migración/administración. No exporta el origen provisional interno de las migraciones. Si se interrumpe, inspeccionar la etapa privada y el proyecto antes de cualquier recuperación; no borrar ni resembrar automáticamente.

`python scripts/smoke_remote.py` ejecutado satisfactoriamente contra el origen provisionado, sin alterar registros de negocio. No equivale a cobertura nueva de Pytest/Angular ni a observación humana. Las cuentas sintéticas incluyen aceptación de privacidad exclusivamente como fixture automatizado, sin atribuir consentimiento a personas reales.

1. Proyecto Supabase nuevo y exclusivo autorizado y aprovisionado con credenciales propias; no se reutilizó Voluntia. Se impide acceso de `anon`/`authenticated` a tablas y funciones de negocio; la aplicación usa FastAPI y sus propias sesiones, no SQL desde Angular. Mantener copias de seguridad privadas antes de cambios futuros. [Configuración oficial de seguridad de Data API](https://supabase.com/docs/guides/api/securing-your-api).
2. Obtener conexiones privadas desde Connect. Para backend persistente en una red IPv4, usar **Session pooler, puerto 5432**; conexión directa solo si la red alcanza su endpoint. Usar `postgresql+psycopg://…?sslmode=require`, sin publicar la URL. Evitar transaction pooler con la configuración actual de Psycopg. [Documentación oficial de conexiones](https://supabase.com/docs/guides/database/connecting-to-postgres).
3. Crear en Render un Web Service Docker del repositorio, rama `main`, contexto raíz y `Dockerfile` existente. Su CMD ya escucha en `0.0.0.0` y `$PORT`. Configurar health check `/api/ready`. No contratar un plan de pago sin autorización. [Documentación oficial de Web Services](https://render.com/docs/web-services).
4. Guardar únicamente como variables privadas del servicio: `APP_ENV=demo`, `DATABASE_URL`, `JWT_SECRET` aleatorio ≥32 caracteres, `DNI_ENCRYPTION_KEY` Fernet, `DNI_HMAC_KEY` hexadecimal independiente, `PUBLIC_BASE_URL` igual al origen HTTPS real y **`PUBLIC_REGISTRATION_ENABLED=false`**. Mantener `WEATHER_ENABLED=true` y los hosts de imagen autorizados si se requieren. No enviar claves a Angular.
5. Ejecutar Alembic explícitamente, una vez autorizado el destino: `python -m alembic -c backend/alembic.ini upgrade head`. `MIGRATION_DATABASE_URL` permite una conexión de migración privada separada cuando sea necesaria. Nunca migrar al arrancar ni ejecutar Pytest contra Supabase. Aprovisionar solo cuentas sintéticas mediante un procedimiento remoto autorizado; `seed_demo.py` es local y no debe eludirse su guarda.
6. Comprobar readiness 0002/diez tablas, HTTPS, cookies Secure/HttpOnly, origen CSRF exacto y comportamiento del rate limiting detrás del proxy. Revisar aviso de privacidad y conservación antes de cualquier registro real. Hacer un smoke remoto limitado después de autorizar el despliegue, sin más TestSprite en esta fase.
