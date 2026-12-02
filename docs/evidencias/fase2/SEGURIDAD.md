# Seguridad y dependencias: validación final

Las 62 pruebas aprobadas vuelven a comprobar sesión, CSRF, roles, propiedad, estados, suspensiones, concurrencia, identidad, certificados, restricciones SQL y migración aditiva. Resultados individuales: `pytest.json`; condiciones por módulo: `../../PRUEBAS.md`. No se deduce cumplimiento legal integral de estos controles.

| Área | Resultado observado / alcance |
|---|---|
| Sesión | JWT en cookie HttpOnly, SameSite Strict; Secure en entorno demo HTTPS. Local/test HTTP mantiene Secure desactivado para localhost. |
| CSRF | Token HMAC ligado a sesión, cookie/cabecera coincidentes, caducidad y origen exacto. No se deshabilitó para TestSprite. |
| Autorización | Usuario activo, tres roles, propiedad y estado comprobados en backend. Pruebas negativas y de retirada de acceso aprobadas. |
| DNI | Fernet autenticado y HMAC independiente; respuestas generales enmascaradas, consulta explícita limitada al proceso autorizado. Sin modificación ordinaria del DNI. |
| Respuestas y logs | Validación sin reflejar DNI/contraseñas; parámetros SQL ocultos, API no-store. Los reportes crudos de TestSprite pueden contener credenciales de testing: permanecen ignorados y privados. |
| Imágenes | HTTPS y hosts exactos; sin IP, localhost ni credenciales. Backend no descarga la imagen; no-referrer y fallback local. |
| Entornos | Tres bases propias y claves independientes; Pytest rechaza la base funcional y la demostración. Fixtures funcionales añadidos sin truncar. |
| Registro futuro | Local/test habilitado; demo deshabilitado por defecto. Antes de habilitar remoto: revisar aviso, responsable, conservación y límites de acceso según la arquitectura. |
| Git | Inspección inicial de ocho commits y 169 blobs: cero coincidencias de 17 valores privados conocidos y patrones de claves privadas, tokens GitHub y JWT. No garantiza detectar todo secreto desconocido. |
| Exclusiones | `.env`, `.local`, `.runtime`, `.venv`, `testsprite_tests`, reportes de navegador, logs y dependencias excluidos. Ninguno de los directorios privados estaba versionado. |
| CI | Python 3.13.15, PostgreSQL exclusivo `_test`, claves DNI independientes y `run_test.py` aplica Alembic head, incluida 0002. Workflow todavía sin ejecutar en GitHub. |

## Auditoría npm

Consulta observada: **10 moderadas, 0 altas y 0 críticas** en el árbol completo; **0 alertas de producción** con `npm audit --omit=dev`. Se mantiene la misma clasificación tras añadir Playwright local. No equivale a ausencia universal de vulnerabilidades.

Paquetes señalados directamente o por propagación: `@angular/cli`, `@sigstore/tuf`, `@tufjs/models`, `glob`, `ignore-walk`, `minimatch`, `npm-packlist`, `pacote`, `sigstore`, `tuf-js`.

`glob` 13.0.7 afecta el tratamiento de patrones `ignore`; el aviso publica corrección en 14.0.6. `minimatch` 10.2.6 está afectado por amplificación de patrones y diferencias de escape; correcciones publicadas en 11.0.1 y 11.0.8 respectivamente. Fuentes: [glob](https://github.com/advisories/GHSA-qxr8-q827-836c), [amplificación](https://github.com/advisories/GHSA-g3hv-75wg-m249), [escape](https://github.com/advisories/GHSA-c859-jr93-m5j4).

El registro npm consultado ofrece como últimas versiones en los rangos usados CLI 21.2.31, glob 13.0.7 y minimatch 10.2.6; no hay parche dentro de esos rangos. `npm audit` propone Angular CLI 22.3.0 para parte de la cadena, una versión mayor. Se difiere esa migración para evaluarla con sus dependencias y regresiones, sin `audit fix --force` ni overrides mayores improvisados. El riesgo residual corresponde a herramientas de instalación/compilación que procesen entradas no confiables; esos paquetes no se entregan como dependencias del frontend de producción.

Python: `pip check` no encontró requisitos incompatibles. Verifica compatibilidad de dependencias instaladas y no sustituye una auditoría de vulnerabilidades Python.

Originales privados: `.local/npm-audit-phase2.json`, `.local/npm-audit-production-phase2.json`, `.local/history-audit-phase2.json`. No publicar esos originales sin revisión.
