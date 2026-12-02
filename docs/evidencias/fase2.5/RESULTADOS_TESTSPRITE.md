# Resultados TestSprite: ampliación y auditoría

## 1️⃣ Document Metadata

Voluntia-Lite, fase 2.5, instancia exclusiva localhost:8517 y proyecto MCP existente. Cuentas de testing suministradas por additionalInstruction, sin claves de infraestructura. Matriz histórica conservada íntegra.

## 2️⃣ Requirement Validation Summary

| Caso | Rol | Resultado bruto proveedor | Valoración de evidencia |
|---|---|---|---|
| TC101 | administrador | PASSED | Pass con assertion genérica de URL; identidad en exploración, contraste local exige JSON y recarga. |
| TC102 | organizacion | BLOCKED | Verificación inicial de identidad/panel; recarga y segunda identidad no completadas por el proveedor. |
| TC103 | voluntario | FAILED | Timeout/fallo del servicio sin script ni grabación recuperables; contraste local independiente. |
| TC104 | anonimo | BLOCKED | Rechazo visible y ausencia de sesión; proveedor no confirmó código HTTP. |
| TC105 | voluntario | FAILED | Assertion errónea espera 403 en URL; rechazo por rol visible, sin códigos HTTP confirmados por servicio. |
| TC106 | nuevo | BLOCKED | Registro y login observados; códigos HTTP no confirmados por servicio. |
| TC107 | voluntario | BLOCKED | Duplicado rechazado y fila pendiente visible; proveedor no verificó id/código HTTP. |
| TC108 | voluntario | FAILED | Cancelación persistente y reinscripción rechazada observadas; falta comparar id/código HTTP. |
| TC109 | voluntario | PASSED | Pass con assertion genérica de URL; no garantiza comparación completa de certificados propios. |
| TC110 | organizacion | PASSED | Pass cuyo código exige botón de revelación visible, sin exigir toda la revelación/limpieza. |
| TC111 | organizacion | PASSED | Assertion concreta de 404 en Swagger; no basta para todos los estados e identidad del plan. |
| TC112 | organizacion | BLOCKED | Rechazo visible; códigos y conservación mediante propietario no verificados por servicio. |
| TC113 | organizacion | BLOCKED | GET ajeno rechazado; PUT no enviado y estado del propietario no contrastado por servicio. |
| TC114 | organizacion | FAILED | Falso positivo por mezclar actividad cancelada 29/inscripción24 con consulta de inscripción16 aún abierta; control fresco 404 correcto. |
| TC115 | administrador | PASSED | Assertions concretas rol voluntario/Activo; privacidad y resto de garantías requieren contraste local. |
| TC116 | administrador | PASSED | Acciones de suspensión/reactivación observadas; assertion final solo URL de panel. |
| TC117 | administrador | FAILED | Otra prueba suspendía otra organización simultáneamente; comparación global produce interferencia. |
| TC118 | administrador | PASSED | Pass con assertion de URL no nula; no garantiza ambas transiciones persistentes. |
| TC119 | administrador | FAILED | Compara incorrectamente habilitadas con total de organizaciones; regla real aprobada+responsable activo. Etiqueta aclarada y contraste local correcto. |
| TC120 | anonimo | PASSED | Enlace Open-Meteo comprobado; consumo exitoso se contrasta localmente con disponible true y valores numéricos. |
| TC121 | organizacion | FAILED | Actividad publicada persiste; proveedor buscó imagen en gestor que no la renderiza, en lugar de GET/detalle. |
| TC122 | organizacion | PASSED | Assertion concreta de aceptada; decremento exacto y persistencia se contrastan localmente. |
| TC123 | organizacion | PASSED | Pass con assertion genérica de URL; ciclo completo y verificación enviada requieren contraste local. |

El resultado bruto y la suficiencia de la prueba son columnas distintas. Los Pass no se convierten automáticamente en cobertura integral; sus assertions reales están en reportes/resultados-testsprite.json y scripts-redactados/nuevos.

## 3️⃣ Coverage & Matching Metrics

Histórico: 13 códigos únicos, 14 ejecuciones, 12 Pass consolidados y un bloqueado. Ampliación: 23 códigos ejecutados en seis tandas; distribución bruta {'PASSED': 10, 'BLOCKED': 6, 'FAILED': 7}. TC121–123 son tres repeticiones deliberadas de objetivos históricos. No se repitió TC013.

Contraste local por los mismos objetivos: {'Aprobado': 23}, 23 códigos. No se suma otra funcionalidad por repetir un código mediante otra técnica. Grabaciones originales recuperadas: 36, entre histórico y ampliación. Matriz nueva: 59 filas de evidencia; histórico de 137 filas intacto: True.

Créditos Free observados: inicio 136.5, final 128.5, consumidos 8, límite autorizado 25. Sin pagos ni cambios de plan.

## 4️⃣ Key Gaps / Risks

El servicio limita el detalle de ciertas respuestas HTTP y genera scripts menos rigurosos que la exploración grabada. Hay selectores por posición, assertions de URL no vacía, un falso positivo por recurso equivocado y una interferencia entre pruebas administrativas. Se conservan los estados Failed/Blocked del proveedor; el contraste local muestra qué exige y obtiene realmente cada objetivo.

Los vídeos completos y archivos con credenciales permanecen privados en .local/fase25. Las capturas públicas identifican su origen. TC103 no proporcionó código/grabación recuperables en su ejecución fallida; no se inventa su detalle. El portal puede ser View only; las ejecuciones se solicitaron mediante el MCP existente.

Open-Meteo se comprobó por la aplicación local elegible; fallback no cuenta como éxito. La consulta directa complementaria al proveedor fue rechazada por revisión automática y no se ejecutó. No se eliminó CSRF, rate limit, permisos ni estados para obtener aprobados.
