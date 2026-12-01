# Voluntia-Lite

Trabajar exclusivamente en esta carpeta. No leer credenciales ni modificar Voluntia anterior.
Consultar docs/PRODUCTSPEC.md, BASE_DE_DATOS.md, PROGRESO.md y DECISIONES.md.
Tres roles fijos y siete tablas de negocio. Alembic es fuente de verdad.
No agregar registro público, archivos, correo, mapas ni módulos excluidos.
Sesión JWT HttpOnly; comprobar usuario activo, rol, propiedad, estado y CSRF.
Orden de bloqueo: actividad, inscripción. No migrar al arrancar.
No publicar, desplegar, pagar ni usar bases externas. Test destructivo solo en base local terminada en _test.
Actualizar progreso por hito y registrar únicamente resultados observados.
