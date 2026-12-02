# Progreso

## Hito A — completado
- Carpeta inicial: únicamente .local/referencias.
- Contexto maestro leído; rúbrica PDF extraída: seis criterios, cuatro puntos máximos cada uno; no sustentar implica cero.
- Verificados Git 2.56.0, gh 2.106.0, Node 24.21.0, npm 11.19.0, Docker 29.9.3, Compose 5.7.1.
- Launcher no ofrecía Python 3.13 accesible; runtime portátil 3.13.11 dentro de .local comprobado. El inventario visual posterior sí muestra un acceso directo a Python 3.13 del usuario; no se modificó esa instalación.
- Docker responde con acceso elevado. Ningún recurso anterior modificado.
- Documentación inicial, diseño 3FN y repositorio local preparados. Primer commit real: 7ca2133 en main. Rama de implementación: feat/implementacion-local.

## Hito B — completado
- Migración Alembic 0001 aplicada explícitamente a bases nuevas exclusivas. PostgreSQL 17.9.
- Siete tablas de negocio y tres funciones SQL verificadas. Diccionario y ER extraídos del esquema real.
- API /api/v1 con tres roles, propiedad, estados y perfil. Argon2id, JWT HttpOnly de una hora, SameSite strict, Secure remoto y CSRF HMAC ligado a sesión; control de origen y límite de login.
- 16 pruebas Pytest aprobadas en Windows y 16 en imagen Docker Linux. La prueba concurrente usa dos conexiones y barrera: una aceptación y un conflicto para el último cupo.
- Persistencia comprobada mediante lectura en conexión independiente. Certificados repetidos devuelven el mismo registro; consulta pública sin datos personales.

## Hito C — completado en código e integración HTTP
- Angular 21.2.26, CLI/build 21.2.31, TypeScript 5.9.2, Bootstrap 5.3.8; dependencias exactas y package-lock.json.
- Inicio, catálogo único con filtros, detalle, acceso, verificación pública y paneles de los tres roles; gestión de actividad centralizada, formularios reactivos, guards, servicios e interfaces. Certificados HTML/CSS.
- Seed ficticio local aplicado a base vacía; fechas relativas y actividad histórica lista para asistencia. Manifiesto y contraseñas ignorados por Git.
- Open-Meteo: documentación oficial revisada, coordenadas de Huancayo verificadas por consulta real al geocodificador; forecast real devolvió disponible. Fallos, timeout y JSON inválido probados con simulaciones identificadas.
- 3 pruebas Angular aprobadas. Compilación production correcta con carga de rutas diferida; 512.39 kB iniciales (~101.03 kB estimados en transferencia), advertencia de 12.39 kB sobre presupuesto orientativo de 500 kB.
- Control visual CUA detenido por la herramienta al no poder identificar URL de Chrome con seguridad. Responsive implementado en CSS/Bootstrap, sin verificación visual ni capturas finales.

## Hito D — verificación local completada con límites documentados
- Dockerfile multietapa construido desde lockfiles; backend ejecutado y probado en Linux con PostgreSQL aislado.
- scripts/check.ps1 finalizó correctamente: 16 Pytest, 3 Angular y build production.
- scripts/setup.ps1 ejecutado correctamente sobre este checkout: dependencias fijadas, npm ci, migración explícita y compilación. La reconstrucción Docker instaló desde una imagen limpia; no se afirma haber probado un clon en la universidad.
- scripts/start.ps1 y stop.ps1 ejecutados; puerto alternativo 8001 verificado, readiness 200, SPA 200 y API desconocida 404. No se detuvieron procesos ajenos.
- Smoke HTTP: 41 lecturas satisfactorias, archivos compilados, 3 accesos/cierres por rol, datos de certificados y Open-Meteo real; sin cambios de negocio.
- Servicio Docker completo verificado en puerto alternativo 8003 con el mismo smoke: 41 lecturas y tres accesos/cierres satisfactorios. El primer intento en 8000 detectó el servidor propio ya existente; se usó 8003 sin detener procesos ajenos.
- OpenAPI real exportado a docs/openapi.json: 36 rutas con operaciones documentadas.
- Base funcional adicional voluntia_lite_functional_test en 55434 preparada, migrada y sembrada; script functional.py ofrece servidor 8002 cuando se conecte TestSprite. Pytest solo admite exactamente voluntia_lite_test.
- pip check sin incompatibilidades. Advertencia no bloqueante de Starlette: soporte futuro de TestClient cambiará de HTTPX a HTTPX2; se mantiene HTTPX solicitado y verificado.
- npm audit: crítica de Vitest resuelta actualizando a 4.1.12; alta de tar resuelta con actualización compatible. Quedan 10 moderadas en herramientas CLI (minimatch/glob/pacote y cadena); npm audit --omit=dev reporta 0. No se forzó migración mayor de Angular para silenciarlas.
- Workflow GitHub Actions preparado, sin ejecución remota atribuida. No hay remoto configurado ni PR.

## Errores detectados y corregidos
1. PowerShell/curl no pudieron descargar por credenciales TLS del entorno: descarga oficial mediante Node, dentro de .local.
2. Caché npm del usuario fuera del sandbox: caché propia .local/npm-cache.
3. Psycopg interpretaba porcentajes del DDL como parámetros: migración usa no_parameters explícito.
4. PostgreSQL no infería filtros nulos del catálogo/administración: CAST explícito y pruebas de listas/filtros.
5. Carga de panel podía omitirse al navegar durante login por bloqueo global busy: contador de operaciones permite carga inicial y mantiene botones deshabilitados.
6. stop.ps1 dependía de WMI inaccesible: valida PID, instante de creación, ejecutable y backend propio sin WMI; probado.
7. Git tenía discrepancia de propietario entre sandbox/usuario: safe.directory solo por invocación, sin configuración global.

## Evidencia disponible
Código/test versionado, .local/pytest.xml (privado), scripts reproducibles, docs/PRUEBAS.md, SQL exportado, ER Mermaid editable + PNG/PDF inspeccionados. No hay evidencias humanas inventadas.

## Control de versiones real
- main: 7ca2133 — documentación inicial.
- feat/implementacion-local: 97faf95 — API, base, funciones y pruebas; 3e8370b — Angular e integración.
- El cierre de documentación/scripts/CI se registra en un commit adicional; consultar git log para su hash sin introducir referencias circulares.
- No se creó remoto, no hubo push ni se alteraron fechas de commits.

## Límites académicos
Sin despliegue, PR remoto, ejecución GitHub Actions ni TestSprite todavía. TestSprite MCP no figura entre las herramientas disponibles.
Encuestas, entrevistas, observación, User Persona sustentados, HEART medido e informe final requieren evidencias humanas reales.
