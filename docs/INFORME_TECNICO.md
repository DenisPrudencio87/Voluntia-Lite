# Informe técnico — borrador verificable

Universidad Continental · Desarrollo de Aplicaciones Web · Proyecto individual Voluntia-Lite.
Completar estudiante, docente, NRC y fecha de entrega con datos reales.

## Problema, objetivos e impacto social
La propuesta busca reunir oportunidades y gestionar cupos, inscripción, asistencia y reconocimiento para actividades de Huancayo. La dispersión de información es una hipótesis que debe contrastarse con los instrumentos de USUARIOS_HEART.md.
Objetivo: desarrollar una aplicación compacta de voluntariado con control transaccional y acceso por roles. Impacto esperado: facilitar participación y organización comunitaria. No se ha medido impacto social.

## Antecedentes
Voluntia anterior es un antecedente con mayor alcance y 23 tablas según el contexto proporcionado. Sus resultados no se atribuyen a esta versión. Falta incorporar antecedentes académicos verificables sobre voluntariado y necesidades locales.

## Requisitos y usuarios
Alcance y criterios de aceptación: PRODUCTSPEC.md. Usuarios objetivo: voluntarios, responsables y administrador. Tres técnicas preparadas en USUARIOS_HEART.md; aplicación, resultados, Persona sustentados y métricas reales están pendientes.

## Arquitectura, prototipos y navegación
Monolito Angular/FastAPI/PostgreSQL, documentado en ARQUITECTURA.md. Los templates implementan las pantallas, pero no sustituyen prototipos previos ni evidencias visuales; captura y revisión responsive pendientes por limitación de herramienta CUA.

## Base de datos
Diez tablas, diez relaciones, restricciones y tres funciones. La fase 1.5 agrega perfiles protegidos, habilidades y relación M:N mediante migración aditiva que conserva datos anteriores. Normalización individual: BASE_DE_DATOS.md. Diccionario obtenido de PostgreSQL: DICCIONARIO_DATOS.md. ER completo: diagramas/entidad-relacion.mmd, PNG y PDF. Alembic es fuente de verdad; SQL exportado únicamente para consulta académica.

## Gestión de versiones
Repositorio local independiente con commits y rama de implementación. Historial real consultable mediante git log; no hay remoto, Pull Requests ni ejecución GitHub Actions todavía. Workflow preparado en .github/workflows/ci.yml.

## API y desarrollo
Contratos OpenAPI generados por FastAPI en /openapi.json y Swagger /docs. Seguridad y flujo descritos en ARQUITECTURA.md. Angular usa interfaces, servicios, formularios reactivos y guards; FastAPI valida roles, propiedad, estados y sesión. Open-Meteo se consume desde HTTPX con tiempo límite, respuesta validada y atribución. Consulta real diferenciada de pruebas simuladas.

## Pruebas y resultados
Casos, entradas y resultados esperados: PRUEBAS.md. Resultados obtenidos y errores corregidos: PROGRESO.md. Sin TestSprite ejecutado ni validación humana inventada. El control visual quedó detenido por no poder determinar la URL del navegador con seguridad.

## Despliegue y enlace web
Ejecución local y Docker descritos en GUIA_UNIVERSIDAD.md. URL local tras inicio: http://localhost:8000. No existe URL pública de Voluntia-Lite; Supabase y Render están expresamente diferidos.

## Conclusiones y recomendaciones provisionales
La implementación concentra el flujo en diez tablas y tres roles y permite verificar integridad y autorización mediante pruebas reales. Falta consolidar revisión visual y humana, TestSprite en la fase posterior y despliegue autorizado para completar la rúbrica. Ensayar instalación universitaria y sustentación de diez minutos antes de entregar.

## Referencias técnicas (APA 7)
Angular Team. (s. f.). *Version compatibility*. Angular. https://v21.angular.dev/reference/versions

FastAPI. (s. f.). *FastAPI*. https://fastapi.tiangolo.com/

PostgreSQL Global Development Group. (s. f.). *PostgreSQL 17 documentation*. https://www.postgresql.org/docs/17/

Bootstrap Team. (s. f.). *Bootstrap documentation*. https://getbootstrap.com/docs/5.3/getting-started/introduction/

Open-Meteo. (s. f.). *Weather forecast API*. https://open-meteo.com/en/docs

GitHub. (s. f.). *GitHub Actions documentation*. https://docs.github.com/en/actions

Son referencias técnicas; no prueban por sí solas el problema social. Completar citas al integrar antecedentes y resultados reales.

## Anexos
Instrumentos y HEART: USUARIOS_HEART.md. Diagrama/diccionario: docs/diagramas y DICCIONARIO_DATOS.md. Casos: PRUEBAS.md. Reportes privados de ejecución: .local/pytest.xml. Añadir evidencias anonimizadas y enlaces reales cuando existan. No anexar secretos.
