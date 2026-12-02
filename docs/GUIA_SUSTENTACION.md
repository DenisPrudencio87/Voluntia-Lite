# Sustentación y estudio

## Recorrido de diez minutos
- 0–1: problema como hipótesis contrastable, objetivo e impacto esperado.
- 1–2: técnicas aplicadas y hallazgos reales; si aún faltan, no inventar evidencia.
- 2–6: aprobar segunda organización; publicar borrador; voluntario solicita; organización acepta; usar actividad histórica para asistencia, finalización y certificado.
- 6–7:30: mostrar ER de diez tablas, FK/UNIQUE/CHECK y 3FN; explicar las tres nuevas tablas de perfil/habilidades y ejecutar consultas de database/queries.sql sin datos privados.
- 7:30–8:30: Angular → FastAPI → PostgreSQL; Open-Meteo; explicar workflow CI y separar archivo preparado de ejecución remota real.
- 8:30–9:30: mostrar reportes reales Pytest/Angular y TestSprite cuando exista; explicar errores corregidos.
- 9:30–10: conclusiones, límites y enlaces reales disponibles.

Abrir sesiones de navegador independientes por rol para evitar mezclar cookies. No enseñar contraseñas privadas ni pedir al asistente que invente usuarios reales.
El seed guarda actividades en orden: futura publicada, borrador, futura pendiente, histórica publicada con aceptada y finalizada con certificado. Consultar IDs reales en manifiesto privado. No modificar fechas ni reloj para la demo.

## Preguntas con ejemplos del código
|Pregunta|Respuesta ligada al proyecto|
|---|---|
|¿Interfaz?|Contrato TypeScript, por ejemplo Activity en frontend/src/app/models.ts; describe datos sin crear una tabla|
|¿Componente?|Clase y template de una pantalla; VolunteerPage muestra el panel|
|¿Servicio?|Api centraliza HttpClient, sesión y CSRF|
|¿Guard?|roleGuard decide navegación; FastAPI vuelve a autorizar|
|¿Formulario reactivo?|FormBuilder define campos y validadores; LoginPage evita envío vacío|
|¿API?|Contrato HTTP/JSON; /docs muestra los endpoints reales|
|¿Sesión?|JWT HttpOnly expira; current_user verifica firma y usuario activo|
|¿CSRF?|Cabecera con token firmado ligado a sesión; no basta conocer una URL|
|¿Hash?|Argon2id transforma contraseñas; no se guarda texto plano|
|¿JOIN?|Certificado enlaza asistencia, inscripción, usuario, actividad y organización sin copiar nombres|
|¿Transacción?|Cambios se confirman juntos; connection usa engine.begin()|
|¿Concurrencia?|FOR UPDATE de actividad antes de inscripción serializa el último cupo|
|¿3FN?|Atributos dependen de claves candidatas; estadísticas se calculan, no se guardan|
|¿Rama y commit?|Rama agrupa trabajo; commit registra estado con mensaje. Ver git log --oneline --all|
|¿CI?|Workflow instala versiones, migra base aislada, ejecuta Pytest/Angular y compila|
|¿Docker?|Imagen reproduce runtime y frontend compilado; no migra al arrancar|

Ensayar con cronómetro. La sustentación y dominio del código son obligatorios según la rúbrica; ningún reporte técnico los sustituye.
