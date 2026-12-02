# Pruebas y evidencias

## Auditoría vigente: fase 2.5

Consultar [INFORME_AUDITORIA](evidencias/fase2.5/INFORME_AUDITORIA.md), [MATRIZ_CASOS_PRUEBA](evidencias/fase2.5/MATRIZ_CASOS_PRUEBA.csv), [MATRIZ_COBERTURA](evidencias/fase2.5/MATRIZ_COBERTURA.csv), [RESULTADOS_TESTSPRITE](evidencias/fase2.5/RESULTADOS_TESTSPRITE.md) y [EVIDENCIAS_POR_ROL](evidencias/fase2.5/EVIDENCIAS_POR_ROL.md).

Esta auditoría no sobrescribe la matriz histórica. Los Pass históricos y nuevos son resultados del proveedor, no garantías automáticas de todos los objetivos. Se revisaron assertions, excepciones, credenciales sin revelar sus valores, grabaciones y persistencia.

| Técnica | Resultado observado | Alcance |
|---|---|---|
| TestSprite fase 2.5 | 23 códigos: 10 Pass, 7 Failed, 6 Blocked | Seis tandas; ocho créditos consumidos, saldo 128.5; tres repeticiones deliberadas de objetivos históricos; sin repetir TC013 |
| Playwright local | 23 objetivos consolidados aprobados | Cinco objetivos requirieron corregir el observador o completar desde el estado ya alcanzado; primeras ejecuciones conservadas |
| Indicadores | Ocho valores UI/API coinciden con conteos independientes de filas | Base funcional propia, solo lectura; organización habilitada = aprobada y responsable activo |
| Evidencia audiovisual | 36 vídeos originales recuperados y 29 capturas locales publicadas | Procedencias diferenciadas; TC103 nuevo sin código/vídeo recuperables |
| Regresión de etiqueta | Once pruebas Angular existentes aprobadas; build exit0 | No se cuentan como once casos únicos nuevos; backend y responsive previos permanecen históricos |

La matriz nueva tiene 59 filas de evidencia: trece casos históricos auditados, 23 TestSprite y 23 contrastes locales. La cobertura tiene 23 filas de objetivo; repetir mediante otra herramienta no añade una funcionalidad distinta. Resultados físicos y seguimientos se detallan en `evidencias/fase2.5/reportes/resumen.json`.

Las operaciones mutantes se ejecutan en interfaz; SQL solo prepara fixtures aditivos o lee datos de contraste. Las negativas verifican rechazo y conservación; las sesiones locales exigen `auth/me`, username, rol y activo. No se restauraron fixtures mediante SQL para obtener aprobados. Solo se usó localhost:8517/base funcional, manteniendo 8000 separado. La preparación final `--local-final` evita los fixtures que el proveedor seleccionó incorrectamente por texto.

La alerta de DNI posterior a cancelación se resolvió correlacionando IDs: el proveedor consultaba otra inscripción aún abierta. La cancelada denegó404 sin DNI. Los Failed/Blocked restantes incluyen límites del servicio, assertions incorrectas, falta de verificación y concurrencia entre pruebas; no se ocultan. Clima exitoso exige disponible true: el fallback no cuenta.

## Entornos
Local: voluntia_lite, puerto 55432. Test: voluntia_lite_test, puerto 55433, volumen temporal.
Pytest rechaza APP_ENV distinto de test, hosts remotos y bases sin sufijo _test antes de truncar.
Datos ficticios. No se reutilizan resultados de Voluntia anterior.

