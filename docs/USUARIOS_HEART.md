# Instrumentos de usuarios y HEART

Estado: preparados para aplicación por el estudiante. No hay respuestas, participantes ni mediciones reales registrados.
Consentimiento breve: explicar finalidad académica, participación voluntaria y anonimización; pedir autorización separada si se graba imagen/voz. No recoger DNI, teléfono, domicilio ni correo innecesarios.

## Encuesta exploratoria
1. ¿Participaste antes en voluntariado? Sí/No.
2. ¿Te interesaría participar? Sí/No/Quizá.
3. ¿Por qué medios encuentras oportunidades? Redes, amistades, universidad, organizaciones, otro.
4. ¿Qué dificultades encuentras al buscar actividades? Respuesta libre.
5. ¿Qué información necesitas antes de participar? Fecha, lugar, organización, causa, cupos, otro.
6. ¿Qué dispositivo usarías? Celular/tablet/computadora.
7. ¿Qué importancia tiene consultar la aceptación? Escala 1–5.
8. ¿Qué importancia tienen los cupos visibles? Escala 1–5.
9. ¿Qué utilidad tiene un certificado digital? Escala 1–5.
10. ¿Qué funcionalidad consideras indispensable? Libre.
11. ¿Qué datos sería razonable proporcionar? Libre, sin pedir datos reales.
12. ¿Qué dificultad quisieras evitar? Libre.

Meta exploratoria sugerida: 10–15 respuestas, sin afirmar representatividad. Guardar originales privados y consolidado anónimo.

## Entrevista semiestructurada
Registrar identificador anónimo, fecha, experiencia confirmada y consentimiento.
Preguntar cómo encuentra/publica actividades, gestiona solicitudes, comunica aceptación, controla cupos, registra asistencia, qué consulta, qué problemas observa, qué reconocimiento necesita y qué sería innecesario. Profundizar con ejemplos reales, sin sugerir respuestas.

## Observación de tareas
Tareas voluntario: encontrar una actividad, identificar fecha/lugar/cupos, iniciar sesión, inscribirse, consultar aceptación, consultar certificado.
Tareas organización: crear borrador, publicar, aceptar, registrar asistencia, finalizar y emitir.

|Participante anónimo|Tarea|Inicio/fin|Segundos|Éxito|Ayuda|Errores|Comentario literal autorizado|
|---|---|---|---|---|---|---|---|
|Pendiente|Pendiente|||||||

Una prueba de Codex no cuenta como observación de usuario humano.

## Persona preliminares (hipótesis)
- **Alex, voluntario:** desea encontrar una oportunidad compatible con su horario, consultar estado y recibir reconocimiento. Uso móvil es hipótesis. Frustración propuesta: información dispersa. Evidencia pendiente de encuestas/observación.
- **Mar, responsable:** desea organizar convocatorias, controlar cupos y registrar participantes en una pantalla. Frustración propuesta: registros dispersos. Experiencia, dispositivos y prioridades deben verificarse por entrevista.
No atribuir estas características a participantes reales. Añadir citas y evidencias solo después de recopilarlas.

## Matriz HEART
Todas las metas son propuestas, no resultados.

|Dimensión|Objetivo/señal|Métrica/fórmula|Recopilación|Meta inicial|Resultado/interpretación|
|---|---|---|---|---|---|
|Happiness|Facilidad percibida|Suma satisfacción 1–5 / respuestas válidas|Encuesta posterior|≥4/5|Pendiente|
|Engagement|Acción relevante tras detalle|Participantes con acción / participantes observados ×100|Ficha de sesión|≥80%|Pendiente|
|Adoption|Primera inscripción conseguida|Nuevos que completan / nuevos que intentan ×100|Observación|≥80%|Pendiente|
|Retention|Regreso de cohorte a siete días|Miembros que regresan / cohorte inicial ×100|Seguimiento consentido|≥50%|Pendiente; requiere tiempo real|
|Task Success|Tareas esenciales completadas|Éxitos / intentos ×100; tiempo; errores y ayuda|Observación cronometrada|≥90%; inscripción ≤60s|Pendiente|

## Trazabilidad provisional
|Necesidad hipotética|Evidencia requerida|Requisito|Función|Validación|
|---|---|---|---|---|
|Encontrar actividad|Encuesta/observación|Catálogo filtrable|PublicPage + GET actividades|Filtro backend probado; humana pendiente|
|Controlar último cupo|Entrevista|Aceptación atómica|fn_aceptar_inscripcion|Concurrencia real aprobada|
|Conocer aceptación|Observación|Estado visible|Panel voluntario|Visual/humana pendiente|
|Registrar participación|Entrevista|Asistencia tras fin|Gestor centralizado|Reglas API probadas|
|Reconocer participación|Encuesta|Certificado único|Certificado HTML/CSS|Reglas API probadas; valoración humana pendiente|
