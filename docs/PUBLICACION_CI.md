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

## Pendientes exactos para Supabase y Render

No se crearon proyectos, bases ni servicios remotos. Esta lista es preparación, no una ejecución de despliegue.

1. Autorizar un proyecto Supabase nuevo y exclusivo, con credenciales propias y respaldo; no reutilizar Voluntia. Deshabilitar Data API o impedir acceso de `anon`/`authenticated` a las tablas: la aplicación usa FastAPI y sus propias sesiones, no acceso SQL desde Angular. [Configuración oficial de seguridad de Data API](https://supabase.com/docs/guides/api/securing-your-api).
2. Obtener conexiones privadas desde Connect. Para backend persistente en una red IPv4, usar **Session pooler, puerto 5432**; conexión directa solo si la red alcanza su endpoint. Usar `postgresql+psycopg://…?sslmode=require`, sin publicar la URL. Evitar transaction pooler con la configuración actual de Psycopg. [Documentación oficial de conexiones](https://supabase.com/docs/guides/database/connecting-to-postgres).
3. Crear en Render un Web Service Docker del repositorio, rama `main`, contexto raíz y `Dockerfile` existente. Su CMD ya escucha en `0.0.0.0` y `$PORT`. Configurar health check `/api/ready`. No contratar un plan de pago sin autorización. [Documentación oficial de Web Services](https://render.com/docs/web-services).
4. Guardar únicamente como variables privadas del servicio: `APP_ENV=demo`, `DATABASE_URL`, `JWT_SECRET` aleatorio ≥32 caracteres, `DNI_ENCRYPTION_KEY` Fernet, `DNI_HMAC_KEY` hexadecimal independiente, `PUBLIC_BASE_URL` igual al origen HTTPS real y **`PUBLIC_REGISTRATION_ENABLED=false`**. Mantener `WEATHER_ENABLED=true` y los hosts de imagen autorizados si se requieren. No enviar claves a Angular.
5. Ejecutar Alembic explícitamente, una vez autorizado el destino: `python -m alembic -c backend/alembic.ini upgrade head`. `MIGRATION_DATABASE_URL` permite una conexión de migración privada separada cuando sea necesaria. Nunca migrar al arrancar ni ejecutar Pytest contra Supabase. Aprovisionar solo cuentas sintéticas mediante un procedimiento remoto autorizado; `seed_demo.py` es local y no debe eludirse su guarda.
6. Comprobar readiness 0002/diez tablas, HTTPS, cookies Secure/HttpOnly, origen CSRF exacto y comportamiento del rate limiting detrás del proxy. Revisar aviso de privacidad y conservación antes de cualquier registro real. Hacer un smoke remoto limitado después de autorizar el despliegue, sin más TestSprite en esta fase.
