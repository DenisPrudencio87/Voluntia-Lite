# Progreso

## Fase 4 — despliegue funcional y validación HTTP completada
- Recursos nuevos gratuitos creados por el usuario: Supabase `mushnozhjegogcijtsrk` y servicio Docker https://voluntia-lite.onrender.com. El primer despliegue Render falló por falta de variables privadas, según comunicación del usuario. No se modificaron recursos de Voluntia original.
- Ejecutado `scripts/provision_remote.py provision --project-ref mushnozhjegogcijtsrk` contra Session pooler 5432 con TLS. Destino nuevo comprobado sin tablas públicas ni roles propios antes de aprovisionar; Alembic aplicado explícitamente hasta 0002. Consulta independiente posterior confirmó diez tablas de negocio y tres funciones SQL.
- Roles PostgreSQL independientes `vl_migrator` y `vl_runtime`, con contraseñas nuevas. Runtime sin CREATE de esquema ni privilegios de superusuario/creación de bases o roles. Acceso SELECT/INSERT/UPDATE/DELETE de anon/authenticated a tablas públicas: cero. Credenciales de migración y administración fuera del archivo destinado a Render.
- Fixtures remotos sintéticos: un administrador, dos organizaciones con sus responsables (una pendiente), dos voluntarios, dos actividades futuras publicadas, borrador, actividad histórica preparada para asistencia y actividad finalizada con certificado; una inscripción pendiente. No se eludió el seed local ni se ejecutó Pytest contra Supabase.
- `.local/deploy/render.env` generado con las nueve variables requeridas y origen HTTPS real, registro público deshabilitado y clima habilitado. `.local/deploy/credentials.json` conserva los accesos privados, con claves independientes de local. Exclusión de Git confirmada. El usuario confirmó importación en Render y redeploy.
- URL pública https://voluntia-lite.onrender.com funcional. Health y readiness HTTP 200, revisión 0002 y diez tablas. `scripts/smoke_remote.py` completó 30 comprobaciones registradas: tres logins/roles, acceso permitido y denegado, inscripciones y certificado privado/público, cookies Secure/HttpOnly/SameSite Strict, CSRF ausente/origen ajeno rechazados, registro deshabilitado y Open-Meteo disponible con datos reales. Sin mutaciones de negocio ni Pytest remoto. Evidencia privada en `.local/deploy/remote-checks.json`.
- Comprobación visual completada tras autorización explícita de Playwright/Chrome aislado, limitada al origen publicado y sin sesiones personales. Inicio con tres imágenes y catálogo con dos imágenes cargadas, dos oportunidades visibles. Capturas revisadas en `docs/evidencias/fase4/inicio.png` y `catalogo.png`. El primer observador capturó carga incompleta y esperó un h1 inexistente en catálogo (usa h2); corregidas las esperas, sin cambiar aplicación. Captura inicial conservada en privado. No se repitió la auditoría general ni TestSprite.

