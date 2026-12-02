# Auditoría independiente de la validación

Esta fase contrasta archivos originales, assertions, grabaciones y estados posteriores. El histórico de fase 2 se conserva íntegro: sus doce Pass consolidados son resultados del proveedor y no una garantía de cobertura completa. Los resultados nuevos se detallan en `RESULTADOS_TESTSPRITE.md`, las dos matrices y los JSON de `reportes/`.

## Cierre observado

| Técnica / resultado | Observación |
|---|---|
| TestSprite nuevo | 23 códigos ejecutados: 10 Pass, 7 Failed y 6 Blocked del proveedor. Sin reintentos de esos códigos en TestSprite. TC121–123 repiten deliberadamente objetivos históricos con requisitos más rigurosos. |
| Auditoría de los Pass | No se considera demostrado todo el contrato por un Pass; código, vídeo, identidad y persistencia se valoran por separado. |
| Contraste local | 23 objetivos consolidados aprobados. Primera tanda local: 23 objetivos, cinco fallos del observador. Tres repeticiones de lectura/negativo y dos continuaciones justificadas completaron esos cinco objetivos sin reset. |
| Otras comprobaciones locales | Dos exploraciones iniciales (clima y diagnóstico de retirada de acceso) y una reiteración del indicador tras aclarar su etiqueta; no se suman como funcionalidades distintas. |
| Créditos | 136.5 → 128.5: ocho consumidos de un máximo autorizado de 25, sin pagos. |
| Grabaciones | 36 originales recuperados: 14 históricos y 22 nuevos; TC103 nuevo no devolvió vídeo ni script recuperables. |
| Matrices | 59 filas nuevas de evidencia: 13 históricas auditadas, 23 TestSprite y 23 contrastes locales. Las 137 filas históricas permanecen intactas. |
| Angular | Las once pruebas existentes se reiteraron y aprobaron por el ajuste textual del indicador; build production con código de salida nativo 0. No son once casos nuevos. |

Los Failed/Blocked del proveedor no se ocultan ni se transforman en Pass por tener un contraste local favorable. Los resultados locales conservan `initialStatus`, `initialError`, evidencia inicial y seguimiento cuando hubo corrección del observador.

## Credenciales, autenticación y alcance recuperado

La configuración global original contiene `loginUser: voluntario`, correspondiente a la entrada manual del usuario. Las cuentas adicionales `ts_admin`, `ts_organizacion` y `ts_voluntario` se suministraron mediante el parámetro **additionalInstruction del cliente MCP**, cargado del manifiesto exclusivo de testing y enviado bajo la autorización explícita de túnel y datos sintéticos. No se enviaron claves JWT, claves DNI ni cadenas SQL.

La conversación conserva esa invocación; los logs originales no conservan los argumentos completos ni respuestas HTTP individuales. La comprobación estática encuentra que las contraseñas literales de los scripts coinciden con sus cuentas en el manifiesto privado. TC001 rellena las tres cuentas por el formulario; las grabaciones muestran los tres paneles reales. Eso acredita actividad autenticada, pero el script no comprueba identidad mediante `auth/me`. Las comprobaciones locales ampliadas verifican esa identidad y rol de forma explícita y reproducible.

Se recuperaron las catorce grabaciones históricas: trece casos y repetición de TC010. Se guardan íntegras en `.local/fase25/provider-original`; el índice público contiene rutas y hashes, sin enlaces firmados. El portal exige autenticación; los enlaces de visualización apuntan a vídeos descargables, no a páginas HTML. No fue necesario crear un proyecto ni pedir otras credenciales manuales. Véase [evidencia por rol](EVIDENCIAS_POR_ROL.md).

## Rigor de los trece casos originales

