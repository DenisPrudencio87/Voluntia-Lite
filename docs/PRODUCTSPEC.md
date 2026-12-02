# ProductSpec — Voluntia-Lite

## Objetivo y alcance
Gestionar voluntariado presencial en Huancayo. Roles exactos: administrador, organizacion, voluntario.
Visitantes consultan inicio, catálogo compartido, detalle y verificación por código.
Fase 1.5 autoriza registro público local/test, perfil protegido, habilidades e imágenes HTTPS por URL. Sin correo, subida de archivos, PDF de certificados, mapas ni pagos.

## Flujo y aceptación
1. Administrador crea voluntarios y organizaciones con responsable único; aprueba/rechaza/suspende organizaciones. Activa/suspende usuarios excepto a sí mismo. No crea administradores ni cambia roles.
2. Organización aprobada y responsable activo crea borradores, edita solo borradores y publica actividades futuras. Datos publicados inmutables.
3. Catálogo solo muestra publicadas futuras de organización aprobada y responsable activo; filtros texto, categoría y cupos.
4. Voluntario activo se inscribe una sola vez por actividad, con cupos disponibles; pendiente no ocupa cupo. Cancelada no permite reinscripción.
5. Aceptación transaccional valida propietario, roles, actividad futura, voluntario activo y cupo. Último cupo admite una sola aceptación concurrente.
6. Cancelación antes del inicio: actividad primero, inscripciones después; conserva registros y libera cupos. Inscripción rechazada/cancelada no admite cancelación.
7. Tras fecha fin, registrar/corregir asistencia de aceptados mientras actividad publicada. Finalizar exige asistencia de todos los aceptados y rechaza pendientes en una transacción.
8. Certificado solo de asistencia afirmativa y actividad finalizada. Único por asistencia; repetición devuelve existente. HTML/CSS, sin archivo.
9. Voluntario consulta inscripciones/certificados, edita descripción y hasta cinco habilidades. Nombres solo cada 60 días desde creación de perfil o cambio real. Verificación pública muestra actividad, organización y emisión sin nombre personal.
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

## Fase 1.5 — alcance vigente
- Diez tablas: se añaden perfil_voluntario, habilidad y voluntario_habilidad. Alembic 0002 aditiva conserva datos; perfiles antiguos incompletos sin privacidad inferida.
- Registro de voluntario: nombres/apellidos, username 4–40 ASCII normalizado, DNI de ocho dígitos ASCII, frase de contraseña ≥12, confirmación, descripción ≤300, hasta cinco habilidades distintas activas y aceptación de aviso local-1.5. Rol fijo en servidor. Usuario/perfil/habilidades en una transacción. Solicitudes válidas reciben el mismo 202 y mensaje tanto si se crea la cuenta como si existe conflicto de identidad/username; sin duplicar registros ni ofrecer una respuesta que confirme DNI registrado. 10 intentos/IP/hora por proceso. Datos inválidos reciben 422 sin reflejar sus valores.
- Registro de organización: responsable con username/contraseña/confirmación y organización con descripción; creación atómica, estado pendiente; solo consulta hasta aprobación.
- Registro habilitado por defecto únicamente en local/test; variable explícita permite definir futuros entornos. No implica autorización para habilitar datos reales ni desplegar.
- DNI cifrado autenticado Fernet, huella HMAC-SHA256 con clave distinta, ambas privadas e independientes de JWT. Nunca DNI en listados, logs ni respuestas de validación. Corrección excepcional fuera de la API rutinaria, con revisión/autorización y procedimiento documentado.
- Perfil de legado: completar DNI faltante y aceptar aviso en sesión antes de nuevas inscripciones. Si ya tiene DNI no se modifica: solo se registra aceptación real del aviso. Administrador crea voluntarios con DNI pero no acepta privacidad por ellos.
- Nombres: reloj UTC servidor, bloqueo de perfil y relectura de nombres; cambio real reinicia 60 días. Descripción/habilidades sin cambio real de nombres conservan plazo. Datos históricos no determinan una fecha de alta desconocida: se usa creación del perfil en migración como base conservadora.
- Ficha de postulante por inscripción: responsable activo, organización aprobada, actividad propia publicada con fecha fin futura e inscripción pendiente/aceptada. Proceso abierto significa hasta fecha_fin (o cierre formal previo). Perfil, DNI enmascarado, experiencia agregada y certificados de otras organizaciones solo dentro de esa autorización. DNI completo en endpoint separado y acción explícita, respuestas no-store, ocultación visual a los 30 s y limpieza al cerrar/cambiar ficha. Tras fin/rechazo/cancelación/finalización se conserva únicamente el histórico propio ya disponible.
- Imágenes opcionales editables solo en borrador. HTTPS, hosts exactos configurados, sin IP/localhost/credenciales/esquemas inseguros. Backend nunca descarga imagen. Fallback local original por categoría; referrerpolicy=no-referrer y object-fit:cover. La organización debe contar con derechos de uso.
- Fechas: validador cruzado Angular inmediato, min del fin y botón inválido deshabilitado; Pydantic rechaza fin ≤ inicio en creación/edición; publicar exige inicio futuro; CHECK real PostgreSQL conservado/verificado. Actividades históricas válidas siguen admitiendo asistencia/finalización.
- Pantallas afectadas: registro/aviso, acceso, perfil, administración de cuentas, ficha integrada en gestor, imágenes de inicio/catálogo/detalle. Sin rankings ni verificación de identidad.
