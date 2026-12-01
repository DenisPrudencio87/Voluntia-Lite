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
- Dependencias de producción sin alertas npm observadas; 10 moderadas en herramientas CLI pendientes de actualización compatible. Vitest 4.1.12 y tar actualizado corrigen crítica/alta iniciales.
- Tres bases locales separadas: demo 55432, Pytest efímera 55433 y funcional persistente 55434. Los tests rechazan explícitamente la base funcional.
- Configuración PostgreSQL usa 127.0.0.1 para evitar intentos IPv6 lentos; origen del navegador sigue siendo localhost y debe coincidir con PUBLIC_BASE_URL.
- ER editable se entrega en Mermaid y exportaciones PNG/PDF; el generador consulta metadatos reales y preserva TIMESTAMPTZ.
