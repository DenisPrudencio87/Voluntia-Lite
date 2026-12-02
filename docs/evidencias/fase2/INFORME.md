# Cierre de validación final

La aplicación existente superó la batería local y doce de los trece recorridos únicos de TestSprite. El recorrido responsive del servicio quedó bloqueado por su viewport fijo; esa revisión se completó con Chrome local. No se publicó ni desplegó el proyecto y no se modificó Voluntia anterior.

| Comprobación | Resultado |
|---|---|
| Backend / PostgreSQL | 62 Pytest aprobadas; concurrencia, autorización, estados, DNI, certificados, clima, SQL y migración incluidos. |
| Angular | 11 pruebas aprobadas; compilación production correcta. Advertencia orientativa de presupuesto: 513.57 kB iniciales, 13.56 kB sobre 500 kB. |
| Responsive | 15 pantallas × 360×800, 768×1024 y 1440×900: 45 observaciones finales sin overflow global, imágenes rotas, controles recortados ni errores inesperados de JS/HTTP/consola. Tablas con desplazamiento interno en móvil. |
| Navegador adicional | Seis comprobaciones aprobadas: teclado, registro vacío, nombres y plazo, cinco habilidades, cronología inmediata y fallback de imágenes. |
| TestSprite | 13 casos únicos: 12 aprobados, 0 fallidos, 1 bloqueado. Catorce ejecuciones físicas al incluir repetición dirigida de TC010. |
| Créditos | Free: 142.5 → 136.5; seis consumidos. Sin pagos. |
| HTTP real | Smoke de 36 comprobaciones satisfactorias en 8517, incluido registro seguido de login inmediato. No se contabiliza como 36 casos backend adicionales. |
| Python | Launcher convencional 3.13.15 y venv propio comprobados; pip check sin conflictos. Portátil 3.13.11 conservado como alternativa por el anterior límite de acceso del contexto sandbox. |
| Base / esquema | Tres bases propias: Alembic 0002, diez tablas, tres funciones SQL; PostgreSQL 17.9. ER y readiness coinciden. Sin reset ni migraciones al arrancar. |
| Seguridad | Sin secretos conocidos detectados en ocho commits/169 blobs ni en cambios revisados. Diez alertas npm moderadas de desarrollo; cero en producción. Alcance y límites en SEGURIDAD.md. |

## Resultados y clasificación

TC010 alcanzó el límite de accesos compartido por IP durante la primera tanda. La repetición aislada tras la ventana fue aprobada; el límite sigue vigente. TC013 no pudo modificar el viewport fijo 1280×720 del servicio. Sigue bloqueado en TestSprite, aunque el objetivo se revisó con Playwright local. No se alteraron CSRF, validaciones ni permisos para obtener aprobados.

Se corrigieron fallos del script de automatización: nombres de botones supuestos, espera de actualización del DOM, ruta real del fallback y selector ambiguo al existir dos certificados tras la prueba de emisión. Se conservan las evidencias iniciales privadas. Son errores de automatización, sin atribuirlos como defectos de aplicación.

No se identificaron defectos críticos nuevos de negocio. Los defectos reales de la fase 1.5 siguen documentados en PROGRESO/DECISIONES: validación cronológica inmediata de Angular y commit de registro antes de responder. La regresión de fechas pasó en Angular y navegador; registro seguido de acceso inmediato volvió a pasar mediante HTTP real.

La revisión de navegador fue automatizada, con inspección visual de muestras por el asistente. No representa pruebas con participantes, entrevistas, encuestas, evaluación humana de accesibilidad integral ni conformidad legal.

## Evidencias

- [Matriz de 137 filas](MATRIZ.csv): 62 casos backend, 11 unitarios Angular, 45 observaciones responsive, seis comprobaciones de interfaz y 13 recorridos únicos TestSprite. No sumar estas técnicas como si todas fueran casos independientes de negocio.
- [TestSprite redactado](TESTSPRITE.md), [plan revisado](PLAN_TESTSPRITE.md), [resultados consolidados](testsprite.json).
- [Backend](pytest.json), [Angular](angular.json), [responsive](responsive.json), [formularios y teclado](browser-checks.json), [seguridad](SEGURIDAD.md).
- Cinco capturas públicas seleccionadas en esta carpeta; [manifiesto SHA-256](capturas-manifiesto.json) de las 45 capturas finales privadas.
- Originales privados: `.local/check-phase2.log`, `.local/pytest.xml`, `.local/responsive-initial`, `.local/responsive-final`, `.local/browser-checks-phase2-initial.json`, `.local/testsprite-run1` y `testsprite_tests`. No subir estos originales ni las credenciales.

## Ejecución reproducible y pendientes

La [guía de ejecución](../../GUIA_UNIVERSIDAD.md) incluye instalación con Python convencional, migración explícita y preparación aditiva. Para repetir la validación de navegador, iniciar primero la instancia funcional:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1 -Environment functional
node scripts/responsive.mjs
node scripts/browser_checks.mjs
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1 -Environment functional
```

Usar http://localhost:8517 y ejecutar baterías de acceso separadas para respetar el límite por IP. Las cuentas están únicamente en `.local/phase2-credentials.json`. Para la aplicación local: `scripts/start.ps1` y http://localhost:8000. No volver a sembrar una base existente ni usar `down -v`.

Al cerrar la validación se comprobó parada/reinicio/readiness y se detuvo únicamente la instancia funcional 8517. Los túneles de ejecución de TestSprite quedaron cerrados. El servidor local original 8000 se conservó con readiness 200; las bases y sus datos permanecen disponibles. La preparación de fixtures volvió a ejecutarse sin sobrescribir y la sintaxis de scripts PowerShell/Python se comprobó satisfactoriamente.

Rama: `feat/validacion-final`; commits consultables con `git log --oneline`. Sin remoto configurado ni publicación. GitHub Actions quedó preparada con Python 3.13.15, claves de identidad independientes y Alembic head; no se afirma una ejecución en GitHub. Antes de publicar: ejecutar CI real, revisar privacidad y condiciones de operación y resolver o aceptar justificadamente las alertas de desarrollo cuando exista una actualización compatible. El registro remoto continúa deshabilitado por defecto.
