# TestSprite: informe redactado

## 1️⃣ Document Metadata

Proyecto Voluntia-Lite, rama feat/validacion-final. Fecha del primer reporte original del proveedor: 2026-12-01. Instancia funcional exclusiva localhost:8517. Plan revisado de trece casos; datos sintéticos autorizados. Originales privados en `.local/testsprite-run1` y `testsprite_tests`.

## 2️⃣ Requirement Validation Summary

| Caso | Requisito | Primera tanda | Consolidado | Análisis |
|---|---|---|---|---|
| TC001 | Acceso de los tres roles y navegación | Aprobado | Aprobado | Ninguno observado |
| TC002 | Registro válido de voluntario | Aprobado | Aprobado | Ninguno observado |
| TC003 | Validación de registro | Aprobado | Aprobado | Ninguno observado |
| TC004 | Registro de organización pendiente | Aprobado | Aprobado | Ninguno observado |
| TC005 | Aprobación por administrador | Aprobado | Aprobado | Ninguno observado |
| TC006 | Crear actividad con imagen, validar fechas y publicar | Aprobado | Aprobado | Ninguno observado |
| TC007 | Filtros e imágenes del catálogo | Aprobado | Aprobado | Ninguno observado |
| TC008 | Perfil, cinco habilidades y plazo de nombres | Aprobado | Aprobado | Ninguno observado |
| TC009 | Nueva inscripción | Aprobado | Aprobado | Ninguno observado |
| TC010 | Ficha de postulante y experiencia transversal | Bloqueado | Aprobado | Límite de accesos por IP: bloqueo de orquestación; aplicación conserva protección |
| TC011 | Aceptar solicitud pendiente | Aprobado | Aprobado | Ninguno observado |
| TC012 | Asistencia, finalización, emisión y verificación | Aprobado | Aprobado | Ninguno observado |
| TC013 | Responsive de formularios y paneles | Bloqueado | Bloqueado | Viewport fijo 1280×720 del servicio; responsive resuelto separadamente con Chrome local |

## 3️⃣ Coverage & Matching Metrics

Primera tanda: 13 ejecuciones, 11 aprobadas y 2 bloqueadas. Repetición dirigida: TC010 aprobado. Total físico: 14 ejecuciones (12 aprobadas y 2 bloqueadas), correspondientes a **13 casos únicos**. Consolidado: **12 aprobados, 0 fallidos, 1 bloqueado (92.31% aprobado)**. No se cuenta dos veces TC010 como cobertura nueva.

Saldo Free observado: 142.5 antes y 136.5 al terminar; seis créditos consumidos, sin pagos ni cambios de plan. El consumo se registra globalmente, sin atribuir un coste por caso no informado por el servicio.

## 4️⃣ Key Gaps / Risks

TC010 se bloqueó inicialmente por el límite de diez accesos/IP/minuto. Se esperó y se repitió de forma aislada, sin cambiar la protección: aprobado. TC013 permanece bloqueado porque el navegador del servicio mantuvo 1280×720; no pudo evaluar los tres tamaños requeridos. Esa revisión se completó mediante 45 observaciones con Playwright/Chrome local, registradas por separado.

Los aprobados son resultados del servicio y sus recorridos generados; no se atribuye validación humana ni cobertura exhaustiva. Los reportes originales y el código generado pueden incluir contraseñas exclusivas de testing y enlaces de sesión; permanecen ignorados. Este informe omite esas credenciales, códigos y URLs privadas. No se identificó un defecto crítico nuevo de aplicación en esta fase.
