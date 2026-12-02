# Voluntia-Lite

Cada acción cuenta. Plataforma de voluntariado presencial en Huancayo.
Angular standalone + Bootstrap, FastAPI y PostgreSQL. Tres roles, diez tablas (fase 1.5).

Consultar [ejecución](docs/GUIA_UNIVERSIDAD.md), [especificación](docs/PRODUCTSPEC.md),
[progreso](docs/PROGRESO.md) y [base de datos](docs/BASE_DE_DATOS.md).
Los datos de demostración son ficticios. Registro público de voluntarios y organizaciones habilitado por defecto solo en local/test; organización requiere aprobación. Identidad cifrada, perfil, habilidades e imágenes HTTPS autorizadas.
Repositorio público: [DenisPrudencio87/Voluntia-Lite](https://github.com/DenisPrudencio87/Voluntia-Lite).

[![CI main](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/DenisPrudencio87/Voluntia-Lite/actions/workflows/ci.yml?query=branch%3Amain)

Aplicación pública: **[voluntia-lite.onrender.com](https://voluntia-lite.onrender.com)**.
Render Docker Free y Supabase independientes de Voluntia original. [Readiness](https://voluntia-lite.onrender.com/api/ready) verificado: Alembic 0002 y diez tablas; tres funciones SQL comprobadas en Supabase. Acceso de los tres roles y controles de sesión validados por HTTP. Publicación, PR y despliegue: [PUBLICACION_CI.md](docs/PUBLICACION_CI.md).

Desde esta carpeta, después de instalar y configurar:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/start.ps1
```

URL: http://localhost:8000 · Swagger: http://localhost:8000/docs.
Detener: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/stop.ps1`.
Verificar: `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check.ps1`.
Clon nuevo: `scripts/setup.ps1 -DockerDatabase`, luego seed descrito en la guía.

CI real en GitHub: 62 pruebas backend y 11 Angular aprobadas, instalación limpia y build production correcto. Se ejecutan migraciones Alembic sobre PostgreSQL exclusivo de testing; JWT y claves DNI se generan y enmascaran por ejecución.

Las evidencias históricas y la auditoría están en [fase 2](docs/evidencias/fase2/INFORME.md) y [fase 2.5](docs/evidencias/fase2.5/INFORME_AUDITORIA.md), con resultados de TestSprite separados del contraste local. Las matrices se conservan íntegras. Los originales privados, vídeos, configuraciones y credenciales están excluidos de Git.

Pendientes: revisión de privacidad antes de datos reales y evidencia con participantes. El registro permanece habilitado en local/test y deshabilitado en el entorno remoto `demo`. El servicio gratuito puede tardar en responder después de un periodo de inactividad.