| Caso | Lo que sí sustenta la evidencia | Deficiencia de la comprobación |
|---|---|---|
| TC001 | Tres credenciales de testing, navegación de roles y tres paneles en vídeo | Assertion final solo exige enlace Iniciar sesión tras salir; no identidad/rol por sesión |
| TC002 | Envío del registro y redirección | Alerta/redirección no demuestra alta nueva ni login; 202 también es válido para duplicidad |
| TC003 | Permanencia en registro | No demuestra cada error, ausencia de envío ni conservación |
| TC004 | Registro y acceso a panel vacío de organización | No exige estado pendiente ni bloqueo de gestión |
| TC005 | Cambio visible de Red Comunitaria del Centro a aprobada, otras filas pendientes | Es una comprobación concreta del objetivo central, pero depende de posiciones y no prueba persistencia por recarga |
| TC006 | Vídeo muestra nueva actividad publicada | Cancelar actividad también existe en borrador; no exige estado, cronología ni imagen |
| TC007 | Detalle y enlace de Open-Meteo | Comprobación concreta de presentación; no cubre todos los filtros ni captura el consumo HTTP del proveedor |
| TC008 | Descripción esperada en el campo | Sin recarga, cinco habilidades ni bloqueo de nombre |
| TC009 | Estado pendiente en una celda | Fila por posición, sin identidad de actividad, id ni unicidad persistente |
| TC010 | Repetición muestra ficha y certificados, incluido transversal | Termina con `current_url is not None`; no exige contenido de ficha/experiencia |
| TC011 | Acción de aceptación y vídeo con cupos actualizados | Celda genérica `/5` visible no exige aceptada ni 5→4 |
| TC012 | Grabación muestra Certificado válido | Código solo comprueba input; omite envío y resultado público. Diferencia entre exploración registrada y script reproducible |
| TC013 | Bloqueo de viewport reconocido | No valida los tres tamaños; no se repite en esta fase |

TC005 y TC007 contienen assertions concretas de su objetivo central; otras acciones también están corroboradas por vídeo. **Ningún script original demuestra por sí solo todos los objetivos compuestos y la persistencia ahora exigida.** Esto no significa que todas sus acciones fallaran ni que sus vídeos carezcan de valor. La [auditoría estática](auditoria-originales.json) incluye líneas, hashes, assertions y límites de cada caso. Los tuples que contienen `await expect(...)` sí ejecutan la assertion; no se consideran un error por su sintaxis. El único `except Exception: pass` encontrado rodea la espera DOMContentLoaded, sin evidencia estática de ignorar fallos de negocio.

## Defectos de evidencia y orquestación

- Assertions de URL no vacía o existencia de botón se usaron para objetivos que exigen identidad o cambio de estado. El estado Pass se conserva, pero la nueva matriz marca su alcance no verificable cuando no hay prueba suficiente.
- El navegador remoto no siempre permite ver códigos HTTP o datos JSON internos. Algunas negativas fueron bloqueadas o fallidas por no confirmar el código, aunque mostraban rechazo en pantalla. El contraste local comprueba códigos reales con las cookies de la misma sesión.
- **TC114: falso positivo de exposición de DNI por recurso equivocado.** La prueba canceló la actividad 29/inscripción 24, pero consultó la inscripción 16 de la actividad 20, que seguía abierta. Peticiones nuevas confirmaron 404 sin DNI para la cancelada y 200 autorizado para la abierta. [Correlación y respuestas](reportes/TC114-recursos.json). No se relajó ni cambió el control de autorización.
- TC117 compara otras organizaciones mientras TC118 cambia una de ellas en paralelo. Su resultado fallido se conserva como interferencia de pruebas; no demuestra que Rechazar alterara otra organización. Las comprobaciones locales se ejecutan secuencialmente.
- TC121 buscó la imagen en la ficha gestora publicada, que no renderiza esa imagen. Debe verificar persistencia mediante GET y presentación en catálogo/detalle. No se interpreta la ausencia de un elemento allí como pérdida del dato.
- TC119 comparó nueve organizaciones habilitadas con dieciocho registros totales sin aplicar la regla de aprobación y responsable activo. El conteo es correcto; había una ambigüedad de presentación. Se cambió la etiqueta a **Organizaciones habilitadas** y se añadió una explicación visible, sin cambiar SQL, reglas ni resultados del conteo. El contraste local coteja UI, JSON y listas filtradas según esa regla, antes y después de recargar. Además, los ocho indicadores se compararon con conteos Python independientes de filas mínimas de seis tablas de la base funcional, sin usar las funciones de agregación de la aplicación: [conteos independientes](reportes/indicadores-independientes.json).
- La selección ambigua del proveedor alcanzó fixtures locales preparados inicialmente. Se conservan esos estados y resultados; no se restauran mediante SQL. Para el contraste final se añade una colección nueva `e25`, con nombres distintos y navegación por ID exacto, después de terminar las mutaciones de TestSprite.

