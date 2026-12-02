# Decisiones

## Auditoría 2.5
- Separar estado bruto de TestSprite y suficiencia de evidencia: código, vídeo y persistencia pueden tener alcances distintos. Conservar la matriz histórica y publicar una auditoría nueva, sin convertir Failed/Blocked en Pass por un contraste local favorable.
- Credenciales multirrol por additionalInstruction del MCP existente; configuración global contiene solo voluntario. Código original y manifiesto se comparan sin imprimir contraseñas; vídeos originales privados, índices y copias redactadas públicos.
- Fixtures de auditoría aditivos y separados; tras un selector del proveedor que alcanzó otra colección, preparar e25 con nombres distintos y usar rutas por ID. No resetear estados para repetir pruebas mutantes. Continuaciones explícitas apoyadas en registros originales y nuevas lecturas, con resultados iniciales conservados.
- Las mutaciones administrativas concurrentes pueden invalidar una comparación global de «otras organizaciones sin cambios». Los contrastes locales se ejecutan secuencialmente y los indicadores remotos se aislaron.
- Organizaciones habilitadas significa aprobadas con responsable activo. La etiqueta administrativa y explicación se precisan, manteniendo la regla SQL. Ocho indicadores se contrastan con conteos independientes de filas de la base funcional propia.
- Sin publicación ni ampliación funcional. La auditoría no sustituye CI real, privacidad, revisión de dependencias ni pruebas con participantes.

- Ajuste de presentación solicitado: interfaz con redacción de producto, sin etiquetas académicas ni referencias a datos ficticios. Se conservan salvaguardas y avisos necesarios sobre datos, aprobación y certificados; las restricciones operativas de local/test y la preparación de privacidad antes del despliegue siguen documentadas internamente.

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

## Fase 1.5 autorizada
- Sustituye restricción anterior de siete tablas/sin registro: diez tablas, perfiles, habilidades, DNI e imágenes por URL según instrucción explícita del usuario. Se conservan arquitectura, tres roles y funciones originales.
- cryptography 50.0.2/Fernet autenticado y HMAC-SHA256 independiente, secretos validados y nunca impresos; no hash simple del DNI. Sin descarga backend de imágenes.
- Migración estructural 0002 no asigna DNI ni consentimiento. Fecha de creación del perfil antiguo = momento de migración, base conservadora al desconocer alta original. Fixtures se tratan aparte; aceptación posterior solo en sesión.
- Proceso abierto para ficha ampliada exige fecha_fin futura y estado publicada. Restricción más concreta que la noción ambigua de proceso abierto; tras fin, rechazo o cancelación no se consulta DNI ni historial transversal.
- Perfil bloqueado serializa nombres y habilidades; en mutaciones de participación se conserva orden actividad → inscripción → perfil. Cooldown exacto 60×24 horas UTC, no meses calendario.
- Imagen local predeterminada mediante SVG original por categoría; URL opcional restringida a hosts exactos. Se mantienen avisos legales/privacidad y se retiran etiquetas internas de presentación de fixtures conocidos.
- El fallo de fechas era de experiencia Angular: validación solo en submit, sin error de grupo ni bloqueo. Pydantic y CHECK ya protegían persistencia; 0002 verifica datos existentes y restricción real sin corregir silenciosamente.
- Registro limitado a 10 solicitudes/IP/hora por proceso en memoria; no se incorpora Redis. Para remoto se debe definir protección acorde al despliegue antes de habilitarlo.
- Para reducir enumeración directa de DNI, registro público de voluntarios responde 202 y el mismo mensaje para alta válida o duplicidad, con savepoint para deshacer el intento completo. El frontend ofrece continuar en acceso o solicitar ayuda sin afirmar que se creó una cuenta duplicada. La creación administrativa mantiene errores comprensibles privados.
- Dependencias de conexión FastAPI con scope=function: commit/rollback ocurre antes de enviar respuesta. Se corrigió tras un fallo real de registro seguido de login inmediato que no aparecía con TestClient.


## Validación final (fase 2)
- Python convencional 3.13.15 validado en venv; setup prefiere py -3.13 y conserva el portátil únicamente como alternativa cuando el launcher no es accesible. CI alineada a 3.13.15; workflow preparado pero todavía no ejecutado en GitHub.
- Puerto funcional 8517 con proceso y registro independientes de local 8000; no se cambian sus claves ni se truncan datos funcionales. Fixtures ts_ exclusivamente sintéticos, manifiesto ignorado y preparación idempotente.
- Playwright local/Chrome headless para la matriz 360×800, 768×1024 y 1440×900; el host de navegador conectado no estaba disponible. No se atribuye observación humana.
- TestSprite autorizado expresamente para túnel y datos de testing tras rechazo inicial de auto-review. Se conservan reportes originales privados y matriz pública sin contraseñas, códigos ni enlaces de sesión. Plan de 29 casos depurado a trece por duplicados y rutas incorrectas; no se relaja CSRF ni rate limit.
- Las diez alertas moderadas restantes pertenecen al árbol de desarrollo, con cero alertas de producción observadas. No hay parche publicado dentro de glob 13/minimatch 10; las correcciones actuales requieren versiones mayores de esas dependencias. CLI 21.2.31 es la última del rango 21.2 consultado; no forzar Angular 22 ni overrides incompatibles para silenciar npm audit.
