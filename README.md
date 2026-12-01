# Voluntia-Lite

Proyecto académico individual: Cada acción cuenta.
Angular standalone + Bootstrap, FastAPI y PostgreSQL. Tres roles, diez tablas (fase 1.5).

Consultar [ejecución](docs/GUIA_UNIVERSIDAD.md), [especificación](docs/PRODUCTSPEC.md),
[progreso](docs/PROGRESO.md) y [base de datos](docs/BASE_DE_DATOS.md).
Los datos de demostración son ficticios. Registro público de voluntarios y organizaciones habilitado por defecto solo en local/test; organización requiere aprobación. Identidad cifrada, perfil, habilidades e imágenes HTTPS autorizadas.
No se ha autorizado despliegue ni conexión con recursos de Voluntia anterior.

Desde esta carpeta, después de instalar y configurar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

URL: http://localhost:8000 · Swagger: http://localhost:8000/docs.
Detener: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1`.
Verificar: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check.ps1`.
Clon nuevo: `scripts/setup.ps1 -DockerDatabase`, luego seed descrito en la guía.

Resultados de fase 1.5: 62 pruebas backend y 9 Angular aprobadas; incluyen las regresiones previas adaptadas al alcance vigente. Build production correcto. Ver PROGRESO.md para comprobaciones y límites finales.
Faltan validación visual/humana, TestSprite y publicación posterior autorizada. Ver PROGRESO.md para límites y asuntos pendientes.
