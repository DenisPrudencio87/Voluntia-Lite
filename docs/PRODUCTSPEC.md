# ProductSpec — Voluntia-Lite

## Objetivo y alcance
Gestionar voluntariado presencial en Huancayo. Roles exactos: administrador, organizacion, voluntario.
Visitantes consultan inicio, catálogo compartido, detalle y verificación por código.
Sin registro público, correo, subida de archivos, PDF de certificados, mapas ni pagos.

## Flujo y aceptación
1. Administrador crea voluntarios y organizaciones con responsable único; aprueba/rechaza/suspende organizaciones. Activa/suspende usuarios excepto a sí mismo. No crea administradores ni cambia roles.
2. Organización aprobada y responsable activo crea borradores, edita solo borradores y publica actividades futuras. Datos publicados inmutables.
3. Catálogo solo muestra publicadas futuras de organización aprobada y responsable activo; filtros texto, categoría y cupos.
4. Voluntario activo se inscribe una sola vez por actividad, con cupos disponibles; pendiente no ocupa cupo. Cancelada no permite reinscripción.
5. Aceptación transaccional valida propietario, roles, actividad futura, voluntario activo y cupo. Último cupo admite una sola aceptación concurrente.
6. Cancelación antes del inicio: actividad primero, inscripciones después; conserva registros y libera cupos. Inscripción rechazada/cancelada no admite cancelación.
7. Tras fecha fin, registrar/corregir asistencia de aceptados mientras actividad publicada. Finalizar exige asistencia de todos los aceptados y rechaza pendientes en una transacción.
8. Certificado solo de asistencia afirmativa y actividad finalizada. Único por asistencia; repetición devuelve existente. HTML/CSS, sin archivo.
9. Voluntario consulta sus inscripciones, certificados y edita nombre/apellidos. Verificación pública muestra actividad, organización y emisión sin nombre personal.
10. Organización ve estadísticas SQL y gestiona información, inscripciones, asistencia y certificados en una pantalla.
11. Administrador consulta estadísticas y actividades; solo cancela publicadas futuras.
12. Open-Meteo aproxima pronóstico de Huancayo para publicadas al aire libre dentro de siete días. Timeout, validación, atribución y fallo independiente.

## Contratos
Prefijo /api/v1; endpoints definitivos disponibles en /docs y /openapi.json.
Auth: csrf, login, me, logout. Públicos: categorias, estadisticas, actividades, actividades/{id}, actividades/{id}/clima, certificados/verificar/{codigo}.
Voluntario: perfil GET/PUT, inscripciones GET y cancelación POST, certificados GET y detalle GET; alta POST actividades/{id}/inscripciones.
Organización: resumen, actividades GET/POST y detalle GET/PUT; publicar/cancelar/finalizar POST; inscripciones por actividad GET; aceptar/rechazar POST, asistencia PUT, certificado POST.
Administrador: estadisticas, usuarios GET/POST y estado PATCH; organizaciones GET/POST y estado PATCH; actividades GET y cancelar POST.
Operación: /api/health, /api/ready. Errores 401,403,404,409,422,429,503 comprensibles.

## Seguridad y pruebas
Argon2id; JWT con expiración en cookie HttpOnly, SameSite strict y Secure remoto. CSRF firmado y origen permitido en mutaciones, incluido login. Usuario activo consultado en cada petición protegida.
Pruebas aisladas: roles, acceso ajeno, duplicados, concurrencia real PostgreSQL, estados, asistencia, certificados, persistencia y fallos externos.
TestSprite debe usar entorno local/test independiente; no disponible hasta conexión explícita de herramienta. No considerar estos criterios como resultados de pruebas.
