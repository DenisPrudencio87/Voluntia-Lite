# Índice de evidencias por rol y procedencia

Las carpetas separan **fotogramas originales de TestSprite** de **capturas locales de Playwright**. Ninguna captura local se presenta como una grabación del proveedor. Los vídeos completos, sus enlaces firmados y los scripts sin redactar permanecen privados.

## Cómo consultar los archivos

1. Abrir este índice o `INFORME_AUDITORIA.md` en el editor. Las imágenes públicas seleccionadas están en `capturas/`.
2. Para localizar cada vídeo, consultar [índice de grabaciones](reportes/indice-grabaciones.json): contiene código, tanda, ruta privada, tamaño y SHA-256; omite enlaces firmados.
3. Abrir el `.webm` indicado desde el explorador o un reproductor local. Los trece vídeos históricos y la repetición de TC010 están en `.local/fase25/provider-original`. Los nuevos están en `.local/fase25/batchN/videos`.
4. El portal TestSprite puede pedir autenticación y mostrarse en modo View only. La edición/ejecución de esta fase se hizo mediante el cliente MCP existente, con selección de `testIds` y sin crear otro proyecto. [Referencia oficial de herramientas](https://docs.testsprite.com/mcp/core/tools.md).
5. No compartir `.local/fase25`, `.local/phase2-credentials.json` ni `testsprite_tests`: contienen datos de testing, contraseñas o enlaces privados. Las versiones redactadas están en `scripts-redactados` y `reportes`.

## Credenciales y sesiones

El campo global `loginUser` de la configuración histórica es `voluntario`, la cuenta introducida manualmente por el usuario. Ese único par no explica los otros roles.

El mecanismo adicional fue el argumento **`additionalInstruction` de `testsprite_generate_code_and_execute`**: el asistente cargó las cuentas exclusivas de `.local/phase2-credentials.json` y suministró un JSON con usernames, contraseñas de testing y fixtures al MCP, bajo la autorización explícita del túnel y los datos sintéticos. No se suministraron JWT, claves de cifrado/HMAC ni conexiones SQL. El mismo mecanismo se utiliza en esta ampliación con los fixtures de auditoría.

La conversación conserva la invocación del MCP. Los logs originales recuperados **no contienen los argumentos completos ni respuestas HTTP individuales de login**. La corroboración independiente es el código generado: sus literales de contraseña coinciden con las cuentas del manifiesto, sin mostrar sus valores. La matriz de coincidencias, líneas y hashes está en [auditoría de originales](auditoria-originales.json).

| Cuenta exclusiva | Rol | Evidencia histórica de acceso real | Límite de esa evidencia |
|---|---|---|---|
| `ts_admin` | administrador | TC001 y TC005 rellenan usuario/contraseña coincidente; vídeo muestra administración y acciones | El script no exige `auth/me` ni código HTTP de login |
| `ts_organizacion` | organizacion | TC001, TC006, TC010, TC011 y TC012; panel Iniciativa del Valle y operaciones visibles | Acciones y assertions finales no siempre coinciden; sin traza HTTP individual original |
| `ts_voluntario` | voluntario | TC001, TC008 y TC009; vídeo muestra Hola, José y sus inscripciones | No basta para garantizar cada objetivo del caso compuesto |

La comprobación local ampliada usa sesiones aisladas y exige respuesta real `/auth/me`, username, rol, activo, panel y recarga. Sus resultados exactos están en [resultados locales](reportes/resultados-locales.json); no se sustituyen por el estado Pass del proveedor. No fue necesario pedir otras contraseñas manuales ni abrir otro proyecto.

## Localización por objetivo

| Objetivo | Original TestSprite | Contraste local / ampliación |
|---|---|---|
| Administrador autenticado | [TC001: administración](capturas/original-testsprite/TC001-25.png), vídeo TC001-run1 | TC101, `capturas/local/TC101-sesion.png` |
| Organización autenticada | [TC001: organización](capturas/original-testsprite/TC001-55.png) | TC102, `capturas/local/TC102-sesion.png` |
| Voluntario autenticado | [TC001: voluntario](capturas/original-testsprite/TC001-92.png) | TC103, `capturas/local/TC103-sesion.png` |
| Aprobación de organización | [TC005: aprobada](capturas/original-testsprite/TC005-96.png) | Reactivación TC118; resultados y capturas de cada transición |
| Suspensión/reactivación | Vídeos nuevos TC116 y TC118 | TC116-suspendido/reactivado; TC118-suspendida/aprobada |
| Creación de actividad | [TC006: publicada](capturas/original-testsprite/TC006-96.png) | TC121-publicada |
| Validación de fechas | TC006 tiene cobertura débil en código | TC121-fechas-invalidas y assertion de botón bloqueado |
| Inscripción y aceptación | TC009; [TC011: cupos](capturas/original-testsprite/TC011-96.png) | TC107, TC108 y TC122-aceptada |
| Ficha y experiencia | [TC010: certificado transversal](capturas/original-testsprite/TC010-85.png) y vídeo de repetición | TC110-enmascarado, con prueba de revelación explícita y limpieza sin publicar DNI |
| Asistencia y certificado | Vídeo original TC012 | TC123-asistencia y TC123-emitido |
| Verificación pública | [TC012: Certificado válido](capturas/original-testsprite/TC012-96.png) | TC123-verificado, respuesta pública sin nombres |
| Restricciones de acceso | Vídeos TC105, TC112, TC113 y TC114 | TC105, TC111, TC112, TC113 y TC114; códigos HTTP reales y conservación |
| Clima exitoso | TC007 histórico y nuevo TC120 | TC120-clima y JSON `disponible: true`; consulta a través del backend local |

Los nombres de archivo de captura local se publican solo cuando la ejecución los genera. Su ausencia significa que esa fase del recorrido no produjo captura: consultar el resultado exacto, sin inferir éxito de una entrada en este índice. Las matrices enlazan la evidencia disponible por código.
