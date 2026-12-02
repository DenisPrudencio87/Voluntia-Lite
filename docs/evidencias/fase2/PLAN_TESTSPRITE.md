# Plan revisado de TestSprite

13 recorridos, instancia exclusiva http://localhost:8517. Plan generado original: 29 casos con duplicados y rutas /login incorrectas. Se revisa a 13 casos independientes, acceso real /acceso y fixtures separados. Sin pagos ni reintentos automáticos; presupuesto disponible observado antes de ejecutar: 142.5 créditos Free.

- **TC001: Acceso de los tres roles y navegación.** Acceder por /acceso con las tres cuentas indicadas; comprobar panel correspondiente, navegación y salida sin error.
- **TC002: Registro válido de voluntario.** En /registro crear usuario sintético único y DNI sintético de ocho dígitos, contraseña de 12 caracteres o más, confirmación y privacidad; verificar mensaje uniforme de solicitud registrada.
- **TC003: Validación de registro.** Enviar registro incompleto; comprobar errores visibles, contraseña y confirmación distintas, DNI inválido y privacidad requerida; no asumir que duplicidad revela existencia.
- **TC004: Registro de organización pendiente.** En /registro elegir Represento una organización; datos sintéticos únicos y contraseña confirmada; comprobar pendiente y acceso sin gestión hasta aprobación.
- **TC005: Aprobación por administrador.** Con administrador, abrir Organizaciones y aprobar exclusivamente Red Comunitaria del Centro; comprobar estado aprobada.
- **TC006: Crear actividad con imagen, validar fechas y publicar.** Con organización aprobada, crear título único Fase2; rellenar datos e imagen HTTPS de images.unsplash.com permitida; comprobar preview o fallback; fin igual/anterior a inicio bloquea Guardar; corregir fechas futuras, guardar borrador y publicar.
- **TC007: Filtros e imágenes del catálogo.** Sin sesión consultar /actividades, filtrar Limpieza, categoría Medio ambiente y Con cupos; comprobar resultado, imagen cargada y detalle con información de clima o indisponibilidad explicada.
- **TC008: Perfil, cinco habilidades y plazo de nombres.** Con voluntario abrir Mi perfil; comprobar nombres readonly y siguiente fecha de cambio 60 días; modificar descripción, seleccionar cinco habilidades y comprobar que sexta queda deshabilitada, guardar y recargar.
- **TC009: Nueva inscripción.** Con voluntario solicitar inscripción exclusivamente a Limpieza de la ribera; comprobar mensaje y solicitud pendiente en Mi panel.
- **TC010: Ficha de postulante y experiencia transversal.** Con organización gestionar Encuentro de apoyo comunitario, Inscripciones, Ver postulante; comprobar descripción/habilidades, DNI enmascarado, experiencia y certificado de Aprendizaje Compartido; abrir y cerrar certificado/ficha sin decidir inscripción.
- **TC011: Aceptar solicitud pendiente.** Con organización gestionar Cuidado del jardín vecinal; Inscripciones; aceptar ts_voluntario y comprobar estado aceptada y cupos actualizados.
- **TC012: Asistencia, finalización, emisión y verificación.** Con organización gestionar Jornada de recuperación del parque, histórica con aceptado; Asistencia marcar Asistió, Información finalizar, Certificados emitir y ver; copiar código y verificar públicamente sin datos personales. No cambiar fechas del servidor.
- **TC013: Responsive de formularios y paneles.** Revisar inicio, registro de ambos roles, acceso y paneles en 360x800,768x1024,1440x900; sin overflow horizontal global, imágenes adaptadas y botones utilizables; tablas pueden desplazar internamente.

No deshabilitar CSRF ni controles de origen para adaptar el túnel. Las credenciales exclusivas se entregan por canal privado autorizado y no se incluyen en esta evidencia.
