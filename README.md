# Voluntia-Lite

Proyecto académico individual: Cada acción cuenta.
Angular standalone + Bootstrap, FastAPI y PostgreSQL. Tres roles, siete tablas.

Consultar [ejecución](docs/GUIA_UNIVERSIDAD.md), [especificación](docs/PRODUCTSPEC.md),
[progreso](docs/PROGRESO.md) y [base de datos](docs/BASE_DE_DATOS.md).
Los datos de demostración son ficticios. No existe registro público.
No se ha autorizado despliegue ni conexión con recursos de Voluntia anterior.

Desde esta carpeta, después de instalar y configurar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

URL: http://localhost:8000 · Swagger: http://localhost:8000/docs.
Detener: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1`.
Verificar: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check.ps1`.
Clon nuevo: `scripts/setup.ps1 -DockerDatabase`, luego seed descrito en la guía.

Resultados reales: 16 pruebas backend Windows y Linux/Docker, 3 pruebas Angular, build production y smoke HTTP por rol.
Faltan validación visual/humana, TestSprite y publicación posterior autorizada. Ver PROGRESO.md para límites y asuntos pendientes.
