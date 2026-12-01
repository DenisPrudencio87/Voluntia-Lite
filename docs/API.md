# API — fase 1.5

Contrato exacto actualizado: docs/openapi.json y /docs al iniciar. Prefijo /api/v1. FastAPI 1.5.0 como versión de aplicación, sin cambiar el framework elegido.

|Método/ruta nueva|Autorización y comportamiento|
|---|---|
|GET /configuracion|Público; habilitación de registro, hosts de imagen y versión de aviso, sin secretos|
|GET /habilidades|Público; catálogo activo de doce habilidades|
|POST /auth/registro/voluntario|CSRF, límite IP y registro habilitado; usuario/perfil/habilidades atómicos; rol fijo; contraseña y confirmación ≥12; DNI cifrado; aviso aceptado. 202 uniforme para altas y duplicidades, sin confirmar existencia del DNI|
|POST /auth/registro/organizacion|CSRF y límite IP; responsable + organización pendiente atómicos; nunca administrador|
|POST /voluntario/perfil/completar|Voluntario activo; DNI solo si falta y aceptación real del aviso; no modifica uno existente|
|GET /organizacion/inscripciones/{id}/postulante|Responsable activo, aprobada, actividad propia publicada aún no terminada por fecha e inscripción pendiente/aceptada; ficha y certificados autorizados|
|GET /organizacion/inscripciones/{id}/postulante/dni|Misma autorización en cada solicitud; respuesta completa solo en acción explícita, no-store|
|GET /organizacion/inscripciones/{id}/postulante/certificados/{certificate_id}|Misma autorización + certificado pertenece al postulante, incluso si procede de otra organización|

GET /voluntario/perfil añade máscara, descripción, habilidades, estado de completitud y próximo cambio. PUT admite nombres/apellidos/descripcion/habilidades; ni username, DNI, rol ni timestamps.
POST /admin/usuarios ahora exige username ≥4, contraseña/confirmación ≥12 y DNI; descripción/habilidades opcionales. No acepta privacidad por el titular. No tiene lectura rutinaria de DNI.
Crear/editar actividad admite imagen_url nullable, validada sin descarga remota. Nombres, certificados e identidad se consultan siempre mediante id_usuario estable.

Errores: 422 campos inválidos (sin reflejar input ni contraseñas/DNI), 409 conflictos de operaciones privadas/organizaciones con mensaje genérico, 403 rol/organización inhabilitada o registro deshabilitado, 404 recurso fuera de alcance/proceso cerrado, 429 límite de registro. Registro público de voluntarios usa un savepoint y respuesta 202 uniforme para duplicidades, conservando rollback sin enumeración directa. API completa usa Cache-Control:no-store; no hay DNI en parámetros de URL ni listados.
Registros de acceso muestran rutas con IDs de inscripción, nunca DNI. Motor SQL configurado con hide_parameters. No agregar logs de cuerpos ni imprimir respuestas sensibles en herramientas de diagnóstico.