## Casos automatizados
|Caso / archivo test_rules.py|Entrada|Esperado|
|---|---|---|
|auth_csrf_roles_suspension|Sin sesión, sin CSRF, voluntario en admin, origen ajeno, suspensión con sesión previa|401/403; cookie HttpOnly; cuenta suspendida bloqueada|
|login_wrong_password_rate_limit|10 contraseñas incorrectas y un intento adicional|401 y luego 429|
|duplicate_cancel_persistence|Inscripción repetida, cancelación, nueva solicitud|201/409/200/409; estado persiste desde conexión independiente|
|foreign_resources_and_overposting|IDs ajenos; rol arbitrario en creación; autosuspensión|404,422,409|
|last_seat_concurrent|Dos conexiones, barrera de inicio, dos solicitudes y un cupo|Una aceptación, un conflicto, cero cupos|
|attendance_finish_certificates|Aceptada, asistencia antes/después del fin, finalizar, repetir certificado|Bloqueos temporales; una asistencia y un certificado; verificación sin nombres|
|cancel_activity_and_org_suspension|Cancelar publicada futura; suspender organización|Inscripciones canceladas, cupo liberado, catálogo oculto, operación bloqueada|
|weather_provider (4 escenarios)|HTTPX simulado válido, timeout, JSON inválido, 503|Disponible solo para válido; resto continúa|
|readiness_and_schema|Readiness y catálogo PostgreSQL|200; diez tablas de negocio en fase 1.5|
|admin_provisioning_and_filters|Crear voluntario/organización; repetir username; filtrar|201; organización pendiente; 409 sin huérfanos|
|draft_publish_immutable_and_profile|Crear/editar/publicar; intentar editar publicada; editar perfil|201/200/409; perfil persiste|
|inactive_owner_hidden_and_no_seat|Cupo ocupado; responsable suspendido|409 sin cupo; catálogo y detalle ocultos|
|absent_no_certificate_and_pending_rejected|Ausente, finalizar con otra solicitud pendiente|Pendiente rechazada; certificado denegado|

Angular: security.spec.ts comprueba cabecera CSRF y rutas relativas, guard por rol y formulario vacío sin solicitud.
Resultados obtenidos y correcciones se registran en PROGRESO.md al finalizar cada ejecución.

## Aceptación visual: registro histórico anterior a fase 2
Recorrer inicio, catálogo, detalle, acceso, paneles, gestor y certificado a 360/768/1366 px. Comprobar navegación por teclado, labels, mensajes, menús y tablas con desplazamiento interno sin overflow general.
La herramienta CUA se detuvo al no poder identificar la URL actual de Chrome. No se afirma haber validado responsive visualmente ni haber tomado capturas de la aplicación.

## TestSprite: preparación histórica anterior a fase 2
No hay herramientas MCP TestSprite expuestas en esta sesión. No ejecutado; sin reportes inventados ni instalación de servicios externos.
ProductSpec listo en docs/PRODUCTSPEC.md. La tercera base `voluntia_lite_functional_test` utiliza puerto 55434 y volumen propio, separado de la demo y de Pytest. `.local/functional.env` y `.local/demo-credentials-test.json` son privados. Pytest solo admite exactamente `voluntia_lite_test`, para evitar truncar los datos funcionales.

Preparación (en clon nuevo, después de setup):
```powershell
docker --config .local/docker compose --profile functional up -d functional-db --wait
.venv/Scripts/python.exe scripts/functional.py --prepare
.venv/Scripts/python.exe scripts/functional.py
```
En la fase inicial se usó el runtime portátil y el puerto 8002. En fase 2 se usa `.venv/Scripts/python.exe` con Python 3.13.15; el servidor funcional escucha por defecto en http://localhost:8517 y se detiene con Ctrl+C. Preparación migra y siembra solo una base vacía; repetir el seed se rechaza. No se deja servidor escuchando hasta conectar TestSprite. No autorizar un túnel sin verificar aplicación/base de destino. Al conectar, entregar cuentas por mecanismo privado admitido y guardar resultados reales y capturas anonimizadas.

## Pruebas fase 1.5
test_phase15.py añade registro, conservación de ceros, ocho dígitos ASCII, username y DNI duplicados con 202/mensaje idénticos al alta y rollback sin duplicación; contraseñas/roles/consentimiento, límite de intentos y habilitación por entorno; organización pendiente; habilidades válidas/distintas/existentes y máximo cinco; perfil y plazo con reloj UTC controlado; dos cambios de nombre concurrentes; legado incompleto; aceptación de privacidad nunca inferida por administrador; propiedad/suspensión/estado/fecha para ficha, DNI y certificados; historial agregado; URLs adversariales; fechas en API y PostgreSQL; migración aditiva en esquema transaccional de _test.
No imprimir DNI, cuerpos sensibles o claves en reportes; valores de identidad de tests se generan como fixtures sintéticos, sin datos reales ni parámetros identificables en nombres de casos.
phase15.spec.ts comprueba orden inmediato de fecha/hora, botón bloqueado, igualdad rechazada, registro/contraseñas/selección máxima, URL segura, referrer y fallback por error de imagen, limpieza de datos sensibles al cerrar. La prueba jsdom comprueba el atributo HTML `referrerpolicy`, porque esa implementación no expone la propiedad DOM equivalente.
Las 16 regresiones originales se adaptaron al perfil completo y al nuevo plazo; no se eliminó el flujo de cupos, asistencia ni certificados. La edición de nombre de la regresión prepara una cuenta ficticia con antigüedad de perfil >60 días; las pruebas nuevas usan monkeypatch sobre now_utc, sin alterar el reloj del sistema.
Resultados observados hasta ahora: 62 backend y 9 Angular aprobadas. La revisión visual se registra separadamente en PROGRESO.md; tests DOM y compilación no prueban diseño responsive real. TestSprite expresamente no ejecutado en esta fase.

