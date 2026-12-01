# Decisiones

- Monolito modular, SQLAlchemy Core y SQL parametrizado para facilitar explicación.
- Angular 21 LTS, compatible con Node 24 según https://v21.angular.dev/reference/versions. Versiones exactas y lockfiles.
- Python 3.13.11 portátil local porque el launcher solo anuncia Python 3.12 inaccesible; no modificar instalaciones globales.
- PostgreSQL 17 en contenedores exclusivos del proyecto. Bases local y test distintas, sin volúmenes compartidos con Voluntia.
- Alembic contiene DDL y funciones, sin duplicar schema.sql editable.
- Bloqueo coherente actividad → inscripción para toda mutación de ocupación/asistencia/finalización.
- JWT de duración limitada sin refresh ni tablas extra; CSRF firmado ligado a sesión.
- Sin despliegue; Supabase/Render y credenciales remotas se difieren por instrucción explícita.
- Rúbrica exige tres técnicas con evidencia, no un número mínimo de participantes ni TestSprite específicamente. TestSprite se conserva como requisito del proyecto.