## Fase 3 — GitHub público e integración continua
- Repositorio público independiente creado tras revisión focalizada sin secretos conocidos: https://github.com/DenisPrudencio87/Voluntia-Lite. Cuenta CLI DenisPrudencio87 autenticada. No se modificó Voluntia original.
- Publicadas main, feat/implementacion-local, feat/fortalecimiento-voluntarios, feat/validacion-final y feat/auditoria-independiente, con ascendencia lineal real. PR [#1](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/1), [#2](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/2), [#3](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/3) y [#4](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/4) integrados con merge commits, sin cambiar commits originales ni eliminar ramas.
- Primera CI real de main aprobada: [46801295113](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/runs/46801295113), commit dfe3de144f4a0f546c74f8ee697318872547ba7d: 62 Pytest, 11 Angular, npm ci y build production satisfactorios; PostgreSQL de testing separado y migraciones head. Los mismos casos no aumentan el total histórico.
- [PR #5](https://github.com/DenisPrudencio87/Voluntia-Lite/pull/5): CI con JWT/Fernet/HMAC efímeros y enmascarados por job, sin secretos locales ni conexión remota; disparadores hacia main y cancelación de ejecuciones superpuestas. La ejecución vigente del merge definitivo se consulta en [Actions de main](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/workflows/ci.yml?query=branch%3Amain).
- Cambio observado por npm ci: 13 alertas de desarrollo (8 moderadas, 5 altas), cero críticas y cero de producción en comprobación focalizada omit=dev. npm propone CLI 22.3.0 para las altas; se mantienen versiones, sin force ni actualización mayor. Riesgo pendiente documentado en PUBLICACION_CI.md.
- Matrices de 137 y 59 filas y resultados originales de TestSprite intactos. Configuraciones, credenciales, vídeos y carpetas privadas siguen excluidos. Sin nuevos TestSprite/Playwright ni auditoría general. Registro remoto demo deshabilitado por defecto; local/testing conservados.
- Configuración pendiente de Supabase/Render descrita en [PUBLICACION_CI.md](PUBLICACION_CI.md). No se crearon recursos remotos ni se desplegó la aplicación.

## Fase 2.5 — auditoría independiente completada
- Se conserva íntegra la matriz histórica de fase 2. Su estado Pass representa el resultado del proveedor y no garantiza todos los objetivos del plan: se auditan código y grabaciones por separado.
- Recuperadas catorce grabaciones originales (trece casos y repetición TC010), con hashes y ubicación privada. Los scripts de los tres roles contienen contraseñas que coinciden con el manifiesto de testing; la configuración global solo contiene la cuenta voluntario introducida manualmente. El suministro adicional se hizo por additionalInstruction del MCP, no por configuración manual de tres sesiones. Logs originales no conservan los argumentos completos ni respuestas HTTP individuales.
- Se detectan assertions débiles y selectores por posición; except/pass solo rodea DOMContentLoaded. TC012 sí muestra Certificado válido en vídeo, pero su script solo exige el valor del input. No confundir una omisión del script con ausencia de la acción en la grabación.
- Instancia funcional 8517 con readiness 0002/diez tablas. Fixtures a25 independientes y réplicas l25 separadas para evidencia local, añadidos sin borrar; instancia local 8000 preservada.
- Plan ampliado de 23 casos con identidad, estados posteriores, recarga y conservación en negativos. Tandas pequeñas con saldo real comprobado; inicio Free 136.5, tras dos tandas 134.5. Aprobados del proveedor se auditan también: la primera tanda presenta limitaciones de lectura de códigos HTTP y de assertions generadas, sin atribuir automáticamente un defecto a la aplicación.
- Seis tandas finalizaron: 23 códigos nuevos ejecutados, 10 Pass, 7 Failed y 6 Blocked del proveedor. Se mantienen esos resultados aunque el contraste local sea favorable. TC121–123 son repeticiones deliberadas de objetivos históricos. Sin reiterar TC013 ni crear otro proyecto. Saldo final Free 128.5: ocho créditos consumidos de un máximo de 25, sin pagos.
- Recuperadas 36 grabaciones originales en total: catorce históricas y veintidós nuevas; TC103 nuevo no devolvió código/vídeo recuperables. Índice con rutas privadas y hashes; ocho fotogramas originales seleccionados y 29 capturas locales públicas con procedencia diferenciada.
- Alerta TC114 investigada: canceló actividad29/inscripción24 y consultó inscripción16 de actividad20 aún abierta. Peticiones frescas devolvieron 404 sin DNI para la realmente cancelada y 200 para la abierta autorizada. Falso positivo por recurso equivocado, sin cambiar controles. TC117 sufrió interferencia de suspensión simultánea de otra organización; TC121 buscó imagen en un gestor que no la renderiza.
- Contraste local: 23 objetivos consolidados aprobados, con identidad/rol, respuestas HTTP, estados y recarga. Cinco fallos iniciales del observador (espera de renderizado, ruta de respuesta incompleta y ausencia de heading en error) se conservaron; tres repeticiones y dos continuaciones de estados ya alcanzados completaron la evidencia, sin reset SQL ni fingir operaciones. Exploraciones y reiteraciones de indicadores se registran como comprobaciones adicionales de los mismos objetivos.
- Indicadores: ocho valores UI/API contrastados con conteos Python independientes de filas de seis tablas funcionales. Se aclaró la etiqueta «Organizaciones habilitadas» y su regla de aprobación/responsable activo, sin alterar conteos. Once pruebas Angular existentes reiteradas y aprobadas; build production con salida nativa 0 y advertencia inicial13.56 kB conservada. Backend 62 y responsive 45 permanecen históricos, sin nueva ejecución atribuida.
- Open-Meteo disponible true y pronóstico numérico renderizado por la aplicación local. Revisión automática rechazó una consulta directa complementaria; se continuó por el entorno local autorizado, sin bypass ni traza externa inventada.
- Entregables en docs/evidencias/fase2.5: auditoría, dos matrices (59 filas de evidencia y 23 objetivos), informe del proveedor, índice por rol, código redactado y reportes. Matriz histórica de 137 filas intacta. Búsqueda de secretos ampliada a nuevos fixtures sin hallazgos conocidos. No se confirmó un defecto crítico nuevo de negocio/seguridad; continúan pendientes CI real, privacidad y dependencias de desarrollo para publicación futura.
- Cierre: servidor funcional 8517 detenido, datos y fixtures conservados; servidor local original 8000 responde readiness 200 con 0002/diez tablas. Proyecto TestSprite idéntico al anterior y túneles cerrados. Revisión de valores privados conocidos sin hallazgos en historial/árbol público. Se conservaron exclusiones adicionales de .gitignore tras rechazo automático de su limpieza; no se debilitó protección ni se solicitaron permisos innecesarios.

## Fase 2 — validación final
- Rama feat/validacion-final desde 4dfd032. Tres bases propias verificadas en 0002, diez tablas y tres funciones SQL; PostgreSQL 17.9. Sin reset ni migración al arrancar.
- Python convencional 3.13.15 comprobado mediante launcher en el contexto del usuario y venv propio. Batería completa: 62 Pytest y 11 Angular aprobadas; compilación production correcta, aviso inicial de 13.56 kB conservado.
- Instancia funcional aislada en localhost:8517, cuentas y claves exclusivas; fixtures añadidos sin borrar datos existentes.
- TestSprite autorizado explícitamente para túnel y datos sintéticos tras rechazo inicial de revisión automática. Plan original de 29 casos revisado a 13: primera tanda 11 aprobados y 2 bloqueados; repetición dirigida de TC010 tras límite de accesos aprobada. Consolidado: 12 aprobados, 0 fallidos y 1 bloqueado por viewport fijo del servicio; 14 ejecuciones para 13 casos únicos. Créditos observados: 142.5 → 136.5, seis consumidos, sin pagos.
- Responsive completado con Chrome headless y Playwright local: quince pantallas en 360×800, 768×1024 y 1440×900; 45 observaciones finales sin overflow global, imágenes rotas, controles recortados ni errores inesperados de JS/HTTP/consola. Se conserva tanda inicial y final sin contar repeticiones como casos nuevos. Tablas móviles con scroll interno. Sin observación humana atribuida.
- Seis comprobaciones de navegador aprobadas (teclado, registro vacío, nombres, cinco habilidades, fechas e imágenes). Los fallos iniciales de automatización se corrigieron ajustando texto/selectores, sincronización y ruta real del fallback; la segunda existencia de certificado exigió una espera no ambigua. No se identificó un defecto crítico nuevo de aplicación ni se relajaron controles correctos.
- Smoke HTTP real actualizado a 8517: 36 comprobaciones aprobadas, incluido registro seguido de acceso inmediato; datos añadidos exclusivamente al entorno funcional.
- Historial inicial: ocho commits/169 blobs, 17 valores privados conocidos comprobados, cero coincidencias; árbol de trabajo revisado también sin hallazgos. Auditoría npm: diez moderadas en desarrollo y cero de producción; sin parche compatible dentro de los rangos actuales, sin force. pip check sin conflictos.
- Evidencia pública: docs/evidencias/fase2 (matriz de 137 filas separada por técnica, resultados redactados, cinco capturas públicas y manifiesto de 45 originales privados). TestSprite crudo, credenciales y capturas privadas excluidos de Git. CI alineada a Python 3.13.15; no ejecutada en GitHub. ER/readiness coinciden en diez tablas y 0002.
- Arranque, parada, reinicio y readiness de la instancia funcional comprobados. Al cerrar: 8517 detenido, túneles de ejecución TestSprite cerrados y servidor local original 8000 conservado con readiness 200. PostgreSQL y todos sus datos conservados. Sintaxis de scripts PowerShell/Python correcta y preparación de fixtures repetida sin sobrescribir.

## Corrección de mensajes y presentación del frontend
- Rama fix/redaccion-y-validaciones, partiendo de fase 1.5; se conservó la edición previa del usuario en el texto del DNI del registro.
- Se retiraron etiquetas de datos ficticios y referencias académicas de los formularios, administración, aviso de privacidad y certificado. Se mantienen las explicaciones de acceso a datos, autorización, identidad/habilidades no verificadas y límites del certificado. La redacción de producto no habilita registro remoto ni sustituye la revisión de privacidad pendiente antes de publicar.
- Se corrigieron mensajes de validación que pedían DNI/consentimiento de voluntario al registrar una organización o mezclaban error de contraseña con DNI. Confirmación de contraseña del registro limitada también a 128 caracteres; terminología visible unificada como nombre de usuario.
- No se detectaron errores de compilación ni de TypeScript en tsconfig.app.json/tsconfig.spec.json; no se cambiaron opciones para ocultar diagnósticos. Compilación production correcta; persiste la advertencia conocida de 13.56 kB sobre el presupuesto orientativo inicial.
- Pruebas Angular: 11 aprobadas, incluidas dos regresiones de mensajes por tipo de cuenta. Comprobación TypeScript sin emisión para aplicación y pruebas: exit 0. Los resultados backend de la fase 1.5 son históricos; no se atribuye una nueva ejecución en este cambio de frontend.
- Verificación visual no realizada; se verifica entrega por HTTP de la compilación y se mantienen los límites de revisión de navegador ya registrados.

## Fase 1.5 — implementada y verificada con herramientas disponibles
- Rama creada desde d7b7087: feat/fortalecimiento-voluntarios, conservando todo el historial.
- Alcance expresamente ampliado: diez tablas, registro de voluntarios/organizaciones, perfiles, habilidades y URL de imágenes. AGENTS/ProductSpec/decisiones actualizados; sin despliegue ni TestSprite.
- 0002 aditiva aplicada en local y funcional. Verificación exacta de filas y valores originales en las siete tablas antes/después, sin pérdida ni reset. Readiness reconoce 0002 + diez tablas; doce habilidades cargadas.
- Perfiles de cuentas antiguas incompletos sin privacidad inferida. Procedimiento separado de fixtures conocidos preservó IDs, contraseñas, fechas y participación; nombres/descripciones profesionales, DNI sintético protegido y aceptación todavía pendiente en sesión.
- Fernet autenticado con cryptography 50.0.2 + HMAC-SHA256 para unicidad; claves independientes de JWT y entre entornos, archivos ignorados y sin impresión. Respuestas de validación no reflejan DNI/contraseñas, SQL hide_parameters y API no-store.
- Registro de voluntario atómico; roles no manipulables, contraseñas ≥12 para nuevas cuentas, DNI ASCII y username normalizado. Respuesta 202 idéntica en alta y duplicidad para evitar enumeración directa. Organización pública pendiente y bloqueo de gestión hasta aprobación.
- Perfil bloqueado transaccionalmente: cinco habilidades máximas, nombres cada 60 días UTC, timestamp solo al cambio real. Legacy completa identidad/acepta aviso antes de nuevas inscripciones; administrador no acepta por el titular.
- Ficha autorizada por inscripción propia abierta, con estadísticas calculadas, certificados transversales y DNI explícito; retirada por estados, suspensión o fecha de fin. Frontend limpia datos al cerrar/cambiar ficha y oculta DNI a los 30 s.
- URL imagen HTTPS con hosts exactos configurables, sin IP/localhost/credenciales; backend nunca consulta imagen. SVG originales locales por categoría, fallback ante error, preview, no-referrer, alt y lazy loading.
- Causa real de fechas: Angular solo comparaba al submit, sin invalidar el grupo ni bloquear Guardar. Ahora validación cruzada inmediata y min de fin; Pydantic/CHECK originales ya rechazaban fin ≤ inicio; migración comprueba restricción efectiva y datos existentes. Publicación con inicio pasado rechazada.
- Última batería Windows: **62 Pytest aprobadas** (46 escenarios nuevos y 16 regresiones adaptadas), **9 Angular aprobadas** (6 nuevas + 3 previas), build production correcto. Reloj de 60 días controlado en pruebas, sin cambiar hora del sistema. Concurrencia real para DNI, nombre/habilidades y cupos.
- Errores de prueba corregidos: jsdom no expone propiedad referrerPolicy (se comprueba atributo HTML real); al adoptar 202 uniforme se corrigieron expectativas de registro, conservando 201 para inscripción. No se atribuyen fallos de expectativas a defectos de persistencia.
- Imagen Docker fase15 construida desde lockfiles; **62 pruebas aprobadas en Linux sobre la imagen final**, incluida corrección transaccional. scripts/check.ps1 finalizó correctamente con 62 backend, 9 Angular y build production. Advertencia de bundle: 513.57 kB iniciales (~101.41 kB estimados transferidos), 13.56 kB sobre presupuesto orientativo de 500 kB; compilación exitosa.
- Smoke HTTP real en entorno funcional: 36 comprobaciones satisfactorias (registro de ambos roles, acceso inmediato, aprobación, actividad, inscripción, perfil/DNI autorizado y retirada tras rechazo, cuatro SVG). Agrega fixtures sintéticos exclusivos de testing sin borrar ni alterar datos previos. Smoke de regresión local: 45 lecturas y tres accesos/cierres satisfactorios; readiness 0002/diez tablas.
- El primer smoke real detectó una carrera entre respuesta HTTP y commit: la dependencia transaccional de FastAPI cerraba después de enviar respuesta. Se ajustó a scope=function en todas las dependencias de conexión para confirmar o fallar antes de responder. El registro seguido de login inmediato pasó después de corregirlo. TestClient no había expuesto esa carrera; se conserva smoke_phase15.py como regresión HTTP real.
- Navegador: inventario de esta fase devolvió browsers vacío y error «browser access host is unavailable». No se controló Chrome ni se verificó visualmente responsive. Prototipos HTML documentales separados de capturas; ER PNG/PDF generado e inspeccionado desde metadatos reales.
- OpenAPI exportado actualizado: 44 rutas. API/NAVEGACION/PRUEBAS/diccionario/ER y guía de claves/rectificación excepcional actualizados.
- Se encontró servidor propio iniciado por el usuario; se reinició verificando registro de PID/fecha/ejecutable en el mismo contexto de permisos. El intento sandbox se negó a detenerlo por falta de acceso; ninguna detención de proceso ajeno.
- Se mantienen avisos de identidad no verificada, consentimiento y naturaleza académica del certificado. No se han ejecutado TestSprite, despliegue, publicación ni cambios en Voluntia anterior.
- Commits reales: 6e9794f (registro/identidad/perfiles y pruebas), e026c89 (interfaz, imágenes y fechas). Documentación, CI, scripts y diagrama se cierran en commit adicional consultable en git log.
- Servidor local original restaurado con cambios finales en http://localhost:8000; servidor funcional temporal 8002 cerrado tras prueba. Bases y fixtures conservados. Para arrancar posteriormente: scripts/start.ps1; revisar misma elevación usada al detener un proceso de Windows.

Pendientes antes de fase 2: revisión manual responsive/navegación y del contenido del aviso local; comprobación humana de fichas/flujo; conectar TestSprite solo cuando se autorice la etapa; validación de usuarios y evidencias académicas reales; resolver alertas moderadas previas de CLI cuando exista actualización compatible. Registro remoto sigue deshabilitado por defecto.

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