Smoke real de fase: scripts/smoke_phase15.py apunta exclusivamente a localhost:8517 (8002 en la ejecución histórica) y realiza 36 comprobaciones; crea fixtures nuevos solo en la base funcional (sin borrados), muestra contadores y no imprime DNI ni credenciales. El primer recorrido detectó login inmediato antes del commit; conexión FastAPI usa scope=function para confirmar antes de responder, y el recorrido corregido pasó. Debe iniciarse con scripts/functional.py sobre su configuración local explícita. No apuntarlo a la demo.


## Fase 2: resultados vigentes

La evidencia actual reemplaza los pendientes históricos de navegador y TestSprite descritos arriba. Ver [informe de cierre](evidencias/fase2/INFORME.md), [matriz completa](evidencias/fase2/MATRIZ.csv), [plan revisado](evidencias/fase2/PLAN_TESTSPRITE.md) y [seguridad](evidencias/fase2/SEGURIDAD.md).

La matriz registra código, módulo, objetivo, precondiciones, entradas sintéticas, pasos, esperado, obtenido, estado, herramienta, evidencia, defecto, corrección y resultado posterior. Los originales con credenciales o enlaces privados permanecen ignorados en `.local` y `testsprite_tests`.

| Técnica | Resultado observado | Evidencia pública |
|---|---|---|
| Integración backend y PostgreSQL | 62 aprobadas; casos únicos, sin duplicación Windows/Linux | [pytest.json](evidencias/fase2/pytest.json) |
| Unitaria/DOM Angular | 11 aprobadas; no equivalen a prueba visual | [angular.json](evidencias/fase2/angular.json) |
| Navegador responsive | 15 pantallas × 3 tamaños, 45 observaciones | [responsive.json](evidencias/fase2/responsive.json) |
| Navegador: teclado y formularios | 6 comprobaciones aprobadas | [browser-checks.json](evidencias/fase2/browser-checks.json) |
| TestSprite | 13 casos únicos: 12 aprobados, 0 fallidos y 1 bloqueado; 14 ejecuciones incluyendo repetición dirigida | [testsprite.json](evidencias/fase2/testsprite.json) |
| Smoke HTTP real | 36 comprobaciones aprobadas; no se suman como casos unitarios/backend nuevos | `.local/smoke-phase15.json` privado |
| Compilación y compatibilidad | Production correcta, Python 3.13.15 y pip check sin conflictos | `.local/check-phase2.log` privado |

Responsive: 360×800, 768×1024, 1440×900. Inicio, catálogo, detalle, acceso, registro voluntario, registro organización, verificación pública, panel voluntario, perfil, certificado, panel organización, nueva actividad, inscripciones, ficha de postulante y administración. Se permiten tablas con desplazamiento interno; se comprueban overflow global, controles recortados, imágenes, errores JS/HTTP/consola. El 401 de auth/me anónimo es esperado, no un defecto. Capturas automatizadas y revisión visual de muestras por el asistente, sin atribuir observación humana.

TestSprite: primera tanda 11 aprobados y 2 bloqueados. TC010 bloqueado por diez accesos/IP/minuto; repetición aislada tras la ventana aprobada sin cambiar protección. TC013 bloqueado porque el navegador remoto mantiene 1280×720; sus tres tamaños sí se comprobaron con Playwright local. Consumo observado: 142.5 → 136.5, seis créditos del plan Free, sin pagos.

Los fallos iniciales del script local fueron selectores/textos incorrectos, una espera de actualización DOM y una ruta de fallback supuesta; se corrigió la automatización y se conservan sus resultados iniciales. La nueva existencia de dos certificados exigió seleccionar el primero al esperar visibilidad, sin eliminar certificados. No se identificó un nuevo defecto crítico de aplicación en esta fase.
