# Pruebas y evidencias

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

## Aceptación visual pendiente
Recorrer inicio, catálogo, detalle, acceso, paneles, gestor y certificado a 360/768/1366 px. Comprobar navegación por teclado, labels, mensajes, menús y tablas con desplazamiento interno sin overflow general.
La herramienta CUA se detuvo al no poder identificar la URL actual de Chrome. No se afirma haber validado responsive visualmente ni haber tomado capturas de la aplicación.

## TestSprite
No hay herramientas MCP TestSprite expuestas en esta sesión. No ejecutado; sin reportes inventados ni instalación de servicios externos.
ProductSpec listo en docs/PRODUCTSPEC.md. La tercera base `voluntia_lite_functional_test` utiliza puerto 55434 y volumen propio, separado de la demo y de Pytest. `.local/functional.env` y `.local/demo-credentials-test.json` son privados. Pytest solo admite exactamente `voluntia_lite_test`, para evitar truncar los datos funcionales.

Preparación (en clon nuevo, después de setup):
```powershell
docker --config .local/docker compose --profile functional up -d functional-db --wait
.venv/Scripts/python.exe scripts/functional.py --prepare
.venv/Scripts/python.exe scripts/functional.py
```
En esta computadora sustituir `.venv/Scripts/python.exe` por `.local/tools/python/python.exe`. El servidor funcional escucha en http://localhost:8002 y se detiene con Ctrl+C. Preparación migra y siembra solo una base vacía; repetir el seed se rechaza. No se deja servidor escuchando hasta conectar TestSprite. No autorizar un túnel sin verificar aplicación/base de destino. Al conectar, entregar cuentas por mecanismo privado admitido y guardar resultados reales y capturas anonimizadas.

## Pruebas fase 1.5
test_phase15.py añade registro, conservación de ceros, ocho dígitos ASCII, username y DNI duplicados con 202/mensaje idénticos al alta y rollback sin duplicación; contraseñas/roles/consentimiento, límite de intentos y habilitación por entorno; organización pendiente; habilidades válidas/distintas/existentes y máximo cinco; perfil y plazo con reloj UTC controlado; dos cambios de nombre concurrentes; legado incompleto; aceptación de privacidad nunca inferida por administrador; propiedad/suspensión/estado/fecha para ficha, DNI y certificados; historial agregado; URLs adversariales; fechas en API y PostgreSQL; migración aditiva en esquema transaccional de _test.
No imprimir DNI, cuerpos sensibles o claves en reportes; valores de identidad de tests se generan como fixtures sintéticos, sin datos reales ni parámetros identificables en nombres de casos.
phase15.spec.ts comprueba orden inmediato de fecha/hora, botón bloqueado, igualdad rechazada, registro/contraseñas/selección máxima, URL segura, referrer y fallback por error de imagen, limpieza de datos sensibles al cerrar. La prueba jsdom comprueba el atributo HTML `referrerpolicy`, porque esa implementación no expone la propiedad DOM equivalente.
Las 16 regresiones originales se adaptaron al perfil completo y al nuevo plazo; no se eliminó el flujo de cupos, asistencia ni certificados. La edición de nombre de la regresión prepara una cuenta ficticia con antigüedad de perfil >60 días; las pruebas nuevas usan monkeypatch sobre now_utc, sin alterar el reloj del sistema.
Resultados observados hasta ahora: 62 backend y 9 Angular aprobadas. La revisión visual se registra separadamente en PROGRESO.md; tests DOM y compilación no prueban diseño responsive real. TestSprite expresamente no ejecutado en esta fase.

Smoke real de fase: scripts/smoke_phase15.py apunta exclusivamente a localhost:8002 y realiza 36 comprobaciones; crea fixtures nuevos solo en la base funcional (sin borrados), muestra contadores y no imprime DNI ni credenciales. El primer recorrido detectó login inmediato antes del commit; conexión FastAPI usa scope=function para confirmar antes de responder, y el recorrido corregido pasó. Debe iniciarse con scripts/functional.py sobre su configuración local explícita. No apuntarlo a la demo.
