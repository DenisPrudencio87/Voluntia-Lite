# Voluntia-Lite

Trabajar exclusivamente en esta carpeta. No leer credenciales ni modificar Voluntia anterior.
Consultar docs/PRODUCTSPEC.md, BASE_DE_DATOS.md, PROGRESO.md y DECISIONES.md.
Tres roles fijos y diez tablas de negocio (fase 1.5 autorizada). Alembic es fuente de verdad; nuevas revisiones, nunca resetear datos existentes.
Registro público local/test de voluntarios y organizaciones pendiente de aprobación. Remoto deshabilitado por defecto.
Perfiles, DNI cifrado + HMAC independiente, hasta cinco habilidades y nombre con plazo de 60 días.
Acceso ampliado de postulantes solo por inscripción propia, pendiente/aceptada, organización aprobada y actividad publicada con fecha fin futura.
Imágenes solo HTTPS en hosts configurados; nunca descargarlas desde backend. No agregar subida de archivos, correo, mapas ni módulos excluidos.
Sesión JWT HttpOnly; comprobar usuario activo, rol, propiedad, estado y CSRF.
Orden de bloqueo: actividad, inscripción. No migrar al arrancar.
No publicar, desplegar, pagar ni usar bases externas. Test destructivo solo en base local terminada en _test.
Actualizar progreso por hito y registrar únicamente resultados observados.