No se usan actualizaciones SQL para fingir acciones de la interfaz. SQL se limita a la preparación aditiva explícita de fixtures y lecturas de contraste. Los cambios evaluados de registro, suspensión, rechazo, cancelación, asistencia y emisión se realizan por la interfaz. La prueba negativa de edición ajena incluye una petición PUT con CSRF válido desde la sesión de navegador para exigir rechazo y conservación.

## Resultados, matrices y límites

Las tablas numéricas finales se generan en [resumen](reportes/resumen.json), [cobertura](MATRIZ_COBERTURA.csv) y [casos](MATRIZ_CASOS_PRUEBA.csv). Cada fila nueva distingue esperado, obtenido específico, persistencia, resultado bruto del proveedor, valoración de auditoría y evidencia. Los contrastes locales reutilizan los mismos códigos de objetivo: no se suman como funcionalidades adicionales. TC121–123 son repeticiones deliberadas de publicación, aceptación y ciclo de certificado, no módulos nuevos.

Las 62 Pytest, 45 observaciones responsive y seis comprobaciones de la fase 2 son **históricas**; no se atribuye una nueva ejecución de esas baterías en esta auditoría. No se repite TC013 en TestSprite. No se fabrican entrevistas, encuestas, observaciones humanas ni cumplimiento legal.

La excepción es la reiteración de las once pruebas Angular existentes y la compilación tras aclarar la etiqueta; son regresión del ajuste textual y no amplían el número de casos únicos. Se mantiene la advertencia orientativa inicial de 13.56 kB sobre el presupuesto, con compilación exitosa.

El resumen JSON también cuenta las ejecuciones físicas locales: 23 iniciales, cinco seguimientos de objetivos fallidos, dos exploraciones previas y tres reiteraciones de indicadores (etiqueta, conteo independiente y aclaración de su anotación). Son 33 comprobaciones para los mismos 23 objetivos, sin contabilizarlas como 33 funcionalidades. Se conservan los archivos de cada corrida.

Open-Meteo se verifica mediante el endpoint local elegible y el pronóstico real renderizado, exigiendo `disponible: true` y datos numéricos. El fallback nunca se considera consumo exitoso. Una consulta directa complementaria al proveedor fue rechazada por la revisión automática por exceder su interpretación del entorno autorizado; se continuó por la aplicación local permitida. No se dispone de una traza HTTP interna original de FastAPI hacia el proveedor ni se afirma haberla recuperado.

## Consulta y reproducción

Inicio: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Environment functional`. Destino exclusivo: http://localhost:8517. Las credenciales están en archivos privados y no se incluyen en documentos públicos.

Preparación aditiva: `scripts/prepare_audit25.py`; las variantes locales generan colecciones independientes. `scripts/audit25_local.mjs` permite seleccionar códigos y conserva resultados/capturas bajo `.local/fase25`. Los fixtures que ya cambiaron de estado no deben volver a sembrarse ni restaurarse para obtener un Pass artificial. Para repetir mutaciones se requiere otra colección de testing con identificadores exclusivos.

El [índice por rol](EVIDENCIAS_POR_ROL.md) permite consultar capturas, grabaciones y código redactado. Se mantiene la aplicación local 8000 separada. No se publica en GitHub ni se despliega. La preparación de una fase 3 debe considerar los límites de TestSprite, CI real todavía pendiente, privacidad y alertas de desarrollo ya documentadas; una auditoría de pruebas no sustituye esos pasos.

Al terminar se detuvo únicamente el servidor funcional 8517 y se conservaron las bases y los fixtures. El proceso local original 8000 respondió readiness 200, revisión 0002/diez tablas. Los seis túneles de ejecución se cerraron y se comprobó que el identificador del proyecto TestSprite sigue siendo el mismo. La limpieza opcional de reglas redundantes de `.gitignore` fue rechazada por revisión automática por posible exposición; todas las exclusiones se conservaron y la búsqueda ampliada de valores privados conocidos no encontró coincidencias en archivos públicos ni historial.

No quedó confirmado un defecto crítico de negocio o seguridad. La fase 3 puede planificarse con estas limitaciones explícitas; la publicación y el despliegue continúan sin autorizar y requieren su validación específica, CI real y revisión de privacidad.
